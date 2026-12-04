"""A18 signed schema-2 /4 qualification, through request/Dispatcher/result/gate owners."""
from ssds.derivation import T, missing_record_source
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import ready, issue, brief_for
from ssds.interface.render import Renderer
from ssds.ledger.read import with_id
from ._fixtures import record
from .test_admission_requests import stored
from .test_gate_slice2b import GateFrame, without_inherited


class Investigation:
    def request_reading(self):
        w = self.gate_workflow()
        target = self.gate_target()['subject']
        from ssds.derivation.coverage_requests import run
        value = {'kind': 'COVERAGE_INVESTIGATION_REQUEST', 'version': 1, 'target': target,
                 'frame': self.frame_name(), 'run': run(w.s, self.SUBJECT)}
        objects = stored(value)
        ref = {'store': 'LEDGER', 'digest': next(iter(objects)), 'media_type': 'application/json'}
        carrier = w.submitting_result(self.x) if self.gate_frame else None
        q = with_id({**record('FINDING', actor=self.human(),
                   target={'records': [carrier]} if carrier else {'units': [self.SUBJECT]},
                   reason=['INSPECTABILITY_GAP'], fields={'materiality': 'ROUTINE'}), 'refs': [ref]})
        got = self.send_human([q], objects=objects)
        self.assertIn(q['id'], got.admitted, got)
        return q

    def reading(self, q):
        chain = self.admission.chain()
        held = self.admission.qualification(chain)
        frame = self.x if self.gate_frame else None
        tasks = ready(chain, self.trees, held, self.graph, self.admission.parents, frame=frame)
        w = self.gate_workflow()
        o = next(o for o in w.of_kind('INVESTIGATE') if o.params.get('request') == q['id'])
        task = next(t for t in tasks if t.obligation_id == o.id)
        brief = brief_for(chain, self.trees, held, task, 'HARNESS', lambda *_: None,
                          self.graph, self.admission.parents, frame=frame)
        issued = issue(Journal(self.home, 'demo'), self.issuer, task, held,
                       governs=Renderer(w, {}, lambda *_: None).governs(o), route='HARNESS', brief=brief, workflow=w)
        examined = [row['source'] for row in missing_record_source(w, o.target)['sources']]
        inv, objects = self.typed(examined=examined)
        result = self.bind(with_id({**record('TASK_RESULT', target={'task': task.task_id}, outcome='NONE_FOUND',
            frame=self.frame_name(),
            basis=[{'mode': 'identity', 'target': {'record': q['id']}, 'class': 'EXACT'},
                   {'mode': 'content', 'target': {'unit': self.SUBJECT, 'rev': o.target['rev']}, 'class': 'EXACT'}],
            fields={'slots': {'claims': [{'claim': self.fixture_ref}], 'findings': {'none': 'NONE_FOUND'},
                              'unverified_assumptions': {'none': 'NONE_FOUND'}, 'missing_records': inv}}),
                              'refs': [self.fixture_ref]}), issued)
        got = self.admit(self.signed(issued, [result], extra={'objects': self.fixture_objects | objects}, claims=[o.id]))
        self.assertIn(result['id'], got.admitted, got)
        self.assertEqual(self.gate_workflow().discharge(o), 'DISCHARGED')
        return result


@without_inherited
class AuthorAssessed(Investigation, GateFrame):
    def prepare_assessed(self, **kw):
        return super().prepare_assessed(**{**kw, 'assessment': 'exact'})

    def test_a18_1_author_assessed_no_review_request_reading_and_gate(self):
        self.assertTrue(self.gate_workflow().counting('s1'))
        self.assertFalse(self.gate_workflow().of_kind('REVIEW_REVISION'))
        self.assertEqual(self.codes(self.decide()), ('OBLIGATION_GATE_COVERAGE',))
        q = self.request_reading()
        self.reading(q)
        self.assertEqual(self.exclusions(), {})
        self.admitted(self.decide())
        self.assertEqual(self.gate(), (T, 'DISCHARGED'))
