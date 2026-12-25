"""Explicit, scratch-only CHECK_EXECUTION producer (§4.7 R62/R63/R67/R68; C26 / SD-174).

CheckProvider is a sandbox program, not an in-process callback: it reads /out/input.json (tree, base,
base_files, candidate, candidate_files, template, params, seed), inspects /work and writes /out/outputs.json with exactly
{outcome, tool, units, report}. units=None means reads cannot be bounded. report holds the provider's
counts, equivalent and timed-out mutants; the producer retains it with its fixed seed as a content reference.
No concrete mutation tool or production composition is supplied here.
"""
from __future__ import annotations

import base64
import dataclasses
import hashlib
import json
import re
import secrets
from dataclasses import dataclass
from typing import Any

from ssds.derivation import (Workflow, check_basis, frame_destination, icommit_spec, params_key, record_params,
                             runner_read, transformation_of, record_ruleset)

from .realize import Executor, RunnerKey, _with_id
from .runner import MaterializeRefused, RunnerProvider


def _json(value: Any) -> bytes:
    from ssds.core.api.v1 import canonical_json

    return canonical_json(value)


@dataclass(frozen=True)
class CheckProvider:
    """C26's explicit program seam; the configured class holds the signing key and declares its wall bound."""

    runner_class: str
    program: RunnerProvider


@dataclass(frozen=True)
class CheckRun:
    id: str
    transformation: str  # original X, including in a merge branch
    result: str
    obligation: str
    template: str
    params_json: str
    frame: dict[str, Any]
    tree: str
    held: str | None = None
    state: str = "READY"  # WAIT | HUMAN_ATTENTION when held

    @property
    def params(self) -> dict[str, Any]:
        return json.loads(self.params_json)

    @property
    def seed(self) -> str:
        return hashlib.sha256(_json([self.transformation, self.template, self.params_json])).hexdigest()


