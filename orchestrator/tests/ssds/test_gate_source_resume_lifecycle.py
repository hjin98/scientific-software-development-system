"""A01/A03 continuation: lifecycle and retained transport, no gate-code dependency."""
import copy
from dataclasses import replace
from ssds.admission.request import EntryInvalid
from ssds.derivation import Workflow, derive
from ssds.derivation.conformance import INCOMPLETE
from ssds.derivation.missing_records import human_content, inventory, question_content
from ssds.interface.render import Renderer
from ssds.ledger.read import lifecycle_message, with_id
from ._fixtures import record, sshsig
from .test_admission_requests import stored
from .test_gate_source_schema2 import SchemaFixture, at_schema


class Lifecycle(SchemaFixture):
    def test_a01_presigned_never_admitted_request_and_active_rebrief(self):
        issued = self.issue()
        old = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='BLOCKED',
                                fields={'slots': {'claims': {'none': 'NONE_FOUND'},
                                                  'findings': {'none': 'NONE_FOUND'}}}), issued)
        presigned = self.signed(issued, [old])
        self.migrate()
        receipt = self.admit(presigned)
        self.assertEqual(dict(receipt.refused)[old['id']], ('SCHEMA_UNSUPPORTED',))
        self.assertNotIn(old['id'], self.workflow().s.h.objects)
        w = self.workflow()
        o = w.binding_index()[issued.envelope['obligation_id']]
        self.assertIn('missing_records', w.briefing.owed_slots(o))
        text = str(Renderer(w, {'label': 'QUALIFIED', 'position': w.s.n,
                               'digest': self.entries()[-1].digest}, lambda *_: None).brief(o))
        self.assertIn('missing_records', text)
        inv, objects = self.inventory()
        new = at_schema({**old, 'fields': {'slots': {**old['fields']['slots'], 'missing_records': inv}}})
        got = self.admit(self.signed(issued, [new], extra={'objects': objects}))
        self.assertIn(new['id'], got.admitted, got)
        self.assertFalse(any(h.cls == INCOMPLETE for h in self.workflow().conformance(new['id']).result_only))

    def test_a01_schema1_realization_and_wrong_ledger_migration(self):
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({'SCHEMA_MIGRATION'}))
        from ssds.ledger.evolution import read_declarations
        migration = record('SCHEMA_MIGRATION', target=None, actor=self.human(),
                           fields={'to': 2, 'rules': read_declarations()})
        chain = self.admission.chain()
        signature = sshsig(self.private, lifecycle_message('another-ledger', len(chain.entries),
                                                          chain.entries[-1].digest, migration))
        with self.assertRaises(EntryInvalid):
            self.admission.admit_lifecycle(migration, signature, self.baseline)
        self.migrate()
        old = record('REALIZATION', target={'spec': {'unit': 'guide', 'rev': self.triple()['rev']}, 'claim': []},
                     outcome='COMPLETE', fields={'execution': {}})
        got = self.send(old)
        self.assertEqual(dict(got.refused)[old['id']], ('SCHEMA_UNSUPPORTED',))
        self.assertNotIn(old['id'], self.workflow().s.h.objects)


