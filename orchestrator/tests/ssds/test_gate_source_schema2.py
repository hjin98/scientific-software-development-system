"""Slice 2a.1 A01/A02: signed READ lifecycle, real result conformance.

Expected values: accepted A14, S-38, slice-2 detailing §3.1/§7.
"""
import copy
from dataclasses import replace
from unittest import mock

from ssds.admission.request import EntryInvalid, request_message
from ssds.core.api.v1 import canonical_json
from ssds.derivation import Workflow, derive
from ssds.derivation.conformance import Conformance, INCOMPLETE
from ssds.derivation.missing_records import inventory
from ssds.dispatcher import reissue, reissues, resubmission
from ssds.interface.render import Renderer
from ssds.ledger.evolution import active_schema, read_declarations
from ssds.ledger.read import with_id
from ssds.ledger.schema import missing_inventory, record_violations

from ._fixtures import git, record, sshsig
from .test_admission_requests import stored
from .test_gate_producer_slice1 import GateFixture


def at_schema(rec, version=2):
    return with_id({**rec, 'schema': version})


class SchemaFixture(GateFixture):
    def migrate(self):
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({'SCHEMA_MIGRATION'}))
        rec = record('SCHEMA_MIGRATION', target=None, actor=self.human(),
                     fields={'to': 2, 'rules': read_declarations()})
        return self.admission.admit_lifecycle(
            rec, sshsig(self.private, self.admission.lifecycle_message(rec)), self.baseline)

    def inventory(self, state='COMPLETE'):
        objects = stored({'search_scope': 'signed finite fixture; no external history searched'})
        ref = {'store': 'LEDGER', 'digest': next(iter(objects)), 'media_type': 'application/json'}
        return {'coverage': {'state': state, 'examined': [],
                             'unexamined': [] if state == 'COMPLETE' else [ref], 'basis': ref},
                'entries': [], 'resolutions': []}, objects

    def add_root(self, classification='BLOCKER'):
        inventory, objects = self.inventory()
        anchor = at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                                fields={'materiality': 'ROUTINE'})))
        # Reuse an already admitted anchor on repeated calls.
        if anchor['id'] not in self.workflow().s.records:
            self.assertIn(anchor['id'], self.send(anchor).admitted)
        ref = inventory['coverage']['basis']
        inventory['entries'] = [{'id': 'gap', 'targets': [self.triple()],
            'missing': {'expected': {'anchor': {'record': anchor['id']}, 'locator': ref, 'digest': None}},
            'class': classification, 'reason': ref, 'continuation': None}]
        issued = self.issue()
        result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                            outcome='BLOCKED', fields={'slots': {
                                                'claims': {'none': 'NONE_FOUND'}, 'findings': {'none': 'NONE_FOUND'},
                                                'missing_records': inventory}}), issued))
        got = self.admit(self.signed(issued, [result], extra={'objects': objects}))
        self.assertIn(result['id'], got.admitted, got)
        return {'result': result['id'], 'entry': 'gap'}, result


