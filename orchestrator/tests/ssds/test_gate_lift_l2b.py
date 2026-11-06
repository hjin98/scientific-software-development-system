"""Gate-lift step L2b: memory occasions, the revert predicate, the recurrence rework, the memory slots owed and §13.4's
rule for ``memory`` and ``change_intent`` (gate-lift plan §4.2 L2b, reading R19; SD-133, SD-145, SD-147 to SD-149).

Expected values come from the texts, cited per test, never from running the code under test:
- Manual §16.11 (b) (the occasion table; "one occasion per row"), (c) (what a task owes), (g) (``PEM_UNAVAILABLE``),
  (h) (closeout's owed classes); §13.4 as amended by A10; §15.7.
- S-10 items 2, 7, 9, 10 (revision 6) and their cases in ``models/cases_gl_pem.py``: ``one_answer_per_occasion_row``,
  ``no_occasion_no_owner_text``, ``no_pem_root_duties_stay_e3``, ``revert_to_any_earlier_admitted_revision``,
  ``partial_revert_not_detected``, ``deletion_is_no_revert``, ``detected_revert_owes_slots_and_closeout``,
  ``declared_revert_answer_covers_detection``, ``binding_owes_has_assessment_false_does_not``,
  ``terms_change_r2_bind_and_intent_r1``, ``removing_an_intent_is_r2``, ``closeout_owed_classes``,
  ``restoration_detected_or_declared``, ``mature_tag_outside_scope_no_occasion``,
  ``declaration_only_change_is_no_revert``, ``template_recurrence_one_decision_per_detecting_result``,
  ``template_recurrence_holder_and_outcomes``, ``family_recurrence_on_a_new_item``,
  ``principal_answered_recurrence_owes_slots``, ``revert_recurrence_on_the_admitted_result``,
  ``revert_recurrence_holder``, ``revert_holder_item_plan_first``, ``recurrence_decision_answered_once``,
  ``each_iteration_derives_a_fresh_decision``, ``held_chain_decision_owes_no_slot``.
- A10 §7 discriminators #1, #2 (owed part), #4 (detection and the ``closeout_learning`` it owes) and #18.
- C1 (``[pem] mature``, ``[pem] triggers``), C3 (the pin) and S-10 §O-9 (no ``pem_root``).

Fixture chains go through ``_scenario.Scenario``, which bypasses Admission (DS-001: derivation and conformance are
qualified at their real owners here, Admission is not).
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.content.plan import parse_item
from ssds.derivation import Workflow
from ssds.derivation.briefing import Briefing
from ssds.derivation.conformance import MEMORY_LEVEL
from ssds.derivation.frames import Frame, Transformation
from ssds.derivation.plans import closeout_owed, memory_slots, memory_tightens, occasions
from ssds.ledger.read import transformation_id, with_id
from ssds.ledger.schema import MEMORY_SLOTS, OCCASIONS

from . import test_lint
from ._fixtures import record, tree
from ._scenario import HUMAN, OWNER, Scenario, agent, fresh, judgment
from ._scenario import submit as submit_unbound
from .test_briefs import injected, renderer
from .test_gate_lift_l2a import MANIFEST as PEM_MANIFEST
from .test_gate_lift_l2a import PINNED, REPO, ROOT_PATH, TODAY, UNGOVERNED, memory, publish
from .test_routes import SLOTS, Flow

A, M = "ASSESSMENT", "ACTIVATED"
REF = {"store": "LEDGER", "digest": "sha256:" + "a" * 64, "media_type": "text/markdown"}
MANIFEST = test_lint.MANIFEST + PEM_MANIFEST
PRINCIPAL = agent("principal")


def block(kind: str = "DOCUMENT", extra: str = "", budget: int = 3) -> str:
    return test_lint.item_block(kind=kind, write_scope='["records.md"]', affected='["records.md"]', budget=budget,
                                o1_verifier='"REVIEW"', secondary="[]", dependencies="{}", extra_contract=extra)


def activation(*answers: tuple[str, bool]) -> list:
    return [{"occasion": occasion, "activates": on, "reason": REF} for occasion, on in answers]


HAS = {"has": REF, "pem_basis": {"accepted_project_state": "c", "accepted_pem": "r",
                                 "candidate_overlay_semantic_candidate": "NONE"}, "dispositions": []}
CLOSEOUT = {"answer": "NOT_MATERIAL", "reasoning": REF}


class PemFlow(Flow):
    """``test_routes.Flow`` (one accepted DOCUMENT-like item writing ``records.md``) on a ledger whose genesis pins the
    PEM reader (C3) and declares this repository, with a PEM subject (R14's default reading: the unit owning
    ``PROJECT-ENGINEERING-MEMORY.md``) and its publication."""

    def __init__(self, kind: str = "DOCUMENT", extra: str = "", budget: int = 3, *, analyzers: str = PINNED,
                 pem: bool = True, published: bool = True, pem_policy: str = "", workflow: str = "") -> None:
        self.text = test_lint.plan_text(block(kind, extra, budget))
        files = {**test_lint.FILES, "plans/work.md": self.text, "other/a.md": "a\n"}
        if pem:
            files[ROOT_PATH] = memory()
        policy = f'schema = 1\n{workflow}[pem]\nacceptors = ["{HUMAN}"]\n{pem_policy}' + test_lint.RUNNERS
        self.sc = Scenario(MANIFEST, files, modes=UNGOVERNED, policy=policy, analyzers=analyzers,
                           repositories=[REPO])
        if pem and published:
            publish(self.sc)
        self.accept_plan()
        self.counter = 0

    def result(self, text: str, slots: dict | None = None, outcome: str = "COMPLETE") -> str:
        """Submit a candidate writing ``records.md``; returns the result's record id."""

        self.submit(text, outcome, slots)
        return self.item().enactments[-1].result

    def objective_change(self, n: int) -> dict[str, str]:
        return {"plans/work.md": self.text.replace("Adaptive solver.", f"Adaptive solver, round {n}.")}


def missing(w: Workflow, rid: str) -> set[str]:
    """The slots ``OBLIGATION.slots_filled`` finds empty or missing in a result's conformance."""

    return {h.finding.split()[2] for h in w.conformance(rid).hits
            if h.template == "OBLIGATION.slots_filled" and h.cls == "INCOMPLETE" and h.finding.startswith("required slot")}


#: Full slots whose one fault is a DISCREPANCY: a claim citing a record that does not exist
#: (``FAITHFULNESS.citations_support``), or a declared deviation nothing detects (``FAITHFULNESS.deviations_declared``).
UNCITED = {**SLOTS, "claims": [{"claim": {"store": "HOME", "digest": "sha256:" + "c" * 64, "media_type": "text/markdown"}, "records": ["sha256:" + "e" * 64]}]}
UNDETECTED = {**SLOTS, "deviations": [{"unit": "other.a"}]}


def recurrences(w: Workflow, signal: str) -> list:
    return [o for o in w.of_kind("COORDINATE") if o.target.get("recurrence") == signal]


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 2: the occasion keys (§16.11 (b))


