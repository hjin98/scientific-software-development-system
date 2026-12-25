"""The Dispatcher's operator journal (Manual §8.1, §22.4, §25.2; catalogue §8.1, §25.2).

Private operator state in the SSDS home (``state/<ledger id>/dispatcher-journal.jsonl``, under the SD-59 boundary):
an append-only record of every envelope the Dispatcher issued, and of every request's bytes until its decision is
recorded, so that a provisional entry lost before admission is resubmitted by identity (§8.1, §22.4), and so that
an issue key's retirement can list its outstanding envelopes (§25.2).

Issuing is written ahead (catalogue §9; Phase F step 8a, reading F65): the task's intent (``INTENT``, naming the head
it is issued at), then the envelope's effect (``ISSUED``), then its outcome (``HANDED``, given to its route). An intent
not handed out never reached a route, so a restart abandons it (``ABANDONED``); it is never handed out later.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from typing import Any

from ssds.admission.request import binding_digest, request_id
from ssds.ledger.qualification import Home

from .home import DispatcherHome


class JournalCorrupt(ValueError):
    """A journal line other than an unterminated last one is unreadable: the journal is not trusted."""


class Journal:
    def __init__(self, home: Home, ledger_id: str) -> None:
        self.home = DispatcherHome(home.root)
        self.home.check(ledger_id)  # Review e6ac009 B7: the Home owner's checked tree
        self.parts = self.home.journal_parts(ledger_id)
        self.path = self.home.path(self.parts)

    def _append(self, item: Mapping[str, Any], *, gated: bool = True) -> None:
        self.home.append_line(self.parts, (json.dumps(dict(item), sort_keys=True, separators=(",", ":")) + "\n")
                              .encode("utf-8"), gated=gated)

    def entries(self) -> list[dict[str, Any]]:
        """Every acknowledged entry. An unterminated last line was cut short by a crash and never acknowledged, so
        it is not an entry; any other unreadable line is corruption, refused (re-check a71cca2 N2)."""

        data = self.home.read_private(self.parts)
        if data is None:
            return []
        out = []
        for number, line in enumerate(data.split(b"\n")[:-1], 1):
            try:
                item = json.loads(line)
            except ValueError:
                raise JournalCorrupt(f"{self.path} line {number} is not a journal entry") from None
            if not isinstance(item, dict) or not isinstance(item.get("kind"), str):
                raise JournalCorrupt(f"{self.path} line {number} is not a journal entry")
            out.append(item)
        return out

    # -- what is recorded ---------------------------------------------------------------------------------------

    def intent(self, task_id: str, obligation_id: str, position: int, digest: str, surfaces=(),
               plan: str | None = None) -> None:
        self._append({"kind": "INTENT", "task_id": task_id, "obligation_id": obligation_id, "position": position,
                      "head_digest": digest, "surfaces": list(surfaces), "plan": plan})

    def finished(self, task_id: str) -> None:
        """The task's outcome is decided: it holds nothing more (reading F67)."""

        self._append({"kind": "FINISHED", "task_id": task_id})

    def suspend(self, task_id: str, reason: str, reports: Iterable[str] = ()) -> None:
        """A handed task waits on a blocking report (Manual §15.3): on ``ssds-rules/3`` R189's set (SD-219, SD-233), on ``/1``
        and ``/2`` F67's ``BLOCKER`` (R193; ``derivation.blocking_reports``). ``reports`` are the report ids this
        suspension covers; a re-suspension (L9e-R5) covers none. It stays open: its obligation is issued no other task
        and it keeps its surfaces (reading F67)."""

        if task_id not in {t["task_id"] for t in self.open_tasks()} or task_id in self.suspended():
            raise ValueError(f"{task_id} is not an open, running task")
        self._append({"kind": "SUSPENDED", "task_id": task_id, "reason": reason, "reports": list(reports)})

    def resume(self, task_id: str, workflow: Any, *, executes: bool = True) -> int | None:
        """The suspended task continues by its identity, under its envelope, as a new attempt: nothing is issued anew
        (Manual §15.3; L9e-R6 (a)). Refused while derivation's resume condition, read in ``workflow`` (the derived
        head), names anything (``resumption_waits``): on ``ssds-rules/3`` the decisions its blocking reports wait on
        (R189, SD-212, SD-219, SD-233); on ``/1`` and ``/2`` its ``BLOCKER``s' ``COORDINATE``s still derived, F67's "once its
        coordination decision is admitted" (R193; L9e-R4). The ``RESUMED`` entry records the attempt ``j`` (2 plus the
        task's earlier resumptions that execute: attempt 1 is the hand-out) and, as covered, the task's blocking
        reports at that head, so none of them triggers again (L9e-R3). Returns ``j``.

        ``executes=False`` is a journal-only resumption (L9e-R6 (b), row 3: a task whose result is admitted is handed
        no attempt): its entry records ``attempt: null`` and it counts as no attempt, since catalogue §10.3's attempt
        is "one execution of one task" (a D4 reading of row 3; the build's repair of check note N4). Returns None."""

        from ssds.derivation import blocking_reports, resumption_waits

        if task_id not in self.suspended():
            raise ValueError(f"{task_id} is not suspended")
        waits = resumption_waits(workflow, task_id)
        if waits:
            raise ValueError(f"{task_id} waits on {', '.join(waits)}")
        attempt = 2 + self._resumptions(task_id) if executes else None
        self._append({"kind": "RESUMED", "task_id": task_id, "attempt": attempt,
                      "reports": list(blocking_reports(workflow, task_id))})
        return attempt

    def _resumptions(self, task_id: str) -> int:
        """The task's resumptions that execute (each a new attempt); a journal-only one records ``attempt: null``."""

        return sum(1 for e in self.entries() if e["kind"] == "RESUMED" and e["task_id"] == task_id
                   and e.get("attempt", 0) is not None)

    def resumed_before(self, task_id: str) -> bool:
        """Any ``RESUMED`` entry of the task, journal-only ones included (L9e-R5's "has been resumed before")."""

        return any(e["kind"] == "RESUMED" and e["task_id"] == task_id for e in self.entries())

    def current_attempt(self, task_id: str) -> int:
        """The task's current attempt ``j`` (catalogue §10.3's ``(task, j)``, recorded only here): 1 for the hand-out,
        then the attempt its last executing ``RESUMED`` entry records (L9e-R6 (a)); a journal-only resumption hands
        out no attempt and counts as none."""

        return 1 + self._resumptions(task_id)

    def covered(self, task_id: str) -> frozenset[str]:
        """The reports the task's ``SUSPENDED`` and ``RESUMED`` entries cover: they trigger no further suspension
        (L9e-R3)."""

        return frozenset(r for e in self.entries() if e["kind"] in ("SUSPENDED", "RESUMED")
                         and e["task_id"] == task_id for r in e.get("reports") or ())

    def suspended(self) -> frozenset[str]:
        state: dict[str, bool] = {}
        for e in self.entries():
            if e["kind"] in ("SUSPENDED", "RESUMED"):
                state[e["task_id"]] = e["kind"] == "SUSPENDED"
        return frozenset(t for t, waiting in state.items() if waiting)

    def handed_out(self) -> dict[str, tuple[dict[str, Any] | None, dict[str, Any] | None]]:
        """For each task handed out, its last ``INTENT`` and its last ``ISSUED`` entry: what its route got. Earlier ones
        are of attempts a crash cut before their hand-out, at the same head and so under the same id; none follows the
        hand-out while the task is open (``schedule.issuable``; Phase H H4R5)."""

        entries = self.entries()
        last = {(e["kind"], e["task_id"]): e for e in entries if e["kind"] in ("INTENT", "ISSUED")}
        return {t: (last.get(("INTENT", t)), last.get(("ISSUED", t)))
                for t in (e["task_id"] for e in entries if e["kind"] == "HANDED")}

    def open_tasks(self) -> list[dict[str, Any]]:
        """The intent of each task handed out and not finished, suspended ones included (reading F67)."""

        finished = {e["task_id"] for e in self.entries() if e["kind"] == "FINISHED"}
        return [intent for t, (intent, _) in self.handed_out().items() if intent is not None and t not in finished]

    def handed(self, task_id: str) -> None:
        self._append({"kind": "HANDED", "task_id": task_id})

    def recover(self) -> list[str]:
        """Abandon every intent never handed out: a crash between intent and outcome (reading F65). An intent is closed
        only by a later entry, so each attempt at one task is abandoned once (Phase H H4R5)."""

        lost: set[str] = set()
        for e in self.entries():
            if e["kind"] == "INTENT":
                lost.add(e["task_id"])
            elif e["kind"] in ("HANDED", "ABANDONED"):
                lost.discard(e["task_id"])
        for task in sorted(lost):
            self._append({"kind": "ABANDONED", "task_id": task})
        return sorted(lost)

    def open_obligations(self) -> frozenset[str]:
        """Obligations with a task handed out: none is issued a second task (review 546cc86 N2). ``recover`` never
        abandons a handed task. A task's finishing is recorded by later parts of step 8; until then it stays open."""

        return frozenset(e["obligation_id"] for e in self.open_tasks())

    def issued(self, task_id: str, binding: Mapping[str, Any]) -> None:
        self._append({"kind": "ISSUED", "task_id": task_id, "envelope": binding_digest(binding),
                      "issue_key_id": binding["envelope"]["issue_key_id"],
                      "envelope_object": dict(binding["envelope"])})  # public, signed: what open(task) reads (F69)

    def envelope(self, task_id: str) -> dict[str, Any] | None:
        """The envelope issued for ``task_id`` and handed out, or None (reading F69)."""

        _, issued = self.handed_out().get(task_id, (None, None))
        return issued.get("envelope_object") if issued is not None else None

    def record_read(self, task_id: str, read: Mapping[str, Any]) -> None:
        """A read through ``read`` during the task: its basis, as §16.4 records it."""

        self._append({"kind": "READ", "task_id": task_id, "read": dict(read)})

    def reads(self, task_id: str) -> list[dict[str, Any]]:
        return [e["read"] for e in self.entries() if e["kind"] == "READ" and e["task_id"] == task_id]

    # -- executions (step 9f-ii-iii; reading F114) ----------------------------------------------------------------

    def exec_intent(self, run_id: str, obligation_id: str, hold: str, record: Mapping[str, Any], *,
                    gated: bool = True) -> None:
        """Before anything runs: the run, its obligation, its hold key and the realization it would record if it
        ended now, so a restart can report it ``INCOMPLETE CRASHED`` (write-ahead; §6.9)."""

        self._append({"kind": "EXEC_INTENT", "run_id": run_id, "obligation_id": obligation_id, "hold": hold,
                      "record": dict(record)}, gated=gated)

    def check_intent(self, run_id: str, obligation_id: str, hold: str, tree: str, frame: Mapping[str, Any]) -> None:
        """R63/R68: a check attempt's intent is distinct from a realization; a lost check emits no record."""

        self._append({"kind": "CHECK_INTENT", "run_id": run_id, "obligation_id": obligation_id, "hold": hold,
                      "tree": tree, "frame": dict(frame)})

    def exec_started(self, run_id: str, workspace: str) -> None:
        """The run's workspace was just made and is still empty (Phase H H4R4): a restart finds its outputs there
        (review of cc7abfed, B2) and removes it."""

        # inside a run, counted by its gate, so never refused (Phase G GR58; the build check's B1)
        self._append({"kind": "EXEC_STARTED", "run_id": run_id, "workspace": workspace}, gated=False)

    def exec_ended(self, run_id: str, incomplete: str | None) -> None:
        # it completes a run, so no disk gate refuses it (Phase G GR58)
        self._append({"kind": "EXEC_ENDED", "run_id": run_id, "incomplete": incomplete}, gated=False)

    def attempt(self, obligation_id: str, at: float, *, bound_seconds: float | None = None,
                hold: str | None = None, gated: bool = True) -> None:
        """One attempt, retaining the obligation, its configuration budget key (R61) and a check's wall bound (R68)
        (F95, F114)."""

        self._append({"kind": "ATTEMPT", "obligation_id": obligation_id, "at": at,
                      **({"bound_seconds": bound_seconds} if bound_seconds is not None else {}),
                      **({"hold": hold} if hold is not None else {})}, gated=gated)

    def open_executions(self) -> list[dict[str, Any]]:
        """Executions intended and never ended: running, or lost to a crash."""

        ended = {e["run_id"] for e in self.entries() if e["kind"] == "EXEC_ENDED"}
        return [e for e in self.entries() if e["kind"] == "EXEC_INTENT" and e["run_id"] not in ended]

    def attempts(self, obligation_id: str | None = None, *, hold: str | None = None) -> list[float]:
        return [e["at"] for e in self.entries() if e["kind"] == "ATTEMPT"
                and (e.get("hold") == hold if hold is not None else e["obligation_id"] == obligation_id)]

    def close_reading(self, task_id: str, obligation_id: str, failure: str) -> None:
        """A reviewer's ``READING`` task ended declaring the disagreement: the obligation closes into the owner's
        adjudication, as journal state only (§3.1; reading F115), and the task holds nothing more."""

        self._append({"kind": "READING_CLOSED", "task_id": task_id, "obligation_id": obligation_id,
                      "failure": failure})
        self.finished(task_id)

    def closed_readings(self) -> frozenset[str]:
        return frozenset(e["obligation_id"] for e in self.entries() if e["kind"] == "READING_CLOSED")

    def submitted(self, request: Mapping[str, Any], *, gated: bool = True) -> str:
        rid = request_id(request)
        self._append({"kind": "REQUEST", "request_id": rid, "request": dict(request)}, gated=gated)
        return rid

    def decided(self, rid: str) -> None:
        self._append({"kind": "DECIDED", "request_id": rid})

    # -- what it answers ----------------------------------------------------------------------------------------

    def undecided(self) -> list[dict[str, Any]]:
        """Requests whose decision is not recorded: resubmitted by identity after a lost provisional entry."""

        decided = {e["request_id"] for e in self.entries() if e["kind"] == "DECIDED"}
        return [e["request"] for e in self.entries() if e["kind"] == "REQUEST" and e["request_id"] not in decided]

    def outstanding(self, issue_key_id: str, finished_tasks: Iterable[str]) -> list[str]:
        """The envelopes an issue key signed whose tasks have not finished: what its retirement lists (§25.2)."""

        entries = self.entries()
        signed = {e["task_id"] for e in entries if e["kind"] == "ISSUED"}
        # an abandoned intent whose envelope was never signed is outstanding nowhere; one signed but not recorded as
        # handed may have reached its route, so it stays listed: over-listing only admits never-lost records, the
        # fail-safe direction (review 546cc86 N3)
        finished = set(finished_tasks) | {e["task_id"] for e in entries if e["kind"] == "ABANDONED"
                                          and e["task_id"] not in signed}
        return sorted({e["envelope"] for e in self.entries() if e["kind"] == "ISSUED"
                       and e["issue_key_id"] == issue_key_id and e["task_id"] not in finished})


__all__ = ["Journal", "JournalCorrupt"]
