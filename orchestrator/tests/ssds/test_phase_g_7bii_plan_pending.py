"""F2, decided by SD-260 (batch 14 S-41, T43): a unit entering a NATIVE plan changes that plan's membership and is
refused for every carrier; a native plan grows only through its principal's ordinary changes (R118)."""
from unittest import TestCase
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

    def test_t43_plan_entry_is_refused_by_sd260(self):
        """T43 (S-41): the ordinary refusal. The unit record is refused (no longer pending), the shared S-39 predicate
        excuses no unit of either plan, and the integration is refused with the scope codes; p stays in s1, both
        plans' modes and the product ref are unchanged, and nothing integrates."""
        from ssds.derivation.writescope import cutover_authorized
        with fixture(NativePlan) as f:
            f.prepare()
            frame=f.frame()
            self.assertEqual(set(frame.write_set),{'p','s1','s2','u','ssds.manifest'})
            self.assertEqual(cutover_authorized(frame),frozenset())
            with self.assertRaisesRegex(EntryInvalid,'ENACTMENT_FRAME'):
                f.cutover()
            self.assertEqual(integration_codes(f.cand,f.derive(),f.task.binding(f.integrating_request())),
                             {'AUTH_WRITE_SCOPE','CONFORMANCE_FAILED','ENACTMENT_MISSING','OBLIGATION_PREDICATE_UNMET'})
            prior=(f.state().mode_spec('s1'),f.state().mode_spec('s2'),f.state().tenure('s2'))
            a=f.composed();ref=f.ref()
            got=a.admit(f.integrating_request())
            self.assertEqual(got.decision,'REJECT')
            # S-41's probe set: the scope codes, the missing unit decision and the trial's claimed-discharge refusal
            refusal={'AUTH_WRITE_SCOPE','CONFORMANCE_FAILED','ENACTMENT_MISSING','OBLIGATION_PREDICATE_UNMET'}
            self.assertEqual(set(got.reasons),refusal,got)
            self.assertEqual((f.state().mode_spec('s1'),f.state().mode_spec('s2'),f.state().tenure('s2')),prior)
            self.assertEqual(f.ref(),ref)
            self.assertIsNone(f.last().entry['admission']['integrates'])
            self.assertEqual(f.state().view.structure.subj('p'),'s1')