class Migration(SchemaFixture):
    def test_a01_boundary_and_historical_prefix_schema(self):
        old = at_schema(self.as_human(record('FINDING', target={'units': ['guide']}, fields={'materiality': 'ROUTINE'})), True)
        req = self.human_request([old])
        got = self.admit(req)
        self.assertIn(old['id'], got.admitted)
        before = self.admission.chain()
        m = self.migrate()
        activated = self.admission.chain()
        self.assertEqual(activated.entries[m].entry['schema'], 1)
        self.assertEqual(activated.entries[m].lifecycle['schema'], 1)
        self.assertEqual(active_schema(activated.entries), 2)
        self.assertEqual([e.entry_json for e in activated.entries[:len(before.entries)]],
                         [e.entry_json for e in before.entries])
        for version, code in ((1, 'SCHEMA_UNSUPPORTED'), (3, 'SCHEMA_UNSUPPORTED'), (None, 'SCHEMA_RECORD'),
                              (True, 'SCHEMA_RECORD')):
            bad = at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                                  fields={'materiality': 'MATERIAL'})), version)
            receipt = self.send(bad)
            self.assertEqual(dict(receipt.refused)[bad['id']], (code,))
            self.assertEqual(self.entries()[-1].entry['schema'], 2)
            self.assertNotIn(bad['id'], self.workflow().s.h.objects, 'no refused old bytes to launder')
        new = at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                             fields={'materiality': 'MATERIAL'})))
        self.assertIn(new['id'], self.send(new).admitted)
        receipt = self.admit(req)
        self.assertFalse(receipt.appended)
        self.assertEqual(receipt.position, got.position)
        h = self.workflow().s.h
        self.assertEqual((h.checkpoint_key(m - 1)['schema'], h.checkpoint_key(m)['schema'],
                          h.checkpoint_key(h.last)['schema']), (1, 2, 2))
        self.assertEqual(self.entries()[0].lifecycle['schema'], 1)
        self.assertIs(self.workflow().s.record(old['id'])['schema'], True)
        self.assertIsNone(self.admission.chain().halt)
        # An old reader preserves the schema-1 prefix, then stops current
        # assertion at the first schema-2 entry without calling it corruption.
        from ssds.ledger import schema as grammar
        with mock.patch.object(grammar, 'READABLE_SCHEMAS', frozenset({1})):
            old_reader = self.admission.chain()
        self.assertEqual((old_reader.halt, old_reader.unreadable, old_reader.readable_through),
                         (None, m + 1, m))

    def test_a01_wrong_declaration_head_ledger_signer_and_duplicate_do_not_activate(self):
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({'SCHEMA_MIGRATION'}))
        base = record('SCHEMA_MIGRATION', target=None, actor=self.human(),
                      fields={'to': 2, 'rules': read_declarations()})
        for alteration in ('omit', 'duplicate', 'extra', 'action', 'bool'):
            bad = copy.deepcopy(base)
            ds = bad['fields']['rules']['declarations']
            if alteration == 'omit':
                ds.pop()
            elif alteration == 'duplicate':
                ds.append(ds[0])
            elif alteration == 'extra':
                ds[0]['extra'] = 'READ'
            elif alteration == 'bool':
                bad['fields']['rules']['from'] = True
            else:
                ds[0]['action'] = 'MIGRATE'
            bad = with_id(bad)
            with self.assertRaises(EntryInvalid):
                self.admission.admit_lifecycle(bad, sshsig(self.private, self.admission.lifecycle_message(bad)),
                                               self.baseline)
            self.assertEqual(active_schema(self.entries()), 1)
        signature = sshsig(self.private, self.admission.lifecycle_message(base))
        self.send(self.as_human(record('FINDING', target={'units': ['guide']},
                                      fields={'materiality': 'ROUTINE'})))
        with self.assertRaises(EntryInvalid):
            self.admission.admit_lifecycle(base, signature, self.baseline)
        with self.assertRaises(EntryInvalid):
            self.admission.admit_lifecycle(base, sshsig(self.private_b, self.admission.lifecycle_message(base)),
                                           self.baseline)
        self.migrate()
        with self.assertRaises(EntryInvalid):
            self.migrate()

    def test_a01_pre_activation_schema2_is_still_schema_record(self):
        rec = at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                             fields={'materiality': 'ROUTINE'})))
        self.assertEqual(dict(self.send(rec).refused)[rec['id']], ('SCHEMA_RECORD',))


