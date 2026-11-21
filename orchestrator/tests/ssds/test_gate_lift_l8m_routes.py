"""Gate-lift plan §4.10, L8m: escalation routes, report resolution and resumption, the inspector's consumers and the
control families on ``ssds-rules/3`` (readings R186-R191; S-20, S-22; SD-212, SD-215, SD-218).

**Derivation-only** unless a class says otherwise: the ledgers are the existing hand-built fixtures (``Scenario``
chains) with their genesis on ``ssds-rules/3`` (``OnRules3``), or the plain ``/1`` ones, so each case reads the real
derivation, the real ``Legality`` and the real authorization owner on states signed Admission reaches. The S-1 cases
run the real signed Admission (L8n's ``/3`` carrier fixture and L8c's ``/1`` one). Expected values come from the
detailing's text and S-20's table, never from the code under test.
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.admission.authorize import _record_codes
from ssds.admission.legality import Legality
from ssds.derivation import Attentions, Workflow, resumption_blockers
from ssds.derivation.reports import Reports
from ssds.ledger.read import L8KN_RULESET, with_id

from . import test_gate_lift_l6_coverage as cov
from . import test_gate_lift_l6c as l6c
from . import test_gate_lift_l6d as l6d
from . import test_gate_lift_l8c as l8c
from ._fixtures import record
from ._scenario import HUMAN, HUMAN_B, Scenario, adjudication, agent, attested, challenge, fresh, judgment
from .test_briefs import renderer
from .test_gate_lift_l8m_derivation import rules3
from .test_gate_lift_l8n_human_carrier import HumanCarrierFixture
from .test_reports import FILES, MANIFEST, coordinate, report

_INIT = Scenario.__init__


def _init3(self, *args, **kwargs) -> None:
    _INIT(self, *args, **kwargs)
    rules3(self)


class OnRules3:
    """Every ``Scenario`` a test builds has its genesis on ``ssds-rules/3``."""

    def setUp(self) -> None:
        patcher = mock.patch.object(Scenario, "__init__", _init3)
        patcher.start()
        self.addCleanup(patcher.stop)
        super().setUp()


def hd(attention: str, outcome: str, *, actor: str = HUMAN, supersedes=()) -> dict:
    fields = {"content_ref": {"digest": "sha256:" + "c" * 64}} if outcome == "ANSWER" else {}
    return with_id(judgment("HUMAN_DECISION", {"obligation": attention}, outcome, actor=actor, fields=fields,
                            supersedes=supersedes))


def escalation_of(w: Workflow, decision: str):
    found = [o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and o.target == {"escalated": decision}]
    return found[0] if found else None


# -- T7: escalation routes (S-20) --------------------------------------------------------------------------------------

class Escalations(OnRules3, unittest.TestCase):
    def test_an_item_route_still_owes_its_coordinate(self) -> None:
        """A kept fence's escalation: the attention is ``READY`` on ``/3`` (R92's wait not derived), its answer
        changes no item decision (``human_answers_item``)."""

        t = l6d.Fenced()
        t.settle()
        t.decide_fence("REJECT")
        (item,) = t.w().items.all
        (kept,) = [o for o in item.route.decisions if o.target.get("condition") == "kept-fence"]
        escalate, _ = t.f.decide(kept, "ESCALATE")
        w = t.w()
        a = escalation_of(w, escalate["id"])
        self.assertIsNotNone(a, "the escalation derives its attention")
        self.assertEqual(w.readiness(a).state, "READY")
        self.assertFalse(any(cov.L8_WAIT in why for why in w.readiness(a).waiting_on))
        t.f.sc.admit(hd(a.id, "ACKNOWLEDGE"))
        w = t.w()
        self.assertIsNone(escalation_of(w, escalate["id"]))
        self.assertIn(kept.id, {o.id for o in w.obligations}, "the item route still owes its COORDINATE")
        self.assertEqual(t.route(), "COORDINATE:kept-fence")

    def test_a_reports_escalation_is_answered_once_and_its_attention_is_ready(self) -> None:
        sc = Scenario(MANIFEST, FILES, policy='schema = 1\n[workflow]\nstanding_plan = "plan.standing"\n')
        blocker = report("BLOCKER", ["arch"], reasons=("ENVIRONMENT",))
        sc.admit(blocker)
        escalate = judgment("COORDINATION_DECISION", {"records": [blocker["id"]]}, "ESCALATE", actor=cov.PRINCIPAL,
                            actor_class="AGENT", fields={"tasks": []})
        sc.admit(escalate)
        w = Workflow(sc.derive())
        self.assertNotIn(blocker["id"], coordinate(w), "ESCALATE answers a report's COORDINATE")
        a = escalation_of(w, escalate["id"])
        self.assertIsNotNone(a, "the escalation derives its attention")
        self.assertEqual(w.readiness(a).state, "READY")
        sc.admit(hd(a.id, "ANSWER"))
        w = Workflow(sc.derive())
        self.assertIsNone(escalation_of(w, escalate["id"]))
        self.assertNotIn(blocker["id"], coordinate(w), "no new COORDINATE is invented")

    def answered_once(self, scenario, decision, actor: str, actor_class: str) -> None:
        """S-20: the decision is answered once by its ``ESCALATE``; the escalation attention is derived and ``READY``;
        the human's answer closes only it, and the decision stays answered (no held chain substituted)."""

        escalate = judgment("COORDINATION_DECISION", {"records": [decision.id]}, "ESCALATE", actor=actor,
                            actor_class=actor_class, fields={"tasks": []})
        scenario.admit(escalate)
        w = Workflow(scenario.derive())
        self.assertNotIn(decision.id, {o.id for o in w.obligations}, "answered once")
        a = escalation_of(w, escalate["id"])
        self.assertIsNotNone(a)
        self.assertEqual(w.readiness(a).state, "READY")
        scenario.admit(hd(a.id, "ACKNOWLEDGE"))
        w = Workflow(scenario.derive())
        self.assertIsNone(escalation_of(w, escalate["id"]))
        self.assertNotIn(decision.id, {o.id for o in w.obligations}, "still answered")

    def test_a_detected_recurrences_escalation(self) -> None:
        from .test_routes import Flow

        f = Flow(budget=5)
        f.submit("# Records 1\n", outcome="PARTIAL", slots={"claims": []})
        f.submit("# Records 2\n", outcome="PARTIAL", slots={"claims": []})
        (found,) = [o for o in f.w().of_kind("COORDINATE") if o.target.get("recurrence") == "template"]
        self.answered_once(f.sc, found, agent("principal"), "AGENT")

    def test_a_refused_reviews_escalation(self) -> None:
        from ._scenario import content
        from .test_obligations import HUMANS, TWO

        sc = Scenario(TWO, {"arch.md": "a\n", "impl.md": "i\n", "spec.toml": "s\n"}, policy=HUMANS)
        sc.absorb({"impl.md": "i2\n"})
        (joint,) = Workflow(sc.derive()).of_kind("JOINT_INVARIANT")
        sc.admit(judgment("REVIEW", {"integrated": "JOINT_INVARIANT", "of": "arch-impl", "at": joint.target["change"],
                                     "changes": []}, "NO_PASS", actor=HUMAN, basis=[content("impl", sc.rev("impl"))]))
        (decision,) = [o for o in Workflow(sc.derive()).of_kind("COORDINATE") if o.target.get("refused") == joint.id]
        self.answered_once(sc, decision, HUMAN, "HUMAN")

    def test_a_stale_bindings_escalation(self) -> None:
        from . import test_gate_lift_l2d as l2d

        sc = l2d.owned(policy=l2d.ACCEPTORS)
        l2d.published(sc, l2d.bound("PC-001", l2d.route_to(sc)))
        l2d.change(sc, l2d.B)
        self.assertEqual(sc.derive().s.h.ruleset(0)["system"], L8KN_RULESET)
        (decision,) = l2d.stale_coordinates(Workflow(l2d.derived(sc)))
        self.answered_once(sc, decision, HUMAN, "HUMAN")

    def test_a_held_chains_escalation_leaves_it_held(self) -> None:
        """S-20's held item chain: an ``ESCALATE`` does not answer the held decision, its attention may coexist, and
        the attention's answer is never the held answer (``all_held``, ``human_answers_item``)."""

        from .test_gate_lift_l2b import PemFlow

        f = PemFlow(budget=1)
        f.iterate_adverse()

        def decision():
            (d,) = [o for o in f.item().route.decisions if o.target.get("condition") == "budget-spent"]
            return d

        for n in range(3):
            _, (x, cand) = f.decide(decision(), "AMEND", plan_change=f.objective_change(n + 1))
            f.integrate(x, cand)
        held = decision()
        self.assertEqual(held.holder, "HUMAN")
        escalate = judgment("COORDINATION_DECISION", {"records": [held.id]}, "ESCALATE", actor=HUMAN,
                            fields={"tasks": []})
        f.sc.admit(escalate)
        w = f.w()
        self.assertIn(held.id, {o.id for o in w.obligations}, "the held decision stays held")
        a = escalation_of(w, escalate["id"])
        self.assertIsNotNone(a)
        self.assertEqual(w.readiness(a).state, "READY")
        f.sc.admit(hd(a.id, "ACKNOWLEDGE"))
        w = f.w()
        self.assertIsNone(escalation_of(w, escalate["id"]))
        self.assertIn(held.id, {o.id for o in w.obligations}, "an attention's answer is never the held answer")

    def test_late_revert_stays_amend_only(self) -> None:
        t = l6d.Fenced()
        t.settle()
        t.go_late()
        t.decide_late("REJECT")
        o = t.coordination("late")
        escalate, _ = t.f.decide(o, "ESCALATE")
        self.assertIsNotNone(t.coordination("late"), "ESCALATE answers nothing on the late revert (R86)")
        a = escalation_of(t.w(), escalate["id"])
        t.f.sc.admit(hd(a.id, "ACKNOWLEDGE"))
        self.assertIsNotNone(t.coordination("late"), "nor does the attention's answer")


