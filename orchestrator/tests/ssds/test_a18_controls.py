"""A18 request/reader/lifecycle contrasts on signed retained histories."""
import copy
from ssds.admission.request import request_message
from ssds.derivation import missing_record_source
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import NotIssuable, ready, issue
from ssds.interface.render import Renderer
from ssds.ledger.read import with_id
from ._a18_fixture import Investigation
from ._fixtures import record, sshsig
from .test_admission_requests import stored
from .test_gate_slice2b import GateFrame, without_inherited


@without_inherited
class Controls(Investigation, GateFrame):
    def prepare_assessed(self, **kw):
        return super().prepare_assessed(**{**kw, 'assessment': 'exact'})

    def submit_q(self, value, *, refs=None, target=None, frame='ADMITTED', reason=None):
        objects = stored(value)
        ref = {'store': 'LEDGER', 'digest': next(iter(objects)), 'media_type': 'application/json'}
        q = with_id({**record('FINDING', actor=self.human(),
                    target=target or {'records': [self.result['id']]}, frame=frame,
                    reason=['INSPECTABILITY_GAP'] if reason is None else reason,
                    fields={'materiality': 'ROUTINE'}), 'refs': [ref] if refs is None else refs(ref),
                    'provenance': {'attempt': self.last().position}})
        request = self.request([q], base_position=self.last().position, objects=objects)
        request['binding'] = {'human': {'actor': self.human(),
                            'signature': sshsig(self.private, request_message(request))}}
        got = self.admit(request)
        self.assertIn(q['id'], got.admitted, got)
        return q, request, got

    def valid_value(self):
        from ssds.derivation.coverage_requests import run
        w = self.gate_workflow()
        return {'kind': 'COVERAGE_INVESTIGATION_REQUEST', 'version': 1, 'target': self.gate_target()['subject'],
                'frame': self.frame_name(), 'run': run(w.s, 's1')}

    def test_a18_5_closed_content_and_exact_prefix_binding(self):
        original = self.valid_value()
        variants = [('missing', original, {'refs': lambda ref: []}),
                    ('untagged', {'text': 'COVERAGE_INVESTIGATION_REQUEST'}, {}),
                    ('non-object', 'COVERAGE_INVESTIGATION_REQUEST', {}),
                    ('duplicate', original, {'refs': lambda ref: [ref, ref]}),
                    ('report-frame', original, {'frame': self.frame_name()}),
                    ('wrong-carrier', original, {'target': {'records': [self.gate_workflow().s.of_kind('MODE_TRANSITION')[0]]}})]
        for key, value in [('version', 2), ('version', True), ('extra', 1), ('run', None),
                           ('frame', {'transformation': 'sha256:' + 'f'*64})]:
            variants.append((key, {**original, key: value}, {}))
        for key in ('subject', 'scope_id', 'rev'):
            bad = copy.deepcopy(original)
            bad['target'][key] = 'absent' if key == 'subject' else 'sha256:' + 'f'*64
            variants.append((key, bad, {}))
        for label, value, kwargs in variants:
            with self.subTest(label=label):
                q, _, _ = self.submit_q(value, **kwargs)
                w = self.gate_workflow()
                self.assertFalse([o for o in w.of_kind('INVESTIGATE') if o.params.get('request') == q['id']])
                self.assertTrue(w.coverage_requests.parsed[q['id']][1])
        q, request, got = self.submit_q(original)
        w = self.gate_workflow()
        self.assertEqual(len(w.of_kind('INVESTIGATE')), 1)
        count = self.last().position
        replay = self.admit(request)
        self.assertFalse(replay.appended)
        self.assertEqual(self.last().position, count)
        q2, _, _ = self.submit_q(original)
        obligations = self.gate_workflow().of_kind('INVESTIGATE')
        self.assertEqual({o.params['request'] for o in obligations}, {q['id'], q2['id']})
        self.assertNotEqual(obligations[0].id, obligations[1].id)

    def test_a18_2_issue_uses_actual_closed_session_and_rejects_author_inputs(self):
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        authors = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH',
                                           lineage=['session:prospective'])['authors']
        chain = self.admission.chain()
        held = self.admission.qualification(chain)
        task = next(t for t in ready(chain, self.trees, held, self.graph, self.admission.parents, frame=self.x)
                    if t.obligation_id == o.id)
        journal = Journal(self.home, 'demo')
        for inputs in ([authors[0]], ['session:unrecorded']):
            with self.subTest(inputs=inputs), self.assertRaises(NotIssuable):
                issue(journal, self.issuer, task, held, route='HARNESS',
                      governs=Renderer(w, {}, lambda *_: None).governs(o), workflow=w, input_sessions=inputs)
            self.assertFalse(journal.open_tasks(), 'ineligible sessions were never handed out')
            journal.recover()
        with self.assertRaises(NotIssuable):
            issue(journal, self.issuer, task, held, route='MANUAL',
                  governs=Renderer(w, {}, lambda *_: None).governs(o), workflow=w)
        self.assertFalse(journal.open_tasks(), 'manual route has no positive session proof')
        journal.recover()
        self.reading(q)

    def test_a18_8_request_object_obligation_and_requester_are_not_self_exempt(self):
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        request = w.coverage_requests.request_for(o)
        source = missing_record_source(w, o.target)
        population = [row['source'] for row in source['sources']]
        for ref in ({'record': q['id']}, {'obligation': o.id},
                    {'record': self.result['id']}, {'task': self.task.envelope['task_id']}):
            self.assertIn(ref, population)
        # The existing SourceRef grammar enumerates records/tasks/obligations;
        # retained content is represented by each source's linked objects.
        qrow = next(row for row in source['sources'] if row['source'] == {'record': q['id']})
        self.assertIn(request.digest, qrow['objects'])
        result = self.reading(q)
        rows = missing_record_source(self.gate_workflow(), o.target)['witnesses']
        witness = next(row for row in rows if row['result'] == result['id'])
        self.assertTrue(witness['eligible'], witness)
        self.assertNotIn({'record': q['id']}, witness['exempt'])
        self.assertIn({'record': q['id']}, witness['examined'])

    def test_a18_6_partial_coverage_answers_without_a_follow_on(self):
        q = self.request_reading()
        result = self.reading(q, coverage='PARTIAL')
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        self.assertEqual((w.iterations(o), w.readiness(o).state, w.discharge(o)), (1, 'ANSWERED', 'DISCHARGED'))
        self.assertNotEqual(missing_record_source(w, o.target)['coverage']['state'], 'COMPLETE')
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))

    def test_a18_6_shortfalls_retry_within_budget_then_route_to_principal(self):
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        for n in range(w.s.policy.flow('budget')):
            result, got, request, issued = self.reading(q, omit=('unverified_assumptions',), claim=False, expect=False)
            self.assertIn(result['id'], got.admitted, got)
            Journal(self.home, 'demo').finished(issued.envelope['task_id'])
            w = self.gate_workflow()
            self.assertEqual((w.iterations(o), w.discharge(o)), (n + 1, 'OPEN'))
        self.assertEqual(w.readiness(o).state, 'WAITING')
        self.assertTrue(any(c.target == {'report': q['id']} for c in w.of_kind('COORDINATE')))
        self.assertTrue(any(a.target == {'report': q['id']} for a in w.of_kind('HUMAN_ATTENTION')))

    def test_a18_6_disallowed_investigator_outcomes_and_missing_basis_refuse(self):
        q = self.request_reading()
        for outcome in ('COMPLETE', 'PARTIAL', 'INFEASIBLE', 'BLOCKED'):
            result, got, _, issued = self.reading(q, outcome=outcome, claim=False, expect=False)
            self.assertIn('AUTH_ROLE_KIND', dict(got.refused).get(result['id'], ()), got)
            Journal(self.home, 'demo').finished(issued.envelope['task_id'])
        result, got, _, issued = self.reading(q, changes={'basis': []}, claim=False, expect=False)
        self.assertIn('BASIS_MINIMUM', dict(got.refused).get(result['id'], ()), got)

    def test_a18_7_withdrawal_removes_work_but_keeps_report_floor(self):
        q = self.request_reading()
        withdrawal = record('WITHDRAWAL', actor=self.human(), target={'record': q['id']})
        self.assertIn(withdrawal['id'], self.send_human([withdrawal]).admitted)
        w = self.gate_workflow()
        self.assertFalse(w.of_kind('INVESTIGATE'))
        self.assertTrue(any(a.target == {'report': q['id']} for a in w.of_kind('HUMAN_ATTENTION')))
