"""Gate-lift plan §4.11, L9e: suspension, resumption and the new attempt through the Dispatcher's pass (L9e-R3 to
L9e-R6; tests T2, T3, T4, T5's attempt cells and T7).

The signed cells run on L8m's ``Ledger`` fixtures (L3c's ``PlanLedger`` on ``ssds-rules/1``, or on ``ssds-rules/3``
through a signed fixture genesis, R181): the item task is issued through the Dispatcher's journal (``schedule.issue``),
every report is a record bound to that task and admitted through signed Admission (signed by the task's credential),
every human answer is a human's signed request, and the pass (``ServePass``) runs over that composition. These ledgers
carry no candidate, so the pass submits nothing here; the integration cells are in ``test_gate_lift_l9e``. Cells
marked **FX** are derivation-only: the pass over a ``Scenario`` chain (a loss boundary, an upheld challenge, an R1
tightening and its re-attestation, which signed fixtures here cannot reach), with the journal on a real SSDS home.
Expected values come from the texts each test cites (Manual §15.2, §15.3, §10.3; catalogue §10.3, §13, §15.5; F67;
R189, R193, SD-212, SD-219; S-20; the model cases in ``cases_gl_attention.py``), never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation import Workflow, blocking_reports, resumption_waits
from ssds.dispatcher import ServePass, issuable, ready
from ssds.ledger.read import L8KN_RULESET, read_chain, with_id

from . import test_gate_lift_l8m_admission as adm
from ._fixtures import record
from .test_gate_lift_l9e import Journaled

REASONS = {"BLOCKER": ["ENVIRONMENT"], "HUMAN_QUESTION": ["DECISION_NEEDED"], "AMENDMENT_REQUEST": ["SCOPE_DEVIATION"],
           "FINDING": ["ANOMALY"], "CHALLENGE": ["AUTHORITY_DEFECT"]}


class Signed(Journaled):
    """The item task issued through the journal on an accepted plan, its bound reports and the pass."""

    ROUTE = "HARNESS"

    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.o = self.item_obligation()
        self.task = self.issue_for(self.o, route=self.ROUTE)
        self.t = self.task.envelope["task_id"]
        self.reports = 0

    def serve(self, issued=None) -> ServePass:
        return ServePass(self.home, "demo", lambda: read_chain(self.home.ledger_repository("demo"), "demo"),
                         self.trees, self.held, self.admit, (self.bindings() if issued is None else issued).get)

    def bound(self, kind: str, *, issued=None, attempt: int = 1, materiality: str = "MATERIAL", target=None,
              admit: bool = True, frame="ADMITTED", **fields) -> dict:
        """A report of ``kind`` bound to the task (``issued``, default the item task), by its attempt ``attempt``'s
        actor (catalogue §25.1's ``agent:<task>/<j>``) with ``provenance.attempt`` ``j``, admitted through signed
        Admission."""

        issued = issued or self.task
        self.reports += 1
        extra = {} if kind == "CHALLENGE" else {"materiality": materiality}
        rec = record(kind, target=target or {"units": ["records"]}, reason=REASONS[kind], frame=frame,
                     fields={**extra, **fields})
        rec = with_id({**rec, "actor": f"agent:{issued.envelope['task_id']}/{attempt}", "actor_class": "AGENT",
                       "provenance": {"attempt": attempt, "harness": f"fixture-{self.reports}"}})
        rec = self.bind(rec, issued, keep_actor=True)
        if admit:
            got = self.admit(self.signed(issued, [rec]))
            self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return rec

    def anchor(self) -> dict:
        return self.raised("FINDING", materiality="ROUTINE")

    def coordinate_of(self, rid: str, w=None):
        w = w or self.w()
        return next((o for o in w.obligations if o.kind == "COORDINATE" and o.target == {"report": rid}), None)

    def attention_of_report(self, rid: str, w=None):
        return self.attention_of({"report": rid}, w)

    def coordinate(self, rid: str, outcome: str):
        """A human's ``COORDINATION_DECISION`` resolving the report's ``COORDINATE`` (catalogue §15.5)."""

        rec = with_id({**record("COORDINATION_DECISION", target={"records": [rid]}, outcome=outcome,
                                actor=self.human(), fields={"tasks": []}), "provenance": {"attempt": self.reports}})
        got = self.by(rec)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertIsNone(self.coordinate_of(rid), "the decision closes the COORDINATE")
        return rec

    def of_kind(self, kind: str) -> list[dict]:
        return [e for e in self.journal().entries() if e["kind"] == kind and e.get("task_id") == self.t]

    def suspended(self) -> bool:
        return self.t in self.journal().suspended()


class Signed1(Signed, adm.Ledger):
    """``ssds-rules/1``."""


class Signed3(Signed, adm.Ledger3):
    """``ssds-rules/3``."""

    GOVERNS = {"mode": "NATIVE", "ruleset": L8KN_RULESET}

    def resolve_question(self, q: dict, alone: bool = True) -> None:
        """A blocking question's decisions in force (R189, S-20): its attention answered (``ANSWER``) and, an item
        task's question bearing on its plan, its ``COORDINATE`` escalated (a floor report's outcomes are ``CHALLENGE``
        and ``ESCALATE``, §15.5) and the escalation attention acknowledged."""

        a = self.attention_of_report(q["id"])
        rec, got = self.answer(a.id, "ANSWER")
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        if self.coordinate_of(q["id"]) is not None:
            escalate = self.coordinate(q["id"], "ESCALATE")
            (e,) = [o for o in self.w().obligations if o.target == {"escalated": escalate["id"]}]
            rec, got = self.answer(e.id, "ACKNOWLEDGE")
            self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        if alone:
            self.assertEqual(resumption_waits(self.w(), self.t), (), "every decision it waits on is in force")


# -- T2: the /3 trigger (L9e-R3) -----------------------------------------------------------------------------------------

class Trigger3(Signed3):
    def test_a_blocking_question_suspends(self) -> None:
        """Manual §15.3: "any blocking report | the raising task is suspended"; R189's set (``fields.blocking``)."""

        q = self.bound("HUMAN_QUESTION", blocking=True)
        report = self.serve().run()
        self.assertEqual(report.suspended, [{"task_id": self.t, "reports": [q["id"]]}])
        (entry,) = self.of_kind("SUSPENDED")
        self.assertEqual(entry["reports"], [q["id"]])
        self.assertTrue(self.suspended())

    def test_a_serious_nonblocking_challenge_suspends(self) -> None:
        """SD-219: a Serious Challenge always blocks (Manual §15.1), whatever its flag."""

        ch = self.bound("CHALLENGE", target={"record": self.anchor()["id"]}, blocking=False, serious=True,
                        inquiry="CONFIRMATORY")
        report = self.serve().run()
        self.assertEqual(report.suspended, [{"task_id": self.t, "reports": [ch["id"]]}])

    def test_these_suspend_nothing(self) -> None:
        """R189's set excludes a ``blocking: false`` ``AMENDMENT_REQUEST``, a report bound to another task, and a
        report that does not act (an unintegrated ``X``'s frame, Manual §5.2)."""

        self.bound("AMENDMENT_REQUEST", blocking=False)
        other = adm.Ledger3.issue_for(self, self.o)  # an envelope the journal never issued: another task
        self.bound("HUMAN_QUESTION", issued=other, blocking=True)
        result, x = self.submission(self.task)
        got = self.admit(self.signed(self.task, [result]))
        self.assertEqual(got.decision, "ACCEPT", got)
        framed = self.bound("BLOCKER", blocking=True, frame={"transformation": x})
        self.assertFalse(self.w().s.acts(framed["id"]), "its frame's X is not integrated: it does not act")
        report = self.serve().run()
        self.assertEqual(report.suspended, [])
        self.assertEqual(self.of_kind("SUSPENDED"), [])

    def test_c59_a_blocker_without_the_flag_suspends_nothing_today(self) -> None:
        """**Expected pending C59** (SC-L9e-1, open with the stakeholder). Today's accepted text, R189 as SD-219 fixed
        it, counts only ``fields.blocking`` true and serious challenges, so on ``/3`` a ``BLOCKER`` whose flag is
        false or absent suspends nothing (answers B and B-interim). Answer A or C flips this cell."""

        self.bound("BLOCKER", blocking=False)
        self.bound("BLOCKER")  # the flag absent
        report = self.serve().run()
        self.assertEqual(report.suspended, [])
        self.assertEqual(blocking_reports(self.w(), self.t), ())

    @unittest.skip("C59 open")
    def test_c59_option_a_a_blocker_without_the_flag_suspends(self) -> None:
        """C59's answer A (or C): every acting ``BLOCKER`` bound to the task is a blocking report, whatever its flag
        (Manual §15.1's table). Written now, skipped until the stakeholder answers C59."""

        false = self.bound("BLOCKER", blocking=False)
        absent = self.bound("BLOCKER")
        report = self.serve().run()
        self.assertEqual(report.suspended, [{"task_id": self.t, "reports": [false["id"], absent["id"]]}])

    def test_two_reports_in_one_pass_one_suspension(self) -> None:
        q1 = self.bound("HUMAN_QUESTION", blocking=True)
        q2 = self.bound("HUMAN_QUESTION", blocking=True)
        self.serve().run()
        (entry,) = self.of_kind("SUSPENDED")
        self.assertEqual(entry["reports"], [q1["id"], q2["id"]])

    def test_decided_before_the_pass_suspends_and_resumes_as_attempt_2(self) -> None:
        """§15.3: "it resumes as a new attempt after the decision": a decision already in force by the pass does not
        skip the suspension; the task is suspended and resumed in the same pass, as attempt 2 (L9e-R3)."""

        q = self.bound("HUMAN_QUESTION", blocking=True)
        self.resolve_question(q)
        report = self.serve().run()
        self.assertEqual(report.suspended, [{"task_id": self.t, "reports": [q["id"]]}])
        self.assertEqual(report.resumed, [{"task_id": self.t, "attempt": 2, "journal_only": False}])
        self.assertEqual([e["kind"] for e in self.journal().entries() if e.get("task_id") == self.t][-2:],
                         ["SUSPENDED", "RESUMED"])
        self.assertFalse(self.suspended())

    def test_a_report_raised_while_suspended_is_covered_by_the_resumption(self) -> None:
        """L9e-R3: ``RESUMED`` covers every blocking report at that head, so one raised while suspended does not
        trigger again."""

        q1 = self.bound("HUMAN_QUESTION", blocking=True)
        self.serve().run()
        q2 = self.bound("HUMAN_QUESTION", blocking=True)
        self.resolve_question(q1, alone=False)
        self.assertTrue(resumption_waits(self.w(), self.t), "q2's decisions are not yet in force")
        self.assertEqual(self.serve().run().resumed, [])
        self.resolve_question(q2)
        report = self.serve().run()
        self.assertEqual(report.resumed, [{"task_id": self.t, "attempt": 2, "journal_only": False}])
        (resumed,) = self.of_kind("RESUMED")
        self.assertEqual(resumed["reports"], [q1["id"], q2["id"]])
        again = self.serve().run()
        self.assertEqual((again.suspended, again.resumed), ([], []))
        self.assertEqual(len(self.of_kind("SUSPENDED")), 1, "no second trigger")

    def test_while_suspended_the_obligation_is_not_reissued(self) -> None:
        """F67: a suspended task stays open, so its obligation is issued no other task (``issuable``)."""

        self.bound("HUMAN_QUESTION", blocking=True)
        self.serve().run()
        self.assertTrue(self.suspended())
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        tasks = [t for t in ready(chain, self.trees, self.held()) if t.obligation_id == self.o.id]
        self.assertTrue(tasks, "the item is READY")
        allowed, held = issuable(tasks, self.journal().open_tasks())
        self.assertEqual((allowed, held[0][1]), ((), "its obligation has a task open"))


