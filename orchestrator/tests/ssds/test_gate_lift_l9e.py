"""Gate-lift plan §4.11, L9e: the Dispatcher's pass on scratch compositions (L9e-R1, the submitter L9e-R2, the
eligibility table's integration rows L9e-R6 (b) and finishing L9e-R7; tests T1, T5's integration cells and T6).

Every case runs the real ``Admission`` over a scratch ledger and a scratch product repository below TMPDIR, composed
with a real ``Publisher`` (L7e's ``Lifted``: L7d's ``Integrating`` over L3c's ``PlanLedger``), as an explicit scratch
composition does (R109). The producing task is issued through the Dispatcher's journal (``schedule.issue`` with the
fixture's ``Issuer``), and the pass (``ServePass``) is the submitter: no test calls ``integration_request`` and
``admit`` to integrate, except to compute the expected bytes. No real ledger is touched (F1): the real-ledger cell
composes ``shadow_boundary`` as the entry policy. Expected values come from the texts each test cites (the integration
design I6 and I11, R99, R125, F73, catalogue §9.1, §11.5 (3), §22.4, L9e-R2 and L9e-R7), never from the code under test.
"""

from __future__ import annotations

import dataclasses
import json
import unittest
from unittest import mock

from ssds.admission.engine import Admission, shadow_boundary
from ssds.admission.request import BoundaryRefused, PublicationWaiting, request_id
from ssds.content.git import commit_parents
from ssds.derivation import Workflow, derive
from ssds.dispatcher import Journal, ServePass, ready, would_issue
from ssds.dispatcher import issue as schedule_issue
from ssds.dispatcher.realize import Executor
from ssds.dispatcher.requests import integration_request
from ssds.ledger.read import read_chain

from . import test_gate_lift_l7e as l7e
from .test_gate_lift_l3c import ITEM_SLOTS  # noqa: F401  (the item result's slots, as L3c's)

NATIVE1 = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}


class Journaled:
    """The fixture's tasks issued through the Dispatcher's journal at the head (``schedule.issue``, F65), and the pass
    composed over the fixture's scratch composition (L9e-R1): ``chain`` is Admission's held head, ``submit`` its
    ``admit`` with a real ``Publisher``, ``issued`` the ``Issued`` this composition holds per task."""

    GOVERNS = NATIVE1

    def journal(self) -> Journal:
        return Journal(self.home, "demo")

    def held(self):
        return self.admission.qualification(read_chain(self.home.ledger_repository("demo"), "demo"))

    #: a fixture whose shortcut issues a task for an obligation derivation does not find ``READY`` (L7e's
    #: ``AdoptingX``) writes the journal's three entries itself, in ``schedule.issue``'s order (F65)
    UNREADY_ISSUE = False

    def issue_for(self, o, contract=None, route="HARNESS"):
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        held = self.admission.qualification(chain)
        found = [t for t in ready(chain, self.trees, held) if t.obligation_id == o.id]
        if not found and self.UNREADY_ISSUE:
            from ssds.dispatcher import task_id as task_id_of

            journal, tid = self.journal(), task_id_of(o.id, held.head)
            journal.intent(tid, o.id, held.head, held.head_digest)
            issued = self.issuer.issue(task_id=tid, obligation_id=o.id, role=o.holder,
                                       contract_revision=contract or self.w().contract_revision(o),
                                       governs=self.GOVERNS, route=route, issued_at_position=held.head)
            journal.issued(tid, issued.binding())
            journal.handed(tid)
        else:
            (task,) = found
            if contract is not None:
                task = dataclasses.replace(task, contract_revision=contract)
            issued = schedule_issue(self.journal(), self.issuer, task, held, governs=self.GOVERNS, route=route,
                                    workflow=Workflow(derive(chain, self.trees)))
        self.issued = [*getattr(self, "issued", []), issued]
        return issued

    def bindings(self) -> dict:
        return {i.envelope["task_id"]: i for i in getattr(self, "issued", [])}

    def serve(self, admission: Admission | None = None, issued=None) -> ServePass:
        admission = admission if admission is not None else self.composed()
        held_issued = self.bindings() if issued is None else issued
        return ServePass(self.home, "demo", admission.held_head, self.trees,
                         lambda: admission.qualification(admission.held_head()), admission.admit, held_issued.get,
                         ancestry=self.graph, parents=commit_parents(self.product))

    def open_ids(self) -> set[str]:
        return {t["task_id"] for t in self.journal().open_tasks()}

    def kinds(self, task_id: str | None = None) -> list[str]:
        return [e["kind"] for e in self.journal().entries() if task_id is None or e.get("task_id") == task_id]