class ThePureOccasions(unittest.TestCase):
    """S-10 item 2's cases, rebuilt on parsed items against the derivation function."""

    def item(self, kind: str = "IMPLEMENT", extra: str = ""):
        return parse_item(test_lint.item_block(kind=kind, extra_contract=extra).encode("utf-8"))

    def test_one_answer_per_occasion_row(self) -> None:
        # a MIGRATE item, optimization, a mature-tagged write scope and a recurrence: optimization and the tag are one
        # row, one occasion (A10 §7 #1, §5 item 4)
        item = self.item("MIGRATE", 'change_intent = ["optimization", "migration"]')
        self.assertEqual(occasions(item, ["m"], ["m"], recurrence=True),
                         {"migration": A, "mature_change": A, "recurrence": A})

    def test_no_occasion(self) -> None:
        self.assertEqual(occasions(self.item()), {})
        self.assertEqual(occasions(None), {})
        self.assertEqual(occasions(self.item(), ["x"], ["m"]), {}, "mature_tag_outside_scope_no_occasion")
        self.assertEqual(occasions(self.item(extra='memory = { terms = ["solver"] }')), {}, "terms fire nothing")

    def test_each_row(self) -> None:
        for extra, expected in (('memory = { bind = ["PEM"] }', {"binding": M}),
                                ('memory = { bind = ["FF-001"] }', {"binding": M}),
                                ('change_intent = ["migration"]', {"migration": A}),
                                ('change_intent = ["revert"]', {"revert_restoration": A}),
                                ('change_intent = ["restoration"]', {"revert_restoration": A})):
            with self.subTest(extra):
                self.assertEqual(occasions(self.item(extra=extra)), expected)
        for intent in ("rework", "replacement", "consolidation", "optimization", "scaling"):
            with self.subTest(intent):
                self.assertEqual(occasions(self.item(extra=f'change_intent = ["{intent}"]')), {"mature_change": A})
        self.assertEqual(occasions(self.item("MIGRATE")), {"migration": A})
        self.assertEqual(occasions(self.item(), detected=True), {"revert_restoration": A}, "restoration detected")
        self.assertEqual(occasions(self.item(extra='change_intent = ["revert"]'), detected=True),
                         {"revert_restoration": A}, "declared_revert_answer_covers_detection: one occasion")
        self.assertEqual(occasions(self.item(), tag_match=True), {"policy:tag_match": A})
        self.assertEqual(occasions(None, recurrence=True), {"recurrence": A})

    def test_every_assessment_key_is_an_answerable_occasion(self) -> None:
        # L1a's R8 schema (``pem_activation.occasion``) takes exactly the assessment keys this derives
        item = self.item("MIGRATE", 'memory = { bind = ["PEM"] }\nchange_intent = ["optimization", "revert"]')
        fired = occasions(item, recurrence=True, tag_match=True)
        self.assertEqual({k for k, v in fired.items() if v == A}, OCCASIONS | {"policy:tag_match"})
        self.assertNotIn("binding", OCCASIONS)


class TheOccasionsAtTheRealOwner(unittest.TestCase):
    """The item obligation's occasions and its brief's PEM owner text (A10 §7 #1)."""

    def check(self, flow: PemFlow, expected: dict) -> None:
        w = flow.w()
        item = flow.item()
        self.assertEqual(item.occasions, expected)
        self.assertEqual(w.briefing.occasions(item.obligation), expected)
        self.assertEqual("inject:pem" in injected(renderer(w).brief(item.obligation)), bool(expected),
                         "the owner text exactly when an occasion fires (§16.11 (c); #1)")

    def test_each_key_fires_and_does_not(self) -> None:
        self.check(PemFlow(), {})
        self.check(PemFlow("MIGRATE"), {"migration": A})
        self.check(PemFlow(extra='change_intent = ["migration"]'), {"migration": A})
        self.check(PemFlow(extra='change_intent = ["optimization"]'), {"mature_change": A})
        self.check(PemFlow(pem_policy='mature = ["records"]\n'), {"mature_change": A})
        self.check(PemFlow(pem_policy='mature = ["src", "records.x"]\n'), {})
        self.check(PemFlow(extra='change_intent = ["revert"]'), {"revert_restoration": A})
        self.check(PemFlow(extra='change_intent = ["restoration"]'), {"revert_restoration": A})
        self.check(PemFlow(extra='memory = { bind = ["PEM"] }'), {"binding": M})
        self.check(PemFlow(extra='memory = { terms = ["solver"] }'), {})

    def test_tag_match_fires_on_a_non_empty_tag_match(self) -> None:
        # L2b pinned this failing closed until L2c built the candidates; since L2c, C1's key fires on a non-empty tag
        # match when ``[pem] triggers`` names it (memory()'s family carries the tag "frozen profile"; S-10 item 6's
        # norm folds case and punctuation). The L2c tests carry the rest (test_gate_lift_l2c.TheTagMatchOccasion).
        self.check(PemFlow(extra='memory = { terms = ["Frozen-Profile"] }', pem_policy='triggers = ["tag_match"]\n'),
                   {"policy:tag_match": A})
        self.check(PemFlow(extra='memory = { terms = ["frozen profile"] }'), {})  # no trigger named
        self.check(PemFlow(extra='memory = { terms = ["profile"] }', pem_policy='triggers = ["tag_match"]\n'), {})

    def test_one_occasion_per_row(self) -> None:
        self.check(PemFlow("MIGRATE", 'change_intent = ["migration", "optimization", "scaling"]',
                           pem_policy='mature = ["records"]\n'), {"migration": A, "mature_change": A})

    def test_occasions_do_not_depend_on_the_reader(self) -> None:
        # §16.11 (a): with no PEM root, or unpinned, the duties stay at the injected owner text (E3)
        for flow in (PemFlow("MIGRATE", pem=False), PemFlow("MIGRATE", analyzers=TODAY)):
            self.check(flow, {"migration": A})

    def test_a_review_of_the_items_work_carries_the_owner_text(self) -> None:
        f = PemFlow("MIGRATE")
        f.submit("# Records\nMigrated.\n", slots={**SLOTS, "pem_activation": activation(("migration", False))})
        w = f.w()
        (review,) = [o for o in w.of_kind("REVIEW") if "transformation" in o.target]
        self.assertEqual(w.briefing.occasions(review), {"migration": A})
        self.assertIn("inject:pem", injected(renderer(w).brief(review)))
        self.assertEqual(MEMORY_SLOTS & set(w.briefing.owed_slots(review)), set(), "a review owes no memory slot")


class TheRecurrenceOccasion(unittest.TestCase):
    def spent(self, flow: Flow) -> Flow:
        flow.iterate_adverse()
        return flow

    def decision(self, f: Flow):
        (d,) = [o for o in f.item().route.decisions if o.target.get("condition") == "budget-spent"]
        return d

    def test_a_held_chain_decision_is_an_occasion_owing_no_slot(self) -> None:
        # held_chain_decision_owes_no_slot; signal 1 (G2 register §10.2/§15.5 row, SD-133 (b))
        f = self.spent(PemFlow(budget=1))
        first = self.decision(f)
        w = f.w()
        self.assertEqual(w.briefing.occasions(first), {}, "a chain decision not yet held is no occasion")
        self.assertNotIn("inject:pem", injected(renderer(w).brief(first)))
        for n in range(3):
            _, (x, cand) = f.decide(self.decision(f), "AMEND", plan_change=f.objective_change(n + 1))
            f.integrate(x, cand)
        held = self.decision(f)
        w = f.w()
        self.assertEqual(held.holder, "HUMAN")
        self.assertEqual(w.briefing.occasions(held), {"recurrence": A})
        self.assertIn("inject:pem", injected(renderer(w).brief(held)))
        self.assertEqual(MEMORY_SLOTS & set(w.briefing.owed_slots(held)), set())

    def test_a_principals_recurrence_decision_owes_the_slots(self) -> None:
        # principal_answered_recurrence_owes_slots (SD-133 (a)): pinned with a PEM root, E2
        for flow, owed in ((PemFlow(budget=5), {"pem_activation"}), (PemFlow(budget=5, pem=False), set()),
                           (PemFlow(budget=5, analyzers=TODAY), set())):
            with self.subTest(owed=owed, pem=flow.sc.files.get(ROOT_PATH) is not None):
                for n in (1, 2):
                    flow.submit(f"# Records {n}\n", outcome="PARTIAL", slots={"claims": []})
                w = flow.w()
                (found,) = recurrences(w, "template")
                self.assertEqual(w.briefing.occasions(found), {"recurrence": A})
                self.assertEqual(MEMORY_SLOTS & set(w.briefing.owed_slots(found)), owed)
                self.assertEqual(injected(renderer(w).brief(found)), {"inject:convergence", "inject:pem"})

    def test_a_held_decision_carries_the_convergence_duty(self) -> None:
        # G2 register §10.2/§15.5 row: a held decision is "held for human attention, its brief carrying the
        # convergence duty" (L2a/L2b review N1). An item-level chain whose budget clause is neutralized, so only the
        # held condition can inject it; the unheld decision of the same chain is the control.
        from ssds.derivation.items import ItemObligation

        from .test_partition import partitioned_and_worked, plan

        f = partitioned_and_worked()
        f.item_level("NO_PASS")

        def decision():
            (d,) = [o for o in f.item().route.decisions if o.target.get("condition") == "item-level-no-part"]
            return d

        def brief(o) -> set:
            w = f.w()
            w.items.all  # the routes are derived with the real budget; only the brief's budget clause is masked
            with mock.patch.object(ItemObligation, "budget_spent", property(lambda self: False)):
                return injected(renderer(w).brief(o))

        first = decision()
        self.assertFalse(Briefing.convergence_duty(first))
        self.assertNotIn("inject:convergence", brief(first))
        for n in range(3):
            _, (x, cand) = f.decide(decision(), "AMEND", plan_change={"plans/work.md": plan(f"Adaptive solver {n}.\n")})
            f.integrate(x, cand)
        held = decision()
        self.assertEqual(held.holder, "HUMAN")
        self.assertTrue(Briefing.convergence_duty(held))
        self.assertIn("inject:convergence", brief(held))


