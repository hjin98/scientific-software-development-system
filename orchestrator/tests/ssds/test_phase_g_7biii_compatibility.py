"""7b-iii slice 3, T24: compatibility accounting for prior-stage /4 trajectories under the new stage.

Oracles: 7a-R8, repaired 7b-i-R10, reconciled 7b-ii-R10/R9 and 7b-iii-R8/R9: replace only the staged exclusions,
preserve prior supported semantics, refuse and rebuild every earlier cache key, never rewrite signed history; the
inspector's rollback projection appears only when a rollback record exists (no other output changes). Retained
upstream receipts are replayed by the evidence driver, not here (they live outside the repository).
"""
import json
from unittest import TestCase

from ssds.derivation import DERIVATION_VERSION, State, Support, Workflow
from ssds.derivation.history import CheckpointInvalid, History
from ssds.interface.render import Renderer
from ssds.ledger.read import read_chain
from ._unit_cutover_fixture import fixture as unit_fixture
from .test_phase_g_7a_schema import NATIVE


class PriorStage(TestCase):
    def test_t24_native_unit_entry_replays_and_old_caches_rebuild(self):
        """A 7b-ii native unit entry still integrates through the new owners; every earlier cache key is refused,
        the rebuilt cache equals cold derivation, and the inspector carries no rollback projection."""
        with unit_fixture() as f:
            f.qualify()
            f.review()
            k = f.publish_change()
            chain = read_chain(f.ledger, "demo")
            cold = History(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)

            def view(h):
                return [(n, State(h, n).view.structure.subj("u"), dict(State(h, n).mode_spec("s2")),
                         State(h, n).tenure("s2")) for n in range(h.last + 1)]
            expected = view(cold)
            self.assertEqual(expected[k][1:], ("s2", NATIVE, k))
            for old in ("ssds-derivation/8", "ssds-derivation/9", "ssds-derivation/10", "ssds-derivation/11", "ssds-derivation/12",
                        "ssds-derivation/13", "ssds-derivation/14", "ssds-derivation/15"):
                stale = json.loads(cold.checkpoint(k))
                stale["key"]["system"] = old
                with self.assertRaises(CheckpointInvalid):
                    History(chain, f.trees, json.dumps(stale).encode())
            self.assertEqual(json.loads(cold.checkpoint(k))["key"]["system"], DERIVATION_VERSION)
            warm = History(chain, f.trees, cold.checkpoint(k - 1), ancestry=f.graph, parents=f.admission.parents)
            self.assertEqual(view(warm), expected)
            w = Workflow(Support(State(cold)))
            self.assertNotIn("rollbacks", Renderer(w, {}, lambda *_: None).inspector())