class Results(SchemaFixture):
    def test_a01_in_flight_and_a02_unanswered_vs_typed_conformance(self):
        issued = self.issue()
        self.migrate()
        for index, value in enumerate(('ABSENT', None, '', [], {}, {'none': 'NONE_FOUND'})):
            if index:
                issued = self.issue()
            slots = {'claims': {'none': 'NONE_FOUND'}, 'findings': {'none': 'NONE_FOUND'}}
            if value != 'ABSENT':
                slots['missing_records'] = value
            rec = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                             outcome='BLOCKED', fields={'slots': slots},
                                             reason=[]), issued))
            # Timestamp distinguishes independently admitted returns without a new fictional task.
            rec = with_id({**rec, 'recorded_at': f'2026-11-29T00:00:{index:02}Z'})
            got = self.admit(self.signed(issued, [rec]))
            self.assertIn(rec['id'], got.admitted, got)
            c = Conformance(self.workflow(), rec['id'])
            self.assertTrue(any(h.cls == INCOMPLETE and 'missing_records' in str(h) for h in c.result_only))
        inventory, objects = self.inventory()
        issued = self.issue()
        rec = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='BLOCKED',
                                         fields={'slots': {'claims': {'none': 'NONE_FOUND'},
                                                          'findings': {'none': 'NONE_FOUND'},
                                                          'missing_records': inventory}}), issued))
        got = self.admit(self.signed(issued, [rec], extra={'objects': objects}))
        self.assertIn(rec['id'], got.admitted, got)
        self.assertFalse(any(h.cls == INCOMPLETE for h in Conformance(self.workflow(), rec['id']).result_only))
        self.assertEqual(self.workflow().s.h.objects[next(iter(objects))], next(iter(objects.values())).encode())
        old = at_schema(rec, 1)
        # Schema 1 has no typed slot, so its own grammar's error stands beside the version's (SD-291).
        self.assertEqual(dict(self.admit(self.signed(issued, [old])).refused)[old['id']],
                         ('SCHEMA_RECORD', 'SCHEMA_UNSUPPORTED'))

    def test_a02_closed_slot_shape_matrix(self):
        self.migrate()
        inventory, _ = self.inventory()
        self.assertTrue(missing_inventory(inventory))
        for state in ('COMPLETE', 'PARTIAL', 'UNKNOWN'):
            value, objects = self.inventory(state)
            issued = self.issue()
            result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                                outcome='BLOCKED', fields={'slots': {'missing_records': value}}), issued))
            self.assertEqual(record_violations(result), [])
            self.assertIn(result['id'], self.admit(self.signed(issued, [result], extra={'objects': objects})).admitted)
        issued = self.issue()
        for malformed in ({'none': 'PEM_UNAVAILABLE'}, {'coverage': inventory['coverage']},
                          {**inventory, 'extra': []}, {**inventory, 'entries': [None]}):
            result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                                outcome='BLOCKED', fields={'slots': {'missing_records': malformed}}), issued))
            self.assertTrue(record_violations(result))
            got = self.admit(self.signed(issued, [result]))
            self.assertEqual(dict(got.refused)[result['id']], ('SCHEMA_RECORD',))


