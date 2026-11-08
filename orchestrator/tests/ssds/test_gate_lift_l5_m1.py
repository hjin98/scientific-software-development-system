"""L5 repair M1: retained parts use §13.7's existing re-partition semantics.

SD-175/C27(a) retains previously discharged obligations when R1 invalidates
their split; §10.4 still evaluates discharge at the current head. A valid
re-partition of that reopened part derives children and replaces only its
parent. Expected states below follow these texts, not the discovery algorithm.
The PartFlow fixture supplies synthetic history; production derivation runs.
"""

from __future__ import annotations

import unittest

from .test_gate_lift_l5g_c27 import amend, partitioned
from .test_partition import BLOCK


def repartition_retained(*, discharged_sibling: bool = False):
    f, whole_decision = partitioned()
    a, b = f.item().parts
    if discharged_sibling:
        f.work_part(a, {"records.md": "# Records done\n"})
        a, b = f.item().parts
    aid, bid = a.obligation.id, b.obligation.id
    f.work_part(b, {"notes/a.md": "done a\n", "notes/b.md": "done b\n"})
    assert next(p for p in f.item().parts if p.obligation.id == bid).discharge() == "DISCHARGED"
    if discharged_sibling:
        assert next(p for p in f.item().parts if p.obligation.id == aid).discharge() == "DISCHARGED"
    amend(f, BLOCK.replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["notes/"]'))
    item = f.item()
    assert item.partition is None
    assert whole_decision.id in {o.id for o in item.route.decisions}
    b = next(p for p in item.parts if p.obligation.id == bid)
    assert b.discharge() == "OPEN"  # its review read the now-stale item revision (§10.4)
    f.attempt(b.obligation, "notes/a.md")
    b = next(p for p in f.item().parts if p.obligation.id == bid)
    assert b.iterations == 2 and b.budget_spent
    decision = f.budget_decision(b)
    answer = f.partition(decision, [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
    b = next(p for p in f.item()._all_parts if p.obligation.id == bid)
    assert b.valid_partition(answer["id"])
    return f, aid, bid, decision, answer, whole_decision


class RetainedRepartition(unittest.TestCase):
    def test_children_are_derived_by_the_answered_partition(self):
        """§13.7: a valid re-partition answer derives both executable child obligations."""
        f, _, bid, decision, answer, whole_decision = repartition_retained()
        item = f.item()
        self.assertEqual([(p.decision, p.replaces) for p in item.partitions], [(answer["id"], bid)])
        self.assertEqual([p.share[2] for p in item.parts], [frozenset({"o2"}), frozenset({"o3"})])
        derived = {o.id for o in f.w().obligations}
        self.assertTrue({p.obligation.id for p in item.parts} <= derived)
        self.assertNotIn(decision.id, derived, "the answered decision hands execution to the children")
        self.assertIn(whole_decision.id, derived, "b's answer cannot answer the invalid whole-item split")
        self.assertEqual([p.route.route for p in item.parts], ["dispatch", "dispatch"])

    def test_replaced_retained_parent_is_no_longer_required(self):
        """§13.7: b is history after replacement, with its identity and iterations recoverable."""
        f, _, bid, _, _, _ = repartition_retained()
        item = f.item()
        self.assertNotIn(bid, {p.obligation.id for p in item.parts})
        self.assertNotIn(bid, {o.id for o in f.w().obligations})
        old = f.w().items.holder(bid)
        self.assertIsNotNone(old)
        self.assertEqual(old.iterations, 2)
        self.assertIn(bid, {p.obligation.id for p in item._all_parts})
        f.sc.absorb({"notes/a.md": "later drift\n"})
        self.assertNotIn(bid, {p.obligation.id for p in f.item().parts}, "drift cannot resurrect replaced b")
        tightened = BLOCK.replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["notes/"]')
        slots = 'slots = ["claims", "unverified_assumptions", "deviations"]'
        amend(f, tightened.replace(slots, slots[:-1] + ', "findings"]'))
        self.assertEqual({p.share[2] for p in f.item().parts}, {frozenset({"o2"}), frozenset({"o3"})},
                         "a later R1 must still discover the retained parent's valid re-partition")
        self.assertNotIn(bid, {p.obligation.id for p in f.item().parts})

    def test_repartition_preserves_a_discharged_siblings_standing_and_drift(self):
        """§13.7/C27(a): replacing retained b keeps retained a, including §10.4's later drift."""
        f, aid, bid, _, _, _ = repartition_retained(discharged_sibling=True)
        item = f.item()
        self.assertEqual({p.share[2] for p in item.parts},
                         {frozenset({"o1"}), frozenset({"o2"}), frozenset({"o3"})})
        a = next(p for p in item.parts if p.obligation.id == aid)
        self.assertEqual((a.iterations, a.discharge(), a.route.route), (1, "OPEN", "re-dispatch"))
        self.assertNotIn(bid, {p.obligation.id for p in item.parts})
        f.sc.absorb({"records.md": "# Records drifted\n"})
        a = next(p for p in f.item().parts if p.obligation.id == aid)
        self.assertEqual((a.iterations, a.discharge(), a.moved), (1, "OPEN", True))
        self.assertIn(aid, {o.id for o in f.w().obligations})

    def test_item_requires_both_children_and_the_item_level_review(self):
        """§13.7: completing one child or both without the joint review cannot discharge the item."""
        f, aid, _, _, _, whole_decision = repartition_retained()
        self.assertEqual(len(f.item().parts), 2)
        self.assertNotIn(aid, {p.obligation.id for p in f.item().parts},
                         "a was undischarged at invalidation; b's re-partition cannot restore it")
        self.assertEqual(f.item().discharge(), "OPEN")
        first, second = f.item().parts
        second_id = second.obligation.id
        f.work_part(first, {"notes/a.md": "first child done\n"})
        self.assertEqual([p.discharge() for p in f.item().parts], ["DISCHARGED", "OPEN"])
        self.assertEqual(f.item().discharge(), "OPEN")
        second = next(p for p in f.item().parts if p.obligation.id == second_id)
        f.work_part(second, {"notes/b.md": "second child done\n"})
        self.assertEqual([p.discharge() for p in f.item().parts], ["DISCHARGED", "DISCHARGED"])
        self.assertEqual((f.item().discharge(), f.route()), ("OPEN", "COORDINATE:budget-spent"))
        self.assertIn(whole_decision.id, {o.id for o in f.w().obligations},
                      "o1 still needs the whole-item decision; b's re-partition covers only o2 and o3")
        replacement = f.partition(whole_decision, [(["o1", "o2", "o3"], ["notes.a", "notes.b"])])
        remaining = next(p for p in f.item().parts if p.share[0] == replacement["id"])
        self.assertEqual(f.item().discharge(), "OPEN", "the new whole split's share is also required")
        f.work_part(remaining, {})  # a reviewed empty transformation still claims its share (§10.4)
        self.assertEqual([p.discharge() for p in f.item().parts], ["DISCHARGED"] * 3)
        self.assertEqual((f.item().discharge(), f.route()), ("OPEN", "item-level-review"))
        f.item_level("PASS")
        self.assertEqual(f.item().discharge(), "DISCHARGED")
        f.sc.absorb({"notes/a.md": "first child drifted\n"})
        first = next(p for p in f.item().parts if p.share[2] == frozenset({"o2"}))
        self.assertEqual(first.discharge(), "OPEN")
        self.assertEqual(f.item().discharge(), "OPEN")



class RetentionKeepsWhatStaysValid(unittest.TestCase):
    """C27 (a), SD-175, §13.7 (same-family re-check of revision 77, B1-B2): a part is kept while its partition is
    still a valid answer to what it answered (a whole split, or a re-partition of a kept part), and retained only
    when an R1 tightening invalidates that answer and it was discharged just before."""

    TIGHT = 'write_scope = ["records.md", "notes/a.md", "notes/b.md"]'

    def test_a_still_valid_nested_split_is_kept_and_its_parts_named_once(self):
        """B1: every split stays valid; an item-level objection names the part it names, as before L5."""

        from .test_gate_lift_l5g_c27 import amend
        from .test_partition import BLOCK, PartFlow

        def part_with(f, obls):
            return next(p for p in f.item().parts if p.share[2] == frozenset(obls))

        f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        f.work_part(part_with(f, ["o1"]), {"records.md": "# r done\n"})
        f.spend(part_with(f, ["o2", "o3"]).obligation, "notes/a.md")
        f.partition(f.budget_decision(part_with(f, ["o2", "o3"])), [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
        f.work_part(part_with(f, ["o2"]), {"notes/a.md": "a done\n"})
        f.work_part(part_with(f, ["o3"]), {"notes/b.md": "b done\n"})
        amend(f, BLOCK.replace('write_scope = ["records.md", "notes/"]', self.TIGHT))
        self.assertEqual(f.item()._retained_parts, (), "every split is still valid: kept, not retained")
        for obls, files in ((["o1"], {"records.md": "# r redo\n"}), (["o2"], {"notes/a.md": "a redo\n"}),
                            (["o3"], {"notes/b.md": "b redo\n"})):
            f.work_part(part_with(f, obls), files)
        item = f.item()
        ids = [p.obligation.id for p in item._all_parts]
        self.assertEqual(len(ids), len(set(ids)))
        review = f.item_level("NO_PASS", findings=[{"part": 1, "units": ["notes.b"]}])
        item = f.item()
        named = [sorted(p.share[2]) for p in item._all_parts if p.obligation.id in item._named_parts(review["id"])]
        self.assertEqual(named, [["o3"]])
        self.assertEqual(part_with(f, ["o3"]).discharge(), "OPEN")

    def test_a_re_partition_valid_only_as_a_whole_split_keeps_its_discharged_part(self):
        """B2: the whole split's single part re-partitioned; the R1 invalidates the whole split, and the
        re-partition, though lint-valid as a whole split, answers no decision of the whole item."""

        from .test_gate_lift_l5g_c27 import amend
        from .test_partition import BLOCK, PartFlow

        f = PartFlow()
        f.spend(f.item().obligation)
        d = f.budget_decision(f.item())
        f.partition(d, [(["o1", "o2", "o3"], ["records.md", "notes/"])])
        (whole_part,) = f.item().parts
        f.spend(whole_part.obligation, "records.md")
        (whole_part,) = f.item().parts
        f.partition(f.budget_decision(whole_part), [(["o1"], ["records"]), (["o2"], ["notes.a"]),
                                                    (["o3"], ["notes.b"])])
        f.work_part(next(p for p in f.item().parts if p.share[2] == frozenset({"o1"})), {"records.md": "# done\n"})
        amend(f, BLOCK.replace('write_scope = ["records.md", "notes/"]', self.TIGHT))
        item = f.item()
        self.assertEqual([sorted(p.share[2]) for p in item._retained_parts], [["o1"]])
        self.assertEqual([sorted(p.share[2]) for p in item.parts], [["o1"]])
        self.assertEqual([o.id for o in item.route.decisions if o.target.get("condition") == "budget-spent"], [d.id])


    def test_children_reached_through_a_retained_root_are_not_retained(self):
        """The second discovery pass (same-family check of revision 78, N1): a retained root's re-partition, its
        children done, then redone OPEN after a slot tightening; a third R1 invalidates that re-partition. Its
        children were undischarged just before it, so none is retained (C27 (a)); the roots remain."""

        from .test_gate_lift_l5g_c27 import amend, partitioned
        from .test_partition import BLOCK

        scope = 'write_scope = ["records.md", "notes/"]'
        slots = 'slots = ["claims", "unverified_assumptions", "deviations"]'

        def block(new_scope, extra_slot=False):
            b = BLOCK.replace(scope, f"write_scope = {new_scope}")
            return b.replace(slots, slots[:-1] + ', "findings"]') if extra_slot else b

        def part_with(f, obls):
            (found,) = [p for p in f.item().parts if p.share[2] == frozenset(obls)]
            return found

        files = {"o1": "records.md", "o2": "notes/a.md", "o3": "notes/b.md"}
        f, _ = partitioned()
        f.work_part(part_with(f, ["o1"]), {"records.md": "a1\n"})
        f.work_part(part_with(f, ["o2", "o3"]), {"notes/a.md": "x\n", "notes/b.md": "y\n"})
        amend(f, block('["notes/"]'))  # R1#1: the whole split is invalid; both parts retained
        f.attempt(part_with(f, ["o2", "o3"]).obligation, "notes/a.md")
        f.partition(f.budget_decision(part_with(f, ["o2", "o3"])), [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
        for o in ("o2", "o3", "o1"):
            f.work_part(part_with(f, [o]), {files[o]: f"{o} done\n"})
        amend(f, block('["notes/"]', extra_slot=True))  # R1#2: every split stays valid
        for o in ("o2", "o3", "o1"):
            f.work_part(part_with(f, [o]), {files[o]: f"{o} redone\n"})
        self.assertEqual({sorted(p.share[2])[0]: p.discharge() for p in f.item().parts},
                         {"o1": "OPEN", "o2": "OPEN", "o3": "OPEN"}, "the redone parts are not yet discharged")
        amend(f, block('["notes/a.md"]', extra_slot=True))  # R1#3: the re-partition of o2/o3 is invalid
        item = f.item()
        self.assertEqual(sorted(sorted(p.share[2]) for p in item._retained_parts), [["o1"], ["o2", "o3"]])
        self.assertEqual(sorted(sorted(p.share[2]) for p in item.parts), [["o1"], ["o2", "o3"]])


if __name__ == "__main__":
    unittest.main()