# ---------------------------------------------------------------------------------------------------------------
# render keeps the wording; the same inputs render the same text


def _before_l2b_occasions(self: Briefing, o) -> dict:
    """``render.py``'s detection before L2b, verbatim in effect: a COORDINATE naming ``recurrence``, or a MIGRATE item."""

    item = self.work(o).item
    fired = (o.kind == "COORDINATE" and "recurrence" in o.target) or (item is not None and item.kind == "MIGRATE")
    return {"before": "fired"} if fired else {}


class RenderUnchanged(unittest.TestCase):
    def briefs(self, w: Workflow, obligations) -> list:
        return [(b.duties, b.sections) for b in (renderer(w).brief(o) for o in obligations)]

    def assert_same(self, w: Workflow, obligations) -> None:
        now = self.briefs(w, obligations)
        with mock.patch.object(Briefing, "occasions", _before_l2b_occasions), \
                mock.patch.object(Briefing, "convergence_duty",
                                  staticmethod(lambda o: o.kind == "COORDINATE" and "recurrence" in o.target)):
            before = self.briefs(Workflow(w.d), obligations)
        self.assertEqual(now, before)

    def test_the_same_text_for_the_same_inputs(self) -> None:
        for kind in ("DOCUMENT", "MIGRATE", "REPAIR"):
            with self.subTest(kind):
                f = Flow() if kind == "DOCUMENT" else PemFlow(kind, analyzers=TODAY, pem=False)
                f.submit("# Records\nDone.\n")
                w = f.w()
                self.assertTrue(any(o.kind == "REVIEW" for o in w.obligations))
                self.assert_same(w, [o for o in w.obligations if o.kind != "GATE"])
        g = Flow(budget=5)
        for n in (1, 2):
            g.submit(f"# Records {n}\n", outcome="PARTIAL", slots={"claims": []})
        w = g.w()
        self.assertTrue(recurrences(w, "template"))
        self.assert_same(w, [o for o in w.obligations if o.kind != "GATE"])
        b = Flow(budget=1)
        b.iterate_adverse()
        self.assertTrue(any(o.target.get("condition") == "budget-spent" for o in b.w().obligations))
        self.assert_same(b.w(), [o for o in b.w().obligations if o.kind != "GATE"])

    def test_the_comparison_discriminates(self) -> None:
        # the control: an input the old detection did not see (an optimization intent) renders differently
        f = PemFlow(extra='change_intent = ["optimization"]', analyzers=TODAY, pem=False)
        w = f.w()
        with self.assertRaises(AssertionError):
            self.assert_same(w, [f.item().obligation])


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 7 (owed part) and item 10: the memory slots owed


class TheSlotsOwed(unittest.TestCase):
    def owed(self, flow: PemFlow) -> set[str]:
        return MEMORY_SLOTS & set(flow.item().required_slots)

    def test_pure(self) -> None:
        # binding_owes_has_assessment_false_does_not; no_pem_root_duties_stay_e3
        self.assertEqual(memory_slots({"binding": M}, owed=True), {"historical_applicability"})
        self.assertEqual(memory_slots({"migration": A}, owed=True), {"pem_activation"})
        self.assertEqual(memory_slots({"migration": A}, owed=True, activates=True),
                         {"pem_activation", "historical_applicability"})
        self.assertEqual(memory_slots({"migration": A}, owed=False, activates=True, closeout=True), set())
        self.assertEqual(memory_slots({}, owed=True), set())
        self.assertEqual(memory_slots({}, owed=True, closeout=True), {"closeout_learning"})

    def test_as_issued(self) -> None:
        cases = (
            (PemFlow(), set()),
            (PemFlow("MIGRATE"), {"pem_activation"}),
            (PemFlow(extra='memory = { bind = ["PEM"] }'), {"historical_applicability"}),
            (PemFlow("MIGRATE", 'memory = { bind = ["PEM"] }'), {"pem_activation", "historical_applicability"}),
            (PemFlow(extra='change_intent = ["optimization"]'), {"pem_activation", "closeout_learning"}),
            (PemFlow("REPAIR"), {"closeout_learning"}),
            (PemFlow("MIGRATE", 'change_intent = ["migration"]'), {"pem_activation"}),
        )
        for flow, expected in cases:
            with self.subTest(flow.text.split("```ssds-item\n")[1][:60], expected=expected):
                self.assertEqual(self.owed(flow), expected)

    def test_the_reader_state_does_not_change_what_is_owed(self) -> None:
        # §16.11 (c), (g): UNREADABLE (no publication) owes the same; its answers may be NONE PEM_UNAVAILABLE
        readable, unreadable = PemFlow("MIGRATE"), PemFlow("MIGRATE", published=False)
        self.assertEqual(readable.sc.derive().s.pem.facts.state, "READABLE")
        self.assertEqual((unreadable.sc.derive().s.pem.facts.state, unreadable.sc.derive().s.pem.facts.cause),
                         ("UNREADABLE", "NO_ACCEPTED_PUBLICATION"))
        self.assertEqual(self.owed(readable), self.owed(unreadable))
        rid = unreadable.result("# Records\nDone.\n", {**SLOTS, "pem_activation": {"none": "PEM_UNAVAILABLE"}})
        self.assertEqual(missing(unreadable.w(), rid), set(), "the typed NONE fills it (presence; L2e corroborates)")

    def test_no_pem_root_and_unpinned_owe_none(self) -> None:
        for flow in (PemFlow("REPAIR", 'memory = { bind = ["PEM"] }\nchange_intent = ["revert"]', pem=False),
                     PemFlow("REPAIR", 'memory = { bind = ["PEM"] }\nchange_intent = ["revert"]', analyzers=TODAY)):
            with self.subTest():
                self.assertEqual(self.owed(flow), set())
                self.assertEqual(flow.item().occasions, {"binding": M, "revert_restoration": A})
                rid = flow.result("# Records\nDone.\n")
                self.assertEqual(flow.w().conformance(rid).memory_slots, set())
                self.assertEqual(missing(flow.w(), rid), set())

    def test_has_follows_an_activating_answer(self) -> None:
        # #2 (owed part): binding owes the HAS whatever pem_activation says; all-false answers owe none
        f = PemFlow("MIGRATE")
        off = f.result("# Records\nA.\n", {**SLOTS, "pem_activation": activation(("migration", False))})
        on = f.result("# Records\nB.\n", {**SLOTS, "pem_activation": activation(("migration", True))})
        w = f.w()
        self.assertEqual((w.conformance(off).memory_slots, missing(w, off)), ({"pem_activation"}, set()))
        self.assertEqual(w.conformance(on).memory_slots, {"pem_activation", "historical_applicability"})
        self.assertEqual(missing(w, on), {"historical_applicability"})
        g = PemFlow("MIGRATE", 'memory = { bind = ["PEM"] }')
        bound = g.result("# Records\nC.\n", {**SLOTS, "pem_activation": activation(("migration", False))})
        self.assertEqual(missing(g.w(), bound), {"historical_applicability"}, "whatever pem_activation says")
        done = g.result("# Records\nD.\n", {**SLOTS, "pem_activation": activation(("migration", False)),
                                             "historical_applicability": HAS})
        self.assertEqual(missing(g.w(), done), set())

    def test_an_unanswered_owed_slot_is_incomplete(self) -> None:
        f = PemFlow("REPAIR", 'change_intent = ["optimization"]')
        rid = f.result("# Records\nDone.\n")
        self.assertEqual(missing(f.w(), rid), {"pem_activation", "closeout_learning"})
        self.assertIn("INCOMPLETE", f.w().conformance(rid).classes)
        filled = f.result("# Records\nDone again.\n", {**SLOTS, "pem_activation": activation(("mature_change", False)),
                                                       "closeout_learning": CLOSEOUT})
        self.assertEqual(missing(f.w(), filled), set())


