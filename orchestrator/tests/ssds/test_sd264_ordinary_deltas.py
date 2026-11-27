"""SD-264 (F-7BII-R1-ORDINARY-DELTA): an integration entry's recorded membership changes against its carrier's.

Real owners on signed scratch fixtures: the host-signed chain reader, ``History``'s fold, the ``/4`` replay owner
(``unit_cutover.integration_effect``), ``carrier_deltas`` and the inspector. A mismatching entry is made only by a
host-signed append outside Admission (``append_diagnostic``): a replay negative, never a valid Admission. Matching
entries come from the real composed Admission (``publish_change``).

- ``ssds-rules/1`` to ``/3``: the mismatch is reported, and nothing derived changes (the complete S0 fold, the
  checkpoint body, and S3 at the head are equal with and without the report having been computed, and the recorded
  deltas fold as they always did);
- ``ssds-rules/4``: the comparison is strict, ``Undecidable`` at the mismatching entry, cold and warm;
- matching entries are unchanged on every system.
"""
import json
from unittest import TestCase

from ssds.admission.engine import integration_frame
from ssds.derivation import DERIVATION_VERSION, State, Support, Workflow, delta_mismatches
from ssds.derivation.frames import integration_fields, integration_target, transformation_of
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.publication import Undecidable
from ssds.interface.render import Renderer
from ssds.ledger.append import append_entry
from ssds.ledger.read import read_chain
from ._fixtures import admission_body
from ._unit_cutover_fixture import NativeUnit, fixture
from .test_phase_g_7bi_replay import append_diagnostic, history

OLD = ("ssds-rules/1", "ssds-rules/2", "ssds-rules/3")


def ungoverned(system):
    class Ordinary(NativeUnit):
        """A same-mode p/u move (s1 -> s2) with every subject UNGOVERNED: an ordinary, non-native carrier."""
        SYSTEM = system
        MODES = {"*": {"mode": "UNGOVERNED"}, "plan.work": {"mode": "NATIVE", "ruleset": system},
                 "s1": {"mode": "UNGOVERNED"}, "s2": {"mode": "UNGOVERNED"}}
    return Ordinary


def derived(h):
    """The derived projection: the complete S0 fold (the checkpoint body) and S3 at the head."""
    body = json.loads(h.checkpoint(h.last))["body"]
    s = State(h)
    w = Workflow(Support(s))
    return body, (tuple((u, s.view.structure.subj(u), dict(s.mode_spec(u))) for u in ("s1", "s2", "p", "u")),
                  tuple((o.id, w.readiness(o).state, w.discharge(o)) for o in w.obligations))


def inspector(h):
    return Renderer(Workflow(Support(State(h))), {}, lambda *_: None).inspector()


def forge(f):
    """The first carrier's (p/u move) deltas, then an ordinary design-only X2 under review: returns
    (the first carrier's deltas, X2's own deltas, X2)."""
    f.prepare()
    moving, _ = integration_fields(integration_frame(f.cand, f.derive()), f.head())
    f.assertTrue(moving["adopted_deltas"])
    f.prepare_candidate("concurrent", {"design.md": "# Design\n\nOrdinary X2.\n"})
    f.review()
    own, _ = integration_fields(integration_frame(f.cand, f.derive()), f.head())
    return moving["adopted_deltas"], own, f.x


def targetless(f, ordinary, fields, deltas):
    """A host-signed entry integrating ``ordinary`` after a conflicting head left it without a target."""
    f.prepare_candidate("cut", {"design.md": "# Design\n\nConflicting head.\n"})
    f.review(); f.publish_change()
    s = f.state()
    f.assertIsNone(integration_target(s.h, f.head(), transformation_of(s, ordinary)))
    last = f.last()
    body = admission_body(last.position + 1, f.head(), f.head(), integrates=ordinary)
    body.update(prev=last.digest, host_key_id=f.admission.key.key_id, incarnation_id=f.admission.incarnation_id)
    body["admission"].update(fields)
    body["admission"].update(integrates=ordinary, adopted_deltas=deltas)
    append_entry(f.ledger, body, f.admission.key, last.commit, referenced=[f.head()])
    chain = read_chain(f.ledger, "demo")
    f.assertIsNone(chain.halt)
    return chain


