"""A05-A08 code-free S3 checks with actual native review task issuance and retention."""
from dataclasses import replace
from ssds.derivation import Workflow, derive, missing_record_source as missing_records
from ssds.derivation.missing_records import inventory
from ssds.derivation.frames import frame_state
from ssds.derivation import State, Support
from ssds.ledger.read import with_id
from ._fixtures import record
from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from .test_gate_source_schema2 import SchemaFixture, at_schema
from .test_admission_requests import stored


class ClearanceFixture(Cutover4DispatchFixture):
    DOMAIN = 'D1'
    GATES = ('ordinary',)

    def extra_policy(self):
        return super().extra_policy() + f'owner = "{self.human()}"\n'

    def setUp(self):
        self.fixture_objects = stored({'fixture': 'retained review and author rationale'})
        self.fixture_ref = {'store': 'LEDGER', 'digest': next(iter(self.fixture_objects)),
                            'media_type': 'application/json'}
        super().setUp()
        # Expand only this test composition's enumerated record surface. The
        # real Admission, task/auth/contract/currentness and F1 owners are unchanged.
        self.admission = replace(self.admission, entry_policy=None)
        self.prepare_assessed(changed=True, assessment="none")
        self.cutover()
        SchemaFixture.migrate(self)

    def request(self, records, **overrides):
        request = super().request(records, **overrides)
        request['objects'] = {**self.fixture_objects, **request.get('objects', {})}
        return request

    def retained_slots(self, value):
        if isinstance(value, dict):
            if value.get('store') == 'HOME':
                return dict(self.fixture_ref)
            return {key: self.retained_slots(item) for key, item in value.items()}
        if isinstance(value, list):
            return [self.retained_slots(item) for item in value]
        return value

    def submission(self, issued, files=None, slots=None):
        result, x = super().submission(issued, files, self.retained_slots(slots))
        result = with_id({**result, 'refs': [*result['refs'], self.fixture_ref]})
        return result, x

    def dependent_issue(self, input_sessions=(), route='HARNESS'):
        """Real ready task/brief and Issuer, with its supported lineage inputs."""
        from ssds.dispatcher import brief_for
        from ssds.dispatcher.journal import Journal
        from ssds.dispatcher.schedule import ready, issuable
        from ssds.interface.render import Renderer
        chain = self.admission.chain()
        held = self.admission.qualification(chain)
        journal = Journal(self.home, 'demo')
        tasks, _ = issuable(ready(chain, self.trees, held, self.graph, self.admission.parents,
                                 frame=self.x), journal.open_tasks())
        task = next(t for t in tasks if t.kind == 'REVIEW_REVISION')
        text = brief_for(chain, self.trees, held, task, route, lambda *_: None,
                         self.graph, self.admission.parents, frame=self.x)
        w = self.frame_workflow()
        o = next(o for o in w.obligations if o.id == task.obligation_id)
        governs = Renderer(w, {}, lambda *_: None).governs(o)
        journal.intent(task.task_id, task.obligation_id, held.head, held.head_digest, task.surfaces, task.plan)
        issued = self.issuer.issue(task_id=task.task_id, obligation_id=task.obligation_id, role=task.holder,
                                  contract_revision=task.contract_revision, governs=governs, route=route,
                                  issued_at_position=held.head, brief=text, input_sessions=input_sessions)
        journal.issued(task.task_id, issued.binding())
        journal.handed(task.task_id)
        return issued

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        bound = super().bind(rec, issued, keep_id, keep_actor)
        if issued.attestation and issued.envelope.get('input_sessions'):
            from ssds.admission.authenticate import lineage_closure, stored_attestations
            s = self.w().s
            bindings = {(s.record(r).get('binding') or {}).get('envelope') for r in s.records}
            bindings.discard(None)
            lineage = lineage_closure(issued.attestation['session'], issued.attestation['input_sessions'],
                                      stored_attestations(s.h.objects, bindings))
            bound = with_id({**bound, 'binding': {**bound['binding'], 'lineage': lineage}})
        return bound

    def target(self):
        s = self.frame_workflow().s
        return dict(zip(('subject', 'scope_id', 'rev'), s.subject_triple('s1')))

    def source(self):
        return missing_records(self.frame_workflow(), self.target())

    def typed(self, *, examined=(), entries=(), resolutions=(), state='COMPLETE'):
        inv, objects = SchemaFixture.inventory(self, state)
        inv['coverage']['examined'] = list(examined)
        inv['entries'], inv['resolutions'] = list(entries), list(resolutions)
        return inv, objects

    def review_return(self, issued, inv, objects, *, passing=False, outcome='COMPLETE'):
        result = self.revising_result(issued)
        slots = {**self.retained_slots(result['fields']['slots']), 'missing_records': inv}
        if outcome == 'BLOCKED':
            slots['revision_assessments'] = {'none': 'NONE_MADE'}
        result = at_schema({**result, 'outcome': outcome, 'fields': {'slots': slots},
                            'refs': [*result['refs'], self.fixture_ref]})
        records = [result]
        review = None
        if passing:
            review = at_schema(self.bind(record('REVIEW', target=self.target(), outcome='PASS',
                              frame={'transformation': self.x}, basis=[{'mode': 'content',
                              'target': {'unit': 's1', 'rev': self.target()['rev']}, 'class': 'EXACT'}]), issued))
            records.append(review)
        got = self.admit(self.signed(issued, records, extra={'objects': self.fixture_objects | objects}))
        self.assertTrue({r['id'] for r in records} <= set(got.admitted), got)
        from ssds.dispatcher.journal import Journal
        Journal(self.home, 'demo').finished(issued.envelope['task_id'])
        return result, review

    def raise_root(self, classification='BLOCKER'):
        (_, issued, _) = self.dispatch()
        inv, objects = self.typed(state="UNKNOWN")
        reason = inv['coverage']['basis']
        # Use the real already-admitted author result as the expected-artifact anchor.
        inv['entries'] = [{'id': 'missing', 'targets': [self.target()],
                          'missing': {'expected': {'anchor': {'record': self.result['id']},
                                                  'locator': reason, 'digest': None}},
                          'class': classification, 'reason': reason, 'continuation': None}]
        result, _ = self.review_return(issued, inv, objects, outcome='BLOCKED')
        return {'result': result['id'], 'entry': 'missing'}, result

    def resolution(self, root, *, action='RECLASSIFY', classification='NON_MATERIAL_LIMITATION', replaces=(), ident='r'):
        inv, objects = self.typed()
        value = {'id': ident, 'gap': root, 'target': self.target(), 'action': action,
                 'evidence': [self.result['id']], 'reason': inv['coverage']['basis'], 'replaces': list(replaces)}
        if action == 'RECLASSIFY':
            value['class'] = classification
        return value, objects


