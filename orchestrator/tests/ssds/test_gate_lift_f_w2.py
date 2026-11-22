"""F-W2 / SD-247: an empty derived task scope judges no sibling content (Manual §5.10 (b), (f)).

Signed Admission and the real scratch publisher exercise partition, review, integration, currency and reach.
The underived principal control also uses signed Admission. No real ledger, network or model-derived oracle.
"""
from __future__ import annotations

import unittest

from ssds.derivation import Workflow
from ssds.derivation.context import derived_context, producing_context
from ssds.derivation.state import UNKNOWN
from ssds.dispatcher.requests import integration_request

from . import test_gate_lift_l7f as l7f
from . import test_gate_lift_l9c as l9c
from ._fixtures import record
from ._scenario import agent, judgment, retained_output_units
from .test_gate_lift_l8b import partition_spent
from .test_judgment import History


class EmptyPart(l9c.ItemLevelBuild):
    def test_empty_item_review_has_no_authors_or_content_minimum(self):
        """SD-247 applies to the item-level obligation too; SD-46's minimum is vacuous for empty W."""
        partition_spent(self)
        self.work_part(0, {})
        self.work_part(1, {})
        o = self.item_review()
        self.assertEqual(self.w().judged_authors(o), frozenset(), "SD-247: no outputs or judged authors")
        got, review, _ = self.by_reviewer(o, self.item_verdict(o.target, basis=[]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertEqual(w.d.j.judged_content(review["id"]), frozenset())
        self.assertEqual(w.d.j.judged_authors(review["id"]), frozenset())
        self.assertFalse(w.d.j.nonind(review["id"]))
        self.assertTrue(w.covers_judged_content(review["id"]))
        self.assertEqual(w.items.all[0].discharge(), "DISCHARGED", "Manual §13.7: the item-level review passes")

    def empty_review(self):
        partition_spent(self)
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe sibling.\n"})
        part = self.w().items.all[0].parts[1]
        self.issued1 = self.issue_for(part.obligation)
        result, self.x1 = self.part_result(self.issued1, {})
        got = self.put(self.signed(self.issued1, [result]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertEqual(derived_context(w.s, result), ((), w.items.all[0].key), "SD-247: derived empty share")
        self.assertEqual(w.d.j._context(self.x1), ((), w.items.all[0].key))
        self.assertEqual(retained_output_units(w.s, self.x1, w.s.view), set(),
                         "Manual §5.10 (b): the empty task scope retains no sibling output")
        o = self.review_obligation(self.x1)
        self.assertEqual(w.judged_authors(o), frozenset(), "SD-247: judge selection has no authors to exclude")
        req, review, _ = self.reviewer_request(self.x1, self.verdict(self.x1, basis=[]), slots=l9c.NONE_FOUND)
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        j = w.d.j
        self.assertEqual(j.judged_content(review["id"]), frozenset(), "Manual §5.10 (b): task's write scope")
        self.assertEqual(j.judged_authors(review["id"]), frozenset(), "SD-247: no pieces, no authors")
        self.assertFalse(j.nonind(review["id"]), "Manual §5.10 (f), SD-247: this fresh review is independent")
        self.assertTrue(w.covers_outputs(review["id"], self.x1), "SD-46: every unit of empty W, vacuously")
        self.assertTrue(w._qualifies(o, review["id"]))
        self.assertEqual(w.discharge(o), "DISCHARGED")
        got = self.put(integration_request(self.issued1, result["target"]["candidate"],
                                           len(self.entries()) - 1, self.head()))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.w().items.all[0].parts[1].discharge(), "DISCHARGED", "I6: empty part integrates")
        return review["id"]

    def test_empty_part_integrates_and_stays_discharged_when_sibling_moves(self):
        review = self.empty_review()
        self.foreign({"records.md": "# Records\nMoved by someone else.\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        w = self.w()
        self.assertTrue(w.d.j.supports_integration(review, w.s.n), "SD-247: the empty W is unchanged by drift")
        self.assertEqual([p.discharge() for p in w.items.all[0].parts], ["OPEN", "DISCHARGED"],
                         "Manual §10.4 + §5.10 (b): only the sibling's judged output moved")
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe sibling, again.\n"})
        w = self.w()
        self.assertTrue(w.d.j.supports_integration(review, w.s.n),
                        "Manual §5.10 (b): sibling content outside the empty scope cannot stale W")
        self.assertEqual([p.discharge() for p in w.items.all[0].parts], ["DISCHARGED", "DISCHARGED"],
                         "Manual §10.4: no judged output of the empty part moved")

    def test_adverse_empty_review_reaches_only_its_own_target(self):
        own = self.empty_review()
        sibling = next(r for r in self.w().s.of_kind("REVIEW")
                       if self.w().s.record(r)["target"].get("transformation") == self.x0)
        adverse = record("REVIEW", target={"transformation": self.x1}, frame={"transformation": self.x1},
                         outcome="NO_PASS", actor=self.human())
        got = self.human_put(adverse)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        j = self.w().d.j
        self.assertEqual(j.judged_content(adverse["id"]), frozenset())
        # Manual §5.10 (c): an empty W objection reaches only its own target, never a sibling.
        self.assertTrue(j.same_work(adverse["id"], own))
        self.assertFalse(j.same_work(adverse["id"], sibling))
        self.assertTrue(j.reaches_target(adverse["id"], "REVIEW", {"transformation": self.x1}))
        self.assertFalse(j.reaches_target(adverse["id"], "REVIEW", {"transformation": self.x0}))
        self.assertFalse(j.vetoed(sibling))


class Underived(l7f.CaseB):
    def test_principal_without_derived_scope_stays_unbounded(self):
        result, x, _ = self.first()
        w = self.wf()
        self.assertNotIn("write_scope", result["binding"], "the signed principal authors no scope")
        pieces, _, _ = w.d.j._transformation_work(x, None)
        self.assertIn("plan.work.item", {u for u, _ in pieces}, "SD-247: underived stays unbounded, fail-closed")
        self.assertEqual(w.d.j.transformation_authors(x), frozenset(result["binding"]["lineage"]),
                         "Manual §5.10 (b), (f): the recorded producing session remains excluded")
        self.assertEqual(producing_context(w.s, result), ((x, None, None), ()), "R41 + SD-247")
        self.assertEqual(w.d.j._context(x), (None, None))


# Inherited tests keep their original modules and owners; these classes borrow fixture machinery only.
for _class, _base in ((EmptyPart, l9c.ItemLevelBuild), (Underived, l7f.CaseB)):
    for _name in dir(_base):
        if _name.startswith("test_") and _name not in _class.__dict__:
            setattr(_class, _name, None)
del _class, _base


class EmptyWorkControls(unittest.TestCase):
    def test_integrated_empty_scope_has_no_authors_and_no_content_minimum(self):
        h = History()
        x = h.enact("a", "k", {"u": 1}, "A")
        review = judgment("REVIEW", {"integrated": "JOINT_INVARIANT", "of": "inv-empty",
                                    "at": f"sha256:{h.sc.position - 1:064x}", "changes": [x], "scope": []},
                          "PASS", actor=agent("reviewer"))
        h.sc.admit(review)
        w = Workflow(h.derive())
        self.assertEqual(w.d.j.judged_content(review["id"]), frozenset(), "Manual §5.10 (b): invariant scope")
        self.assertEqual(w.d.j.judged_authors(review["id"]), frozenset(), "SD-247 covers work judgments")
        self.assertTrue(w.covers_judged_content(review["id"]), "SD-46: empty W is covered without content reads")

    def test_unknown_authorship_outside_empty_work_stays_fail_closed(self):
        j = History().derive().j
        self.assertEqual(j._authors_of([]), frozenset({UNKNOWN}), "non-work empty input retains fail-closed reading")
        self.assertEqual(j._authors_of([("missing", "sha256:" + "0" * 64)]), frozenset({UNKNOWN}),
                         "Manual §5.10 (b): unresolvable piece has unknown authors")
        self.assertEqual(j._authors_of([("u", j.s.view.rev("u"))]), frozenset({UNKNOWN}),
                         "Manual §5.10 (b): legacy content has no admitted authoring record")


if __name__ == "__main__":
    unittest.main()