class Reissue(SchemaFixture):
    def prepare_orphans(self, version=1):
        self.original = self.issue('MANUAL')
        self.lifecycle('RETIRE', self.issuer.trust_root(), outstanding=[])
        self.orphans = [at_schema(self.bind(rec, self.original), version) for rec in (
            record('FINDING', target={'units': ['guide']}, fields={'materiality': 'MATERIAL'}),
            record('CHALLENGE', target=self.triple(),
                   fields={'blocking': True, 'serious': False, 'inquiry': 'EXPLORATORY'}),
            record('REVIEW', target=self.triple(), outcome='NO_PASS'))]
        got = self.admit(self.signed(self.original, self.orphans))
        self.assertEqual({rid for rid, codes in got.refused if codes == ('AUTH_ENVELOPE',)},
                         {r['id'] for r in self.orphans})
        self.in_force = self.issuer_at('new-issue-key')
        self.lifecycle('REGISTER', self.in_force.trust_root())

    def resubmitted_request(self):
        chain = self.admission.chain()
        held = self.admission.qualification(chain)
        ((original, kept),) = reissues(chain, self.trees, held)
        issued = reissue(self.in_force, original, held, Workflow(derive(chain, self.trees)))
        return issued, resubmission(issued, kept, len(self.entries()) - 1, self.baseline)

    def test_a01_reissue_preserves_schema_inside_new_entry_and_adverse_effect(self):
        self.prepare_orphans()
        self.migrate()
        issued, req = self.resubmitted_request()
        self.assertEqual({r['schema'] for r in req['records']}, {1})
        got = self.admit(req)
        self.assertEqual(set(got.admitted), {r['id'] for r in req['records']}, got)
        self.assertEqual(self.entries()[-1].entry['schema'], 2)
        self.assertFalse(any(o.kind == 'REISSUE' for o in self.workflow().obligations))
        self.assertTrue(any(self.workflow().s.open(r['id']) for r in req['records'] if r['kind'] == 'CHALLENGE'))
        cold = derive(self.admission.chain(), self.trees)
        warm = derive(self.admission.chain(), self.trees, checkpoint=cold.s.h.checkpoint(cold.s.n))
        self.assertEqual(cold.s.records, warm.s.records)
        self.assertIsNone(self.admission.chain().halt)

    def test_a01_retained_legacy_boolean_reissue_is_not_a_new_record(self):
        self.prepare_orphans(version=True)
        self.migrate()
        _, req = self.resubmitted_request()
        self.assertTrue(all(r['schema'] is True for r in req['records']))
        got = self.admit(req)
        self.assertEqual(set(got.admitted), {r['id'] for r in req['records']}, got)
        self.assertIsNone(self.admission.chain().halt)

    def test_a01_retained_boolean_is_preserved_not_coerced_to_integer(self):
        self.prepare_orphans(version=True)
        self.migrate()
        issued, req = self.resubmitted_request()
        changed = at_schema(req['records'][0], 1)
        req['records'] = [changed]
        req['binding'] = issued.binding(req)
        got = self.admit(req)
        self.assertEqual(dict(got.refused)[changed['id']], ('AUTH_ENVELOPE',))
        self.assertNotIn(changed['id'], got.admitted)

    def test_r2n1_exception_excludes_refusals_after_activation(self):
        self.prepare_orphans()
        self.migrate()
        late = at_schema(self.bind(record('FINDING', target={'units': ['code']},
                                         fields={'materiality': 'MATERIAL'}), self.original))
        got = self.admit(self.signed(self.original, [late]))
        self.assertEqual(dict(got.refused)[late['id']], ('AUTH_ENVELOPE',))
        issued, req = self.resubmitted_request()
        selected = next(r for r in req['records'] if r['provenance']['reissue_of'] == late['id'])
        bad = at_schema(selected, 1)
        badreq = {**req, 'records': [bad]}
        badreq['binding'] = issued.binding(badreq)
        self.assertEqual(dict(self.admit(badreq).refused)[bad['id']], ('SCHEMA_UNSUPPORTED',))

    def test_r2n2_task_result_cannot_borrow_a_real_listed_refusal(self):
        self.prepare_orphans()
        self.migrate()
        issued, req = self.resubmitted_request()
        cited = self.orphans[0]['id']
        bad = self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']}, outcome='BLOCKED',
                               fields={'slots': {}}), issued)
        bad = with_id({**bad, 'provenance': {'reissue_of': cited}})
        req['records'] = [bad]
        req['binding'] = issued.binding(req)
        self.assertEqual(dict(self.admit(req).refused)[bad['id']], ('SCHEMA_UNSUPPORTED',))

    def test_a01_reissue_changed_content_schema_and_binding_fail_authentication(self):
        self.prepare_orphans()
        self.migrate()
        for alteration in ('content', 'schema', 'binding', 'provenance'):
            issued, req = self.resubmitted_request()
            rec = next(r for r in req['records'] if r['kind'] == 'FINDING')
            if alteration == 'content':
                rec = {**rec, 'fields': {'materiality': 'CRITICAL'}}
            elif alteration == 'schema':
                rec = {**rec, 'schema': 2}
            elif alteration == 'binding':
                rec = {**rec, 'binding': {**rec['binding'], 'lineage': ['invented-session']}}
            else:
                rec = {**rec, 'provenance': {**rec['provenance'], 'attempt': 17}}
            rec = with_id(rec)
            req['records'] = [rec]
            req['binding'] = issued.binding(req)
            got = self.admit(req)
            self.assertEqual(dict(got.refused)[rec['id']], ('AUTH_ENVELOPE',), got)
            self.assertNotIn(rec['id'], got.admitted)


