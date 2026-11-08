"""Gate-lift plan L6e: the assembled cases (plan §4.8, R89). The five S3 kept-fence routing cases
(``qualification/ssds80/models/cases_s3.py``) replayed as constructed ledgers through the real derivation, each
expected route the case's literal outcome; and Phase E E15's P7 per fence (R85, survey A6).

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from .test_gate_lift_l6d import Fenced
from .test_routes import OWNER, document_item


def objective_change(n: int) -> dict[str, str]:
    """A plan change elsewhere (the Objective), the item and its budget unchanged (S3's "amendment elsewhere")."""

    return {"plans/work.md": document_item().replace("Adaptive solver.", f"Adaptive solver, round {n}.")}


def kept(budget: int = 3) -> Fenced:
    t = Fenced(budget)
    t.settle()
    t.decide_fence("REJECT")
    return t


def kept_decision(t: Fenced):
    (item,) = t.w().items.all
    return next(o for o in item.route.decisions if o.target.get("condition") == "kept-fence")


class S3KeptFence(unittest.TestCase):
    def test_fence_awaiting(self) -> None:
        """"a fence awaiting the human comes first" -> ``human-decision:fence``."""

        self.assertEqual(Fenced().route(), "human-decision:fence")

    def test_kept_fence_decline_resumes(self) -> None:
        """"a kept-fence DECLINE resumes the item's own route (catalogue §15.5)" -> ``re-dispatch``."""

        t = kept()
        t.f.decide(kept_decision(t), "DECLINE")
        self.assertEqual(t.route(), "re-dispatch")

    def test_kept_fence_decline_then_budget(self) -> None:
        """"the resumed route meets the spent budget" -> ``COORDINATE:budget-spent``."""

        t = kept(budget=1)
        t.f.decide(kept_decision(t), "DECLINE")
        self.assertEqual(t.route(), "COORDINATE:budget-spent")

    def test_kept_fence_amend_elsewhere_integrated(self) -> None:
        """"the fence is still kept after an amendment elsewhere: a new decision naming d1"."""

        t = kept()
        d1, change = t.f.decide(kept_decision(t), "AMEND", plan_change=objective_change(1))
        t.f.integrate(*change)
        self.assertEqual(t.route(), "COORDINATE:kept-fence")
        self.assertEqual(kept_decision(t).target["after"], d1["id"])

    def test_kept_fence_recurrence_human_decline_resumes(self) -> None:
        """Three counted AMENDs hold the next decision for a human (SD-55); the human's DECLINE resumes."""

        t = kept()
        for round_ in (1, 2, 3):
            _, change = t.f.decide(kept_decision(t), "AMEND", plan_change=objective_change(round_))
            t.f.integrate(*change)
        self.assertEqual(t.route(), "human-attention:kept-fence")
        t.f.decide(kept_decision(t), "DECLINE", actor=OWNER)
        self.assertEqual(t.route(), "re-dispatch")


class PerFence(unittest.TestCase):
    """E15's P7 per fence: a fence is passed only after a counted DECLINE of its own decision (survey A6)."""

    def test_a_second_kept_fence_is_not_answered_by_the_first_decline(self) -> None:
        t = kept()
        first = kept_decision(t)
        t.f.decide(first, "DECLINE")
        x, cand = t.f.submit("# Records\nThe solver adapts again.\n")
        t.f.review(x, cand, "PASS")
        t.base = t.f.sc.head
        t.f.integrate(x, cand)
        t.candidate, t.n = cand, t.f.sc.position - 1
        t.f.sc.fence(t.n)
        t.fence_commit = t.f.sc.head
        t.settle()
        t.decide_fence("REJECT")
        self.assertEqual(t.route(), "COORDINATE:kept-fence")
        self.assertNotEqual(kept_decision(t).id, first.id, "each kept fence is its own condition")


if __name__ == "__main__":
    unittest.main()