class CheckExecutor(Executor):
    """Uses the executor's checked home, workspace, signing, artifact and request journal machinery.

    Selection is recomputed at run time. Retry budgets/holds include frame and tree, so admitted and merge work
    never share an attempt. HUMAN_ATTENTION is derived from this operator journal, not stored in the ledger.
    The inherited real-ledger guard is kept; callers explicitly construct this capability for scratch work.
    """

    def runs(self, support: Any) -> list[CheckRun]:
        w, s = Workflow(support), support.s
        out, seen = [], set()
        outstanding = {e["hold"] for e in self._open_checks()}
        for item in [*w.items.all, *(p for i in w.items.all for p in i.parts)]:
            pending = item.pending
            if pending is None or pending.transformation in seen:
                continue
            xid = pending.transformation
            seen.add(xid)
            rid = w.current_result(xid)
            x = transformation_of(s, xid)
            destination = frame_destination(s.h, s.n, x) if x is not None else None
            if rid is None or destination is None:
                continue
            c = w.conformance(rid)
            contract = c.contract[0]
            if contract is None:
                continue
            frame = {"transformation": destination[0]}
            if destination[0] != xid:
                frame |= {"base": s.h.head(s.n), "candidate": destination[1], "adopts": [], "rebases": xid}
            for ob in contract.obligations:
                for check in (ob.verifier, *ob.secondary):
                    if not hasattr(check, "template") or not runner_read(check.template):
                        continue
                    if not c._observed(ob.id, check.template, "INCOMPLETE", dict(check.params)).waits:
                        continue
                    identity = "sha256:" + hashlib.sha256(_json(
                        [xid, ob.id, check.template, params_key(check.params), destination])).hexdigest()
                    run = CheckRun(identity, xid, rid, ob.id, check.template, params_key(check.params),
                                   frame, destination[1])
                    held = self._held_check(support, run, outstanding)
                    state = "HUMAN_ATTENTION" if len(self.journal.attempts(identity)) >= self.budget.attempts else "WAIT"
                    out.append(dataclasses.replace(run, held=held, state=state if held else "READY"))
        return list({r.id: r for r in out}.values())

    def _held_check(self, support: Any, run: CheckRun, outstanding: set[str]) -> str | None:
        if self.real_ledger:
            return "a real ledger: nothing is executed without a campaign (F8)"
        provider = self.providers.get(run.template)
        if provider is None:
            return f"no check provider is configured for {run.template}"
        try:
            _json(record_params(run.params))  # R76: a fractional value as its decimal string
        except ValueError:
            return "a check parameter is not finite: outside the record value domain"
        cls = support.s.policy.runners.get(provider.runner_class)
        if cls is None or cls.kind != "DISPATCHER":
            return "no designated DISPATCHER runner class"
        if cls.bound_seconds is None:
            return "the runner class declares no finite bound_seconds"
        if RunnerKey(self.home, self.ledger_id, provider.runner_class).key_id not in cls.keys:
            return "this Dispatcher holds no key the class designates"
        if provider.program.undeclared():
            return f"an undeclared environment component: {provider.program.undeclared()} (F118)"
        if run.frame.get("rebases") and getattr(self, "writer", None) is None:
            return "no scratch integration commit writer is configured"
        if run.id in outstanding:
            return "an execution of this check is outstanding"
        made = self.journal.attempts(run.id)
        if len(made) >= self.budget.attempts:
            return f"HUMAN_ATTENTION: the retry budget is spent ({len(made)} attempts)"
        if self.wall() < self.budget.not_before(made):
            return "waiting out the retry backoff"
        return None

    def __init__(self, *args: Any, writer: Any = None, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.writer = writer

    def run(self, support: Any, item: CheckRun) -> Any:
        current = next((r for r in self.runs(support) if r.id == item.id), None)
        if current is None or current.held is not None or current != item:
            raise ValueError(f"{item.id} is no longer runnable: {getattr(current, 'held', None)}")
        s = support.s
        provider = self.providers[item.template]
        cls = s.policy.runners[provider.runner_class]
        key = RunnerKey(self.home, self.ledger_id, provider.runner_class)
        x = transformation_of(s, item.transformation)
        frame = Workflow(support).conformance(item.result).frame
        spec = icommit_spec(x, s.h.head(s.n), s.h.trees, s.h.manifest_path, s.h.ledger_id)
        run_id = secrets.token_hex(16)
        self.journal.attempt(item.id, self.wall(), bound_seconds=cls.bound_seconds)
        self.journal.check_intent(run_id, item.id, item.id, item.tree, item.frame)
        ws = None
        try:
            if spec.branch == "merge":
                if self.writer.write(spec, item.frame["transformation"]) != item.tree:
                    raise MaterializeRefused("the writer returned a different execution tree")
            tree = spec.tree if spec.branch == "merge" else self.trees(item.tree)
            # Base bytes are inert input, including modes and symlinks, never instructions. The execution tree is /work.
            def files(commit: str) -> dict[str, Any]:
                return {p: {"mode": e.mode, "data_base64": base64.b64encode(e.data).decode("ascii")}
                        for p, e in self.trees(commit).items()}

            # Original C is supplied too: a merge branch's unrelated head bytes are not X's changed lines (§14.5).
            inputs = {"tree": item.tree, "base": x.base, "base_files": files(x.base),
                      "candidate": x.candidate, "candidate_files": files(x.candidate),
                      "template": item.template, "params": record_params(item.params), "seed": item.seed}
            ws = self.workspaces.materialize(self.ledger_id, tree,
                                             made=lambda name: self.journal.exec_started(run_id, name))
            found = self.sandbox.execute(ws, tree, provider.program, cls.bound_seconds, input_data=_json(inputs))
            if found.incomplete is not None:
                self.journal.exec_ended(run_id, found.incomplete)
                return None
            output = found.outcome
            if not self._output_ok(output):
                self.journal.exec_ended(run_id, "MALFORMED_OUTPUT")
                return None
            try:
                basis = check_basis(frame, output["units"], item.tree)
            except ValueError as exc:
                self.journal.exec_ended(run_id, str(exc))
                return None
            report = self._keep(json.dumps({"seed": item.seed, "report": output["report"]},
                                           sort_keys=True, allow_nan=False).encode())
            latest = self._latest()
            record = _with_id({"kind": "CHECK_EXECUTION", "schema": latest.h.schema(latest.n),
                "ruleset": record_ruleset(latest.h.ruleset(latest.n)), "actor": f"machinery:runner@{key.key_id}",
                "actor_class": "MACHINERY", "frame": item.frame,
                "target": {"candidate": item.tree, "obligation": item.obligation}, "basis": basis,
                "outcome": output["outcome"], "reason": [], "supersedes": [], "binding": None,
                "governs": dict(self.governs), "provenance": {"run": run_id}, "refs": [report],
                "recorded_at": self.recorded_at(),
                "fields": {"template": item.template, "params": record_params(item.params), "tool": output["tool"]}})
            signed, rid = self._request(record, key_class=provider.runner_class, gated=False)  # completes the run
            self.journal.exec_ended(run_id, None)  # REQUEST before ENDED before sending (executor's write-ahead order)
            return self._send(signed, rid)
        except Exception:
            # A Python/provider/materialization failure is an attempt, never a CHECK_EXECUTION.
            if any(e["run_id"] == run_id for e in self._open_checks()):
                self.journal.exec_ended(run_id, "CRASHED")
            raise
        finally:
            if ws is not None:
                self.workspaces.remove(ws)

    @staticmethod
    def _output_ok(value: Any) -> bool:
        return (isinstance(value, dict) and set(value) == {"outcome", "tool", "units", "report"}
                and value["outcome"] in ("CLEAN", "VIOLATION", "SIGNAL")
                and isinstance(value["tool"], str) and re.fullmatch(r"[A-Za-z0-9_.:/@+-]{1,200}", value["tool"]) is not None
                and (value["units"] is None or isinstance(value["units"], list)
                     and all(isinstance(u, str) and u for u in value["units"]))
                and isinstance(value["report"], dict))

    def _open_checks(self) -> list[dict[str, Any]]:
        ended = {e["run_id"] for e in self.journal.entries() if e["kind"] == "EXEC_ENDED"}
        return [e for e in self.journal.entries() if e["kind"] == "CHECK_INTENT" and e["run_id"] not in ended]

    def recover(self) -> list[Any]:
        """Resubmit journalled checks by identity; interrupted attempts produce no observation and consume budget. No
        ended check's workspace stays (``_clear``)."""
        from ssds.admission.request import request_id

        requested = {(r.get("provenance") or {}).get("run") for e in self.journal.entries() if e["kind"] == "REQUEST"
                     for r in e["request"].get("records", [])}
        for intent in self._open_checks():
            run_id = intent["run_id"]
            self.journal.exec_ended(run_id, None if run_id in requested else "CRASHED")
        out = []
        try:
            self._clear("CHECK_INTENT")
        finally:  # a workspace that cannot be removed keeps no request unanswered
            for request in self.journal.undecided():
                if not any(r["kind"] == "CHECK_EXECUTION" for r in request.get("records", [])):
                    continue
                out.append(self.submit(request))
                self.journal.decided(request_id(request))
        return out


__all__ = ["CheckExecutor", "CheckProvider", "CheckRun"]