class RunningManual3(Signed3):
    """L9e-R7 (a)'s first condition on a non-``HARNESS`` ``/3`` task, where (c) does not apply: a running task with no
    admitted ``TASK_RESULT`` stays open after a pass."""

    ROUTE = "MANUAL"

    def test_a_running_task_with_no_result_stays_open(self) -> None:
        self.assertEqual(self.task.envelope["route"], "MANUAL")
        self.bound("FINDING", materiality="ROUTINE")
        report = self.serve().run()
        self.assertEqual((report.suspended, report.finished), ([], []))
        self.assertIn(self.t, self.open_ids())


# -- T3: the /1 trigger and gate (L9e-R3, L9e-R4) ------------------------------------------------------------------------

class Trigger1(Signed1):
    def test_a_blocker_suspends_whatever_its_flag(self) -> None:
        """F67: "A ``BLOCKER`` suspends a task", the kind, with the flag true, false or absent (R193)."""

        for flag in (True, False, None):
            with self.subTest(blocking=flag):
                if flag is not True:
                    self.doCleanups()
                    self.setUp()
                b = self.bound("BLOCKER", **({} if flag is None else {"blocking": flag}))
                report = self.serve().run()
                self.assertEqual(report.suspended, [{"task_id": self.t, "reports": [b["id"]]}])

    def test_these_suspend_nothing_on_1(self) -> None:
        """R193's ``/1`` reach (disclosed for L10): a blocking ``HUMAN_QUESTION``, a blocking ``AMENDMENT_REQUEST`` and
        a serious ``CHALLENGE`` suspend nothing (F67 names only the ``BLOCKER``)."""

        self.bound("HUMAN_QUESTION", blocking=True)
        self.bound("AMENDMENT_REQUEST", blocking=True)
        self.bound("CHALLENGE", target={"record": self.anchor()["id"]}, blocking=True, serious=True,
                   inquiry="CONFIRMATORY")
        report = self.serve().run()
        self.assertEqual((report.suspended, report.finished), ([], []))
        self.assertIn(self.t, self.open_ids(), "L9e-R7 (a): no admitted TASK_RESULT, so the running task stays open")

    def test_resumes_after_each_outcome_with_its_attention_still_derived(self) -> None:
        """F67, "resumed by identity once its coordination decision is admitted", read as the ``COORDINATE`` closed
        in force (§15.2; L9e-R4): a ``MATERIAL`` ``BLOCKER`` resumes after ``RESOLVE_LOCAL``, ``ESCALATE`` and
        ``CHALLENGE`` (L9e-R4's D4 choice), its attention still derived (no ``/1`` record answers it, R30, R82)."""

        for outcome in ("RESOLVE_LOCAL", "ESCALATE", "CHALLENGE"):
            with self.subTest(outcome=outcome):
                if outcome != "RESOLVE_LOCAL":
                    self.doCleanups()
                    self.setUp()
                b = self.bound("BLOCKER", blocking=True)
                self.serve().run()
                self.assertTrue(self.suspended())
                self.coordinate(b["id"], outcome)
                report = self.serve().run()
                self.assertEqual(report.resumed, [{"task_id": self.t, "attempt": 2, "journal_only": False}])
                self.assertIsNotNone(self.attention_of_report(b["id"]), "its attention is still derived")

    def test_the_journal_refuses_while_the_coordinate_is_open(self) -> None:
        b = self.bound("BLOCKER", blocking=True)
        self.serve().run()
        coordinate = self.coordinate_of(b["id"])
        with self.assertRaisesRegex(ValueError, coordinate.id):
            self.journal().resume(self.t, self.w())
        self.assertEqual(self.serve().run().resumed, [])
        self.assertTrue(self.suspended())

    def test_decline_resumes_when_still_eligible(self) -> None:
        """Catalogue §15.5's ``DECLINE``: "the raising task resumes or ends", read through L9e-R6's table: its item
        still ``READY``, it resumes (row 5). The "ends" half is ``test_gate_lift_l9e.DeclineEnds``."""

        b = self.bound("BLOCKER", blocking=True)
        self.serve().run()
        self.coordinate(b["id"], "DECLINE")
        self.assertEqual(self.serve().run().resumed, [{"task_id": self.t, "attempt": 2, "journal_only": False}])