class Pass(Journaled, l7e.Lifted):
    """L7e's ``Lifted``, its item task issued through the journal."""

    def setUp(self) -> None:
        super().setUp()
        self.t = self.task.envelope["task_id"]

    def expected_request(self) -> dict:
        """The request the explicit composition would submit at the head (I6, R99): from the same ``Issued``, ``X``
        and head."""

        s = self.workflow().s
        return integration_request(self.task, self.cand, s.n, s.h.head(s.n))


# -- T1: the submitter (L9e-R2) ----------------------------------------------------------------------------------------

class Submitter(Pass):
    def test_due_one_pass_submits_exactly_the_request_and_finishes_the_task(self) -> None:
        """I6, R99: due, the pass submits ``integration_request(issued, X, n, head)``; Admission accepts; ``B_n ->
        C_n`` lands; the journal has ``REQUEST`` then ``DECIDED``; F73: the task is finished."""

        self.review()
        b = self.head()
        expected = self.expected_request()
        admission = self.composed()
        report = self.serve(admission).run()
        self.assertEqual(report.submitted["request"], expected, "byte-equal to the explicit composition's request")
        self.assertEqual(json.dumps(report.submitted["request"], sort_keys=True),
                         json.dumps(expected, sort_keys=True))
        self.assertEqual(report.submitted["decision"], "ACCEPT")
        n = self.last().position
        self.assertEqual(self.bodies()[n]["admission"]["integrates"], self.x)
        self.assertEqual(admission.publisher.swaps[-1][1:], (b, self.cand, True), "B_n -> C_n landed")
        self.assertEqual(self.ref(), self.cand)
        tail = [e["kind"] for e in self.journal().entries()][-3:]
        self.assertEqual(tail, ["REQUEST", "DECIDED", "FINISHED"])
        self.assertEqual(self.journal().undecided(), [])
        self.assertNotIn(self.t, self.open_ids(), "FINISHED (F73)")

    def test_not_due_with_review_open(self) -> None:
        """I6: ``REVIEW(X)`` open: no ``REQUEST`` is journaled, and the report names ``review``."""

        report = self.serve().run()
        self.assertIsNone(report.submitted)
        self.assertNotIn("REQUEST", self.kinds())
        (entry,) = report.not_due
        self.assertEqual((entry["task_id"], entry["transformation"]), (self.t, self.x))
        self.assertIn("review", entry["unmet"])
        self.assertIn(self.t, self.open_ids(), "a task with a submittable X is not finished (L9e-R7 (a))")

    def test_one_submission_per_pass_the_second_on_the_next(self) -> None:
        """L9e-R2 step 4: two tasks due, one submission per pass, in task-id order; the second on the next pass, after
        re-derivation. A stubbed-derivation cell: the fixture has one item, so a second journaled task is given a due
        ``X`` by stubbing the two derivation reads (``integration_due`` and the pending-candidate lookup) and Admission's
        answer; the order and the count are the pass's own."""

        journal = self.journal()
        journal.intent("task-zz", self.o.id, 0, "sha256:" + "0" * 64)  # its envelope is the item task's
        journal.issued("task-zz", self.task.binding())
        journal.handed("task-zz")
        submits = []
        serve = self.serve(issued={**self.bindings(), "task-zz": self.task})
        serve.submit = lambda request: (submits.append(request), mock.Mock(decision="ACCEPT"))[1]
        due = mock.Mock(due=True, unmet=())
        with mock.patch.object(ServePass, "_pending_x", lambda s, w, o, t: self.x if t in (self.t, "task-zz") else None), \
                mock.patch("ssds.dispatcher.serve.integration_due", lambda w, x: due), \
                mock.patch("ssds.dispatcher.serve.rerequest", lambda journal, task, *a: journal.finished(task.task_id)):
            due.head = self.head()
            first = serve.run()
            self.assertEqual((len(submits), first.submitted["task_id"]), (1, self.t), "one, in task-id order")
            second = serve.run()
            self.assertEqual((len(submits), second.submitted["task_id"]), (2, "task-zz"), "the next pass")
            self.assertIsNone(serve.run().submitted)

    def test_no_issued_held_is_reported_not_submitted(self) -> None:
        """L9e-R2: with no ``Issued`` held for the task, nothing is submitted; it is reported; no secret is journaled
        (SD-59)."""

        self.review()
        report = self.serve(issued={}).run()
        self.assertIsNone(report.submitted)
        (entry,) = report.not_submittable
        self.assertEqual((entry["task_id"], entry["why"]), (self.t, "not submittable: no task binding held"))
        self.assertNotIn("REQUEST", self.kinds())
        self.assertIn(self.t, self.open_ids())

    def test_publication_waiting_leaves_it_undecided_then_resubmits_identical_bytes(self) -> None:
        """§22.4, L9e-R2 step 1: ``PublicationWaiting`` leaves the request undecided; the next pass resubmits it in
        identical bytes and records its decision."""

        self.review()
        admission = self.composed()
        sent = []
        real = admission.admit

        def waiting(request):
            sent.append(json.dumps(request, sort_keys=True))
            raise PublicationWaiting("the publication effect is pending")

        serve = self.serve(admission)
        serve.submit = waiting
        report = serve.run()
        self.assertIn("waiting", report.submitted)
        (journaled,) = self.journal().undecided()
        self.assertIn(self.t, self.open_ids())

        def recorded(request):
            sent.append(json.dumps(request, sort_keys=True))
            return real(request)

        serve.submit = recorded
        again = serve.run()
        self.assertEqual(sent[0], sent[1], "resubmitted in identical bytes")
        self.assertEqual(sent[1], json.dumps(journaled, sort_keys=True))
        self.assertEqual(again.recovered[0]["decision"], "ACCEPT")
        self.assertIn({"task_id": self.t, "why": "Admission's outcome is known"}, again.finished,
                      "recovery finishes its task through rerequest (F73), not step 3's R7 (a)")
        self.assertIsNone(again.submitted, "the recovered request is not submitted a second time")
        self.assertEqual(self.journal().undecided(), [])
        self.assertNotIn(self.t, self.open_ids())

    def test_crash_after_journaling_recovery_resubmits_identical_bytes(self) -> None:
        """§22.4: a crash after ``submitted`` and before ``admit``: recovery resubmits identical bytes. The expected
        request takes its base from the journaled one (the head the pass read); the due cell checks the bytes at the
        head independently."""

        self.review()
        admission = self.composed()

        class Crashed(Exception):
            pass

        def crash(request):
            raise Crashed

        serve = self.serve(admission)
        serve.submit = crash
        with self.assertRaises(Crashed):
            serve.run()
        (journaled,) = self.journal().undecided()
        sent = []
        real = admission.admit
        serve.submit = lambda request: (sent.append(request), real(request))[1]
        report = serve.run()
        self.assertEqual(sent, [journaled])
        self.assertEqual(json.dumps(sent[0], sort_keys=True), json.dumps(self.expected_request_at(journaled),
                                                                          sort_keys=True))
        self.assertEqual(report.recovered[0]["decision"], "ACCEPT")
        self.assertIn({"task_id": self.t, "why": "Admission's outcome is known"}, report.finished)
        self.assertNotIn(self.t, self.open_ids())

    def expected_request_at(self, journaled: dict) -> dict:
        return integration_request(self.task, self.cand, journaled["base_position"], journaled["base_commit"])

    def test_merit_reject_finishes_and_reports_the_next_task(self) -> None:
        """F73: a merit ``REJECT``: the task is finished, and ``rerequest``'s next task for its obligation is
        reported, not issued. The merit refusal is forced by mocking Admission's ``step8_codes`` (L7d's
        ``StalePending`` pattern, F35)."""

        self.review()
        with mock.patch("ssds.admission.engine.step8_codes", return_value={"REGRESSION"}):  # a merit refusal (F35)
            report = self.serve().run()
        self.assertEqual(report.submitted["decision"], "REJECT")
        self.assertNotIn(self.t, self.open_ids())
        issued_before = self.kinds().count("ISSUED")
        expected = [t.to_json() for t in ready(read_chain(self.ledger, "demo"), self.trees, self.held())
                    if t.obligation_id == self.o.id]
        self.assertEqual(report.next_tasks, expected)
        self.assertTrue(expected, "the obligation's next iteration is READY")
        self.assertEqual(self.kinds().count("ISSUED"), issued_before, "reported, not issued")

    def test_a_real_ledger_refuses_at_the_entry_policy(self) -> None:
        """F1: a pass composed with ``shadow_boundary`` as its entry policy refuses with ``BoundaryRefused``, and the
        ledger gains nothing."""

        self.review()
        admission = self.composed()
        admission.entry_policy = shadow_boundary
        before = [e.digest for e in self.entries()]
        with self.assertRaises(BoundaryRefused):
            self.serve(admission).run()
        self.assertEqual([e.digest for e in self.entries()], before, "the ledger is unchanged")

    def test_a_task_that_did_not_submit_x_does_not_integrate_it(self) -> None:
        """L9e-R2 step 4: ``Workflow.submitting_result(X)``'s binding must name the task. Another task holding ``o``
        while ``X`` is pending (journaled directly, in ``schedule.issue``'s order, after the producer finished)
        submits nothing."""

        self.review()
        journal = self.journal()
        journal.finished(self.t)
        journal.intent("task-zz", self.o.id, 0, "sha256:" + "0" * 64)
        journal.issued("task-zz", self.task.binding())
        journal.handed("task-zz")
        self.assertTrue(self.due().due, "X is pending and due")
        report = self.serve(issued={"task-zz": self.task}).run()
        self.assertIsNone(report.submitted)
        self.assertNotIn("REQUEST", self.kinds())
        self.assertIn("task-zz", self.open_ids())

    def test_executor_recover_leaves_an_integrating_request_alone(self) -> None:
        """L9e-R2's recovery ownership: ``Executor.recover`` skips an integrating request (candidates non-empty), so
        it is resubmitted, and its task finished, only by the pass."""

        self.review()
        journal = self.journal()
        journal.submitted(self.expected_request())
        sent = []
        executor = Executor(self.home, "demo", lambda: read_chain(self.ledger, "demo"), self.trees, {},
                            lambda request: sent.append(request), governs=NATIVE1)
        executor.recover()
        self.assertEqual(sent, [])
        self.assertEqual(len(self.journal().undecided()), 1, "left undecided for the pass")


