"""One Dispatcher pass: what "``serve`` submitting" is (gate-lift plan §4.11, L9e-R1 to L9e-R7; the integration design
I6; R99, R125; Manual §15.3; catalogue §9.1, §11.5 (3), §22.4; Phase F F67, F73).

``ServePass`` is a production function, built like the ``Executor``: a scratch composition injects the held-head chain,
the trees and the derivation readers (R15, R113), the qualification reader ``rerequest`` needs (F73), ``submit`` (that
composition's ``Admission.admit``, composed with a real ``Publisher``) and ``issued`` (the ``Issued`` it holds for a task
it launched, or None). The CLI composes no pass: ``dispatcher serve`` stays observe-only under F1, and the composition
root constructs no publisher (R109). Each ``run`` does, in order:

1. **recovery**: every undecided journaled integrating request is resubmitted by identity, in identical bytes
   (§22.4); ``PublicationWaiting`` leaves it undecided; a decision is recorded and its task finished (``rerequest``);
2. **derivation** at the held head;
3. **suspension, resumption and finishing**, each open task in ``task_id`` order, before any submission: (i) the
   trigger, for blocking reports no earlier entry covers (L9e-R3); (ii) only when (i) did not act, re-suspension of a
   task resumed before whose resume condition names something again (L9e-R5); (iii) for a suspended task, (i)'s
   included, whose resume condition is empty, the eligibility table (L9e-R6 (b)); (iv) only for a running task none
   of (i) to (iii) touched, finishing (L9e-R7);
4. **submission**: at most one integrating request, in ``task_id`` order, for a task not suspended whose obligation's
   pending candidate its own admitted result submits, once ``integration_due`` holds (I6), written ahead, then
   Admission's outcome recorded and the task finished (``rerequest``): the next task is reported, never issued here;
5. **the report**: the unmet conditions of each task not due, and every suspension, resumption and finish.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from ssds.admission.request import PublicationWaiting, request_id
from ssds.derivation import (READY, Workflow, blocking_reports, collection_system, derive, resumption_waits,
                             transformation_of)
from ssds.ledger.qualification import Home

from .journal import Journal
from .requests import integration_due, integration_request, rerequest
from .schedule import NotIssuable, Task

#: Derivation's readiness and discharge states the table reads (§10.3, §10.4), as ``requests._DISCHARGED`` reads them
ANSWERED, READY_PROVISIONAL = "ANSWERED", "READY_PROVISIONAL"
_DISCHARGED = frozenset({"DISCHARGED", "DISCHARGED_PROVISIONAL"})
#: The eligibility table's outcomes (L9e-R6 (b))
FINISHED, RESUMED, KEPT = "finished", "resumed", "kept suspended"


@dataclass
class PassReport:
    """What one pass did and found (L9e-R2 step 5). ``resumed`` entries carry the attempt ``j`` handed to the route with
    the task, or None for a journal-only resumption of a task whose result is admitted (L9e-R6 (a), row 3)."""

    recovered: list[dict[str, Any]] = field(default_factory=list)
    suspended: list[dict[str, Any]] = field(default_factory=list)
    resumed: list[dict[str, Any]] = field(default_factory=list)
    kept: list[dict[str, Any]] = field(default_factory=list)
    finished: list[dict[str, Any]] = field(default_factory=list)
    not_due: list[dict[str, Any]] = field(default_factory=list)
    not_submittable: list[dict[str, Any]] = field(default_factory=list)
    submitted: dict[str, Any] | None = None
    next_tasks: list[dict[str, Any]] = field(default_factory=list)


class ServePass:
    """One Dispatcher pass over a scratch composition (L9e-R1). Never composed by the CLI's root (F1, R109)."""

    def __init__(self, home: Home, ledger_id: str, chain: Callable[[], Any], trees: Any, held: Callable[[], Any],
                 submit: Callable[[dict[str, Any]], Any], issued: Callable[[str], Any], *, ancestry: Any = None,
                 parents: Any = None) -> None:
        self.journal = Journal(home, ledger_id)
        self.chain, self.trees, self.held, self.submit, self.issued = chain, trees, held, submit, issued
        self.ancestry = ancestry  # the composition's commit-graph reader (R15)
        self.parents = parents  # its product-repository parent reader (R113); absent, R97's full fallback

    # -- the pass -------------------------------------------------------------------------------------------------

    def run(self) -> PassReport:
        report = PassReport()
        self._recover(report)
        workflow = self._workflow()
        open_ids = sorted(t["task_id"] for t in self.journal.open_tasks())
        intents = {t["task_id"]: t for t in self.journal.open_tasks()}
        for task_id in open_ids:
            self._step3(workflow, intents[task_id], report)
        self._submit(workflow, report)
        return report

    def _workflow(self) -> Workflow:
        return Workflow(derive(self.chain(), self.trees, ancestry=self.ancestry, parents=self.parents))

    # -- step 1: recovery (§22.4) -------------------------------------------------------------------------------------

    @staticmethod
    def _task_of(request: dict[str, Any]) -> str | None:
        envelope = (request.get("binding") or {}).get("envelope") if isinstance(request.get("binding"), dict) else None
        return envelope.get("task_id") if isinstance(envelope, dict) else None

    def _integrating(self) -> list[dict[str, Any]]:
        return [r for r in self.journal.undecided() if r.get("candidates") and self._task_of(r) is not None]

    def _recover(self, report: PassReport) -> None:
        for request in self._integrating():
            rid, task_id = request_id(request), self._task_of(request)
            try:
                decision = self.submit(request)  # identical bytes: the journal's own
            except PublicationWaiting as waiting:
                report.recovered.append({"request_id": rid, "task_id": task_id, "waiting": str(waiting)})
                continue
            self.journal.decided(rid)
            report.recovered.append({"request_id": rid, "task_id": task_id, "decision": decision.decision})
            self._finish_on_outcome(task_id, decision, report)

    # -- step 3: suspension, resumption and finishing --------------------------------------------------------------------

    def _step3(self, workflow: Workflow, intent: dict[str, Any], report: PassReport) -> None:
        task_id = intent["task_id"]
        request = next((r for r in workflow.coverage_requests.requests
                        if r.obligation.id == intent['obligation_id']), None)
        if request is not None and isinstance(request.frame, dict):
            workflow = workflow.request_workflow(request.frame['transformation'], request.obligation.id) or workflow
        suspended = task_id in self.journal.suspended()
        touched = False
        if not suspended:
            # (i) the trigger (L9e-R3): every blocking report no earlier SUSPENDED or RESUMED entry covers
            covered = self.journal.covered(task_id)
            uncovered = [r for r in blocking_reports(workflow, task_id) if r not in covered]
            if uncovered:
                self.journal.suspend(task_id, "blocking report", reports=uncovered)
                report.suspended.append({"task_id": task_id, "reports": uncovered})
                suspended = touched = True
            # (ii) re-suspension (L9e-R5), only when (i) did not act
            elif self.journal.resumed_before(task_id) and resumption_waits(workflow, task_id):
                self.journal.suspend(task_id, "re-suspended", reports=())
                report.suspended.append({"task_id": task_id, "reports": [], "re-suspended": True})
                return
        if suspended:
            # (iii) eligibility and resumption (L9e-R6), (i)'s suspension of this pass included
            if not resumption_waits(workflow, task_id):
                self._eligibility(workflow, intent, report)
            return
        if not touched:
            # (iv) finishing (L9e-R7), only for a running task none of (i) to (iii) touched
            self._finishing(workflow, intent, report)

    def _obligation(self, workflow: Workflow, intent: dict[str, Any]) -> Any:
        return next((o for o in workflow.obligations if o.id == intent["obligation_id"]), None)

    @staticmethod
    def _result(workflow: Workflow, task_id: str) -> str | None:
        s = workflow.s
        return next((r for r in s.of_kind("TASK_RESULT")
                     if ((s.record(r).get("binding") or {}).get("task") == task_id)), None)

    def _gone_or_answered(self, workflow: Workflow, o: Any) -> str | None:
        """Rows 1 and 2: the obligation no longer derived, or answered or discharged."""

        if o is None:
            return "its obligation is no longer derived"
        if workflow.readiness(o).state == ANSWERED \
                or workflow.discharge(o) in _DISCHARGED:
            return "its obligation is answered or discharged"
        return None

    def _stale(self, workflow: Workflow, o: Any, task_id: str) -> bool:
        """Row 4: the obligation's contract revision is no longer the envelope's (§11.2; F36)."""

        envelope = self.journal.envelope(task_id) or {}
        return workflow.contract_revision(o) != envelope.get("contract_revision")

    def _eligibility(self, workflow: Workflow, intent: dict[str, Any], report: PassReport) -> str:
        """L9e-R6 (b)'s table, its first row that holds, at the held head."""

        task_id = intent["task_id"]
        o = self._obligation(workflow, intent)
        why = self._gone_or_answered(workflow, o)  # rows 1 and 2
        if why is not None:
            return self._finish(task_id, why, report)
        if self._result(workflow, task_id) is not None:  # row 3: journal only; its held integration is released
            self.journal.resume(task_id, workflow, executes=False)  # no attempt is handed out (N4)
            report.resumed.append({"task_id": task_id, "attempt": None, "journal_only": True})
            return RESUMED
        if self._stale(workflow, o, task_id):  # row 4
            return self._finish(task_id, "its contract revision is no longer current", report)
        if workflow.coverage_requests.request_for(o) is not None:
            issued = self.issued(task_id)
            check = workflow.coverage_requests.launch_reader(o, issued.binding() if issued is not None else {})
            if not check['eligible']:
                report.kept.append({'task_id': task_id, 'waiting_on': check['reasons']})
                return KEPT
        if workflow.readiness(o).state in (READY, READY_PROVISIONAL):  # row 5
            attempt = self.journal.resume(task_id, workflow)
            report.resumed.append({"task_id": task_id, "attempt": attempt, "journal_only": False})
            return RESUMED
        report.kept.append({"task_id": task_id, "waiting_on": list(workflow.readiness(o).waiting_on)})  # row 6
        return KEPT

    def _finish(self, task_id: str, why: str, report: PassReport) -> str:
        if self._undecided_of(task_id):
            return KEPT  # F73: an integrating request waiting for Admission keeps the task open.
        self.journal.finished(task_id)
        report.finished.append({"task_id": task_id, "why": why})
        return FINISHED

    def _pending_x(self, workflow: Workflow, obligation_id: str, task_id: str) -> str | None:
        """``X``: the pending candidate (R98) of the task's obligation, over items and parts, or a ``CONTRACT``
        obligation's (R125), whose submitting result's binding names the task."""

        items = [*workflow.items.all, *(p for i in workflow.items.all for p in i.parts)]
        found = next((i.pending.transformation for i in items
                      if i.obligation.id == obligation_id and i.pending is not None), None)
        if found is None:
            candidate = workflow.contract_candidates.get(obligation_id)
            found = candidate.pending.transformation if candidate is not None and candidate.pending is not None else None
        if found is None:
            return None
        submitting = workflow.submitting_result(found)
        if submitting is None or (workflow.s.record(submitting).get("binding") or {}).get("task") != task_id:
            return None
        return found

    def _undecided_of(self, task_id: str) -> bool:
        return any(self._task_of(r) == task_id for r in self._integrating())

    def _finishing(self, workflow: Workflow, intent: dict[str, Any], report: PassReport) -> None:
        """L9e-R7: (b) non-current while running; (a) its work done, except (c) a ``HARNESS`` task on ``/3``."""

        task_id = intent["task_id"]
        o = self._obligation(workflow, intent)
        result = self._result(workflow, task_id)
        why = self._gone_or_answered(workflow, o)
        if why is None and result is None and self._stale(workflow, o, task_id):
            why = "its contract revision is no longer current"
        if why is not None:  # (b)
            self._finish(task_id, why, report)
            return
        if result is None or self._pending_x(workflow, intent["obligation_id"], task_id) is not None:
            return
        envelope = self.journal.envelope(task_id) or {}
        if envelope.get("route") == "HARNESS" and collection_system(workflow.s):
            return  # (c): Collector.complete decides when a /3 harness task's work is done
        self._finish(task_id, "its result is admitted and nothing of it is left to submit", report)  # (a)

    # -- step 4: submission (I6, R99, R125, F73) --------------------------------------------------------------------------

    def _submit(self, workflow: Workflow, report: PassReport) -> None:
        suspended = self.journal.suspended()
        s = workflow.s
        for intent in sorted(self.journal.open_tasks(), key=lambda t: t["task_id"]):
            task_id = intent["task_id"]
            if task_id in suspended or self._undecided_of(task_id):
                continue  # a suspended task submits nothing (L9e-R3); an undecided one is recovery's
            x = self._pending_x(workflow, intent["obligation_id"], task_id)
            if x is None:
                continue
            due = integration_due(workflow, x)
            if not due.due:
                report.not_due.append({"task_id": task_id, "transformation": x, "unmet": list(due.unmet)})
                continue
            issued = self.issued(task_id)
            if issued is None:  # no secret is journaled (SD-59): a lost credential is the live route's (F8)
                report.not_submittable.append({"task_id": task_id, "transformation": x,
                                               "why": "not submittable: no task binding held"})
                continue
            # X's candidate commit, the request's one candidate (§11.5 (3): "the candidate plus references"; R99)
            request = integration_request(issued, transformation_of(s, x).candidate, s.n, due.head)
            rid = self.journal.submitted(request)
            report.submitted = {"task_id": task_id, "transformation": x, "request_id": rid, "request": request}
            try:
                decision = self.submit(request)
            except PublicationWaiting as waiting:
                report.submitted["waiting"] = str(waiting)
                return
            self.journal.decided(rid)
            report.submitted["decision"] = decision.decision
            self._finish_on_outcome(task_id, decision, report)
            return  # at most one integrating request per pass: the next pass re-derives

    def _finish_on_outcome(self, task_id: str | None, decision: Any, report: PassReport) -> None:
        """F73: on Admission's outcome the task is finished; its obligation's next task, if any, is reported and not
        issued (issuing stays ``schedule.issue``'s)."""

        intent = next((t for t in self.journal.open_tasks() if t["task_id"] == task_id), None)
        if intent is None:
            return
        envelope = self.journal.envelope(task_id) or {}
        task = Task(task_id, intent["obligation_id"], "", envelope.get("role", ""),
                    envelope.get("contract_revision") or {}, tuple(intent.get("surfaces") or ()), intent.get("plan"))
        try:
            again = rerequest(self.journal, task, decision, self.chain(), self.trees, self.held(), self.ancestry,
                              self.parents)
        except NotIssuable as refused:  # finished; the head is not named, so nothing is read for a next task
            report.finished.append({"task_id": task_id, "why": "Admission's outcome is known", "next": str(refused)})
            return
        report.finished.append({"task_id": task_id, "why": "Admission's outcome is known"})
        if again is not None:
            report.next_tasks.append(again.to_json())


__all__ = ["PassReport", "ServePass"]