class HumanTransport(SchemaFixture):
    def test_a03_question_attention_answer_are_retained_on_activated_four(self):
        self.migrate()
        gap, root = self.add_root()
        objects = stored({'kind': 'MISSING_RECORD_QUESTION', 'version': 1, 'target': self.triple(),
                          'gaps': [gap]})
        digest = next(iter(objects))
        question = at_schema(record('HUMAN_QUESTION', target={'units': ['guide']}, actor=self.human(),
                                     reason=['DECISION_NEEDED'], fields={'materiality': 'ROUTINE'}))
        question = with_id({**question, 'refs': [{'store': 'LEDGER', 'digest': digest,
                                                 'media_type': 'application/json'}]})
        self.assertIn(question['id'], self.send(question, objects=objects).admitted)
        w = self.workflow()
        attention = next(o for o in w.of_kind('HUMAN_ATTENTION') if o.target.get('report') == question['id'])
        resolution = {'id': 'clear', 'gap': gap, 'target': self.triple(), 'action': 'NOT_APPLICABLE',
                      'evidence': [question['id']], 'reason': inventory(root)['coverage']['basis'], 'replaces': []}
        answers = stored({'kind': 'MISSING_RECORD_DISPOSITION', 'version': 1, 'target': self.triple(),
                          'resolutions': [resolution]})
        answer = at_schema(record('HUMAN_DECISION', target={'obligation': attention.id}, actor=self.human(),
                                  outcome='ANSWER', fields={'content_ref': {'digest': next(iter(answers))}}))
        got = self.send(answer, objects=answers)
        self.assertIn(answer['id'], got.admitted, got)
        chain = self.admission.chain()
        self.assertLess(self.workflow().s.position_of(question['id']), self.workflow().s.position_of(answer['id']))
        cold = derive(chain, self.trees)
        for key, value in (objects | answers).items():
            self.assertEqual(cold.s.h.objects[key], value.encode())
        self.assertEqual(cold.s.record(answer['id'])['fields']['content_ref'],
                         {'digest': next(iter(answers))})
        from ssds.derivation.missing_records import human_content, question_content
        self.assertEqual(human_content(Workflow(cold), answer)[1]['resolutions'], [resolution])
        duplicate = {**question, 'refs': question['refs'] * 2}
        self.assertIsNone(question_content(cold.s, duplicate))


