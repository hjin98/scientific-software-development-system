"""7b-iv slices 1-2, T18/T19: cold and checkpoint-restored replay of rollback, re-cutover and fence trajectories.

Oracles: Manual §5.7/§7.6/§19.1/§21.6 and 7b-iv-R9: a mode transition is applied once at its owning admission;
historical validation reads the original pre-entry prefix and exact final Y, never future binding or current
policy; cold and warm queries agree at every event; a semantically invalid manufactured second integration is
Undecidable at its own position with the earlier prefix readable; old derivation cache versions are rebuilt
(SD-254 changes the prospective-witness owner, ``ssds-derivation/13``). Manufactured histories are host-signed
diagnostics below Admission and never qualify a positive Admission.
"""
import json
from unittest import TestCase

from ssds.derivation import State, Support, Workflow
from ssds.derivation.history import DERIVATION_VERSION, CheckpointInvalid, History
from ssds.derivation.publication import Undecidable
from ssds.ledger.read import read_chain
from ._recutover_fixture import LEGACY, NATIVE, fixture
from .test_phase_g_7bi_replay import append_diagnostic


def history(f, checkpoint=None):
    return History(read_chain(f.ledger, "demo"), f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)


def snapshot(h, n, witnesses, subject="s1"):
    """Mode, tenure, every witness's bind to the current tenure, run, ACC and every obligation's readiness and
    discharge, at position n."""
    s = State(h, n)
    d = Support(s)
    w = Workflow(d)
    tenure = s.tenure(subject)
    binds = tuple(rid in s.records and d.binds_tenure(rid, subject, tenure) for rid in witnesses)
    return (dict(s.mode_spec(subject)), tenure, binds, s.runs.rid(subject), tuple(d.acceptances(subject)),
            tuple(sorted(s.integrated.items())),
            tuple((o.id, w.readiness(o).state, w.discharge(o)) for o in w.obligations))


class Replay(TestCase):
    def test_t18_cold_and_warm_agree_around_every_round_trip_event(self):
        """T18: checkpoints at the first record, k1, kb, the fresh import, the jpre-only wait, c2 and k2 all restore to
        the cold observation at every position, including a checkpoint taken at the cached negative (the wait)
        before jpost is appended; the cache key is this build's version."""
        with fixture() as f:
            caches = []
            l0 = f.acceptance("s1", legacy=True)
            f.proposal()
            f.prepare()
            f.record_cutover()
            caches.append(history(f).checkpoint(f.last().position))
            j1 = f.acceptance("s1", frame=f.frame())
            f.review()
            k1 = f.publish_change()
            caches.append(history(f).checkpoint(k1))
            f.carrier("again")
            jpre = f.acceptance("s1", frame=f.frame())
            f.review()
            kb = f.rollback()
            caches.append(history(f).checkpoint(kb))
            l1 = f.fresh_import(l0, "2026-11-01T00:00:00Z")
            caches.append(history(f).checkpoint(f.last().position))
            f.record_cutover()
            wait = f.integrate()
            self.assertEqual(wait.reasons, ("ENACTMENT_CUTOVER",))
            caches.append(history(f).checkpoint(f.last().position))
            jpost = f.stamped_acceptance("s1", "2026-11-02T00:00:00Z")
            k2 = f.publish_change()
            h = history(f)
            caches.append(h.checkpoint(h.last))
            witnesses = (l0["id"], j1["id"], jpre["id"], l1["id"], jpost["id"])
            expected = [snapshot(h, n, witnesses) for n in range(h.last + 1)]
            self.assertEqual((expected[k1][:2], expected[kb][:2], expected[k2][:2]),
                             ((NATIVE, k1), (LEGACY, kb), (NATIVE, k2)))
            self.assertEqual(expected[k2][4], (jpost["id"],))
            self.assertEqual(expected[k2][2], (False, False, False, False, True))
            for cache in caches:
                self.assertEqual(json.loads(cache)["key"]["system"], DERIVATION_VERSION)
                warm = history(f, cache)
                self.assertEqual([snapshot(warm, n, witnesses) for n in range(warm.last + 1)], expected)
            self.assertEqual(DERIVATION_VERSION, "ssds-derivation/14")  # /14: repair B1 (adverse ACCEPT answers)
            for version in ("ssds-derivation/11", "ssds-derivation/12", "ssds-derivation/13"):
                old = json.loads(caches[2])
                old["key"]["system"] = version
                with self.assertRaisesRegex(CheckpointInvalid, "key does not recompute"):
                    history(f, json.dumps(old).encode())


class Manufactured(TestCase):
    """T19: host-signed second integrations that real Admission refuses are Undecidable on replay, at k."""

    def wait(self, f):
        f.first()
        f.carrier("again")
        jpre = f.acceptance("s1", frame=f.frame())
        f.review()
        f.rollback()
        f.record_cutover()
        return jpre

    def test_t19_jpre_only_second_integration_is_undecidable_cold_and_warm(self):
        """SD-254 on replay: integration_effect validates k2 on k2-1 with the same prospective-witness owner, so a
        manufactured k2 whose only witness is jpre stops at k2 (ENACTMENT_CUTOVER); k2-1 stays readable LEGACY."""
        with fixture() as f:
            self.wait(f)
            cache = history(f).checkpoint(f.last().position)
            chain = append_diagnostic(f)
            k = chain.readable_through
            for checkpoint in (None, cache):
                h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                self.assertEqual(h.mode(k - 1, "s1"), LEGACY)
                self.assertEqual(State(h, k - 1).mode_spec("s1"), LEGACY)
                with self.assertRaisesRegex(Undecidable, "ENACTMENT_CUTOVER"):
                    State(h, k)

    def test_t19_borrowed_first_witness_is_undecidable(self):
        """R2/§7.6: a manufactured k2 borrowing only j1 (bound to k1, another enactment's) stops at k2."""
        with fixture() as f:
            f.first()
            f.rollback()
            f.carrier("again")
            f.record_cutover()
            f.review()
            chain = append_diagnostic(f)
            h = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)
            with self.assertRaisesRegex(Undecidable, "ENACTMENT_CUTOVER"):
                State(h, chain.readable_through)
