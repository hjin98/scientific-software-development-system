"""7b-ii slice 3 T2/T23-T25: shared readers, inert journals and unchanged F1 composition."""
from dataclasses import replace
from unittest import TestCase
from ssds.admission.request import EntryInvalid,BoundaryRefused,shadow_boundary,observe_only
from ssds.admission.engine import Admission
from ssds.derivation import State,Support,Workflow
from ssds.derivation.frames import frame_state
from ssds.derivation.history import History
from ssds.derivation.publication import Undecidable
from ._unit_cutover_fixture import NativeUnit,fixture
from ._fixtures import sshsig,record,chain_of
from .test_phase_g_7a_activation import SYSTEMS
from .test_gate_lift_l8i_modes import scenario,NESTED,NESTED_FILES
from .test_phase_g_7a_schema import LEGACY,NATIVE


class Compatibility(TestCase):
    def test_t2_t25_old_systems_refuse_native_unit_form_before_lookup(self):
        for system in SYSTEMS[:3]:
            class Old(NativeUnit):
                SYSTEM=system
                MODES={**NativeUnit.MODES,'plan.work':{'mode':'NATIVE','ruleset':system},
                       's2':{'mode':'NATIVE','ruleset':system}}
            with self.subTest(system=system),fixture(Old) as f:
                f.x='sha256:'+'f'*64
                f.assert_refused('SCHEMA_UNSUPPORTED',f.cutover_record())
            sc=scenario(NESTED,NESTED_FILES,{'s1':LEGACY},system=system)
            old=sc.derive().s.h
            sc.lifecycle(record('MODE_TRANSITION',target=None,fields={'unit':'p','from':LEGACY,'to':NATIVE,'quiescence':[]}))
            for checkpoint in (None,old.checkpoint(0)):
                h=History(chain_of('demo',sc.entries,sc.objects),sc.trees.__getitem__,checkpoint)
                self.assertEqual(h.mode(0,'s1'),LEGACY)
                with self.assertRaisesRegex(Undecidable,'unsupported'):
                    State(h)

    def test_t24_defaults_f1_observe_only_and_request_smuggling(self):
        with fixture() as f:
            f.prepare();r=f.cutover_record();sig=sshsig(f.private,f.admission.lifecycle_message(r))
            default=Admission(f.home,'demo',f.trees)
            self.assertIsNone(default.publisher)
            self.assertFalse(default.lifecycle_kinds)
            with self.assertRaisesRegex(EntryInvalid,'not admitted through this path'):
                default.admit_lifecycle(r,sig,f.head())
            guarded=replace(f.admission,entry_policy=shadow_boundary)
            with self.assertRaises(BoundaryRefused):
                guarded.admit_lifecycle(r,sig,f.head())
            observing=observe_only(f.home.root,'demo',f.trees,f.product,f.graph,shadow_boundary,f.admission.parents)
            self.assertIsNone(observing.publisher)
            self.assertFalse(observing.lifecycle_kinds)
            got=f.by_human(r)
            self.assertNotIn(r['id'],got.admitted)
            self.assertEqual(f.state().view.structure.subj('p'),'s1')
            self.assertEqual(f.state().mode_spec('s2'),NATIVE)
            self.assertFalse(f.state().of_kind('MODE_TRANSITION'))

    def test_t23_two_journals_and_absence_do_not_change_frame_derivation(self):
        from ssds.dispatcher.journal import Journal
        from .test_phase_g_7bii_consumers import consumer
        with fixture(consumer('D2')) as f:
            f.prepare_assessed(False)
            def value():
                s=f.state();w=Workflow(Support(frame_state(s.h,s.n,f.x,s)))
                return (w.s.runs.rid('s2'),tuple(w.s.records),tuple((o.id,o.kind,w.readiness(o).state,w.discharge(o)) for o in w.obligations))
            expected=value()
            a=Journal(f.home,'demo');a.intent(f.task.envelope['task_id'],f.o.id,f.last().position,f.last().digest)
            self.assertEqual(value(),expected)
            b=Journal(f.home,'other-fixture-journal');b.intent('unrelated','not-an-owner',0,'sha256:'+'f'*64)
            self.assertEqual(value(),expected)
