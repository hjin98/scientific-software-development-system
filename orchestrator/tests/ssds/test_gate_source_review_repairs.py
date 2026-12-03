"""Claude B1-B4 / N1-N9 regressions against real signed slice-2a owners."""
import copy
import json
from dataclasses import replace

from ssds.derivation import missing_record_source, gate_exclusions
from ssds.ledger.read import verify_chain, with_id
from ._fixtures import record, commit
from .test_gate_source_schema2 import SchemaFixture, at_schema
from . import test_gate_source_clearance as clearance
from .test_gate_producer_slice1 import GateFixture
from . import test_ledger


class VersionDiagnostics(GateFixture):
    SYSTEM = 'ssds-rules/4'

    def check_codes(self, version, code):
        for carrying, extras in (('Zq8vR2xK9mW4pT7nL3sY6cB1', ('SECRET_DETECTED',)),
                                  ('x' * 5000, ('SCHEMA_BOUND',))):
            rec = at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                   fields={'materiality': 'ROUTINE'})), version)
            rec = with_id({**rec, 'provenance': {'toolchain': carrying}})
            got = self.send(rec)
            expected = tuple(sorted((code, *extras)))
            self.assertEqual(dict(got.refused)[rec['id']], expected)
            self.assertEqual(self.entries()[-1].entry['admission']['refused'][0]['reasons'], list(expected))

    def test_b2_legacy_wrong_version_keeps_all_record_diagnostics(self):
        self.check_codes(2, 'SCHEMA_RECORD')

    def test_b4_schema2_unreadable_on_each_unactivated_system(self):
        from ssds.ledger.read import RawEntry
        from ssds.core.api.v1 import canonical_json
        from ssds.ledger.signatures import entry_message
        first = self.entries()[0]
        body = copy.deepcopy(first.entry)
        body.update(position=1, prev=first.digest, schema=2, lifecycle=None,
                    entry_kind='ABSORPTION', obs=self.baseline, absorption={'fence': None})
        data = canonical_json(body)
        raw = RawEntry('f' * 40, (first.commit,), {'entry.json': data,
                  'entry.sig': self.admission.key.sign(entry_message(data))})
        original = RawEntry(first.commit, first.parents,
                           {'entry.json': first.entry_json, 'entry.sig': first.signature,
                            **{'objects/' + d[7:] + '.json': v for d, v in first.objects.items()}})
        chain = verify_chain('demo', [original, raw])
        self.assertEqual((chain.halt, chain.unreadable, chain.readable_through), (None, 1, 0))


class VersionOne(VersionDiagnostics):
    SYSTEM = 'ssds-rules/1'


class VersionTwo(VersionDiagnostics):
    SYSTEM = 'ssds-rules/2'


class VersionThree(VersionDiagnostics):
    SYSTEM = 'ssds-rules/3'


class ActivatedDiagnostics(SchemaFixture):
    check_codes = VersionDiagnostics.check_codes

    def test_b2_activated_wrong_version_keeps_bound_and_secret(self):
        self.migrate()
        self.check_codes(1, 'SCHEMA_UNSUPPORTED')
        self.check_codes(3, 'SCHEMA_UNSUPPORTED')

    def test_b4_activated_schema2_reads_but_downgrade_is_corrupt(self):
        from ssds.ledger.read import read_raw, RawEntry
        from ssds.core.api.v1 import canonical_json
        from ssds.ledger.signatures import entry_message
        self.migrate()
        self.send(at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                                fields={'materiality': 'ROUTINE'}))))
        chain = self.admission.chain()
        self.assertIsNone(chain.halt)
        self.assertIsNone(chain.unreadable)
        raws = read_raw(self.home.ledger_repository('demo'), chain.entries[-1].commit)
        raw = raws[-1]
        data = canonical_json({**chain.entries[-1].entry, 'schema': 1})
        changed = RawEntry(raw.commit, raw.parents, {**raw.files, 'entry.json': data,
                                'entry.sig': self.admission.key.sign(entry_message(data))})
        bad = verify_chain('demo', [*raws[:-1], changed])
        self.assertEqual((bad.halt, bad.unreadable), (chain.entries[-1].position, None))