class Escalations1(unittest.TestCase):
    """T12: on ``/1`` R92's wait stands."""

    def test_r92_still_waits(self) -> None:
        sc = Scenario(MANIFEST, FILES, policy='schema = 1\n[workflow]\nstanding_plan = "plan.standing"\n')
        blocker = report("BLOCKER", ["arch"], reasons=("ENVIRONMENT",))
        sc.admit(blocker)
        escalate = judgment("COORDINATION_DECISION", {"records": [blocker["id"]]}, "ESCALATE", actor=cov.PRINCIPAL,
                            actor_class="AGENT", fields={"tasks": []})
        sc.admit(escalate)
        w = Workflow(sc.derive())
        a = escalation_of(w, escalate["id"])
        self.assertEqual(w.readiness(a).state, "WAITING")
        self.assertTrue(any(cov.L8_WAIT in why for why in w.readiness(a).waiting_on))


class S1Realignment(HumanCarrierFixture):
    """R187 through the real signed Admission on ``/3``: an ``ESCALATE`` counted on an S-1 realignment decision
    derives no escalation attention (R142's held continuation carries it, PC-2)."""

    def test_no_duplicate_attention(self) -> None:
        held, dec = self.escalated()
        self.assertEqual(held.holder, "HUMAN")
        self.assertIsNone(escalation_of(self.wf(), dec["id"]))


