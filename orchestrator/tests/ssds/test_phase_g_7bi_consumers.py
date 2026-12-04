"""7b-i signed gate consumers; SD-257/265 and accepted slice-2 detailing §8."""
from contextlib import contextmanager
from unittest import TestCase
from ssds.derivation import Support
from ssds.derivation.cutover import conditions
from ssds.ledger.read import with_id
from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from ._fixtures import record
from ._scenario import on_record
from .test_phase_g_7a_schema import LEGACY, NATIVE


@contextmanager
def native_fixture(domain, gates=False):
    class Signed(Cutover4DispatchFixture):
        DOMAIN = domain
        GATES = ('ordinary',) if gates else ()
        # §0.6 policy instance: no ordinary gates for integration-only control;
        # the separate positive-gate cells retain the inherited ordinary gate.
        def extra_policy(self):
            text = super().extra_policy() + 'reconstruction_minimum = "OPAQUE"\n'
            return text if gates else text.replace('gates = ["ordinary"]', 'gates = []')
    f = Signed('runTest')
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


def assessed(f):
    f.prepare_assessed()
    old = f.frame_workflow().s.runs.named(f.result['id'], 's1')
    f.cutover()
    task, issued, text = f.dispatch()
    r = f.revising_result(issued)
    got = f.admit(f.signed(issued, [r]))
    f.assertIn(r['id'], got.admitted)
    accepted = f.acceptance('s1', frame=f.frame(), basis=[on_record(r['id'], mode='standing')])
    f.review()
    return old, r, accepted


def gate_record(f, assessment=None, *, workflow=None, obligation=None):
    w = workflow or f.frame_workflow()
    if obligation is None:
        obligation, = w.of_kind('GATE')
    g = obligation
    from .test_admission_requests import stored
    from ssds.derivation import gate_preview
    # Slice 1 uses the same structured partial projection as the real prepare
    # producer. Rendered section prose is not a canonical stored object.
    # This supplies no positive Admission path or source-completeness claim.
    f.gate_objects = stored(gate_preview(w, g, {}))
    digest, = f.gate_objects
    return record('GATE_DECISION', target={**g.target, 'core': digest},
                  outcome='ACCEPT', actor=f.human(), frame={'transformation': f.x},
                  basis=[on_record(assessment['id'], mode='standing')] if assessment is not None else [],
                  fields={'adequacy': 'ADEQUATE', 'qualification': 'UNQUALIFIED'})


def admit_gate(f, gate):
    from ssds.admission.request import request_message
    from ._fixtures import sshsig
    req = f.request([gate], base_position=f.last().position, objects=f.gate_objects)
    req['binding'] = {'human': {'actor': f.human(), 'signature': sshsig(f.private, request_message(req))}}
    return f.admit(req)


@contextmanager
def two_subject_gate_fixture():
    from ._cutover4_integration_fixture import integration_fixture, TwoSubjects
    from ssds.derivation import Workflow
    class Gated(TwoSubjects):
        BLOCK = TwoSubjects.BLOCK.replace('kind = "AUTHOR"', 'kind = "AUTHOR"\ngates=["ordinary"]')
        def extra_policy(self):
            text = super().extra_policy()
            return text.replace('\n\n[legacy_owners]', f'\ngates=["ordinary"]\ngate_holders=["{self.human()}"]\n\n[legacy_owners]')
    with integration_fixture(Gated) as f:
        f.proposal(); f.proposal(subject='s2'); f.prepare(); f.cutover()
        f.cutover(f.cutover_record(subject='s2'))
        f.acceptance('s1', frame=f.frame()); f.acceptance('s2', frame=f.frame()); f.review()
        from ssds.derivation.frames import frame_state
        state = f.state()
        w = Workflow(Support(frame_state(state.h, state.n, f.x, state)))
        yield f, w


