"""7b-ii slice 2 real owner: request, trial, qualified append and Git publication."""
from unittest import TestCase
from ssds.derivation import State, Support
from ssds.admission.engine import integration_codes
from ._unit_cutover_fixture import NativeUnit, fixture
from .test_phase_g_7a_schema import LEGACY, NATIVE


class Integration(TestCase):
    def test_t11_t13_t16_late_release_same_pending_carrier(self):
        with fixture() as f:
            old=f.acceptance('s1',legacy=True)
            f.proposal(); f.prepare(); f.review()
            task=f.task.envelope['task_id']
            for code,action in (('ENACTMENT_MISSING',lambda:f.cutover()),
                                ('ENACTMENT_CUTOVER',lambda:f.acceptance('s2',frame=f.frame())),
                                ('ENACTMENT_RELEASE',lambda:f.release('p'))):
                # Before approval absent acceptance/release contributes no second token.
                if code=='ENACTMENT_CUTOVER':
                    expected={'ENACTMENT_CUTOVER','ENACTMENT_RELEASE'}
                else:
                    expected={code}
                admission=f.composed()
                held=f.head(); ref=f.ref()
                got=admission.admit(f.integrating_request())
                self.assertEqual((got.decision,set(got.reasons)),('REJECT',expected),got)
                self.assertIsNone(f.last().entry['admission']['integrates'])
                self.assertEqual((f.head(),f.ref(),f.state().view.structure.subj('u')),(held,ref,'s1'))
                self.assertEqual(f.w().items.of(f.o.id).pending.task,task)
                self.assertIn('enactment',f.due().unmet)
                action()
            self.assertEqual(f.one().conditions,(True,)*6)
            self.assertTrue(f.due().due,f.due())
            j=f.one().acceptance
            k=f.publish_change()
            d=f.derive(); s=d.s
            self.assertEqual((s.view.structure.subj('u'),s.mode_spec('s1'),s.mode_spec('s2')),('s2',LEGACY,NATIVE))
            self.assertEqual((s.tenure('s1'),s.tenure('s2')),(k,k))
            self.assertNotIn('p',s.h.modes(k))
            self.assertEqual(d.acceptances('s1'),[])
            self.assertTrue(d.binds_tenure(j,'s2',k))
            self.assertEqual(d.acceptances('s2'),[j])
            fresh=f.acceptance('s1',legacy=True)
            self.assertEqual(f.derive().acceptances('s1'),[fresh['id']])
            self.assertNotEqual(old['id'],fresh['id'])
            self.assertEqual(State(s.h,k-1).view.structure.subj('u'),'s1')

    def test_t6_t7_t9_independent_conditions_and_same_carrier_relief(self):
        for missing in (1,2,3):
            with self.subTest(condition=missing),fixture() as f:
                if missing != 1:
                    f.proposal()
                f.prepare(files={'pkg/sub/u.py':'u = 2\n'} if missing==2 else None)
                f.cutover(); f.release('p')
                if missing != 3:
                    f.acceptance('s2',frame=f.frame())
                f.review()
                self.assertEqual(f.one().missing,(missing,))
                got=f.composed().admit(f.integrating_request())
                self.assertEqual(set(got.reasons),{'ENACTMENT_CUTOVER'},got)
                self.assertIsNotNone(f.w().items.of(f.o.id).pending)
                if missing==1:
                    f.proposal()
                elif missing==2:
                    a,b=f.one().endpoints
                    f.equivalence(target={'unit':'p','from':a,'to':b,'class':'MIGRATION'})
                else:
                    f.acceptance('s2',frame=f.frame())
                self.assertEqual(f.one().missing,())
                f.publish_change()

    def test_t16_all_waits_skip_trial_and_dispatch_submission(self):
        from unittest.mock import patch
        from ssds.dispatcher.serve import ServePass, PassReport
        with fixture() as f:
            f.proposal(); f.prepare(); f.review()
            for expect,action in (({'ENACTMENT_MISSING'},lambda:f.cutover()),
                                  ({'ENACTMENT_CUTOVER','ENACTMENT_RELEASE'},lambda:f.acceptance('s2',frame=f.frame())),
                                  ({'ENACTMENT_RELEASE'},lambda:f.release('p'))):
                n=f.last().position
                with patch('ssds.dispatcher.requests.integration_trial',side_effect=AssertionError('trial on wait')):
                    for _ in range(3):
                        self.assertEqual(f.due().unmet,('enactment',))
                loop=ServePass(f.home,'demo',f.admission.chain,f.trees,lambda:None,
                               lambda req:self.fail('submission on wait'),lambda task:f.task)
                if not loop.journal.entries():
                    loop.journal.intent(f.task.envelope['task_id'],f.o.id,n,f.last().digest)
                    loop.journal.issued(f.task.envelope['task_id'],f.task.binding(f.integrating_request()))
                    loop.journal.handed(f.task.envelope['task_id'])
                for _ in range(2):
                    report=PassReport();loop._submit(f.w(),report)
                    self.assertIsNone(report.submitted)
                self.assertEqual(f.last().position,n)
                self.assertEqual(integration_codes(f.cand,f.derive(),f.task.binding(f.integrating_request())),expect)
                action()
            f.publish_change()

    def test_t10_two_roots_one_acceptance_atomic_release(self):
        initial=NativeUnit.INITIAL+'''\n[[unit]]
id="z"
part_of="s1"
subject=false
scope=[{file="pkg/a.py"}]
'''
        moved=NativeUnit.MOVED.replace('scope = [{ file = "pkg/a.py" }]','scope = [{ file = "pkg/left.py" }]').replace(
            'scope = [{ file = "theory.md" }, { prefix = "pkg/sub/" }]','scope = [{ file = "theory.md" }, { prefix = "pkg/sub/" }, {file="pkg/a.py"}]')+'''\n[[unit]]
id="z"
part_of="s2"
subject=false
scope=[{file="pkg/a.py"}]
'''
        class TwoRoots(NativeUnit):
            INITIAL=initial
            MOVED=moved
            EXTRA_FILES={**NativeUnit.EXTRA_FILES,'pkg/left.py':'left = 1\n'}
        with fixture(TwoRoots) as f:
            f.proposal();f.prepare();f.cutover();f.cutover(f.cutover_record(unit='z'))
            j=f.acceptance('s2',frame=f.frame());f.review();f.release('p')
            self.assertEqual([q.acceptance for q in f.query()],[j['id'],j['id']])
            got=f.composed().admit(f.integrating_request())
            self.assertEqual(set(got.reasons),{'ENACTMENT_RELEASE'})
            self.assertEqual([f.state().view.structure.subj(u) for u in ('p','z')],['s1','s1'])
            f.release('z');k=f.publish_change()
            self.assertEqual([f.state().view.structure.subj(u) for u in ('p','z')],['s2','s2'])
            self.assertTrue(f.derive().binds_tenure(j['id'],'s2',k))

    def test_t13_subject_demotion_has_no_part_acceptance_tenure_or_mode(self):
        moved=NativeUnit.INITIAL.replace('id = "s1"\n    kind = "D3"',
            'id = "s1"\n    part_of = "s2"\n    subject = false').replace('scope = [{ file = "theory.md" }]',
            'scope = [{ file = "theory.md" }, { prefix = "pkg/" }]')
        class Demotion(NativeUnit):
            MOVED=moved
        with fixture(Demotion) as f:
            f.acceptance('s1',legacy=True);f.proposal();f.prepare();f.cutover(f.cutover_record(unit='s1'))
            f.release('s1');f.acceptance('s2',frame=f.frame());f.review()
            self.assertEqual(f.one().missing,())
            k=f.publish_change();s=f.state()
            self.assertIsNone(s.tenure('s1'))
            self.assertEqual(f.derive().acceptances('s1'),[])
            self.assertNotIn('s1',s.h.modes(k))
            self.assertEqual(s.tenure('s2'),k)

    def test_t17_failed_release_never_trials_native_membership(self):
        from unittest.mock import patch
        from ._fixtures import record
        from ._scenario import content
        from .test_admission_requests import finding
        with fixture() as f:
            f.proposal();f.prepare();f.cutover();f.acceptance('s2',frame=f.frame());f.review()
            frame=f.frame()
            verdict=f.bind(record('EQUIVALENCE',target={'unit':'s2','from':f.state().cur('s2'),
                           'to':frame.view.rev('s2'),'class':'REPRESENTATION'},outcome='EQUIVALENT',
                           frame={'transformation':f.x},basis=[content('s2',frame.view.rev('s2'))]),f.task)
            note=f.bind(finding(units=('s1',),note='independent held note'),f.task)
            req=f.integrating_request();req['records']=[verdict,note];req['binding']=f.task.binding(req)
            a=f.composed();trial=a.trial;seen=[]
            def observe(*args,**kwargs):
                d=trial(*args,**kwargs);seen.append(d.s.view.structure.subj('u'));return d
            with patch.object(a,'trial',observe):
                got=a.admit(req)
            self.assertTrue(seen)
            self.assertEqual(set(seen),{'s1'})
            self.assertIn('ENACTMENT_RELEASE',got.reasons)
            self.assertNotIn(verdict['id'],got.admitted)
            self.assertIn(note['id'],got.admitted)
            self.assertEqual(f.state().view.structure.subj('u'),'s1')

    def test_t18_clean_rebase_uses_final_y_and_original_enactment(self):
        from ssds.admission.engine import integration_frame
        with fixture() as f:
            f.qualify();f.review();own=f.saved_carrier();j=f.one().acceptance
            f.prepare_candidate('concurrent',{'design.md':'# Design\n\nDisjoint head.\n'})
            f.review();f.publish_change();f.restore_carrier(own)
            final=integration_frame(f.cand,f.derive())
            self.assertEqual(final.x.rebases,f.x)
            self.assertEqual(f.one().missing,())
            k=f.publish_change(integrates=final.x.id)
            self.assertTrue(f.derive().binds_tenure(j,'s2',k))

    def test_t18_destination_content_drift_stales_acceptance_without_retargeting(self):
        # Change an otherwise legal source's declaration/scope after approval;
        # identity cannot be retargeted even if u's exact bytes are unchanged.
        with fixture() as f:
            f.qualify();f.review();own=f.saved_carrier()
            f.prepare_candidate('concurrent',{'theory.md':'v\n'})
            f.review();f.publish_change();f.restore_carrier(own)
            # Content-only destination movement does not change the signed geometry.
            # Its old prospective acceptance is stale instead of REF_TARGET.
            self.assertEqual(f.one().record is not None,True)
            self.assertEqual(f.one().codes,{'ENACTMENT_CUTOVER'})

    def test_t18_source_tenure_drift_preserves_earlier_l4_end(self):
        with fixture() as f:
            f.qualify();f.review()
            f.transition('s1',{'mode':'LEGACY','protocol':'other'},f.release('s1'))
            self.assertFalse(f.frame().exists)
            f.transition('s1',LEGACY,f.release('s1'))
            self.assertTrue(f.frame().exists)
            self.assertEqual(f.one().codes,{'REF_TARGET'})
            a=f.composed();ref=f.ref()
            got=a.admit(f.integrating_request())
            self.assertEqual(set(got.reasons),{'REF_TARGET','OBLIGATION_PREDICATE_UNMET'})
            self.assertIsNone(f.last().entry['admission']['integrates'])
            self.assertEqual(f.w().items.of(f.o.id).candidate_end[0],'3a no frame (ill-formed)')
            self.assertIsNone(f.w().items.of(f.o.id).pending)
            self.assertEqual(f.ref(),ref)
            self.assertEqual(f.state().view.structure.subj('p'),'s1')

    def test_t23_d4_migrate_retains_normal_contract_floors(self):
        from .test_lint import item_block
        class D4(NativeUnit):
            INITIAL=NativeUnit.INITIAL.replace('kind = "D3"','kind = "D4"')
            MOVED=NativeUnit.MOVED.replace('kind = "D3"','kind = "D4"')
            BLOCK=item_block(kind='MIGRATE',write_scope=NativeUnit.AUTHOR_SCOPE,affected='["s2"]',
                             scientific='NOT_APPLIES',o1_verifier='"REVIEW"',dependencies='{}',
                             slots='["claims","unverified_assumptions","deviations","o1_content"]')
            def extra_policy(self):
                return super().extra_policy().replace('[domains.D3]','[domains.D4]')
        with fixture(D4) as f:
            f.qualify();f.review()
            self.assertTrue(f.w().conformance(f.result['id']).clean)
            self.assertEqual(f.one().minimum,'PARTIAL')
            k=f.publish_change()
            self.assertEqual(f.state().tenure('s2'),k)
            self.assertEqual(f.state().view.structure.subj('u'),'s2')

    def test_t17_first_request_cannot_supply_its_own_held_carrier(self):
        # The actual records-only append is the same derivation boundary as a
        # one-request pretrial: its producing result exists only after held n.
        with fixture() as f:
            f.prepare()
            current=f.derive()
            position=current.s.position_of(f.result['id'])
            held=Support(State(current.s.h,position-1))
            self.assertNotIn(f.x,held.s.submissions)
            self.assertIn(f.x,current.s.submissions)
            codes=integration_codes(f.cand,current,f.task.binding(f.integrating_request()),
                                    one_request=True,held=held)
            self.assertEqual(codes,{'ENACTMENT_MISSING'})
            self.assertEqual(f.state().view.structure.subj('p'),'s1')
