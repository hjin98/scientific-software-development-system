"""L9h H01-H04/H08-H09: bounded /4 policy adoption, signed scratch histories only."""
import json
import unittest
from types import SimpleNamespace

from ssds.derivation.state import Policy, policy_at


def retain(case, name, value):
    """Inspectable synthetic evidence inside this test's own temporary folder; an external runner archives it."""
    from pathlib import Path
    case._l9h_event = getattr(case, '_l9h_event', 0) + 1
    directory = Path(case.root) / 'l9h-retained'
    directory.mkdir(exist_ok=True)
    (directory / f'{case._l9h_event:03d}-{name}.json').write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')


class Grammar(unittest.TestCase):
    def test_h01_exact_members_and_old_systems(self):
        prefix = b'schema = 1\n[domains.D1]\n'
        for value in (None, '[]', '["human:owner"]', '["human:unknown", "human:owner"]'):
            data = prefix + (b'' if value is None else f'missing_record_stakeholders = {value}\n'.encode())
            for system in ('ssds-rules/1', 'ssds-rules/2', 'ssds-rules/3', 'ssds-rules/4'):
                with self.subTest(value=value, system=system):
                    if value is not None and system != 'ssds-rules/4':
                        with self.assertRaises(ValueError):
                            Policy.parse(data, system=system)
                    else:
                        self.assertEqual(Policy.parse(data, system=system).get('D1', 'missing_record_stakeholders'),
                                         () if value is None else json.loads(value))
        for value in ('"human:x"', '{}', '[1]', '["human:x", "human:x"]', '["agent:x"]', '["machinery:x"]',
                      '["human:"]', '["class:HUMAN"]', '["*"]', '["human:*"]', '["human:?"]',
                      '["human:[x]"]', '[" human:x"]', '["human:x "]'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Policy.parse(prefix + f'missing_record_stakeholders = {value}\n'.encode(), system='ssds-rules/4')

    def test_h01_invalid_policy_is_not_a_cached_empty_policy(self):
        for data in (b'schema = 1\ndomains = 7', b'schema = 1\n[domains]\nD1 = 7'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                Policy.parse(data, system='ssds-rules/4')
            h = SimpleNamespace(objects={'policy': data},
                    ruleset=lambda n: {'system': 'ssds-rules/4', 'policy': 'policy'})
            self.assertIsNone(policy_at(h, 0))
            self.assertIsNone(policy_at(h, 0))
        self.assertEqual(Policy.parse(None), Policy({}))
        self.assertEqual(Policy.parse(b'', system='ssds-rules/3'), Policy({}))

    def test_repair_legacy_domain_shapes_and_empty_policy_defaults(self):
        for system in ('ssds-rules/1', 'ssds-rules/2', 'ssds-rules/3', 'ssds-rules/4'):
            self.assertEqual(Policy.parse(b'', system=system), Policy({}))
            h = SimpleNamespace(objects={'policy': b''},
                ruleset=lambda n: {'system': system, 'policy': 'policy'})
            self.assertEqual(policy_at(h, 0), Policy({}))
        for value in ('[]', '""', '["owner"]', '["gates", "owner"]'):
            for system in ('ssds-rules/1', 'ssds-rules/2', 'ssds-rules/3'):
                with self.subTest(value=value, system=system):
                    data = f'schema = 1\n[domains]\nD9 = {value}\n'.encode()
                    self.assertEqual(Policy.parse(data, system=system).domains['D9'], json.loads(value))
                    with self.assertRaises(ValueError):
                        Policy.parse(data, system='ssds-rules/4')

    def test_repair_record_ruleset_citation_preserves_known_identity(self):
        from ssds.derivation import KNOWN_ANALYZER_SETS, record_ruleset
        for identity, members in KNOWN_ANALYZER_SETS.items():
            citation = {'system': 'ssds-rules/4', 'policy': 'sha256:' + 'a' * 64, 'analyzers': identity}
            self.assertEqual(record_ruleset(citation), citation)
            adopted = {**citation, 'analyzers': list(reversed(sorted(members))), 'doctrine': 'inert citation extra'}
            self.assertEqual(record_ruleset(adopted), citation)
            self.assertIsInstance(adopted['analyzers'], list)
            with self.assertRaises(ValueError):
                record_ruleset({**adopted, 'analyzers': sorted(members) * 2})
        with self.assertRaises(ValueError):
            record_ruleset({**citation, 'analyzers': ['unknown']})

    def test_h01_h08_parse_cache_binds_system_in_both_orders(self):
        data = b'schema = 1\n[domains.D1]\nmissing_record_stakeholders = []\n'
        for systems in (('ssds-rules/4', 'ssds-rules/3'), ('ssds-rules/3', 'ssds-rules/4')):
            cache = {}
            readers = [SimpleNamespace(objects={'same-policy': data}, _policies=cache,
                        ruleset=lambda n, system=system: {'system': system, 'policy': 'same-policy'})
                       for system in systems]
            # Separate pinned readers, sharing only a parse cache for this discriminator; no system transition.
            for n in (0, 1, 0, 1):
                self.assertEqual(policy_at(readers[n], 0) is not None, systems[n] == 'ssds-rules/4')

from dataclasses import replace
from unittest import mock

from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.admission.request import EntryInvalid, AdmissionHalted, BoundaryRefused
from ssds.admission.ruleset import (AdoptionInvalid, LifecycleRefused, digest, impact, prepare_adoption)
from ssds.derivation import History, State, Support, Workflow, derive, policy_refusal_detail
from ssds.interface.render import Renderer
from ssds.ledger.append import AppendRefused
from ssds.ledger.read import human_key_id, with_id
from ._fixtures import record, sshsig, human_key
from .test_gate_source_schema2 import SchemaFixture, at_schema
from .test_gate_producer_slice1 import GateFixture


class AdoptionFixture(SchemaFixture):
    def setUp(self):
        super().setUp()
        self.migrate()
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({'RULESET_ADOPTION', 'SCHEMA_MIGRATION'}))

    def history(self):
        return self.workflow().s.h

    def policy_bytes(self):
        h = self.history()
        return h.objects[h.ruleset(h.last)['policy']]

    def policy(self, members=()):
        # The fixture's selected policy ends in [domains.D3].
        lines = self.policy_bytes().decode().splitlines()
        lines = [line for line in lines if not line.startswith('missing_record_stakeholders')]
        return ('\n'.join(lines) + '\nmissing_record_stakeholders = ' + json.dumps(list(members)) + '\n').encode()

    def adoption(self, data, **fields):
        old = self.history().ruleset(self.history().last)
        return at_schema(record('RULESET_ADOPTION', target=None, actor=self.human(),
                  fields={**old, 'policy': digest(data), 'analyzers': sorted(self.workflow().s.analyzer_set), **fields}))

    def submit_adoption(self, rec, objects=None, showing=None, private=None, signature=None):
        if showing is not None:
            retain(self, 'submitted-showing', {'submitted': rec['id'], 'showing': showing})
        signature = signature or sshsig(private or self.private, self.admission.lifecycle_message(rec))
        head = self.admission.chain().entries[-1]
        from ssds.admission.checks import over_bounds, oversize, secret_detected
        safe = not (over_bounds(rec) or oversize(rec) or secret_detected(rec))
        retain(self, 'lifecycle-submission', {'submitted': rec['id'], 'position': head.position + 1,
                    'head': head.digest, 'signature': signature, 'record': rec if safe else None,
                    'record_withheld_for_bounds_or_secret': not safe})
        return self.admission.admit_lifecycle(rec, signature, self.baseline, objects=objects, showing=showing)

    def enact(self, data, actor=None, private=None):
        p = prepare_adoption(self.admission, actor or self.human(), data)
        position = self.submit_adoption(p.record, p.objects, p.showing, private)
        return position, p

    def refusal(self, rec, objects, code, showing=None):
        with self.assertRaises(LifecycleRefused) as got:
            self.submit_adoption(rec, objects, showing)
        refusal = got.exception
        self.assertEqual(refusal.code, code)
        chain = self.admission.chain()
        self.assertIsNone(chain.halt)
        entry = chain.entries[refusal.position]
        self.assertEqual(entry.digest, refusal.receipt)
        self.assertEqual((entry.entry['entry_kind'], entry.lifecycle, entry.records), ('ADMISSION', None, []))
        a = entry.entry['admission']
        self.assertEqual((a['decision'], a['base_commit'], a['admitted_commit'], a['integrates'], a['adopted_deltas']),
                         ('REJECT', self.baseline, self.baseline, None, []))
        self.assertEqual(a['refused'], [{'record_id': rec['id'], 'reasons': [code], 'object': rec['id']}])
        self.assertEqual(json.loads(entry.objects[rec['id']]), {k: v for k, v in rec.items() if k != 'id'})
        retain(self, 'held-refusal', policy_refusal_detail(self.history(), refusal.position))
        return refusal


class Adoption(AdoptionFixture):
    def test_h02_h04_prepared_signed_held_retained_and_inert_file_edit(self):
        old = self.history().ruleset(self.history().last)['policy']
        data = self.policy([human_key_id(self.public_b)])
        (self.product / '.ssds/policy.toml').write_bytes(data)
        self.assertEqual(self.history().ruleset(self.history().last)['policy'], old)
        p = prepare_adoption(self.admission, self.human(), data)
        self.assertEqual((p.showing['prior_policy'], p.showing['proposed_policy']), (old, digest(data)))
        self.assertEqual(p.showing['memberships'], [{'domain': 'D3', 'before': [], 'after': [human_key_id(self.public_b)]}])
        self.assertTrue(p.showing['contexts'])
        for ctx in p.showing['contexts']:
            self.assertEqual(set(ctx), {'frame', 'before', 'after'})
            self.assertEqual(set(ctx['before']), {'gaps'})
            self.assertEqual(set(ctx['after']), {'gaps'})
        self.assertEqual(p.showing['invariants']['structure_revisions_legality_quarantine'],
                         'checked unchanged in every frame')
        pos = self.submit_adoption(p.record, p.objects, p.showing)
        entry = self.admission.chain().entries[pos]
        self.assertEqual(entry.lifecycle['kind'], 'RULESET_ADOPTION')
        self.assertEqual(entry.objects[digest(data)], data)
        self.assertEqual(self.workflow().s.policy.get('D3', 'missing_record_stakeholders'), [human_key_id(self.public_b)])
        self.assertEqual(self.admission.qualification(self.admission.chain()).head, pos)
        self.assertEqual(self.home.high_water('demo').get().position, pos)
        self.assertIn('approval', entry.lifecycle['provenance'])
        with self.assertRaises(EntryInvalid):
            self.submit_adoption(p.record, p.objects, p.showing)
        self.enact(self.policy([]))
        self.assertEqual(self.workflow().s.policy.get('D3', 'missing_record_stakeholders'), [])

    def test_h03_grammar_receipt_detail_restart_retry_and_prior_policy(self):
        old = self.policy_bytes()
        data = self.policy().replace(b'[]', b'["human:*"]')
        rec = self.adoption(data)
        self.assertIsNotNone(policy_at(self.history(), self.history().last))
        refusal = self.refusal(rec, {digest(data): data}, 'SCHEMA_POLICY')
        chain = self.admission.chain()
        self.assertEqual(set(chain.entries[refusal.position].objects), {rec['id'], digest(data)})
        restarted = History(chain, self.trees)
        detail = Renderer(Workflow(Support(State(restarted))), {}, lambda *_: None).ruleset_refusal(refusal.position)
        self.assertEqual((detail['submitted'], detail['policy'], detail['grammar']),
                         (rec['id'], digest(data), 'ssds-rules/4'))
        self.assertIn('missing_record_stakeholders[0]', detail['detail'])
        self.assertEqual(self.policy_bytes(), old)
        self.assertIsNotNone(policy_at(restarted, restarted.last))
        # No local policy input: retained bytes alone suffice to refuse the next freshly signed retry.
        second = self.refusal(rec, None, 'SCHEMA_POLICY')
        self.assertGreater(second.position, refusal.position)
        self.assertEqual(policy_refusal_detail(self.history(), refusal.position), detail)
        self.assertNotIn(rec['id'], self.workflow().s.records)

    def test_h03_prior_boundaries_do_not_claim_grammar(self):
        valid = self.policy(['human:unknown'])
        for case, data, code in (
            ('missing', valid, 'REF_OBJECT'), ('mismatch', valid, 'REF_OBJECT'),
            ('size', b'#' + b'a' * (1 << 20), 'SCHEMA_BOUND'),
            ('depth', b'schema = 1\nx = ' + b'[' * 65 + b'1' + b']' * 65, 'SCHEMA_BOUND'),
            ('secret', b'schema = 1\n# -----BEGIN PRIVATE KEY-----\n', 'SECRET_DETECTED'),
            ('raw-secret', b'broken = [\n# -----BEGIN PRIVATE KEY-----', 'SECRET_DETECTED'),
            ('decoded-secret', b'schema = 1\nx = "\\u0073k-abcdefghijklmnopqrstuvwxy"', 'SECRET_DETECTED'),
            ('toml', b'schema = 1\nx = [', 'SCHEMA_POLICY'),
            ('utf8', b'\xffschema = 1', 'SCHEMA_POLICY'), ('empty', b'', 'SCHEMA_POLICY'),
            ('schema', b'schema = true', 'SCHEMA_POLICY')):
            with self.subTest(case=case):
                rec = self.adoption(data)
                objects = None if case == 'missing' else {digest(data): b'wrong' if case == 'mismatch' else data}
                got = self.refusal(rec, objects, code)
                stored = self.admission.chain().entries[got.position].objects
                if code in ('SECRET_DETECTED', 'SCHEMA_BOUND', 'REF_OBJECT') or case == 'utf8':
                    self.assertNotIn(digest(data), stored)
                else:
                    self.assertIn(digest(data), stored)
                self.assertEqual(self.history().ruleset(self.history().last)['policy'], digest(self.policy_bytes()))
        rec = self.adoption(valid)
        malformed = with_id({**rec, 'fields': {**rec['fields'], 'extra': True}})
        self.refusal(malformed, {digest(valid): valid}, 'SCHEMA_RECORD')
        bad_record = with_id({**rec, 'provenance': {'toolchain': 'x' * 5000}})
        count = len(self.entries())
        with self.assertRaises(AdoptionInvalid) as error:
            self.submit_adoption(bad_record)
        self.assertEqual(error.exception.code, 'SCHEMA_BOUND')
        self.assertEqual(len(self.entries()), count)

    def test_h04_unsupported_operation_remainder_analyzers_doctrine_and_no_showing(self):
        data = self.policy(['human:unknown'])
        rec = self.adoption(data)
        for fields in ({'system': 'ssds-rules/3'}, {'system': 'ssds-rules/5'}, {'analyzers': []},
                       {'analyzers': rec['fields']['analyzers'] * 2}, {'analyzers': ['unknown']},
                       {'doctrine': {'version': '7.2.1', 'source': 'f' * 40}}):
            with self.subTest(fields=fields):
                self.refusal(self.adoption(data, **fields), {digest(data): data}, 'SCHEMA_UNSUPPORTED')
        changed = data.replace(b'gates = ["ordinary"]', b'gates = []')
        self.refusal(self.adoption(changed), {digest(changed): changed}, 'SCHEMA_UNSUPPORTED')
        self.refusal(rec, {digest(data): data}, 'REF_ADOPTION')
        self.refusal(rec, {digest(data): data, 'sha256:' + '0' * 64: b'extra'}, 'SCHEMA_UNSUPPORTED')

    def test_h02_authentication_head_tamper_and_pre_effect_showing(self):
        data = self.policy(['human:unknown'])
        p = prepare_adoption(self.admission, self.human(), data)
        signature = sshsig(self.private, self.admission.lifecycle_message(p.record))
        before = len(self.entries())
        for actor, cls, private in (('human:unknown', 'HUMAN', self.private),
                                    (self.human(), 'MACHINERY', self.private),
                                    (self.human(), 'HUMAN', self.private_b)):
            rec = with_id({**p.record, 'actor': actor, 'actor_class': cls})
            with self.assertRaises(EntryInvalid):
                self.submit_adoption(rec, p.objects, p.showing, private)
            self.assertEqual(len(self.entries()), before)
        # A real intervening signed request moves the head; the old approval cannot be replayed.
        self.send(at_schema(self.as_human(record('FINDING', target={'units': ['guide']},
                                                fields={'materiality': 'ROUTINE'}))))
        with self.assertRaises(EntryInvalid):
            self.submit_adoption(p.record, p.objects, p.showing, signature=signature)
        # A fresh signature cannot reuse an old showing.
        self.refusal(p.record, p.objects, 'REF_ADOPTION', p.showing)
        fresh = prepare_adoption(self.admission, self.human(), data)
        self.refusal(fresh.record, {digest(data): b'tampered'}, 'REF_OBJECT', fresh.showing)

    def test_h04_cas_and_provisional_witness_report_no_premature_success(self):
        data = self.policy(['human:unknown'])
        p = prepare_adoption(self.admission, self.human(), data)
        before = len(self.entries())
        with mock.patch('ssds.admission.engine.append_entry', side_effect=AppendRefused('race')):
            with self.assertRaises(AppendRefused):
                self.submit_adoption(p.record, p.objects, p.showing)
        self.assertEqual(len(self.entries()), before)
        with mock.patch.object(type(self.admission), 'distribute', side_effect=AdmissionHalted('witness offline')):
            with self.assertRaises(AdmissionHalted):
                self.submit_adoption(p.record, p.objects, p.showing)
        self.assertEqual(len(self.entries()), before + 1)
        self.assertLess(self.admission.qualification(self.admission.chain()).head, self.entries()[-1].position)
        held = self.admission.held_head()
        self.assertEqual(self.admission.qualification(held).head, held.entries[-1].position)

    def test_h09_f1_and_ordinary_lifecycle_path_remain_closed(self):
        data = self.policy(['human:unknown'])
        p = prepare_adoption(self.admission, self.human(), data)
        from ssds.admission.request import shadow_boundary
        guarded = replace(self.admission, entry_policy=shadow_boundary)
        with mock.patch.object(type(guarded), 'held_head', side_effect=AssertionError('entry policy must run first')):
            with self.assertRaises(BoundaryRefused):
                guarded.admit_lifecycle(p.record, 'not-a-signature', self.baseline, objects=p.objects, showing=p.showing)
            with self.assertRaises(BoundaryRefused):
                prepare_adoption(guarded, self.human(), data)
        got = self.send(p.record)
        self.assertNotIn(p.record['id'], got.admitted)
        self.assertEqual(self.history().ruleset(self.history().last)['policy'], digest(self.policy_bytes()))


class OldSystem(GateFixture):
    SYSTEM = 'ssds-rules/1'

    def test_h09_old_system_and_schema_one_fail_closed(self):
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({'RULESET_ADOPTION'}))
        h = self.workflow().s.h
        rules = h.ruleset(h.last)
        data = b'schema = 1\n[domains.D1]\nmissing_record_stakeholders = []\n'
        rec = record('RULESET_ADOPTION', target=None, actor=self.human(),
                     fields={**rules, 'policy': digest(data), 'analyzers': sorted(self.workflow().s.analyzer_set)})
        count = len(self.entries())
        with self.assertRaises(AdoptionInvalid) as got:
            self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)),
                                          self.baseline, objects={digest(data): data})
        self.assertEqual(got.exception.code, 'SCHEMA_UNSUPPORTED')
        self.assertEqual(len(self.entries()), count)