# -- T4: re-suspension (L9e-R5) ------------------------------------------------------------------------------------------

class Resuspension3(Signed3):
    def test_an_answer_blocked_re_suspends_then_a_new_answer_resumes_as_attempt_3(self) -> None:
        """S-20: "Reopened decisions suspend dependent work again; no existing attempt's execution is rewritten";
        §15.2: a resolving record ``BLOCKED`` no longer closes the obligation. Signed: a second human's blocking
        challenge of the counted answer (the revoked and loss-boundary forms are the FX cells below)."""

        q = self.bound("HUMAN_QUESTION", blocking=True)
        self.serve().run()
        attention = self.attention_of_report(q["id"]).id
        self.resolve_question(q)
        self.assertEqual(self.serve().run().resumed[0]["attempt"], 2)
        own = self.bound("FINDING", attempt=2, materiality="ROUTINE")  # attempt 2's own admitted record
        before = {r: self.w().s.record(r) for r in (q["id"], own["id"])}
        answer = next(h for h in self.w().s.of_kind("HUMAN_DECISION")
                      if self.w().s.record(h)["target"] == {"obligation": attention})
        challenge = with_id(record("CHALLENGE", target={"record": answer}, actor=self.human_b(),
                                   fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY",
                                           "materiality": "ROUTINE"}, reason=["AUTHORITY_DEFECT"]))
        got = self.by_b(challenge)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertTrue(resumption_waits(self.w(), self.t), "the answer no longer counts: its attention reopens")
        report = self.serve().run()
        self.assertEqual(report.suspended, [{"task_id": self.t, "reports": [], "re-suspended": True}])
        self.assertEqual(self.of_kind("SUSPENDED")[-1]["reason"], "re-suspended")
        self.assertEqual({r: self.w().s.record(r) for r in before}, before, "S-20: nothing is rewritten")
        rec, got = self.answer(self.attention_of_report(q["id"]).id, "ANSWER", text="a second answer")
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        report = self.serve().run()
        self.assertEqual(report.resumed, [{"task_id": self.t, "attempt": 3, "journal_only": False}])

    def test_b2_order_a_new_report_after_resumption_is_one_suspension_and_no_attempt_4(self) -> None:
        """L9e-R2 step 3's order (B2): the trigger first, re-suspension only when it did not act."""

        q1 = self.bound("HUMAN_QUESTION", blocking=True)
        self.serve().run()
        self.resolve_question(q1)
        self.assertEqual(self.serve().run().resumed[0]["attempt"], 2)
        q2 = self.bound("HUMAN_QUESTION", attempt=2, blocking=True)
        report = self.serve().run()
        self.assertEqual(report.suspended, [{"task_id": self.t, "reports": [q2["id"]]}], "the trigger, once")
        self.resolve_question(q2)
        report = self.serve().run()
        self.assertEqual(report.resumed, [{"task_id": self.t, "attempt": 3, "journal_only": False}])
        quiet = self.serve().run()
        self.assertEqual((quiet.suspended, quiet.resumed), ([], []))
        self.assertEqual([e["attempt"] for e in self.of_kind("RESUMED")], [2, 3], "no attempt 4")
        self.assertEqual(self.journal().current_attempt(self.t), 3)


