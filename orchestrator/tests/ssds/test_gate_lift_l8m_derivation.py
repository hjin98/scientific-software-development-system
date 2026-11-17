"""Gate-lift plan §4.10, L8m: derivation-only cases of the attention owner on ``ssds-rules/3`` (readings R182-R191;
SD-210, SD-213, SD-216). **Derivation-only:** these ledgers are synthetic chains (``_scenario.Scenario`` with its
genesis on ``ssds-rules/3``) whose records are written straight into admission entries, so no Admission step runs.
They pin what the real derivation derives for states signed Admission can reach (and, where a case says so, injected
ones it cannot: an equal-position tie). Signed-Admission cases are in ``test_gate_lift_l8m_admission``. Expected values
come from the detailing's text, S-19 to S-21 and the cases they name, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation import Attentions, Workflow
from ssds.derivation.attention import BUDGET, FE, NO_JUDGE, OFFER, REMEDY
from ssds.derivation.workflow import FE_WAIT_ATTENTION, READY, WAITING
from ssds.ledger.read import L8KN_RULESET, with_id

from ._fixtures import record
from ._scenario import HUMAN_B, OWNER, Scenario, adjudication, agent, attested, challenge, judgment, on_record
from .test_gate_lift_l8d import Object
from .test_gate_lift_l8f import on
from .test_phase_g_step2b import DOC, FILES, digest
from .test_phase_g_step2d import quarantining

HUMAN = "human:SHA256:test"


def rules3(sc: Scenario) -> Scenario:
    """The scenario's genesis on ``ssds-rules/3`` (as ``test_gate_lift_l8i_modes.scenario``); before any other entry."""

    assert len(sc.entries) == 1
    genesis = sc.entries[0]["lifecycle"]
    sc.entries[0]["lifecycle"] = with_id({**genesis, "ruleset": {**genesis["ruleset"], "system": L8KN_RULESET}})
    return sc


def hd(attention: str, outcome: str, *, actor: str = HUMAN, supersedes=(), frame="ADMITTED", note: int = 0) -> dict:
    fields = {"content_ref": {"digest": "sha256:" + "c" * 64}} if outcome == "ANSWER" else {}
    rec = record("HUMAN_DECISION", target={"obligation": attention}, outcome=outcome, actor=actor, fields=fields,
                 supersedes=supersedes, frame=frame)
    return with_id({**rec, "provenance": {"attempt": note}}) if note else rec


def finding(materiality: str = "MATERIAL", note: int = 1) -> dict:
    rec = record("FINDING", target={"units": ["doc"]}, actor=HUMAN, fields={"materiality": materiality})
    return with_id({**rec, "provenance": {"attempt": note}})


def codes(sc: Scenario, rec: dict) -> set[str]:
    """Steps 3 and 7 for ``rec`` at this head (the real authorization owner in the trial holding it, ``Legality`` at the
    held head with its classification, R186); the fixture is left as it was."""

    from ssds.admission.authorize import _record_codes
    from ssds.admission.legality import Legality

    legality = Legality(sc.derive())
    classification = legality.classification
    sc.admit(rec)
    try:
        return _record_codes(rec, None, sc.derive(), None, None, frozenset(), classification) | legality.codes(rec)
    finally:
        sc.entries.pop()


def cells(case: unittest.TestCase, sc: Scenario, attention, admitted: set[str]) -> None:
    """T1: every outcome's codes on ``attention``: an admitted cell none, an ``X`` cell exactly
    ``OBLIGATION_OUTCOME_INVALID`` (S-19)."""

    for outcome in ("ACKNOWLEDGE", "ANSWER", "ACCEPT", "REJECT", "REDIRECT", "MOOT"):
        with case.subTest(attention=attention.target_json[:40], outcome=outcome):
            expected = set() if outcome in admitted else {"OBLIGATION_OUTCOME_INVALID"}
            case.assertEqual(codes(sc, hd(attention.id, outcome)), expected)


def scenario3(build):
    """Run a fixture builder with every ``Scenario`` it makes on ``ssds-rules/3``."""

    from unittest import mock

    init = Scenario.__init__

    def init3(self, *args, **kwargs):
        init(self, *args, **kwargs)
        rules3(self)

    with mock.patch.object(Scenario, "__init__", init3):
        return build()


def budget_scenario():
    """A quarantined delta whose investigator step has spent a budget of 1 (``test_gate_lift_l8d``'s ``Object``)."""

    sc = rules3(Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy="schema = 1\n[workflow]\nbudget = 1\n"))
    quarantining(sc)
    ob = Object.__new__(Object)
    ob.sc, ob.a, ob.counter = sc, digest(sc, 1), 0
    ob.delta = {"absorption": ob.a, "key": ["doc.a", "scope"]}
    (step,) = [o for o in Workflow(sc.derive()).obligations if o.kind == "INTAKE" and o.target == ob.delta]
    ob.result(step)
    return sc, ob, step


def amendment_floor() -> Scenario:
    """S-18's plan-amendment floor (``test_step5_review``'s b5): an accepted plan whose objective changes."""

    from ._scenario import content
    from .test_routes import Flow

    def build():
        f = Flow()
        f.sc.absorb({"plans/work.md": f.sc.files["plans/work.md"].replace("Adaptive solver.", "A different goal.")})
        sc = f.sc
        o, i = sc.rev("plan.work.objective"), sc.rev("plan.work.item")
        sc.admit(judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=agent("reviewer"),
                          actor_class="AGENT", basis=[content("plan.work.objective", o),
                                                      content("plan.work.item", i, "PLAN_CONTROL")],
                          fields={"objective": {"unit": "plan.work.objective", "rev": o},
                                  "items": [{"unit": "plan.work.item", "rev": i}]}))
        return sc

    return scenario3(build)