class CloseoutClasses(unittest.TestCase):
    def item(self, kind: str = "IMPLEMENT", extra: str = ""):
        return parse_item(test_lint.item_block(kind=kind, extra_contract=extra).encode("utf-8"))

    def test_closeout_owed_classes(self) -> None:
        # S-10 item 10, §16.11 (h): REPAIR or a listed intent owes it; migration alone does not
        self.assertEqual((closeout_owed(self.item("REPAIR")), closeout_owed(self.item(extra='change_intent = ["optimization"]')),
                          closeout_owed(self.item("MIGRATE", 'change_intent = ["migration"]')), closeout_owed(self.item())),
                         (True, True, False, False))
        for intent in ("rework", "replacement", "consolidation", "optimization", "scaling", "revert", "restoration"):
            with self.subTest(intent):
                self.assertTrue(closeout_owed(self.item(extra=f'change_intent = ["{intent}"]')))
        self.assertTrue(closeout_owed(self.item(), detected=True), "detected_revert_owes_slots_and_closeout")
        self.assertFalse(closeout_owed(None, detected=True), "a review or coordination result owes none")

    def test_a_review_result_owes_none(self) -> None:
        f = PemFlow("REPAIR", 'change_intent = ["revert"]')
        x, cand = f.submit("# Records\nDone.\n")
        f.review(x, cand, "PASS")
        w = f.w()
        review_results = [r for r in w.s.of_kind("TASK_RESULT") if not w.s.record(r)["target"].get("transformation")]
        self.assertTrue(review_results)
        for rid in review_results:
            self.assertEqual(w.conformance(rid).memory_slots, set())
            self.assertEqual(w.conformance(rid).occasions, {})


# ---------------------------------------------------------------------------------------------------------------
# the revert predicate (S-10 item 2) and #4