class Resuspension1(Signed1):
    def test_a_coordination_decision_challenged_re_suspends(self) -> None:
        """L9e-R5 on ``/1`` (a D4 choice): a challenge of the ``COORDINATION_DECISION`` reopens the ``COORDINATE``
        (§15.2; ``test_reports.py``'s persistence case), and the resumed task is suspended again. Signed: a human's
        blocking challenge, open (the upheld form is FX below)."""

        b = self.bound("BLOCKER", blocking=True)
        self.serve().run()
        decision = self.coordinate(b["id"], "RESOLVE_LOCAL")
        self.assertEqual(self.serve().run().resumed[0]["attempt"], 2)
        challenge = with_id(record("CHALLENGE", target={"record": decision["id"]}, actor=self.human(),
                                   fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY",
                                           "materiality": "ROUTINE"}, reason=["AUTHORITY_DEFECT"]))
        got = self.by(challenge)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertIsNotNone(self.coordinate_of(b["id"]), "the COORDINATE reopens")
        report = self.serve().run()
        self.assertEqual(report.suspended, [{"task_id": self.t, "reports": [], "re-suspended": True}])


# -- T5: the new attempt (L9e-R6 (a), (c)) ---------------------------------------------------------------------------------

class NewAttempt3(Signed3):
    def test_the_same_task_its_attempt_and_no_budget(self) -> None:
        """§15.3, catalogue §10.3: a new attempt ``(task, j)`` of the same task: no new ``ISSUED`` or attestation, the
        envelope unchanged, no ``REISSUE``; the accessor gives 2 then 3 and the pass hands that ``j`` out; Manual
        §10.3 and catalogue §13: no ``ATTEMPT`` entry, ``journal.attempts(o)`` and the item's iteration unchanged."""

        envelope = self.journal().envelope(self.t)
        issued_entries = [e for e in self.journal().entries() if e["kind"] == "ISSUED"]
        iterations = self.w().items.of(self.o.id).iterations
        self.assertEqual(self.journal().current_attempt(self.t), 1, "attempt 1 is the hand-out")
        q1 = self.bound("HUMAN_QUESTION", blocking=True)
        self.serve().run()
        self.resolve_question(q1)
        first = self.serve().run()
        self.assertEqual(first.resumed, [{"task_id": self.t, "attempt": 2, "journal_only": False}])
        self.assertEqual(self.journal().current_attempt(self.t), 2)
        q2 = self.bound("HUMAN_QUESTION", attempt=2, blocking=True)  # attempt 2's actor, agent:<t>/2
        self.assertIn(q2["id"], self.w().s.records)
        self.assertEqual(self.w().s.record(q2["id"])["actor"], f"agent:{self.t}/2")
        self.serve().run()
        self.resolve_question(q2)
        second = self.serve().run()
        self.assertEqual(second.resumed, [{"task_id": self.t, "attempt": 3, "journal_only": False}])
        self.assertEqual(self.journal().current_attempt(self.t), 3)
        self.assertEqual(self.journal().envelope(self.t), envelope, "the same envelope")
        self.assertEqual([e for e in self.journal().entries() if e["kind"] == "ISSUED"], issued_entries,
                         "no new ISSUED, so no new attestation (journal level, N3)")
        self.assertEqual([o for o in self.w().obligations if o.kind == "REISSUE"], [], "no REISSUE derived")
        self.assertNotIn("ATTEMPT", [e["kind"] for e in self.journal().entries()])
        self.assertEqual(self.journal().attempts(self.o.id), [])
        self.assertEqual(self.w().items.of(self.o.id).iterations, iterations, "(o, k) unchanged")


