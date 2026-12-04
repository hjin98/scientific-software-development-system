"""A18-3/4: actual fenced cutovers, both domains and settlement decisions."""
from unittest import TestCase
from ssds.derivation import F, T, Workflow, derive
from ._a18_fixture import Investigation
from ._scenario import on_record


class Recovery(TestCase):
    def test_a18_3_4_keep_fence_and_reapply_pending_third_exits(self):
        from .test_phase_g_7biv_fence import GateBound
        owner = GateBound('runTest')
        for domain in ('D1', 'D2'):
            for outcome in ('REJECT', 'ACCEPT'):
                with self.subTest(domain=domain, settlement=outcome), owner.fenced_gated(
                        domain, incarnation_after_wait=outcome == 'ACCEPT') as f:
                    s = f.workflow().s
                    run = s.runs.rid('s1')
                    self.assertEqual(f.workflow().d.valid('s1'), F)
                    self.assertTrue(s.settled(f.n))
                    got = f.incarnation().admit(f.decision_request(f.fence_attention(f.n), outcome))
                    self.assertEqual(got.refused, ())
                    self.assertEqual(f.workflow().d.valid('s1'), F, 'settlement supplies neither acceptance nor gate')
                    self.assertEqual(f.codes(f.decide()), ('OBLIGATION_GATE_COVERAGE',))
                    integrations = dict(f.state().h.integrations)
                    q = Investigation.request_reading(f)
                    Investigation.reading(f, q)
                    f.admitted(f.decide())
                    self.assertEqual(f.workflow().d.valid('s1'), F, 'the native acceptance remains owed')
                    f.acceptance('s1', basis=[on_record(f.revising['id'], mode='standing')])
                    w = f.workflow()
                    self.assertEqual((w.d.valid('s1'), f.gate(), w.s.tenure('s1'), w.s.runs.rid('s1')),
                                     (T, (T, 'DISCHARGED'), f.n, run))
                    self.assertEqual(dict(w.s.h.integrations), integrations, 'no reapplication or rollback')
                    cold = Workflow(derive(f.admission.chain(), f.trees, ancestry=f.graph, parents=f.admission.parents))
                    self.assertEqual((cold.d.valid('s1'), cold.s.runs.rid('s1')), (T, run))