class TheRevertPredicate(unittest.TestCase):
    def history(self, **kw) -> PemFlow:
        """``records`` held A (genesis), then B, then C at the head."""

        f = PemFlow(**kw)
        f.sc.absorb({"records.md": "# Records B\n"})
        f.sc.absorb({"records.md": "# Records C\n"})
        return f

    def frame(self, f: PemFlow, files: dict[str, str], manifest: str | None = None) -> Frame:
        sc = f.sc
        d = sc.derive()
        content = {p: e.data.decode() for p, e in sc.trees[sc.head].items() if p != ".ssds/manifest.toml"}
        candidate = sc.add_tree(tree({**content, **files}, manifest or sc.manifest))
        return Frame(d.s.h, d.s.n, Transformation(transformation_id(sc.head, candidate), sc.head, candidate), None)

    def test_to_any_earlier_admitted_revision(self) -> None:
        f = self.history()
        genesis = test_lint.FILES["records.md"]
        self.assertEqual(self.frame(f, {"records.md": genesis}).reverted, ("records",), "not only the previous one")
        self.assertEqual(self.frame(f, {"records.md": "# Records B\n"}).reverted, ("records",))
        self.assertEqual(self.frame(f, {"records.md": "# Records D\n"}).reverted, (), "a new revision")

    def test_negatives(self) -> None:
        f = self.history()
        self.assertEqual(self.frame(f, {"records.md": "# Records B\n\n"}).reverted, (), "partial_revert_not_detected")
        self.assertEqual(self.frame(f, {"records.md": "# Records C\n"}).reverted, (), "its current revision")
        self.assertEqual(self.frame(f, {"other/a.md": "b\n"}).reverted, (), "a unit outside the write set")
        frame = self.frame(f, {"records.md": "# Records C\n"},
                           manifest=f.sc.manifest.replace('kind = "EVIDENCE_RECORD"', 'kind = "D4"'))
        self.assertIn("records", frame.write_set, "declaration_only_change_is_no_revert: in the write set")
        self.assertEqual(frame.reverted, (), "declaration_only_change_is_no_revert")

    def test_deletion_is_no_revert(self) -> None:
        f = PemFlow()
        f.sc.absorb({"other/a.md": "b\n"})
        sc = f.sc
        d = sc.derive()
        content = {p: e.data.decode() for p, e in sc.trees[sc.head].items()
                   if p not in (".ssds/manifest.toml", "other/a.md")}
        candidate = sc.add_tree(tree(content, sc.manifest))
        frame = Frame(d.s.h, d.s.n, Transformation(transformation_id(sc.head, candidate), sc.head, candidate), None)
        self.assertIn("other", frame.write_set)
        self.assertEqual(frame.reverted, ())

    def test_a_unit_absent_earlier_and_deleted_again_is_no_revert(self) -> None:
        # absence is no revision: a unit whose file was missing at genesis, added later and deleted by the candidate,
        # returns to no revision it held
        late = MANIFEST + '\n    [[unit]]\n    id = "late"\n    kind = "D4"\n    scope = [{ path = "late.md" }]\n'
        sc = Scenario(late, {**test_lint.FILES, "plans/work.md": test_lint.plan_text(block()), "other/a.md": "a\n"})
        sc.absorb({"late.md": "here\n"})
        d = sc.derive()
        content = {p: e.data.decode() for p, e in sc.trees[sc.head].items() if p not in (".ssds/manifest.toml", "late.md")}
        candidate = sc.add_tree(tree(content, sc.manifest))
        frame = Frame(d.s.h, d.s.n, Transformation(transformation_id(sc.head, candidate), sc.head, candidate), None)
        self.assertIn("late", frame.write_set)
        self.assertEqual(frame.reverted, ())

    def test_an_integrated_candidate_is_read_at_its_own_frame(self) -> None:
        # the predicate reads admitted positions up to the frame's head only: an integrated candidate's own
        # integration is no earlier position its output held
        f = PemFlow()
        x, cand = f.submit("# Records\nNew.\n")
        rid = f.item().enactments[-1].result
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        w = f.w()
        self.assertIsNotNone(w.s.integrated.get(f.item().enactments[-1].task))
        self.assertEqual((w.conformance(rid).frame.reverted, w.conformance(rid).detected), ((), False))

    def nested(self):
        from ._scenario import integrate
        from .test_phase_f_step4c import NESTED, NESTED_FILES

        units = NESTED + '\n    [[unit]]\n    id = "q"\n    kind = "D3"\n    scope = [{ file = "theory.md" }]\n'
        return Scenario(units, NESTED_FILES), units, NESTED, NESTED_FILES, integrate

    def test_a_kept_rename_is_no_restoration(self) -> None:
        sc, units, _, files, integrate = self.nested()
        renamed = units.replace('id = "q"', 'id = "q2"\n    renamed_from = ["q"]')
        y, cy, _ = submit_unbound(sc, {}, agent("maker"), "task-rename", manifest=renamed)
        integrate(sc, y, cy)
        d = sc.derive()
        later = sc.add_tree(tree({**files, "pkg/a.py": "a = 2\n"}, renamed))
        frame = Frame(d.s.h, d.s.n, Transformation(transformation_id(sc.head, later), sc.head, later), None)
        self.assertEqual(frame.restored, (), "a head subject keeping its lineage restores nothing")
        fresh, _, _, _, _ = self.nested()
        y, cy, _ = submit_unbound(fresh, {"pkg/a.py": "a = 3\n"}, agent("maker"), "task-edit")
        integrate(fresh, y, cy)
        e = fresh.derive()
        self.assertIn("q", e.s.h.former_subjects(e.s.n), "q has been a subject since genesis")
        again = fresh.add_tree(tree({**files, "pkg/a.py": "a = 3\n"}, renamed))
        moved = Frame(e.s.h, e.s.n, Transformation(transformation_id(fresh.head, again), fresh.head, again), None)
        self.assertEqual(moved.restored, (), "renaming a head subject that is a former subject too restores nothing")

    def test_a_restoration_is_detected_at_conformance(self) -> None:
        # §16.11 (b): "or the candidate restores a subject (§19.4)", with content the subject never held
        sc, units, nested, files, integrate = self.nested()
        y, cy, _ = submit_unbound(sc, {}, agent("maker"), "task-drop", manifest=nested)
        integrate(sc, y, cy)
        # new bytes everywhere, so no unit returns to an earlier revision: not q, not the manifest (a comment
        # added), not the unclassified content (a new loose file); restoring the genesis manifest would itself be
        # a revert of ``ssds.manifest``, a unit of the write set
        _, _, result = submit_unbound(sc, {"theory.md": "t, anew\n", "loose.md": "l\n"}, agent("maker"),
                                      "task-back", manifest=units + "\n# restored\n")
        c = Workflow(sc.derive()).conformance(result["id"])
        self.assertEqual((c.frame.restored, c.frame.reverted), (("q",), ()))
        self.assertTrue(c.detected)
        _, _, back = submit_unbound(sc, {}, agent("maker"), "task-back-2", manifest=units)
        self.assertIn("ssds.manifest", Workflow(sc.derive()).conformance(back["id"]).frame.reverted,
                      "the genesis manifest again: a system unit of the write set returns to a revision it held")

    def test_a_restoration(self) -> None:
        # restoration_detected_or_declared: a subject removed earlier and declared again (§19.4)
        from ._scenario import integrate
        from .test_phase_f_step4c import NESTED, NESTED_FILES

        units = NESTED + '\n    [[unit]]\n    id = "q"\n    kind = "D3"\n    scope = [{ file = "theory.md" }]\n'
        sc = Scenario(units, NESTED_FILES)
        y, cy, _ = submit_unbound(sc, {}, agent("maker"), "task-drop", manifest=NESTED)
        integrate(sc, y, cy)
        d = sc.derive()
        back = sc.add_tree(tree(NESTED_FILES, units))
        frame = Frame(d.s.h, d.s.n, Transformation(transformation_id(sc.head, back), sc.head, back), None)
        self.assertEqual(frame.restored, ("q",))
        renamed = sc.add_tree(tree(NESTED_FILES, units.replace('id = "q"', 'id = "q2"')))
        fresh_frame = Frame(d.s.h, d.s.n, Transformation(transformation_id(sc.head, renamed), sc.head, renamed), None)
        self.assertEqual(fresh_frame.restored, (), "a new subject is no restoration")

    def test_a_demoted_subject_promoted_again_is_a_restoration(self) -> None:
        # catalogue §7.6: "A tenure ends when ``s`` is demoted to a part ... a later restoration starts a new tenure";
        # the demoted subject is still a head part (L2 check N3); a part that never was a subject is no restoration
        from ._scenario import integrate
        from .test_phase_f_step4c import NESTED, NESTED_FILES

        subject = '\n    [[unit]]\n    id = "q"\n    kind = "D3"\n    part_of = "s1"\n    scope = [{ file = "pkg/a.py" }]\n'
        part = subject.replace('kind = "D3"', 'subject = false')
        sc = Scenario(NESTED + subject, NESTED_FILES)
        y, cy, _ = submit_unbound(sc, {}, agent("maker"), "task-demote", manifest=NESTED + part)
        integrate(sc, y, cy)
        d = sc.derive()
        self.assertFalse(d.s.view.structure.units["q"].subject)
        back = sc.add_tree(tree(NESTED_FILES, NESTED + subject))
        frame = Frame(d.s.h, d.s.n, Transformation(transformation_id(sc.head, back), sc.head, back), None)
        self.assertEqual(frame.restored, ("q",))
        never = sc.add_tree(tree(NESTED_FILES, NESTED.replace('subject = false\n    scope = [{ prefix', 'kind = "D3"\n    scope = [{ prefix', 1) + part))
        fresh = Frame(d.s.h, d.s.n, Transformation(transformation_id(sc.head, never), sc.head, never), None)
        self.assertEqual(fresh.restored, (), "promoting a part that was never a subject restores nothing")

    def test_detection_at_conformance_owes_the_slots_and_closeout(self) -> None:
        # A10 §7 #4: raises the revert occasion at conformance and owes closeout_learning; a partial revert does not
        f = self.history()
        reverted = f.result(test_lint.FILES["records.md"])
        partial = f.result("# Records B\n\n")
        w = f.w()
        self.assertEqual(f.item().occasions, {}, "nothing declared: the item as issued owes nothing")
        c = w.conformance(reverted)
        self.assertEqual((c.detected, c.occasions), (True, {"revert_restoration": A}))
        self.assertEqual(c.memory_slots, {"pem_activation", "closeout_learning"})
        self.assertEqual(missing(w, reverted), {"pem_activation", "closeout_learning"})
        p = w.conformance(partial)
        self.assertEqual((p.detected, p.occasions, p.memory_slots), (False, {}, set()))
        self.assertEqual(missing(w, partial), set())

    def test_a_declared_revert_answer_covers_detection(self) -> None:
        f = self.history(extra='change_intent = ["revert"]')
        rid = f.result(test_lint.FILES["records.md"], {**SLOTS, "pem_activation": activation(("revert_restoration", False)),
                                                       "closeout_learning": CLOSEOUT})
        w = f.w()
        self.assertEqual(w.conformance(rid).occasions, {"revert_restoration": A})
        self.assertEqual(missing(w, rid), set())

    def test_unpinned_detection_owes_nothing(self) -> None:
        f = self.history(analyzers=TODAY)
        rid = f.result(test_lint.FILES["records.md"])
        w = f.w()
        self.assertEqual((w.conformance(rid).occasions, w.conformance(rid).memory_slots),
                         ({"revert_restoration": A}, set()))


# ---------------------------------------------------------------------------------------------------------------
# the recurrence rework (S-10 item 2, §9; SD-133; reading R19)