def disagreement_floor(three: bool):
    """S-18's disagreement floor (``test_step5_review``'s b8): a counting failure on D2 authority. Returns the scenario
    and the floor attention."""

    from unittest import mock

    from . import _scenario as sc_module
    from . import test_assessment as ta
    from .test_assessment import Runs

    def build():
        with mock.patch.object(ta, "UNITS", ta.UNITS.replace('kind = "D4"', 'kind = "D2"')), \
                mock.patch.object(ta, "POLICY", 'schema = 1\n[domains.D2]\nevidence = true\n' + ta.RUNNERS):
            r = Runs()
            t0, t1 = r.tree("T0"), r.tree("T1", **{"a.py": "v = 2\n"})
            failing = r.fail(r.run(t0, ta.BAD))
            r.run(t0, ta.BAD)
            good = r.run(t1, ta.GOOD)
            view = r.sc.view(t0)
            r.sc.admit(*attested(judgment(
                "EVIDENCE_ASSESSMENT", {"realization": good["id"], "obligation": ta.OBL}, "PASS",
                actor=agent("assessor"), actor_class="AGENT",
                basis=[sc_module.on_record(good["id"]), sc_module.content("spec", view.rev("spec"))],
                fields={"mode": "ORDINARY", "reading": {"unit": "spec", "rev": view.rev("spec")}})))
            return r.sc, failing

    sc, failing = scenario3(build) if three else build()
    floor = next(o for o in attentions(Workflow(sc.derive())) if o.target == {"floor": f"disagreement:{failing['id']}"})
    return sc, floor


def attentions(w: Workflow) -> list:
    return [o for o in w.obligations if o.kind == "HUMAN_ATTENTION"]


def find(w: Workflow, **target):
    found = [o for o in attentions(w) if all(o.target.get(k) == v for k, v in target.items())]
    return found[0] if found else None


class Notification(unittest.TestCase):
    """A report's attention on ``/3``: counting, acting, force and loss (T6)."""

    def setUp(self) -> None:
        self.sc = rules3(Scenario(DOC, FILES))
        self.report = finding()
        self.sc.admit(self.report)
        self.a = find(self.w(), report=self.report["id"])
        self.assertIsNotNone(self.a)

    def w(self) -> Workflow:
        return Workflow(self.sc.derive())

    def counted(self):
        return Attentions.of(self.w()).count(self.a.id, "REPORT_NOTIFICATION")

    def test_first_in_force_counts_and_closes(self) -> None:
        first, second = hd(self.a.id, "ACKNOWLEDGE"), hd(self.a.id, "MOOT")
        self.sc.admit(first)
        self.sc.admit(second)
        self.assertEqual(self.counted().counted, first["id"])
        self.assertIsNone(find(self.w(), report=self.report["id"]))

    def test_a_nonhuman_or_unallowed_record_never_counts(self) -> None:
        self.sc.admit(hd(self.a.id, "ACCEPT"))
        self.sc.admit(with_id({**hd(self.a.id, "ACKNOWLEDGE", actor=agent("x")), "actor_class": "AGENT"}))
        self.assertIsNone(self.counted().counted)
        self.assertIsNotNone(find(self.w(), report=self.report["id"]))

    def test_an_equal_position_tie_conflicts(self) -> None:
        """Injected (Admission never admits two answers to one attention in one request, R186)."""

        one, two = hd(self.a.id, "ACKNOWLEDGE"), hd(self.a.id, "MOOT")
        self.sc.admit(one, two)
        w = self.w()
        a = find(w, report=self.report["id"])
        self.assertIsNotNone(a, "no answer counts")
        self.assertEqual(Attentions.of(w).count(a.id, "REPORT_NOTIFICATION").conflict,
                         tuple(sorted((one["id"], two["id"]))))
        self.assertEqual(w.readiness(a).state, WAITING)
        self.assertIn("conflicting answers", w.readiness(a).waiting_on[0])

    def test_a_blocked_or_revoked_answer_reopens(self) -> None:
        answer = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(answer)
        self.assertIsNone(find(self.w(), report=self.report["id"]))
        blocking = challenge({"record": answer["id"]}, blocking=True, actor=HUMAN_B)
        self.sc.admit(blocking)
        reopened = find(self.w(), report=self.report["id"])
        self.assertIsNotNone(reopened, "a blocked answer stops counting")
        self.assertEqual(self.w().readiness(reopened).state, READY)
        self.sc.admit(adjudication(blocking["id"], "UPHELD"))
        self.assertIsNotNone(find(self.w(), report=self.report["id"]), "revoked: still reopened")

    def test_a_replacement_blocked_revives_nothing(self) -> None:
        first = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(first)
        second = hd(self.a.id, "MOOT", supersedes=[first["id"]])
        self.sc.admit(second)
        self.assertEqual(self.counted().counted, second["id"])
        self.sc.admit(challenge({"record": second["id"]}, blocking=True, actor=HUMAN_B))
        self.assertIsNone(self.counted().counted, "the corrected answer stays superseded")
        self.assertIsNotNone(find(self.w(), report=self.report["id"]))

    def test_a_foreign_supersession_is_ignored_for_counting(self) -> None:
        first = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(first)
        self.sc.admit(hd(self.a.id, "MOOT", actor=OWNER, supersedes=[first["id"]]))
        self.assertEqual(self.counted().counted, first["id"])

    def test_a_later_answer_to_a_conflicted_attention_is_answered(self) -> None:
        from ssds.admission.legality import Legality

        self.sc.admit(hd(self.a.id, "ACKNOWLEDGE"), hd(self.a.id, "MOOT"))  # injected tie
        self.assertEqual(Legality(self.sc.derive()).codes(hd(self.a.id, "ANSWER")), {"OBLIGATION_ANSWERED"})

    def test_a_reclassified_unanswered_notification_is_not_derived(self) -> None:
        from ssds.admission.legality import Legality

        self.sc.admit(judgment("MATERIALITY_RECLASSIFICATION", {"record": self.report["id"]}, "ROUTINE",
                               actor=agent("principal"), actor_class="AGENT"))
        self.assertIsNone(find(self.w(), report=self.report["id"]), "reclassified ROUTINE: no attention (§15.6)")
        self.assertEqual(Legality(self.sc.derive()).codes(hd(self.a.id, "ACKNOWLEDGE")), {"OBLIGATION_NOT_DERIVED"})

    def test_a_pre_loss_answer_is_withheld_and_the_attention_reopens(self) -> None:
        self.sc.admit(hd(self.a.id, "ACKNOWLEDGE"))
        self.assertIsNone(find(self.w(), report=self.report["id"]))
        self.sc.recovery()
        self.assertIsNotNone(find(self.w(), report=self.report["id"]), "withheld by the loss boundary (cont)")

    def test_continuity_holding_only_the_superseded_original_does_not_revive_it(self) -> None:
        """A loss boundary whose continuity attestation holds everything but the replacement (``COMPLEMENT`` listing
        it): the replacement is withheld, the corrected original stays superseded, and the attention reopens."""

        first = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(first)
        second = hd(self.a.id, "MOOT", supersedes=[first["id"]])
        self.sc.admit(second)
        self.sc.recovery()
        (loss,) = self.sc.derive().s.of_kind("LEDGER_LOSS")
        self.sc.admit(judgment("CONTINUITY_ATTESTATION", {"loss": loss}, None, actor=OWNER,
                               fields={"scope_form": "COMPLEMENT", "listed": [second["id"]], "evidence": []}))
        s = self.sc.derive().s
        self.assertTrue(s.cont(first["id"]), "the original is held")
        self.assertFalse(s.cont(second["id"]), "the replacement is withheld")
        self.assertIsNone(self.counted().counted, "no earlier answer revives")
        self.assertIsNotNone(find(self.w(), report=self.report["id"]))

    def test_matching_bytes_never_revive(self) -> None:
        answer = hd(self.a.id, "ACKNOWLEDGE")
        self.sc.admit(answer)
        self.sc.recovery()
        self.assertIsNone(self.counted().counted)