class Consumers(TestCase):
    def test_t16_d1_d2_real_dispatch_assessment_acceptance_and_integration(self):
        """R5/R11 as narrowed by SD-257: actual D1/D2 frame tasks, native run and first bound ACC at k."""
        for domain in ('D1', 'D2'):
            with self.subTest(domain=domain), native_fixture(domain) as f:
                old, r, j = assessed(f)
                held = Support(f.state())
                from ssds.admission.engine import integration_frame
                q, = conditions(held, integration_frame(f.cand, held))
                self.assertEqual(q.missing, ())
                run = f.frame_workflow().s.runs.rid('s1')
                self.assertNotEqual(old, run)
                k = f.publish_change()
                d = f.derive()
                self.assertEqual(d.s.mode_spec('s1'), NATIVE)
                self.assertEqual(d.s.runs.rid('s1'), run)
                self.assertEqual(d.s.runs.named(r['id'], 's1'), run)
                self.assertTrue(d.binds_tenure(j['id'], 's1', k))
                self.assertEqual(d.acceptances('s1'), [j['id']])

    def test_t16_gate_refusal_premise_and_wait(self):
        """SD-257/SC-7BI-BUILD-GATE-1: current producer refusal is explicit and ordinary gate remains owed."""
        for domain in ('D1', 'D2'):
            with self.subTest(domain=domain), native_fixture(domain, gates=True) as f:
                _, r, _ = assessed(f)
                gate = gate_record(f, r)
                admission = f.composed()
                prior = (f.state().tenure('s1'), f.ref())
                got = admit_gate(f, gate)
                self.assertEqual((got.decision, got.reasons), ('REJECT', ()))
                self.assertEqual(dict(got.refused).get(gate['id']), ('SCHEMA_UNSUPPORTED',))
                self.assertNotIn(gate['id'], got.admitted)
                self.assertIn('gates', f.due().unmet)
                refused = admission.admit(f.integrating_request())
                self.assertEqual(refused.decision, 'REJECT')
                self.assertIn('OBLIGATION_PREDICATE_UNMET', refused.reasons)
                self.assertEqual(f.state().mode_spec('s1'), LEGACY)
                self.assertEqual((f.state().tenure('s1'), f.ref()), prior)

    def test_t21_gate_refusal_premise_and_wait(self):
        """SD-257: pin the two-subject deferred cell's actual refusal outside expectedFailure."""
        with two_subject_gate_fixture() as (f, w):
            gates = w.of_kind('GATE')
            self.assertEqual(len(gates), 2)
            admission = f.composed()
            prior = ([f.state().tenure(s) for s in ('s1', 's2')], f.ref())
            for g in gates:
                gate = gate_record(f, workflow=w, obligation=g)
                got = admit_gate(f, gate)
                self.assertEqual((got.decision, got.reasons), ('REJECT', ()))
                self.assertEqual(dict(got.refused).get(gate['id']), ('SCHEMA_UNSUPPORTED',))
                self.assertNotIn(gate['id'], got.admitted)
            refused = admission.admit(f.integrating_request())
            self.assertEqual(refused.decision, 'REJECT')
            self.assertIn('OBLIGATION_PREDICATE_UNMET', refused.reasons)
            self.assertEqual([f.state().mode_spec(s) for s in ('s1', 's2')], [LEGACY, LEGACY])
            self.assertEqual(([f.state().tenure(s) for s in ('s1', 's2')], f.ref()), prior)

    def positive_cutover(self, domain):
        """Fresh in-run U, actual integration, task consumers and cold/warm replay for each domain."""
        from ._gate_decisions import gated_recut
        from ._recutover_fixture import fixture
        from ._gate_consumers import acceptance_task, checkpoint, replay
        from ssds.derivation import T, F
        with fixture(gated_recut(domain)) as f:
            # The first fully passed U is the old-run control, on the exact restored triple.
            f.changed_cutover('item', {'pkg/a.py': 'a = 2\n'})
            _, old_gate, old_acceptance = f.gate_then_accept()
            f.review(); f.publish_change()
            old_run = f.state().runs.rid('s1')
            f.rollback()
            early = f.assessed_carrier('again', {'pkg/a.py': 'a = 2\n'})
            f.cutover(f.cutover_record())
            self.assertNotEqual(f.frame_workflow().s.runs.rid('s1'), old_run)
            self.assertEqual(f.frame_workflow().d.eligible_gate_decisions('s1', 'ordinary'), [])
            self.assertEqual(f.gate(), (F, 'OPEN'))
            revising = f.covering_review()
            self.assertNotEqual(f.frame_workflow().s.runs.named(early['id'], 's1'),
                                f.frame_workflow().s.runs.rid('s1'))
            gate = f.admitted(f.decide())
            self.assertEqual(gate['target']['subject'], old_gate['target']['subject'])
            self.assertEqual(f.gate(), (T, 'DISCHARGED'))
            acceptance_task(f, 's1', frame=f.x)
            j = f.acceptance('s1', frame=f.frame(), basis=[on_record(revising['id'], mode='standing')])
            acceptance_task(f, 's1', frame=f.x, expected=False)
            f.review()
            saved = checkpoint(f)
            k = f.publish_change()
            d = f.derive()
            self.assertEqual((d.s.mode_spec('s1'), d.s.tenure('s1'), d.valid('s1')), (NATIVE, k, T))
            self.assertTrue(d.binds_tenure(j['id'], 's1', k))
            self.assertFalse(d.binds_tenure(old_acceptance['id'], 's1', k))
            self.assertEqual(d.eligible_gate_decisions('s1', 'ordinary'), [gate['id']])
            self.assertEqual(d.s.runs.named(revising['id'], 's1'), d.s.runs.rid('s1'))
            acceptance_task(f, 's1', expected=False)
            replay(f, ('s1',), (old_acceptance['id'], j['id']), saved)

    def test_t16_positive_gate_disclosed_unexecuted_sd257(self):
        self.positive_cutover('D2')

    def test_frame_request_keeps_admitted_judgments_at_held_workflow(self):
        """7a slice4 N1/review8230421 N1, §7.5: request context cannot change ADMITTED judgment context."""
        from ssds.admission.currency import Currency
        from ssds.admission.legality import Legality
        with native_fixture('D2') as f:
            f.prepare_assessed(); f.cutover()
            _, issued, _ = f.dispatch()
            r = f.revising_result(issued)
            request = f.signed(issued, [r])
            head = Support(f.state())
            legality = Legality(head, Currency(head).locate, request=request)
            self.assertIsNotNone(legality.w.s.frame)
            self.assertIsNone(legality._workflow(head).s.frame)
            self.assertIs(legality._workflow(head).d, head)
            got = f.admit(request)
            self.assertIn(r['id'], got.admitted)

    def test_t16_d1_positive_gate_disclosed_unexecuted_sd257(self):
        self.positive_cutover('D1')

    def test_t21_positive_gate_disclosed_unexecuted_sd257(self):
        """Independent signed U cores, one-missing all-or-none wait, and clean-rebased publication."""
        from ._cutover4_integration_fixture import TwoSubjects, integration_fixture
        from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
        from ._gate_consumers import acceptance_task, checkpoint, replay, schema_two
        from ._a18_fixture import Investigation
        from ssds.derivation import T
        class Gated(TwoSubjects):
            BLOCK = TwoSubjects.BLOCK.replace('kind = "AUTHOR"', 'kind = "AUTHOR"\ngates=["ordinary"]')
            frame_workflow = Cutover4DispatchFixture.frame_workflow

            def extra_policy(self):
                return super().extra_policy().replace('\n\n[legacy_owners]',
                    f'\ngates=["ordinary"]\ngate_holders=["{self.human()}"]\n\n[legacy_owners]')

        with integration_fixture(schema_two(Gated)) as f:
            f.proposal(); f.proposal(subject='s2'); f.prepare(files={'pkg/a.py': 'a = 2\n'})
            f.cutover(); f.cutover(f.cutover_record(subject='s2'))
            f.equivalence()  # the changed s1 representation; s2 stays unchanged
            admission = f.composed()  # initializes the real integration ref
            saved = checkpoint(f)
            decisions, accepted = [], []
            for subject in ('s1', 's2'):
                f.SUBJECT = subject
                Investigation.reading(f, Investigation.request_reading(f))
                decision = f.admitted(f.decide())
                decisions.append(decision)
                self.assertEqual(f.gate(), (T, 'DISCHARGED'))
                if subject == 's1':
                    acceptance_task(f, subject, frame=f.x)
                    accepted.append(f.acceptance(subject, frame=f.frame()))
                acceptance_task(f, subject, frame=f.x, expected=False)
                if subject == 's1':
                    acceptance_task(f, 's2', frame=f.x)
                    accepted.append(f.acceptance('s2', frame=f.frame()))
                    f.review()
                    self.assertEqual(f.due().unmet, ('gates',))
                    from ssds.admission.engine import integration_frame
                    held = Support(f.state())
                    self.assertTrue(all(not q.missing for q in conditions(held, integration_frame(f.cand, held))))
                    before = (f.head(), f.ref(), tuple(f.state().tenure(s) for s in ('s1', 's2')))
                    refused = admission.admit(f.integrating_request())
                    self.assertEqual(refused.decision, 'REJECT')
                    self.assertIn('OBLIGATION_PREDICATE_UNMET', refused.reasons)
                    self.assertEqual((f.head(), f.ref(), tuple(f.state().tenure(s) for s in ('s1', 's2'))), before)
                    self.assertEqual([f.state().mode_spec(s) for s in ('s1', 's2')], [LEGACY, LEGACY])
            self.assertNotEqual(decisions[0]['target']['core'], decisions[1]['target']['core'])
            carrier = f.saved_carrier()
            # A disjoint ordinary head change forces the integration owner to derive final Y.
            f.prepare('concurrent', {'design.md': '# Design\n\nRebase head.\n'})
            f.review(); f.publish_change()
            f.restore_carrier(carrier)
            from ssds.admission.engine import integration_frame
            final = integration_frame(f.cand, Support(f.state()))
            self.assertEqual(final.x.rebases, f.x)
            k = f.publish_change(integrates=final.x.id)
            self.assertNotEqual(f.last().entry['admission']['integrates'], f.x)
            for subject, j, gate in zip(('s1', 's2'), accepted, decisions):
                d = f.derive()
                self.assertEqual((d.s.mode_spec(subject), d.s.tenure(subject), d.valid(subject)), (NATIVE, k, T))
                self.assertTrue(d.binds_tenure(j['id'], subject, k))
                self.assertEqual(d.eligible_gate_decisions(subject, 'ordinary'), [gate['id']])
                acceptance_task(f, subject, expected=False)
            replay(f, ('s1', 's2'), tuple(j['id'] for j in accepted), saved)
