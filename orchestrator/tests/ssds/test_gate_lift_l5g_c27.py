"""Gate-lift plan L5g, C27 (SD-175, C27 (a); plan §4.7): the budget-spent decision is keyed on the obligation's
identity, the item's work key (§13.4, SD-52), not its revision.

* An R1 tightening that leaves the partition valid keeps the decision, its PARTITION answer and the parts.
* One that invalidates the partition (a share no longer inside the tightened write scope) leaves the answer
  answering nothing (``partition_spec``'s lint), so the same decision is owed again: the principal decides again.
* An R2 amendment derives a new obligation, so a new decision.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from .test_partition import BLOCK, PartFlow, plan

SPLIT = [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])]


def partitioned() -> tuple[PartFlow, object]:
    f = PartFlow()
    f.spend(f.item().obligation)
    decision = f.budget_decision(f.item())
    f.partition(decision, SPLIT)
    return f, decision


def amend(f: PartFlow, block: str, prose: str = "Document the solver in three places.") -> None:
    text = plan().replace(BLOCK, block)
    if prose != "Document the solver in three places.":
        text = text.replace("Document the solver in three places.", prose)
    f.sc.absorb({"plans/work.md": text})


class DecisionIdentity(unittest.TestCase):
    def test_a_tightening_that_leaves_the_partition_valid_keeps_it(self) -> None:
        f, decision = partitioned()
        old = 'slots = ["claims", "unverified_assumptions", "deviations"]'
        amend(f, BLOCK.replace(old, old[:-1] + ', "findings"]'))  # R1: one more required slot
        item = f.item()
        self.assertEqual(item.obligation.id, f.item().obligation.id)
        self.assertIsNotNone(item.partition, "the PARTITION answer stands")
        self.assertEqual(len(item.parts), 2)
        self.assertEqual(item.partition.decision, item.partitions[0].decision)
        self.assertNotIn(decision.id, {o.id for o in item.route.decisions}, "the decision stays answered")

    def test_a_tightening_that_invalidates_the_partition_asks_again(self) -> None:
        f, decision = partitioned()
        amend(f, BLOCK.replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["records.md"]'))  # R1
        item = f.item()
        self.assertEqual(item.parts, (), "a share outside the tightened scope: the answer answers nothing")
        self.assertIn(decision.id, {o.id for o in item.route.decisions}, "the same decision, owed again")
        self.assertEqual(item.route.route, "COORDINATE:budget-spent")

    def test_an_r2_amendment_derives_a_new_decision(self) -> None:
        """SD-52, §10.4: an R2 amendment derives a new obligation (not issuable until a plan acceptance covers it),
        so the old obligation's decision is no longer derived."""

        f, decision = partitioned()
        amend(f, BLOCK, prose="Document the solver in four places.")  # R2: the prose changes
        self.assertNotIn(decision.id, {o.id for o in f.w().obligations})

if __name__ == "__main__":
    unittest.main()