class OldSystem2(OldSystem):
    SYSTEM = 'ssds-rules/2'


class OldSystem3(OldSystem):
    SYSTEM = 'ssds-rules/3'


class SchemaOne4(OldSystem):
    SYSTEM = 'ssds-rules/4'

from .test_admission_genesis import GenesisFixture
from ._fixtures import commit
from ssds.admission.ruleset import selected_policy


class LocalGrammar(GenesisFixture):
    def test_h01_genesis_uses_requested_system_and_reports_only_local_errors(self):
        for system in ('ssds-rules/1', 'ssds-rules/2', 'ssds-rules/3', 'ssds-rules/4'):
            data = b'schema = 1\n[domains.D1]\nmissing_record_stakeholders = []\n'
            (self.product / '.ssds/policy.toml').write_bytes(data)
            self.baseline = commit(self.product, 'fixture policy grammar')
            prepared = prepare_genesis(self.spec(system=system), self.home, self.trees)
            retain(self, 'genesis-preflight', {'system': system, 'valid': prepared.valid,
                                                'problems': list(prepared.problems)})
            self.assertEqual(prepared.valid, system == 'ssds-rules/4', prepared.problems)
            if system != 'ssds-rules/4':
                self.assertTrue(any(p.startswith('policy:') for p in prepared.problems))
                self.assertFalse(any('SCHEMA_POLICY' in p for p in prepared.problems))
            self.assertFalse(self.home.ledger_repository('demo').exists())
            if system == 'ssds-rules/4':
                admitted = admit_genesis(self.home, 'demo', sshsig(self.private, prepared.message), fixture_ruleset=True)
                self.assertIsNotNone(admitted)


