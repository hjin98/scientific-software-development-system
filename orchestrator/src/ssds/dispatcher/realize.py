"""The Dispatcher's evidence obligations, run and submitted (catalogue §6.9, §17.2-§17.5, §25.1; Phase F step 9f-ii-iii,
readings F114-F115).

``REALIZE`` and ``RERUN`` are the Dispatcher's (``schedule.ready`` selects agent roles only). The ``Executor`` runs one
for a class of kind ``DISPATCHER`` whose runner key it holds, through ``runner.Sandbox``, and submits the
``REALIZATION`` signed by that key, its actor ``machinery:runner@<key id>`` (never the issue key, §25.1):

- **held**, never run: an external custody class (its runs are the custodian's); a class without a provider here;
  a ``RERUN`` no run here could serve ``ext``-equal (the class does not observe outside reads, so every run is
  unpinnable; or ``real(a⁻)`` recorded pins or attributes this provider does not), computed from the class's current
  facts against ``real(a⁻)``'s recorded ones (§6.9's "operational decision"; review of 8f6cec9b, note); a second
  execution of a configuration while one is outstanding; an obligation whose retry budget is spent, or waiting out
  its backoff; and everything on a real ledger (F8).
- **written ahead**: ``EXEC_INTENT`` (with the ``INCOMPLETE CRASHED`` record a restart would submit), ``EXEC_STARTED``,
  ``EXEC_ENDED``, ``REQUEST`` and ``DECIDED``. ``recover`` submits an intent never ended as ``INCOMPLETE CRASHED``
  (over-reporting is the safe side: every started execution ends in an admitted observation) and resubmits an
  undecided request.
- **the record**: the execution basis derivation decides (``execution_basis`` at the head the run starts from: the
  current one, or the failing tree's for a ``RERUN`` there), the runner's own fields, the configuration
  ``run_configuration`` gives (never the runner's own; review of bde2a6d5, note 2), and the outcome only when
  ``outcome_problems`` finds none (else ``INCOMPLETE MALFORMED_OUTPUT``; review of cc028146, note 3). A crashed or
  bounded run's surviving outputs are kept as a native artifact its record references; nothing else in ``/out`` is
  read (note 5).
"""

from __future__ import annotations

import copy
import hashlib
import secrets
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat

from ssds.ledger import qualification as resources  # the home's resource limits (GR57, GR58)
from ssds.admission.request import request_message
from ssds.derivation import (Support, Workflow, derive, effective_bound_hours, execution_basis, frame_destination,
                             frame_state, frame_submission, icommit_spec, outcome_problems, run_configuration,
                             transformation_of, record_ruleset)
from ssds.ledger.qualification import Home

from .home import DispatcherHome
from .issue import _public_hex, key_id
from .journal import Journal
from .runner import MaterializeRefused, RunnerProvider, Sandbox, Workspaces, tree_size

RECORDED_AT = "1970-01-01T00:00:00Z"  # replaced by the composition root's clock


class RunnerKey:
    """A designated runner class's key in the SSDS home's checked operator tree (F114): one key, one class. Its
    rotation and retirement go through ``KEY_LIFECYCLE`` (role ``RUNNER``), its undecided observations drained first
    (runbook N2)."""

    def __init__(self, home: Home, ledger_id: str, runner_class: str) -> None:
        self.home = DispatcherHome(home.root)
        self.home.check(ledger_id)
        self.parts = self.home.runner_key_parts(ledger_id, runner_class)
        data = self.home.read_private(self.parts)
        if data is None:
            self.home.create_private(self.parts, Ed25519PrivateKey.generate().private_bytes(
                Encoding.Raw, PrivateFormat.Raw, NoEncryption()))
            data = self.home.read_private(self.parts)  # whichever creation won
        self._key = Ed25519PrivateKey.from_private_bytes(data)

    @property
    def public_hex(self) -> str:
        return _public_hex(self._key)

    @property
    def key_id(self) -> str:
        return key_id(self.public_hex)

    def trust_root(self) -> dict[str, str]:
        return {"role": "RUNNER", "id": self.key_id, "public_key": self.public_hex}

    def sign(self, request: Mapping[str, Any]) -> dict[str, Any]:
        return {**request, "binding": {"runner": {"key": self.key_id,
                                                  "signature": self._key.sign(request_message(request)).hex()}}}