class Table19(unittest.TestCase):
    """T1: the owner's table is S-19's, every kind-by-outcome cell (SD-210, SD-214), read from the batch's table."""

    S19 = {  # kind: (ACKNOWLEDGE, ANSWER, ACCEPT, REJECT, REDIRECT, MOOT); True is an admitted cell
        "REPORT_NOTIFICATION": (True, True, False, False, False, True),
        "REPORT_QUESTION": (False, True, False, False, False, True),
        "ESCALATION": (True, True, False, False, False, True),
        "NO_ELIGIBLE_JUDGE": (True, True, False, False, False, False),
        "INTEGRITY_FLOOR": (True, True, False, False, False, True),
        "PLAN_AMENDMENT": (True, True, False, False, False, True),
        "DISAGREEMENT_FLOOR": (True, True, False, False, False, True),
        "DELEGATE_FLOOR": (True, True, False, False, False, True),
        "F_E": (True, True, False, False, False, False),
        "SPENT_BUDGET": (True, True, False, False, False, False),
        "UNOWNED_OFFER": (True, True, False, False, False, False),
    }

    def test_every_cell(self) -> None:
        from ssds.derivation.attention import OUTCOMES

        order = ("ACKNOWLEDGE", "ANSWER", "ACCEPT", "REJECT", "REDIRECT", "MOOT")
        self.assertEqual(set(OUTCOMES), set(self.S19))
        for kind, cells in self.S19.items():
            for outcome, admitted in zip(order, cells):
                with self.subTest(kind=kind, outcome=outcome):
                    self.assertEqual(outcome in OUTCOMES[kind], admitted)


