"""7b-i slice 3/T24: historical policy syntax is independent of /4 activation.

Key-bearing old-system histories are compatibility diagnostics, not baseline-
admitted fixtures or an implemented policy-adoption producer.
"""
import hashlib
from unittest import TestCase

from ssds.derivation import State, Support
from ssds.derivation.history import History
from ssds.ledger.append import append_entry
from ssds.ledger.read import read_chain, with_id
from ._fixtures import chain_of, lifecycle_body, record
from ._scenario import Scenario
from .test_gate_lift_l8i_modes import NESTED, NESTED_FILES
from .test_phase_g_7a_activation import SYSTEMS
from .test_phase_g_7a_schema import LEGACY, NATIVE
from .test_phase_g_7bi_conditions import fixture
from .test_phase_g_7bi_replay import history


def policy_entry(sc, policy):
    data = policy.encode()
    digest = 'sha256:' + hashlib.sha256(data).hexdigest()
    fields = {**sc.derive().s.h.ruleset(sc.position - 1), 'policy': digest, 'analyzers': []}
    sc.objects[sc.position] = {digest: data}
    sc.lifecycle(record('RULESET_ADOPTION', target=None, fields=fields))


def old_scenario(system, policy):
    sc = Scenario(NESTED, NESTED_FILES, modes={'s1': LEGACY}, policy=policy)
    genesis = sc.entries[0]['lifecycle']
    sc.entries[0]['lifecycle'] = with_id({**genesis, 'ruleset': {**genesis['ruleset'], 'system': system}})
    return sc


class HistoricalPolicy(TestCase):
    def test_t24_old_systems_key_free_and_typed_key_historical_prefixes(self):
        """R3/R10/R12, SD-228/229: recorded minima, never today's file; syntax does not activate a cutover."""
        for system in SYSTEMS[:3]:
            for initial in ('schema = 1\n', 'schema = 1\n[domains.D3]\nreconstruction_minimum="OPAQUE"\n'):
                with self.subTest(system=system, initial=initial):
                    sc = old_scenario(system, initial)
                    old = sc.derive().s.h; cache = old.checkpoint(0)
                    expected = 'OPAQUE' if 'OPAQUE' in initial else 'RECONSTRUCTED'
                    policy_entry(sc, 'schema = 1\n[domains.D3]\nreconstruction_minimum="PARTIAL"\n')
                    sc.admit(record('FINDING', target={'units': ['s1']}, fields={'materiality': 'ROUTINE'}))
                    chain = chain_of('demo', sc.entries, sc.objects)
                    cold = History(chain, sc.trees.__getitem__)
                    for cached in (None, cache, cold.checkpoint(1), cold.checkpoint(2)):
                        h = History(chain, sc.trees.__getitem__, cached)
                        self.assertEqual(State(h, 0).policy.reconstruction_minimum('D3'), expected)
                        self.assertEqual(State(h, 1).policy.reconstruction_minimum('D3'), 'PARTIAL')
                        self.assertEqual(State(h, 2).policy.reconstruction_minimum('D3'), 'PARTIAL')
                        self.assertEqual([h.mode(n, 's1') for n in range(3)], [LEGACY] * 3)
                        self.assertEqual([State(h, n).tenure('s1') for n in range(3)], [0] * 3)
                        self.assertEqual(h.ruleset(2)['system'], system)
                        self.assertFalse(h.integrations)
                        self.assertEqual([e.entry['admission']['decision'] for e in chain.entries
                                          if e.entry['entry_kind'] == 'ADMISSION'], ['ACCEPT'])

    def test_t24_malformed_historical_key_still_refuses(self):
        """R3/R12: old-system shared parsing never coerces an invalid reconstruction minimum."""
        for system in SYSTEMS[:3]:
            sc = old_scenario(system, 'schema = 1\n')
            cache = sc.derive().s.h.checkpoint(0)
            policy_entry(sc, 'schema = 1\n[domains.D3]\nreconstruction_minimum=true\n')
            chain = chain_of('demo', sc.entries, sc.objects)
            for cached in (None, cache):
                h = History(chain, sc.trees.__getitem__, cached)
                self.assertEqual(State(h, 0).policy.reconstruction_minimum('D3'), 'RECONSTRUCTED')
                with self.assertRaises(ValueError):
                    State(h, 1).policy
                self.assertEqual(h.mode(1, 's1'), LEGACY)

    def test_t26_later_policy_cannot_reapply_or_undo_native_ledger_fact(self):
        """R7/R9/T26: designation is historical; a later policy never restarts tenure or rewrites first binding.

        The suffix is a host-signed policy replay diagnostic, not an Admission
        policy-adoption qualification. The preceding cutover is real Admission.
        """
        with fixture() as f:
            f.qualify(); f.review()
            witness = f.one().acceptance
            k = f.publish_change()
            prior = history(f); cache = prior.checkpoint(k)
            from ssds.ledger.read import human_key_id
            text = (f'schema=1\n[domains.D3]\ncutover_holders=["{human_key_id(f.public_b)}"]\n'
                    'reconstruction_minimum="OPAQUE"\n')
            data = text.encode(); digest = 'sha256:' + hashlib.sha256(data).hexdigest()
            fields = {**prior.ruleset(k), 'policy': digest, 'analyzers': []}
            rec = record('RULESET_ADOPTION', target=None, actor=f.human(), fields=fields)
            last = f.last()
            body = lifecycle_body(last.position + 1, rec, obs=f.head())
            body.update(prev=last.digest, host_key_id=f.admission.key.key_id,
                        incarnation_id=f.admission.incarnation_id)
            append_entry(f.ledger, body, f.admission.key, last.commit, objects={digest: data}, referenced=[f.head()])
            chain = read_chain(f.ledger, 'demo'); self.assertIsNone(chain.halt)
            for cached in (None, cache):
                h = History(chain, f.trees, cached, ancestry=f.graph, parents=f.admission.parents)
                s = State(h); d = Support(s)
                self.assertEqual((s.mode_spec('s1'), s.tenure('s1')), (NATIVE, k))
                self.assertTrue(d.binds_tenure(witness, 's1', k))
                self.assertEqual(s.policy.reconstruction_minimum('D3'), 'OPAQUE')
                self.assertEqual(h.mode(k - 1, 's1'), LEGACY)
                self.assertEqual(h.mode(k, 's1'), NATIVE)