class S1Realignment1(l8c.RealignAtAdmission):
    """The ``/1`` twin: the duplicate attention remains, disclosed at L10."""

    escalated = l8c.HumanAnswersAtAdmission.escalated

    def test_the_duplicate_remains_on_1(self) -> None:
        held, dec = self.escalated()
        self.assertIsNotNone(escalation_of(self.w(), dec["id"]))


# -- T9: report resolution and resumption (R189) ----------------------------------------------------------------------

class Resumption(OnRules3, unittest.TestCase):
    TASK = "t-blocked"

    def setUp(self) -> None:
        super().setUp()
        self.sc = Scenario(MANIFEST, FILES)

    def bound(self, kind: str, materiality: str = "MATERIAL", note: int = 1, **fields) -> dict:
        actor = agent("worker")
        target = {"units": ["arch"]} if kind != "CHALLENGE" else {"record": self.anchor()}
        extra = {"materiality": materiality, "blocking": True} if kind != "CHALLENGE" else \
            {"blocking": True, "serious": True, "inquiry": "CONFIRMATORY"}
        rec = record(kind, target=target, actor=actor, actor_class="AGENT", fields={**extra, **fields},
                     reason=("DECISION_NEEDED",) if kind == "HUMAN_QUESTION" else
                     ("ENVIRONMENT",) if kind == "BLOCKER" else ())
        rec = with_id({**rec, "binding": fresh(actor, self.TASK), "provenance": {"attempt": note}})
        self.sc.admit(rec)
        return rec

    def anchor(self) -> str:
        if not hasattr(self, "_anchor"):
            rec = report("FINDING", ["arch"])
            self.sc.admit(rec)
            self._anchor = rec["id"]
        return self._anchor

    def w(self) -> Workflow:
        return Workflow(self.sc.derive())

    def test_a_question_not_routed_a_coordinate_resumes_after_answer_or_moot(self) -> None:
        for outcome in ("ANSWER", "MOOT"):
            with self.subTest(outcome=outcome):
                self.sc = Scenario(MANIFEST, FILES)
                question = self.bound("HUMAN_QUESTION", note=1)
                (attention,) = resumption_blockers(self.w(), self.TASK)
                self.assertEqual(attention, Reports(self.w())._attention({"report": question["id"]}, "CRITICAL").id)
                self.sc.admit(hd(attention, outcome))
                self.assertEqual(resumption_blockers(self.w(), self.TASK), ())

    def test_a_blocker_also_needs_its_coordinate(self) -> None:
        blocker = self.bound("BLOCKER")
        blockers = resumption_blockers(self.w(), self.TASK)
        self.assertEqual(len(blockers), 2, "its attention and its COORDINATE")
        attention = Reports(self.w())._attention({"report": blocker["id"]}, "MATERIAL").id
        self.sc.admit(hd(attention, "ACKNOWLEDGE"))
        left = resumption_blockers(self.w(), self.TASK)
        self.assertEqual(left, (coordinate(self.w())[blocker["id"]].id,), "its COORDINATE still holds the task")

    def test_a_challenge_needs_its_adjudication(self) -> None:
        ch = self.bound("CHALLENGE")
        attention = Reports(self.w())._attention({"report": ch["id"]}, "CRITICAL").id
        self.assertIn(attention, resumption_blockers(self.w(), self.TASK))
        self.sc.admit(hd(attention, "ACKNOWLEDGE"))
        left = resumption_blockers(self.w(), self.TASK)
        self.assertTrue(left, "the ADJUDICATE stays open: the gate stays closed")
        self.assertTrue(all(o.kind == "ADJUDICATE" for o in self.w().obligations if o.id in left))
        self.sc.admit(adjudication(ch["id"], "DISMISSED"))
        self.assertEqual(resumption_blockers(self.w(), self.TASK), ())

    def test_two_blocking_reports_on_one_task(self) -> None:
        q1, q2 = self.bound("HUMAN_QUESTION", note=1), self.bound("HUMAN_QUESTION", note=2)
        a1 = Reports(self.w())._attention({"report": q1["id"]}, "CRITICAL").id
        self.sc.admit(hd(a1, "MOOT"))
        self.assertEqual(len(resumption_blockers(self.w(), self.TASK)), 1, "one answer cannot release the task")

    def test_an_escalated_blocking_report_waits_for_its_escalation_attention(self) -> None:
        blocker = self.bound("BLOCKER", materiality="ROUTINE")
        escalate = judgment("COORDINATION_DECISION", {"records": [blocker["id"]]}, "ESCALATE", actor=HUMAN_B,
                            fields={"tasks": []})
        self.sc.admit(escalate)
        a = escalation_of(self.w(), escalate["id"])
        self.assertEqual(resumption_blockers(self.w(), self.TASK), (a.id,))
        self.sc.admit(hd(a.id, "ACKNOWLEDGE"))
        self.assertEqual(resumption_blockers(self.w(), self.TASK), ())

    def test_records_answer_only_their_own_obligation(self) -> None:
        """An ``ADJUDICATION`` answers only ``ADJUDICATE``; a human decision only its attention (S-20, SD-212)."""

        ch = self.bound("CHALLENGE")
        self.sc.admit(adjudication(ch["id"], "DISMISSED"))
        attention = Reports(self.w())._attention({"report": ch["id"]}, "CRITICAL").id
        self.assertIn(attention, {o.id for o in self.w().obligations}, "the adjudication does not answer it")


