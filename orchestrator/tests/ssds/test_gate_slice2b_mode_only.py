"""A real mode-only item gate on recorded content, independent of unknown-authorship questions."""
from unittest import TestCase

from ssds.derivation import F, T
from ._gate_decisions import gated_recut
from ._recutover_fixture import fixture


class ModeOnly(TestCase):
    def test_b2_mode_only_cutover_retains_item_gate(self):
        class ModeOnlyItem(gated_recut('D1')):
            GATES = ()  # Ungated first item authors the LEGACY bytes; the follow-up alone declares the gate.

            def extra_policy(self):
                return super().extra_policy().replace('gates = ["ordinary"]', 'gates = []')

        with fixture(ModeOnlyItem) as f:
            f.assessed_carrier('item', {'pkg/a.py': 'a = 2\n'})
            f.review()
            f.publish_change()
            s = f.state()
            self.assertEqual(s.mode('s1'), 'LEGACY')
            self.assertNotIn('UNKNOWN', s.h.authors('s1', s.cur('s1'), s.n))
            # Now cut over exactly those authored bytes: only governance changes, not the subject revision.
            f.assessed_carrier('again', {'pkg/a.py': 'a = 2\n'})
            f.cutover(f.cutover_record())
            frame = f.frame()
            self.assertNotIn('s1', frame.changed)
            self.assertIn('s1', frame.write_set)
            self.assertEqual(f.gate(), (F, 'OPEN'))
            f.gate_then_accept()
            self.assertEqual(f.gate(), (T, 'DISCHARGED'))
            f.review()
            f.publish_change()