class Attestations(SchemaFixture):
    resubmitted_request = Reissue.resubmitted_request

    def original_attested(self, *, lose_attestation=False):
        self.original = self.issue('MANUAL')
        self.lifecycle('RETIRE', self.issuer.trust_root(), outstanding=[])
        body = self.bind(record('FINDING', target={'units': ['guide']}, fields={'materiality': 'MATERIAL'}),
                         self.original)
        body = with_id({**body, 'binding': {**body['binding'], 'lineage_class': 'HUMAN_ATTESTED_FRESH'}})
        attestation = record('LINEAGE_ATTESTATION', target={'record': body['id']}, actor=self.human(),
                             outcome='HUMAN_ATTESTED_FRESH')
        req = self.signed(self.original, [body, attestation])
        req['binding']['human'] = {'actor': self.human(), 'signature': sshsig(self.private, request_message(req))}
        got = self.admit(req)
        self.assertEqual(dict(got.refused)[body['id']], ('AUTH_ENVELOPE',))
        last = self.entries()[-1]
        self.assertIn(attestation['id'], last.objects)
        if lose_attestation:
            # Actual retained-object loss below the reader/authentication owners.
            # Entry/signature/refusal/binding/body bytes and checkpoints stay exact;
            # no validator, retained-body lookup or REISSUE listing is replaced.
            repo = self.home.ledger_repository('demo')
            ref = 'refs/ssds/ledger/demo'
            children = git(repo, 'ls-tree', ref + ':objects').splitlines()
            kept = [line for line in children if not line.endswith('\t' + attestation['id'][7:] + '.json')]
            objects_tree = git(repo, 'mktree', data=('\n'.join(kept) + '\n').encode()).strip()
            roots = git(repo, 'ls-tree', ref).splitlines()
            roots = ['040000 tree ' + objects_tree + '\tobjects' if line.endswith('\tobjects') else line
                     for line in roots]
            tree = git(repo, 'mktree', data=('\n'.join(roots) + '\n').encode()).strip()
            replaced = git(repo, 'commit-tree', tree, '-p', last.parents[0], '-m', 'fixture object unavailable').strip()
            git(repo, 'update-ref', ref, replaced, last.commit)
            self.assertEqual(self.entries()[-1].entry_json, last.entry_json)
            self.assertNotIn(attestation['id'], self.entries()[-1].objects)
        self.in_force = self.issuer_at('attested-new-issuer')
        self.lifecycle('REGISTER', self.in_force.trust_root())
        return body, attestation

    def test_a01_attestation_retained_across_activation(self):
        body, attestation = self.original_attested()
        self.migrate()
        _, req = self.resubmitted_request()
        got = self.admit(req)
        self.assertEqual(set(got.admitted), {r['id'] for r in req['records']}, got)
        self.assertEqual(req['records'][0]['binding']['lineage_class'], 'HUMAN_ATTESTED_FRESH')
        self.assertEqual(self.workflow().s.h.objects[attestation['id']],
                         canonical_json({k: v for k, v in attestation.items() if k != 'id'}))

    def test_a01_lost_attestation_needs_fresh_schema2_cosigner(self):
        self.original_attested(lose_attestation=True)
        self.migrate()
        issued, req = self.resubmitted_request()
        result = self.admit(req)
        self.assertEqual(dict(result.refused)[req['records'][0]['id']], ('AUTH_ENVELOPE',))
        issued, req = self.resubmitted_request()
        resubmitted = req['records'][0]
        old_attestation = record('LINEAGE_ATTESTATION', target={'record': resubmitted['id']},
                                 actor=self.human(), outcome='HUMAN_ATTESTED_FRESH')
        bad_request = {**req, 'records': [resubmitted, old_attestation]}
        bad_request['binding'] = issued.binding(bad_request)
        bad_request['binding']['human'] = {'actor': self.human(),
            'signature': sshsig(self.private, request_message(bad_request))}
        bad = self.admit(bad_request)
        self.assertEqual(dict(bad.refused)[old_attestation['id']], ('SCHEMA_UNSUPPORTED',))
        self.assertNotIn(resubmitted['id'], bad.admitted)
        issued, req = self.resubmitted_request()
        resubmitted = req['records'][0]
        attestation = at_schema(record('LINEAGE_ATTESTATION', target={'record': resubmitted['id']},
                                       actor=self.human(), outcome='HUMAN_ATTESTED_FRESH'))
        req['records'].append(attestation)
        req['binding'] = issued.binding(req)
        req['binding']['human'] = {'actor': self.human(), 'signature': sshsig(self.private, request_message(req))}
        result = self.admit(req)
        self.assertIn(resubmitted['id'], result.admitted, result)


