"""7b-i slice 2, Manual §19.5/§7.6: actual signed Admission and publication."""
from unittest import TestCase

from ssds.admission.engine import integration_codes
from ssds.derivation import Support
from .test_phase_g_7bi_conditions import fixture
from .test_phase_g_7a_schema import LEGACY, NATIVE


class Integration(TestCase):
    def test_t16_d4_migrate_retains_verifier_minimum(self):
        """R4/R5, §13.3/§19.5: D4 uses MIGRATE and retains the normal verifier minimum."""
        from ._cutover4_integration_fixture import integration_fixture, D4Cutover
        with integration_fixture(D4Cutover) as f:
            f.qualify(); f.equivalence(); f.review()
            self.assertTrue(f.w().conformance(f.result['id']).clean)
            k = f.publish_change()
            self.assertEqual((f.state().mode_spec('s1'), f.state().tenure('s1')), (NATIVE, k))

    def test_t29_plan_mode_only_cutover_integrates(self):
        """T29 (batch 14 S-39 P1; SD-260, SD-273): the empty-scope, unchanged-tree MIGRATE carrier naming plan.work
        integrates. W still lists the plan's units (§1.2's one set); the shared predicate excuses exactly them; the
        candidate is not ended and conformance is clean; NATIVE and tenure bind at the actual entry k (I8/R100).
        Replaces the disclosed ``expectedFailure`` and the plan-write refusal premise of SC-7BI-S23-PLAN-WRITE-1."""
        from ._cutover4_integration_fixture import integration_fixture, PlanCutover
        from ssds.derivation.writescope import cutover_authorized
        units = {'plan.work', 'plan.work.item', 'plan.work.objective'}
        with integration_fixture(PlanCutover) as f:
            f.prepare(); f.cutover(f.cutover_record(subject='plan.work'))
            frame = f.frame()
            self.assertEqual((set(frame.write_set), cutover_authorized(frame)), (units, units))
            j = f.acceptance('plan.work', frame=frame); f.review()
            self.assertEqual(f.one().conditions, (True,) * 6)
            self.assertIsNone(f.w().items.of(f.o.id).candidate_end)
            self.assertTrue(f.w().conformance(f.result['id']).clean)
            self.assertEqual(integration_codes(f.cand, Support(f.state()), f.task.binding(f.integrating_request())), set())
            self.assertTrue(f.due().due, f.due())
            k = f.publish_change()
            d = f.derive()
            # M3: a part has no mode of its own; each part's governing subject is plan.work, now NATIVE
            self.assertEqual({d.s.view.structure.subj(u) for u in units}, {'plan.work'})
            self.assertEqual(d.s.mode_spec('plan.work'), NATIVE)
            self.assertEqual((d.s.tenure('plan.work'), d.s.h.mode(k - 1, 'plan.work')), (k, LEGACY))
            self.assertTrue(d.binds_tenure(j['id'], 'plan.work', k))

    def test_t30_f_ce_candidate_conformance_and_due_read_the_one_predicate(self):
        """T30 (F-CE): at the record's own admission k0 the candidate is not ended ``5 out of scope`` (it was, before
        the repair, at k0), conformance's BOUNDARY reads the same predicate and is clean, and the Dispatcher's
        precheck reports the integration due once acceptance and review are in. Killed by the mutant that applies
        the exception at ``integration_codes`` only."""
        from ._cutover4_integration_fixture import integration_fixture, PlanCutover
        from ssds.derivation.writescope import outside_scope
        with integration_fixture(PlanCutover) as f:
            f.prepare()
            k0 = f.cutover(f.cutover_record(subject='plan.work'))
            self.assertEqual(f.last().position, k0)
            frame = f.frame()
            self.assertTrue(frame.write_set)
            self.assertEqual(outside_scope(frame, ()), [])
            self.assertIsNone(f.w().items.of(f.o.id).candidate_end)
            self.assertTrue(f.w().conformance(f.result['id']).clean)
            self.assertNotIn('conformance', f.due().unmet)
            f.acceptance('plan.work', frame=frame); f.review()
            self.assertIsNone(f.w().items.of(f.o.id).candidate_end)
            self.assertEqual(f.due().unmet, ())

    def test_mode_only_d3_needs_subject_write_scope(self):
        """§1.2/§13.2: unchanged bytes do not authorize an unnamed signature write."""
        from ._cutover4_integration_fixture import integration_fixture, Cutover4IntegrationFixture
        from .test_gate_lift_l8i_integration import author_block
        class EmptyScope(Cutover4IntegrationFixture):
            BLOCK = author_block('work', scope='[]').replace('affected = []', 'affected = ["s1"]')
            FOLLOWUPS = ()
        with integration_fixture(EmptyScope) as f:
            f.qualify(); f.review()
            prior = f.state().tenure('s1'); a = f.composed(); ref = f.ref()
            got = a.admit(f.integrating_request())
            self.assertEqual(got.decision, 'REJECT')
            self.assertIn('AUTH_WRITE_SCOPE', got.reasons)
            self.assertEqual((f.state().mode_spec('s1'), f.state().tenure('s1'), f.ref()), (LEGACY, prior, ref))

    def test_nested_plan_is_not_written_by_enclosing_d3_cutover(self):
        """§1.1/§1.6: a nested PLAN keeps its own mode; no plan-write exception is required."""
        from ._cutover4_integration_fixture import integration_fixture, Cutover4IntegrationFixture
        class NestedPlan(Cutover4IntegrationFixture):
            INITIAL = Cutover4IntegrationFixture.INITIAL + '''
    [[unit]]
    id = "inner.plan"
    kind = "PLAN"
    part_of = "s1"
    subject = true
    scope = [{ file = "pkg/plan.md" }]
'''
            EXTRA_FILES = {**Cutover4IntegrationFixture.EXTRA_FILES, 'pkg/plan.md': '# Inner plan\n\n## Objective\n\nLegacy work.\n'}
            MODES = {**Cutover4IntegrationFixture.MODES, 'inner.plan': LEGACY}
        with integration_fixture(NestedPlan) as f:
            f.qualify(); f.review()
            self.assertNotIn('inner.plan', f.frame().write_set)
            previous = (f.state().mode_spec('inner.plan'), f.state().tenure('inner.plan'))
            f.publish_change()
            self.assertEqual((f.state().mode_spec('inner.plan'), f.state().tenure('inner.plan')), previous)

    def test_t10_t19_empty_carrier_integrates_and_binds_at_actual_entry(self):
        """R9, §19.1/§7.6, I8/R100: mode/tenure bind at integrates, equal trees included."""
        with fixture() as f:
            f.qualify()
            f.review()
            self.assertEqual(integration_codes(f.cand, Support(f.state()), f.task.binding(f.integrating_request())), set())
            self.assertTrue(f.due().due)
            k = f.publish_change()
            d = f.derive()
            self.assertEqual(d.s.mode_spec('s1'), NATIVE)
            self.assertEqual(d.s.tenure('s1'), k)
            self.assertEqual(d.s.h.mode(k - 1, 's1'), LEGACY)
            witness = next(r for r in d.s.of_kind('ACCEPTANCE') if d.s.record(r)['target']['subject'] == 's1')
            self.assertTrue(d.binds_tenure(witness, 's1', k))

    def test_t17_condition_wait_is_idempotent_and_same_enactment_can_progress(self):
        """R8/B9-G11, §8.1: pure wait spends no iteration/budget and preserves the request decision."""
        with fixture() as f:
            f.prepare(); f.cutover(); f.acceptance('s1', frame=f.frame()); f.review()
            item = f.w().items.of(f.o.id)
            before = (item.pending.task, item.iterations, item.budget_spent, f.head())
            a = f.composed()
            ref = f.ref()
            req = f.integrating_request()
            got = a.admit(req)
            self.assertEqual((got.decision, set(got.reasons)), ('REJECT', {'ENACTMENT_CUTOVER'}))
            self.assertIsNone(f.last().entry['admission']['integrates'])
            again = a.admit(req)
            self.assertEqual((again.position, again.decision), (got.position, got.decision))
            item = f.w().items.of(f.o.id)
            self.assertEqual((item.pending.task, item.iterations, item.budget_spent, f.head()), before)
            self.assertEqual(f.ref(), ref)
            f.proposal()
            self.assertEqual(f.w().items.of(f.o.id).pending.task, before[0])
            k = f.publish_change()
            self.assertEqual(f.state().tenure('s1'), k)

    def test_t2_t8_each_missing_premise_reaches_actual_admission(self):
        """§19.5(1–3), SD-232: each isolated absent premise refuses at the held prefix."""
        for missing in (1, 2, 3):
            with self.subTest(condition=missing), fixture() as f:
                if missing != 1:
                    f.proposal()
                f.prepare(files={'pkg/a.py': 'a = 2\n'} if missing == 2 else None)
                f.cutover()
                if missing != 3:
                    f.acceptance('s1', frame=f.frame())
                f.review()
                self.assertEqual(f.one().missing, (missing,))
                previous = f.state().tenure('s1')
                a = f.composed(); ref = f.ref()
                # T27: request-local evidence is not in the held prefix. An
                # integrating task cannot authenticate a human's new judgment;
                # preserve that earlier refusal as well as the held-condition wait.
                from ._fixtures import record
                from ._scenario import content
                frame = f.frame()
                if missing == 1:
                    subject, scope, rev = f.state().subject_triple('s1')
                    local = record('RECONSTRUCTION_PROPOSAL', target={'subject': subject, 'scope_id': scope, 'rev': rev},
                                   actor=f.human(), outcome='PROPOSED', fields={'status': 'RECONSTRUCTED'})
                elif missing == 2:
                    local = record('EQUIVALENCE', target={'unit': 's1', 'from': f.one().endpoints[0],
                                   'to': f.one().endpoints[1], 'class': 'MIGRATION'}, actor=f.human(),
                                   outcome='EQUIVALENT', frame={'transformation': f.x})
                else:
                    local = record('ACCEPTANCE', target={'subject': 's1', 'scope_id': frame.view.scope_id('s1'),
                                   'rev': frame.view.rev('s1')}, actor=f.human(), outcome='PASS',
                                   frame={'transformation': f.x}, basis=[content('s1', frame.view.rev('s1'))])
                req = f.integrating_request(); req['records'] = [local]; req['binding'] = f.task.binding(req)
                co = a.admit(req)
                self.assertEqual(co.decision, 'REJECT')
                self.assertNotIn(local['id'], co.admitted)
                self.assertEqual(f.one().missing, (missing,))
                got = a.admit(f.integrating_request())
                self.assertEqual((got.decision, set(got.reasons)), ('REJECT', {'ENACTMENT_CUTOVER'}), got)
                self.assertEqual((f.state().mode_spec('s1'), f.state().tenure('s1'), f.ref()),
                                 (LEGACY, previous, ref))
                if missing == 1:
                    f.proposal()
                elif missing == 2:
                    f.equivalence()
                else:
                    f.acceptance('s1', frame=f.frame())
                self.assertEqual(f.one().missing, ())
                self.assertEqual(f.state().tenure('s1'), previous)
                f.publish_change()

    def test_t15_t19_ordinary_records_and_other_carrier_cannot_enact(self):
        """R7/R9, §19.5: records-only ACCEPT and unrelated integration do not carry a pending decision."""
        with fixture() as f:
            f.qualify()
            saved = f.saved_carrier()
            prior = f.state().tenure('s1')
            f.review()  # records-only ACCEPT at equal commit
            self.assertEqual(f.last().entry['admission']['decision'], 'ACCEPT')
            self.assertIsNone(f.last().entry['admission']['integrates'])
            self.assertEqual((f.state().mode_spec('s1'), f.state().tenure('s1')), (LEGACY, prior))
            f.prepare('concurrent', {'design.md': '# Design\n\nUnrelated accepted change.\n'})
            f.review(); f.publish_change()
            self.assertEqual((f.state().mode_spec('s1'), f.state().tenure('s1')), (LEGACY, prior))
            f.restore_carrier(saved)
            f.publish_change()
            self.assertEqual(f.state().mode_spec('s1'), NATIVE)

    def test_t7_t9_changed_rebased_carrier_binds_its_original_enactment(self):
        """R4/R5/R9, I5/I8: final Y endpoints, direct rebase, first binding and immutable prefix."""
        from ssds.admission.engine import integration_frame
        with fixture() as f:
            f.proposal(); f.prepare(files={'pkg/a.py': 'a = 2\n'}); f.cutover()
            f.equivalence(); j = f.acceptance('s1', frame=f.frame()); f.review()
            saved = f.saved_carrier()
            f.prepare('concurrent', {'design.md': '# Design\n\nReconciled head.\n'})
            f.review(); f.publish_change(); f.restore_carrier(saved)
            final = integration_frame(f.cand, Support(f.state()))
            self.assertEqual(final.x.rebases, f.x)
            self.assertEqual(f.one().missing, ())
            k = f.publish_change(integrates=final.x.id)
            d = f.derive()
            self.assertTrue(d.binds_tenure(j['id'], 's1', k))
            self.assertEqual(d.s.integrated[f.task.envelope['task_id']], k)
            self.assertEqual(d.acceptances('s1'), [j['id']])

    def test_t25_dispatcher_wait_has_no_trial_or_submission_churn(self):
        """R8/R11: every missing cutover condition is an enactment wait before integration_trial."""
        from unittest.mock import patch
        with fixture() as f:
            f.prepare(); f.cutover(); f.acceptance('s1', frame=f.frame()); f.review()
            n = f.last().position
            with patch('ssds.dispatcher.requests.integration_trial', side_effect=AssertionError('trial on wait')):
                for _ in range(3):
                    due = f.due()
                    self.assertFalse(due.due)
                    self.assertEqual(due.unmet, ('enactment',))
            from ssds.dispatcher.serve import ServePass, PassReport
            journal = ServePass(f.home, 'demo', f.admission.chain, f.trees,
                                lambda: f.admission.qualification(f.admission.chain()),
                                lambda req: self.fail('submission during cutover wait'),
                                lambda task: f.task).journal
            journal.intent(f.task.envelope['task_id'], f.o.id, n, f.last().digest)
            journal.issued(f.task.envelope['task_id'], f.task.binding(f.integrating_request()))
            journal.handed(f.task.envelope['task_id'])
            loop = ServePass(f.home, 'demo', f.admission.chain, f.trees, lambda: None,
                             lambda req: self.fail('submission during cutover wait'), lambda task: f.task)
            for _ in range(3):
                report = PassReport()
                loop._submit(f.w(), report)
                self.assertIsNone(report.submitted)
                self.assertEqual(report.not_due[0]['unmet'], ['enactment'])
            self.assertFalse(any(e['kind'] == 'SUBMITTED' for e in journal.entries()))
            self.assertEqual(f.last().position, n)
            self.assertEqual(f.state().mode_spec('s1'), LEGACY)

    def test_t28_freeze_at_integration_and_relief_on_same_carrier(self):
        """Repair 2/SD-165/I1: held BLOCKED/PROVISIONAL freezes wait; relief preserves pending X."""
        from .test_phase_g_7bi_freeze import establish, findings, SOURCE, DESTINATION
        from ._scenario import adjudication, attested
        for status in ('BLOCKED', 'PROVISIONAL', 'REVOKED'):
            with self.subTest(status=status), fixture() as f:
                f.qualify(); f.review()
                task = f.task.envelope['task_id']
                ch = establish(f, status, f.state().subject_triple('s1'))
                self.assertEqual(findings(f), SOURCE | DESTINATION)
                self.assertEqual(f.frame().no_frame, 'freeze')
                isolated = integration_codes(f.cand, Support(f.state()), f.task.binding(f.integrating_request()))
                self.assertEqual({code for code in isolated if code.startswith('FREEZE_')},
                                 {'FREEZE_SOURCE', 'FREEZE_DESTINATION'})
                a = f.composed(); ref = f.ref()
                got = a.admit(f.integrating_request())
                self.assertEqual(got.decision, 'REJECT')
                self.assertNotIn('ENACTMENT_CUTOVER', got.reasons)
                self.assertEqual(f.ref(), ref)
                self.assertEqual(f.state().mode_spec('s1'), LEGACY)
                if status == 'REVOKED':
                    self.assertIsNone(f.w().items.of(f.o.id).pending)
                    self.assertIn('OBLIGATION_PREDICATE_UNMET', got.reasons)
                else:
                    item = f.w().items.of(f.o.id)
                    self.assertEqual(item.pending.task, task)
                    rec = adjudication(ch['id'], 'DISMISSED', actor=f.human())
                    self.assertIn(rec['id'], f.by_human(*attested(rec)).admitted)
                    f.publish_change()

    def test_t21_two_subjects_are_atomic_in_one_entry(self):
        """R9/§7.6: one missing proof prevents every cutover; own witnesses bind together at k."""
        from ._cutover4_integration_fixture import integration_fixture, TwoSubjects
        with integration_fixture(TwoSubjects) as f:
            f.proposal(); f.proposal(subject='s2'); f.prepare(files={'pkg/a.py': 'a = 2\n'}); f.cutover()
            f.equivalence()
            f.cutover(f.cutover_record(subject='s2'))
            j1 = f.acceptance('s1', frame=f.frame()); f.review()
            a = f.composed(); ref = f.ref()
            got = a.admit(f.integrating_request())
            self.assertEqual(set(got.reasons), {'ENACTMENT_CUTOVER'})
            self.assertEqual(f.ref(), ref)
            self.assertEqual([f.state().mode_spec(s) for s in ('s1', 's2')], [LEGACY, LEGACY])
            j2 = f.acceptance('s2', frame=f.frame())
            saved = f.saved_carrier()
            f.prepare('concurrent', {'design.md': '# Design\n\nDisjoint head move.\n'})
            f.review(); f.publish_change(); f.restore_carrier(saved)
            from ssds.admission.engine import integration_frame
            from .test_phase_g_7bi_replay import history
            prior = history(f); cache = prior.checkpoint(prior.last)
            final = integration_frame(f.cand, Support(f.state()))
            self.assertEqual(final.x.rebases, f.x)
            k = f.publish_change(integrates=final.x.id)
            d = f.derive()
            for subject, j in (('s1', j1), ('s2', j2)):
                self.assertEqual(d.s.mode_spec(subject), NATIVE)
                self.assertEqual(d.s.tenure(subject), k)
                self.assertTrue(d.binds_tenure(j['id'], subject, k))
            for h in (history(f), history(f, cache)):
                from ssds.derivation import State
                replay = Support(State(h))
                for subject, j in (('s1', j1), ('s2', j2)):
                    self.assertEqual((replay.s.mode_spec(subject), replay.s.tenure(subject)), (NATIVE, k))
                    self.assertTrue(replay.binds_tenure(j['id'], subject, k))

    def test_t18_refused_mode_only_trial_keeps_held_currency_and_never_lost_report(self):
        """R8/§8.3 step 6: a refused effect cannot grant candidate-only currency; independent report survives."""
        from ._fixtures import record
        from ._scenario import content
        from .test_admission_requests import finding
        with fixture() as f:
            # Mode-only cutover plus an allowed unrelated write: inherits_modes
            # has no assignments, but the rejected trial must still be withheld.
            f.proposal(); f.prepare(files={'design.md': '# Design\n\nCandidate only.\n'}); f.cutover(); f.review()
            self.assertFalse(f.frame().mode_assignments)
            self.assertEqual(f.one().missing, (3,))
            j = f.bind(record('EQUIVALENCE', target={'unit': 'design', 'from': f.state().cur('design'),
                              'to': f.frame().view.rev('design'), 'class': 'REPRESENTATION'}, outcome='EQUIVALENT',
                              frame={'transformation': f.x},
                              basis=[content('design', f.frame().view.rev('design'))]), f.task)
            report = f.bind(finding(units=('s1',), note='independent held-state finding'), f.task)
            req = f.integrating_request()
            req['records'] = [j, report]
            req['binding'] = f.task.binding(req)
            a = f.composed(); ref = f.ref()
            from unittest.mock import patch
            trial = a.trial
            modes = []
            def observed_trial(*args, **kwargs):
                result = trial(*args, **kwargs)
                modes.append(dict(result.s.mode_spec('s1')))
                return result
            with patch.object(a, 'trial', observed_trial):
                got = a.admit(req)
            self.assertTrue(modes, 'actual authorized/trial path executed')
            self.assertTrue(all(mode == LEGACY for mode in modes))
            self.assertIn('ENACTMENT_CUTOVER', got.reasons)
            self.assertNotIn(j['id'], got.admitted)
            self.assertIn(report['id'], got.admitted)
            self.assertEqual(f.ref(), ref)
            self.assertEqual(f.state().mode_spec('s1'), LEGACY)

    def test_t11_t12_t13_carried_release_and_later_direct_approval(self):
        """R6/SD-194/195: actual promotion history controls cutover condition 4 at integration."""
        with fixture() as f:
            selected, _ = f.promoted_cutover()
            saved = f.saved_carrier()
            f.prepare_change('concurrent', 'scope = [{ prefix = "pkg/" }]',
                             'scope = [{ file = "pkg/a.py" }, { prefix = "pkg/sub/" }]')
            f.review(); f.publish_change(); f.restore_carrier(saved)
            f.review()
            self.assertEqual(f.one().missing, (4,))
            from ._fixtures import record
            local = record('LEGACY_RELEASE', target=None, actor=f.human(), fields={'scope': ['p']})
            req = f.integrating_request(); req['records'] = [local]; req['binding'] = f.task.binding(req)
            co = f.composed().admit(req)
            self.assertEqual(co.decision, 'REJECT')
            self.assertNotIn(local['id'], co.admitted)
            self.assertEqual(f.one().missing, (4,))
            a = f.composed(); ref = f.ref()
            got = a.admit(f.integrating_request())
            self.assertEqual(set(got.reasons), {'ENACTMENT_CUTOVER'}, got)
            self.assertEqual(f.ref(), ref)
            self.assertEqual(f.state().mode_spec('p'), LEGACY)
            f.release('p')
            self.assertEqual(f.one().missing, ())
            k = f.publish_change()
            self.assertEqual(f.state().tenure('p'), k)
            self.assertEqual(f.state().mode_spec('p'), NATIVE)

    def test_t11_only_carried_original_release_integrates(self):
        """R6/SD-194/195: the original source release survives real promotion and later cutover integration."""
        with fixture() as f:
            selected, _ = f.promoted_cutover(); f.review()
            self.assertEqual(f.one().releases, (selected,))
            self.assertEqual(len(f.state().of_kind('LEGACY_RELEASE')), 1)
            k = f.publish_change()
            self.assertEqual((f.state().mode_spec('p'), f.state().tenure('p')), (NATIVE, k))

    def test_t3_later_lower_counting_status_defeats_base_status(self):
        """§19.3/§19.5(1): integration reads the held minimum of standing statuses, not high base/candidate."""
        with fixture() as f:
            f.qualify(); f.review()
            f.proposal('OPAQUE')
            self.assertEqual(f.one().missing, (1,))
            got = f.composed().admit(f.integrating_request())
            self.assertEqual(set(got.reasons), {'ENACTMENT_CUTOVER'})
            self.assertIsNotNone(f.w().items.of(f.o.id).pending)
            self.assertEqual(f.state().mode_spec('s1'), LEGACY)

    def test_t5_wrong_direct_witnesses_never_replace_subject_migration(self):
        """SD-232(a,b)/R4: per-part, wrong direction/class/endpoints do not authorize the integration."""
        with fixture() as f:
            f.proposal(); f.prepare(files={'pkg/a.py': 'a = 2\n'}); f.cutover()
            f.acceptance('s1', frame=f.frame()); f.review()
            before, after = f.one().endpoints
            for target in ({'unit': 's1', 'from': after, 'to': before, 'class': 'MIGRATION'},
                           {'unit': 's1', 'from': before, 'to': after, 'class': 'REPRESENTATION'},
                           {'unit': 'p', 'from': f.frame().head_view.rev('p'),
                            'to': f.frame().view.rev('p'), 'class': 'MIGRATION'}):
                with self.subTest(target=target):
                    f.equivalence(target=target)
                    self.assertEqual(f.one().missing, (2,))
                    got = f.composed().admit(f.integrating_request())
                    self.assertEqual(set(got.reasons), {'ENACTMENT_CUTOVER'})
            f.equivalence()
            f.publish_change()

    def test_t7_unrelated_path_change_exempts_unchanged_subject_revision(self):
        """SD-232(d), item141/S-27(d)/W3: exemption is owned subject revision equality, not whole-tree equality."""
        with fixture() as f:
            f.proposal(); f.prepare(files={'design.md': '# Design\n\nOther allowed work.\n'}); f.cutover()
            f.acceptance('s1', frame=f.frame()); f.review()
            self.assertNotEqual(f.frame().base_tree, f.frame().candidate_tree)
            self.assertEqual(f.one().endpoints[0], f.one().endpoints[1])
            self.assertEqual(f.one().equivalences, ())
            f.publish_change()

    def test_t7_identical_own_unit_head_move_stays_ended(self):
        """S-16/R98, §11.5 K3: merged==head never exempts an already-at-head own-unit change."""
        from ssds.derivation.icommit import icommit_spec
        with fixture() as f:
            f.proposal(); f.prepare(files={'pkg/a.py': 'a = 2\n'}); f.cutover()
            f.equivalence(); f.acceptance('s1', frame=f.frame()); f.review()
            f.observe({'pkg/a.py': 'a = 2\n'})
            self.assertEqual(icommit_spec(f.frame().x, f.head(), f.trees, '.ssds/manifest.toml', 'demo').branch, 'empty')
            item = f.w().items.of(f.o.id)
            self.assertIsNone(item.pending)
            self.assertEqual(item.candidate_end[0], '3 own-unit move')
            a = f.composed(); ref = f.ref()
            got = a.admit(f.integrating_request())
            self.assertEqual(got.decision, 'REJECT')
            self.assertIn('OBLIGATION_PREDICATE_UNMET', got.reasons)
            self.assertEqual(f.ref(), ref)
            self.assertEqual(f.state().mode_spec('s1'), LEGACY)

    def test_t20_second_carrier_has_no_frame_after_first_cutover(self):
        """§7.4/§19.5, R2/R9: first integration makes the other signed source false; never a second tenure."""
        with fixture() as f:
            f.qualify(); f.review(); first = f.saved_carrier()
            f.prepare('concurrent', {'design.md': '# Design\n\nOther pending carrier.\n'}); f.cutover()
            f.acceptance('s1', frame=f.frame()); f.review(); second = f.saved_carrier()
            f.restore_carrier(first); k = f.publish_change()
            f.restore_carrier(second)
            self.assertFalse(f.frame().exists)
            self.assertEqual(f.frame().no_frame, 'ill-formed')
            got = f.composed().admit(f.integrating_request())
            self.assertEqual(got.decision, 'REJECT')
            self.assertEqual(f.state().tenure('s1'), k)
            self.assertEqual(f.state().mode_spec('s1'), NATIVE)

    def test_f_7bii_human_trial_1_human_request_never_trials_a_refused_subject_cutover(self):
        """F-7BII-HUMAN-TRIAL-1, the 7b-i analogue; R8 ("trace all callers"), §8.3 steps 3-6, §11.5 (3): a human-signed
        integrating request for another actor's pending subject-cutover carrier whose §19.5 conditions are unmet is
        refused AUTH_ENVELOPE by its ordinary owner; the unproved cutover never reaches Admission.trial (before the
        repair History raised Undecidable "unsupported cutover integration" out of admit). One REJECT entry,
        integrates null, the never-lost note kept, s1 stays LEGACY with its tenure, nothing is spent. Controls: the
        producing-bound request keeps its ENACTMENT_CUTOVER wait; a qualified cutover reaches the trial, is refused
        identically, then integrates."""
        from ssds.ledger.read import with_id
        from .test_admission_requests import finding
        cases = (('condition 1', lambda f: (f.prepare(), f.cutover(), f.acceptance('s1', frame=f.frame())), (1,)),
                 ('condition 3', lambda f: (f.proposal(), f.prepare(), f.cutover()), (3,)),
                 ('qualified', lambda f: f.qualify(), ()))
        for label, steps, missing in cases:
            with self.subTest(label), fixture() as f:
                steps(f); f.review()
                self.assertEqual(f.one().missing, missing)
                self.assertNotEqual(f.result['actor'], f.human(), 'another actor produced the carrier')
                a = f.composed()
                item = f.w().items.of(f.o.id)
                held = (item.pending.task, item.iterations, item.budget_spent, f.head(), f.ref(), f.state().tenure('s1'))
                entries = len(f.entries())
                note = with_id({**finding(units=('s1',), note='independent held note'), 'actor': f.human()})
                got, frames = f.observed_human_refusal([note], a)
                self.assertEqual((got.decision, got.reasons), ('REJECT', ('AUTH_ENVELOPE',)), label)
                self.assertTrue(frames, 'the real authorized/trial path executed')
                if missing:
                    self.assertNotIn(True, frames, 'an unproved subject cutover reached Admission.trial')
                else:
                    self.assertIn(True, frames, 'a qualified cutover is folded in the trial as before')
                self.assertIn(note['id'], got.admitted)
                self.assertEqual(len(f.entries()), entries + 1)
                self.assertIsNone(f.last().entry['admission']['integrates'])
                item = f.w().items.of(f.o.id)
                self.assertEqual((item.pending.task, item.iterations, item.budget_spent, f.head(), f.ref(),
                                  f.state().tenure('s1')), held)
                self.assertEqual(f.state().mode_spec('s1'), LEGACY)
                if missing:
                    own = a.admit(f.integrating_request())
                    self.assertEqual((own.decision, set(own.reasons)), ('REJECT', {'ENACTMENT_CUTOVER'}), label)
                    self.assertIsNone(f.last().entry['admission']['integrates'])
                    self.assertEqual(f.state().mode_spec('s1'), LEGACY)
                else:
                    k = f.publish_change()
                    self.assertEqual((f.state().mode_spec('s1'), f.state().tenure('s1')), (NATIVE, k))