# -- T7: the model cases at the pass, on /3 (cases_gl_attention.py:166-173) ------------------------------------------------

class ModelCases3(Signed3):
    """The ``/3`` model cases (N8: ``attention_alone_does_not_resume_blocker`` holds only under ``/3``'s set), their
    expected values from ``cases_gl_attention.py``. ``resolved_but_other_wait_remains`` is the FX cell
    ``FXModel.test_resolved_but_other_wait_remains``, which runs on ``/1`` (L4e's ``Reattesting`` genesis), not
    ``/3``: its eligibility point is system-independent, but it is no ``/3`` evidence for L9a's index."""

    def resumed(self) -> bool:
        return self.serve().run().resumed != []

    def test_question_answer_resumes(self) -> None:
        """``question_answer_resumes``: ``True``: the question's required answers given (its attention and, bearing on
        the plan, its ``COORDINATE``), the new attempt is eligible."""

        q = self.bound("HUMAN_QUESTION", blocking=True)
        self.serve().run()
        self.resolve_question(q)
        self.assertIs(self.resumed(), True)

    def test_attention_alone_does_not_resume_blocker(self) -> None:
        """``attention_alone_does_not_resume_blocker``: ``False``: its ``COORDINATE`` still missing."""

        b = self.bound("BLOCKER", blocking=True)
        self.serve().run()
        a = self.attention_of_report(b["id"])
        rec, got = self.answer(a.id, "ACKNOWLEDGE")
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertIsNotNone(self.coordinate_of(b["id"]))
        self.assertIs(self.resumed(), False)

    def test_all_blocking_reports_must_resolve(self) -> None:
        """``all_blocking_reports_must_resolve``: ``False``: another report still blocks the task."""

        q1 = self.bound("HUMAN_QUESTION", blocking=True)
        self.bound("HUMAN_QUESTION", blocking=True)
        self.serve().run()
        self.resolve_question_alone(q1)
        self.assertIs(self.resumed(), False)

    def resolve_question_alone(self, q: dict) -> None:
        a = self.attention_of_report(q["id"])
        self.answer(a.id, "ANSWER")
        if self.coordinate_of(q["id"]) is not None:
            escalate = self.coordinate(q["id"], "ESCALATE")
            (e,) = [o for o in self.w().obligations if o.target == {"escalated": escalate["id"]}]
            self.answer(e.id, "ACKNOWLEDGE")
        self.assertTrue(resumption_waits(self.w(), self.t), "the other question still waits")


# -- T6: finishing a non-current running task (L9e-R7 (b), N5, R-B1) -----------------------------------------------------------

class Tightened:
    """An absorbed R1 tightening of the item's budget (§13.4; a foreign push, catalogue §8.6), then the task's result
    bound to its old envelope, refused ``OBLIGATION_CONTRACT_STALE`` (F36, F37)."""

    def tighten_and_submit_stale(self) -> None:
        from ._fixtures import commit
        from .test_gate_lift_l3c import PLAIN
        from .test_lint import plan_text

        envelope_revision = self.journal().envelope(self.t)["contract_revision"]
        (self.product / "plans/work.md").write_text(plan_text(PLAIN.replace("budget = 3", "budget = 2")))
        self.admission.absorb(self.entries(), commit(self.product, "an R1 tightening of the budget"))
        self.assertNotEqual(self.w().contract_revision(self.o), envelope_revision)
        result, x = self.submission(self.task)
        got = self.admit(self.signed(self.task, [result]))
        self.assertEqual(dict(got.refused).get(result["id"]), ("OBLIGATION_CONTRACT_STALE",), got)
        self.assertNotIn(result["id"], self.w().s.records, "F37: never enters S0")


class StaleResult1(Tightened, Signed1):
    def test_a_running_task_whose_result_was_refused_stale_is_finished(self) -> None:
        """L9e-R7 (b), N5: non-current while running (no admitted result, row 4) is finished; a new task under the
        new revision is issued once ``READY``."""

        self.tighten_and_submit_stale()
        report = self.serve().run()
        self.assertEqual(report.finished, [{"task_id": self.t, "why": "its contract revision is no longer current"}])
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        tasks = [t for t in ready(chain, self.trees, self.held()) if t.obligation_id == self.o.id]
        allowed, _ = issuable(tasks, self.journal().open_tasks())
        (again,) = allowed
        self.assertEqual(again.contract_revision, self.w().contract_revision(self.o), "under the new revision")
        self.assertNotEqual(again.task_id, self.t)


class StaleHarness3(Tightened, Signed3):
    def test_a_3_harness_task_made_non_current_is_finished_by_b(self) -> None:
        """R-B1: (c) restricts (a) only; a ``/3`` ``HARNESS`` task whose only result was refused stale is finished by
        (b) (``Collector.complete`` needs an admitted result and cannot)."""

        self.assertEqual(self.task.envelope["route"], "HARNESS")
        self.tighten_and_submit_stale()
        report = self.serve().run()
        self.assertEqual(report.finished, [{"task_id": self.t, "why": "its contract revision is no longer current"}])


# -- T5: a coordination task whose COORDINATE is resolved while it waits (row 1, R-N2) --------------------------------------