class OldSystemsReport(TestCase):
    def test_mismatch_reported_and_nothing_derived_changes(self):
        for system in OLD:
            for forged in (False, True):
                with self.subTest(system=system, forged=forged), fixture(ungoverned(system)) as f:
                    moving, own, ordinary = forge(f)
                    old = history(f)
                    chain = append_diagnostic(f, **({"adopted_deltas": moving} if forged else {}))
                    k = old.last + 1
                    for checkpoint in (None, old.checkpoint(old.last)):
                        plain = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                        expected = derived(plain)
                        reported = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                        found = delta_mismatches(reported)  # the report first, then every derived reader
                        self.assertEqual(derived(reported), expected)
                        self.assertIsNone(reported.undecided)
                        # the recorded deltas fold as they always did: old systems stay as recorded
                        self.assertEqual(State(reported).view.structure.subj("u"), "s2" if forged else "s1")
                        self.assertEqual(State(reported, old.last).view.structure.subj("u"), "s1")
                        view = inspector(reported)
                        if not forged:
                            self.assertEqual(found, ())
                            self.assertNotIn("replay_mismatches", view)
                            continue
                        self.assertEqual(len(found), 1)
                        m = found[0]
                        self.assertEqual((m.position, m.system, m.integrates, m.carrier, m.reason),
                                         (k, system, ordinary, ordinary, "differs from the carrier's final Y"))
                        self.assertEqual(list(m.recorded), moving)
                        self.assertEqual(list(m.expected), own["adopted_deltas"])
                        self.assertNotEqual(moving, own["adopted_deltas"])
                        self.assertEqual(view["replay_mismatches"], [m.as_dict()])
                        # a historical view before the entry shows nothing
                        before = Renderer(Workflow(Support(State(reported, old.last))), {}, lambda *_: None)
                        self.assertNotIn("replay_mismatches", before.inspector())

    def test_targetless_carrier_reported(self):
        with fixture(ungoverned("ssds-rules/1")) as f:
            moving, own, ordinary = forge(f)
            chain = targetless(f, ordinary, own, moving)
            h = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)
            expected = derived(History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents))
            found = delta_mismatches(h)
            self.assertEqual([(m.position, m.reason, m.expected) for m in found],
                             [(h.last, "the carrier has no integration target at k-1", ())])
            self.assertEqual(derived(h), expected)
            self.assertIsNone(h.undecided)


class StrictOnFour(TestCase):
    SYSTEM = "ssds-rules/4"

    def test_mismatch_is_undecidable_cold_and_warm(self):
        for forged in (False, True):
            with self.subTest(forged=forged), fixture(ungoverned(self.SYSTEM)) as f:
                moving, own, ordinary = forge(f)
                old = history(f)
                chain = append_diagnostic(f, **({"adopted_deltas": moving} if forged else {}))
                for checkpoint in (None, old.checkpoint(old.last)):
                    h = History(chain, f.trees, checkpoint, ancestry=f.graph, parents=f.admission.parents)
                    self.assertEqual(delta_mismatches(h), ())  # /4 is strict, never only reported
                    self.assertEqual(h.view(old.last).structure.subj("u"), "s1")
                    if not forged:
                        self.assertIsNone(h.undecided)
                        self.assertEqual(State(h).view.structure.subj("u"), "s1")
                        continue
                    with self.assertRaisesRegex(Undecidable, "ordinary integration deltas differ from final Y"):
                        State(h)
                    self.assertEqual(h.undecided[0], old.last + 1)
                    self.assertEqual(State(h, old.last).view.structure.subj("u"), "s1")

    def test_targetless_carrier_with_deltas_is_undecidable(self):
        for deltas in ("forged", "none"):
            with self.subTest(deltas=deltas), fixture(ungoverned(self.SYSTEM)) as f:
                moving, own, ordinary = forge(f)
                chain = targetless(f, ordinary, own, moving if deltas == "forged" else [])
                h = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)
                if deltas == "none":  # no membership change recorded: SD-264 has nothing to compare (RN2 stays)
                    self.assertIsNone(h.undecided)
                    continue
                with self.assertRaisesRegex(Undecidable, "differ from its carrier's .*no integration target"):
                    State(h)
                self.assertEqual(h.undecided[0], h.last)

    def test_version_bump_refuses_earlier_checkpoints(self):
        self.assertEqual(DERIVATION_VERSION, "ssds-derivation/17")  # /16 on its own branch; /17 with SD-268 merged
        with fixture(ungoverned(self.SYSTEM)) as f:
            f.prepare()
            h = history(f)
            cache = json.loads(h.checkpoint(h.last))
            cache["key"]["system"] = "ssds-derivation/15"
            with self.assertRaises(CheckpointInvalid):
                history(f, json.dumps(cache).encode())


class MatchingUnchanged(TestCase):
    def test_real_admission_integration_folds_on_every_system(self):
        for system in (*OLD, "ssds-rules/4"):
            with self.subTest(system=system), fixture(ungoverned(system)) as f:
                f.prepare(); f.review()
                k = f.publish_change()
                self.assertTrue(f.last().entry["admission"]["adopted_deltas"])
                old = History(read_chain(f.ledger, "demo"), f.trees, ancestry=f.graph, parents=f.admission.parents)
                for checkpoint in (None, old.checkpoint(k - 1)):
                    h = history(f, checkpoint)
                    self.assertIsNone(h.undecided)
                    self.assertEqual(State(h).view.structure.subj("u"), "s2")
                    self.assertEqual(delta_mismatches(h), ())
                    self.assertNotIn("replay_mismatches", inspector(h))