class FrozenSchema1(SchemaFixture):
    SYSTEM = 'ssds-rules/1'

    def test_a01_frozen_version_refusal_and_no_schema_migration(self):
        before = len(self.entries())
        with self.assertRaises(EntryInvalid):
            self.migrate()
        self.assertEqual(len(self.entries()), before)
        rec = at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                             fields={'materiality': 'ROUTINE'})))
        self.assertEqual(dict(self.send(rec).refused)[rec['id']], ('SCHEMA_RECORD',))


class FrozenSchema2(FrozenSchema1):
    SYSTEM = 'ssds-rules/2'


class FrozenSchema3(FrozenSchema1):
    SYSTEM = 'ssds-rules/3'


class References(SchemaFixture):
    def test_a01_typed_source_references_are_earlier_and_exact(self):
        self.migrate()
        root, root_record = self.add_root()
        for tag, unknown, code in (('record', 'sha256:' + 'f' * 64, 'REF_RECORD'),
                                    ('task', 'not-an-issued-task', 'REF_EXECUTION'),
                                    ('obligation', 'not-an-obligation', 'REF_OBLIGATION')):
            with self.subTest(tag=tag):
                value, objects = self.inventory()
                value['coverage']['examined'] = [{tag: unknown}]
                issued = self.issue()
                result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                                    outcome='BLOCKED', fields={'slots': {'missing_records': value}}), issued))
                got = self.admit(self.signed(issued, [result], extra={'objects': objects}))
                self.assertNotIn(result['id'], got.admitted)
                self.assertEqual(dict(got.refused)[result['id']], (code,))
        value, objects = self.inventory()
        ref = value['coverage']['basis']
        resolution = {'id': 'r1', 'gap': root, 'target': self.triple(), 'action': 'NOT_APPLICABLE',
                      'evidence': [root_record['id']], 'reason': ref, 'replaces': []}
        value['resolutions'] = [resolution]
        issued = self.issue()
        proposal = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                              outcome='BLOCKED', fields={'slots': {'missing_records': value}}), issued))
        self.assertIn(proposal['id'], self.admit(self.signed(issued, [proposal], extra={'objects': objects})).admitted)
        other_root, _ = self.add_root()
        base_resolution = resolution
        for alteration, code in (('entry', 'REF_RECORD'), ('cross-root', 'REF_TARGET'), ('target', 'REF_TARGET')):
            value, objects = self.inventory()
            resolution = {**base_resolution, 'id': alteration,
                          'replaces': [{'result': proposal['id'], 'resolution': 'r1'}]}
            if alteration == 'entry':
                resolution['gap'] = {**root, 'entry': 'not-there'}
            elif alteration == 'cross-root':
                resolution['gap'] = other_root
            else:
                resolution['target'] = {**self.triple(), 'scope_id': 'sha256:' + 'f' * 64}
                resolution['replaces'] = []  # isolate target existence from replacement compatibility
            value['resolutions'] = [resolution]
            issued = self.issue()
            result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                                outcome='BLOCKED', fields={'slots': {'missing_records': value}}), issued))
            got = self.admit(self.signed(issued, [result], extra={'objects': objects}))
            self.assertNotIn(result['id'], got.admitted)
            self.assertEqual(set(dict(got.refused)[result['id']]), {code}, got)

        # A genuine co-submitted source exists in the trial but was not earlier
        # at this request's base. Independent never-lost reports still survive.
        issued = self.issue()
        report = at_schema(self.bind(record('FINDING', target={'units': ['code']},
                                           fields={'materiality': 'ROUTINE'}), issued))
        value, objects = self.inventory()
        value['coverage']['examined'] = [{'record': report['id']}]
        result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                                            outcome='BLOCKED', fields={'slots': {'missing_records': value}}), issued))
        got = self.admit(self.signed(issued, [report, result], extra={'objects': objects}))
        self.assertEqual(dict(got.refused)[result['id']], ('REF_RECORD',))
        self.assertIn(report['id'], got.admitted)