class AdditionalAdoption(AdoptionFixture):
    def test_repair_malformed_policy_identity_is_grammar_not_secret(self):
        # The policy contains the fixture's real fingerprint string values.
        data = self.policy([self.human()]) + b'broken = [\n'
        refusal = self.refusal(self.adoption(data), {digest(data): data}, 'SCHEMA_POLICY')
        self.assertEqual(self.entries()[-1].objects[digest(data)], data)
        detail = policy_refusal_detail(self.history(), refusal.position)
        self.assertNotIn('withheld', detail['detail'])
        self.assertIn('Invalid value', detail['detail'])

    def test_repair_unhashable_runner_kind_has_retained_grammar_receipt(self):
        data = self.policy() + (b'\n[runners.x]\nkind = []\nkeys = ["key"]\n'
                               b'attributes = []\nobserves_outside_reads = true\n')
        prior = self.history().ruleset(self.history().last)
        refusal = self.refusal(self.adoption(data), {digest(data): data}, 'SCHEMA_POLICY')
        self.assertEqual(self.entries()[-1].objects[digest(data)], data)
        self.assertIn('unhashable', policy_refusal_detail(self.history(), refusal.position)['detail'])
        self.assertEqual(self.history().ruleset(self.history().last), prior)

    def test_repair_malformed_policy_secrets_remain_withheld(self):
        token = 'aB3dE6gH9jK2mN5pQ8sT1vW4yZ7cF0iL'
        for suffix in (f'# {token}\nbroken = [', f'"{token}" = 1\nbroken = [',
                       f'x = "{token}"\nbroken = [',
                       f'x = "{token}',
                       'x = "\\u0073k-abcdefghijklmnopqrstuvwxy"\nbroken = [',
                       'x = "-----BEGIN PRIVATE KEY-----"\nbroken = ['):
            with self.subTest(suffix=suffix):
                data = self.policy([self.human()]) + suffix.encode()
                self.refusal(self.adoption(data), {digest(data): data}, 'SECRET_DETECTED')
                self.assertNotIn(digest(data), self.entries()[-1].objects)
        for suffix in (b'x = "\\u0061"\nbroken = [', b'broken = [\xff'):
            data = self.policy([self.human()]) + suffix
            refusal = self.refusal(self.adoption(data), {digest(data): data}, 'SCHEMA_POLICY')
            self.assertNotIn(digest(data), self.entries()[-1].objects)
            self.assertIn('withheld', policy_refusal_detail(self.history(), refusal.position)['detail'])

    def test_h03_raw_malformed_escaping_record_secret_and_active_version(self):
        data = b'schema = 1\nx = ["\\u0061"'
        rec = self.adoption(data)
        refusal = self.refusal(rec, {digest(data): data}, 'SCHEMA_POLICY')
        self.assertNotIn(digest(data), self.entries()[-1].objects)
        self.assertIn('withheld', policy_refusal_detail(self.history(), refusal.position)['detail'])
        deep = b'schema = 1\nx = ' + b'[' * 2048 + b'1' + b']' * 2048
        self.refusal(self.adoption(deep), {digest(deep): deep}, 'SCHEMA_BOUND')
        valid = self.policy(['human:unknown'])
        rec = self.adoption(valid)
        secret = with_id({**rec, 'provenance': {'toolchain': '-----BEGIN PRIVATE KEY-----'}})
        before = len(self.entries())
        with self.assertRaises(AdoptionInvalid) as got:
            self.submit_adoption(secret)
        self.assertEqual(got.exception.code, 'SECRET_DETECTED')
        self.assertEqual(len(self.entries()), before)
        self.refusal(at_schema(rec, 1), {digest(valid): valid}, 'SCHEMA_UNSUPPORTED')
        self.refusal(with_id({**rec, 'frame': {'transformation': 'sha256:' + 'a'*64}}),
                     {digest(valid): valid}, 'SCHEMA_RECORD')

    def test_h04_unknown_prior_analyzers_policy_and_remainder_are_closed(self):
        data = self.policy(['human:unknown'])
        rec = self.adoption(data)
        with mock.patch.dict('ssds.admission.ruleset.KNOWN_ANALYZER_SETS', {}, clear=True):
            self.refusal(rec, {digest(data): data}, 'SCHEMA_UNSUPPORTED')
            with self.assertRaises(AdoptionInvalid) as got:
                prepare_adoption(self.admission, self.human(), data)
            self.assertEqual(got.exception.code, 'SCHEMA_UNSUPPORTED')
        h = self.history()
        old_digest = h.ruleset(h.last)['policy']
        # Below the selected-policy validator: model loss/corruption of its supplied retained-content input.
        # Positive Admission and replay claims use the actual ledger, never this altered input.
        original = h.objects.pop(old_digest)
        with self.assertRaises(AdoptionInvalid) as got:
            selected_policy(h, rec, {digest(data): data})
        self.assertEqual(got.exception.code, 'REF_OBJECT')
        for prior in (b'schema = true', original.replace(b'schema = 1', b'schema = true'),
                      b'broken = [', b'schema = 1\n[domains.D3]\nbad_key = []',
                      b'schema = 1\n[runners.x]\nkind = []\nkeys = ["key"]\n'
                      b'attributes = []\nobserves_outside_reads = true\n'):
            h.objects[old_digest] = prior
            with self.subTest(prior=prior), self.assertRaises(AdoptionInvalid) as got:
                selected_policy(h, rec, {digest(data): data})
            self.assertEqual(got.exception.code, 'SCHEMA_UNSUPPORTED')
        changed = data + b'\n[domains.D9]\n'
        self.refusal(self.adoption(changed), {digest(changed): changed}, 'SCHEMA_UNSUPPORTED')
        # A table created solely for this key is supported, including an empty membership.
        self.enact(data + b'\n[domains.D4]\nmissing_record_stakeholders = []\n')

    def test_h02_preparation_opt_in_and_target_list_cannot_authenticate_its_signer(self):
        private, public = human_key(self.root, 'not-registered')
        actor = human_key_id(public)
        data = self.policy([actor])
        prepared = prepare_adoption(self.admission, actor, data)
        before = len(self.entries())
        with self.assertRaises(EntryInvalid):
            self.submit_adoption(prepared.record, prepared.objects, prepared.showing, private)
        self.assertEqual(len(self.entries()), before)
        closed = replace(self.admission, lifecycle_kinds=frozenset())
        with self.assertRaises(AdoptionInvalid) as got:
            prepare_adoption(closed, self.human(), data)
        self.assertEqual(got.exception.code, 'SCHEMA_UNSUPPORTED')
        # A formerly trusted lifecycle signer is not authenticated by a designation either.
        retire = at_schema(record('KEY_LIFECYCLE', target=None, actor=self.human(),
                     fields={'action': 'RETIRE', 'key': {'role': 'HUMAN', 'id': human_key_id(self.public_b),
                                                       'public_key': self.public_b}}))
        self.submit_adoption(retire)
        prepared = prepare_adoption(self.admission, human_key_id(self.public_b), self.policy([human_key_id(self.public_b)]))
        before = len(self.entries())
        with self.assertRaises(EntryInvalid):
            self.submit_adoption(prepared.record, prepared.objects, prepared.showing, self.private_b)
        self.assertEqual(len(self.entries()), before)

    def test_h04_live_observation_race_cannot_append_a_refusal(self):
        data = self.policy().replace(b'[]', b'["human:*"]')
        rec = self.adoption(data)
        publisher = SimpleNamespace(scratch=self.product, read_ref=mock.Mock(side_effect=[self.baseline, 'f' * 40]))
        admission = replace(self.admission, publisher=publisher, ancestry=lambda a, b: a == b)
        count = len(self.entries())
        signature = sshsig(self.private, admission.lifecycle_message(rec))
        with self.assertRaises(AdmissionHalted):
            admission.admit_lifecycle(rec, signature, self.baseline, objects={digest(data): data})
        self.assertEqual(len(self.entries()), count)
        self.assertEqual(publisher.read_ref.call_count, 2)