class CoordinationTask1(Signed1):
    def test_finished_by_row_1(self) -> None:
        """R-N2: ``COORDINATE`` is not an answered kind; resolved by a human's decision in force it is no longer
        derived (``reports.py``), so a suspended coordination task is finished by row 1."""

        b1 = self.bound("BLOCKER", blocking=True)
        coordinate = self.coordinate_of(b1["id"])
        self.assertEqual(coordinate.holder, "PRINCIPAL")
        principal = self.issue_for(coordinate)
        c = principal.envelope["task_id"]
        b2 = self.bound("BLOCKER", issued=principal, blocking=True)
        report = self.serve().run()
        self.assertIn({"task_id": c, "reports": [b2["id"]]}, report.suspended)
        self.coordinate(b1["id"], "RESOLVE_LOCAL")
        self.coordinate(b2["id"], "RESOLVE_LOCAL")
        report = self.serve().run()
        self.assertIn({"task_id": c, "why": "its obligation is no longer derived"}, report.finished)
        self.assertNotIn(c, [r["task_id"] for r in report.resumed])


# -- T5: an AMEND through L7f's principal route (L9e-R6 (b), row 4; §11.2) -----------------------------------------------

from unittest import mock  # noqa: E402
from types import SimpleNamespace  # noqa: E402

from . import test_gate_lift_l3c as l3c  # noqa: E402
from . import test_gate_lift_l7f as l7f  # noqa: E402
from .test_gate_lift_l9e import Reports  # noqa: E402
from .test_lint import item_block, plan_text  # noqa: E402

#: a second item of the plan, so an AMEND can change "only another item" (§11.2: "tasks on unchanged items continue")
ITEM2 = item_block(kind="DOCUMENT", write_scope='["design.md"]', affected='["design.md"]', o1_verifier='"REVIEW"',
                   secondary="[]", dependencies="{}", objective_ref="#item2").replace('item = "work"', 'item = "work2"')


def two_items(block: str) -> str:
    return plan_text(block) + "\n## Item2\n\nThe design is documented.\n\n```ssds-item\n" + ITEM2 + "```\n"


class AmendRoute(Reports, Journaled, l7f.Principal):
    """L7f's ``Principal`` (a real ``Publisher``), its plan with a second item: the item task, journaled, raises a
    ``BLOCKER``; the principal's task for its ``COORDINATE`` answers it ``AMEND`` with the plan change in one request
    (§15.5; I12). The second item lints (it is only the "other item"), which the cells do not read."""

    UNREADY_ISSUE = True
    EXTRA_UNITS = l7f.Principal.EXTRA_UNITS + ('[[unit]]\nid = "plan.work.item2"\npart_of = "plan.work"\n'
                                               'subject = false\nscope = [{ file = "plans/work.md", heading = ["Item2"] }]\n')

    def setUp(self) -> None:
        with mock.patch.object(l3c, "plan_text", two_items):
            super().setUp()
        self.task = self.issue_for(self.item)
        self.t = self.task.envelope["task_id"]

    def put_records(self, request):
        return self.put(request)

    def plan_acceptance(self, outcome="ACCEPTED", objective=None, items=None, units=("plan.work",), supersedes=()):
        s = self.derive().s
        if items is None:
            items = [{"unit": u, "rev": s.view.rev(u)} for u in ("plan.work.item", "plan.work.item2")]
        return super().plan_acceptance(outcome, objective, items, units, supersedes)

    def item_obligation(self):
        return next(i.obligation for i in self.w().items.all if i.unit == "plan.work.item")

    def amend(self, files) -> None:
        b = self.bound("BLOCKER", self.task, blocking=True)
        self.assertEqual(self.serve(self.composed(set_ref=False)).run().suspended,
                         [{"task_id": self.t, "reports": [b["id"]]}])
        (co,) = [o for o in self.wf().obligations if o.kind == "COORDINATE" and o.target == {"report": b["id"]}]
        req, *_ = self.principal(SimpleNamespace(id=b["id"]), files=files, issued=self.issue_for(co))
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertIsNotNone(self.section()["integrates"], "the AMEND's plan change integrates")
        self.assertEqual(resumption_waits(self.wf(), self.t), (), "its COORDINATE is answered by the AMEND")

    def test_an_item_changing_amend_finishes_the_task(self) -> None:
        """§11.2: "no revision pretends an old task saw new requirements": finished, not resumed, no ``REISSUE``;
        derivation's route issues the new task at the new head once ``READY``."""

        envelope = self.journal().envelope(self.t)
        self.amend(self.budget(2))
        self.assertNotEqual(self.wf().contract_revision(self.item), envelope["contract_revision"])
        report = self.serve(self.composed(set_ref=False)).run()
        self.assertIn({"task_id": self.t, "why": "its contract revision is no longer current"}, report.finished)
        self.assertNotIn(self.t, [r["task_id"] for r in report.resumed])
        self.assertEqual([o for o in self.wf().obligations if o.kind == "REISSUE"], [])
        chain = read_chain(self.ledger, "demo")
        (again,) = [t for t in issuable(ready(chain, self.trees, self.held(), ancestry=self.graph),
                                        self.journal().open_tasks())[0] if t.obligation_id == self.item.id]
        self.assertEqual(again.contract_revision, self.wf().contract_revision(self.item))
        self.assertEqual(again.task_id.split("-")[1], str(self.held().head), "at the new head")

    def test_an_amend_of_another_item_resumes_the_task(self) -> None:
        """§11.2: "tasks on unchanged items continue": the item's revision is current, so it resumes (row 5)."""

        text = self.text("plans/work.md")
        changed = text.replace(ITEM2, ITEM2.replace("budget = 3", "budget = 2"))
        self.assertNotEqual(changed, text)
        envelope = self.journal().envelope(self.t)
        self.amend({"plans/work.md": changed})
        self.assertEqual(self.wf().contract_revision(self.item), envelope["contract_revision"])
        report = self.serve(self.composed(set_ref=False)).run()
        self.assertEqual(report.resumed, [{"task_id": self.t, "attempt": 2, "journal_only": False}])


