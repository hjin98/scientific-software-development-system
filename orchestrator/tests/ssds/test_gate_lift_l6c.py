"""Gate-lift plan L6c: Admission's step 7 for fences (plan §4.8, R81, R82, R84; catalogue §8.3 step 7, §22.3, §31.4
"Human decision while a fence is pending: rejected (NOT_SETTLED)"; Phase F F41; SD-168).

The real ``Legality`` owner reads the held head, a hand-built ledger (integrations stay gated until L7).

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.admission.legality import Legality
from ssds.derivation.reports import Reports
from ssds.ledger.read import with_id

from ._scenario import HUMAN_B, OWNER, judgment, on_record
from .test_gate_lift_l6a import integrated


def human_decision(attention: str, outcome: str = "ACCEPT") -> dict:
    return with_id(judgment("HUMAN_DECISION", {"obligation": attention}, outcome))


class NotSettled(unittest.TestCase):
    def setUp(self) -> None:
        self.sc, self.n = integrated()
        self.result = self.sc.entries[self.n]["records"][0]  # the integrated enactment's TASK_RESULT
        self.sc.fence(self.n)

    def legality(self) -> tuple[Legality, Reports]:
        legality = Legality(self.sc.derive())
        return legality, Reports(legality.w)

    def test_a_decision_on_the_fence_attention_waits_for_settlement(self) -> None:
        """§31.4: rejected ``NOT_SETTLED`` while unsettled; checked before the target test (R84)."""

        legality, reports = self.legality()
        decision = human_decision(reports.fence_attention(self.n).id)
        self.assertEqual(legality.codes(decision), {"NOT_SETTLED"})

    def test_decisions_naming_the_enactment_wait_unrelated_ones_do_not(self) -> None:
        """F41: a human decision naming the fenced admission's records or its integration."""

        legality, _ = self.legality()
        direct = with_id(judgment("ACCEPTANCE", {"record": self.result["id"]}, "PASS", actor=OWNER))
        through_basis = with_id(judgment("ACCEPTANCE", {"subject": "records"}, "PASS", actor=OWNER,
                                         basis=[on_record(self.result["id"])]))
        transformation = with_id(judgment("HUMAN_DECISION", {"obligation": self.result["target"]["transformation"]},
                                          "ACCEPT"))
        unrelated = with_id(judgment("ACCEPTANCE", {"subject": "design"}, "PASS", actor=OWNER))
        self.assertIn("NOT_SETTLED", legality.codes(direct))
        self.assertIn("NOT_SETTLED", legality.codes(through_basis))
        self.assertIn("NOT_SETTLED", legality.codes(transformation))
        self.assertNotIn("NOT_SETTLED", legality.codes(unrelated))

    def test_never_lost_records_are_exempt(self) -> None:
        """§8.3 step 7: "Never-lost records are admitted whatever the state of their task" (F41)."""

        legality, _ = self.legality()
        adverse = with_id(judgment("REVIEW", {"record": self.result["id"]}, "NO_PASS", actor=HUMAN_B))
        self.assertEqual(legality.codes(adverse), set())

    def test_after_settlement_the_decision_is_admitted(self) -> None:
        """R82: R30 widened for the fence attention; R78: a new request observing the head settles it."""

        self.sc.refused()
        legality, reports = self.legality()
        self.assertEqual(legality.codes(human_decision(reports.fence_attention(self.n).id)), set())

    def test_other_attentions_stay_refused(self) -> None:
        """R82 widens R30 for SD-168's two targets only."""

        self.sc.refused()
        legality, _ = self.legality()
        self.assertEqual(legality.codes(human_decision("sha256:" + "e" * 64)), {"OBLIGATION_NOT_DERIVED"})

    def test_two_answers_in_one_request_refuse_it(self) -> None:
        """R81: one request, one answer, in either order."""

        self.sc.refused()
        legality, reports = self.legality()
        attention = reports.fence_attention(self.n).id
        accept, reject = human_decision(attention, "ACCEPT"), human_decision(attention, "REJECT")
        for records in ([accept, reject], [reject, accept]):
            self.assertIn("OBLIGATION_RESULT_DUPLICATE", legality.request_codes({}, records))
        self.assertNotIn("OBLIGATION_RESULT_DUPLICATE", legality.request_codes({}, [accept]))

    def test_a_second_request_finds_it_answered(self) -> None:
        """R81: the first counts; the attention is no longer derived."""

        self.sc.refused()
        _, reports = self.legality()
        attention = reports.fence_attention(self.n).id
        self.sc.admit(human_decision(attention, "REJECT"))
        legality, _ = self.legality()
        self.assertEqual(legality.codes(human_decision(attention, "ACCEPT")), {"OBLIGATION_NOT_DERIVED"})


if __name__ == "__main__":
    unittest.main()