class RefusalReadback(AdoptionFixture):
    def test_h03_retained_detail_checks_typed_links_and_original_grammar(self):
        data = self.policy().replace(b'[]', b'["human:*"]')
        rec = self.adoption(data)
        refusal = self.refusal(rec, {digest(data): data}, 'SCHEMA_POLICY')
        for case in ('entry-kind', 'object-link', 'body-identity', 'policy-identity'):
            h = self.history()
            entry = h.chain.entries[refusal.position]
            if case == 'entry-kind':
                entry.entry['entry_kind'] = 'LIFECYCLE'
            elif case == 'object-link':
                entry.entry['admission']['refused'][0]['object'] = 'sha256:' + '0'*64
            elif case == 'body-identity':
                entry.objects[rec['id']] = json.dumps({**{k:v for k,v in rec.items() if k != 'id'},
                                                      'actor': 'human:someone-else'}).encode()
            else:
                entry.objects[digest(data)] = data + b'\n'
            with self.subTest(case=case), self.assertRaises(ValueError):
                policy_refusal_detail(h, refusal.position)
        data = b'schema = true'
        rec = self.adoption(data)
        refusal = self.refusal(rec, {digest(data): data}, 'SCHEMA_POLICY')
        self.assertEqual(policy_refusal_detail(self.history(), refusal.position)['detail'], 'policy.schema must be integer 1')
        valid = self.policy(['human:unknown'])
        rec = self.adoption(valid)
        refusal = self.refusal(rec, {digest(valid): valid}, 'REF_ADOPTION')
        self.assertIsNone(policy_refusal_detail(self.history(), refusal.position)['detail'])
        h = self.history()
        h.chain.entries[refusal.position].entry['admission']['refused'][0]['reasons'] = ['SCHEMA_POLICY']
        with self.assertRaisesRegex(ValueError, 'does not reconstruct'):
            policy_refusal_detail(h, refusal.position)


class RepeatedIntent(AdoptionFixture):
    def test_h02_h08_repeated_enrollment_and_removal_prepare_fresh_intents(self):
        original = self.policy_bytes()
        enrolled = self.policy([human_key_id(self.public_b)])
        ids = []
        for data in (enrolled, original, enrolled, original):
            _, prepared = self.enact(data)
            ids.append(prepared.record['id'])
            self.assertEqual(self.policy_bytes(), data)
        self.assertEqual(len(set(ids)), 4)