class RevertRecurrence(unittest.TestCase):
    @staticmethod
    def history(**kw) -> PemFlow:
        f = PemFlow(**kw)
        f.sc.absorb({"records.md": "# Records B\n"})
        return f

    def test_keyed_on_the_transformation_whether_or_not_it_integrates(self) -> None:
        # revert_recurrence_on_the_admitted_result
        f = self.history()
        x, cand = f.submit(test_lint.FILES["records.md"])
        w = f.w()
        (found,) = recurrences(w, "revert")
        self.assertEqual((found.target, found.holder, found.plan),
                         ({"recurrence": "revert", "transformation": x}, "PRINCIPAL", "plan.work"))
        self.assertEqual(w.briefing.decision_outcomes(found), ["AMEND", "CHALLENGE", "DECLINE", "ESCALATE"])
        self.assertEqual(MEMORY_SLOTS & set(w.briefing.owed_slots(found)), {"pem_activation"})
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        (still,) = recurrences(f.w(), "revert")
        self.assertEqual(still.id, found.id, "derived at the result's admission; integration changes nothing")

    def test_no_revert_no_decision(self) -> None:
        f = self.history()
        f.submit("# Records C\n")
        f.submit("# Records B\n\n")
        self.assertEqual(recurrences(f.w(), "revert"), [])

    def test_answered_once_and_each_iteration_fresh(self) -> None:
        # recurrence_decision_answered_once; each_iteration_derives_a_fresh_decision
        f = self.history()
        f.submit(test_lint.FILES["records.md"])
        (first,) = recurrences(f.w(), "revert")
        f.decide(first, "DECLINE")
        self.assertEqual(recurrences(f.w(), "revert"), [])
        f.decide(first, "AMEND")
        self.assertEqual(recurrences(f.w(), "revert"), [], "a later decision naming it reopens nothing")
        f.sc.absorb({"other/a.md": "moved\n"})  # a new head, so the same reverting content is a new X
        x2, _ = f.submit(test_lint.FILES["records.md"])
        found = recurrences(f.w(), "revert")
        self.assertEqual([o.target["transformation"] for o in found], [x2], "X2 is a new transformation")
        self.assertNotEqual(found[0].id, first.id)

    def test_holder(self) -> None:
        # revert_recurrence_holder, revert_holder_item_plan_first (§12.5)
        for workflow, expected in (("", ("HUMAN", None)), ('[workflow]\nstanding_plan = "plan.work"\n',
                                                          ("PRINCIPAL", "plan.work"))):
            with self.subTest(workflow=workflow):
                f = self.history(workflow=workflow)
                x, _, _ = submit_unbound(f.sc, {"records.md": test_lint.FILES["records.md"]}, agent("maker"), "loose")
                (found,) = recurrences(f.w(), "revert")
                self.assertEqual((found.target["transformation"], found.holder, found.plan), (x, *expected))
                owed = MEMORY_SLOTS & set(f.w().briefing.owed_slots(found))
                self.assertEqual(owed, set() if expected[0] == "HUMAN" else {"pem_activation"},
                                 "a human holder owes no slot (E3, SD-133 (b))")
        g = self.history(workflow='[workflow]\nstanding_plan = "other"\n')
        g.submit(test_lint.FILES["records.md"])
        (found,) = recurrences(g.w(), "revert")
        self.assertEqual((found.holder, found.plan), ("PRINCIPAL", "plan.work"), "the item's plan first")


class ResultRecurrence(unittest.TestCase):
    def test_template_one_decision_per_detecting_result(self) -> None:
        # template_recurrence_one_decision_per_detecting_result; ..._holder_and_outcomes; answered once (SD-133 (a))
        f = PemFlow(budget=5)
        rids = [f.result(f"# Records {n}\n", {"claims": []}, "PARTIAL") for n in (1, 2, 3)]
        w = f.w()
        found = recurrences(w, "template")
        self.assertEqual(sorted(o.target["result"] for o in found), sorted(rids[1:]), "the second and each later")
        for o in found:
            self.assertEqual((o.holder, o.plan), ("PRINCIPAL", "plan.work"))
            self.assertEqual(w.briefing.decision_outcomes(o), ["AMEND", "CHALLENGE", "DECLINE", "ESCALATE"])
        second = next(o for o in found if o.target["result"] == rids[1])
        f.decide(second, "DECLINE")
        self.assertEqual([o.target["result"] for o in recurrences(f.w(), "template")], [rids[2]],
                         "a record key: the answer closes only its own decision")
        rid4 = f.result("# Records 4\n", {"claims": []}, "PARTIAL")
        self.assertEqual(sorted(o.target["result"] for o in recurrences(f.w(), "template")), sorted([rids[2], rid4]))

    def test_one_failure_is_no_recurrence(self) -> None:
        f = PemFlow(budget=5)
        f.result("# Records 1\n", {"claims": []}, "PARTIAL")
        clean = f.result("# Records 2\n")
        self.assertTrue(f.w().conformance(clean).clean)
        self.assertEqual(recurrences(f.w(), "template"), [])

    def test_repeated_discrepancies_by_one_route(self) -> None:
        """SD-150 (S-10 revision 7): the second and each later result of one obligation holding DISCREPANCY, from any
        HARD template, derives ``recurrence.discrepancy`` keyed on that record, unless the record already derives
        ``recurrence.template``; a result with no DISCREPANCY counts nothing (SC1: E31's record-keyed decisions are
        never held on a chain)."""

        f = PemFlow(budget=6)
        deviated = f.result("# Records 1\n", UNDETECTED, "PARTIAL")  # deviations_declared
        quiet = f.result("# Records 2\n", SLOTS, "PARTIAL")  # no DISCREPANCY
        cited = f.result("# Records 3\n", UNCITED, "PARTIAL")  # citations_support: the second discrepant result
        deviated_again = f.result("# Records 4\n", UNDETECTED, "PARTIAL")  # deviations_declared again: template
        w = f.w()
        self.assertEqual([sorted(w.conformance(r).classes - {"CLEAN", "SIGNAL"}) for r in (deviated, quiet, cited,
                                                                                         deviated_again)],
                         [["DISCREPANCY"], [], ["DISCREPANCY"], ["DISCREPANCY"]])
        self.assertEqual([o.target for o in recurrences(w, "discrepancy")],
                         [{"recurrence": "discrepancy", "result": cited}])
        self.assertEqual([o.target for o in recurrences(w, "template")],
                         [{"recurrence": "template", "result": deviated_again}], "one decision per detecting record")
        (found,) = recurrences(w, "discrepancy")
        self.assertEqual(found.holder, "PRINCIPAL")
        self.assertIn(found.id, w.binding_index())

    def test_a_template_record_counts_and_names_the_discrepancy(self) -> None:
        # S-10 revision 7: a discrepant record deriving recurrence.template derives no second decision but counts, and
        # the template decision's brief text names the discrepancy
        f = PemFlow(budget=6)
        f.result("# Records 1\n", {**SLOTS, "claims": []}, "PARTIAL")  # slots_filled, no DISCREPANCY
        both = f.result("# Records 2\n", {**UNDETECTED, "claims": []}, "PARTIAL")  # slots_filled again + deviation
        cited = f.result("# Records 3\n", UNCITED, "PARTIAL")
        w = f.w()
        (template,) = recurrences(w, "template")
        self.assertEqual(template.target, {"recurrence": "template", "result": both})
        self.assertNotIn("repeated discrepancy", template.detail, "the first discrepant result of the route")
        self.assertEqual([o.target for o in recurrences(w, "discrepancy")],
                         [{"recurrence": "discrepancy", "result": cited}], "the template record counted")
        again = f.result("# Records 4\n", {**UNCITED, "deviations": []}, "PARTIAL")  # citations_support again
        (_, later) = sorted(recurrences(f.w(), "template"), key=lambda o: o.target["result"] != both)
        self.assertEqual(later.target["result"], again)
        self.assertIn("repeated discrepancy FAITHFULNESS.citations_support", later.detail)

    def test_one_discrepancy_derives_nothing(self) -> None:
        f = PemFlow(budget=5)
        f.result("# Records 1\n", {**SLOTS, "claims": []}, "PARTIAL")  # INCOMPLETE, no DISCREPANCY: counts nothing
        f.result("# Records 2\n", UNCITED, "PARTIAL")
        f.result("# Records 3\n", SLOTS, "PARTIAL")
        self.assertEqual(recurrences(f.w(), "discrepancy"), [])

    def test_counted_per_obligation(self) -> None:
        # "the same HARD template failing on one obligation": two parts of one item are two obligations
        from .test_partition import PartFlow

        f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        self.assertEqual(recurrences(f.w(), "template"), [])

        def fail(part, files, slots: dict | None = None) -> str:
            f.counter += 1
            task = f"part-{f.counter}"
            base, cand, x, _ = f._candidate(files)
            result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                            outcome="PARTIAL", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                            fields={"slots": slots if slots is not None else {"claims": []}})
            result["binding"] = dict(fresh(agent("maker"), task), obligation=part.obligation.id,
                                     write_scope=list(part.share[3]),
                                     item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
            result = with_id(result)
            f.sc.admit(result)
            return result["id"]

        fail(f.item().parts[0], {"records.md": "# one\n"})
        fail(f.item().parts[1], {"notes/a.md": "two\n"})
        self.assertEqual(recurrences(f.w(), "template"), [], "each part's obligation failed once")
        third = fail(f.item().parts[0], {"records.md": "# three\n"})
        self.assertEqual([o.target["result"] for o in recurrences(f.w(), "template")], [third])

        # SD-150, S-10 revision 7: "one route" is one item or part obligation, so discrepancies count per part too
        self.assertEqual(recurrences(f.w(), "discrepancy"), [])
        fail(f.item().parts[1], {"notes/a.md": "four\n"}, UNDETECTED)
        self.assertEqual(recurrences(f.w(), "discrepancy"), [], "the second part's first discrepancy")
        fail(f.item().parts[0], {"records.md": "# five\n"}, UNDETECTED)
        self.assertEqual(recurrences(f.w(), "discrepancy"), [], "the first part's first: not counted with the second's")
        sixth = fail(f.item().parts[0], {"records.md": "# six\n"}, UNCITED)
        self.assertEqual([o.target["result"] for o in recurrences(f.w(), "discrepancy")], [sixth])

    @staticmethod
    def two_items(pinned: bool = False) -> Flow:
        a = test_lint.item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', budget=5,
                                 o1_verifier='"REVIEW"', secondary="[]", dependencies="{}")
        b = a.replace('item = "work"', 'item = "other"').replace('"records.md"', '"other/a.md"')
        text = (test_lint.plan_text(a) + "\n## Second\n\nAlso this.\n\n### o1\n\nX.\n\n### o2\n\nY.\n\n"
                f"```ssds-item\n{b}```\n")
        manifest = MANIFEST + '''
    [[unit]]
    id = "plan.work.second"
    part_of = "plan.work"
    subject = false
    scope = [{ file = "plans/work.md", heading = ["Second"] }]
'''
        f = Flow.__new__(Flow)
        files = {**test_lint.FILES, "plans/work.md": text, "other/a.md": "a\n"}
        if pinned:  # as PemFlow's ledger: the reader pinned (C3), a PEM root, its publication
            policy = f'schema = 1\n[pem]\nacceptors = ["{HUMAN}"]\n' + test_lint.RUNNERS
            f.sc = Scenario(manifest, {**files, ROOT_PATH: memory()}, modes=UNGOVERNED, policy=policy,
                            analyzers=PINNED, repositories=[REPO])
            publish(f.sc)
        else:
            f.sc = Scenario(manifest, files)
        f.counter = 0
        sc = f.sc
        from ._scenario import attested, content, judgment

        units = ["plan.work.item", "plan.work.second"]
        objective = sc.rev("plan.work.objective")
        sc.admit(*attested(judgment(
            "PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=OWNER,
            basis=[content("plan.work.objective", objective)] + [content(u, sc.rev(u), "PLAN_CONTROL") for u in units],
            fields={"objective": {"unit": "plan.work.objective", "rev": objective},
                    "items": [{"unit": u, "rev": sc.rev(u)} for u in units]})))
        return f

    @staticmethod
    def fail(f: Flow, unit: str, path: str, n: int, slots: dict | None = None) -> str:
        f.counter += 1
        task = f"task-{f.counter}"
        sc = f.sc
        cand = sc.add_tree(tree(dict(sc.files, **{path: f"failed {n}\n"}), sc.manifest))
        x = transformation_id(sc.head, cand)
        (item,) = [i for i in Workflow(sc.derive()).items.all if i.unit == unit]
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": sc.head},
                        outcome="PARTIAL", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": slots if slots is not None else {"claims": []}})
        result["binding"] = dict(fresh(agent("maker"), task), obligation=item.obligation.id,
                                 item={"unit": unit, "rev": sc.rev(unit)})
        result = with_id(result)
        sc.admit(result)
        return result["id"]

    def test_family_and_discrepancy_on_one_record(self) -> None:
        # S-10 revision 7: a record may derive both recurrence.family and recurrence.discrepancy (only a template
        # recurrence takes the discrepancy's place)
        f = self.two_items()
        self.fail(f, "plan.work.item", "records.md", 1, UNDETECTED)
        self.fail(f, "plan.work.second", "other/a.md", 2, UNCITED)
        both = self.fail(f, "plan.work.second", "other/a.md", 3, UNDETECTED)
        w = Workflow(f.sc.derive())
        self.assertIn({"recurrence": "family", "finding": both}, [o.target for o in recurrences(w, "family")])
        self.assertEqual([o.target for o in recurrences(w, "discrepancy")],
                         [{"recurrence": "discrepancy", "result": both}])

    def test_family_on_a_new_item(self) -> None:
        # family_recurrence_on_a_new_item: f2 adds item b to the family; f3 on b adds nothing to it
        f = self.two_items()
        self.assertEqual(len(Workflow(f.sc.derive()).items.all), 2)
        f1 = self.fail(f, "plan.work.item", "records.md", 1)
        w = Workflow(f.sc.derive())
        self.assertEqual(recurrences(w, "family"), [])
        f2 = self.fail(f, "plan.work.second", "other/a.md", 2)
        f3 = self.fail(f, "plan.work.second", "other/a.md", 3)
        w = Workflow(f.sc.derive())
        (family,) = recurrences(w, "family")
        self.assertEqual((family.target, family.holder, family.plan),
                         ({"recurrence": "family", "finding": f2}, "PRINCIPAL", "plan.work"))
        self.assertEqual([o.target["result"] for o in recurrences(w, "template")], [f3],
                         "f3 is the second failure on its own obligation; f1's obligation failed once")
        self.assertNotIn(f1, {o.target.get("finding") for o in recurrences(w, "family")})