class AdoptingNever(Journaled, l7e.AdoptingX):
    """I11: an adopting ``X`` is never submitted by the pass; the report names ``adoption``. L7e's fixture issues its
    task for an item not ``READY`` (its revision is no longer the accepted one), so the journal's entries are written
    in ``schedule.issue``'s order (``UNREADY_ISSUE``)."""

    UNREADY_ISSUE = True

    def test_adopting_x_is_reported_not_submitted(self) -> None:
        self.submit_adopting()
        report = self.serve().run()
        self.assertIsNone(report.submitted)
        self.assertNotIn("REQUEST", self.kinds())
        (entry,) = [e for e in report.not_due if e["transformation"] == self.x]
        self.assertIn("adoption", entry["unmet"])


for _name in [n for n in vars(l7e.AdoptingX) if n.startswith("test_")]:
    setattr(AdoptingNever, _name, None)  # L7e's own cases run in their module


# -- shared helpers for a bound report and a human's coordination decision ---------------------------------------------------

class Reports:
    """A report bound to a task, admitted through signed Admission, and a human's resolution of its ``COORDINATE``."""

    REASONS = {"BLOCKER": ["ENVIRONMENT"], "HUMAN_QUESTION": ["DECISION_NEEDED"]}

    def bound(self, kind: str, issued, *, attempt: int = 1, **fields) -> dict:
        from ._fixtures import record
        from ssds.ledger.read import with_id

        self.raised_reports = getattr(self, "raised_reports", 0) + 1
        rec = record(kind, target={"units": ["records"]}, reason=self.REASONS[kind],
                     fields={"materiality": "MATERIAL", **fields})
        rec = with_id({**rec, "actor": f"agent:{issued.envelope['task_id']}/{attempt}", "actor_class": "AGENT",
                       "provenance": {"attempt": attempt, "harness": f"fixture-{self.raised_reports}"}})
        rec = self.bind(rec, issued, keep_actor=True)
        got = self.put_records(self.signed(issued, [rec]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return rec

    def human_records(self, records, objects=None):
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(list(records), base_position=len(self.entries()) - 1, objects=dict(objects or {}))
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.put_records(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return got

    def resolve(self, rid: str, outcome: str = "RESOLVE_LOCAL") -> dict:
        from ._fixtures import record
        from ssds.ledger.read import with_id

        rec = with_id({**record("COORDINATION_DECISION", target={"records": [rid]}, outcome=outcome,
                                actor=self.human(), fields={"tasks": []}),
                       "provenance": {"harness": f"decision-{rid[7:19]}"}})
        self.human_records([rec])
        return rec

    def put_records(self, request):
        return self.admit(request)


# -- T6: finishing (L9e-R7) and T5's integration rows (L9e-R6 (b)) ------------------------------------------------------------

class Finishing(Reports, Pass):
    UNREADY_ISSUE = True

    def nopass_in_scope(self):
        """L7d's ``review`` with ``NO_PASS`` and one finding inside the item's write scope (catalogue §13.7: in scope,
        so the item re-dispatches rather than routing to its principal)."""

        from ._fixtures import record
        from ._scenario import content
        from ssds.derivation.frames import frame_of
        from ssds.derivation import transformation_of
        from .test_gate_lift_l3c import REF

        (review_o,) = [o for o in self.w().obligations if o.kind == "REVIEW"
                       and o.target.get("transformation") == self.x]
        reviewer = self.issue_for(review_o)
        s = self.derive().s
        frame = frame_of(s, transformation_of(s, self.x))
        basis = [content("plan.work.item", s.view.rev("plan.work.item"))] + \
            [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        verdict = self.bind(record("REVIEW", target={"transformation": self.x}, outcome="NO_PASS",
                                   frame={"transformation": self.x}, basis=basis), reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": {"claims": [{"claim": REF}], "findings": [
                                   {"finding": REF, "materiality": "ROUTINE", "units": ["records"]}]}}), reviewer)
        decision = self.admit(self.signed(reviewer, [verdict, own]))
        self.assertEqual(decision.decision, "ACCEPT", decision)

    def test_a_no_pass_review_finishes_the_implementer_task_and_k_plus_1_is_issuable(self) -> None:
        """L9e-R7 (a); F73's mechanical retry "when a task finishes": after a NO-PASS review of ``X`` the task's work
        is done; finished, its obligation's next iteration ``(o, k+1)`` is in ``would_issue``."""

        self.nopass_in_scope()
        self.assertEqual(self.workflow().items.of(self.o.id).route.route, "re-dispatch")
        self.assertIsNone(self.workflow().items.of(self.o.id).pending, "X has ended")
        chain = read_chain(self.ledger, "demo")
        self.assertEqual([t for t in would_issue(chain, self.trees, self.held(), self.journal().open_tasks())
                          if t.obligation_id == self.o.id], [], "while the task is open, nothing for o")
        report = self.serve().run()
        self.assertIn(self.t, [f["task_id"] for f in report.finished])
        self.assertNotIn(self.t, self.open_ids())
        (again,) = [t for t in would_issue(chain, self.trees, self.held(), self.journal().open_tasks())
                    if t.obligation_id == self.o.id]
        self.assertNotEqual(again.task_id, self.t)

    def test_a_records_only_results_task_is_finished(self) -> None:
        """L9e-R7 (a): the reviewer task's records-only result admitted, nothing of it to submit."""

        self.review()
        reviewer = self.issued[-1].envelope["task_id"]
        self.assertNotEqual(reviewer, self.t)
        report = self.serve().run()
        self.assertIn(reviewer, [f["task_id"] for f in report.finished])

    def test_a_task_with_an_undecided_integrating_request_is_not_finished(self) -> None:
        """L9e-R7 (a)'s third condition: an undecided journaled integrating request of the task keeps it open."""

        self.nopass_in_scope()
        self.journal().submitted(self.expected_request())
        serve = self.serve()

        def waiting(request):
            raise PublicationWaiting("pending")

        serve.submit = waiting
        report = serve.run()
        self.assertNotIn(self.t, [f["task_id"] for f in report.finished])
        self.assertIn(self.t, self.open_ids())