class ResumeGate(unittest.TestCase):
    """The Dispatcher's journal refuses to resume while the predicate names an unresolved decision (SD-218: tested
    with a directly journaled suspension)."""

    def test_the_journal_refuses_then_resumes(self) -> None:
        from .test_phase_f_step8c import JournalStates

        case = JournalStates("test_a_finished_task_frees_its_obligation")
        case.setUp()
        try:
            from ssds.dispatcher.journal import Journal

            t, _ = case.issued()
            journal = Journal(case.home, "demo")
            journal.suspend(t.task_id, "BLOCKER")
            with mock.patch.object(Scenario, "__init__", _init3):
                sc = Scenario(MANIFEST, FILES)
            actor = agent("worker")
            question = record("HUMAN_QUESTION", target={"units": ["arch"]}, actor=actor, actor_class="AGENT",
                              fields={"materiality": "ROUTINE", "blocking": True}, reason=("DECISION_NEEDED",))
            question = with_id({**question, "binding": fresh(actor, t.task_id)})
            sc.admit(question)
            with self.assertRaises(ValueError):
                journal.resume(t.task_id, Workflow(sc.derive()))
            self.assertEqual(journal.suspended(), {t.task_id})
            (attention,) = resumption_blockers(Workflow(sc.derive()), t.task_id)
            sc.admit(hd(attention, "ANSWER"))
            journal.resume(t.task_id, Workflow(sc.derive()))
            self.assertEqual(journal.suspended(), frozenset())
        finally:
            case.doCleanups()


