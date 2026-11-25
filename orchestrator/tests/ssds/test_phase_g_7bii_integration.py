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
                # Assert at the trial boundary, before History's independent guard.
                self.assertIsNone(kwargs.get('frame', args[3] if len(args)>3 else None),
                                  'unproved native membership reached Admission.trial')
                d=trial(*args,**kwargs);seen.append(d.s.view.structure.subj('u'));return d
            with patch.object(a,'trial',observe):
                got=a.admit(req)
            self.assertTrue(seen)
            self.assertEqual(set(seen),{'s1'})
            self.assertIn('ENACTMENT_RELEASE',got.reasons)
            self.assertNotIn(verdict['id'],got.admitted)
            self.assertIn(note['id'],got.admitted)
            self.assertEqual(f.state().view.structure.subj('u'),'s1')

    def test_t16_exact_request_replay_keeps_original_wait(self):
        with fixture() as f:
            f.proposal(); f.prepare(); f.review()
            req = f.integrating_request()
            first = f.composed().admit(req)
            self.assertEqual((first.decision, set(first.reasons)), ('REJECT', {'ENACTMENT_MISSING'}))
            f.cutover(); f.acceptance('s2', frame=f.frame()); f.release('p')
            self.assertEqual(f.one().conditions, (True,) * 6)
            ref, n = f.ref(), f.last().position
            item = f.w().items.of(f.o.id)
            before = item.pending.task, item.iterations, item.budget_spent
            again = f.composed().admit(req)
            self.assertEqual((again.position, again.decision, again.reasons),
                             (first.position, first.decision, first.reasons))
            self.assertEqual((f.ref(), f.last().position), (ref, n))
            item = f.w().items.of(f.o.id)
            self.assertEqual((item.pending.task, item.iterations, item.budget_spent), before)
            self.assertEqual(f.state().view.structure.subj('u'), 's1')
            f.publish_change()
            self.assertEqual(f.state().view.structure.subj('u'), 's2')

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
        from ssds.derivation.mode_moves import _effect
        with fixture() as f:
            f.qualify();f.review()
            original=f.frame();tenure=f.state().tenure('s1')
            f.transition('s1',{'mode':'LEGACY','protocol':'other'},f.release('s1'))
            self.assertFalse(f.frame().exists)
            f.transition('s1',LEGACY,f.release('s1'))
            self.assertTrue(f.frame().exists)
            final=f.frame();move=final.structural.mode_moves[0]['p']
            self.assertEqual(move,original.structural.mode_moves[0]['p'])
            self.assertEqual(_effect(original,move),_effect(final,move))
            self.assertNotEqual(f.state().tenure('s1'),tenure)
            self.assertEqual(f.one().codes,{'REF_TARGET'})
            a=f.composed();ref=f.ref()
            before=f.w().items.of(f.o.id)
            budget=(before.iterations,before.budget_spent)
            got=a.admit(f.integrating_request())
            self.assertEqual(set(got.reasons),{'REF_TARGET','OBLIGATION_PREDICATE_UNMET'})
            self.assertIsNone(f.last().entry['admission']['integrates'])
            self.assertEqual(f.w().items.of(f.o.id).candidate_end[0],'3a no frame (ill-formed)')
            self.assertIsNone(f.w().items.of(f.o.id).pending)
            after=f.w().items.of(f.o.id)
            self.assertEqual((after.iterations,after.budget_spent),budget)
            self.assertEqual(f.ref(),ref)
            self.assertEqual(f.state().view.structure.subj('p'),'s1')

    def test_t18_move_identity_and_endpoint_effect_have_independent_drift_legs(self):
        from ssds.admission.engine import integration_frame
        from ssds.derivation.mode_moves import _effect
        from ssds.derivation.unit_cutover import integration_codes as native_codes
        part='\n[[unit]]\nid="w"\npart_of="p"\nsubject=false\nscope=[{file="pkg/sub/w.py"}]\n'
        class WithPart(NativeUnit):
            INITIAL=NativeUnit.INITIAL+part
            MOVED=NativeUnit.MOVED+part
            EXTRA_FILES={**NativeUnit.EXTRA_FILES,'pkg/sub/w.py':'w = 1\n'}
        for leg in ('members','endpoint'):
            with self.subTest(leg=leg),fixture(WithPart) as f:
                f.qualify();f.review();own=f.saved_carrier()
                original=f.frame();tenure=f.state().tenure('s1')
                manifest=(f.product/'.ssds/manifest.toml').read_text()
                changed=(manifest.replace(part,'') if leg=='members' else
                         manifest.replace('id = "s2"','id = "s2"\nrenamed_from = ["former.s2"]'))
                f.prepare_candidate('concurrent',{'.ssds/manifest.toml':changed})
                if leg=='endpoint':
                    f.acceptance('s2',frame=f.frame())
                f.review();f.publish_change();f.restore_carrier(own)
                head=f.derive();final=integration_frame(f.cand,head)
                self.assertTrue(final.exists)
                self.assertEqual(final.x.rebases,f.x)
                self.assertEqual(head.s.tenure('s1'),tenure)
                move=final.structural.mode_moves[0]['p']
                # Each leg leaves the other conjuncts true. Removing either
                # identity or endpoint equality must lose REF_TARGET here.
                self.assertEqual(move==original.structural.mode_moves[0]['p'],leg=='endpoint')
                self.assertEqual(_effect(original,move)==_effect(final,move),leg=='members')
                self.assertEqual(native_codes(head,final),{'REF_TARGET'})
                item=f.w().items.of(f.o.id)
                self.assertEqual(item.candidate_end[0],'3 own-unit move')
                self.assertIsNone(item.pending)
                before=(item.iterations,item.budget_spent,f.ref(),head.s.tenure('s2'))
                got=f.composed().admit(f.integrating_request())
                self.assertEqual((got.decision,set(got.reasons)),
                                 ('REJECT',{'REF_TARGET','STALE_RETAINED','OBLIGATION_PREDICATE_UNMET'}))
                item=f.w().items.of(f.o.id)
                self.assertEqual((item.iterations,item.budget_spent,f.ref(),f.state().tenure('s2')),before)
                self.assertEqual(item.candidate_end[0],'3 own-unit move')
                self.assertIsNone(item.pending)
                self.assertIsNone(f.last().entry['admission']['integrates'])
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

    def test_f_7bii_human_trial_1_human_request_never_trials_a_refused_entry(self):
        """F-7BII-HUMAN-TRIAL-1; R8 ("trace all callers, including human/principal paths"), §8.3 steps 3-6, §11.5 (3):
        a human-signed integrating request for another actor's pending native unit-entry carrier is refused
        AUTH_ENVELOPE by its ordinary owner at each native wait (no record, conditions 1-3, release); the unproved
        membership never reaches Admission.trial (before the repair the trial folded it and History raised
        Undecidable out of admit). One REJECT entry, integrates null; the never-lost note is kept; nothing moves, no
        iteration or budget is spent, X stays pending. Controls: the producing-bound request in the same state keeps
        its effect-dependent wait, and a qualified entry does reach the trial, is refused identically, then integrates."""
        from ssds.ledger.read import with_id
        from .test_admission_requests import finding
        waits = (('no record', lambda f: f.prepare(), {'ENACTMENT_MISSING'}),
                 ('conditions 1-3', lambda f: (f.prepare(), f.cutover()), {'ENACTMENT_CUTOVER', 'ENACTMENT_RELEASE'}),
                 ('release', lambda f: (f.proposal(), f.prepare(), f.cutover(), f.acceptance('s2', frame=f.frame())),
                  {'ENACTMENT_RELEASE'}),
                 ('qualified', lambda f: f.qualify(), set()))
        for label, steps, wait in waits:
            with self.subTest(label), fixture() as f:
                steps(f); f.review()
                self.assertNotEqual(f.result['actor'], f.human(), 'another actor produced the carrier')
                a = f.composed()
                item = f.w().items.of(f.o.id)
                held = (item.pending.task, item.iterations, item.budget_spent, f.head(), f.ref(), f.state().tenure('s2'))
                entries = len(f.entries())
                note = with_id({**finding(units=('s1',), note='independent held note'), 'actor': f.human()})
                got, frames = f.observed_human_refusal([note], a)
                self.assertEqual((got.decision, got.reasons), ('REJECT', ('AUTH_ENVELOPE',)), label)
                self.assertTrue(frames, 'the real authorized/trial path executed')
                if wait:
                    self.assertNotIn(True, frames, 'an unproved native entry reached Admission.trial')
                else:
                    self.assertIn(True, frames, 'a qualified entry is folded in the trial as before')
                self.assertIn(note['id'], got.admitted)
                self.assertEqual(len(f.entries()), entries + 1)
                self.assertIsNone(f.last().entry['admission']['integrates'])
                item = f.w().items.of(f.o.id)
                self.assertEqual((item.pending.task, item.iterations, item.budget_spent, f.head(), f.ref(),
                                  f.state().tenure('s2')), held)
                self.assertEqual(f.state().view.structure.subj('p'), 's1')
                if wait:
                    own = a.admit(f.integrating_request())
                    self.assertEqual((own.decision, set(own.reasons)), ('REJECT', wait), label)
                    self.assertIsNone(f.last().entry['admission']['integrates'])
                    self.assertEqual(f.state().view.structure.subj('p'), 's1')
                else:
                    k = f.publish_change()
                    self.assertEqual((f.state().view.structure.subj('p'), f.state().tenure('s2')), ('s2', k))
