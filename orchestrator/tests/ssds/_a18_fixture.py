"""A18 signed schema-2 /4 qualification, through request/Dispatcher/result/gate owners."""
from ssds.derivation import T, missing_record_source
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.schedule import ready, issue, brief_for
from ssds.interface.render import Renderer
from ssds.ledger.read import with_id
from ._fixtures import record
from .test_admission_requests import stored
from .test_gate_source_schema2 import SchemaFixture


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
                   reason=['INSPECTABILITY_GAP'], fields={'materiality': 'ROUTINE'}), 'refs': [ref],
                   'provenance': {'attempt': self.last().position}})
        request = self.request([q], base_position=self.last().position, objects=objects)
        from ssds.admission.request import request_message
        from ._fixtures import sshsig
        request['binding'] = {'human': {'actor': self.human(), 'signature': sshsig(self.private, request_message(request))}}
        got = self.admit(request)
        self.assertIn(q['id'], got.admitted, got)
        return q

    def reading(self, q, *, coverage='COMPLETE', outcome='NONE_FOUND', omit=(), claim=True, expect=True,
                changes=None, inputs=(), check_issue=True, after_issue=None):
        chain = self.admission.chain()
        held = self.admission.qualification(chain)
        frame = self.x if self.gate_frame else None
        tasks = ready(chain, self.trees, held, self.graph, self.admission.parents, frame=frame)
        w = self.gate_workflow()
        o = next(o for o in w.of_kind('INVESTIGATE') if o.params.get('request') == q['id'])
        task = next(t for t in tasks if t.obligation_id == o.id)
        brief = brief_for(chain, self.trees, held, task, 'HARNESS', lambda *_: None,
                          self.graph, self.admission.parents, frame=frame)
        governs = Renderer(w, {}, lambda *_: None).governs(o)
        if check_issue:
            issued = issue(Journal(self.home, 'demo'), self.issuer, task, held,
                           governs=governs, route='HARNESS', brief=brief, workflow=w, input_sessions=inputs)
        else:
            # Explicit negative transport probe, never positive issuance evidence.
            issued = self.issuer.issue(task_id=task.task_id, obligation_id=o.id, role=o.holder,
                contract_revision=w.contract_revision(o), governs=governs, route='HARNESS',
                brief=brief, issued_at_position=w.s.n, input_sessions=inputs)
        if after_issue is not None:
            after_issue(issued)
            w = self.gate_workflow()
        examined = [row['source'] for row in missing_record_source(w, o.target)['sources']]
        inv, objects = SchemaFixture.inventory(self, coverage)
        inv['coverage']['examined'] = examined
        ref = inv['coverage']['basis']
        result = self.bind(with_id({**record('TASK_RESULT', target={'task': task.task_id}, outcome=outcome,
            frame=self.frame_name(),
            basis=[{'mode': 'identity', 'target': {'record': q['id']}, 'class': 'EXACT'},
                   *[{'mode': 'content', 'target': {'unit': u, 'rev': rev}, 'class': 'EXACT'}
                     for u, rev in w.briefing.governing(o)]],
            fields={'slots': {'claims': [{'claim': ref}], 'findings': {'none': 'NONE_FOUND'},
                              'unverified_assumptions': {'none': 'NONE_FOUND'}, 'null_envelope': {'ref': ref},
                              'missing_records': inv}}),
                              'refs': [ref]}), issued)
        result = with_id({**result, 'fields': {'slots': {**result['fields']['slots'], 'missing_records': inv}}})
        slots = {k: v for k, v in result['fields']['slots'].items() if k not in omit}
        result = with_id({**result, 'fields': {'slots': slots}, **(changes or {})})
        request = self.signed(issued, [result], extra={'objects': objects}, claims=[o.id] if claim else [])
        got = self.admit(request)
        if not expect:
            return result, got, request, issued
        self.assertIn(result['id'], got.admitted, got)
        self.assertEqual(self.gate_workflow().discharge(o), 'DISCHARGED')
        Journal(self.home, 'demo').finished(task.task_id)
        return result

