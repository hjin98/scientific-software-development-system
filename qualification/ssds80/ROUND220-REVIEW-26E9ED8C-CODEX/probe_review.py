"""Reviewer input probes of unchanged production owners; no production patches."""
import stat
import unittest
from tests.ssds import test_phase_g_judged_content_moved as ends
from tests.ssds import test_phase_g_7bi_plan_cutover as plans
from tests.ssds import _plan_cutover_fixture as pf
from tests.ssds import _fixtures as fixture
from ssds.derivation.writescope import cutover_authorized


class ExecutablePlan(pf.PlanCut):
    def candidate(self, files):
        self.branches += 1
        fixture.git(self.product, 'checkout', '-q', '-b', f'review-mode-{self.branches}')
        for path, text in files.items():
            (self.product / path).write_text(text)
        target = self.product / pf.PLAN_FILE
        target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        candidate = fixture.commit(self.product, 'review: Git entry mode only')
        fixture.git(self.product, 'checkout', '-q', '-')
        return candidate


class ReviewProbe(ends.Ends, unittest.TestCase):
    def test_end9_retains_iteration_count_until_next_result(self):
        with ends.signed(ends.NATIVE) as f:
            self.carrier(f, {'pkg/a.py': 'a = 2\n'}, cutover=False)
            _, before = self.reading(f)
            count = before.iterations
            self.assertEqual(count, 1)
            k = self.manifest_change(f, 'concurrent', *ends.carve('EVIDENCE_RECORD'))
            _, after = self.reading(f)
            self.assertEqual(after.candidate_end, (ends.END9, k, None))
            self.assertEqual(after.iterations, count)
            f.prepare(files={'pkg/sub/u.py': 'u = 3\n'})
            _, next_item = self.reading(f)
            self.assertEqual(next_item.iterations, count + 1)
            self.assertIsNone(next_item.candidate_end)

    def test_git_entry_mode_is_not_excused_by_plan_cutover(self):
        with pf.plan_fixture(ExecutablePlan) as f:
            frame = plans.ready(f, {})
            self.assertTrue(frame.exists)
            self.assertEqual(f.one().conditions, (True,) * 6)
            self.assertIn('plan.work.objective', frame.write_set)
            self.assertNotIn('plan.work.objective', cutover_authorized(frame))
            plans.refused(self, f)


if __name__ == '__main__':
    unittest.main()