@dataclass(frozen=True)
class Budget:
    """The retry budget per obligation (F95): ``attempts`` at most, each after ``base_seconds * 2**(n - 1)``."""

    attempts: int = 3
    base_seconds: float = 60.0

    def not_before(self, made: list[float]) -> float:
        return made[-1] + self.base_seconds * 2 ** (len(made) - 1) if made else 0.0


@dataclass(frozen=True)
class Run:
    """One obligation the Dispatcher could run here, or the reason it is held."""

    obligation: Any
    runner_class: str | None
    held: str | None = None


class Executor:
    """Runs the Dispatcher's evidence obligations. It is single-threaded: the sandbox fixes the child's state in a
    ``preexec_fn`` (F118), which a second thread could deadlock (review of a235ad1a, note 3); a composition root that
    serves it beside other threads runs it in a process of its own."""

    def __init__(self, home: Home, ledger_id: str, chain: Callable[[], Any], trees: Callable[[str], Any],
                 providers: Mapping[str, RunnerProvider], submit: Callable[[dict[str, Any]], Any], *,
                 governs: Mapping[str, Any], budget: Budget = Budget(), wall: Callable[[], float] = time.time,
                 sandbox: Sandbox | None = None, real_ledger: bool = False,
                 recorded_at: Callable[[], str] = lambda: RECORDED_AT, ancestry: Any = None,
                 writer: Any = None, parents: Any = None) -> None:
        self.home, self.ledger_id, self.chain, self.trees = DispatcherHome(home.root), ledger_id, chain, trees
        self.providers, self.submit, self.budget, self.wall = providers, submit, budget, wall
        self.journal = Journal(home, ledger_id)
        self.workspaces = Workspaces(self.home)
        self.sandbox = sandbox or Sandbox(self.workspaces, (self.home.root,))
        self.real_ledger, self.recorded_at, self.governs = real_ledger, recorded_at, dict(governs)
        self.writer = writer  # explicit scratch capability only (L5b); production supplies none
        self.ancestry = ancestry  # the composition's commit-graph reader, passed to every derivation (R15)
        self.parents = parents  # its parent reader, likewise (gate-lift plan R113); absent, R97's full fallback

    # -- selection ------------------------------------------------------------------------------------------

    def runs(self, support: Any) -> list[Run]:
        """Every ``REALIZE`` and ``RERUN`` at the head, each runnable here or held with why."""

        s = support.s
        out = []
        outstanding = {e["hold"] for e in self.journal.open_executions()}
        for o in Workflow(support).obligations:
            if o.kind not in ("REALIZE", "RERUN"):
                continue
            spec, claims, real = self._subject(support, o)
            try:
                at, frame, tree, start = self._context(support, o)
            except ValueError as exc:
                out.append(Run(o, None, str(exc)))
                continue
            declared = at.s.specs.declaration(spec) if spec else None
            runner_class = getattr(declared, "runner", None)
            cls = s.policy.runners.get(runner_class) if runner_class else None
            out.append(Run(o, runner_class, self._held(support, o, cls, runner_class, real, spec, outstanding)))
        return out

    def _held(self, support: Any, o: Any, cls: Any, runner_class: str | None, real: str | None, spec: str | None,
              outstanding: set[str]) -> str | None:
        if self.real_ledger:
            return "a real ledger: nothing is executed without a campaign (F8)"
        if cls is None:
            return "no designated runner class"
        if cls.kind != "DISPATCHER":
            return "an external custody class: its runs are the custodian's"
        if runner_class not in self.providers:
            return "no provider for the class here"
        if RunnerKey(self.home, self.ledger_id, runner_class).key_id not in cls.keys:
            return "this Dispatcher holds no key the class designates"
        provider = self.providers[runner_class]
        if provider.undeclared():
            return f"an undeclared environment component: {provider.undeclared()} (F118)"
        if o.kind == "RERUN":
            basis = support.a.basis(real)
            if not cls.observes_outside_reads:
                return "the class does not observe outside reads: every run here is unpinnable, none ext-equal"
            if basis.get("pins") or dict(map(tuple, basis.get("attributes") or [])) \
                    != dict(self.sandbox.attributes(provider)):
                return "no run here records real(a⁻)'s pins and attributes: none ext-equal"
        at, frame, tree, start = self._context(support, o)
        if frame != "ADMITTED" and o.target.get("on") != "FAILING":
            x = frame_submission(support, o.target["frame"])
            commit = icommit_spec(x, support.s.h.head(support.s.n), self.trees,
                                  support.s.h.manifest_path, support.s.h.ledger_id)
            if commit.branch == "merge" and self.writer is None:
                return "no IntegrationCommitWriter for the frame's merge commit"
        hold = self._hold_key(o, spec, support)
        if hold in outstanding:
            return "an execution of this configuration is outstanding"
        made = self.journal.attempts(hold=hold)
        if len(made) >= self.budget.attempts:
            return f"the retry budget is spent ({len(made)} attempts)"
        if self.wall() < self.budget.not_before(made):
            return "waiting out the retry backoff"
        return None

    def _subject(self, support: Any, o: Any) -> tuple[str | None, list[str], str | None]:
        s = support.s
        if o.kind == "REALIZE":
            return o.params["spec"]["unit"], [c["unit"] for c in o.params["claim"]], None
        real = support.a.real(o.target["record"])
        if real is None:
            return None, [], None
        record = s.record(real)
        return record["target"]["spec"]["unit"], [c["unit"] for c in record["target"]["claim"]], real

    def _context(self, support: Any, o: Any) -> tuple[Any, Any, str, int]:
        """R59: a frame's current commit, or the failing record's own start state and declaration."""

        s = support.s
        if o.kind == "RERUN" and o.target.get("on") == "FAILING":
            _, _, real = self._subject(support, o)
            record = s.record(real)
            execution = record["fields"]["execution"]
            at = derive(self.chain(), self.trees, position=execution["start"], ancestry=self.ancestry,
                        parents=self.parents)
            frame = record["frame"]
            if frame != "ADMITTED":
                x = frame.get("rebases") or frame["transformation"]
                known = transformation_of(at.s, x)
                if known is not None and known.rebases is not None:
                    x = known.rebases
                state = frame_state(at.s.h, at.s.n, x, at.s)
                if state is None:
                    raise ValueError("the failing realization's frame at its start is unavailable")
                at = Support(state)
            else:
                positions = [k for k in range(at.s.n + 1) if at.s.h.head(k) == execution["tree"]]
                if not positions:
                    raise ValueError("the failing admitted realization's tree is unavailable")
                at = derive(self.chain(), self.trees, position=positions[-1], ancestry=self.ancestry,
                            parents=self.parents)
            return at, frame, execution["tree"], execution["start"]
        if "frame" not in o.target:
            return support, "ADMITTED", s.h.head(s.n), s.n
        x = frame_submission(support, o.target["frame"])
        if x is None:
            raise ValueError("no pending submission owns the frame")
        state = frame_state(s.h, s.n, x.id, s)
        destination = frame_destination(s.h, s.n, x)
        if state is None or destination is None:
            raise ValueError("the pending submission's frame is unavailable")
        y, tree = destination
        frame = {"transformation": y}
        if y != x.id and transformation_of(s, y) is None:
            frame |= {"base": s.h.head(s.n), "candidate": tree, "adopts": [], "rebases": x.id}
        return Support(state), frame, tree, s.n

    def _hold_key(self, o: Any, spec: str | None, support: Any = None) -> str:
        """R61: one outstanding execution/budget per (specification, declared frame, actual tree)."""

        support = support or derive(self.chain(), self.trees, ancestry=self.ancestry, parents=self.parents)
        _, frame, tree, _ = self._context(support, o)
        frame_id = frame["transformation"] if isinstance(frame, dict) else frame
        return hashlib.sha256(repr((spec, frame_id, tree)).encode()).hexdigest()

    # -- one run ---------------------------------------------------------------------------------------------

    def run(self, support: Any, item: Run) -> Any:
        """Runs ``item`` and submits its realization; returns the decision.

        Its request is journaled before its execution counts as ended (review of cc7abfed, B1): a failure anywhere
        after the intent leaves either an open execution, which ``recover`` reports ``INCOMPLETE CRASHED``, or an
        undecided request, which it resubmits; never neither."""

        if item.held is not None:
            raise ValueError(f"{item.obligation.id} is held: {item.held}")
        o, runner_class = item.obligation, item.runner_class
        spec, claims, real = self._subject(support, o)
        at, frame, tree, start = self._context(support, o)
        if frame != "ADMITTED" and o.target.get("on") != "FAILING":
            x = frame_submission(support, o.target["frame"])
            commit = icommit_spec(x, support.s.h.head(support.s.n), self.trees,
                                  support.s.h.manifest_path, support.s.h.ledger_id)
            if commit.branch == "merge":
                if self.writer is None:
                    raise ValueError("no IntegrationCommitWriter for the frame's merge commit")
                if self.writer.write(commit, frame["transformation"]) != tree:
                    raise ValueError("the frame writer returned a different commit")
        if o.kind == "RERUN" and o.target.get("on") == "FAILING":
            # Reproduce the recorded basis, not a newly bounded closure (R59).
            basis = copy.deepcopy(support.a.basis(real))
            for field in ("runner", "start", "end", "incomplete"):
                basis.pop(field, None)
        else:
            basis = execution_basis(at, spec, claims, runner_class)
        if basis is None:
            raise ValueError(f"{o.id}: nothing may run (an unusable declaration, an undesignated class, or a run "
                             "that would read an EXTERNAL unit)")
        key = RunnerKey(self.home, self.ledger_id, runner_class)
        provider = self.providers[runner_class]
        declared = at.s.specs.declaration(spec)
        run_id = secrets.token_hex(16)
        n = support.s.n
        execution = {**basis, "runner": {"class": runner_class, "key": key.key_id},
                     "attributes": [list(a) for a in self.sandbox.attributes(provider)], "pins": [],
                     "unpinnable": not basis["observes_outside_reads"], "start": start, "end": n}
        view = at.s.view
        target = {"spec": {"unit": spec, "rev": view.rev(spec)}, "claim": [{"unit": c, "rev": view.rev(c)} for c in claims]}
        crashed = self._record(key, target, {**execution, "incomplete": "CRASHED"}, at, spec, None, run_id, frame=frame)
        # The run's one disk gate, before anything is journaled and before the execution tree is read for the
        # workspace: nothing stops inside a run, so a limit never turns into a recorded INCOMPLETE CRASHED (Phase G
        # GR58, UB1). The journal lines it counts are written ungated; from the attempt until EXEC_ENDED no memory
        # check fires either (GR57; the build check's B1 and N1).
        from ssds.core.api.v1 import canonical_json

        hold = self._hold_key(o, spec, support)
        execution_tree = self.trees(basis["tree"])
        resources.check_disk(self.home.root, tree_size(execution_tree) + 3 * len(canonical_json(crashed))
                             + resources.APPEND_MARGIN, "a run")
        with resources.suppressed():
            self.journal.attempt(o.id, self.wall(), hold=hold, gated=False)
            self.journal.exec_intent(run_id, o.id, hold, crashed, gated=False)
            try:
                ws = self.workspaces.materialize(self.ledger_id, execution_tree, gated=False,
                                                 made=lambda name: self.journal.exec_started(run_id, name))
            except MaterializeRefused:
                record = self._record(key, target, {**execution, "incomplete": "FAILED_TO_START"}, at, spec, None,
                                      run_id, frame=frame)
                signed, rid = self._complete(run_id, "FAILED_TO_START", record, {})
            else:
                found = self.sandbox.execute(ws, execution_tree, provider,
                                             effective_bound_hours(declared, "DISPATCHER") * 3600)
                # an exception above leaves the workspace and the open execution for recover, outputs and all
                incomplete, outcome, objects = found.incomplete, found.outcome, {}
                if incomplete is None and outcome_problems(declared, outcome):
                    incomplete, outcome = "MALFORMED_OUTPUT", None  # every declared output once, canonical (§17.3)
                refs = []
                if incomplete is not None and found.raw is not None:
                    refs = [self._keep(found.raw)]  # a failing outcome written before the end stays visible (F114)
                done = {**execution, "end": self._latest().n}
                if incomplete is not None:
                    done["incomplete"] = incomplete
                record = self._record(key, target, done, at, spec, outcome, run_id, refs, objects, frame=frame)
                signed, rid = self._complete(run_id, incomplete, record, objects, ws.run_id)
        return self._send(signed, rid)

    def _complete(self, run_id: str, incomplete: str | None, record: dict[str, Any], objects: dict[str, str],
                  workspace: str | None = None) -> tuple[dict[str, Any], str]:
        """The request journaled, then the execution ended (B1's order); the caller then sends it. These writes
        complete the run, so no disk gate refuses them and no memory check fires. The run's workspace goes after
        ``exec_ended`` and before the request is sent, in a ``finally`` so no stop can skip it, and the home is
        measured again: a task that wrote past the cap is then stopped at Admission's append gate, its request
        undecided and resubmitted unchanged by ``recover`` (Phase G GR58, VB1; ``recover`` alike, the build check's
        B2)."""

        with resources.suppressed():
            signed, rid = self._request(record, objects, gated=False)
            try:
                self.journal.exec_ended(run_id, incomplete)
            finally:
                if workspace is not None:
                    self.workspaces.remove_run(self.ledger_id, workspace)
                    resources.disk_gate(self.home.root).remeasure()
        return signed, rid

    def _finish(self, run_id: str, incomplete: str | None, record: dict[str, Any], objects: dict[str, str],
                workspace: str | None = None) -> Any:
        signed, rid = self._complete(run_id, incomplete, record, objects, workspace)
        return self._send(signed, rid)

    def _record(self, key: RunnerKey, target: dict[str, Any], execution: dict[str, Any], at: Any, spec: str,
                outcome: dict[str, Any] | None, run_id: str, refs: list[dict[str, Any]] = (),
                objects: dict[str, str] | None = None, *, frame: Any = "ADMITTED") -> dict[str, Any]:
        from ssds.core.api.v1 import canonical_json

        fields: dict[str, Any] = {"execution": execution, "configuration": run_configuration(at, spec)}
        if outcome is not None:
            text = canonical_json(outcome).decode()
            digest = "sha256:" + hashlib.sha256(text.encode()).hexdigest()
            fields["evaluated"] = digest
            if objects is not None:
                objects[digest] = text
        latest = self._latest()
        return _with_id({"kind": "REALIZATION", "schema": latest.h.schema(latest.n), "ruleset": record_ruleset(latest.h.ruleset(latest.n)),
                        "actor": f"machinery:runner@{key.key_id}", "actor_class": "MACHINERY", "frame": frame,
                        "target": target, "basis": [], "outcome": "INCOMPLETE" if "incomplete" in execution else "COMPLETE",
                        "reason": [], "supersedes": [], "binding": None, "governs": dict(self.governs),
                        "provenance": {"run": run_id}, "refs": list(refs), "recorded_at": self.recorded_at(),
                        "fields": fields})

    def _keep(self, raw: bytes) -> dict[str, Any]:
        digest = "sha256:" + hashlib.sha256(raw).hexdigest()
        self.home.create_private(self.home.artifact_parts(self.ledger_id, digest), raw,
                                 gated=False)  # a run's completion write (GR58, VN1)
        return {"store": "RUNNER", "digest": digest, "media_type": "application/json"}

    def _request(self, record: dict[str, Any], objects: dict[str, str] | None = None,
                 key_class: str | None = None, *, gated: bool = True) -> tuple[dict[str, Any], str]:
        """The record's request, signed by its runner key and journaled (``REQUEST``) before it is sent."""

        s = self._latest()
        request = {"binding": None, "claims": [], "base_position": s.n, "base_commit": s.h.head(s.n),
                   "candidates": [], "adopted_deltas": [], "records": [record], "objects": dict(objects or {})}
        key_class = key_class or record["fields"]["execution"]["runner"]["class"]
        signed = RunnerKey(self.home, self.ledger_id, key_class).sign(request)
        return signed, self.journal.submitted(signed, gated=gated)

    def report_availability(self, runner_class: str, digest: str, outcome: str) -> Any:
        """An ``AVAILABILITY`` record on ``digest``, signed by ``runner_class``'s key here, for a referenced artifact
        found missing (or found again) while materializing or executing (SD-82; reading F117). Phase F's runs
        reference no external artifact, and a tree's missing Git object no ``content_ref`` names, so nothing calls
        it yet (disclosed, plan check of 6f512acd, note 2)."""

        if outcome not in ("AVAILABLE", "UNAVAILABLE"):
            raise ValueError(f"an availability is AVAILABLE or UNAVAILABLE, not {outcome}")
        latest = self._latest()
        cls = latest.policy.runners.get(runner_class)
        key = RunnerKey(self.home, self.ledger_id, runner_class)
        if cls is None or key.key_id not in cls.keys:
            raise ValueError(f"this Dispatcher holds no key {runner_class} designates")
        record = _with_id({"kind": "AVAILABILITY", "schema": latest.h.schema(latest.n), "ruleset": record_ruleset(latest.h.ruleset(latest.n)),
                           "actor": f"machinery:runner@{key.key_id}", "actor_class": "MACHINERY", "frame": "ADMITTED",
                           "target": {"digest": digest}, "basis": [], "outcome": outcome, "reason": [],
                           "supersedes": [], "binding": None, "governs": dict(self.governs),
                           # each report its own record, so a re-report after an opposite one is never refused as a
                           # duplicate of the first (review of 9265fed8, B1)
                           "provenance": {"report": secrets.token_hex(16)},
                           "refs": [], "recorded_at": self.recorded_at(), "fields": {}})
        signed, rid = self._request(record, key_class=runner_class)
        return self._send(signed, rid)

    def _send(self, signed: dict[str, Any], rid: str) -> Any:
        decision = self.submit(signed)
        self.journal.decided(rid)
        return decision

    def _latest(self) -> Any:
        return derive(self.chain(), self.trees, ancestry=self.ancestry, parents=self.parents).s

    # -- recovery --------------------------------------------------------------------------------------------

    def recover(self) -> list[Any]:
        """After a restart (review of cc7abfed, B1 and B2): an undecided request of its own is resubmitted by identity
        (an integrating request, one with candidates, is ``ServePass``'s, which also finishes its task; L9e-R2); an
        execution intended and never ended, whose request was never journaled, is submitted ``INCOMPLETE
        CRASHED``, once, its surviving ``outputs.json`` kept as a native artifact the record references and its
        workspace removed (§6.9; F114). So is the workspace of every execution that ended (``_clear``)."""

        from ssds.admission.request import request_id

        requested = {(r.get("provenance") or {}).get("run") for e in self.journal.entries() if e["kind"] == "REQUEST"
                     for r in e["request"].get("records") or []}
        for intent in self.journal.open_executions():
            if intent["run_id"] in requested:  # its request is journaled (and answered below): it only ends here
                self.journal.exec_ended(intent["run_id"], None)
        out = []
        try:
            self._clear("EXEC_INTENT")
        finally:  # a workspace that cannot be removed keeps no request unanswered and no lost execution unreported
            for request in self.journal.undecided():
                if request.get("candidates"):  # an integrating request is the Dispatcher pass's to recover (L9e-R2)
                    continue
                out.append(self.submit(request))  # Admission answers a decided request by its recorded decision
                self.journal.decided(request_id(request))
            started = {e["run_id"]: e.get("workspace") for e in self.journal.entries() if e["kind"] == "EXEC_STARTED"}
            for intent in self.journal.open_executions():
                run_id, record = intent["run_id"], dict(intent["record"])
                workspace = started.get(run_id)
                raw = self.workspaces.surviving_outputs(self.ledger_id, workspace) if workspace else None
                if raw is not None:
                    record = _with_id({**record, "refs": [*record.get("refs", []), self._keep(raw)]})
                out.append(self._finish(run_id, "CRASHED", record, {}, workspace or None))
        return out

    def _clear(self, kind: str) -> None:
        """Remove the workspaces that ended runs with a ``kind`` intent left when the Dispatcher was killed, and measure
        the home again (Phase H H4R4): before anything is sent, as in ``_complete``, since they count towards the disk
        cap. An ``EXEC_STARTED`` entry names only a folder its own run made."""

        entries = self.journal.entries()
        ended = {e["run_id"] for e in entries if e["kind"] == "EXEC_ENDED"}
        own = {e["run_id"] for e in entries if e["kind"] == kind and e["run_id"] in ended}
        for e in entries:
            if e["kind"] == "EXEC_STARTED" and e["run_id"] in own and e.get("workspace"):
                self.workspaces.remove_run(self.ledger_id, e["workspace"])
        resources.disk_gate(self.home.root).remeasure()


def _with_id(record: Mapping[str, Any]) -> dict[str, Any]:
    """The record with its identity, ``sha256(JCS(record without id))``: the ledger's ``record_id``, which the
    dispatcher may not import (fitness); a test pins the two equal."""

    from ssds.core.api.v1 import canonical_json

    body = {k: v for k, v in record.items() if k != "id"}
    return {**body, "id": "sha256:" + hashlib.sha256(canonical_json(body)).hexdigest()}


__all__ = ["Budget", "Executor", "Run", "RunnerKey"]