class DeclineEnds(Reports, Pass):
    """T3's ``DECLINE`` "or ends" half (catalogue §15.5, read through L9e-R6's table, row 1), on ``/1``: a suspended
    review task, its ``BLOCKER`` declined, whose ``REVIEW(X)`` is no longer derived (``X`` ended by an own-unit move,
    R98's end 3) is finished."""

    UNREADY_ISSUE = True

    def test_declined_then_its_obligation_gone_finishes(self) -> None:
        from ssds.content import read_tree

        (review_o,) = [o for o in self.workflow().obligations if o.kind == "REVIEW"
                       and o.target.get("transformation") == self.x]
        reviewer = self.issue_for(review_o)
        r = reviewer.envelope["task_id"]
        b = self.bound("BLOCKER", reviewer, blocking=True)
        self.assertEqual(self.serve().run().suspended, [{"task_id": r, "reports": [b["id"]]}])
        self.resolve(b["id"], "DECLINE")
        self.move_head("records.md", read_tree(self.product, self.cand)["records.md"].data.decode())
        self.assertNotIn(review_o.id, {o.id for o in self.workflow().obligations}, "REVIEW(X) is gone")
        report = self.serve().run()
        self.assertEqual(report.resumed, [])
        self.assertIn({"task_id": r, "why": "its obligation is no longer derived"}, report.finished)