class ReaderVersions(test_ledger.LedgerFixture):
    raws = test_ledger.ChainVerification.raws
    resigned = test_ledger.ChainVerification.resigned

    def test_b4_unactivated_schema2_and_unknown3_are_unreadable(self):
        raws = self.raws()
        body = json.loads(raws[1].files['entry.json'])
        for version in (2, 3):
            chain = verify_chain('demo', [raws[0], self.resigned(raws[1], {**body, 'schema': version})])
            self.assertEqual((chain.halt, chain.unreadable, chain.readable_through), (None, 1, 0))
        # The legacy unreadable boundary precedes canonical-body validation.
        # Sign malformed *wire bytes* rather than asking the JCS emitter to
        # construct a floating-point value outside its record domain.
        from ssds.core.api.v1 import canonical_json
        data = canonical_json({**body, 'schema': 2}).replace(b'"schema":2', b'"schema":2.0')
        chain = verify_chain('demo', [raws[0], self.resigned(raws[1], data)])
        self.assertEqual((chain.halt, chain.unreadable, chain.readable_through), (None, 1, 0))


class PredecessorEntries(SchemaFixture):
    send_human = clearance.HumanClearance.send_human
    answer = clearance.HumanClearance.answer
    target = SchemaFixture.triple
    w = SchemaFixture.workflow

    def holder_policy(self):
        return super().holder_policy() + f'owner = "{self.human()}"\n'

    def setUp(self):
        super().setUp()
        self.notes, self.fixture_objects = 0, {}

    def last(self):
        return self.entries()[-1]

    def test_b1_n3_predecessor_named_only_by_entry_is_carried_per_entry(self):
        self.migrate()
        old = self.triple()
        self.admission = replace(self.admission, product=self.product)
        path = self.product / 'guide.md'
        path.write_text(path.read_text() + '\nEntry-only predecessor relation.\n')
        self.baseline = commit(self.product, 'entry-only carry')
        self.admission.admit(self.human_request([]), self.baseline)
        new = self.triple()
        value, objects = self.inventory()
        anchor = at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                               fields={'materiality': 'ROUTINE'})))
        self.assertIn(anchor['id'], self.send(anchor).admitted)
        reason = value['coverage']['basis']
        gap = {'id': 'old', 'targets': [old], 'class': 'BLOCKER', 'reason': reason,
               'missing': {'record': anchor['id']}, 'continuation': None}
        unrelated = dict(zip(('subject', 'scope_id', 'rev'), self.workflow().s.subject_triple('ssds.policy')))
        value['entries'] = [gap, {**gap, 'id': 'unrelated', 'targets': [unrelated]}]
        issued = self.issue()
        result = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                      outcome='BLOCKED', fields={'slots': {'claims': {'none': 'NONE_FOUND'},
                      'findings': {'none': 'NONE_FOUND'}, 'missing_records': value}}), issued))
        self.assertIn(result['id'], self.admit(self.signed(issued, [result], extra={'objects': objects})).admitted)
        old_source = missing_record_source(self.workflow(), old)
        self.assertEqual([(r['gap']['entry'], r['state'], r['effective_class']) for r in old_source['roots']],
                         [('old', 'OPEN', 'BLOCKER')])
        source = missing_record_source(self.workflow(), new)
        self.assertEqual([(r['gap']['entry'], r['state'], r['effective_class']) for r in source['roots']],
                         [('old', 'CARRY', None)])
        carried = [r for r in source['carry'] if r['source'] == {'record': result['id']}]
        self.assertEqual(len(carried), 1)
        carry, = carried
        self.assertEqual((carry['predecessor'], carry['screened']), (old, False))
        before = gate_exclusions(self.workflow(), new)
        self.assertEqual(set(before), {'coverage'})
        self.assertEqual(gate_exclusions(self.workflow(), old)['missing_records'][0]['gap'],
                         {'result': result['id'], 'entry': 'old'})
        # S-43: unscreened CARRY has null class. Conflicting effective target-local
        # tips retain its original BLOCKER and independently unknown coverage.
        from .test_gate_source_clearance import CarryClearance
        root = {'result': result['id'], 'entry': 'old'}
        base = {'id': 'r', 'gap': root, 'target': new, 'evidence': [result['id']],
                'reason': reason, 'replaces': []}
        for action in ({'action': 'RECLASSIFY', 'class': 'NON_MATERIAL_LIMITATION'}, {'action': 'RECOVERED'}):
            CarryClearance.answer(self, root, {**base, **action}, extra_objects=objects)
        exclusions = gate_exclusions(self.workflow(), new)
        self.assertEqual(set(exclusions), {'missing_records', 'coverage'})
        row, = exclusions['missing_records']
        self.assertEqual((row['gap'], row['state'], row['applicability'], row['effective_class']),
                         (root, 'CONFLICT', 'CARRY', 'BLOCKER'))
        self.assertIn(root, exclusions['coverage'][0]['coverage']['conflicts'])
        from ssds.admission.legality import Legality
        from ssds.admission.currency import Currency
        w = self.workflow()
        accept = at_schema(with_id({**self.reject(), 'outcome': 'ACCEPT', 'fields': {
            'adequacy': 'ADEQUATE', 'qualification': 'UNQUALIFIED'}}))
        self.assertEqual(Legality(w.d, Currency(w.d).locate).codes(accept, w.d),
                         {'OBLIGATION_GATE_MISSING_RECORDS', 'OBLIGATION_GATE_COVERAGE'})



    def test_b1_resolution_only_predecessor_seed_has_its_own_carry_route(self):
        self.migrate()
        root, original = self.add_root()
        old = self.triple()
        self.admission = replace(self.admission, product=self.product)
        path = self.product / 'guide.md'
        path.write_text(path.read_text() + '\nResolution-only predecessor relation.\n')
        self.baseline = commit(self.product, 'resolution-only carry')
        self.admission.admit(self.human_request([]), self.baseline)
        value, objects = self.inventory()
        value['resolutions'] = [{'id': 'proposal', 'gap': root,
                    'target': old, 'action': 'NOT_APPLICABLE', 'evidence': [original['id']],
                    'reason': value['coverage']['basis'], 'replaces': []}]
        issued = self.issue()
        proposal = at_schema(self.bind(record('TASK_RESULT', target={'task': issued.envelope['task_id']},
                      outcome='BLOCKED', fields={'slots': {'claims': {'none': 'NONE_FOUND'},
                      'findings': {'none': 'NONE_FOUND'}, 'missing_records': value}}), issued))
        got = self.admit(self.signed(issued, [proposal], extra={'objects': objects}))
        self.assertIn(proposal['id'], got.admitted, got)
        carried = missing_record_source(self.workflow(), self.triple())['carry']
        self.assertTrue(any(r['source'] == {'record': proposal['id']} and r['predecessor'] == old for r in carried))