for _name in [n for n in dir(l7f.Principal) if n.startswith("test_")]:
    if _name not in vars(AmendRoute):
        setattr(AmendRoute, _name, None)


# -- FX: derivation-only cells (a Scenario chain, the journal on a real home) ---------------------------------------------

class FX(unittest.TestCase):
    """**FX**: the pass over a ``Scenario`` chain (derivation-only), the journal on L8's step-8a fixture's SSDS home and
    its issue key. The task's journal entries are written in ``schedule.issue``'s order (F65) for an obligation the
    scenario derives, its envelope naming that obligation's contract revision there."""

    def setUp(self) -> None:
        from .test_phase_f_step8c import JournalStates

        self.case = JournalStates("test_a_finished_task_frees_its_obligation")
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        from ssds.dispatcher import Journal

        self.journal = Journal(self.case.home, "demo")

    def journaled(self, sc, o, task_id: str) -> None:
        w = Workflow(sc.derive())
        self.journal.intent(task_id, o.id, sc.position - 1, "sha256:" + "0" * 64)
        issued = self.case.issuer.issue(task_id=task_id, obligation_id=o.id, role=o.holder,
                                        contract_revision=w.contract_revision(o), governs={"mode": "NATIVE"},
                                        route="MANUAL", issued_at_position=sc.position - 1)
        self.journal.issued(task_id, issued.binding())
        self.journal.handed(task_id)

    def flow(self, on3: bool):
        """L4's ``Flow`` (an accepted plan, one ``DOCUMENT`` item obligation, ``READY`` and implementer-held), its
        genesis on ``ssds-rules/3`` when ``on3``; the item task journaled as ``task-fx``."""

        from ._scenario import Scenario
        from .test_gate_lift_l8m_derivation import rules3
        from .test_lint import FILES, MANIFEST
        from .test_routes import Flow, document_item

        f = Flow.__new__(Flow)
        f.sc = Scenario(MANIFEST, {**FILES, "plans/work.md": document_item(3)})
        if on3:
            rules3(f.sc)
        f.accept_plan()
        f.counter = 0
        o = f.item().obligation
        self.assertEqual(f.w().readiness(o).state, "READY")
        self.journaled(f.sc, o, "task-fx")
        return f.sc

    def serve(self, sc) -> ServePass:
        from ._fixtures import chain_of

        def no_submission(request):
            raise AssertionError("an FX cell submits nothing")

        return ServePass(self.case.home, "demo", lambda: chain_of("demo", sc.entries, sc.objects),
                         sc.trees.__getitem__, lambda: None, no_submission, lambda t: None)


class FXResuspension(FX):
    """T4's revoked and loss-boundary forms on ``/3`` (S-20; §15.2: "``REVOKED``, ``BLOCKED`` or withheld by a later
    loss boundary")."""

    def scenario(self):
        from ._scenario import agent, fresh
        from .test_gate_lift_l8m_derivation import hd

        sc = self.flow(True)
        actor = agent("worker")
        q = with_id({**record("HUMAN_QUESTION", target={"units": ["records"]}, actor=actor, actor_class="AGENT",
                              fields={"materiality": "ROUTINE", "blocking": True}, reason=["DECISION_NEEDED"]),
                     "binding": fresh(actor, "task-fx")})
        sc.admit(q)
        self.assertEqual(self.serve(sc).run().suspended, [{"task_id": "task-fx", "reports": [q["id"]]}])
        waits = resumption_waits(Workflow(sc.derive()), "task-fx")
        w = Workflow(sc.derive())
        attention = next(o.id for o in w.obligations if o.id in waits and o.kind == "HUMAN_ATTENTION")
        answer = hd(attention, "ANSWER")
        sc.admit(answer)
        from ._scenario import HUMAN, judgment

        for o in [o for o in w.obligations if o.id in waits and o.kind == "COORDINATE"]:
            escalate = judgment("COORDINATION_DECISION", {"records": [q["id"]]}, "ESCALATE", actor=HUMAN,
                                fields={"tasks": []})
            sc.admit(escalate)
            (e,) = [o for o in Workflow(sc.derive()).obligations if o.target == {"escalated": escalate["id"]}]
            sc.admit(hd(e.id, "ACKNOWLEDGE"))
        self.assertEqual(resumption_waits(Workflow(sc.derive()), "task-fx"), ())
        self.assertEqual(self.serve(sc).run().resumed[0]["attempt"], 2)
        return sc, attention, answer

    def test_revoked(self) -> None:
        from ._scenario import HUMAN_B, adjudication, challenge
        from .test_gate_lift_l8m_derivation import hd

        sc, attention, answer = self.scenario()
        blocking = challenge({"record": answer["id"]}, blocking=True, actor=HUMAN_B)
        sc.admit(blocking)
        sc.admit(adjudication(blocking["id"], "UPHELD"))
        self.assertEqual(Workflow(sc.derive()).s.status1(answer["id"]), "REVOKED")
        self.assertEqual(self.serve(sc).run().suspended, [{"task_id": "task-fx", "reports": [], "re-suspended": True}])
        sc.admit(hd(attention, "ANSWER", note=7))
        self.assertEqual(self.serve(sc).run().resumed[0]["attempt"], 3)

    def test_withheld_by_a_loss_boundary(self) -> None:
        sc, attention, answer = self.scenario()
        sc.recovery()
        self.assertFalse(Workflow(sc.derive()).s.cont(answer["id"]), "withheld (cont, §5.3)")
        self.assertEqual(self.serve(sc).run().suspended, [{"task_id": "task-fx", "reports": [], "re-suspended": True}])