class AnsweredWhileWaiting(Reports, Pass):
    """T5's B1 cell (row 2): a suspended review task whose ``REVIEW`` is answered by an authenticated human's judgment
    on its target (Manual §10.3) is finished, not kept suspended for good."""

    UNREADY_ISSUE = True

    def test_a_human_review_answers_it(self) -> None:
        from ._fixtures import record
        from ._scenario import content
        from ssds.derivation.frames import frame_of
        from ssds.derivation import transformation_of

        (review_o,) = [o for o in self.workflow().obligations if o.kind == "REVIEW"
                       and o.target.get("transformation") == self.x]
        reviewer = self.issue_for(review_o)
        r = reviewer.envelope["task_id"]
        b = self.bound("BLOCKER", reviewer, blocking=True)
        self.serve().run()
        self.assertIn(r, self.journal().suspended())
        s = self.derive().s
        frame = frame_of(s, transformation_of(s, self.x))
        basis = [content("plan.work.item", s.view.rev("plan.work.item"))] + \
            [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        verdict = record("REVIEW", target={"transformation": self.x}, outcome="PASS", actor=self.human(),
                         frame={"transformation": self.x}, basis=basis)
        self.human_records([verdict])
        w = self.workflow()
        self.assertEqual(w.readiness(review_o).state, "ANSWERED", "answered on its target by a human")
        self.resolve(b["id"])
        report = self.serve().run()
        self.assertEqual(report.resumed, [])
        self.assertIn({"task_id": r, "why": "its obligation is answered or discharged"}, report.finished)


class Discharged(Reports, Pass):
    """T5's "Discharged: finished" (L9e-R6 (b), row 2's discharge half; also L9e-R7 (b)): an item obligation stays
    derived while discharged (its route ``discharged``, ``items.py``). A suspended item task whose ``X`` is
    integrated meanwhile by the explicit scratch composition (L7e's ``submit``) is finished by row 2, before row 3
    would resume it journal-only."""

    def test_a_suspended_tasks_obligation_discharged_finishes_it(self) -> None:
        self.review()
        b = self.bound("BLOCKER", self.task, blocking=True)
        self.assertEqual(self.serve().run().suspended, [{"task_id": self.t, "reports": [b["id"]]}])
        got = self.submit(self.composed())
        self.assertEqual(got.decision, "ACCEPT", got)
        w = self.workflow()
        self.assertIn(self.o.id, {o.id for o in w.obligations}, "still derived")
        self.assertIn(w.discharge(self.o), ("DISCHARGED", "DISCHARGED_PROVISIONAL"))
        self.assertNotEqual(w.readiness(self.o).state, "ANSWERED", "discharged, not answered")
        self.resolve(b["id"])
        report = self.serve().run()
        self.assertEqual(report.resumed, [])
        self.assertEqual(report.finished, [{"task_id": self.t, "why": "its obligation is answered or discharged"}])


class AdmittedResultRevisionChanged(Reports, Pass):
    """T5's R-N3 cell (L9e-R6 (b), row 3 before row 4): a suspended task with an admitted result and a pending ``X``,
    after an R1 tightening (an absorbed budget tightening, §13.4), is resumed journal-only, not finished;
    ``REVALIDATE(x)`` is derived; no integrating request is due until the re-attestation ``x2`` exists (I3); then
    exactly one request is submitted, bound to the task's envelope (I6)."""

    UNREADY_ISSUE = True

    def submission(self, issued, files=None, slots=None):
        """The item result carrying a ``content`` entry on the item revision it binds, so an amendment stales it (L4e's
        ``AtAdmission.with_item_entry``)."""

        from ._scenario import content
        from ssds.ledger.read import with_id

        result, x = super().submission(issued, files, slots)
        rev = self.derive().s.view.rev("plan.work.item")
        return self.bind(with_id({**result, "basis": [content("plan.work.item", rev)]}), issued), x

    def test_resumed_journal_only_then_one_request_after_x2(self) -> None:
        from ._fixtures import commit
        from .test_gate_lift_l3c import PLAIN
        from .test_lint import plan_text
        from ssds.derivation import current_result
        from ssds.dispatcher.requests import integration_due

        b = self.bound("BLOCKER", self.task, blocking=True)
        self.serve().run()
        self.assertIn(self.t, self.journal().suspended())
        envelope_revision = self.journal().envelope(self.t)["contract_revision"]
        (self.product / "plans/work.md").write_text(plan_text(PLAIN.replace("budget = 3", "budget = 2")))
        self.admission.absorb(self.entries(), commit(self.product, "an R1 tightening of the budget"))
        w = self.workflow()
        self.assertNotEqual(w.contract_revision(self.o), envelope_revision, "row 4's condition holds")
        (revalidate,) = [o for o in w.obligations if o.kind == "REVALIDATE"]
        self.resolve(b["id"])
        report = self.serve().run()
        self.assertEqual(report.resumed, [{"task_id": self.t, "attempt": None, "journal_only": True}])
        self.assertEqual([e["attempt"] for e in self.journal().entries() if e["kind"] == "RESUMED"], [None],
                         "a journal-only resumption records no attempt (N4)")
        self.assertEqual(self.journal().current_attempt(self.t), 1)
        self.assertNotIn(self.t, [f["task_id"] for f in report.finished], "not finished: row 3 precedes row 4")
        self.assertIn(self.t, self.open_ids())
        self.assertFalse(integration_due(self.workflow(), self.x).due, "not due before x2")
        self.assertIsNone(report.submitted)
        reattesting = self.issue_for(revalidate)
        target = {**self.result["target"], "task": reattesting.envelope["task_id"]}
        x2 = self.submission_of(target, reattesting)
        got = self.admit(self.signed(reattesting, [x2]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(current_result(self.derive().s, self.x), x2["id"])
        self.review()
        report = self.serve().run()
        self.assertEqual(report.submitted["task_id"], self.t)
        self.assertEqual(report.submitted["decision"], "ACCEPT", report.submitted)
        self.assertEqual(report.submitted["request"]["binding"]["envelope"], self.task.envelope,
                         "bound to the task's envelope")
        requests = [e for e in self.journal().entries() if e["kind"] == "REQUEST"]
        self.assertEqual(len(requests), 1, "exactly one request")
        self.assertNotIn(self.t, self.open_ids())

    def submission_of(self, target: dict, issued) -> dict:
        from ._scenario import content
        from ssds.ledger.read import with_id

        rev = self.derive().s.view.rev("plan.work.item")
        rec = with_id({**self.result, "target": target, "basis": [content("plan.work.item", rev)]})
        return self.bind(rec, issued)


# -- the /3 collection fixture: handoff, the held integration, the harness exclusion (L9e-R3, R6, R7 (c)) ---------------------

from . import test_gate_lift_l8l_admission as l8l  # noqa: E402


class Collection3(Reports, Journaled, l8l.DispatcherCollection):
    """L8l's signed ``/3`` collection fixture (a ``CONTRACT`` task on the harness route, a real ``Publisher``, the
    Dispatcher's ``Collector``)."""

    GOVERNS = {"mode": "NATIVE", "ruleset": "ssds-rules/3"}
    UNREADY_ISSUE = True

    def put_records(self, request):
        return self.put(request, set_ref=False)

    def answer_all(self, rid: str) -> None:
        """A blocking question's decisions in force on ``/3`` (R189): its attention answered and its ``COORDINATE``
        escalated, the escalation acknowledged."""

        from ._fixtures import record
        from .test_gate_lift_l8m_admission import stored
        from ssds.derivation import resumption_waits

        w = self.wf()
        (attention,) = [o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and o.target == {"report": rid}]
        digest, objects = stored({"answer": f"answered {rid[7:15]}"})
        self.human_records([record("HUMAN_DECISION", target={"obligation": attention.id}, outcome="ANSWER",
                                   actor=self.human(), fields={"content_ref": {"digest": digest}})], objects)
        if any(o.kind == "COORDINATE" and o.target == {"report": rid} for o in self.wf().obligations):
            escalate = self.resolve(rid, "ESCALATE")
            (e,) = [o for o in self.wf().obligations if o.target == {"escalated": escalate["id"]}]
            self.human_records([record("HUMAN_DECISION", target={"obligation": e.id}, outcome="ACKNOWLEDGE",
                                       actor=self.human())])

    def serve(self, admission=None, issued=None):
        admission = admission if admission is not None else self.composed(set_ref=False)
        return super().serve(admission, issued)

    def test_handoff_refused_while_suspended_then_the_same_workspace(self) -> None:
        """L9e-R3: ``Collector.handoff`` refuses a suspended task; L9e-R6 (a): the new attempt's workspace is the one
        bound to the envelope (``collection.py``'s stored workspace)."""

        from ssds.dispatcher.collection import CollectionRefused

        collector, _, issued, handoff = self.issue_workspace(self.o)
        t = issued.envelope["task_id"]
        q = self.bound("HUMAN_QUESTION", issued, blocking=True)
        report = self.serve(issued={t: issued}).run()
        self.assertEqual(report.suspended, [{"task_id": t, "reports": [q["id"]]}])
        with self.assertRaisesRegex(CollectionRefused, "suspended"):
            collector.handoff(self.state(), t)
        self.answer_all(q["id"])
        report = self.serve(issued={t: issued}).run()
        self.assertEqual(report.resumed, [{"task_id": t, "attempt": 2, "journal_only": False}])
        self.assertEqual(collector.handoff(self.state(), t), handoff, "the same workspace")

    def test_the_held_integration_is_released_by_a_journal_only_resumption(self) -> None:
        """L9e-R3: a suspended task's integration is held although ``integration_due`` holds; L9e-R6 (b) row 3: its
        result admitted, the resumption hands out no attempt and releases it; R125: the request claims nothing."""

        from .test_gate_lift_l3d import CAUSE
        from ssds.dispatcher.requests import integration_due

        result, x, cand, issued = self.pending_x()
        t = issued.envelope["task_id"]
        q = self.bound("HUMAN_QUESTION", issued, blocking=True)
        got, verdict = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})
        self.assertEqual(got.refused, (), got)
        self.assertTrue(integration_due(self.wf(), x).due)
        report = self.serve().run()
        self.assertEqual(report.suspended, [{"task_id": t, "reports": [q["id"]]}])
        self.assertIsNone(report.submitted, "held while suspended")
        self.assertNotIn("REQUEST", self.kinds())
        self.assertTrue(integration_due(self.wf(), x).due, "although integration_due holds")
        self.answer_all(q["id"])
        report = self.serve().run()
        self.assertEqual(report.resumed, [{"task_id": t, "attempt": None, "journal_only": True}])
        resumed = [e for e in self.journal().entries() if e["kind"] == "RESUMED" and e["task_id"] == t]
        self.assertEqual([e["attempt"] for e in resumed], [None], "no attempt is handed out, none recorded (N4)")
        self.assertEqual(self.journal().current_attempt(t), 1, "catalogue §10.3: an attempt is one execution")
        self.assertEqual(report.submitted["task_id"], t)
        self.assertEqual(report.submitted["request"]["claims"], [], "R125")
        self.assertEqual(report.submitted["decision"], "ACCEPT", report.submitted)
        self.assertEqual(self.section()["integrates"], x)
        self.assertNotIn(t, self.open_ids())

    def test_a_harness_tasks_admitted_result_waits_for_the_collector(self) -> None:
        """L9e-R7 (c): on ``/3`` (a) does not finish a ``HARNESS`` task; ``Collector.complete`` does."""

        from .test_gate_lift_l7f import CLAIMS

        collector, _, issued, handoff = self.issue_workspace(self.o)
        t = issued.envelope["task_id"]
        req, result, *_ = self.principal(self.o, files=self.contracted(), slots=CLAIMS, decision=None,
                                         outcome="BLOCKED", issued=issued)
        self.assertIn(result["id"], self.put(req).admitted)
        report = self.serve(issued={t: issued}).run()
        self.assertNotIn(t, [f["task_id"] for f in report.finished], "not finished by (a)")
        self.assertIn(t, self.open_ids())
        for path, contents in self.contracted().items():
            (handoff.workspace.root / path).write_text(contents + "\nCollected.\n")
        from dataclasses import replace

        collector.complete(replace(self.composed(set_ref=False), publisher=collector.publisher), result["id"])
        self.assertNotIn(t, self.open_ids(), "Collector.complete finishes it")


for _name in [n for n in dir(l8l.DispatcherCollection) if n.startswith("test_")]:
    if _name not in vars(Collection3):
        setattr(Collection3, _name, None)  # L8l's own cases run in their module


class StateNames(unittest.TestCase):
    def test_the_passs_state_literals_are_derivations(self) -> None:
        """``dispatcher.serve`` may not import ``derivation.workflow`` (fitness F11): its readiness and discharge
        literals equal derivation's own."""

        from ssds.derivation import workflow
        from ssds.dispatcher import serve

        self.assertEqual((serve.ANSWERED, serve.READY_PROVISIONAL), (workflow.ANSWERED, workflow.READY_PROVISIONAL))
        self.assertEqual(serve._DISCHARGED, {workflow.DISCHARGED, workflow.DISCHARGED_PROVISIONAL})


if __name__ == "__main__":
    unittest.main()