class HumanRelations(clearance.ClearanceFixture):
    send_human = clearance.HumanClearance.send_human
    answer = clearance.HumanClearance.answer

    def test_b3_known_author_cannot_self_attest_at_relation_owner(self):
        root, _ = self.raise_root()
        value, _ = self.resolution(root, action='NOT_APPLICABLE')
        for attest in (False, True):
            answer = self.answer(root, value, attest=attest)
            j = self.frame_workflow().d.j
            self.assertFalse(j.independent_of(answer['id'], frozenset({self.human()})))
            self.assertFalse(j.independent_of(answer['id'], frozenset({self.human(), 'UNKNOWN'})))
            self.assertEqual(j.independent_of(answer['id'], frozenset({'UNKNOWN'})), attest)
            self.assertTrue(j.independent_of(answer['id'], frozenset({'agent:unrelated/1'})))
            # SD-287 (Q37 option A): on /4 the shared relation no longer admits an attested recorded author either
            self.assertIsNone(j._independent(j.s.record(answer['id']), frozenset({self.human()})))

    def test_b3_owner_in_original_asserter_lineage_never_clears(self):
        root, original = self.raise_root()
        # Use the Issuer's supported input-session declaration. The real
        # authentication owner retains this human in the asserter closure.
        issued = self.dependent_issue([self.human()])
        inv, objects = self.typed(state='UNKNOWN')
        assertion = copy.deepcopy(original['fields']['slots']['missing_records']['entries'][0])
        inv['entries'] = [assertion]
        result, _ = self.review_return(issued, inv, objects, outcome='BLOCKED')
        self.assertIn(self.human(), result['binding']['lineage'])
        root = {'result': result['id'], 'entry': assertion['id']}
        value, _ = self.resolution(root, action='NOT_APPLICABLE')
        for attest in (False, True):
            answer = self.answer(root, value, attest=attest)
            source = self.source()
            row = next(d for d in source['dispositions'] if d['ref'] == {'answer': answer['id'], 'resolution': 'r'})
            self.assertFalse(row['effective'])
            self.assertIn('NONINDEPENDENT_ASSERTER', row['reasons'])
            self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['state'], 'OPEN')
            exclusions = gate_exclusions(self.frame_workflow(), self.target())
            self.assertIn(root, [r['gap'] for r in exclusions['missing_records']])
            from ssds.admission.legality import Legality
            from ssds.admission.currency import Currency
            w = self.frame_workflow()
            gate = next(g for g in w.of_kind('GATE') if g.target['subject'] == self.target())
            accept = at_schema(record('GATE_DECISION', actor=self.human(), frame={'transformation': self.x},
                target={**gate.target, 'core': 'sha256:' + 'a'*64}, outcome='ACCEPT', fields={
                    'adequacy': 'ADEQUATE', 'qualification': 'UNQUALIFIED'}))
            self.assertIn('OBLIGATION_GATE_MISSING_RECORDS',
                          Legality(w.d, Currency(w.d).locate).codes(accept, w.d))

            from ssds.derivation import gate_core_projection, gate_material_projection
            w = self.frame_workflow()
            gate = next(g for g in w.of_kind('GATE') if g.target['subject'] == self.target())
            head = {'label': 'QUALIFIED', 'qualification': 'QUALIFIED', 'position': w.s.n,
                    'digest': w.s.h.chain.entries[w.s.n].digest}
            shown = gate_material_projection(gate_core_projection(w, gate, head, 'sha256:' + 'a'*64))
            self.assertEqual(next(r for r in shown['missing_records']['roots'] if r['gap'] == root)['state'], 'OPEN')
            self.assertFalse(next(d for d in shown['missing_records']['dispositions']
                                 if d['ref'] == {'answer': answer['id'], 'resolution': 'r'})['effective'])



    def test_n4_schema_valid_human_proposals_with_missing_references_have_no_relief(self):
        root, _ = self.raise_root()
        for alteration, reason in (('evidence', 'EVIDENCE_UNAVAILABLE'), ('replaces', 'REPLACEMENT_INVALID')):
            value, _ = self.resolution(root, action='NOT_APPLICABLE')
            absent = 'sha256:' + 'd' * 64
            value[alteration] = [absent] if alteration == 'evidence' else [{'answer': absent, 'resolution': 'absent'}]
            answer = self.answer(root, value)
            row = next(d for d in self.source()['dispositions'] if d['ref'] == {'answer': answer['id'], 'resolution': 'r'})
            self.assertFalse(row['effective'])
            self.assertIn(reason, row['reasons'])
            self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['state'], 'OPEN')


