"""Slice 1; SD-228/229/230, detailing R2/R3/R8, T1-T5/T15/T26-T28."""
from unittest import TestCase
from ssds.ledger.read import record_violations, with_id
from ssds.derivation.unit_cutover import records
from ._unit_cutover_fixture import fixture
from .test_phase_g_7a_schema import NATIVE
from ._scenario import on_record


class NativeRecords(TestCase):
    def test_t1_closed_shape_and_quiescence(self):
        with fixture() as f:
            f.prepare()
            good = f.cutover_record()
            self.assertEqual(record_violations(good), [])
            for fields in ({k:v for k,v in good['fields'].items() if k != 'quiescence'},
                           {**good['fields'], 'subject':'s1'}, {**good['fields'], 'release':'wrong'},
                           {**good['fields'], 'quiescence':[{'run':{'kind':'TASK','locator':'x'},'disposition':'PINNED'}]*2},
                           {**good['fields'], 'quiescence':[{'run':{'kind':'task','locator':'x'},'disposition':'PINNED'}]}):
                with self.subTest(fields=fields):
                    f.assert_refused('SCHEMA_RECORD', with_id({**good,'fields':fields}))
            runs=[{'run':{'kind':k,'locator':' $(inert)/../same '},'disposition':'PINNED'} for k in ('TASK','BRANCH','WORKPLAN')]
            k=f.cutover(f.cutover_record(quiescence=runs))
            self.assertEqual(f.state().view.structure.subj('p'),'s1')
            fact,=records(f.state(),f.task.envelope['task_id'])
            self.assertEqual((fact.position,fact.record['fields']['quiescence']),(k,runs))
            f.assert_refused('ENACTMENT_FRAME',f.cutover_record(quiescence=[]))

    def test_t2_t15_exact_modes_and_order(self):
        with fixture() as f:
            f.prepare()
            for fields, code in (({'to':{'mode':'NATIVE','ruleset':'ssds-rules/3'}},'AUTH_VERSION'),
                                 ({'from':{'mode':'LEGACY','protocol':'other'}},'REF_TARGET'),
                                 ({'from':{'mode':'UNCLASSIFIED'}},'REF_MODE'),
                                 ({'from':NATIVE},'SCHEMA_RECORD')):
                with self.subTest(fields=fields):
                    f.assert_refused(code,f.cutover_record(**fields))

    def test_t3_t4_pending_frame_and_designated_holder(self):
        from ssds.ledger.read import human_key_id
        with fixture() as f:
            f.prepare()
            f.assert_refused('ENACTMENT_FRAME',f.cutover_record(declaration='ADMITTED'))
            f.assert_refused('ENACTMENT_FRAME',f.cutover_record(declaration={'transformation':'sha256:'+'f'*64}))
            f.assert_refused('AUTH_ACTOR',f.cutover_record(actor=human_key_id(f.public_b)),private=f.private_b)
            self.assertEqual(f.frame().structure.subj('u'),'s2')
            f.cutover()

    def test_t5_inspectable_composite_and_integration_premises(self):
        from ssds.admission.engine import integration_codes
        with fixture() as f:
            frame=f.prepare()
            self.assertTrue(frame.exists,frame.structural.findings)
            self.assertEqual(frame.structural.mode_moves[0]['p'].members,('p','u'))
            f.cutover(); f.review()
            self.assertEqual(integration_codes(f.cand,f.derive(),f.task.binding(f.integrating_request())),{'ENACTMENT_CUTOVER','ENACTMENT_RELEASE'})
            got=f.composed().admit(f.integrating_request())
            self.assertEqual(got.decision,'REJECT')
            self.assertEqual(f.state().view.structure.subj('u'),'s1')

    def test_t28_optional_release_is_not_a_prerequisite(self):
        with fixture() as f:
            f.prepare()
            wrong=f.release('u')
            f.assert_refused('ENACTMENT_RELEASE',f.cutover_record(basis=[on_record(wrong,mode='identity')]))
            f.cutover()
            self.assertEqual(f.state().view.structure.subj('p'),'s1')