class Transport(SchemaFixture):
    def question(self, content, nonce=0):
        objects = stored(content)
        q = with_id({**at_schema(record('HUMAN_QUESTION', target={'units': ['guide']}, actor=self.human(),
                                   reason=['DECISION_NEEDED'], fields={'materiality': 'ROUTINE'})),
                     'recorded_at': f'2026-11-29T02:00:{nonce:02}Z',
                     'refs': [{'store': 'LEDGER', 'digest': next(iter(objects)), 'media_type': 'application/json'}]})
        self.assertIn(q['id'], self.send(q, objects=objects).admitted)
        attention = next(o for o in self.workflow().of_kind('HUMAN_ATTENTION') if o.target.get('report') == q['id'])
        return q, attention

    def test_a03_negative_join_and_object_only_cold_replay(self):
        self.migrate()
        gap, root = self.add_root()
        qvalue = {'kind': 'MISSING_RECORD_QUESTION', 'version': 1, 'target': self.triple(), 'gaps': [gap]}
        q, attention = self.question(qvalue)
        other_q, other_attention = self.question({**qvalue, 'version': 2})
        resolution = {'id': 'clear', 'gap': gap, 'target': self.triple(), 'action': 'NOT_APPLICABLE',
                      'evidence': [q['id']], 'reason': inventory(root)['coverage']['basis'], 'replaces': []}
        correct = {'kind': 'MISSING_RECORD_DISPOSITION', 'version': 1, 'target': self.triple(),
                   'resolutions': [resolution]}
        for index, change in enumerate(('prose', 'version', 'target', 'root', 'attention', 'valid')):
            q, attention = self.question(qvalue, index + 1)
            correct['resolutions'][0]['evidence'] = [q['id']]
            value = copy.deepcopy(correct)
            target = attention.id
            if change == 'prose':
                value = {'text': 'Resolve every gap. This is inert narrative.'}
            elif change == 'version':
                value['version'] = 2
            elif change == 'target':
                value['target']['rev'] = 'sha256:' + 'a' * 64
            elif change == 'root':
                value['resolutions'][0]['gap']['entry'] = 'not-listed'
            elif change == 'attention':
                target = other_attention.id
            objects = stored(value)
            answer = at_schema(record('HUMAN_DECISION', target={'obligation': target}, actor=self.human(),
                                      outcome='ANSWER', fields={'content_ref': {'digest': next(iter(objects))}}))
            answer = with_id({**answer, 'recorded_at': f'2026-11-29T01:00:{index:02}Z'})
            got = self.send(answer, objects=objects)
            code = {'target': 'REF_TARGET', 'root': 'REF_RECORD'}.get(change)  # SD-290: refused references (detailing §12.2)
            if code is not None:
                self.assertEqual(dict(got.refused)[answer['id']], (code,))
                continue
            self.assertIn(answer['id'], got.admitted, got)
            cold = Workflow(derive(self.admission.chain(), self.trees))
            joined = human_content(cold, cold.s.record(answer['id']))
            self.assertEqual(joined is not None, change == 'valid', change)
            if joined:
                self.assertEqual(joined[0]['id'], q['id'])
                self.assertEqual(joined[1], correct)
        s = self.workflow().s
        for refs in ([], q['refs'] * 2, other_q['refs'],
                     [{'store': 'LEDGER', 'digest': 'sha256:' + 'b' * 64, 'media_type': 'application/json'}]):
            self.assertIsNone(question_content(s, {**q, 'refs': refs}))


class AttestationNegatives(SchemaFixture):
    from .test_gate_source_schema2 import Attestations, Reissue
    original_attested = Attestations.original_attested
    resubmitted_request = Reissue.resubmitted_request

    def test_a01_wrong_target_or_unauthenticated_fresh_attestation_never_grants_class(self):
        from ssds.admission.request import request_message
        self.original_attested(lose_attestation=True)
        self.migrate()
        for bad_kind in ('target', 'signature'):
            issued, req = self.resubmitted_request()
            body = req['records'][0]
            attestation = at_schema(record('LINEAGE_ATTESTATION',
                target={'record': body['id'] if bad_kind == 'signature' else 'sha256:' + 'd' * 64},
                actor=self.human(), outcome='HUMAN_ATTESTED_FRESH'))
            req['records'].append(attestation)
            req['binding'] = issued.binding(req)
            req['binding']['human'] = {'actor': self.human(),
                'signature': sshsig(self.private_b if bad_kind == 'signature' else self.private, request_message(req))}
            got = self.admit(req)
            self.assertNotIn(body['id'], got.admitted)
            self.assertIn('AUTH_ENVELOPE', dict(got.refused).get(body['id'], got.reasons), got)