class WitnessCarry(clearance.ClearanceFixture):
    def test_b1_eligible_witness_cannot_screen_entry_only_predecessor_root(self):
        old = dict(zip(('subject', 'scope_id', 'rev'), self.w().s.subject_triple('s1')))
        self.assertNotEqual(old, self.target())
        _, issued, _ = self.dispatch()
        inv, objects = self.typed(state='UNKNOWN')
        inv['entries'] = [{'id': 'old', 'targets': [old], 'class': 'BLOCKER',
            'missing': {'record': self.result['id']}, 'reason': inv['coverage']['basis'], 'continuation': None}]
        original, _ = self.review_return(issued, inv, objects, outcome='BLOCKED')
        root = {'result': original['id'], 'entry': 'old'}
        before = self.source()
        _, issued, _ = self.dispatch()
        inv, objects = self.typed(examined=[r['source'] for r in before['sources']])
        witness, _ = self.review_return(issued, inv, objects, outcome='BLOCKED')
        source = self.source()
        self.assertTrue(next(w for w in source['witnesses'] if w['result'] == witness['id'])['eligible'])
        self.assertEqual(source['coverage']['unexamined'], [])
        self.assertEqual(source['coverage']['unavailable'], [])
        self.assertEqual(source['coverage']['state'], 'UNKNOWN')
        self.assertEqual(next(r for r in source['roots'] if r['gap'] == root)['state'], 'CARRY')
        self.assertFalse(next(r for r in source['carry'] if r['source'] == {'record': original['id']})['screened'])


