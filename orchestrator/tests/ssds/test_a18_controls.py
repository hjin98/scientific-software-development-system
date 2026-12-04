"""A18 request/reader/lifecycle contrasts on signed retained histories."""
import copy
import json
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
                           ('frame', None), ('frame', {'transformation': 'sha256:' + 'f'*64}),
                           ('frame', {**original['frame'], 'rebases': self.x,
                                      'base': self.result['target']['base'], 'candidate': self.result['target']['candidate'],
                                      'adopts': []})]:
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
                self.assertIn(w.coverage_requests.parsed[q['id']][1][0],
                              json.dumps(Renderer(w, {}, lambda *_: None).inspector()))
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
        ordinary, _, _ = self.submit_q(original, reason=['DEFECT'])
        self.assertFalse([o for o in self.gate_workflow().of_kind('INVESTIGATE')
                          if o.params.get('request') == ordinary['id']])

    def test_a18_2_issue_uses_actual_closed_session_and_rejects_author_inputs(self):
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        authors = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH',
                                           lineage=['session:prospective'])['authors']
        self.assertIn(self.task.attestation['session'], authors)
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
        self.assertEqual(w.subject_of(o), 's1')
        self.assertTrue(w._open(o))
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

    def test_a18_5_unreadable_object_stops_at_the_existing_reference_boundary(self):
        import hashlib
        data = '{not JSON'
        digest = 'sha256:' + hashlib.sha256(data.encode()).hexdigest()
        q = with_id({**record('FINDING', actor=self.human(), target={'records': [self.result['id']]},
            reason=['INSPECTABILITY_GAP'], fields={'materiality': 'ROUTINE'}),
            'refs': [{'store': 'LEDGER', 'digest': digest, 'media_type': 'application/json'}]})
        request = self.request([q], base_position=self.last().position, objects={digest: data})
        request['binding'] = {'human': {'actor': self.human(),
            'signature': sshsig(self.private, request_message(request))}}
        got = self.admit(request)
        self.assertIn('SCHEMA_OBJECT', got.reasons, got)
        self.assertIn('REF_OBJECT', dict(got.refused).get(q['id'], ()), got)
        self.assertNotIn(q['id'], self.gate_workflow().s.records)
        self.assertNotIn(q['id'], self.gate_workflow().coverage_requests.parsed)

    def test_a18_5_untrusted_human_cannot_request_work(self):
        from ._fixtures import human_key
        from ssds.ledger.read import human_key_id
        q, request, _ = self.submit_q(self.valid_value())
        private, public = human_key(self.root, 'untrusted-requester')
        actor = human_key_id(public)
        bad = with_id({**q, 'actor': actor, 'binding': None})
        request = self.request([bad], base_position=self.last().position, objects=request['objects'])
        request['binding'] = {'human': {'actor': actor, 'signature': sshsig(private, request_message(request))}}
        got = self.admit(request)
        self.assertFalse(got.admitted, got)
        self.assertNotIn(bad['id'], self.gate_workflow().s.records)
        self.assertNotIn(bad['id'], self.gate_workflow().coverage_requests.parsed)

    def test_a18_7_blocked_reading_has_no_discharge_force(self):
        q = self.request_reading()
        result = self.reading(q)
        challenge = record('CHALLENGE', actor=self.human(), target={'record': result['id']},
                           fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'})
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        self.assertEqual(w.discharge(o), 'OPEN')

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
        Journal(self.home, 'demo').finished(issued.envelope['task_id'])
        result, got, _, _ = self.reading(q, changes={'frame': 'ADMITTED'}, claim=False, expect=False)
        self.assertIn('REF_TRANSFORMATION', dict(got.refused).get(result['id'], ()), got)

    def test_a18_6_gate_evidence_reading_owes_its_null_envelope(self):
        q = self.request_reading()
        result, got, _, _ = self.reading(q, omit=('null_envelope',), claim=False, expect=False)
        self.assertIn(result['id'], got.admitted, got)
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        self.assertFalse(w.conformance(result['id']).clean)
        self.assertEqual(w.discharge(o), 'OPEN')

    def test_a18_7_withdrawal_removes_work_but_keeps_report_floor(self):
        q = self.request_reading()
        withdrawal = record('WITHDRAWAL', actor=self.human(), target={'record': q['id']})
        self.assertIn(withdrawal['id'], self.send_human([withdrawal]).admitted)
        w = self.gate_workflow()
        self.assertFalse(w.of_kind('INVESTIGATE'))
        self.assertTrue(any(a.target == {'report': q['id']} for a in w.of_kind('HUMAN_ATTENTION')))

    def test_a18_7_blocking_challenge_withholds_the_request_work(self):
        q = self.request_reading()
        challenge = record('CHALLENGE', actor=self.human(), target={'record': q['id']},
                           fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'})
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        self.assertFalse(self.gate_workflow().of_kind('INVESTIGATE'))

    def test_a18_5_system_reader_of_legacy_content_uses_the_a18_contract_brief(self):
        self.gate_frame = False
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        renderer = Renderer(w, {}, lambda *_: None)
        self.assertIsNone(w.coverage_requests.request_for(o).run)
        self.assertEqual(renderer.governs(o)['mode'], 'NATIVE')
        text = renderer.brief(o).text
        self.assertIn('A18 coverage investigation', text)
        self.assertIn('null_envelope', text)
        self.assertIn(q['id'], text)
        self.reading(q)

    def test_a18_2_admission_rejects_a_signed_reader_with_author_inputs(self):
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        authors = w.coverage_requests.reader(o, actor=None, lineage_class='ATTESTED_FRESH',
                                           lineage=['session:prospective'])['authors']
        result, got, _, _ = self.reading(q, claim=False, expect=False, inputs=[authors[0]], check_issue=False)
        self.assertIn('AUTH_ACTOR', dict(got.refused).get(result['id'], ()), got)
        self.assertEqual(self.gate_workflow().discharge(o), 'OPEN')
        self.assertFalse([row for row in missing_record_source(self.gate_workflow(), o.target)['witnesses']
                          if row['result'] == result['id'] and row['eligible']])

    def test_a18_6_serve_does_not_resume_a_misrouted_signed_launch(self):
        from ssds.dispatcher.serve import ServePass, PassReport, KEPT
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        author = self.task.attestation['session']
        _, got, _, issued = self.reading(q, claim=False, expect=False, inputs=[author], check_issue=False)
        self.assertFalse(got.admitted)
        journal = Journal(self.home, 'demo')
        pos = issued.envelope['issued_at_position']
        journal.intent(issued.envelope['task_id'], o.id, pos, self.admission.chain().entries[pos].digest)
        journal.issued(issued.envelope['task_id'], issued.binding())
        journal.handed(issued.envelope['task_id'])
        journal.suspend(issued.envelope['task_id'], 'misrouted signed launch', reports=())
        intent = next(t for t in journal.open_tasks() if t['task_id'] == issued.envelope['task_id'])
        loop = ServePass(self.home, 'demo', self.admission.chain, self.trees,
            lambda: self.admission.qualification(self.admission.chain()), self.admit, lambda task: issued,
            ancestry=self.graph, parents=self.admission.parents)
        report = PassReport()
        self.assertEqual(loop._eligibility(self.gate_workflow(), intent, report), KEPT)
        self.assertTrue(report.kept)

    def test_a18_5_known_author_agent_can_request_without_reader_authority(self):
        value = self.valid_value()
        objects = stored(value)
        q = self.bind(with_id({**record('FINDING', target={'records': [self.result['id']]},
                    reason=['INSPECTABILITY_GAP'], fields={'materiality': 'ROUTINE'}),
                    'refs': [{'store': 'LEDGER', 'digest': next(iter(objects)), 'media_type': 'application/json'}]}), self.task)
        self.assertEqual(q['actor'], self.result['actor'])
        got = self.admit(self.signed(self.task, [q], extra={'objects': objects}))
        self.assertIn(q['id'], got.admitted, got)
        self.reading(q)

    def test_a18_6_result_replay_and_concurrent_scheduling_use_ordinary_owners(self):
        from ssds.dispatcher.schedule import issuable
        q = self.request_reading()
        result, got, request, issued = self.reading(q, claim=True, expect=False)
        self.assertIn(result['id'], got.admitted, got)
        before = self.last().position
        replay = self.admit(request)
        self.assertFalse(replay.appended)
        self.assertEqual(self.last().position, before)
        # The issued task is still journaled until its consumer finishes it;
        # the ordinary scheduler permits no second task on that obligation.
        journal = Journal(self.home, 'demo')
        intent, = [t for t in journal.open_tasks() if t['task_id'] == issued.envelope['task_id']]
        from ssds.dispatcher.schedule import Task
        task = Task(intent['task_id'], intent['obligation_id'], 'INVESTIGATE', 'INVESTIGATOR',
                    issued.envelope['contract_revision'])
        allowed, held = issuable((task,), journal.open_tasks())
        self.assertFalse(allowed)
        self.assertTrue(held)
        journal.finished(task.task_id)

    def test_a18_7_later_lineage_conflict_withholds_force_without_reopening_reading(self):
        from unittest import mock
        q = self.request_reading()
        result = self.reading(q)
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        author_session = self.task.attestation['session']
        reader_session = result['binding']['lineage'][0]
        # Control only the Issuer's nondeterministic session-name source.
        # Actual signed, conflicting attestations are retained by Admission;
        # no authorship/coverage/obligation answer is patched or seeded.
        with mock.patch('ssds.dispatcher.issue.secrets.token_hex', return_value=author_session[8:]):
            issued = self.issuer.issue(task_id='later-lineage', obligation_id=self.task.envelope['obligation_id'],
                role=self.task.envelope['role'], contract_revision=self.task.envelope['contract_revision'],
                governs=self.task.envelope['governs'], route='HARNESS', issued_at_position=w.s.n,
                input_sessions=[reader_session])
        report = self.bind(record('FINDING', target={'units': ['plan.work']}, fields={'materiality': 'ROUTINE'}), issued)
        got = self.admit(self.signed(issued, [report]))
        self.assertIn(report['id'], got.admitted, got)
        w = self.gate_workflow()
        self.assertEqual((w.readiness(o).state, w.discharge(o)), ('ANSWERED', 'OPEN'))
        self.assertEqual(w.d.current(result['id']), 2, 'the result itself remains current')
        witness = next(row for row in missing_record_source(w, o.target)['witnesses'] if row['result'] == result['id'])
        self.assertFalse(witness['eligible'], witness)
        self.assertIn('NO_ROUTE', witness['reasons'])
        self.assertEqual(witness['exempt'], [])



@without_inherited
class Prospective(Controls):
    SUBJECT = 'snew'

    def setUp(self):
        from unittest import mock
        from . import _fixtures
        from ._cutover_fixture import CutoverFixture
        from ._cutover4_dispatch_fixture import NESTED
        from .test_lint import item_block
        from .test_gate_source_schema2 import SchemaFixture
        self.INITIAL = NESTED.replace('kind = "D3"', 'kind = "D1"')
        self.MODES = {**self.MODES, 's1': {'mode': 'NATIVE', 'ruleset': 'ssds-rules/4'}}
        self.BLOCK = item_block(kind='AUTHOR', extra_item='authority = "D1"\n',
            write_scope='["ssds.manifest", "s1"]', affected='["ssds.manifest", "s1"]',
            scientific='NOT_APPLIES', o1_verifier='"REVIEW"', secondary='[]', dependencies='{}',
            slots='["claims", "unverified_assumptions", "deviations", "o1_content", "revision_assessments"]')
        self.fixture_objects = stored({'fixture': 'new-subject declaration and source coverage'})
        self.fixture_ref = {'store': 'LEDGER', 'digest': next(iter(self.fixture_objects)), 'media_type': 'application/json'}
        CutoverFixture.setUp(self)
        SchemaFixture.migrate(self)
        patch = mock.patch.object(_fixtures, 'RECORD_SCHEMA', 2)
        patch.start()
        self.addCleanup(patch.stop)
        self.prepare_assessed()

    def prepare_assessed(self, **kw):
        from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
        from .test_gate_source_schema2 import SchemaFixture
        manifest = (self.product / '.ssds/manifest.toml').read_text()
        manifest += '\n[[unit]]\nid = "snew"\npart_of = "s1"\nsubject = true\nkind = "D1"\nscope = [{file = "pkg/a.py"}]\n'
        inv, objects = SchemaFixture.inventory(self)
        self.fixture_objects.update(objects)
        self.prepare_candidate('item', {'.ssds/manifest.toml': manifest, 'pkg/a.py': 'a = 2\n'},
                               {**self.retained_slots(AUTHOR_SLOTS), 'revision_assessments': {'none': 'NONE_MADE'},
                                'missing_records': inv})

    def test_a18_5_prospective_new_subject_request_and_materiality_floor(self):
        from ssds.derivation.reports import Reports
        self.assertNotIn('snew', self.w().s.view.structure.units)
        self.assertIn('snew', self.frame_workflow().s.view.structure.units)
        q = self.request_reading()
        w = self.frame_workflow()
        self.assertEqual(Reports(w).materiality(q['id']), ('MATERIAL', True))
        self.assertEqual(Reports(self.w()).materiality(q['id']), ('MATERIAL', True))
        self.reading(q)


@without_inherited
class NoAuthorProof(Controls):
    def issue_for(self, obligation, contract=None, route='HARNESS', **kwargs):
        if obligation.kind == 'AUTHOR':
            route = 'MANUAL'
        return super().issue_for(obligation, contract, route, **kwargs)

    def test_a18_2_missing_known_author_lineage_waits_and_acknowledgement_does_not_waive_it(self):
        q = self.request_reading()
        w = self.gate_workflow()
        o, = w.of_kind('INVESTIGATE')
        self.assertEqual(w.readiness(o).state, 'WAITING')
        self.assertIn('no recorded session proof', ' '.join(w.readiness(o).waiting_on))
        attention = next(a for a in w.of_kind('HUMAN_ATTENTION') if a.target == {'report': q['id']})
        self.assertIn('no recorded session proof', attention.detail)
        ack = record('HUMAN_DECISION', actor=self.human(), target={'obligation': attention.id}, outcome='ACKNOWLEDGE')
        self.assertIn(ack['id'], self.send_human([ack]).admitted)
        self.assertEqual(self.gate_workflow().readiness(o).state, 'WAITING')


class NoAuthorProofD3(NoAuthorProof):
    DOMAIN = 'D3'


@without_inherited
class OpenAuthorProof(Controls):
    def issue_for(self, obligation, contract=None, route='HARNESS', **kwargs):
        if obligation.kind != 'AUTHOR':
            return super().issue_for(obligation, contract, route, **kwargs)
        self.branches += 1
        w = self.w()
        rendered = Renderer(w, {}, lambda *_: None).brief(obligation)
        issued = self.issuer.issue(task_id=f't-{self.branches}-AUTHOR', obligation_id=obligation.id,
            role=obligation.holder, contract_revision=contract or w.contract_revision(obligation),
            governs={k: v for k, v in rendered.governs.items() if k != 'profile'}, route=route,
            issued_at_position=self.last().position, brief=rendered.text.encode(),
            input_sessions=['session:unavailable-author-input'])
        self.issued = [*getattr(self, 'issued', []), issued]
        return issued

    def test_a18_2_known_author_with_open_recorded_input_closure_has_no_reader_route(self):
        q = self.request_reading()
        w = self.gate_workflow()
        o = next(o for o in w.of_kind('INVESTIGATE') if o.params['request'] == q['id'])
        self.assertEqual(w.readiness(o).state, 'WAITING')
        self.assertIn('known author lineage is open', ' '.join(w.readiness(o).waiting_on))


@without_inherited
class BindingDrift(Controls):
    DOMAIN = 'D3'

    def test_a18_7_null_run_does_not_retarget_changed_content_in_the_same_context(self):
        from ._fixtures import commit
        q = self.request_reading()
        bound = self.gate_workflow().coverage_requests.parsed[q['id']][0]
        self.assertIsNone(bound.run)
        (self.product / 'pkg/new.py').write_text('new = 1\n')
        moved = commit(self.product, 'unrelated addition inside the requested subject')
        request = self.request([], base_position=self.last().position)
        request['binding'] = {'human': {'actor': self.human(),
                            'signature': sshsig(self.private, request_message(request))}}
        self.admission.admit(request, moved)
        w = self.gate_workflow()
        self.assertNotEqual(w._triple('s1'), bound.target)
        self.assertFalse(bound.applies(w.s))
        self.assertNotIn(bound.obligation.id, {o.id for o in w.of_kind('INVESTIGATE')})

    def test_a18_5_request_diagnostic_when_the_named_frame_no_longer_exists(self):
        from ._fixtures import commit
        value = self.valid_value()
        (self.product / 'pkg/a.py').write_text('conflict = 3\n')
        moved = commit(self.product, 'conflicting foreign observation')
        request = self.request([], base_position=self.last().position)
        request['binding'] = {'human': {'actor': self.human(),
                            'signature': sshsig(self.private, request_message(request))}}
        self.admission.admit(request, moved)
        q, _, _ = self.submit_q(value)
        w = self.w()
        self.assertFalse([o for o in w.of_kind('INVESTIGATE') if o.params.get('request') == q['id']])
        self.assertIn('requested frame does not exist', w.coverage_requests.parsed[q['id']][1])