class KindCells(unittest.TestCase):
    """T1 for the kinds whose fixtures are hand-built chains: the integrity, delegate, disagreement and plan-amendment
    floors, F-e, a spent budget and the unowned offer, through the real step-3 and step-7 owners, with each floor's
    answer closing only its attention (derivation-only ledgers)."""

    NOTICE = {"ACKNOWLEDGE", "ANSWER", "MOOT"}
    CONDITION = {"ACKNOWLEDGE", "ANSWER"}

    def test_the_disagreement_floor(self) -> None:
        sc, floor = disagreement_floor(three=True)
        cells(self, sc, floor, self.NOTICE)
        self.notice_closes(sc, floor, "DISAGREEMENT_FLOOR")

    def notice_closes(self, sc, floor, kind: str) -> None:
        """The kind is recognized from the real target, and each allowed answer (``ACKNOWLEDGE``, ``ANSWER``, ``MOOT``)
        closes only that attention (S-19's A, Q and M cells; Codex's recheck B1)."""

        w = Workflow(sc.derive())
        self.assertEqual(Attentions.of(w).kind(floor), kind)
        before = {o.id for o in w.obligations} - {floor.id}
        for outcome in sorted(self.NOTICE):
            with self.subTest(kind=kind, outcome=outcome):
                sc.admit(hd(floor.id, outcome))
                try:
                    after = {o.id for o in Workflow(sc.derive()).obligations}
                    self.assertNotIn(floor.id, after, "the counted answer closes the attention")
                    self.assertEqual(after, before, "and changes nothing else")
                finally:
                    sc.entries.pop()

    def condition_waits(self, sc, attention, kind: str) -> None:
        """Each allowed answer (``ACKNOWLEDGE``, ``ANSWER``) leaves a condition derived, ``WAITING`` on its remedy, with
        every other obligation and readiness unchanged (S-19's W cells, SD-213)."""

        w = Workflow(sc.derive())
        self.assertEqual(Attentions.of(w).kind(attention), kind)
        before = {o.id: w.readiness(o) for o in w.obligations if o.id != attention.id}
        for outcome in sorted(self.CONDITION):
            with self.subTest(kind=kind, outcome=outcome):
                sc.admit(hd(attention.id, outcome))
                try:
                    w = Workflow(sc.derive())
                    still = next((o for o in w.obligations if o.id == attention.id), None)
                    self.assertIsNotNone(still, "the condition stays derived")
                    self.assertEqual(w.readiness(still).state, WAITING)
                    self.assertEqual({o.id: w.readiness(o) for o in w.obligations if o.id != attention.id}, before,
                                     "the underlying waits and every other obligation are unchanged")
                finally:
                    sc.entries.pop()

    def test_an_integrity_floor(self) -> None:
        def build():
            from .test_gate_lift_l7b import OrderIndependentViews

            m, _ = OrderIndependentViews().forged()  # an INTEGRITY_HALT finding (L7b's forged merge branch)
            return m.sc

        sc = scenario3(build)
        floor = next(o for o in attentions(Workflow(sc.derive())) if str(o.target.get("floor", "")).startswith("integrity:"))
        cells(self, sc, floor, self.NOTICE)
        self.notice_closes(sc, floor, "INTEGRITY_FLOOR")

    def test_a_delegate_floor(self) -> None:
        def build():
            from .test_conformance import SECONDARY, SLOTS, accepted_plan, submit
            from .test_lint import item_block

            block = item_block(secondary=SECONDARY, scientific="APPLIES",
                               slots='["claims", "unverified_assumptions", "deviations", "findings", "null_envelope", '
                                     '"variant_search", "tension_search", "choices", "retention", "delegate_returns"]')
            sc = accepted_plan(block)
            ref = {"store": "HOME", "digest": "sha256:" + "a" * 64, "media_type": "text/markdown"}
            slots = dict(SLOTS, **{k: {"none": "NOT_APPLICABLE"} for k in (
                "null_envelope", "variant_search", "tension_search", "choices", "retention", "delegate_returns")},
                findings=[{"finding": ref, "materiality": "MATERIAL"}])
            submit(sc, {"src/solver.py": "def step():\n    return 2\n"}, slots=slots)  # a material finding (§15.4)
            return sc

        sc = scenario3(build)
        floor = next(o for o in attentions(Workflow(sc.derive())) if str(o.target.get("floor", "")).startswith("delegate:"))
        cells(self, sc, floor, self.NOTICE)
        self.notice_closes(sc, floor, "DELEGATE_FLOOR")

    def test_the_plan_amendment_floor(self) -> None:
        sc = amendment_floor()
        floor = next(o for o in attentions(Workflow(sc.derive())) if str(o.target.get("floor", "")).startswith("objective:"))
        cells(self, sc, floor, self.NOTICE)
        self.notice_closes(sc, floor, "PLAN_AMENDMENT")

    def test_fe(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        sc.manifest = "schema = [\n"
        sc.absorb({})
        a = next(o for o in attentions(Workflow(sc.derive())) if o.params.get("reason") == "F-e")
        cells(self, sc, a, self.CONDITION)
        self.condition_waits(sc, a, "F_E")

    def test_a_spent_budget(self) -> None:
        sc, _, step = budget_scenario()
        a = find(Workflow(sc.derive()), intake=step.id)
        cells(self, sc, a, self.CONDITION)
        self.condition_waits(sc, a, "SPENT_BUDGET")

    def test_the_unowned_offer(self) -> None:
        case = Offer("test_ready_then_waiting_and_never_a_disposition")
        case.setUp()
        a = find(Workflow(case.sc.derive()), offer=case.offer)
        cells(self, case.sc, a, self.CONDITION)
        self.condition_waits(case.sc, a, "UNOWNED_OFFER")


class Acting(unittest.TestCase):
    """T6: acting is Manual §5.2's (``State.acts``): a record declaring an integrated enactment's frame counts; one
    declaring a frame that is not integrated does not."""

    def test_an_integrated_frame_answer_counts_and_a_nonacting_one_does_not(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        report = finding()
        sc.admit(report)
        a = find(Workflow(sc.derive()), report=report["id"])
        _, result = sc.integrate({"doc.md": "# Doc\nchanged\n"}, agent("impl"), "t-1")
        x = result["target"]["transformation"]
        acting = hd(a.id, "ACKNOWLEDGE", frame={"transformation": x})
        self.assertTrue(sc.derive().s.acts(result["id"]))
        sc.admit(acting)
        self.assertEqual(Attentions.of(Workflow(sc.derive())).count(a.id, "REPORT_NOTIFICATION").counted, acting["id"])

        sc2 = rules3(Scenario(DOC, FILES))
        sc2.admit(report)
        nonacting = hd(a.id, "ACKNOWLEDGE", frame={"transformation": "sha256:" + "e" * 64})
        sc2.admit(nonacting)
        self.assertIsNone(Attentions.of(Workflow(sc2.derive())).count(a.id, "REPORT_NOTIFICATION").counted)


class NoJudge(unittest.TestCase):
    """T8's no-eligible-judge condition (SD-213; R183, R188): an agent's foreign ``REJECT`` vetoing an attested
    ``ABSORB`` derives a route-less disagreement waiting on "no eligible judge" (L8f's R161 case), on ``/3``."""

    ROOT = "human:SHA256:root"
    POLICY = f'schema = 1\n[domains.""]\nowner = "{ROOT}"\nadjudicators = ["{ROOT}"]\n'

    def setUp(self) -> None:
        self.sc = rules3(Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy=self.POLICY))
        quarantining(self.sc)
        self.position_before = self.sc.position
        a = digest(self.sc, 1)
        absorb = judgment("INTAKE_DISPOSITION", {"absorption": a}, "ABSORB", actor=HUMAN_B, basis=[on(a)])
        self.sc.admit(*attested(absorb))
        self.reject = judgment("INTAKE_DISPOSITION", {"absorption": a}, "REJECT", actor=agent("x"),
                               actor_class="AGENT", basis=[on(a)])
        self.onset = self.sc.position
        self.sc.admit(self.reject)

    def w(self) -> Workflow:
        return Workflow(self.sc.derive())

    def disagreement(self, w):
        found = [o for o in w.of_kind("ADJUDICATE_DISAGREEMENT") if o.target == {"record": self.reject["id"]}]
        return found[0] if found else None

    def test_ready_then_waiting_with_the_veto_kept(self) -> None:
        w = self.w()
        o = self.disagreement(w)
        self.assertIsNotNone(o)
        self.assertEqual(w.readiness(o).waiting_on, ("no eligible judge",))
        a = find(w, waiting=o.id)
        self.assertEqual(a.params, {"onset": self.onset})
        self.assertEqual(w.readiness(a).state, READY)
        self.sc.admit(hd(a.id, "MOOT"))  # an X cell: never counts
        w = self.w()
        self.assertEqual(w.readiness(self.disagreement(w)).waiting_on, ("no eligible judge",),
                         "no record repairs the underlying wait")
        self.assertIsNotNone(find(w, waiting=o.id))
        self.assertEqual(w.readiness(find(w, waiting=o.id)).state, READY)
        answer = hd(a.id, "ACKNOWLEDGE")
        self.sc.admit(answer)
        w = self.w()
        a2 = find(w, waiting=o.id)
        self.assertIsNotNone(a2, "an answered condition stays derived (SD-213)")
        self.assertEqual(a2.id, a.id, "the same occurrence")
        self.assertEqual(w.readiness(a2), type(w.readiness(a2))(
            WAITING, (f"answered by {answer['id']} (ACKNOWLEDGE); still waits on {REMEDY[NO_JUDGE]}",)))
        self.assertEqual(w.readiness(self.disagreement(w)).waiting_on, ("no eligible judge",), "the veto stands")

    def test_a_lost_answer_makes_it_ready_with_the_wait_unchanged(self) -> None:
        o = self.disagreement(self.w())
        a = find(self.w(), waiting=o.id)
        self.sc.admit(hd(a.id, "ACKNOWLEDGE"))
        self.assertEqual(self.w().readiness(find(self.w(), waiting=o.id)).state, WAITING)
        self.sc.recovery()
        w = self.w()
        self.assertEqual(find(w, waiting=o.id).id, a.id, "the same occurrence")
        self.assertEqual(w.readiness(find(w, waiting=o.id)).state, READY, "READY for a fresh answer")
        self.assertEqual(w.readiness(self.disagreement(w)).waiting_on, ("no eligible judge",))

    def test_onset_at_a_genesis_boundary(self) -> None:
        """Conditions holding since genesis (this ledger's other route-less judgments) have onset 0."""

        w = self.w()
        zero = [o for o in attentions(w) if "waiting" in o.target and o.params.get("onset") == 0]
        self.assertTrue(zero)
        for o in zero:
            self.assertIn(o.id, {x.id for x in attentions(Workflow.historical(self.sc.derive().s.h, 0))})

    def test_onset_absent_before_first_appearance_and_cold_equals_warm(self) -> None:
        cold = Workflow(self.sc.derive())
        a = find(cold, waiting=self.disagreement(cold).id)
        self.sc.admit(finding(note=5))  # an unrelated admission keeps the occurrence
        warm = self.w()
        warm.at(self.sc.position - 2).obligations  # noqa: B018 - warm the history's cache
        self.assertEqual(find(warm, waiting=self.disagreement(warm).id).id, a.id)
        earlier = Workflow.historical(self.sc.derive().s.h, self.onset - 1)
        self.assertIsNone(self.disagreement(earlier), "the obligation is not derived before its onset")
        self.assertFalse([o for o in attentions(earlier) if o.target == {"waiting": self.disagreement(cold).id}])
        self.assertEqual(a.params["onset"], self.onset)

    def test_no_onset_bearing_attention_in_base_obligations_or_the_binding_index(self) -> None:
        w = self.w()
        bearing = {o.id for o in attentions(w) if "onset" in o.params}
        self.assertTrue(bearing)
        self.assertFalse(bearing & {o.id for o in w.base_obligations})
        self.assertFalse(bearing & set(w.binding_index()))


class Intake(unittest.TestCase):
    """T8's F-e and spent-budget conditions (R188): the attention is derived and named by the step's wait, which
    stays."""

    def test_fe_restores_its_attention_and_keeps_the_wait(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        sc.manifest = "schema = [\n"
        sc.absorb({})
        w = Workflow(sc.derive())
        step = next(o for o in w.obligations if o.kind == "INTAKE" and o.target.get("absorption") == "")
        a = find(w, intake=step.id)
        self.assertIsNotNone(a, "S-3's waits: HUMAN_ATTENTION, restored (R147's carried assertion)")
        self.assertEqual(a.params, {"reason": "F-e", "onset": sc.position - 1})
        self.assertEqual(w.readiness(step), type(w.readiness(step))(WAITING, (FE_WAIT_ATTENTION.format(attention=a.id),)))
        self.assertEqual(w.readiness(a).state, READY)
        answer = hd(a.id, "ANSWER")
        sc.admit(answer)
        w = Workflow(sc.derive())
        self.assertEqual(w.readiness(step).state, WAITING, "the F-e impossibility remains")
        self.assertEqual(w.readiness(find(w, intake=step.id)).state, WAITING)
        self.assertIn(answer["id"], w.readiness(find(w, intake=step.id)).waiting_on[0])

    def test_budget(self) -> None:
        sc = rules3(Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy="schema = 1\n[workflow]\nbudget = 1\n"))
        quarantining(sc)
        ob = Object.__new__(Object)
        ob.sc, ob.a, ob.counter = sc, digest(sc, 1), 0
        ob.delta = {"absorption": ob.a, "key": ["doc.a", "scope"]}
        (step,) = [o for o in Workflow(sc.derive()).obligations if o.kind == "INTAKE" and o.target == ob.delta]
        ob.result(step)
        w = Workflow(sc.derive())
        a = find(w, intake=step.id)
        self.assertIsNotNone(a)
        self.assertEqual(a.params["reason"], "budget")
        self.assertIn(a.id, w.readiness(step).waiting_on[0])
        sc.admit(hd(a.id, "ACKNOWLEDGE"))
        w = Workflow(sc.derive())
        self.assertEqual(w.intake_iterations(step), 1, "an answer never resets the count")
        self.assertEqual(w.readiness(step).state, WAITING)
        ob.classify(ob.delta)
        w = Workflow(sc.derive())
        self.assertIsNone(find(w, intake=step.id), "a standing classification discharges the step first")


class BudgetEpisodes(unittest.TestCase):
    """T8 and T3 for a spent budget: discharge ends the condition; its return is a new occurrence, with a new id, that
    the old answer does not answer (``reuse_episode``); the ended occurrence's answer cannot be corrected
    (``OBLIGATION_NOT_DERIVED``, the D4 reading of S-22's exception); a second answer to the waiting one is
    ``OBLIGATION_ANSWERED``. Codes are read from the real ``Legality`` and authorization owner at this head, with its
    classification (R186)."""

    def setUp(self) -> None:
        self.sc, self.ob, self.step = budget_scenario()
        self.first = find(Workflow(self.sc.derive()), intake=self.step.id)
        self.answer = hd(self.first.id, "ACKNOWLEDGE")
        self.sc.admit(self.answer)

    def codes(self, rec: dict) -> set[str]:
        return codes(self.sc, rec)

    def test_a_second_answer_to_the_waiting_condition(self) -> None:
        self.assertEqual(self.codes(hd(self.first.id, "ANSWER")), {"OBLIGATION_ANSWERED"})
        self.assertEqual(self.codes(hd(self.first.id, "ANSWER", supersedes=[self.answer["id"]])), set(),
                         "the author's correction is admissible")
        self.assertEqual(self.codes(hd(self.first.id, "MOOT")), {"OBLIGATION_OUTCOME_INVALID", "OBLIGATION_ANSWERED"})

    def test_end_and_return(self) -> None:
        c = self.ob.classify(self.ob.delta)
        self.assertIsNone(find(Workflow(self.sc.derive()), intake=self.step.id), "discharged: the condition ended")
        self.assertEqual(self.codes(hd(self.first.id, "ANSWER", supersedes=[self.answer["id"]])),
                         {"OBLIGATION_NOT_DERIVED"}, "an ended condition's answer is not corrected")
        self.sc.admit(challenge({"record": c["id"]}))
        w = Workflow(self.sc.derive())
        second = find(w, intake=self.step.id)
        self.assertIsNotNone(second, "the condition returned")
        self.assertNotEqual(second.id, self.first.id, "a new occurrence, a new onset")
        self.assertEqual(second.params["onset"], self.sc.position - 1)
        self.assertEqual(w.readiness(second).state, READY, "the old answer does not answer it")


class MaterialityUpgrade(unittest.TestCase):
    """T5: an amendment request whose target becomes D2 is upgraded MATERIAL -> CRITICAL; on ``/3`` its attention keeps
    its id and its answer (SD-216; ``materiality_rekeys``). On ``/1`` the baseline rekeys it, so it is asked again."""

    def scenario(self, three: bool):
        from ._scenario import integrate as integrate_change
        from ._scenario import submit
        from .test_reports import FILES as RFILES
        from .test_reports import MANIFEST, report

        sc = Scenario(MANIFEST, RFILES)
        if three:
            rules3(sc)
        t = report("AMENDMENT_REQUEST", ["arch"], materiality="MATERIAL", reasons=("AUTHORITY_DEFECT",))
        sc.admit(t)
        w = Workflow(sc.derive())
        (a,) = [o for o in attentions(w) if o.target == {"report": t["id"]}]
        sc.admit(hd(a.id, "ACKNOWLEDGE"))
        x, cand, _ = submit(sc, {}, agent("restructurer"), "t-1", manifest=MANIFEST.replace('kind = "D3"', 'kind = "D2"'))
        integrate_change(sc, x, cand)
        w = Workflow(sc.derive())
        return t, a, w

    def test_on_3(self) -> None:
        from ssds.derivation.reports import Reports

        t, a, w = self.scenario(True)
        self.assertEqual(Reports(w).materiality(t["id"])[0], "CRITICAL", "upgraded")
        self.assertEqual([o for o in attentions(w) if o.target == {"report": t["id"]}], [], "the answer still counts")

    def test_on_1(self) -> None:
        t, a, w = self.scenario(False)
        (again,) = [o for o in attentions(w) if o.target == {"report": t["id"]}]
        self.assertNotEqual(again.id, a.id, "the baseline's parameter hash rekeys it (unchanged on /1)")
        self.assertEqual(again.params, {"materiality": "CRITICAL"})


class Offer(unittest.TestCase):
    """T8's unowned-offer condition (L8l's triple): the answer is to the attention only, never a disposition."""

    def setUp(self) -> None:
        self.sc = rules3(Scenario('[[unit]]\nid = "work"\nkind = "D3"\nscope = [{file = "work.md"}]',
                                  {"work.md": "before"}))
        base = self.sc.head
        offered = self.sc.add_tree(self.sc.trees[base].replace({"work.md": b"copied"}))
        offer = with_id({**record("INTAKE_OFFER", target={"commit": offered, "base": base}),
                         "provenance": {"locator": "isolated:fixture"}, "recorded_at": "2026-11-14T00:00:01Z"})
        self.sc.admit(offer)
        self.offer = offer["id"]
        for outcome, attest in (("REJECT", False), ("ABSORB", True)):
            disposition = judgment("INTAKE_DISPOSITION", {"offer": self.offer}, outcome,
                                   basis=[on_record(self.offer, mode="identity")])
            disposition = with_id({**disposition, "recorded_at": f"2026-11-14T00:00:0{self.sc.position}Z"})
            self.sc.admit(*(attested(disposition) if attest else [disposition]))

    def test_ready_then_waiting_and_never_a_disposition(self) -> None:
        w = Workflow(self.sc.derive())
        a = find(w, offer=self.offer)
        self.assertIsNotNone(a)
        self.assertEqual(set(a.params), {"onset"})
        self.assertEqual(w.readiness(a).state, READY, "the 'awaits L8m' wait is not derived on /3")
        self.assertNotIn(a.id, {o.id for o in w.base_obligations})
        self.assertNotIn(a.id, w.binding_index())
        before = w.intake_dispositions({"offer": self.offer})
        self.sc.admit(hd(a.id, "ACKNOWLEDGE"))
        w = Workflow(self.sc.derive())
        self.assertEqual(w.intake_dispositions({"offer": self.offer}), before)
        self.assertEqual(w.readiness(find(w, offer=self.offer)).state, WAITING)
        self.assertEqual(Attentions.of(w).kind(find(w, offer=self.offer)), OFFER)


def cold_and_warm(case: unittest.TestCase, sc: Scenario, pick) -> None:
    """R183's cost reuse: the same attention whether the history's onset cache is cold or warmed through every earlier
    position."""

    cold = pick(Workflow(sc.derive()))
    d = sc.derive()
    for k in range(d.s.n):
        Workflow.historical(d.s.h, k).obligations  # noqa: B018 - warm the cache
    warm = pick(Workflow(d))
    case.assertIsNotNone(cold)
    case.assertEqual(cold.id, warm.id)


class Onsets(unittest.TestCase):
    """T8, for each condition: onset at a genesis boundary (only no eligible judge can hold at genesis: F-e needs an
    absorption, an offer its records, a budget its results), absent before first appearance, end and return giving a
    new id that the old answer does not answer, and cold versus reused history (R183; ``reuse_episode``)."""

    def test_no_eligible_judge(self) -> None:
        from .test_reports import FILES as RFILES
        from .test_reports import MANIFEST

        sc = rules3(Scenario(MANIFEST, RFILES))

        def accept(w):
            return next(o for o in w.obligations if o.kind == "ACCEPT" and o.target["subject"] == "arch")

        w = Workflow(sc.derive())
        o = accept(w)
        a = find(w, waiting=o.id)
        self.assertEqual(a.params, {"onset": 0}, "a genesis boundary")
        sc.admit(hd(a.id, "ACKNOWLEDGE"))
        sc.absorb({"arch.md": "a2\n"})
        self.assertIsNone(find(Workflow(sc.derive()), waiting=o.id), "ended: its obligation is no longer derived")
        sc.absorb({"arch.md": "a\n"})
        w = Workflow(sc.derive())
        self.assertEqual(accept(w).id, o.id, "the same obligation is derived again")
        b = find(w, waiting=o.id)
        self.assertNotEqual(b.id, a.id)
        self.assertEqual(b.params, {"onset": sc.position - 1})
        self.assertEqual(w.readiness(b).state, READY, "the old answer does not answer the new occurrence")
        cold_and_warm(self, sc, lambda w: find(w, waiting=o.id))

    def test_fe(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        good = sc.manifest
        self.assertFalse([x for x in attentions(Workflow(sc.derive())) if x.params.get("reason") == "F-e"])
        sc.manifest = "schema = [\n"
        sc.absorb({})
        first = [x for x in attentions(Workflow(sc.derive())) if x.params.get("reason") == "F-e"]
        self.assertTrue(first)
        self.assertEqual({x.params["onset"] for x in first}, {1}, "absent before its first appearance")
        sc.admit(hd(first[0].id, "ACKNOWLEDGE"))
        sc.manifest = good
        sc.absorb({})
        self.assertFalse([x for x in attentions(Workflow(sc.derive())) if x.params.get("reason") == "F-e"], "ended")
        sc.manifest = "schema = [\n"
        sc.absorb({"x.md": "x\n"})
        w = Workflow(sc.derive())
        again = next(x for x in attentions(w) if x.target == first[0].target)
        self.assertNotEqual(again.id, first[0].id)
        self.assertEqual(again.params["onset"], sc.position - 1)
        self.assertEqual(w.readiness(again).state, READY)
        cold_and_warm(self, sc, lambda w: next((x for x in attentions(w) if x.target == first[0].target), None))

    def test_offer(self) -> None:
        case = Offer("test_ready_then_waiting_and_never_a_disposition")
        case.setUp()
        sc = case.sc
        w = Workflow(sc.derive())
        a = find(w, offer=case.offer)
        self.assertIsNone(find(Workflow.historical(sc.derive().s.h, a.params["onset"] - 1), offer=case.offer),
                          "absent before its first appearance")
        sc.admit(hd(a.id, "ACKNOWLEDGE"))
        ch = challenge({"record": a.target["vetoes"]}, blocking=True)
        sc.admit(ch)
        self.assertIsNone(find(Workflow(sc.derive()), offer=case.offer), "ended: the ABSORB no longer stands")
        sc.admit(adjudication(ch["id"], "DISMISSED", actor=OWNER))
        w = Workflow(sc.derive())
        b = find(w, offer=case.offer)
        self.assertNotEqual(b.id, a.id)
        self.assertEqual(b.params, {"onset": sc.position - 1})
        self.assertEqual(w.readiness(b).state, READY)
        cold_and_warm(self, sc, lambda w: find(w, offer=case.offer))

    def test_budget(self) -> None:
        sc, _, step = budget_scenario()
        a = find(Workflow(sc.derive()), intake=step.id)
        self.assertIsNone(find(Workflow.historical(sc.derive().s.h, a.params["onset"] - 1), intake=step.id),
                          "absent before its first appearance")
        cold_and_warm(self, sc, lambda w: find(w, intake=step.id))

    def test_a_long_lived_condition_never_re_enters_the_condition_layer(self) -> None:
        """R183's no recursion: computing the onset of a condition held since genesis, across many admissions, reads
        only non-attention facts, so the condition layer is never entered while it is being computed."""

        from unittest import mock

        from ssds.derivation.attention import Attentions as Owner

        from .test_reports import FILES as RFILES
        from .test_reports import MANIFEST

        sc = rules3(Scenario(MANIFEST, RFILES))
        for note in range(2, 14):
            sc.admit(finding("ROUTINE", note=note))
        depth, deepest = [0], [0]
        original = Owner.conditions

        def conditions(owner, base):
            depth[0] += 1
            deepest[0] = max(deepest[0], depth[0])
            try:
                return original(owner, base)
            finally:
                depth[0] -= 1

        with mock.patch.object(Owner, "conditions", conditions):
            w = Workflow(sc.derive())
            o = next(o for o in w.obligations if o.kind == "ACCEPT" and o.target["subject"] == "arch")
            self.assertEqual(find(w, waiting=o.id).params, {"onset": 0})
        self.assertEqual(deepest[0], 1, "never re-entered")


class Correction(unittest.TestCase):
    """R184's authorized correction names exactly one record: an injected supersession naming the counted answer and
    another record is not a correction, so the original still counts (``correction_any_counted_supersedes``)."""

    def test_a_correction_naming_two_records_does_not_count(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        report = finding()
        sc.admit(report)
        a = find(Workflow(sc.derive()), report=report["id"])
        first = hd(a.id, "ACKNOWLEDGE")
        sc.admit(first)
        sc.admit(hd(a.id, "MOOT", supersedes=[first["id"], report["id"]]))
        self.assertEqual(Attentions.of(Workflow(sc.derive())).count(a.id, "REPORT_NOTIFICATION").counted, first["id"])


class NonactingCorrection(unittest.TestCase):
    """R184: a correction must act. Counting never sees a nonacting one (``State.supersessions`` lists acting records
    only), and the owner's ``authorized`` refuses one asked directly."""

    def test_a_nonacting_correction(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        report = finding()
        sc.admit(report)
        a = find(Workflow(sc.derive()), report=report["id"])
        first = hd(a.id, "ACKNOWLEDGE")
        sc.admit(first)
        nonacting = hd(a.id, "MOOT", supersedes=[first["id"]], frame={"transformation": "sha256:" + "e" * 64})
        sc.admit(nonacting)
        owner = Attentions.of(Workflow(sc.derive()))
        self.assertFalse(owner.authorized(nonacting["id"], a.id, "REPORT_NOTIFICATION"))
        self.assertEqual(owner.count(a.id, "REPORT_NOTIFICATION").counted, first["id"])


class AnsweredHistorically(unittest.TestCase):
    """R186's historical enumeration (B1 of the build's same-family review): an answered notification reclassified
    ROUTINE stays answered in Admission's classification."""

    def test_reclassified_after_its_answer(self) -> None:
        from ssds.admission.legality import Legality

        sc = rules3(Scenario(DOC, FILES))
        report = finding()
        sc.admit(report)
        a = find(Workflow(sc.derive()), report=report["id"])
        first = hd(a.id, "ACKNOWLEDGE")
        sc.admit(first)
        sc.admit(judgment("MATERIALITY_RECLASSIFICATION", {"record": report["id"]}, "ROUTINE",
                          actor=agent("principal"), actor_class="AGENT"))
        self.assertIn(a.id, Legality(sc.derive()).classification.attentions)
        self.assertEqual(codes(sc, hd(a.id, "ANSWER", note=3)), {"OBLIGATION_ANSWERED"})
        self.assertEqual(codes(sc, hd(a.id, "MOOT", supersedes=[first["id"]])), set())


class ConflictedThenGone(unittest.TestCase):
    """R186 with an injected tie (the build's same-family recheck N7): a conflicted notification whose report is then
    withdrawn by its raiser stays answered for Admission, so a later answer is ``OBLIGATION_ANSWERED``."""

    def test_conflicted_then_withdrawn(self) -> None:
        sc = rules3(Scenario(DOC, FILES))
        report = finding()
        sc.admit(report)
        a = find(Workflow(sc.derive()), report=report["id"])
        sc.admit(hd(a.id, "ACKNOWLEDGE"), hd(a.id, "MOOT"))
        sc.admit(record("WITHDRAWAL", target={"record": report["id"]}, actor=HUMAN))
        self.assertIsNone(find(Workflow(sc.derive()), report=report["id"]), "withdrawn: no longer derived")
        self.assertEqual(codes(sc, hd(a.id, "ANSWER", note=4)), {"OBLIGATION_ANSWERED"})


class OutcomesText(unittest.TestCase):
    """T10: the inspector's outcomes and effects for every kind, from the one table (R190)."""

    def test_each_kind(self) -> None:
        from types import SimpleNamespace

        from ssds.derivation.attention import CONDITION_KINDS, OUTCOMES, UNCHANGED

        for kind in OUTCOMES:
            with self.subTest(kind=kind):
                owner = Attentions.__new__(Attentions)
                owner.kind = lambda o, kind=kind: kind
                text = owner.outcomes_text(SimpleNamespace())
                for outcome in ("ACKNOWLEDGE", "ANSWER", "MOOT"):
                    self.assertEqual(f"{outcome} records" in text, outcome in OUTCOMES[kind], outcome)
                self.assertIn(UNCHANGED[kind], text)
                self.assertIn("ANSWER requires fields.content_ref", text)
                self.assertIn("ACCEPT, REJECT and REDIRECT are refused", text)
                self.assertEqual("stays visible, WAITING on" in text, kind in CONDITION_KINDS)


class Golden1(unittest.TestCase):
    """T5 and T12: on ``ssds-rules/1`` the nine kinds' states derive byte for byte the baseline's obligations (ids,
    params, details), readiness reasons (R92's, R145's and R147's waits, L8l's offer wait), inspector, briefs and
    binding index (``_l8m_golden``; the golden was produced at ``fe273e90``)."""

    def test_byte_identical_to_the_baseline(self) -> None:
        import json
        from pathlib import Path

        from ._l8m_golden import snapshot

        golden = json.loads((Path(__file__).parent / "l8m_rules1_golden.json").read_text())
        now = snapshot()
        for name in golden:
            with self.subTest(name):
                self.assertEqual(now[name], golden[name])
        self.assertEqual(set(now), set(golden))


class Golden2(unittest.TestCase):
    """T5 and T12 on ``ssds-rules/2``: the same scenarios with a ``/2`` genesis, byte for byte the baseline's."""

    def test_byte_identical_to_the_baseline(self) -> None:
        import json
        from pathlib import Path

        from ._l8m_golden import snapshot

        golden = json.loads((Path(__file__).parent / "l8m_rules2_golden.json").read_text())
        now = snapshot("ssds-rules/2")
        for name in golden:
            with self.subTest(name):
                self.assertEqual(now[name], golden[name])
        self.assertEqual(set(now), set(golden))


if __name__ == "__main__":
    unittest.main()