# ---------------------------------------------------------------------------------------------------------------
# the principal's result bound to a recurrence decision: its contract and the slots it owes (S-10 items 2, 9;
# SD-133 (a), (b); L2a/L2b review B2)


def answer_bound(f: Flow, decision, slots: dict, actor: str = PRINCIPAL) -> str:
    """The coordination task answering ``decision``: its ``DECLINE`` and its ``TASK_RESULT``, both bound to the
    decision, in one request (the answer arrives with the result). Returns the result's record id."""

    f.counter += 1
    task = f"coord-{f.counter}"
    binding = fresh(actor, task, obligation=decision.id, role="PRINCIPAL")
    answer = judgment("COORDINATION_DECISION", {"records": [decision.id]}, "DECLINE", actor=actor, actor_class="AGENT",
                      binding=binding, fields={"tasks": []})
    result = record("TASK_RESULT", target={"task": task}, outcome="COMPLETE", actor=actor, actor_class="AGENT",
                    fields={"slots": slots})
    result["binding"] = binding
    result = with_id(result)
    f.sc.admit(answer, result)
    return result["id"]


CLAIMS = {"claims": SLOTS["claims"]}


def incomplete(w: Workflow, rid: str) -> set[tuple[str, str]]:
    return {(h.template, h.finding) for h in w.conformance(rid).hits if h.cls == "INCOMPLETE"}


