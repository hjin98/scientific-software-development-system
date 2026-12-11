"""7b-ii T23: signed schema-2 native gates; the structural carrier's other gates remain blocking."""
from unittest import TestCase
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

    def positive(self, domain, *, wait_control=False):
        """Intended full T23 route under A19 (SD-297): native U passes its gate; the carrier item's gate on LEGACY
        s1 is derived and decided through the real producer (effect 2); the manifest owes no item gate (effect 3).
        The wait control omits the LEGACY work gate, which still blocks."""
        from ._gate_consumers import (schema_two, acceptance_task, checkpoint, replay, carrier_gate_wait,
                                      legacy_work_gate, lint_clean)
        from ._a18_fixture import Investigation
        from ssds.derivation import P, T
        with fixture(schema_two(lint_clean(consumer(domain, True)), 's2')) as f:
            self.assertTrue(f.w().issuable('plan.work.item'))
            f.proposal(); f.prepare_assessed(False); f.cutover(); f.release('p')
            _, issued, text = f.dispatch()
            self.assertIn(b's2', text)
            r = f.revising_result(issued)
            self.assertIn(r['id'], f.admit(f.signed(issued, [r])).admitted)
            run = f.frame_workflow().s.runs.rid('s2')
            Investigation.reading(f, Investigation.request_reading(f))
            gate = f.admitted(f.decide())
            self.assertEqual(f.gate(), (T, 'DISCHARGED'))
            acceptance_task(f, 's2', frame=f.x)
            j = f.acceptance('s2', frame=f.frame(), basis=[on_record(r['id'], mode='standing')])
            acceptance_task(f, 's2', frame=f.x, expected=False)
            f.review()
            self.assertEqual(f.one().missing, ())
            if wait_control:
                carrier_gate_wait(f, ('s1',))
                return
            work = legacy_work_gate(f, 's1')
            self.assertEqual(f.due().unmet, ())
            saved = checkpoint(f)
            k = f.publish_change()
            d = f.derive()
            self.assertEqual((d.s.mode_spec('s2')['mode'], d.s.tenure('s2'), d.valid('s2')), ('NATIVE', k, T))
            self.assertEqual((d.s.view.structure.subj('p'), d.s.view.structure.subj('u')), ('s2', 's2'))
            self.assertEqual((d.s.runs.rid('s2'), d.s.runs.named(r['id'], 's2')), (run, run))
            self.assertTrue(d.binds_tenure(j['id'], 's2', k))
            self.assertEqual(d.eligible_gate_decisions('s2', 'ordinary'), [gate['id']])
            # The work approval is read by the item only: no acceptance was imported, so s1 is only provisional
            # (A21 term (1), SD-313), never T.
            self.assertEqual((d.s.mode('s1'), d.acceptances('s1'), d.valid('s1')), ('LEGACY', [], P))
            self.assertEqual(d.eligible_gate_decisions('s1', 'ordinary'), [work['id']])
            acceptance_task(f, 's2', expected=False)
            replay(f, ('s1', 's2'), (j['id'],), saved)

    def test_native_gate_passes_but_structural_carrier_gates_remain_closed(self):
        """The native U never waives the item's gate on the carrier's LEGACY subject (A19 effect 3 keeps it)."""
        for domain in ('D1', 'D2'):
            with self.subTest(domain=domain):
                self.positive(domain, wait_control=True)

    def test_t23_d1_positive_gate_with_legacy_work_gate(self):
        self.positive('D1')

    def test_t23_d2_positive_gate_with_legacy_work_gate(self):
        self.positive('D2')
