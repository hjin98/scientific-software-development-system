"""7b-ii T23: native destination tasks exist before the unit decision; ordinary gates stay owed."""
from unittest import TestCase, expectedFailure
from ssds.derivation import State, Support, Workflow
from ssds.derivation.frames import Frame, Transformation, frame_state
from ssds.ledger.read import transformation_id
from ._unit_cutover_fixture import NativeUnit, fixture
from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
from .test_gate_lift_l3c import REF
from .test_phase_g_7bi_consumers import gate_record, admit_gate
from ._fixtures import record
from ._scenario import on_record


def consumer(domain, gates=False):
    class NativeConsumer(NativeUnit):
        INITIAL=NativeUnit.INITIAL.replace('kind = "D3"',f'kind = "{domain}"')
        MOVED=NativeUnit.MOVED.replace('kind = "D3"',f'kind = "{domain}"')
        BLOCK=NativeUnit.BLOCK.replace('authority = "D3"',f'authority = "{domain}"').replace(
            '"o1_content"]','"o1_content","revision_assessments"]').replace('kind = "AUTHOR"',
            'kind = "AUTHOR"\ngates=["ordinary"]' if gates else 'kind = "AUTHOR"')
        FOLLOWUPS=()
        frame_workflow=Cutover4DispatchFixture.frame_workflow
        dispatch=Cutover4DispatchFixture.dispatch

        def extra_policy(self):
            text=super().extra_policy().replace('[domains.D3]',f'[domains.{domain}]')
            return text.replace('\n\n[legacy_owners]', f'\ngates={repr(["ordinary"] if gates else [])}\ngate_holders=["{self.human()}"]\n\n[legacy_owners]')

        def prepare_assessed(self, complete=True):
            manifest=(self.product/'.ssds/manifest.toml').read_text()
            files={'.ssds/manifest.toml':manifest.replace(self.INITIAL,self.MOVED)}
            candidate=self.candidate(files)
            s=self.state()
            x=Transformation(transformation_id(self.head(),candidate),self.head(),candidate)
            proposal=Frame(s.h,s.n,x,'prospective-inspection')
            rev=proposal.view.rev('s2')
            slots={**AUTHOR_SLOTS,'revision_assessments':[{'subject':'s2','rev':rev,'assessment':REF}] if complete else {'none':'NONE_MADE'}}
            self.prepare_candidate('item',files,slots)
            return rev

        def revising_result(self,issued):
            rev=self.frame().view.rev('s2')
            return self.bind(record('TASK_RESULT',target={'task':issued.envelope['task_id']},outcome='COMPLETE',
                                   frame={'transformation':self.x},fields={'slots':{
                                       'claims':[{'claim':REF}],'findings':{'none':'NONE_FOUND'},
                                       'revision_assessments':[{'subject':'s2','rev':rev,'assessment':REF}]}}),issued)
    return NativeConsumer


def assessed(f,complete=False):
    f.proposal();f.prepare_assessed(complete)
    before=f.frame_workflow();run=before.s.runs.rid('s2')
    if complete:
        r=f.result
        f.assertEqual(before.s.runs.named(r['id'],'s2'),run)
    else:
        task,issued,text=f.dispatch()
        f.assertIn(b's2',text)
        r=f.revising_result(issued)
        got=f.admit(f.signed(issued,[r]))
        f.assertIn(r['id'],got.admitted,got)
    f.cutover();f.release('p')
    j=f.acceptance('s2',frame=f.frame(),basis=[on_record(r['id'],mode='standing')]);f.review()
    return r,j,run


class Consumers(TestCase):
    def test_t23_d1_d2_real_tasks_and_carrier_assessment_run(self):
        for domain in ('D1','D2'):
            for complete in (False,True):
                with self.subTest(domain=domain,complete=complete),fixture(consumer(domain)) as f:
                    r,j,run=assessed(f,complete)
                    self.assertEqual(run,('s2','enactment:'+f.task.envelope['task_id']))
                    self.assertEqual(f.one().missing,())
                    k=f.publish_change()
                    d=f.derive()
                    self.assertEqual(d.s.runs.rid('s2'),run)
                    self.assertEqual(d.s.runs.named(r['id'],'s2'),run)
                    self.assertTrue(d.binds_tenure(j['id'],'s2',k))
                    self.assertEqual(d.acceptances('s2'),[j['id']])

    def test_t23_gate_refusal_premise_is_ordinary_and_pinned(self):
        for domain in ('D1','D2'):
            with self.subTest(domain=domain),fixture(consumer(domain,True)) as f:
                r,j,run=assessed(f)
                gate=gate_record(f,r)
                got=admit_gate(f,gate)
                # 7b-0 slice 1 (G18): the gate stop is per record, not request-wide (merge reconciliation, plan revision 213).
                self.assertEqual((got.decision,got.reasons),('REJECT',()))
                self.assertEqual(dict(got.refused).get(gate['id']),('SCHEMA_UNSUPPORTED',))
                self.assertNotIn(gate['id'],got.admitted)
                self.assertIn('gates',f.due().unmet)
                got=f.composed().admit(f.integrating_request())
                self.assertEqual(got.decision,'REJECT')
                self.assertEqual(f.state().view.structure.subj('p'),'s1')

    @expectedFailure
    def test_t23_d1_positive_gate_sd257_disclosed(self):
        with fixture(consumer('D1',True)) as f:
            r,_,_=assessed(f)
            gate=gate_record(f,r);got=admit_gate(f,gate)
            self.assertIn(gate['id'],got.admitted,'SD-257: decision/producer pending')
            f.publish_change()

    @expectedFailure
    def test_t23_d2_positive_gate_sd257_disclosed(self):
        with fixture(consumer('D2',True)) as f:
            r,_,_=assessed(f)
            gate=gate_record(f,r);got=admit_gate(f,gate)
            self.assertIn(gate['id'],got.admitted,'SD-257: decision/producer pending')
            f.publish_change()
