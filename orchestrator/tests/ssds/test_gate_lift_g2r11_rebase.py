"""Revision 11 row 3 invariant (v), review A4/N1: History.rebased maps X' to
id(X); a clean rebase preserves W, coverage and Admission's review minimum.
Real derivation and Admission helper on a Scenario history, as L4b; no signed
Admission claim. The retained-unit-moved-in-B' strand is outside this clean case.
"""
import unittest
from ssds.derivation import Workflow, icommit_spec
from ssds.derivation.frames import transformation_of
from ssds.ledger.read import transformation_id
from ssds.admission.engine import review_minimum_codes
from tests.ssds._scenario import Scenario, agent, content, judgment, submit
from tests.ssds.test_frames import UNITS

M = ".ssds/manifest.toml"

class CleanRebase(unittest.TestCase):
    def test_rebase_keeps_coverage(self):
        sc = Scenario(UNITS, {"u.md": "1\n", "w.md": "5\n"})
        x, c, _ = submit(sc, {"u.md": "2\n"}, agent("maker"), "task-1")
        urev = sc.view(c).rev("u")
        good = [content("u", urev)]
        r0 = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("reviewer"), actor_class="AGENT",
                      basis=good, frame={"transformation": x})
        bad0 = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("reviewer2"), actor_class="AGENT",
                        basis=[], frame={"transformation": x})
        sc.admit(r0, bad0)
        d = sc.derive(); w = Workflow(d)
        before = (w.covers_outputs(r0["id"], x), w.covers_outputs(bad0["id"], x), d.j.judged_content(r0["id"]))
        codes_before = (review_minimum_codes(r0, d), review_minimum_codes(bad0, d))
        self.assertEqual(codes_before, (set(), {"REVIEW_BASIS_MINIMUM"}))
        h = sc.absorb({"w.md": "6\n"})
        s = sc.derive().s
        spec = icommit_spec(transformation_of(s, x), h, sc.trees.__getitem__, M, "demo")
        self.assertEqual(spec.branch, "merge")
        sc.trees[spec.commit] = spec.tree
        xp = transformation_id(h, spec.commit)
        frame = {"transformation": xp, "base": h, "candidate": spec.commit, "adopts": [], "rebases": x}
        r1 = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("reviewer3"), actor_class="AGENT",
                      basis=good, frame=frame)
        bad1 = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("reviewer4"), actor_class="AGENT",
                        basis=[], frame=frame)
        sc.admit(r1, bad1)
        d = sc.derive(); w = Workflow(d)
        self.assertIsNotNone(d.s.h.rebased(xp, d.s.n))
        after = (w.covers_outputs(r0["id"], x), w.covers_outputs(bad0["id"], x), d.j.judged_content(r0["id"]))
        self.assertEqual(d.s.h.rebased(xp, d.s.n), x, "L4b: X' judges id(X)'s content")
        self.assertEqual(d.j.judged_content(r1["id"]), d.j.judged_content(r0["id"]))
        self.assertTrue(w.covers_outputs(r1["id"], xp))
        self.assertEqual((review_minimum_codes(r0, d), review_minimum_codes(bad0, d)), codes_before)
        self.assertEqual(before, after)
        self.assertTrue(w.covers_outputs(r1["id"], x))
        self.assertFalse(w.covers_outputs(bad1["id"], x))
        self.assertEqual(review_minimum_codes(r1, d), set())
        self.assertEqual(review_minimum_codes(bad1, d), {"REVIEW_BASIS_MINIMUM"})

if __name__ == "__main__":
    unittest.main()
