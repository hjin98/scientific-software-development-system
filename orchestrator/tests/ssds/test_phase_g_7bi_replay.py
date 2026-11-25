"""7b-i slice 2: cutover replay validates prefix k-1 before mutating mode at k."""
from dataclasses import replace
import json
from unittest import TestCase

from ssds.derivation import State, Support, Workflow
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.publication import Undecidable
from ssds.ledger.append import append_entry
from ssds.ledger.read import read_chain
from ._fixtures import admission_body
from .test_phase_g_7bi_conditions import fixture
from .test_phase_g_7a_schema import LEGACY, NATIVE


def history(f, checkpoint=None):
    return History(read_chain(f.ledger, 'demo'), f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)


def snapshot(h, n, witness):
    s = State(h, n)
    d = Support(s)
    w = Workflow(d)
    return (dict(s.mode_spec('s1')), s.tenure('s1'), witness in s.records and d.binds_tenure(witness, 's1', s.tenure('s1')),
            s.runs.rid('s1'), s.runs.named(witness, 's1') if witness in s.records else None, tuple(d.acceptances('s1')),
            tuple((o.id, w.readiness(o).state, w.discharge(o)) for o in w.obligations))


def append_diagnostic(f, **overrides):
    """Real host signature/read_chain; deliberately bypass semantic Admission for a corrupt-history negative."""
    last = f.last()
    body = admission_body(last.position + 1, f.head(), f.head(), integrates=f.x)
    body.update(prev=last.digest, host_key_id=f.admission.key.key_id,
                incarnation_id=f.admission.incarnation_id)
    from ssds.admission.engine import integration_frame
    from ssds.derivation.frames import integration_fields
    final = integration_frame(f.cand, Support(f.state()))
    fields, _ = integration_fields(final, f.head())
    body['admission'].update(fields)
    body['admission'].update(overrides)
    append_entry(f.ledger, body, f.admission.key, last.commit, referenced=[f.head()])
    chain = read_chain(f.ledger, 'demo')
    f.assertIsNone(chain.halt)
    return chain


