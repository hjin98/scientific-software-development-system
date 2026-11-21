"""Authenticated L8l task workspace handoff on the signed shadow fixture."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from ssds.admission.request import materialize_collection, snapshot_secret_detected
from ssds.core.api.v1 import canonical_json
from ssds.derivation import collected_offer, collected_offer_spec, collected_task, collection_record, collection_system, derive, trust_roots

from .runner import RUNS, Workspace, Workspaces


class CollectionRefused(ValueError):
    """The task, stopped workspace, or snapshot cannot be bound."""


@dataclass(frozen=True)
class TaskWorkspace:
    workspace: Workspace
    envelope: str
    base: str


class Collector:
    """Own the workspace handoff and sign exactly the result-linked isolated snapshot."""

    def __init__(self, journal: Any, issuer: Any, publisher: Any, workspaces: Workspaces) -> None:
        self.journal = journal
        self.issuer = issuer
        self.publisher = publisher
        self.workspaces = workspaces

    def handoff_from_ledger(self, admission: Any, task_id: str) -> TaskWorkspace:
        """Read the qualified issue state and bind the executor's workspace."""

        return self.handoff(self._held_state(admission), task_id)

    def handoff(self, state: Any, task_id: str) -> TaskWorkspace:
        """Materialize and bind the held issue base to the actual workspace handed to the task."""

        entries = self.journal.entries()
        issued = next((e for e in entries if e["kind"] == "ISSUED" and e["task_id"] == task_id), None)
        intent = next((e for e in entries if e["kind"] == "INTENT" and e["task_id"] == task_id), None)
        trust = trust_roots(state.h.chain.entries[:state.n + 1])
        if not collection_system(state) or issued is None or intent is None \
                or task_id not in {e["task_id"] for e in self.journal.open_tasks()} \
                or issued["issue_key_id"] != self.issuer.key_id or self.issuer.key_id not in trust.issue \
                or self.issuer.key_id in trust.compromised:
            raise CollectionRefused("expected a handed harness task")
        if task_id in self.journal.suspended():  # Manual §15.3: no workspace is handed out while it waits (L9e-R3)
            raise CollectionRefused("the task is suspended: no workspace is handed out while it waits")
        envelope = issued["envelope_object"]
        position = envelope["issued_at_position"]
        # The workspace is the issue position's own tree, which stays derivable after later entries: binding it never
        # needs that position to still be the held head (cross-family review of 15ec4f3c, B3).
        if envelope["route"] != "HARNESS" or type(position) is not int or not 0 <= position <= state.n \
                or intent["position"] != position or state.h.chain.entries[position].digest != intent["head_digest"]:
            raise CollectionRefused("the task's issue position is not the held workspace base")
        base = state.h.head(position)
        parts = self._parts(state, "workspace", issued["envelope"])
        prior = self.journal.home.read_private(parts)
        if prior is not None:
            return self._handoff_from(state, issued["envelope"], base, prior)
        workspace = self.workspaces.materialize(state.h.ledger_id, state.h.tree(position))
        try:
            saved = {"run": workspace.run_id, "base": base, "location": self.publisher.collection_location()}
            created = self.journal.home.create_private(parts, canonical_json(saved))
        except BaseException:
            self.workspaces.remove(workspace)
            raise
        if not created:
            self.workspaces.remove(workspace)
            return self._handoff_from(state, issued["envelope"], base, self.journal.home.read_private(parts))
        return TaskWorkspace(workspace, issued["envelope"], base)

    def _parts(self, state: Any, kind: str, envelope: str) -> tuple[str, ...]:
        return ("state", state.h.ledger_id, f"offer-{kind}", envelope.removeprefix("sha256:") + ".json")

    def _handoff_from(self, state: Any, envelope: str, base: str, data: bytes) -> TaskWorkspace:
        saved = json.loads(data)
        if saved["base"] != base:
            raise CollectionRefused("the stored workspace has a different issue base")
        if saved.get("location") != self.publisher.collection_location():
            raise CollectionRefused("the task workspace belongs to a different repository or integration branch")
        run = saved["run"]
        root = self.workspaces.home.root / RUNS / state.h.ledger_id / run / "tree"
        return TaskWorkspace(Workspace(state.h.ledger_id, run, root), envelope, base)

    def collect(self, state: Any, result_id: str, handoff: TaskWorkspace) -> dict | None:
        """Collect after execution has stopped and Admission has accepted the authenticated task result."""

        task = collected_task(state, result_id)
        if task is None or not collection_system(state):
            raise CollectionRefused("collection needs an admitted harness task result")
        record = state.record(result_id)
        binding = record["binding"]
        task_id = binding["task"]
        envelope, base_commit = binding["envelope"], state.h.head(task.issued_at)
        data = self.journal.home.read_private(self._parts(state, "workspace", envelope))
        if data is None or handoff != self._handoff_from(state, envelope, base_commit, data):
            raise CollectionRefused("the workspace was not handed to this exact task")
        parts = self._parts(state, "completion", envelope)
        prior = self.journal.home.read_private(parts)
        if prior is not None:
            return self._completion(prior, result_id)
        if collected_offer(state, task_id) is not None:
            return None  # the ledger already holds this task's one collection; its lost operator record changes nothing
        base = state.h.trees(task.base)
        snapshot = self.workspaces.snapshot(handoff.workspace, base)
        request = None
        if snapshot != base:
            if snapshot_secret_detected(base, snapshot):
                raise CollectionRefused("credential-shaped material in the collected workspace")
            request = self._offer(state, task, snapshot, result_id, task_id)
        saved = canonical_json({"result": result_id, "request": request})
        if self.journal.home.create_private(parts, saved):
            return request
        return self._completion(self.journal.home.read_private(parts), result_id)

    def complete(self, admission: Any, result_id: str) -> Any:
        """Recover the stopped executor's workspace binding from operator state and submit its offer."""

        state = self._held_state(admission)
        task = collected_task(state, result_id)
        if task is None:
            raise CollectionRefused("collection needs an admitted harness task result")
        envelope = state.record(result_id)["binding"]["envelope"]
        saved = self.journal.home.read_private(self._parts(state, "workspace", envelope))
        if saved is None:
            raise CollectionRefused("this task has no Dispatcher workspace handoff")
        handoff = self._handoff_from(state, envelope, state.h.head(task.issued_at), saved)
        decision = self._submit(admission, state, result_id, handoff)
        task_id = state.record(result_id)["binding"]["task"]
        if (decision is None or decision.decision == "ACCEPT") \
                and any(entry["task_id"] == task_id for entry in self.journal.open_tasks()):
            self.journal.finished(task_id)
        return decision

    @staticmethod
    def _completion(data: bytes, result_id: str) -> dict | None:
        saved = json.loads(data)
        if saved["result"] != result_id:
            raise CollectionRefused("the task was collected against a different result")
        return saved["request"]

    def _offer(self, state: Any, task: Any, snapshot: Any, result_id: str, task_id: str) -> dict:
        spec = collected_offer_spec(state.h.ledger_id, result_id, task.base, snapshot)
        materialize_collection(self.publisher, spec, "offer/" + result_id.removeprefix("sha256:"))
        proof = canonical_json({"ledger": state.h.ledger_id, "result": result_id, "issued_at": task.issued_at})
        digest = "sha256:" + hashlib.sha256(proof).hexdigest()
        record = collection_record(state, self.issuer.key_id, task_id, result_id, spec.commit, task.base, digest)
        return self.issuer.sign({
            "base_position": state.n, "base_commit": state.h.head(state.n), "claims": [], "candidates": [],
            "adopted_deltas": [], "records": [record], "objects": {digest: proof.decode("utf-8")},
        })

    def submit(self, admission: Any, result_id: str, handoff: TaskWorkspace) -> Any:
        """Read Admission's held state, then send the same signed request on every retry."""

        return self._submit(admission, self._held_state(admission), result_id, handoff)

    def _held_state(self, admission: Any) -> Any:
        if not admission.fixture_offers or admission.publisher is not self.publisher:
            raise CollectionRefused("collection requires the opted-in fixture Admission and its scratch publisher")
        chain = admission.held_head()
        state = derive(chain, admission.trees, ancestry=admission.ancestry, parents=admission.parents).s
        if self.publisher.collection_only:
            self.publisher.require_collection_head(state.h.head(state.n))
        return state

    def _submit(self, admission: Any, state: Any, result_id: str, handoff: TaskWorkspace) -> Any:
        request = self.collect(state, result_id, handoff)
        return None if request is None else admission.admit(request)