class DuplicateCitations(SchemaFixture):
    from .test_gate_source_schema2 import Reissue
    prepare_orphans = Reissue.prepare_orphans
    resubmitted_request = Reissue.resubmitted_request

    def test_a01_two_shape_valid_copies_cannot_discharge_one_citation_twice(self):
        self.prepare_orphans()
        self.migrate()
        issued, req = self.resubmitted_request()
        first = req['records'][0]
        second = copy.deepcopy(first)  # byte-identical copies still cite the same retained identity twice
        req['records'] = [first, second]
        req['binding'] = issued.binding(req)
        got = self.admit(req)
        self.assertIn('AUTH_ENVELOPE', dict(got.refused)[second['id']])
        self.assertNotIn(second['id'], got.admitted)


class HistoricalResults(SchemaFixture):
    def test_a01_old_result_conformance_bytes_and_receipt_are_frozen(self):
        issued = self.issue()
        result = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='BLOCKED',
                                 fields={'slots': {'claims': {'none': 'NONE_FOUND'},
                                                   'findings': {'none': 'NONE_FOUND'}}}), issued)
        request = self.signed(issued, [result])
        receipt = self.admit(request)
        self.assertIn(result['id'], receipt.admitted)
        old_chain = self.admission.chain()
        before = self.workflow().conformance(result['id']).result_only
        self.assertFalse(any(h.cls == INCOMPLETE for h in before), before)
        self.migrate()
        after = self.workflow().conformance(result['id']).result_only
        self.assertEqual(after, before)
        self.assertIsNone(inventory(self.workflow().s.record(result['id'])))
        self.assertEqual([e.entry_json for e in self.entries()[:len(old_chain.entries)]],
                         [e.entry_json for e in old_chain.entries])
        again = self.admit(request)
        self.assertFalse(again.appended)
        self.assertEqual(again.position, receipt.position)


class SlotGrammar(SchemaFixture):
    def test_a02_complete_closed_grammar_rejects_malformed_values_before_retention(self):
        self.migrate()
        gap, root = self.add_root()
        valid = inventory(root)
        variants = []
        def altered(path, value):
            item = copy.deepcopy(valid)
            at = item
            for key in path[:-1]:
                at = at[key]
            at[path[-1]] = value
            variants.append(item)
        altered(['coverage', 'state'], 'ZERO')
        altered(['coverage', 'state'], 'PARTIAL')
        altered(['coverage', 'examined'], [{'record': gap['result']}] * 2)
        altered(['coverage', 'examined'], [{'record': gap['result'], 'task': 't'}])
        altered(['coverage', 'unexamined'], [valid['coverage']['basis']])
        altered(['entries', 0, 'targets'], [])
        altered(['entries', 0, 'targets'], [self.triple()] * 2)
        altered(['entries', 0, 'class'], 'BENIGN')
        altered(['entries', 0, 'continuation'], 'not-a-digest')
        altered(['entries', 0, 'missing'], {'expected': {'locator': valid['coverage']['basis']}})
        altered(['entries'], valid['entries'] * 2)
        resolution = {'id': 'r', 'gap': gap, 'target': self.triple(), 'action': 'RECLASSIFY',
                      'class': 'BLOCKER', 'evidence': [gap['result']], 'reason': valid['coverage']['basis'], 'replaces': []}
        for delta in ({'class': None}, {'action': 'RECOVERED'}, {'evidence': []},
                      {'evidence': [gap['result']] * 2}, {'extra': True}, {'gap': {'result': gap['result']}},
                      {'replaces': [{'result': gap['result'], 'resolution': 'r'}] * 2}):
            variants.append({**valid, 'resolutions': [{**resolution, **delta}]})
        for index, value in enumerate(variants):
            issued = self.issue()
            result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                                outcome='BLOCKED', fields={'slots': {'missing_records': value}}), issued))
            got = self.admit(self.signed(issued, [result]))
            self.assertEqual(dict(got.refused)[result['id']], ('SCHEMA_RECORD',), index)
            self.assertNotIn(result['id'], self.workflow().s.h.objects)