class Replay(TestCase):
    def test_t23_wrong_original_identity_on_clean_rebase(self):
        """I5/I8/R9: fully proved X cannot be recorded instead of the actual final rebased Y."""
        with fixture() as f:
            f.proposal(); f.prepare(files={'pkg/a.py': 'a = 2\n'}); f.cutover()
            f.equivalence(); f.acceptance('s1', frame=f.frame()); f.review(); saved = f.saved_carrier()
            f.prepare('concurrent', {'design.md': '# Design\n\nRebase head.\n'})
            f.review(); f.publish_change(); f.restore_carrier(saved)
            self.assertEqual(f.one().missing, ())
            prior = history(f); cache = prior.checkpoint(prior.last)
            chain = append_diagnostic(f, integrates=f.x)
            for checkpoint in (None, cache):
                h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                self.assertEqual(h.mode(chain.readable_through - 1, 's1'), LEGACY)
                with self.assertRaisesRegex(Undecidable, 'identity/effect differs'):
                    State(h)

    def test_t23_authenticated_missing_carveout_release(self):
        """R6/R9: promotion cannot erase release applicability on authenticated replay."""
        with fixture() as f:
            f.promoted_cutover(); saved = f.saved_carrier()
            f.prepare_change('concurrent', 'scope = [{ prefix = "pkg/" }]',
                             'scope = [{ file = "pkg/a.py" }, { prefix = "pkg/sub/" }]')
            f.review(); f.publish_change(); f.restore_carrier(saved)
            self.assertEqual(f.one().missing, (4,))
            old = history(f); cache = old.checkpoint(old.last)
            chain = append_diagnostic(f)
            for checkpoint in (None, cache):
                h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                self.assertEqual(h.mode(chain.readable_through - 1, 'p'), LEGACY)
                with self.assertRaisesRegex(Undecidable, 'ENACTMENT_CUTOVER'):
                    State(h)

    def test_t28_changed_source_and_destination_freeze_replay(self):
        """Repair 2: exact held r0 and prospective r1 freeze owners survive cold/warm readback."""
        from .test_phase_g_7bi_freeze import establish
        for side in ('source', 'destination'):
            with self.subTest(side=side), fixture() as f:
                f.proposal(); f.prepare(files={'pkg/a.py': 'a = 2\n'}); f.cutover()
                f.equivalence(); f.acceptance('s1', frame=f.frame()); f.review()
                triple = f.state().subject_triple('s1') if side == 'source' else (
                    's1', f.frame().view.scope_id('s1'), f.frame().view.rev('s1'))
                establish(f, 'BLOCKED', triple)
                old = history(f); cache = old.checkpoint(old.last)
                chain = append_diagnostic(f)
                for checkpoint in (None, cache):
                    h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                    self.assertEqual(h.mode(chain.readable_through - 1, 's1'), LEGACY)
                    with self.assertRaisesRegex(Undecidable, 'FREEZE_' + side.upper()):
                        State(h)

    def test_t22_cold_checkpoint_and_old_fold_version(self):
        """R9/R10, §5.9/§21.6: all historical mode/tenure/binding/run/workflow observables agree."""
        with fixture() as f:
            f.proposal(); f.prepare()
            before_record = f.last().position
            c = f.cutover()
            j = f.acceptance('s1', frame=f.frame()); f.review()
            prior = history(f)
            caches = [prior.checkpoint(before_record), prior.checkpoint(c)]
            k = f.publish_change()
            caches.append(history(f).checkpoint(k))
            # A mode-neutral record after integration must not restart tenure.
            got = f.composed(set_ref=False).admit(f.human_request())
            self.assertEqual(got.decision, 'ACCEPT')
            h = history(f)
            caches.append(h.checkpoint(h.last))
            expected = [snapshot(h, n, j['id']) for n in range(h.last + 1)]
            for cache in caches:
                warm = history(f, cache)
                self.assertEqual([snapshot(warm, n, j['id']) for n in range(warm.last + 1)], expected)
            self.assertEqual(h.mode(k - 1, 's1'), LEGACY)
            self.assertEqual(h.mode(k, 's1'), NATIVE)
            self.assertEqual(State(h).tenure('s1'), k)
            for version in ('ssds-derivation/4', 'ssds-derivation/5'):
                old = json.loads(caches[1]); old['key']['system'] = version
                with self.assertRaisesRegex(CheckpointInvalid, 'key does not recompute'):
                    history(f, json.dumps(old).encode())

    def test_t23_authenticated_missing_premise_stops_at_k_and_keeps_prefix(self):
        """R9/T23: schema-valid host-signed corruption is Undecidable, never a synthetic REJECT/native mode."""
        for missing in (1, 2, 3):
            with self.subTest(condition=missing), fixture() as f:
                if missing != 1:
                    f.proposal()
                f.prepare(files={'pkg/a.py': 'a = 2\n'} if missing == 2 else None); c = f.cutover()
                if missing != 3:
                    f.acceptance('s1', frame=f.frame())
                old = history(f); cache = old.checkpoint(c)
                chain = append_diagnostic(f)
                k = chain.readable_through
                for checkpoint in (None, cache):
                    h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                    self.assertEqual(h.mode(k - 1, 's1'), LEGACY)
                    with self.assertRaisesRegex(Undecidable, 'ENACTMENT_CUTOVER'):
                        State(h, k)

    def test_t28_authenticated_frozen_integration_stops_cold_and_warm(self):
        """Repair 2: replay runs the shared structural freeze before native mode, with held r0 intact."""
        from .test_phase_g_7bi_freeze import establish
        with fixture() as f:
            f.qualify()
            establish(f, 'BLOCKED', f.state().subject_triple('s1'))
            old = history(f); cache = old.checkpoint(old.last)
            chain = append_diagnostic(f)
            for checkpoint in (None, cache):
                h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                self.assertEqual(h.mode(chain.readable_through - 1, 's1'), LEGACY)
                with self.assertRaisesRegex(Undecidable, 'FREEZE_SOURCE,FREEZE_DESTINATION|FREEZE_DESTINATION,FREEZE_SOURCE'):
                    State(h)

    def test_t23_wrong_integration_identity_effect_does_not_fold(self):
        """I5/I8/R9: accepted integrates X cannot carry a different recorded commit, even if premises hold."""
        with fixture() as f:
            f.qualify()
            chain = append_diagnostic(f, admitted_commit='a' * 40)
            h = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)
            with self.assertRaisesRegex(Undecidable, 'identity/effect differs'):
                State(h)