def replace_owner(t, new_owner):
    """Real host-signed fixture lifecycle; production policy adoption is unbuilt."""
    from ssds.ledger.append import append_entry, write_checkpoint
    from ssds.ledger.qualification import FileWitness
    from ._fixtures import entry
    import hashlib
    s = t.frame_workflow().s
    old = s.h.ruleset(s.n)
    data = s.h.objects[old['policy']].replace(t.human().encode(), new_owner.encode())
    digest = 'sha256:' + hashlib.sha256(data).hexdigest()
    lifecycle = at_schema(record('RULESET_ADOPTION', target=None, actor=t.human(),
                         fields={'system': old['system'], 'policy': digest,
                                 'analyzers': json.loads(s.h.objects[old['analyzers']])}))
    last = t.entries()[-1]
    body = entry('demo', last.position + 1, last.digest, t.admission.key, lifecycle=lifecycle, obs=t.baseline)
    body['schema'] = 2
    made = append_entry(t.home.ledger_repository('demo'), body, t.admission.key, last.commit, objects={digest: data})
    write_checkpoint(FileWitness(t.home.witness_root), made.checkpoint)


class CurrentOwner(HumanRelations):
    test_b3_known_author_cannot_self_attest_at_relation_owner = None
    test_b3_owner_in_original_asserter_lineage_never_clears = None
    test_n4_schema_valid_human_proposals_with_missing_references_have_no_relief = None

    def test_n2_removed_current_owner_has_no_relief(self):
        from ssds.ledger.read import human_key_id
        root, _ = self.raise_root()
        value, _ = self.resolution(root, action='NOT_APPLICABLE')
        answer = self.answer(root, value)
        before = self.source()
        self.assertTrue(next(d for d in before['dispositions'] if d['ref']['answer'] == answer['id'])['effective'])
        replace_owner(self, human_key_id(self.public_b))
        self.assertIsNone(self.admission.chain().halt)
        after = self.source()
        row = next(d for d in after['dispositions'] if d['ref']['answer'] == answer['id'])
        self.assertFalse(row['effective'])
        self.assertIn('UNAUTHORIZED_HUMAN', row['reasons'])
        self.assertEqual(next(r for r in after['roots'] if r['gap'] == root)['state'], 'OPEN')


from . import test_admission_genesis as genesis_tests


class GenesisVersion(genesis_tests.GenesisFixture):
    def test_n5_schema2_signed_genesis_is_refused_before_creation(self):
        from ssds.admission.genesis import (prepare_genesis, admit_genesis, genesis_approval_message, GenesisRefused)
        from ssds.core.api.v1 import canonical_json
        from ._fixtures import sshsig
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        proposal = json.loads((prepared.workspace / 'proposal.json').read_bytes())
        proposal = at_schema(proposal)
        message = genesis_approval_message(proposal)
        (prepared.workspace / 'proposal.json').write_bytes(canonical_json(proposal))
        (prepared.workspace / 'approval-message.txt').write_bytes(message)
        with self.assertRaises(GenesisRefused) as refused:
            admit_genesis(self.home, 'demo', sshsig(self.private, message))
        self.assertIn('schema', str(refused.exception))
        self.assertFalse(self.home.ledger_repository('demo').exists())


