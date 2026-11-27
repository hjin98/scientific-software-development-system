"""7b-iv slice 3, T20/T22/T23: production boundary, trial isolation and prior-stage compatibility.

Oracles: F1/SD-229/PG GR9/GR13 and 7b-i-R3/R12 (no production opt-in; F1 before state access; an ordinary request
cannot smuggle a mode record; old systems refuse before any fold), Manual §8.3 and 7b-i-R8 (a refused effect never
leaks into a trial judgment; independently admissible never-lost salvage), 7a-R8/7b-iv-R9 (stage receipts are
stage-specific; every earlier cache key is refused and rebuilt; no signed history is rewritten). Retained upstream
receipts are replayed by the evidence driver, outside the repository.
"""
import json
from dataclasses import replace
from unittest import TestCase

from ssds.derivation import DERIVATION_VERSION, State, Support, Workflow
from ssds.derivation.history import CheckpointInvalid, History
from ssds.interface.render import Renderer
from ssds.ledger.read import read_chain
from ._recutover_fixture import LEGACY, NATIVE, fixture


class Production(TestCase):
    def test_t20_defaults_f1_observe_only_and_request_smuggling(self):
        """T20: a re-cutover record after a rollback is refused by the default constructor (no lifecycle kinds), by
        the shadow boundary (F1) even when opted in, never enabled by observe-only, and an ordinary request carrying
        it admits nothing; the subject stays LEGACY and its carrier pending."""
        from ssds.admission.engine import Admission
        from ssds.admission.request import BoundaryRefused, EntryInvalid, observe_only, shadow_boundary
        from ._fixtures import sshsig
        with fixture() as f:
            f.first()
            f.rollback()
            f.carrier("again")
            r = f.cutover_record()
            sig = sshsig(f.private, f.admission.lifecycle_message(r))
            before = len(f.entries())
            default = Admission(f.home, "demo", f.trees)
            self.assertIsNone(default.publisher)
            self.assertFalse(default.lifecycle_kinds)
            with self.assertRaisesRegex(EntryInvalid, "not admitted through this path"):
                default.admit_lifecycle(r, sig, f.head())
            with self.assertRaises(BoundaryRefused):
                replace(f.admission, entry_policy=shadow_boundary).admit_lifecycle(r, sig, f.head())
            observing = observe_only(f.home.root, "demo", f.trees, f.product, f.graph, shadow_boundary,
                                     f.admission.parents)
            self.assertFalse(observing.lifecycle_kinds)
            got = f.by_human(r)
            self.assertNotIn(r["id"], got.admitted)
            self.assertNotIn(r["id"], f.state().records)
            self.assertEqual(f.state().mode_spec("s1"), LEGACY)
            self.assertIsNotNone(f.w().items.of(f.o.id).pending)
            self.assertGreaterEqual(len(f.entries()), before)


class Trial(TestCase):
    def test_t22_refused_re_cutover_never_leaks_into_a_trial_and_salvages_an_independent_record(self):
        """T22; §8.3, 7b-i-R8: an integrating request whose re-cutover waits (jpre-only, ENACTMENT_CUTOVER) and
        which carries an independent report admits no effect; the report is admissible on its own; the held mode,
        tenure, ACC and head are unchanged; replaying the same request adds no further effect."""
        from .test_admission_requests import finding
        from ssds.ledger.read import with_id
        with fixture() as f:
            f.first()
            f.carrier("again")
            f.acceptance("s1", frame=f.frame())
            f.review()
            kb = f.rollback()
            f.record_cutover()
            note = with_id({**finding(units=("s1",), note="independent never-lost report"), "actor": f.human()})
            req = f.integrating_request()
            req["records"] = [note]
            req["binding"] = f.task.binding(req)
            head, ref = f.head(), f.ref()
            got = f.composed().admit(req)
            self.assertEqual(got.decision, "REJECT")
            self.assertIn("ENACTMENT_CUTOVER", got.reasons)
            s = f.state()
            self.assertEqual((s.mode_spec("s1"), s.tenure("s1"), f.head(), f.ref()), (LEGACY, kb, head, ref))
            self.assertEqual(f.derive().acceptances("s1"), [])
            entries = len(f.entries())
            again = f.composed().admit(req)
            self.assertEqual(again.decision, got.decision)
            self.assertEqual(len(f.entries()), entries, "the same request adds no further entry")
            alone = f.by_human(with_id({**note, "provenance": {"attempt": 2}}))
            self.assertEqual(len(alone.admitted), 1, alone)


class PriorStage(TestCase):
    def test_t23_round_trip_replays_and_every_earlier_cache_key_is_refused(self):
        """T23/R9: the rollback-then-re-cutover history replays; /8-/12 keys are refused; the rebuilt cache equals
        cold derivation; the inspector's rollback projection names the signed citation and nothing else changes."""
        with fixture() as f:
            f.first()
            f.rollback()
            f.carrier("again")
            f.record_cutover()
            f.acceptance("s1", frame=f.frame())
            f.review()
            k2 = f.publish_change()
            chain = read_chain(f.ledger, "demo")
            cold = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)

            def view(h):
                return [(n, dict(State(h, n).mode_spec("s1")), State(h, n).tenure("s1")) for n in range(h.last + 1)]
            expected = view(cold)
            self.assertEqual(expected[k2][1:], (NATIVE, k2))
            for old in ("ssds-derivation/8", "ssds-derivation/10", "ssds-derivation/11", "ssds-derivation/12",
                        "ssds-derivation/13", "ssds-derivation/14", "ssds-derivation/15"):
                stale = json.loads(cold.checkpoint(k2))
                stale["key"]["system"] = old
                with self.assertRaises(CheckpointInvalid):
                    History(chain, f.trees, json.dumps(stale).encode())
            self.assertEqual(json.loads(cold.checkpoint(k2))["key"]["system"], DERIVATION_VERSION)
            warm = History(chain, f.trees, cold.checkpoint(k2 - 1), ancestry=f.graph, parents=f.admission.parents)
            self.assertEqual(view(warm), expected)
            w = Workflow(Support(State(cold)))
            citation, = Renderer(w, {}, lambda *_: None).inspector()["rollbacks"]
            self.assertEqual(citation["subject"], "s1")
