"""Resume scope: other non-D1-D4 forms keep 7a-R8; PLAN keeps the ordinary scope refusal for every write except its
own cutover mode (SD-260; 7b-i-R13, ``test_phase_g_7bi_plan_cutover``).

This is a staged build boundary, not a new architectural eligibility rule or
an interpretation of SD-256 as write authority.
"""
from unittest import TestCase
from ssds.derivation import State, Support, cutover_conditions
from ssds.admission.engine import integration_codes, integration_frame
from ssds.derivation.history import History
from ssds.derivation.publication import Undecidable
from ._cutover4_integration_fixture import integration_fixture
from .test_phase_g_7bi_conditions import Premises
from .test_phase_g_7bi_replay import history, append_diagnostic
from .test_phase_g_7a_schema import LEGACY
from .test_lint import item_block


def producer(kind):
    class OtherSubject(Premises):
        INITIAL = Premises.INITIAL.replace('kind = "D3"', f'kind = "{kind}"')
        FOLLOWUPS = ()
        BLOCK = item_block(kind='MIGRATE', write_scope='["s1"]', affected='["s1"]',
                           scientific='NOT_APPLIES', o1_verifier='"REVIEW"', secondary='[]', dependencies='{}',
                           slots='["claims","unverified_assumptions","deviations","o1_content"]')

        def extra_policy(self):
            h = self.human()
            return super().extra_policy() + (f'\n[domains.""]\nacceptors=["{h}"]\ncutover_holders=["{h}"]\n'
                                            'reconstruction_minimum="OPAQUE"\n')
    return OtherSubject


def prepare(f):
    f.prepare(); f.cutover(); f.acceptance('s1', frame=f.frame()); f.equivalence(); f.review()
    d = Support(f.state()); frame = integration_frame(f.cand, d)
    q, = cutover_conditions(d, frame)
    f.assertEqual(q.conditions, (True,) * 6, 'the explicit key is not an activation or write permission')


class BuildScope(TestCase):
    def test_other_kinds_keep_staged_admission_and_dispatch_refusal(self):
        """Resume's non-D1-D4 boundary: even explicit-policy six-premise carriers remain unsupported."""
        for kind in ('EVIDENCE_RECORD', 'GENERATED'):
            with self.subTest(kind=kind), integration_fixture(producer(kind)) as f:
                prepare(f)
                item = f.w().items.of(f.o.id)
                pending = item.pending.task if item.pending is not None else None
                tenure = f.state().tenure('s1')
                a = f.composed(); ref = f.ref()
                due = f.due()
                got = a.admit(f.integrating_request())
                self.assertEqual(got.decision, 'REJECT')
                self.assertIn('SCHEMA_UNSUPPORTED', got.reasons)
                self.assertEqual(integration_codes(f.cand, Support(f.state()), f.task.binding(f.integrating_request())),
                                 {'SCHEMA_UNSUPPORTED'})
                self.assertIn('enactment', due.unmet)
                if kind == 'EVIDENCE_RECORD':
                    self.assertEqual(due.unmet, ('enactment',))
                self.assertIsNone(f.last().entry['admission']['integrates'])
                self.assertEqual((f.state().mode_spec('s1'), f.state().tenure('s1'), f.ref()), (LEGACY, tenure, ref))
                item = f.w().items.of(f.o.id)
                self.assertEqual(item.pending.task if item.pending is not None else None, pending)

    def test_other_kind_authenticated_replay_retains_guard(self):
        """7a-R8 under resume scope: authenticated manufactured integration remains Undecidable, cold/warm."""
        with integration_fixture(producer('EVIDENCE_RECORD')) as f:
            prepare(f)
            prior = history(f); cache = prior.checkpoint(prior.last)
            chain = append_diagnostic(f)
            for cached in (None, cache):
                h = History(chain, f.trees, cached, ancestry=f.graph, parents=f.admission.parents)
                self.assertEqual(h.mode(chain.readable_through - 1, 's1'), LEGACY)
                with self.assertRaisesRegex(Undecidable, 'SCHEMA_UNSUPPORTED'):
                    State(h)
