"""F-S24c: derivation reads a submitted transformation's producing context from its one owner (R41).

A result bound to an item obligation through a stored envelope need not author ``binding.item_key`` or
``binding.write_scope``: Admission derives both (R41, ``test_gate_lift_l4e_r41``), and a result built by the
Dispatcher's issued binding authors neither. Derivation used to read the record's own values, so such a result had
no work key and no write scope there: a judgment's ``W`` lost same-work content and its authors (the consequence
of F-S24b), an item's retained subjects and the briefing's earlier item-level reviews lost its work. Each reader now
reads ``ssds.derivation.context``, the owner Admission reads. Oracles transcribe R41 and the accepted L7e
``STALE_RETAINED`` case; no model execution.
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.admission.checks import producing_context
from ssds.derivation.briefing import Briefing
from ssds.derivation.context import derived_context
from ssds.derivation.items import ItemObligation
from ssds.ledger.read import with_id

from . import test_gate_lift_l7e as l7e
from ._fixtures import record
from .test_gate_lift_l3c import PlanLedger
from .test_gate_lift_l4e_r41 import fixture_key


class DerivedReaders(PlanLedger):
    """A real item obligation's admitted result that authors neither value (R41 bullet 1)."""

    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.issued_item = self.issue_for(self.item_obligation())

    def admitted(self, authored: dict | None = None) -> tuple[dict, str]:
        result, x = self.submission(self.issued_item)
        if authored:
            result = with_id({**result, "binding": {**result["binding"], **authored}})
        decision = self.admit(self.signed(self.issued_item, [result]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        return result, x

    def test_judgment_reads_the_derived_context(self) -> None:
        result, x = self.admitted()
        self.assertFalse({"item_key", "write_scope"} & set(result["binding"]), "the probe's premise")
        d = self.derive()
        self.assertEqual(d.j._context(x), (("records.md",), fixture_key()))
        context, codes = producing_context(d.s, result)
        self.assertEqual((context[1:], codes), (d.j._context(x), ()), "Admission and derivation read one owner")

    def test_equal_authored_values_derive_the_same_context(self) -> None:
        result, x = self.admitted({"item_key": fixture_key(), "write_scope": ["records.md"]})
        self.assertEqual(self.derive().j._context(x), (("records.md",), fixture_key()))
        self.assertEqual(derived_context(self.derive().s, result), (("records.md",), fixture_key()))

    def test_w_keeps_to_the_derived_scope(self) -> None:
        """§5.10 (b): ``W`` holds the changed units inside the target's scope. A change outside the contract's
        ``records.md`` (here ``src``, admitted: conformance owns the write-scope check) is not judged; with no scope
        read, ``W`` would be every changed unit (same-family check of dccbb149, N1)."""

        result, x = self.submission(self.issued_item, files={"records.md": "# Records\nDocumented.\n",
                                                             "src/io.py": "# changed\n"})
        decision = self.admit(self.signed(self.issued_item, [result]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertEqual(sorted(u for u, _ in self.derive().j._transformation_work(x, None)[0]), ["records"])

    def test_policy_units_of_an_unadmitted_review_read_the_derived_scope(self) -> None:
        """§5.10 (e)'s fallback for a work judgment not yet admitted: the transformation's scope, derived (N1)."""

        _, x = self.admitted()
        review = record("REVIEW", target={"transformation": x}, outcome="PASS", frame={"transformation": x}, basis=[])
        self.assertEqual(self.derive().j._policy_units(review), ["records", "records.md"])

    def test_the_briefing_keys_a_result_by_its_derived_key(self) -> None:
        result, _ = self.admitted()
        self.assertEqual(Briefing(self.w()).work_results(), {fixture_key(): [result["id"]]})

    def test_a_result_naming_another_candidate_has_no_context(self) -> None:
        result, x = self.admitted()
        named = {**result, "target": {"task": result["target"]["task"], "transformation": x}}
        # F-S24c / SD-247: naming another candidate derives neither scope nor key (not an empty task share).
        self.assertEqual(derived_context(self.derive().s, named), (None, None))


class UnkeyedStaleRetained(l7e.StaleRetained):
    """The accepted L7e ``STALE_RETAINED`` case with results that author no work key, as the Dispatcher's issued
    binding builds them. ``X2``'s judged work at the head still includes ``X1``'s ``records`` (§5.10 (b), §13.4):
    the work key is derived, so its review, fixed at ``X2``'s base, does not support the integration."""

    def keyed(self, result: dict) -> dict:
        self.assertNotIn("item_key", result["binding"])
        return result

    def test_retained_subjects_follow_the_derived_key(self) -> None:
        """§10.4: a result carrying the item's work key is the item's work, whatever obligation it was bound to.
        With the obligation identities taken away, only the derived key can find ``X1``'s integration."""

        self.integrated()
        with mock.patch.object(ItemObligation, "_work_obligations", new=property(lambda self: frozenset())):
            item = self.workflow().items.of(self.o.id)
            self.assertIn("records", item.retained_subjects)


if __name__ == "__main__":
    unittest.main()
