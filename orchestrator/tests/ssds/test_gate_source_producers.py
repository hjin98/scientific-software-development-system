"""A01: real machinery producers on a signed activated /4 scratch prefix."""
from functools import partial
import unittest
from unittest import mock

from ssds.admission.genesis import admit_genesis
from ssds.dispatcher.runner import Execution

from . import test_phase_f_step9d_iii as evidence
from . import test_phase_f_step9f_ii_iii as execution
from .test_gate_source_schema2 import SchemaFixture
from . import test_gate_lift_l3c as plans
from . import test_gate_lift_l5d as checks
from .test_admission_requests import RequestFixture
from . import test_phase_g_step8d as consultation_fixtures
from ._fixtures import init_repo
from .test_admission_requests import stored


def adopt_stakeholder(fixture):
    """Exercise the real held adoption before constructing any machinery record."""
    import json
    from dataclasses import replace
    from ssds.admission.ruleset import prepare_adoption
    from ssds.derivation import History
    from ._fixtures import sshsig

    admission = fixture.admission
    fixture.admission = replace(admission, lifecycle_kinds=admission.lifecycle_kinds | {'RULESET_ADOPTION'})
    h = History(fixture.admission.chain(), fixture.trees,
                ancestry=admission.ancestry, parents=admission.parents)
    data = h.objects[h.ruleset(h.last)['policy']] + (
        '\n[domains.D9]\nmissing_record_stakeholders = ' + json.dumps([fixture.human()]) + '\n').encode()
    prepared = prepare_adoption(fixture.admission, fixture.human(), data)
    position = fixture.admission.admit_lifecycle(prepared.record,
        sshsig(fixture.private, fixture.admission.lifecycle_message(prepared.record)), h.head(h.last),
        objects=prepared.objects, showing=prepared.showing)
    adopted = History(fixture.admission.chain(), fixture.trees,
                      ancestry=admission.ancestry, parents=admission.parents)
    fixture.assertIsInstance(adopted.ruleset(position)['analyzers'], list)
    fixture.assertEqual(adopted.ruleset(position)['policy'], prepared.record['fields']['policy'])


