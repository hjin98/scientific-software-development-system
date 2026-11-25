"""Inherited SC-7BI-S23-PLAN-WRITE-1/F2: PLAN unit-entry decision pending, always refused."""
from unittest import TestCase,expectedFailure
from ssds.admission.request import EntryInvalid
from ssds.admission.engine import integration_codes
from ._unit_cutover_fixture import NativeUnit,fixture
from .test_lint import item_block
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS


class NativePlan(NativeUnit):
    INITIAL=NativeUnit.INITIAL.replace('kind = "D3"','kind = "PLAN"')
    MOVED=NativeUnit.MOVED.replace('kind = "D3"','kind = "PLAN"')
    FOLLOWUPS=()
    BLOCK=item_block(kind='MIGRATE',write_scope='["ssds.manifest"]',affected='["s2"]',
                     scientific='NOT_APPLIES',o1_verifier='"REVIEW"',secondary='[]',dependencies='{}',
                     slots='["claims","unverified_assumptions","deviations","o1_content"]')

    def extra_policy(self):
        return super().extra_policy().replace('[domains.D3]','[domains.plan]\nreconstruction_minimum="OPAQUE"')

    def prepare(self):
        self.item='plan.work.item'
        self.o=next(i.obligation for i in self.w().items.all if i.unit==self.item)
        self.task=self.issue_for(self.o)
        manifest=(self.product/'.ssds/manifest.toml').read_text()
        self.result,self.x=self.submission(self.task,{'.ssds/manifest.toml':manifest.replace(self.INITIAL,self.MOVED)},slots=AUTHOR_SLOTS)
        got=self.admit(self.signed(self.task,[self.result]))
        self.assertIn(self.result['id'],got.admitted,got)
        self.cand=self.result['target']['candidate']


class PlanPending(TestCase):
    def test_plan_refusal_premise_is_pinned_outside_expected_failure(self):
        with fixture(NativePlan) as f:
            f.prepare()
            frame=f.frame()
            self.assertTrue(frame.exists,frame.structural.findings)
            self.assertEqual(frame.structural.mode_moves[0]['p'].destination,'s2')
            self.assertEqual(f.w().items.of(f.o.id).candidate_end[0],'5 out of scope')
            with self.assertRaisesRegex(EntryInvalid,'ENACTMENT_FRAME'):
                f.cutover()
            codes=integration_codes(f.cand,f.derive(),f.task.binding(f.integrating_request()))
            self.assertIn('AUTH_WRITE_SCOPE',codes)
            self.assertIn('CONFORMANCE_FAILED',codes)
            self.assertEqual(f.state().view.structure.subj('p'),'s1')

    @expectedFailure
    def test_plan_entry_positive_decision_pending(self):
        with fixture(NativePlan) as f:
            f.prepare();f.cutover()
            f.acceptance('s2',frame=f.frame());f.release('p');f.review()
            f.publish_change()
            self.assertEqual(f.state().view.structure.subj('p'),'s2')