class NativeClearance(ClearanceFixture):
    def test_a06_actual_independent_subject_review_resolves_only_named_root(self):
        root, original = self.raise_root()
        (_, issued, _) = self.dispatch()
        value, objects = self.resolution(root)
        inv, more = self.typed(resolutions=[value])
        result, review = self.review_return(issued, inv, objects | more, passing=True)
        source = self.source()
        row = next(r for r in source['roots'] if r['gap'] == root)
        self.assertEqual((row['state'], row['applicability'], row['effective_class']),
                         ('OPEN', 'DIRECT', 'NON_MATERIAL_LIMITATION'), source['dispositions'])
        disposition = next(d for d in source['dispositions'] if d['ref'] == {'result': result['id'], 'resolution': 'r'})
        self.assertEqual((disposition['effective'], disposition['route'], disposition['supporting_record'], disposition['reasons']),
                         (True, 'REVIEW', review['id'], []))
        self.assertNotEqual(original['actor'], result['actor'])


class Coverage(ClearanceFixture):
    def test_a05_actual_review_witness_covers_prefix_but_keeps_its_gap(self):
        root, _ = self.raise_root()
        before = self.source()
        self.assertEqual(before['coverage']['state'], 'UNKNOWN')
        (_, issued, _) = self.dispatch()
        inv, objects = self.typed(examined=[row['source'] for row in before['sources']])
        result, review = self.review_return(issued, inv, objects, passing=True)
        source = self.source()
        witness = next(w for w in source['witnesses'] if w['result'] == result['id'])
        self.assertTrue(witness['eligible'], witness)
        self.assertEqual(source['coverage']['state'], 'COMPLETE', source['coverage'])
        self.assertEqual(source['coverage']['unexamined'], [])
        self.assertEqual(set(map(str, witness['exempt'])), set(map(str, [
            {'record': result['id']}, {'record': review['id']}, {'task': issued.envelope['task_id']}])) )
        row = next(r for r in source['roots'] if r['gap'] == root)
        self.assertEqual((row['state'], row['effective_class']), ('OPEN', 'BLOCKER'))
        report = at_schema(record('FINDING', target={'units': ['s1']}, actor=self.human(),
                                  frame={'transformation': self.x}, fields={'materiality': 'ROUTINE'}))
        self.assertIn(report['id'], self.by_human(report).admitted)
        changed = self.source()
        self.assertEqual(changed['coverage']['state'], 'PARTIAL')
        self.assertIn({'record': report['id']}, changed['coverage']['unexamined'])
        self.assertNotIn({'record': report['id']}, witness['exempt'])

    def test_a05_two_issued_review_witnesses_jointly_cover(self):
        root, _ = self.raise_root()
        before = self.source()
        population = [row['source'] for row in before['sources']]
        first_examined = population[::2]
        _, first_issue, _ = self.dispatch()
        inv, objects = self.typed(examined=first_examined)
        first, _ = self.review_return(first_issue, inv, objects, outcome='BLOCKED')
        middle = self.source()
        self.assertNotEqual(middle['coverage']['state'], 'COMPLETE')
        self.assertTrue(next(w for w in middle['witnesses'] if w['result'] == first['id'])['eligible'])
        remaining = [row['source'] for row in middle['sources'] if row['source'] not in first_examined]
        _, second_issue, _ = self.dispatch()
        inv, objects = self.typed(examined=remaining)
        second, _ = self.review_return(second_issue, inv, objects, outcome='BLOCKED')
        final = self.source()
        eligible = [w['result'] for w in final['witnesses'] if w['eligible']]
        self.assertEqual(set(eligible), {first['id'], second['id']})
        self.assertEqual(final['coverage']['state'], 'COMPLETE', final['coverage'])
        self.assertEqual(next(r for r in final['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')


class HumanClearance(ClearanceFixture):
    def send_human(self, records, objects=None, actor=None, private=None):
        from ssds.admission.request import request_message
        from ._fixtures import sshsig
        request = self.request(records, base_position=self.last().position)
        request['objects'] = self.fixture_objects | (objects or {})
        request['binding'] = {'human': {'actor': actor or self.human(),
                                      'signature': sshsig(private or self.private, request_message(request))}}
        return self.admit(request)

    def answer(self, root, resolution, *, attest=True, actor=None, private=None, extra_objects=None):
        self.notes += 1
        question_objects = stored({'kind': 'MISSING_RECORD_QUESTION', 'version': 1,
                                   'target': self.target(), 'gaps': [root]})
        question = with_id({**at_schema(record('HUMAN_QUESTION', target={'units': [self.target()['subject']]}, actor=self.human(),
                                              fields={'materiality': 'ROUTINE'}, reason=['DECISION_NEEDED'])),
                            'refs': [{'store': 'LEDGER', 'digest': next(iter(question_objects)),
                                      'media_type': 'application/json'}], 'provenance': {'attempt': self.notes}})
        self.assertIn(question['id'], self.send_human([question], question_objects).admitted)
        w = self.w()
        attention = next(o for o in w.of_kind('HUMAN_ATTENTION') if o.target.get('report') == question['id'])
        answer_objects = stored({'kind': 'MISSING_RECORD_DISPOSITION', 'version': 1,
                                 'target': self.target(), 'resolutions': [resolution]})
        answer = at_schema(record('HUMAN_DECISION', target={'obligation': attention.id}, actor=actor or self.human(),
                                  outcome='ANSWER', fields={'content_ref': {'digest': next(iter(answer_objects))}}))
        records = [answer]
        if attest:
            records.append(at_schema(record('NON_AUTHORSHIP_ATTESTATION', target={'record': answer['id']},
                                            actor=actor or self.human(), outcome='NOT_AUTHOR')))
        got = self.send_human(records, answer_objects | (extra_objects or {}), actor, private)
        self.assertIn(answer['id'], got.admitted, got)
        return answer

    def test_a07_owner_can_clear_after_review_closes_without_reopening_it(self):
        root, _ = self.raise_root()
        _, issued, _ = self.dispatch()
        inv, objects = self.typed()
        self.review_return(issued, inv, objects, passing=True)
        self.assertFalse(self.frame_workflow().of_kind('REVIEW_REVISION'))
        value, _ = self.resolution(root, action='NOT_APPLICABLE')
        answer = self.answer(root, value)
        source = self.source()
        row = next(r for r in source['roots'] if r['gap'] == root)
        self.assertEqual((row['state'], row['applicability'], row['effective_class']),
                         ('RESOLVED', 'NOT_APPLICABLE', None), source['dispositions'])
        self.assertFalse(self.frame_workflow().of_kind('REVIEW_REVISION'))
        human = next(d for d in source['dispositions'] if d['ref'] == {'answer': answer['id'], 'resolution': 'r'})
        self.assertEqual((human['effective'], human['route'], human['reasons']), (True, 'HUMAN', []))

    def test_a07_holder_or_unknown_authorship_without_attestation_does_not_clear(self):
        from ssds.ledger.read import human_key_id
        root, _ = self.raise_root()
        value, _ = self.resolution(root, action='NOT_APPLICABLE')
        no_attestation = self.answer(root, value, attest=False)
        other = self.answer(root, value, actor=human_key_id(self.public_b), private=self.private_b)
        source = self.source()
        for rid, reason in ((no_attestation['id'], 'NONINDEPENDENT_SUBJECT'),
                            (other['id'], 'UNAUTHORIZED_HUMAN')):
            row = next(d for d in source['dispositions'] if d['ref']['answer'] == rid)
            self.assertFalse(row['effective'], row)
            self.assertIn(reason, row['reasons'])
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')


class Conflicts(ClearanceFixture):
    send_human = HumanClearance.send_human
    answer = HumanClearance.answer

    def cover(self):
        _, issued, _ = self.dispatch()
        inv, objects = self.typed(examined=[r['source'] for r in self.source()['sources']])
        self.review_return(issued, inv, objects, outcome='BLOCKED')
        return self.source()

    def conflict(self, classification, reverse=False):
        root, _ = self.raise_root(classification)
        reclassify, _ = self.resolution(root)
        recovered, _ = self.resolution(root, action='RECOVERED')
        values = (recovered, reclassify) if reverse else (reclassify, recovered)
        tips = [self.answer(root, value) for value in values]
        source = self.cover()
        row = next(r for r in source['roots'] if r['gap'] == root)
        self.assertEqual((row['state'], row['applicability'], row['effective_class']),
                         ('CONFLICT', 'DIRECT', classification), source['dispositions'])
        self.assertEqual(len(row['tips']), 2)
        self.assertEqual(source['coverage']['unexamined'], [])
        self.assertEqual(source['coverage']['unavailable'], [])
        self.assertEqual(source['coverage']['state'], 'UNKNOWN')
        refs = [{'answer': a['id'], 'resolution': 'r'} for a in tips]
        reconciled, _ = self.resolution(root, action='NOT_APPLICABLE', replaces=refs)
        answer = self.answer(root, reconciled)
        source = self.cover()
        row = next(r for r in source['roots'] if r['gap'] == root)
        self.assertEqual((row['state'], row['applicability'], row['effective_class']),
                         ('RESOLVED', 'NOT_APPLICABLE', None), source['dispositions'])
        self.assertEqual(row['tips'], [{'answer': answer['id'], 'resolution': 'r'}])
        self.assertEqual(len(row['history']), 3)
        self.assertEqual(source['coverage']['state'], 'COMPLETE', source['coverage'])
        # A real blocking challenge withholds the permissive successor and
        # exposes both still-effective old tips; withdrawing it restores relief.
        challenge = at_schema(record('CHALLENGE', target={'record': answer['id']}, actor=self.human(),
                         fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'}))
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        row = next(r for r in self.source()['roots'] if r['gap'] == root)
        self.assertEqual((row['state'], row['effective_class'], len(row['tips'])), ('CONFLICT', classification, 2))
        withdrawal = at_schema(record('WITHDRAWAL', target={'record': challenge['id']}, actor=self.human()))
        self.assertIn(withdrawal['id'], self.send_human([withdrawal]).admitted)
        self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['state'], 'RESOLVED')

    def test_a08_blocking_conflict_reconcile_and_ineffective_successor(self):
        self.conflict('BLOCKER')

    def test_a08_benign_conflict_requires_unknown_and_order_never_wins(self):
        self.conflict('NON_MATERIAL_LIMITATION', reverse=True)


class CarryClearance(SchemaFixture):
    send_human = HumanClearance.send_human
    answer = HumanClearance.answer
    target = SchemaFixture.triple
    w = SchemaFixture.workflow

    def holder_policy(self):
        return super().holder_policy() + f'owner = "{self.human()}"\n'

    def last(self):
        return self.entries()[-1]

    def setUp(self):
        super().setUp()
        self.notes, self.fixture_objects = 0, {}
        self.migrate()

    def test_a08_carry_reclassification_and_inapplicability_are_target_local(self):
        from ._fixtures import commit
        first, _ = self.add_root('NON_MATERIAL_LIMITATION')
        second, _ = self.add_root('BLOCKER')
        old = self.triple()
        self.admission = replace(self.admission, product=self.product)
        path = self.product / 'guide.md'
        path.write_text(path.read_text() + '\nNew target with explicit old-root screening.\n')
        self.baseline = commit(self.product, 'target-local carry fixture')
        self.admission.admit(self.human_request([]), self.baseline)
        new = self.triple()
        value, objects = self.inventory()
        resolution = {'id': 'screen', 'gap': first, 'target': new, 'action': 'RECLASSIFY', 'class': 'BLOCKER',
                      'evidence': [first['result']], 'reason': value['coverage']['basis'], 'replaces': []}
        answer = self.answer(first, resolution, extra_objects=objects)
        source = missing_records(self.workflow(), new)
        roots = {r['gap']['result']: r for r in source['roots']}
        self.assertEqual((roots[first['result']]['state'], roots[first['result']]['applicability'],
                          roots[first['result']]['effective_class']), ('OPEN', 'DIRECT', 'BLOCKER'), source['dispositions'])
        self.assertEqual((roots[second['result']]['state'], roots[second['result']]['applicability'],
                          roots[second['result']]['effective_class']), ('CARRY', 'CARRY', None))
        clear = {k: v for k, v in resolution.items() if k != 'class'}
        clear.update(action='NOT_APPLICABLE', replaces=[{'answer': answer['id'], 'resolution': 'screen'}])
        self.answer(first, clear)
        source = missing_records(self.workflow(), new)
        first_row = next(r for r in source['roots'] if r['gap'] == first)
        self.assertEqual((first_row['state'], first_row['applicability'], first_row['effective_class']),
                         ('RESOLVED', 'NOT_APPLICABLE', None))
        self.assertEqual(source['coverage']['state'], 'UNKNOWN')
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == second)['state'], 'CARRY')
        old_source = missing_records(self.workflow(), old)
        old_row = next(r for r in old_source['roots'] if r['gap'] == first)
        self.assertEqual((old_row['state'], old_row['effective_class']), ('OPEN', 'NON_MATERIAL_LIMITATION'))


class ReviewNegatives(ClearanceFixture):
    send_human = HumanClearance.send_human

    def test_a06_fresh_execution_with_asserter_input_lineage_has_no_relief(self):
        root, original = self.raise_root()
        issued = self.dependent_issue(original['binding']['lineage'])
        value, objects = self.resolution(root)
        inv, more = self.typed(resolutions=[value])
        result, review = self.review_return(issued, inv, objects | more, passing=True)
        w = self.frame_workflow()
        self.assertFalse(w.d.j.nonind(review['id']), 'ordinary subject independence is a positive control')
        self.assertTrue(w.d.j.independent_of_subject(review['id'], self.target()))
        self.assertNotEqual(original['binding']['task'], issued.envelope['task_id'])
        self.assertTrue(set(original['binding']['lineage']) <= set(result['binding']['lineage']))
        source = self.source()
        row = next(d for d in source['dispositions'] if d['ref'] == {'result': result['id'], 'resolution': 'r'})
        self.assertFalse(row['effective'])
        self.assertIn('NONINDEPENDENT_ASSERTER', row['reasons'])
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')

    def test_a06_work_review_and_empty_later_result_cannot_clear(self):
        root, _ = self.raise_root()
        _, issued, _ = self.dispatch()
        value, objects = self.resolution(root, action='NOT_APPLICABLE')
        inv, more = self.typed(resolutions=[value])
        result, _ = self.review_return(issued, inv, objects | more, outcome='BLOCKED')
        frame = self.frame()
        basis = [{'mode': 'content', 'target': {'unit': self.item, 'rev': self.w().s.cur(self.item)}, 'class': 'EXACT'}]
        basis += [{'mode': 'content', 'target': {'unit': u, 'rev': frame.candidate_rev(u)}, 'class': 'EXACT'}
                  for u in sorted(frame.changed)]
        work = at_schema(record('REVIEW', target={'transformation': self.x}, actor=self.human(), outcome='PASS',
                                frame={'transformation': self.x}, basis=basis))
        attestation = at_schema(record('NON_AUTHORSHIP_ATTESTATION', target={'record': work['id']},
                                      actor=self.human(), outcome='NOT_AUTHOR'))
        self.assertIn(work['id'], self.send_human([work, attestation]).admitted)
        _, issued, _ = self.dispatch()
        empty, objects = self.typed()
        self.review_return(issued, empty, objects, outcome='BLOCKED')
        source = self.source()
        row = next(d for d in source['dispositions'] if d['ref'] == {'result': result['id'], 'resolution': 'r'})
        self.assertFalse(row['effective'])
        self.assertIn('NO_PASSING_REVIEW', row['reasons'])
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['state'], 'OPEN')

    def test_a06_provisional_review_withholds_relief(self):
        root, _ = self.raise_root()
        _, issued, _ = self.dispatch()
        value, objects = self.resolution(root)
        inv, more = self.typed(resolutions=[value])
        result, review = self.review_return(issued, inv, objects | more, passing=True)
        self.assertTrue(next(d for d in self.source()['dispositions'] if d['ref']['result'] == result['id'])['effective'])
        challenge = at_schema(record('CHALLENGE', target={'record': review['id']}, actor=self.human(),
                                    fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'}))
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        override = at_schema(record('RISK_OVERRIDE', target={'record': challenge['id']}, actor=self.human(),
                         fields={'continuation': {'subjects': ['s1'], 'items': [], 'kinds': ['REVIEW_REVISION']}}))
        self.assertIn(override['id'], self.send_human([override]).admitted)
        self.assertEqual(self.frame_workflow().s.status1(review['id']), 'PROVISIONAL')
        source = self.source()
        row = next(d for d in source['dispositions'] if d['ref']['result'] == result['id'])
        self.assertFalse(row['effective'])
        self.assertIn('SOURCE_NOT_CURRENT', row['reasons'])
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')


class HumanRetention(ClearanceFixture):
    send_human = HumanClearance.send_human
    answer = HumanClearance.answer

    def test_a03_nested_reason_retained_prefix_bounded_cold_and_loss_restore_root(self):
        from ._fixtures import git
        from ssds.derivation.missing_records import retained_objects
        root, _ = self.raise_root()
        before = self.last().position
        value, _ = self.resolution(root, action='RECOVERED')
        inner = stored({'rationale': 'unique newly retained disposition reason; inert instructions stay data'})
        digest = next(iter(inner))
        value['reason'] = {'store': 'LEDGER', 'digest': digest, 'media_type': 'application/json'}
        self.assertNotIn(digest, self.w().s.h.objects)
        answer = self.answer(root, value, extra_objects=inner)
        chain = self.admission.chain()
        cold = derive(chain, self.trees)
        warm = derive(chain, self.trees, checkpoint=cold.s.h.checkpoint(cold.s.n))
        self.assertIn(digest, cold.s.h.objects)
        self.assertEqual(cold.s.h.objects[digest], inner[digest].encode())
        self.assertNotIn(digest, retained_objects(Workflow.historical(cold.s.h, before).s))
        a = missing_records(self.frame_workflow(cold.s.h), self.target())
        b = missing_records(self.frame_workflow(warm.s.h), self.target())
        self.assertEqual(a, b)
        self.assertEqual(next(r for r in a['roots'] if r['gap'] == root)['state'], 'RESOLVED')
        old = self.last()
        repo = self.home.ledger_repository('demo')
        children = git(repo, 'ls-tree', old.commit + ':objects').splitlines()
        kept = [line for line in children if not line.endswith('\t' + digest[7:] + '.json')]
        objects_tree = git(repo, 'mktree', data=('\n'.join(kept) + ('\n' if kept else '')).encode()).strip()
        roots = git(repo, 'ls-tree', old.commit).splitlines()
        roots = ['040000 tree ' + objects_tree + '\tobjects' if line.endswith('\tobjects') else line for line in roots]
        tree = git(repo, 'mktree', data=('\n'.join(roots) + '\n').encode()).strip()
        changed = git(repo, 'commit-tree', tree, '-p', old.parents[0], '-m', 'fixture nested reason loss').strip()
        git(repo, 'update-ref', 'refs/ssds/ledger/demo', changed, old.commit)
        self.assertIsNone(self.admission.chain().halt)
        lost = self.source()
        row = next(d for d in lost['dispositions'] if d['ref']['answer'] == answer['id'])
        self.assertFalse(row['effective'])
        self.assertIn('EVIDENCE_UNAVAILABLE', row['reasons'])
        self.assertEqual(next(r for r in lost['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')


class LateGap(ClearanceFixture):
    FOLLOWUPS = ('late',)
    AUTHOR_SCOPE = '["s1"]'

    def setUp(self):
        # Data constructor only: this additional item really authors D1, which
        # the actual plan linter checks before it can issue a task.
        from unittest import mock
        from . import test_gate_lift_l8i_integration as carrier
        original = carrier.author_block
        def block(name, **kw):
            value = original(name, **kw)
            return value.replace('authority = "D3"', 'authority = "D1"\ngates = ["ordinary"]')\
                .replace('"o1_content"]', '"o1_content", "revision_assessments"]') if name == 'late' else value
        with mock.patch.object(carrier, 'author_block', block):
            super().setUp()
    send_human = HumanClearance.send_human
    answer = HumanClearance.answer

    def test_a07_late_implementer_gap_after_answered_review_uses_owner_route(self):
        _, issued, _ = self.dispatch()
        inv, objects = self.typed()
        reviewed, _ = self.review_return(issued, inv, objects, passing=True)
        w = self.frame_workflow()
        self.assertFalse(w.of_kind('REVIEW_REVISION'))
        acceptance = at_schema(self.plan_acceptance(items=[{'unit': i.unit, 'rev': w.s.cur(i.unit)} for i in w.items.all]))
        attestation = at_schema(record('NON_AUTHORSHIP_ATTESTATION', target={'record': acceptance['id']},
                                      actor=self.human(), outcome='NOT_AUTHOR'))
        self.assertIn(acceptance['id'], self.send_human([acceptance, attestation]).admitted)
        w = self.frame_workflow()
        late = next(i.obligation for i in w.items.all if i.unit == 'plan.work.late')
        self.assertTrue(w.readiness(late).state.startswith('READY'),
                        (w.readiness(late), w.covered('plan.work.late'), w.s.plans.item_lint('plan.work.late')))
        issued = self.issue_for(late)
        inv, objects = self.typed(state='UNKNOWN')
        inv['entries'] = [{'id': 'late', 'targets': [self.target()],
                          'missing': {'expected': {'anchor': {'record': reviewed['id']},
                                      'locator': inv['coverage']['basis'], 'digest': None}},
                          'class': 'BLOCKER', 'reason': inv['coverage']['basis'], 'continuation': None}]
        slots = {name: {'none': 'NONE_FOUND'} for name in w.briefing.owed_slots(late)}
        slots['missing_records'] = inv
        result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                      outcome='BLOCKED', frame={'transformation': self.x},
                                      fields={'slots': slots}), issued))
        got = self.admit(self.signed(issued, [result], extra={'objects': objects}))
        self.assertIn(result['id'], got.admitted, got)
        root = {'result': result['id'], 'entry': 'late'}
        self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')
        self.assertFalse(self.frame_workflow().of_kind('REVIEW_REVISION'))
        resolution, _ = self.resolution(root, action='NOT_APPLICABLE')
        self.answer(root, resolution)
        self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['state'], 'RESOLVED')
        self.assertFalse(self.frame_workflow().of_kind('REVIEW_REVISION'))