class EvidenceProducers(execution.Fixture):
    def spec(self, **overrides):
        return super().spec(**{'system': 'ssds-rules/4', **overrides})

    def setUp(self):
        with mock.patch.object(evidence, 'admit_genesis', partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()
        self.bound_judgment(self.baseline)
        SchemaFixture.migrate(self)

    def test_a01_realization_and_availability_use_active_schema_before_signing(self):
        ex = self.executor(Execution({'x': 2, 'x_verdict': 'PASS'}, None, 0))
        (item,) = [r for r in ex.runs(self.derive()) if r.obligation.kind == 'REALIZE']
        got = ex.run(self.derive(), item)
        self.assertEqual(len(got.admitted), 1, got)
        realization = self.derive().s.record(got.admitted[0])
        self.assertEqual((realization['kind'], realization['schema']), ('REALIZATION', 2))
        # F117: a stored LEDGER object cannot be declared unavailable. Use a
        # fixture external-content identity, without dereferencing it.
        got = ex.report_availability('ci', 'sha256:' + 'c' * 64, 'UNAVAILABLE')
        self.assertEqual(len(got.admitted), 1, got)
        availability = self.derive().s.record(got.admitted[0])
        self.assertEqual((availability['kind'], availability['schema']), ('AVAILABILITY', 2))
        self.assertEqual(self.entries()[0].entry['schema'], 1)
        self.assertEqual(self.entries()[-1].entry['schema'], 2)

    def test_l9h_realization_and_availability_after_adoption(self):
        adopt_stakeholder(self)
        self.test_a01_realization_and_availability_use_active_schema_before_signing()

    def test_l9h_availability_after_adoption(self):
        adopt_stakeholder(self)
        ex = self.executor(Execution({'x': 2, 'x_verdict': 'PASS'}, None, 0))
        got = ex.report_availability('ci', 'sha256:' + 'c' * 64, 'UNAVAILABLE')
        self.assertEqual(len(got.admitted), 1, got)
        rec = self.derive().s.record(got.admitted[0])
        self.assertEqual((rec['kind'], rec['schema']), ('AVAILABILITY', 2))


class CheckProducer(checks.Fixture):
    MODES = {'*': {'mode': 'NATIVE', 'ruleset': 'ssds-rules/4'}}

    def spec(self, **overrides):
        return super().spec(**{'system': 'ssds-rules/4', **overrides})

    def issue_for(self, o, contract=None, route='HARNESS'):
        self.branches += 1
        return self.issuer.issue(task_id=f'check-{self.branches}', obligation_id=o.id, role=o.holder,
                                  contract_revision=contract or self.w().contract_revision(o),
                                  governs={'mode': 'NATIVE', 'ruleset': 'ssds-rules/4'}, route=route,
                                  issued_at_position=len(self.entries()) - 1)

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        from ssds.ledger.read import with_id
        return RequestFixture.bind(self, with_id({**rec, 'governs': issued.envelope['governs']}), issued,
                                   keep_id, keep_actor)

    def setUp(self):
        with mock.patch.object(plans, 'admit_genesis', partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()
        SchemaFixture.migrate(self)

    def test_a01_check_execution_is_constructed_and_signed_at_schema2(self):
        ex = self.producer()
        rec = self.observed(ex)
        self.assertEqual((rec['kind'], rec['schema']), ('CHECK_EXECUTION', 2))
        from ssds.derivation.extension import integration_trial
        from ssds.derivation.frames import frame_of, transformation_of
        w = self.w()
        frame = frame_of(w.s, transformation_of(w.s, self.x))
        trial = integration_trial(w.d, frame)
        self.assertEqual(trial.s.h.chain.entries[-1].entry['schema'], 2)

    def test_l9h_check_execution_after_adoption(self):
        adopt_stakeholder(self)
        self.test_a01_check_execution_is_constructed_and_signed_at_schema2()


class ConsultationProducer(consultation_fixtures.Consultation):
    def spec(self, **overrides):
        modes = overrides.get('modes')
        if modes is not None:
            overrides['modes'] = {k: {'mode': 'NATIVE', 'ruleset': 'ssds-rules/4'}
                                  if v.get('mode') == 'NATIVE' else v for k, v in modes.items()}
        return super().spec(**{'system': 'ssds-rules/4', **overrides})

    def setUp(self):
        with mock.patch('tests.ssds.test_admission_requests.admit_genesis',
                        partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()
        SchemaFixture.migrate(self)

    def test_a01_consultation_from_retained_local_replica_uses_schema2(self):
        self.producer.accept()
        got = self.run_consult()
        self.assertEqual(got.decision, 'ACCEPT', got)
        rec = self.state().s.record(got.admitted[0])
        self.assertEqual((rec['kind'], rec['schema']), ('EXTERNAL_CONSULTATION', 2))

    def test_l9h_consultation_after_adoption(self):
        adopt_stakeholder(self)
        self.test_a01_consultation_from_retained_local_replica_uses_schema2()


class CollectionProducer(SchemaFixture):
    def test_l9h_collection_after_adoption(self):
        self.migrate()
        adopt_stakeholder(self)
        self.test_a01_collection_offer_and_trial_integration_use_active_schema(migrate=False)

    def test_a01_collection_offer_and_trial_integration_use_active_schema(self, migrate=True):
        from dataclasses import replace
        from ssds.content import Tree, Entry, commit_parents
        from ssds.derivation import collection_record, collected_offer_spec
        from ssds.derivation.extension import integration_trial
        from ssds.admission.publish import Publisher
        from ssds.admission.request import materialize_collection
        if migrate:
            self.migrate()
        _, result = self.add_root()
        s = self.workflow().s
        snapshot = Tree({**dict(self.trees(self.baseline).items()),
                         'collected.md': Entry('100644', b'leftover private task content\n')})
        spec = collected_offer_spec('demo', result['id'], self.baseline, snapshot)
        publisher = Publisher(self.product, 'refs/heads/integration',
                              governed_product=init_repo(self.root / 'governed'))
        materialize_collection(publisher, spec, 'offer/' + result['id'][7:])
        issued = s.h.objects[result['binding']['envelope']]
        import json
        position = json.loads(issued)['envelope']['issued_at_position']
        objects = stored({'ledger': 'demo', 'result': result['id'], 'issued_at': position})
        offer = collection_record(s, self.issuer.key_id, result['binding']['task'], result['id'],
                                   spec.commit, self.baseline, next(iter(objects)))
        self.assertEqual(offer['schema'], 2)
        self.admission = replace(self.admission, product=self.product, fixture_offers=True,
                                 parents=commit_parents(self.product))
        req = self.request([offer], base_position=s.n, objects=objects)
        got = self.admission.admit(self.issuer.sign(req), self.baseline)
        self.assertIn(offer['id'], got.admitted, got)
        # The speculative owner gets a real pending frame in the separate signed
        # item fixture below; ordinary Admission/trial entry selection is checked here.
        chain = self.admission.chain()
        entry = self.admission.admission_entry(chain.entries[-1], self.baseline, 'sha256:' + 'e' * 64,
                                               'ACCEPT', (), [], (), self.baseline)
        trial = self.admission.trial(chain, entry)
        self.assertEqual((entry['schema'], trial.s.h.schema(trial.s.n)), (2, 2))


class AssessmentReissue(unittest.TestCase):
    def test_a01_failing_assessment_crosses_activation_through_real_reissue(self):
        from ssds.admission.request import request_message
        from ssds.derivation import Workflow
        from ssds.dispatcher import reissue, reissues, resubmission
        from ssds.dispatcher.issue import Issuer
        from ssds.ledger.qualification import Home
        from ._fixtures import record, sshsig

        class Fixture(execution.Fixture):
            def spec(self, **overrides):
                return super().spec(**{'system': 'ssds-rules/4', **overrides})

        f = Fixture('runTest')
        with mock.patch.object(evidence, 'admit_genesis', partial(admit_genesis, fixture_ruleset=True)):
            f.setUp()
        self.addCleanup(f.doCleanups)
        ex = f.executor(Execution(evidence.BAD, None, 0))
        (job,) = [job for job in ex.runs(f.derive()) if job.obligation.kind == 'REALIZE']
        observed = ex.run(f.derive(), job)
        self.assertEqual(len(observed.admitted), 1, observed)
        realization = f.derive().s.record(observed.admitted[0])
        w = Workflow(f.derive())
        o = next(o for o in w.of_kind('ASSESS') if o.target.get('realization') == realization['id'])
        issuer = Issuer(f.home, 'demo')
        f.lifecycle('REGISTER', issuer.trust_root())
        issued = issuer.issue(task_id='failing-assessment', obligation_id=o.id, role=o.holder,
                               contract_revision=w.contract_revision(o),
                               governs={'mode': 'LEGACY', 'protocol': '7.2.1'}, route='MANUAL',
                               issued_at_position=len(f.entries()) - 1)
        retirement = record('KEY_LIFECYCLE', target=None, actor=f.human(), fields={
            'action': 'RETIRE', 'key': issuer.trust_root(), 'outstanding': []})
        f.admission.admit_lifecycle(retirement, sshsig(f.private, f.admission.lifecycle_message(retirement)), f.head())
        assessment = RequestFixture.bind(f, record('EVIDENCE_ASSESSMENT', target={
            'realization': realization['id'], 'obligation': evidence.OBL}, outcome='FAIL',
            basis=[{'mode': 'record', 'target': {'record': realization['id']}, 'class': 'EXACT'}],
            fields={'mode': 'ORDINARY', 'reading': realization['target']['spec'], 'failing_outputs': ['x']}), issued)
        req = f.request([assessment])
        req['binding'] = issued.binding(req)
        self.assertEqual(dict(f.admission.admit(req, f.head()).refused)[assessment['id']], ('AUTH_ENVELOPE',))
        current = Issuer(Home(f.root / 'new-issuer-home'), 'demo')
        f.lifecycle('REGISTER', current.trust_root())
        SchemaFixture.migrate(f)
        chain = f.chain()
        held = f.admission.qualification(chain)
        ((original, kept),) = reissues(chain, f.trees, held)
        issued = reissue(current, original, held, Workflow(f.derive()))
        req = resubmission(issued, kept, len(f.entries()) - 1, f.head())
        got = f.admission.admit(req, f.head())
        self.assertEqual(set(got.admitted), {r['id'] for r in req['records']}, got)
        self.assertTrue(f.derive().a.failing(req['records'][0]['id']))
        self.assertEqual((req['records'][0]['schema'], f.entries()[-1].entry['schema']), (1, 2))