class ResumeGateChallenge(unittest.TestCase):
    """T9 composed with the gate: a blocking Serious Challenge bound to the task, its attention answered while its
    ``ADJUDICATE`` is open, keeps the journal from resuming; the adjudication then opens it."""

    def test_the_gate_waits_for_the_adjudication(self) -> None:
        from .test_phase_f_step8c import JournalStates

        case = JournalStates("test_a_finished_task_frees_its_obligation")
        case.setUp()
        try:
            from ssds.dispatcher.journal import Journal

            t, _ = case.issued()
            journal = Journal(case.home, "demo")
            journal.suspend(t.task_id, "Serious Challenge")
            with mock.patch.object(Scenario, "__init__", _init3):
                sc = Scenario(MANIFEST, FILES)
            anchor = report("FINDING", ["arch"])
            sc.admit(anchor)
            actor = agent("worker")
            ch = record("CHALLENGE", target={"record": anchor["id"]}, actor=actor, actor_class="AGENT",
                        fields={"blocking": True, "serious": True, "inquiry": "CONFIRMATORY"})
            ch = with_id({**ch, "binding": fresh(actor, t.task_id)})
            sc.admit(ch)
            attention = Reports(Workflow(sc.derive()))._attention({"report": ch["id"]}, "CRITICAL").id
            sc.admit(hd(attention, "ACKNOWLEDGE"))
            with self.assertRaises(ValueError):
                journal.resume(t.task_id, Workflow(sc.derive()))
            sc.admit(adjudication(ch["id"], "DISMISSED"))
            journal.resume(t.task_id, Workflow(sc.derive()))
            self.assertEqual(journal.suspended(), frozenset())
        finally:
            case.doCleanups()


class ResumeGate1(unittest.TestCase):
    """Under ``/1`` the gate reads F67's resume condition (R193; L9e-R4): a ``BLOCKER``'s ``COORDINATE`` still derived.
    This report is a ``HUMAN_QUESTION``, not a ``BLOCKER``, so nothing on ``/1`` waits on it and the task resumes, though
    the system-independent ``resumption_blockers`` names it."""

    def test_resumes_on_1(self) -> None:
        from .test_phase_f_step8c import JournalStates

        case = JournalStates("test_a_finished_task_frees_its_obligation")
        case.setUp()
        try:
            from ssds.dispatcher.journal import Journal

            t, _ = case.issued()
            journal = Journal(case.home, "demo")
            journal.suspend(t.task_id, "BLOCKER")
            sc = Scenario(MANIFEST, FILES)
            actor = agent("worker")
            question = record("HUMAN_QUESTION", target={"units": ["arch"]}, actor=actor, actor_class="AGENT",
                              fields={"materiality": "ROUTINE", "blocking": True}, reason=("DECISION_NEEDED",))
            sc.admit(with_id({**question, "binding": fresh(actor, t.task_id)}))
            self.assertTrue(resumption_blockers(Workflow(sc.derive()), t.task_id), "the predicate names it")
            journal.resume(t.task_id, Workflow(sc.derive()))
            self.assertEqual(journal.suspended(), frozenset())
        finally:
            case.doCleanups()


