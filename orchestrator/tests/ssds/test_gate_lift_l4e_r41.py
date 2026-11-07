"""L4e part 1: R41's general producing context (gate-lift plan §4.6, revisions 39-41).

Oracles transcribe R41, design I3, catalogue §7.1/RR-2/§13.4 and the written S2 binding cases; no model execution.
"""

from __future__ import annotations

import hashlib
import json
import unittest
from unittest import mock

from ssds.admission.checks import is_reattestation, producing_context
from ssds.derivation import derive
from ssds.derivation.workflow import Workflow
from ssds.ledger.read import transformation_id, with_id

from ._scenario import store
from .test_admission_requests import RequestFixture, task_result
from .test_conformance import accepted_plan, submit
from .test_gate_lift_l3c import PLAIN, PlanLedger
from .test_lint import plan_text


def fixture_key() -> str:
    """§13.4: explicit PLAIN fixture prose/fixed fields, serialized independently in the existing work-key format.

    Tightenable controls (scope, budget, etc.) are absent. These are fixture inputs, not production reads.
    """

    prose = (b"## Item\n\nMake the solver adaptive.\n\n### o1\n\nThe convergence evidence passes.\n\n"
             b"### o2\n\nThe change is reviewed.\n\n")
    fixed = {"id": "work", "kind": "DOCUMENT", "authority": None, "specialist": None, "objective": "item",
             "governing": [], "acceptance_criteria": [], "affected": ["records.md"], "gates": [], "depends_on": [],
             "obligations": [["o1", "o1", "'REVIEW'"], ["o2", "o2", "'REVIEW'"]], "artifacts": [], "evidence": []}
    encoded = json.dumps(fixed, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(prose + b"\x00" + encoded).hexdigest()


class ItemContexts(PlanLedger):
    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.issued_item = self.issue_for(self.item_obligation())

    def test_item_key_is_derived_without_authored_values(self) -> None:
        """R41 bullet 1/§13.4: issued prose/fixed fields supply the key, the contract supplies scope."""

        result, x = self.submission(self.issued_item)
        self.assertNotIn("item_key", result["binding"])
        self.assertNotIn("write_scope", result["binding"])
        decision = self.admit(self.signed(self.issued_item, [result]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertEqual(producing_context(self.derive().s, result), ((x, ("records.md",), fixture_key()), ()))

    def test_authored_item_key_must_equal_derived_key(self) -> None:
        """R41 bullet 2: a different authored item_key is refused REF_PRODUCING_CONTEXT."""

        result, _ = self.submission(self.issued_item)
        result = with_id({**result, "binding": {**result["binding"], "item_key": "sha256:" + "0" * 64}})
        decision = self.admit(self.signed(self.issued_item, [result]))
        self.assertEqual(dict(decision.refused).get(result["id"]), ("REF_PRODUCING_CONTEXT",), decision)
        self.assertNotIn(result["id"], decision.admitted)

    def test_authored_scope_must_equal_derived_scope(self) -> None:
        """R41 bullet 2: a different authored write_scope is refused REF_PRODUCING_CONTEXT."""

        result, _ = self.submission(self.issued_item)
        result = with_id({**result, "binding": {**result["binding"], "write_scope": ["src"]}})
        decision = self.admit(self.signed(self.issued_item, [result]))
        self.assertEqual(dict(decision.refused).get(result["id"]), ("REF_PRODUCING_CONTEXT",), decision)

    def test_matching_authored_values_are_admitted(self) -> None:
        """R41 bullet 2 requires equality, not absence, of authored values."""

        result, _ = self.submission(self.issued_item)
        result = with_id({**result, "binding": {**result["binding"], "item_key": fixture_key(),
                                               "write_scope": ["records.md"]}})
        decision = self.admit(self.signed(self.issued_item, [result]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)


class HistoricalContexts(unittest.TestCase):
    def scenario(self, *, before_result: bool):
        wide = PLAIN.replace('write_scope = ["records.md"]', 'write_scope = ["records.md", "records"]')
        sc = accepted_plan(wide)
        o = next(o for o in Workflow(sc.derive()).obligations if o.kind == "DOCUMENT")
        issued_at = sc.position - 1
        if before_result:
            sc.absorb({"plans/work.md": plan_text(PLAIN)})
        digest = store(sc, {"envelope": {"issued_at_position": issued_at}})
        x, _, result = submit(sc, {"records.md": "# Records\nDocumented.\n"})
        result = with_id({**result, "binding": {**result["binding"], "obligation": o.id, "envelope": digest}})
        sc.entries[-1]["records"] = [result]
        if not before_result:
            sc.absorb({"plans/work.md": plan_text(PLAIN)})
        return sc, x, result, o

    def test_issue_position_survives_r1_tightening_after_admission(self) -> None:
        """R41 historical resolution/§13.4: R1 keeps work identity while tightening scope, never rewriting issue."""

        sc, x, result, o = self.scenario(before_result=False)
        w = Workflow(sc.derive())
        self.assertIn(o.id, {ob.id for ob in w.obligations})
        self.assertEqual(w.items.of(o.id).item.contract.write_scope, ("records.md",))
        self.assertEqual(producing_context(w.s, result), ((x, ("records", "records.md"), fixture_key()), ()))

    def test_issue_position_survives_r1_tightening_before_result(self) -> None:
        """R41: resolve at issue, not admission or the current revision named by binding.item."""

        sc, x, result, _ = self.scenario(before_result=True)
        self.assertEqual(producing_context(sc.derive().s, result),
                         ((x, ("records", "records.md"), fixture_key()), ()))

    def test_underived_obligation_does_not_borrow_authored_item(self) -> None:
        """R41 revision 40: an underived obligation keeps authored context even when binding.item names an item."""

        sc, x, result, _ = self.scenario(before_result=False)
        authored = with_id({**result, "binding": {**result["binding"], "obligation": "obl", "item_key": "authored",
                                                 "write_scope": ["z", "a"]}})
        self.assertEqual(producing_context(sc.derive().s, authored), ((x, ("a", "z"), "authored"), ()))

    def test_an_item_not_derived_at_issue_has_nothing_to_derive(self) -> None:
        """R41 revision 40: an item derived now but not at issued_at_position cannot supply a context."""

        sc = accepted_plan(PLAIN)
        o = next(o for o in Workflow(sc.derive()).obligations if o.kind == "DOCUMENT")
        digest = store(sc, {"envelope": {"issued_at_position": 0}})  # before the plan acceptance
        x, _, result = submit(sc, {"records.md": "# Records\nDocumented.\n"})
        result = with_id({**result, "binding": {**result["binding"], "obligation": o.id, "envelope": digest,
                                               "item_key": "sha256:" + "a" * 64, "write_scope": ["records"]}})
        sc.entries[-1]["records"] = [result]
        self.assertEqual(producing_context(sc.derive().s, result), ((x, ("records",), "sha256:" + "a" * 64), ()))

    def test_r2_after_issue_does_not_replace_the_historical_key(self) -> None:
        """R41 bullet 1/§13.4: changed prose retires the current obligation, not the issued revision's key."""

        sc, x, result, o = self.scenario(before_result=False)
        sc.absorb({"plans/work.md": plan_text(PLAIN, prose="Different work.\n")})
        w = Workflow(sc.derive())
        self.assertNotIn(o.id, {ob.id for ob in w.obligations})
        self.assertEqual(producing_context(w.s, result), ((x, ("records", "records.md"), fixture_key()), ()))

    def test_an_item_bound_result_is_no_reattestation(self) -> None:
        """R46: a re-attestation is bound to REVALIDATE of X's current result; an item-bound result never is (the
        re-attestation cases are ``test_gate_lift_l4e``)."""

        sc, _, result, _ = self.scenario(before_result=False)
        self.assertFalse(is_reattestation(sc.derive().s, result))


class AuthoredContexts(RequestFixture):
    def test_system_bound_result_has_nothing_to_derive(self) -> None:
        """R41 revision 40: a derived system obligation is not an item; authored context remains exact."""

        issued = self.issue()  # a real derived system ACCEPT obligation
        x = transformation_id(self.baseline, self.baseline)
        result = self.bind(task_result(x, base=self.baseline, candidate=self.baseline), issued)
        result = with_id({**result, "binding": {**result["binding"], "item_key": "sha256:" + "a" * 64,
                                               "write_scope": ["code", "guide"]}})
        state = derive(self.admission.chain(), self.trees).s
        self.assertIn(issued.envelope["obligation_id"], {o.id for o in Workflow.historical(state.h, state.n).obligations})
        self.assertEqual(producing_context(state, result, binding=issued.binding()),
                         ((x, ("code", "guide"), "sha256:" + "a" * 64), ()))

    def test_same_context_joins_and_different_scope_refused(self) -> None:
        """R41 preserves S2 same_context_joins/different_scope_refused (§7.1, RR-2), including fixture bindings."""

        x = transformation_id(self.baseline, self.baseline)
        first = task_result(x, base=self.baseline, candidate=self.baseline)
        again = task_result(x, base=self.baseline, candidate=self.baseline, task="t-2")
        self.assertEqual(self.admit(self.request([first, again])).refused, (), "same_context_joins")
        other = task_result(x, base=self.baseline, candidate=self.baseline, scope=("code",), task="t-3")
        self.assertEqual(self.admit(self.request([first, other])).refused,
                         ((other["id"], ("REF_PRODUCING_CONTEXT",)),), "different_scope_refused")

    def test_ordinary_result_ignores_earlier_reattestation_in_request(self) -> None:
        """R41 revision 41 mixed comparison: ordinary results ignore earlier re-attestation contexts.

        Only the classification hook is controlled; Admission/producing_context execute normally.
        """

        x = transformation_id(self.baseline, self.baseline)
        attestation = task_result(x, base=self.baseline, candidate=self.baseline, scope=("code",))
        ordinary = task_result(x, base=self.baseline, candidate=self.baseline, task="ordinary")
        with mock.patch("ssds.admission.engine.is_reattestation", side_effect=lambda s, r: r["id"] == attestation["id"]):
            self.assertEqual(self.admit(self.request([attestation, ordinary])).refused, ())

    def test_ordinary_result_filters_admitted_contexts_only_by_the_hook(self) -> None:
        """R41 revision 41 mixed comparison also filters stored contexts, retaining every ordinary context.

        A trial prefix supplies pre-existing records below Admission.validate; only the classification hook is
        mocked (real re-attestations are ``test_gate_lift_l4e.AtAdmission``).
        """

        x = transformation_id(self.baseline, self.baseline)
        attestation = task_result(x, base=self.baseline, candidate=self.baseline, scope=("code",))
        ordinary = task_result(x, base=self.baseline, candidate=self.baseline, task="ordinary")
        original = task_result(x, base=self.baseline, candidate=self.baseline, scope=("src",), task="original")
        for stored, expected in (([attestation], []),
                                 ([attestation, original], [(ordinary["id"], ("REF_PRODUCING_CONTEXT",))])):
            with self.subTest(ordinary_context_present=len(stored) == 2):
                chain = self.admission.chain()
                head = chain.entries[-1]
                entry = self.admission.admission_entry(head, self.baseline, "sha256:" + "0" * 64, "ACCEPT", (),
                                                       stored, (), self.baseline)
                chain = self.admission.trial(chain, entry).s.h.chain
                request = self.request([ordinary], base_position=chain.readable_through)
                with mock.patch("ssds.admission.engine.is_reattestation",
                                side_effect=lambda s, r: r["id"] == attestation["id"]):
                    self.assertEqual(self.admission.validate(request, chain, chain.entries)[1], expected)