class SourceNegatives(ClearanceFixture):
    send_human = HumanClearance.send_human

    def test_a04_cancelled_task_report_is_still_a_source_without_an_invented_result(self):
        from ssds.dispatcher.journal import Journal
        _, issued, _ = self.dispatch()
        report = at_schema(self.bind(record('FINDING', target={'units': ['s1']},
                                     frame={'transformation': self.x}, fields={'materiality': 'ROUTINE'}), issued))
        got = self.admit(self.signed(issued, [report]))
        self.assertIn(report['id'], got.admitted, got)
        # Local task cancellation ends its journal lifetime, not its admitted report.
        Journal(self.home, 'demo').finished(issued.envelope['task_id'])
        source = self.source()
        population = [r['source'] for r in source['sources']]
        self.assertIn({'record': report['id']}, population)
        self.assertIn({'task': issued.envelope['task_id']}, population)
        self.assertFalse(any(r['task'] == issued.envelope['task_id'] for r in source['inventories']))
        self.assertEqual(source['coverage']['state'], 'UNKNOWN')

    def test_a05_co_submitted_reference_refuses_result_without_exempting_the_report(self):
        root, _ = self.raise_root()
        _, issued, _ = self.dispatch()
        report = at_schema(self.bind(record('FINDING', target={'units': ['s1']},
                                     frame={'transformation': self.x}, fields={'materiality': 'ROUTINE'}), issued))
        inv, objects = self.typed(examined=[{'record': report['id']}])
        raw = self.revising_result(issued)
        slots = {**self.retained_slots(raw['fields']['slots']), 'missing_records': inv}
        result = at_schema({**raw, 'fields': {'slots': slots}, 'refs': [self.fixture_ref]})
        got = self.admit(self.signed(issued, [result, report], extra={'objects': self.fixture_objects | objects}))
        self.assertEqual(dict(got.refused)[result['id']], ('REF_RECORD',))
        self.assertIn(report['id'], got.admitted)
        source = self.source()
        self.assertNotIn(result['id'], [w['result'] for w in source['witnesses']])
        self.assertIn({'record': report['id']}, source['coverage']['unexamined'])
        self.assertFalse(any(w['exempt'] for w in source['witnesses']))
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')

    def test_a05_own_unadmitted_task_citation_is_not_an_earlier_source(self):
        _, issued, _ = self.dispatch()
        inv, objects = self.typed(examined=[{'task': issued.envelope['task_id']}])
        raw = self.revising_result(issued)
        slots = {**self.retained_slots(raw['fields']['slots']), 'missing_records': inv}
        result = at_schema({**raw, 'fields': {'slots': slots}, 'refs': [self.fixture_ref]})
        got = self.admit(self.signed(issued, [result], extra={'objects': self.fixture_objects | objects}))
        self.assertEqual(dict(got.refused)[result['id']], ('REF_EXECUTION',))
        self.assertNotIn(result['id'], got.admitted)

    def test_a05_earlier_gate_and_core_are_not_hidden_by_request_exemption(self):
        root, _ = self.raise_root()
        objects = stored({'fixture': 'retained earlier gate data, not a coverage witness'})
        gate = at_schema(record('GATE_DECISION', actor=self.human(), frame={'transformation': self.x},
                                target={'gate': 'ordinary', 'subject': self.target(), 'core': next(iter(objects))},
                                outcome='REJECT', fields={'adequacy': 'ADEQUATE', 'qualification': 'UNQUALIFIED'}))
        self.assertIn(gate['id'], self.send_human([gate], objects).admitted)
        self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')
        _, issued, _ = self.dispatch()
        examined = [r['source'] for r in self.source()['sources'] if r['source'] != {'record': gate['id']}]
        obligation = {'obligation': issued.envelope['obligation_id']}
        if obligation not in examined:
            examined.append(obligation)
        inv, content = self.typed(examined=examined)
        result, _ = self.review_return(issued, inv, content, outcome='BLOCKED')
        source = self.source()
        witness = next(w for w in source['witnesses'] if w['result'] == result['id'])
        self.assertTrue(witness['eligible'], witness)
        self.assertNotIn({'record': gate['id']}, witness['exempt'])
        self.assertIn({'record': gate['id']}, source['coverage']['unexamined'])
        self.assertNotEqual(source['coverage']['state'], 'COMPLETE')

    def test_a04_a07_blocked_provisional_root_and_non_answer_human_events_never_clear(self):
        root, result = self.raise_root()
        challenge = at_schema(record('CHALLENGE', target={'record': result['id']}, actor=self.human(),
                                    fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'}))
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        self.assertEqual(self.frame_workflow().s.status1(result['id']), 'BLOCKED')
        self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')
        override = at_schema(record('RISK_OVERRIDE', target={'record': challenge['id']}, actor=self.human(),
                         fields={'continuation': {'subjects': ['s1'], 'items': [], 'kinds': ['REVIEW_REVISION']}}))
        self.assertIn(override['id'], self.send_human([override]).admitted)
        self.assertEqual(self.frame_workflow().s.status1(result['id']), 'PROVISIONAL')
        question_objects = stored({'kind': 'MISSING_RECORD_QUESTION', 'version': 1,
                                   'target': self.target(), 'gaps': [root]})
        question = with_id({**at_schema(record('HUMAN_QUESTION', target={'units': ['s1']}, actor=self.human(),
                                              fields={'materiality': 'ROUTINE'})),
                           'refs': [{'store': 'LEDGER', 'digest': next(iter(question_objects)), 'media_type': 'application/json'}]})
        self.assertIn(question['id'], self.send_human([question], question_objects).admitted)
        attention = next(o for o in self.w().of_kind('HUMAN_ATTENTION') if o.target.get('report') == question['id'])
        for outcome in ('ACKNOWLEDGE', 'REDIRECT'):
            decision = at_schema(record('HUMAN_DECISION', target={'obligation': attention.id},
                                        actor=self.human(), outcome=outcome))
            got = self.send_human([decision])
            self.assertIn('OBLIGATION_OUTCOME_INVALID', dict(got.refused)[decision['id']])
        row = next(r for r in self.source()['roots'] if r['gap'] == root)
        self.assertEqual((row['state'], row['effective_class']), ('OPEN', 'BLOCKER'))
        self.assertEqual(self.source()['dispositions'], [])


class RevalidationCoverage(ClearanceFixture):
    send_human = HumanClearance.send_human

    def test_a06_a08_revocation_restores_root_without_inventing_a_revalidation(self):
        root, _ = self.raise_root()
        _, issued, _ = self.dispatch()
        value, objects = self.resolution(root, action='NOT_APPLICABLE')
        inv, more = self.typed(resolutions=[value])
        result, review = self.review_return(issued, inv, objects | more, passing=True)
        self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['state'], 'RESOLVED')
        challenge = at_schema(record('CHALLENGE', target={'record': review['id']}, actor=self.human(),
                       fields={'blocking': True, 'serious': False, 'inquiry': 'CONFIRMATORY'}))
        self.assertIn(challenge['id'], self.send_human([challenge]).admitted)
        upheld = at_schema(record('ADJUDICATION', target={'record': challenge['id']},
                                  outcome='UPHELD', actor=self.human()))
        attested = at_schema(record('NON_AUTHORSHIP_ATTESTATION', target={'record': upheld['id']},
                                   outcome='NOT_AUTHOR', actor=self.human()))
        self.assertIn(upheld['id'], self.send_human([upheld, attested]).admitted)
        self.assertEqual(self.frame_workflow().s.status1(review['id']), 'REVOKED')
        source = self.source()
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')
        w = self.frame_workflow()
        routes = [o for o in w.of_kind('REVALIDATE') if o.target == {'record': review['id']}]
        # The existing scheduler does not synthesize subject-review recovery
        # from a revoked REVIEW_REVISION judgment. A14 permits revalidation only
        # when its original owner actually offers one; leave the visible wait.
        self.assertEqual(routes, [])
        self.assertFalse(next(d for d in source['dispositions']
                              if d['ref'] == {'result': result['id'], 'resolution': 'r'})['effective'])

    def test_a06_unknown_agent_lineage_has_no_clearance_or_exemption(self):
        root, _ = self.raise_root()
        issued = self.dependent_issue(route='MANUAL')
        value, objects = self.resolution(root)
        inv, more = self.typed(resolutions=[value])
        result, _ = self.review_return(issued, inv, objects | more, passing=True)
        source = self.source()
        row = next(d for d in source['dispositions'] if d['ref'] == {'result': result['id'], 'resolution': 'r'})
        self.assertFalse(row['effective'])
        self.assertIn('NONINDEPENDENT_SUBJECT', row['reasons'])
        witness = next(r for r in source['witnesses'] if r['result'] == result['id'])
        self.assertFalse(witness['eligible'])
        self.assertEqual(witness['exempt'], [])
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')


class BoundNegatives(ClearanceFixture):
    send_human = HumanClearance.send_human

    def test_a06_wrong_revision_and_nonacting_frame_records_give_no_relief(self):
        root, _ = self.raise_root()
        _, issued, _ = self.dispatch()
        value, objects = self.resolution(root)
        inv, more = self.typed(resolutions=[value])
        result = self.revising_result(issued)
        result = at_schema({**result, 'outcome': 'BLOCKED', 'fields': {'slots': {**self.retained_slots(result['fields']['slots']),
                                                          'revision_assessments': {'none': 'NONE_MADE'},
                                                          'missing_records': inv}},
                            'refs': [*result['refs'], self.fixture_ref]})
        wrong = {**self.target(), 'rev': self.w().s.cur('s1')}
        self.assertNotEqual(wrong, self.target())
        review = at_schema(self.bind(record('REVIEW', target=wrong, outcome='PASS',
                               frame={'transformation': self.x}, basis=[{'mode': 'content',
                               'target': {'unit': 's1', 'rev': wrong['rev']}, 'class': 'EXACT'}]), issued))
        got = self.admit(self.signed(issued, [result, review],
                                    extra={'objects': self.fixture_objects | objects | more}))
        # A well-formed historical-revision judgment remains admitted data;
        # exact-T joining, rather than a new intake refusal, withholds relief.
        self.assertIn(review['id'], got.admitted, got)
        self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')
        from ssds.dispatcher.journal import Journal
        Journal(self.home, 'demo').finished(issued.envelope['task_id'])
        _, issued, _ = self.dispatch()
        result, _ = self.review_return(issued, inv, objects | more, passing=True)
        self.assertTrue(next(d for d in self.source()['dispositions']
                             if d['ref'] == {'result': result['id'], 'resolution': 'r'})['effective'])
        # The same admitted records outside their never-integrated frame do
        # not act. Assertions survive while this permissive result loses force.
        plain = self.w()
        self.assertFalse(plain.s.acts(result['id']))
        source = missing_records(plain, self.target())
        self.assertTrue(any(r['gap'] == root for r in source['roots']))
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['effective_class'], 'BLOCKER')
        self.assertIn('NOT_ACTING', next(d for d in source['dispositions']
                                        if d['ref'] == {'result': result['id'], 'resolution': 'r'})['reasons'])