# -- T10: the consumers (R190, R191) ----------------------------------------------------------------------------------

class Consumers(OnRules3, unittest.TestCase):
    def test_the_inspector_shows_outcomes_effects_and_the_counted_answer(self) -> None:
        sc = Scenario(MANIFEST, FILES, policy='schema = 1\n[workflow]\nstanding_plan = "plan.standing"\n')
        question = report("HUMAN_QUESTION", ["arch"], reasons=("DECISION_NEEDED",))
        sc.admit(question)
        w = Workflow(sc.derive())
        a = next(o for o in w.obligations if o.target == {"report": question["id"]})
        entry = next(e for e in renderer(w).inspector()["entries"] if e["obligation"] == a.id)
        self.assertIn("ANSWER", entry["allowed_outcomes"])
        self.assertIn("fields.content_ref", entry["allowed_outcomes"])
        self.assertNotIn("ACKNOWLEDGE records", entry["allowed_outcomes"], "a question's X cell is not offered")
        self.assertEqual(entry["evidence_core"]["answer_state"]["attention_kind"], "REPORT_QUESTION")
        one, two = hd(a.id, "MOOT"), hd(a.id, "ANSWER")
        sc.admit(one, two)  # injected tie: the inspector shows the conflict
        w = Workflow(sc.derive())
        entry = next(e for e in renderer(w).inspector()["entries"] if e["obligation"] == a.id)
        self.assertEqual(entry["evidence_core"]["answer_state"]["conflict"], sorted((one["id"], two["id"])))

    def test_unfloored_failures_reads_the_latched_event(self) -> None:
        self._unfloored(rules3_on=True)

    def _unfloored(self, rules3_on: bool) -> None:
        from . import _scenario as sc_module
        from . import test_assessment as ta
        from .test_assessment import Runs

        with mock.patch.object(ta, "UNITS", ta.UNITS.replace('kind = "D4"', 'kind = "D2"')), \
                mock.patch.object(ta, "POLICY", 'schema = 1\n[domains.D2]\nevidence = true\n' + ta.RUNNERS):
            r = Runs()
            t0, t1 = r.tree("T0"), r.tree("T1", **{"a.py": "v = 2\n"})
            failing = r.fail(r.run(t0, ta.BAD))
            r.run(t0, ta.BAD)
            good = r.run(t1, ta.GOOD)
            view = r.sc.view(t0)
            r.sc.admit(*attested(judgment("EVIDENCE_ASSESSMENT", {"realization": good["id"], "obligation": ta.OBL},
                                          "PASS", actor=agent("assessor"), actor_class="AGENT",
                                          basis=[sc_module.on_record(good["id"]), sc_module.content("spec", view.rev("spec"))],
                                          fields={"mode": "ORDINARY", "reading": {"unit": "spec", "rev": view.rev("spec")}})))
            w = Workflow(r.sc.derive())
            floor = next(o for o in w.obligations if o.target == {"floor": f"disagreement:{failing['id']}"})
            self.assertEqual(w.briefing.unfloored_failures(), [])
            r.sc.admit(hd(floor.id, "ACKNOWLEDGE"))
            w = Workflow(r.sc.derive())
            self.assertNotIn(floor.id, {o.id for o in w.obligations}, "the answered floor left the open set")
            self.assertEqual(w.briefing.unfloored_failures(), [], "but its event was raised")

    def test_the_no_judge_waits_edge_and_the_brief_lines(self) -> None:
        from .test_gate_lift_l8m_derivation import NoJudge

        case = NoJudge("test_ready_then_waiting_with_the_veto_kept")
        case.setUp()
        w = case.w()
        o = case.disagreement(w)
        a = next(x for x in w.obligations if x.target == {"waiting": o.id})
        self.assertIn(a.id, renderer(w).waits()[o.id], "the underlying obligation waits on its attention")
        self.assertEqual(renderer(w).consequence(a), "MATERIAL")
        case.sc.admit(hd(a.id, "ACKNOWLEDGE"))
        w = case.w()
        line = renderer(w)._attention_line(a)
        self.assertIn("(MATERIAL)", line)
        self.assertIn("WAITING: answered by", line)
        # R190 on the decision brief's lines: the counted answer's actor, outcome and force, the onset and remedy,
        # and each allowed outcome with its effect and ANSWER's required content
        self.assertIn(f'"actor": "{HUMAN}"', line)
        self.assertIn('"outcome": "ACKNOWLEDGE"', line)
        self.assertIn('"in_force": true', line)
        self.assertIn(f'"onset": {a.params["onset"]}', line)
        self.assertIn('"remedy"', line)
        self.assertIn("ANSWER requires fields.content_ref", line)
        self.assertIn("ACKNOWLEDGE records", line)
        self.assertNotIn("MOOT records", line, "a condition's X cell is not offered")
        entry = next(e for e in renderer(w).inspector()["entries"] if e["obligation"] == a.id)
        self.assertEqual(entry["evidence_core"]["answer_state"]["onset"], a.params["onset"])
        self.assertIn("remedy", entry["evidence_core"]["answer_state"])


