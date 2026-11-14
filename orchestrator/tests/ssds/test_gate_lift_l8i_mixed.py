"""Signed mixed-mode AUTHOR: native duty and exact legacy reliance after publication."""

from __future__ import annotations

from ssds.derivation import F, T, Support, Workflow
from ssds.derivation.frames import frame_state

from . import test_gate_lift_l8i_integration as carrier
from .test_gate_lift_l8i_modes import subject


class MixedModeCarrier(carrier.SignedCarrier):
    FOLLOWUPS = ()
    INITIAL = carrier.NESTED + subject("legacy.changed", '{ file = "compat/changed.md" }') + subject(
        "legacy.held", '{ file = "compat/held.md" }')
    EXTRA_FILES = {**carrier.SignedCarrier.EXTRA_FILES, "compat/changed.md": "# Before\n",
                   "compat/held.md": "# Stable\n"}
    MODES = {**carrier.SignedCarrier.MODES, "legacy.changed": carrier.LEGACY, "legacy.held": carrier.LEGACY}
    BLOCK = carrier.SignedCarrier.BLOCK.replace('"s1","design"', '"s1","design","legacy.changed","legacy.held"')

    def test_native_duty_and_exact_legacy_reliance_after_signed_integration(self) -> None:
        kept = self.acceptance("legacy.held", legacy=True)
        old = self.acceptance("legacy.changed", legacy=True)
        head = self.derive()
        self.assertEqual(head.valid("legacy.changed"), T)
        self.assertEqual(head.valid("legacy.held"), T)

        frame, _ = self.prepare_candidate("item", {"pkg/a.py": "a = 2\n", "compat/changed.md": "# After\n"})
        self.assertIn("s1", frame.write_set)
        self.assertIn("legacy.changed", frame.write_set)
        self.assertNotIn("legacy.held", frame.write_set)
        held = self.derive().s
        candidate = Workflow(Support(frame_state(held.h, held.n, self.x, held)))
        self.assertEqual(candidate.s.mode_spec("s1"), carrier.NATIVE)
        self.assertEqual(candidate.s.mode_spec("legacy.changed"), carrier.LEGACY)
        self.assertEqual(candidate.d.acceptances("legacy.held"), [kept["id"]])
        self.assertEqual(candidate.d.acceptances("legacy.changed"), [])
        subjects = {o.target["subject"] for o in candidate.obligations if o.kind == "ACCEPT"}
        self.assertIn("s1", subjects)
        self.assertFalse(subjects & {"legacy.changed", "legacy.held"})

        self.review()
        self.publish_change()
        state = self.derive()
        self.assertEqual(state.acceptances("legacy.held"), [kept["id"]])
        self.assertEqual(state.valid("legacy.held"), T)
        self.assertIn(old["id"], state.s.records)
        self.assertEqual(state.acceptances("legacy.changed"), [])
        self.assertEqual(state.valid("legacy.changed"), F)
        new = self.acceptance("legacy.changed", legacy=True)
        self.assertNotEqual(new["target"]["rev"], old["target"]["rev"])
        final = self.derive()
        self.assertEqual(final.acceptances("legacy.changed"), [new["id"]])
        self.assertEqual(final.valid("legacy.changed"), T)