class FXUpheld1(FX):
    """T4's ``/1`` cell in its upheld form: a ``COORDINATION_DECISION`` challenged and upheld re-suspends (§15.2)."""

    def test_upheld(self) -> None:
        from ._scenario import HUMAN, adjudication, agent, challenge, fresh, judgment

        sc = self.flow(False)
        actor = agent("worker")
        b = with_id({**record("BLOCKER", target={"units": ["records"]}, actor=actor, actor_class="AGENT",
                              fields={"materiality": "ROUTINE", "blocking": True}, reason=["ENVIRONMENT"]),
                     "binding": fresh(actor, "task-fx")})
        sc.admit(b)
        self.serve(sc).run()
        decision = judgment("COORDINATION_DECISION", {"records": [b["id"]]}, "RESOLVE_LOCAL", actor=HUMAN,
                            fields={"tasks": []})
        sc.admit(decision)
        self.assertEqual(self.serve(sc).run().resumed[0]["attempt"], 2)
        ch = challenge({"record": decision["id"]})
        sc.admit(ch)
        sc.admit(adjudication(ch["id"], "UPHELD"))
        self.assertEqual(self.serve(sc).run().suspended, [{"task_id": "task-fx", "reports": [], "re-suspended": True}])


class FXModel(FX):
    """T7's ``resolved_but_other_wait_remains`` (``False``: "§10.3: response is not eligibility"), on ``/1`` (L4e's
    ``Reattesting`` scenario's genesis is ``ssds-rules/1``; T7 asks ``/3``, disclosed), and T5's "Not ``READY``" cell: a suspended review task whose question is answered while its ``REVIEW`` waits on
    ``REVALIDATE(x)`` after an R1 tightening (the integration design I4) stays suspended (row 6), then resumes once
    ``x2`` is re-attested and the review is ``READY`` again (row 5). Flow fixture: L4e's ``Reattesting``."""

    def test_resolved_but_other_wait_remains(self) -> None:
        from ._scenario import agent, fresh
        from .test_gate_lift_l4e import Reattesting
        from .test_gate_lift_l8m_derivation import hd

        f = Reattesting()
        x, _, result = f.submit_x()
        review = f.review_of(x)
        self.assertEqual(f.w().readiness(review).state, "READY")
        self.journaled(f.sc, review, "task-review")
        actor = agent("reviewer")
        q = with_id({**record("BLOCKER", target={"units": ["records"]}, actor=actor, actor_class="AGENT",
                              fields={"materiality": "ROUTINE", "blocking": True}, reason=["ENVIRONMENT"]),
                     "binding": fresh(actor, "task-review")})
        f.sc.admit(q)
        self.assertEqual(self.serve(f.sc).run().suspended[0]["reports"], [q["id"]])
        f.tighten(budget=2)
        (revalidate,) = f.revalidations()
        from ._scenario import HUMAN, judgment

        f.sc.admit(judgment("COORDINATION_DECISION", {"records": [q["id"]]}, "RESOLVE_LOCAL", actor=HUMAN,
                            fields={"tasks": []}))
        self.assertEqual(resumption_waits(f.w(), "task-review"), (), "every decision is in force")
        self.assertEqual(f.w().readiness(f.review_of(x)).state, "WAITING", "the review waits on REVALIDATE(x)")
        report = self.serve(f.sc).run()
        self.assertEqual((report.resumed, [k["task_id"] for k in report.kept]), ([], ["task-review"]),
                         "resolved_but_other_wait_remains: False")
        f.reattest(result, revalidate)
        self.assertEqual(f.w().readiness(f.review_of(x)).state, "READY")
        self.assertEqual(self.serve(f.sc).run().resumed, [{"task_id": "task-review", "attempt": 2,
                                                            "journal_only": False}])
        del hd


class FXAdjudication(FX):
    """T5's B1 cell for an adjudication task: a suspended task holding an ``ADJUDICATE`` that a human's
    ``ADJUDICATION`` answers while it waits is finished, not kept suspended. Built finding: the answered
    ``ADJUDICATE`` is no longer derived (its challenge is no longer open), so row 1 finishes it, as R-N2 found for a
    ``COORDINATE``; the draft names row 2 for this example, with the same outcome. **FX**: no signed fixture here
    derives an ``ADJUDICATE`` with an eligible agent judge, so the task is journaled for the derived obligation."""

    def test_answered_by_a_human_adjudication(self) -> None:
        from ._scenario import HUMAN, adjudication, agent, challenge, fresh, judgment

        sc = self.flow(False)
        ch = challenge({"record": next(iter(Workflow(sc.derive()).s.of_kind("PLAN_ACCEPTANCE")))})
        sc.admit(ch)
        w = Workflow(sc.derive())
        (adjudicate,) = [o for o in w.obligations if o.kind == "ADJUDICATE" and o.target == {"record": ch["id"]}]
        self.journaled(sc, adjudicate, "task-adj")
        actor = agent("judge")
        b = with_id({**record("BLOCKER", target={"units": ["records"]}, actor=actor, actor_class="AGENT",
                              fields={"materiality": "ROUTINE", "blocking": True}, reason=["ENVIRONMENT"]),
                     "binding": fresh(actor, "task-adj")})
        sc.admit(b)
        self.assertIn({"task_id": "task-adj", "reports": [b["id"]]}, self.serve(sc).run().suspended)
        sc.admit(adjudication(ch["id"], "DISMISSED", actor=HUMAN))
        self.assertEqual(Workflow(sc.derive()).readiness(adjudicate).state, "ANSWERED")
        sc.admit(judgment("COORDINATION_DECISION", {"records": [b["id"]]}, "RESOLVE_LOCAL", actor=HUMAN,
                          fields={"tasks": []}))
        report = self.serve(sc).run()
        self.assertIn({"task_id": "task-adj", "why": "its obligation is no longer derived"}, report.finished)
        self.assertEqual(report.resumed, [])


if __name__ == "__main__":
    unittest.main()