class SubjectAuthor(clearance.ClearanceFixture):
    send_human = clearance.HumanClearance.send_human
    answer = clearance.HumanClearance.answer

    def issue_for(self, obligation, contract=None, route='HARNESS', *, ruleset=None):
        # Configure the real Issuer's supported input lineage for the actual
        # author task. Keep all issuance/authentication/authorship owners real.
        from unittest import mock
        if obligation.kind != 'AUTHOR':
            return super().issue_for(obligation, contract, route, ruleset=ruleset)
        original = type(self.issuer).issue
        def issue(instance, **kwargs):
            return original(instance, **{**kwargs, 'input_sessions': [self.human()]})
        with mock.patch.object(type(self.issuer), 'issue', issue):
            return super().issue_for(obligation, contract, route, ruleset=ruleset)

    def test_b3_recorded_subject_author_owner_never_clears(self):
        root, _ = self.raise_root()
        self.assertIn(self.human(), self.result['binding']['lineage'])
        value, _ = self.resolution(root, action='NOT_APPLICABLE')
        for attest in (False, True):
            answer = self.answer(root, value, attest=attest)
            j = self.frame_workflow().d.j
            self.assertFalse(j.independent_of_subject(answer['id'], self.target()))
            row = next(d for d in self.source()['dispositions'] if d['ref'] == {'answer': answer['id'], 'resolution': 'r'})
            self.assertFalse(row['effective'])
            self.assertIn('NONINDEPENDENT_SUBJECT', row['reasons'])
            self.assertEqual(next(r for r in self.source()['roots'] if r['gap'] == root)['state'], 'OPEN')
            exclusions = gate_exclusions(self.frame_workflow(), self.target())
            self.assertIn(root, [r['gap'] for r in exclusions['missing_records']])
            from ssds.admission.legality import Legality
            from ssds.admission.currency import Currency
            w = self.frame_workflow()
            gate = next(g for g in w.of_kind('GATE') if g.target['subject'] == self.target())
            accept = at_schema(record('GATE_DECISION', actor=self.human(), frame={'transformation': self.x},
                target={**gate.target, 'core': 'sha256:' + 'a'*64}, outcome='ACCEPT', fields={
                    'adequacy': 'ADEQUATE', 'qualification': 'UNQUALIFIED'}))
            self.assertIn('OBLIGATION_GATE_MISSING_RECORDS',
                          Legality(w.d, Currency(w.d).locate).codes(accept, w.d))

            from ssds.derivation import gate_core_projection, gate_material_projection
            w = self.frame_workflow()
            gate = next(g for g in w.of_kind('GATE') if g.target['subject'] == self.target())
            head = {'label': 'QUALIFIED', 'qualification': 'QUALIFIED', 'position': w.s.n,
                    'digest': w.s.h.chain.entries[w.s.n].digest}
            shown = gate_material_projection(gate_core_projection(w, gate, head, 'sha256:' + 'a'*64))
            self.assertEqual(next(r for r in shown['missing_records']['roots'] if r['gap'] == root)['state'], 'OPEN')
            self.assertFalse(next(d for d in shown['missing_records']['dispositions']
                                 if d['ref'] == {'answer': answer['id'], 'resolution': 'r'})['effective'])


    def test_q37_attested_recorded_author_is_not_independent_on_four(self):
        review = at_schema(record('REVIEW', target=self.target(), outcome='NO_PASS', actor=self.human(),
                    frame={'transformation': self.x}, basis=[{'mode': 'content',
                    'target': {'unit': 's1', 'rev': self.target()['rev']}, 'class': 'EXACT'}]))
        attestation = at_schema(record('NON_AUTHORSHIP_ATTESTATION', target={'record': review['id']},
                                       outcome='NOT_AUTHOR', actor=self.human()))
        self.assertIn(review['id'], self.send_human([review, attestation]).admitted)
        w = self.frame_workflow()
        authors = w.d.j.judged_authors(review['id'], w.s.position_of(review['id']))
        self.assertIn(self.human(), authors)
        # SD-287 (Q37 option A): repaired on /4; this cell reported the unrepaired reach (nonind False,
        # independent_of_collected True) before the repair.
        self.assertTrue(w.d.j.nonind(review['id']))
        self.assertFalse(w.d.j.independent_of_collected(review['id'], frozenset({self.human()})))
        self.assertFalse(w.d.j.independent_of_subject(review['id'], self.target()))