class Consumers1(unittest.TestCase):
    """``/1``'s injected answered floor: the digest no longer lists the failure as never floored (R191's disclosed
    every-system correction)."""

    def test_an_injected_answer_to_the_floor(self) -> None:
        Consumers._unfloored(self, rules3_on=False)


# -- T11: the control families on /3 ----------------------------------------------------------------------------------

class LateOneAnswer3(OnRules3, cov.LateAttentionOneAnswer):
    pass


class LateAdmitted3(OnRules3, cov.LateAttentionAdmitted):
    pass


class NotSettled3(OnRules3, l6c.NotSettled):
    pass


class ControlFamilies(OnRules3, unittest.TestCase):
    """On ``/3`` a control family's target keeps R30's codes whatever its state, through the real authorization owner
    and ``Legality`` given the held head's classification (R186)."""

    def codes(self, late, record_) -> set[str]:
        """Step 3 in the trial holding ``record_`` (``authorize``'s per-record owner), and step 7 at the held head,
        given the held head's classification (R186); the record is then left admitted in the fixture."""

        legality = Legality(late.head())
        classification = legality.classification
        late.sc.admit(record_)
        trial = late.head()
        return _record_codes(record_, None, trial, None, None, frozenset(), classification) | legality.codes(record_)

    def test_an_answered_late_attention_keeps_r30s_codes(self) -> None:
        late = cov.Late()
        attention = late.attention()
        late.sc.admit(cov.human(attention, "ACCEPT"))
        self.assertTrue(Legality(late.head()).classification.is_control(attention))
        self.assertEqual(self.codes(late, cov.human(attention, "REJECT")), {"OBLIGATION_NOT_DERIVED"})
        late = cov.Late()
        late.sc.admit(cov.human(attention, "ACCEPT"))
        self.assertEqual(self.codes(late, cov.human(attention, "ACKNOWLEDGE")),
                         {"OBLIGATION_NOT_DERIVED", "SCHEMA_UNSUPPORTED"})

    def test_a_fence_attention_ended_by_lateness_keeps_r30s_codes(self) -> None:
        late = cov.Late()
        d = late.head()
        fence = Reports(Workflow(d)).fence_attention(late.n).id
        self.assertNotIn(fence, {o.id for o in Workflow(d).obligations}, "ended: late(n)")
        self.assertTrue(Legality(d).classification.is_control(fence))
        self.assertEqual(self.codes(late, cov.human(fence, "MOOT")), {"OBLIGATION_NOT_DERIVED", "SCHEMA_UNSUPPORTED"})

    def test_a_second_answer_to_an_answered_fence_keeps_r30s_codes(self) -> None:
        late = cov.Late(land=False)
        fence = Reports(Workflow(late.head())).fence_attention(late.n).id
        late.sc.admit(cov.human(fence, "REJECT"))
        self.assertNotIn(fence, {o.id for o in Workflow(late.head()).obligations}, "answered: no longer derived")
        self.assertEqual(self.codes(late, cov.human(fence, "ACCEPT")), {"OBLIGATION_NOT_DERIVED"})

    def test_a_fence_correction_keeps_auth_supersedes(self) -> None:
        late = cov.Late(land=False)
        d = late.head()
        fence = Reports(Workflow(d)).fence_attention(late.n).id
        first = cov.human(fence, "REJECT")
        late.sc.admit(first)
        second = with_id(judgment("HUMAN_DECISION", {"obligation": fence}, "ACCEPT", supersedes=[first["id"]]))
        self.assertIn("AUTH_SUPERSEDES", self.codes(late, second))


if __name__ == "__main__":
    unittest.main()