class TheRecurrenceResult(unittest.TestCase):
    """A principal's result bound to a recurrence decision resolves its system contract through the binding index,
    the decision answered in the same request included, and owes ``pem_activation`` on a pinned ledger with a PEM
    root (E2); none where the human holds the decision (E3) or the reader is unpinned (C3)."""

    def revert(self, **kw) -> tuple[PemFlow, object]:
        f = RevertRecurrence.history(**kw)
        f.submit(test_lint.FILES["records.md"])
        (found,) = recurrences(f.w(), "revert")
        return f, found

    def template(self, **kw) -> tuple[PemFlow, object]:
        f = PemFlow(budget=5, **kw)
        for n in (1, 2):
            f.result(f"# Records {n}\n", {"claims": []}, "PARTIAL")
        (found,) = recurrences(f.w(), "template")
        return f, found

    def family(self, pinned: bool = True) -> tuple[Flow, object]:
        f = ResultRecurrence.two_items(pinned)
        ResultRecurrence.fail(f, "plan.work.item", "records.md", 1)
        ResultRecurrence.fail(f, "plan.work.second", "other/a.md", 2)
        (found,) = recurrences(Workflow(f.sc.derive()), "family")
        return f, found

    def discrepancy(self, **kw) -> tuple[PemFlow, object]:
        f = PemFlow(budget=5, **kw)
        f.result("# Records 1\n", UNDETECTED, "PARTIAL")
        f.result("# Records 2\n", UNCITED, "PARTIAL")
        (found,) = recurrences(f.w(), "discrepancy")
        return f, found

    def kinds(self, pinned: bool = True):
        kw = {} if pinned else {"analyzers": TODAY}
        return (("revert", lambda: self.revert(**kw)), ("template", lambda: self.template(**kw)),
                ("family", lambda: self.family(pinned)), ("discrepancy", lambda: self.discrepancy(**kw)))

    def test_it_owes_pem_activation_and_only_that(self) -> None:
        for kind, build in self.kinds():
            with self.subTest(kind):
                f, found = build()
                self.assertEqual(found.holder, "PRINCIPAL")
                rid = answer_bound(f, found, CLAIMS)
                w = Workflow(f.sc.derive())
                self.assertEqual(recurrences(w, kind), [], "answered: no longer derived as open")
                self.assertIn(found.id, w.binding_index(), "indexed for binding, answered included")
                self.assertEqual(incomplete(w, rid),
                                 {("OBLIGATION.slots_filled", "required slot pem_activation is empty or missing")})

    def test_answered_it_is_complete(self) -> None:
        for kind, build in self.kinds():
            for activates, slots in ((False, {}), (True, {"historical_applicability": HAS})):
                with self.subTest(kind, activates=activates):
                    f, found = build()
                    rid = answer_bound(f, found, {**CLAIMS, "pem_activation": activation(("recurrence", activates)),
                                                  **slots})
                    w = Workflow(f.sc.derive())
                    # L2e's templates 2 and 3 judge this fixture HAS (no stored envelope, a made-up basis); the slots
                    # owed are this test's (test_gate_lift_l2e answers a recurrence decision with a HAS they pass)
                    self.assertEqual({h for h in incomplete(w, rid) if h[0] not in MEMORY_LEVEL}, set())
                    self.assertEqual(w.conformance(rid).memory_slots,
                                     {"historical_applicability"} if activates else set())
        f, found = self.template()
        rid = answer_bound(f, found, {**CLAIMS, "pem_activation": activation(("recurrence", True))})
        self.assertEqual(missing(Workflow(f.sc.derive()), rid), {"historical_applicability"},
                         "an activating answer owes the HAS (A10 §7 #2)")

    def test_a_human_held_one_owes_none(self) -> None:
        # E3, SD-133 (b): the revert decision with no item plan and no standing plan is the human's
        f = RevertRecurrence.history()
        submit_unbound(f.sc, {"records.md": test_lint.FILES["records.md"]}, agent("maker"), "loose")
        (found,) = recurrences(f.w(), "revert")
        self.assertEqual(found.holder, "HUMAN")
        rid = answer_bound(f, found, CLAIMS)
        self.assertEqual(incomplete(Workflow(f.sc.derive()), rid), set())

    def test_unpinned_it_owes_none(self) -> None:
        for kind, build in self.kinds(pinned=False):
            with self.subTest(kind):
                f, found = build()
                rid = answer_bound(f, found, CLAIMS)
                self.assertEqual(incomplete(Workflow(f.sc.derive()), rid), set())

    def test_an_unknown_obligation_still_names_no_contract(self) -> None:
        # the control: the index resolves recurrence decisions only, not any id
        f, found = self.template()
        rid = answer_bound(f, replace_id(found), CLAIMS)
        self.assertEqual(incomplete(Workflow(f.sc.derive()), rid),
                         {("OBLIGATION.slots_filled", "the result names no contract and no derived obligation")})


class TheBindingIndexTerminates(unittest.TestCase):
    def test_an_item_result_naming_no_item_revision(self) -> None:
        # recurrence detection reads every item result's conformance while the index is built, the route only the
        # latest's: an earlier one naming no item revision and no candidate resolves its contract through the index,
        # re-entered, and reads the base index. (The latest one recursing through ``route`` is older than L2b.)
        f = PemFlow(budget=5)
        item = f.item()
        result = record("TASK_RESULT", target={"task": "bare"}, outcome="PARTIAL", actor=agent("maker"),
                        actor_class="AGENT", fields={"slots": {"claims": []}})
        result["binding"] = fresh(agent("maker"), "bare", obligation=item.obligation.id)
        result = with_id(result)
        f.sc.admit(result)
        for n in (1, 2):
            f.result(f"# Records {n}\n", {"claims": []}, "PARTIAL")
        w = f.w()
        index = w.binding_index()
        self.assertIn(item.obligation.id, index)
        self.assertTrue(recurrences(w, "template"))
        self.assertIsNotNone(w.conformance(result["id"]).contract[0], "bound to the item obligation, in the base")


def replace_id(o):
    from dataclasses import replace

    return replace(o, id="sha256:" + "0" * 64)


# ---------------------------------------------------------------------------------------------------------------
# §13.4's rule for memory and change_intent (A10 §7 #18), replacing L1a's R11


class TheAmendmentRule(unittest.TestCase):
    def amended(self, before: str, after: str) -> str:
        return test_lint.Tightening.amended(None, test_lint.item_block(extra_contract=before),  # type: ignore[arg-type]
                                            test_lint.item_block(extra_contract=after))

    def test_terms_change_r2_bind_and_intent_r1(self) -> None:
        base = 'memory = { bind = ["FF-001"], terms = ["a"] }'
        cases = (('memory = { bind = ["FF-001"], terms = ["a", "b"] }', "R2"),
                 ('memory = { bind = ["FF-001", "FF-002"], terms = ["a"] }', "R1"),
                 (base + '\nchange_intent = ["rework"]', "R1"),
                 ('memory = { terms = ["a"] }', "R2"),
                 ('memory = { bind = ["FF-001"], terms = ["b"] }', "R2"),
                 ('memory = { bind = ["FF-001"], terms = ["a"] }', "R1"),
                 ('memory = { bind = ["PEM"], terms = ["a"] }', "R2"))
        for after, expected in cases:
            with self.subTest(after):
                self.assertEqual(self.amended(base, after), expected)

    def test_removing_an_intent_is_r2(self) -> None:
        self.assertEqual(self.amended('change_intent = ["rework"]', ""), "R2")
        self.assertEqual(self.amended('change_intent = ["rework"]', 'change_intent = ["rework", "revert"]'), "R1")
        self.assertEqual(self.amended("", 'memory = { bind = ["PEM"] }'), "R1")
        self.assertEqual(self.amended("", 'memory = { terms = ["a"] }'), "R2", "adding a first term changes terms")

    def test_pure(self) -> None:
        # the model's case, as written: (terms, bind, intent) old -> new
        old = (("E1",), ("a",), ())
        self.assertEqual([memory_tightens(*old, *new) for new in ((("E1",), ("a", "b"), ()), (("E1", "E2"), ("a",), ()),
                                                                  (("E1",), ("a",), ("rework",)), ((), ("a",), ()))],
                         [False, True, True, False])
        self.assertFalse(memory_tightens((), ("a", "b"), (), (), ("b", "a"), ()), "a reordering is a terms change")

    def test_an_r1_change_removes_no_slot(self) -> None:
        # #18: adding a bind entry or an intent removes no required slot
        before = PemFlow("MIGRATE")
        for extra in ('memory = { bind = ["PEM"] }', 'change_intent = ["optimization"]'):
            with self.subTest(extra):
                after = PemFlow("MIGRATE", extra)
                self.assertTrue(set(before.item().required_slots) <= set(after.item().required_slots))


if __name__ == "__main__":
    unittest.main()