class ComplementaryOrders(ClearanceFixture):
    send_human = HumanClearance.send_human
    answer = HumanClearance.answer
    cover = Conflicts.cover
    conflict = Conflicts.conflict

    def test_a08_blocker_reverse_order(self):
        self.conflict('BLOCKER', reverse=True)

    def test_a08_benign_forward_order(self):
        self.conflict('NON_MATERIAL_LIMITATION', reverse=False)


class AvailabilityRecovery(ClearanceFixture):
    send_human = HumanClearance.send_human
    answer = HumanClearance.answer

    def test_current_unavailable_observation_withdraws_recovery(self):
        root, _ = self.raise_root()
        objects = stored({'artifact': 'initially retained; later observed unavailable'})
        digest = next(iter(objects))
        ref = {'store': 'LEDGER', 'digest': digest, 'media_type': 'application/json'}
        elsewhere = at_schema({**record('FINDING', target={'units': ['plan.work']}, actor=self.human(),
                                     fields={'materiality': 'ROUTINE'}), 'refs': [ref]})
        self.assertIn(elsewhere['id'], self.send_human([elsewhere], objects).admitted)
        available = at_schema(record('AVAILABILITY', target={'digest': digest},
                                     outcome='AVAILABLE', actor=self.human()))
        self.assertIn(available['id'], self.send_human([available]).admitted)
        value, _ = self.resolution(root, action='RECOVERED')
        value['evidence'] = [available['id']]
        answer = self.answer(root, value)
        self.assertTrue(next(d for d in self.source()['dispositions']
                             if d['ref'] == {'answer': answer['id'], 'resolution': 'r'})['effective'])
        before = self.source()
        before_history = self.frame_workflow().s.h
        unavailable = at_schema(record('AVAILABILITY', target={'digest': digest},
                                       outcome='UNAVAILABLE', actor=self.human()))
        self.assertIn(unavailable['id'], self.send_human([unavailable]).admitted)
        self.assertEqual(self.frame_workflow().d.a.availability(digest), 'UNAVAILABLE')
        source = self.source()
        disposition = next(d for d in source['dispositions']
                           if d['ref'] == {'answer': answer['id'], 'resolution': 'r'})
        gap = next(g for g in source['roots'] if g['gap'] == root)
        observed = (disposition['effective'], {'record': unavailable['id']} in
                    [row['source'] for row in source['sources']], gap['state'], gap['effective_class'])
        self.assertEqual(observed, (False, True, 'OPEN', 'BLOCKER'), disposition)
        self.assertIn('EVIDENCE_UNAVAILABLE', disposition['reasons'])
        self.assertNotIn({'record': elsewhere['id']}, [row['source'] for row in source['sources']])
        self.assertEqual(missing_records(self.frame_workflow(before_history), self.target()), before)
        restored = at_schema({**record('AVAILABILITY', target={'digest': digest},
                                      outcome='AVAILABLE', actor=self.human()), 'provenance': {'attempt': 1}})
        self.assertIn(restored['id'], self.send_human([restored]).admitted)
        self.assertEqual(self.frame_workflow().d.a.availability(digest), 'AVAILABLE')
        again = self.source()
        self.assertEqual(next(r for r in again['roots'] if r['gap'] == root)['state'], 'RESOLVED')
        self.assertIn({'record': restored['id']}, [row['source'] for row in again['sources']])


class HolderOnly(ClearanceFixture):
    send_human = HumanClearance.send_human
    answer = HumanClearance.answer

    def extra_policy(self):
        from ssds.ledger.read import human_key_id
        from ._fixtures import human_key
        if not hasattr(self, 'private_b'):
            self.private_b, self.public_b = human_key(self.root, 'other-holder')
        policy = super().extra_policy()
        old = f'gate_holders = ["{self.human()}"]'
        self.assertIn(old, policy)
        return policy.replace(old, f'gate_holders = ["{self.human()}", "{human_key_id(self.public_b)}"]')

    def test_holder_only_without_owner_permission(self):
        from ssds.ledger.read import human_key_id
        other = human_key_id(self.public_b)
        policy = self.frame_workflow().s.policy
        self.assertIn(other, policy.get(self.DOMAIN, 'gate_holders', ()))
        self.assertNotEqual(other, policy.get(self.DOMAIN, 'owner', None))
        HumanClearance.test_a07_holder_or_unknown_authorship_without_attestation_does_not_clear(self)
