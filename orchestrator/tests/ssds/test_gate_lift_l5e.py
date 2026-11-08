"""Gate-lift plan L5e: step 8, no collateral regression (plan §4.7, R65; catalogue §8.3 step 8 and R15; the
integration design I7, revisions 8-9; SD-167, SD-172).

The subject ``code`` (D4, evidence required by policy) has a passing realization of its evidence obligation at the
head. A candidate ``X`` of another item changes ``a.py``, which that realization read. In ``D_n[X]``:

* with no frame rerun, the head's realization no longer holds there, so ``ev`` falls only for want of a rerun the
  frame derives: ``UNRERUN`` (non-merit);
* a frame rerun by ``X``'s enactment whose assessment fails is a demonstrated fall: ``REGRESSION`` (merit);
* a passing frame rerun keeps the term: met;
* a change the realization did not read affects nothing.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.admission.checks import on_merits
from ssds.admission.engine import step8_codes
from ssds.derivation import Support, collateral, frame_state
from ssds.ledger.read import with_id

from ._scenario import HUMAN_B, agent, content, judgment, on_record, submit
from .test_assessment import BAD, GOOD, OBL, Runs


def assess(r: Runs, realization: dict, outcome: str, frame="ADMITTED") -> dict:
    view = r.sc.view(realization["fields"]["execution"]["tree"])
    a = judgment("EVIDENCE_ASSESSMENT", {"realization": realization["id"], "obligation": OBL}, outcome, actor=HUMAN_B,
                 basis=[on_record(realization["id"]), content("spec", view.rev("spec"))], frame=frame,
                 fields={"mode": "ORDINARY", "reading": {"unit": "spec", "rev": view.rev("spec")},
                         **({"failing_outputs": ["x"]} if outcome == "FAIL" else {})})
    r.sc.admit(a)
    return a


class StepEight(unittest.TestCase):
    def setUp(self) -> None:
        self.r = Runs()
        head = self.r.tree("T0")
        assess(self.r, self.r.run(head, GOOD), "PASS")  # code's evidence passes at the head (ev = T)

    def candidate(self, files: dict[str, str]) -> str:
        x, self.cand, _ = submit(self.r.sc, files, agent("maker"), "t-x")
        return x

    def falls(self, x: str):
        s = self.r.sc.derive().s
        head = Support(s)
        framed = Support(frame_state(s.h, s.n, x, s))
        written = set(framed.s.frame.write_set)
        return head, framed, collateral(head, framed, x, written), written

    def frame_run(self, x: str, outcome: dict) -> dict:
        real = self.r.run(self.cand, outcome)  # a run on the candidate's commit, the unmoved branch's (I5)
        framed_real = with_id({**real, "frame": {"transformation": x}, "provenance": {"attempt": 99}})
        self.r.sc.entries[-1]["records"] = [framed_real]  # declared in X's frame (R57, R59)
        return framed_real

    def test_the_head_term_passes(self) -> None:
        s = self.r.sc.derive().s
        d = Support(s)
        self.assertEqual(d.a.ev("code", OBL, lambda n: d.values.get(n, 0), d.base, d.j.nonind), 2)

    def test_a_change_the_evidence_did_not_read_affects_nothing(self) -> None:
        x = self.candidate({"other.txt": "1\n"})
        _, _, falls, written = self.falls(x)
        self.assertNotIn("code", written)
        self.assertEqual(falls, [])

    def test_without_a_frame_rerun_it_waits(self) -> None:
        """§8.3 step 8 "with the affected evidence rerun"; SD-167: the wait is non-merit, answered by the frame's
        REALIZE and ASSESS."""

        x = self.candidate({"a.py": "v = 3\n"})
        head, framed, falls, _ = self.falls(x)
        self.assertEqual([(f.subject, f.term, f.verdict) for f in falls], [("code", "ev", "UNRERUN")])
        self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)), {"OBLIGATION_EVIDENCE_UNRERUN"})
        self.assertFalse(on_merits({"OBLIGATION_EVIDENCE_UNRERUN"}), "a wait: X stays pending (I6)")

    def test_a_failing_frame_rerun_is_a_regression(self) -> None:
        """R15: "a request that makes one fail is refused (REGRESSION)", a merit code (F35)."""

        x = self.candidate({"a.py": "v = 3\n"})
        assess(self.r, self.frame_run(x, BAD), "FAIL", frame={"transformation": x})
        head, framed, falls, _ = self.falls(x)
        self.assertIn(("code", "ev", "REGRESSION"), [(f.subject, f.term, f.verdict) for f in falls])
        self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)), {"REGRESSION"})
        self.assertTrue(on_merits({"REGRESSION"}))

    def test_a_passing_frame_rerun_keeps_the_term(self) -> None:
        x = self.candidate({"a.py": "v = 3\n"})
        assess(self.r, self.frame_run(x, GOOD), "PASS", frame={"transformation": x})
        _, _, falls, _ = self.falls(x)
        self.assertEqual([f for f in falls if f.term == "ev"], [])



class RevivedRetiredFailure(unittest.TestCase):
    """SD-172 (C28 (a)), the first detailing check's SC1: a failure made stale by a passing fix, its requirement then
    retired, revived by a candidate restoring the failing code. ``qual`` falls from ``T`` to ``P`` in the frame while
    no current requirement names the evidence, so no derived route could answer it: ``REGRESSION``."""

    def test_the_revived_failure_is_a_regression(self) -> None:
        import hashlib

        from ._fixtures import record
        from .test_assessment import POLICY

        r = Runs()
        t0, t1 = r.tree("T0"), r.tree("T1", **{"a.py": "v = 2\n"})
        failing = r.fail(r.run(t0, BAD))
        r.run(t0, BAD)
        r.run(t1, GOOD)
        self.assertTrue(r.stale(failing, "T1"), "the fix makes the failure stale at the head")
        relaxed = POLICY.replace("evidence = true", "evidence = false").encode()  # the requirement retires
        digest = "sha256:" + hashlib.sha256(relaxed).hexdigest()
        r.sc.objects.setdefault(r.sc.position, {})[digest] = relaxed
        r.sc.lifecycle(record("RULESET_ADOPTION", target=None, fields={"system": "ssds-rules/1", "policy": digest,
                                                                        "analyzers": ["ssds.analyzer.python/1"]}))
        s = r.sc.derive().s
        self.assertEqual(s.evidence.required("code"), ())
        d = Support(s)
        self.assertEqual(d.a.qual("code", lambda n: d.values.get(n, 0), d.base, d.j.nonind), 2, "qual passes")
        x, _, _ = submit(r.sc, {"a.py": "v = 1\n"}, agent("maker"), "t-revive")  # restores the failing code
        s = r.sc.derive().s
        head, framed = Support(s), Support(frame_state(s.h, s.n, x, s))
        falls = collateral(head, framed, x, set(framed.s.frame.write_set))
        self.assertIn(("code", "qual", "REGRESSION"), [(f.subject, f.term, f.verdict) for f in falls])
        self.assertEqual(step8_codes(head, framed, x, set(framed.s.frame.write_set)), {"REGRESSION"})


class QualPerObligation(unittest.TestCase):
    """R65 on ``qual`` (plan §4.7; L5g's merge review): a failure stale at the head by a fix, under a requirement still
    in force. A candidate writing new content un-stales it only for want of a run on the frame's tree, which the
    frame's own ``REALIZE`` answers: ``UNRERUN``. A candidate restoring the failing content revives it, a fall
    computed from existing records: ``REGRESSION``."""

    def fixed(self) -> Runs:
        r = Runs()
        t0, t1 = r.tree("T0"), r.tree("T1", **{"a.py": "v = 2\n"})
        failing = r.fail(r.run(t0, BAD))
        r.run(t0, BAD)
        assess(r, r.run(t1, GOOD), "PASS")
        self.assertTrue(r.stale(failing, "T1"))
        d = Support(r.sc.derive().s)
        self.assertEqual(d.a.qual("code", lambda n: d.values.get(n, 0), d.base, d.j.nonind), 2, "qual passes")
        return r

    def verdicts(self, r: Runs, content: str):
        x, _, _ = submit(r.sc, {"a.py": content}, agent("maker"), "t-q")
        s = r.sc.derive().s
        head, framed = Support(s), Support(frame_state(s.h, s.n, x, s))
        written = set(framed.s.frame.write_set)
        falls = {(f.term, f.verdict) for f in collateral(head, framed, x, written) if f.subject == "code"}
        return falls, step8_codes(head, framed, x, written)

    def test_new_content_waits_for_the_frame_rerun(self) -> None:
        falls, codes = self.verdicts(self.fixed(), "v = 3\n")
        self.assertIn(("qual", "UNRERUN"), falls)
        self.assertEqual(codes, {"OBLIGATION_EVIDENCE_UNRERUN"})

    def test_restored_failing_content_is_a_regression(self) -> None:
        falls, codes = self.verdicts(self.fixed(), "v = 1\n")
        self.assertIn(("qual", "REGRESSION"), falls)
        self.assertEqual(codes, {"REGRESSION"})



class CausesOfAFall(unittest.TestCase):
    """R65 items 3-4 (plan §4.7; L5's checks K1/B1, B2): each cause of a falling term is classified, and a
    demonstrated cause decides. A frame run counts only while it holds in ``D_n[Y]`` by its roles (R59); an
    unavailable artifact is a custody wait."""

    def stale_fixed(self, r: Runs, t0: str, t1: str) -> dict:
        failing = r.fail(r.run(t0, BAD))
        r.run(t0, BAD)
        assess(r, r.run(t1, GOOD), "PASS")
        self.assertTrue(r.stale(failing, "T1"))
        return failing

    def falls(self, r: Runs, x: str):
        s = r.sc.derive().s
        head, framed = Support(s), Support(frame_state(s.h, s.n, x, s))
        written = set(framed.s.frame.write_set)
        return ({(f.term, f.verdict) for f in collateral(head, framed, x, written) if f.subject == "code"},
                step8_codes(head, framed, x, written))

    def frame_pass(self, r: Runs, x: str, cand: str) -> dict:
        real = r.run(cand, dict(GOOD, y=0))
        framed_real = with_id({**real, "frame": {"transformation": x}, "provenance": {"attempt": 99}})
        r.sc.entries[-1]["records"] = [framed_real]
        assess(r, framed_real, "PASS", frame={"transformation": x})
        return framed_real

    def test_a_disposition_loss_is_not_hidden_by_a_waiting_failure(self) -> None:
        """K1: failure A waits on a run on the new content; failure B's immateriality is made non-current (SC2)."""

        from ._scenario import OWNER, attested

        r = Runs()
        t0, t1 = r.tree("T0"), r.tree("T1", **{"a.py": "v = 2\n"})
        t2 = r.tree("T2", **{"a.py": "v = 9\n"})
        self.stale_fixed(r, t0, t1)
        b = r.fail(r.run(t2, BAD))
        r.sc.absorb({"a.py": "v = 2\n"})
        r.sc.admit(*attested(judgment("IMMATERIALITY", {"records": [b["id"]]}, "IMMATERIAL", actor=OWNER,
                                      basis=[content("code", r.sc.rev("code"))])))
        d = Support(r.sc.derive().s)
        self.assertEqual(d.a.qual("code", lambda n: d.values.get(n, 0), d.base, d.j.nonind), 2)
        x, _, _ = submit(r.sc, {"a.py": "v = 3\n"}, agent("maker"), "t-k1")
        falls, codes = self.falls(r, x)
        self.assertIn(("qual", "REGRESSION"), falls)
        self.assertEqual(codes, {"REGRESSION"})

    def test_a_frame_run_left_behind_by_a_head_move_is_not_the_rerun(self) -> None:
        """B2: X's passing frame run on C, assessed; an unrelated head move makes the destination a merge commit."""

        r = Runs()
        t0 = r.tree("T0m", **{"a.py": "v = 1\n\n\n\n#end\n"})
        t1 = r.tree("T1", **{"a.py": "v = 2\n\n\n\n#end\n"})
        failing = r.fail(r.run(t0, BAD))
        r.run(t0, BAD)
        assess(r, r.run(t1, GOOD), "PASS")
        self.assertTrue(r.stale(failing, "T1"))
        x, cand, _ = submit(r.sc, {"a.py": "v = 3\n\n\n\n#end\n"}, agent("maker"), "t-b2")
        old = self.frame_pass(r, x, cand)
        self.assertEqual(self.falls(r, x), (set(), set()), "the frame run answers step 8")
        r.sc.absorb({"a.py": "v = 2\n\n\n\n#end2\n"})
        assess(r, r.run(r.sc.head, dict(GOOD, z=1)), "PASS")
        s = r.sc.derive().s
        self.assertEqual(Support(frame_state(s.h, s.n, x, s)).current(old["id"]), 0)
        falls, codes = self.falls(r, x)
        self.assertEqual(falls, {("ev", "UNRERUN"), ("qual", "UNRERUN")})
        self.assertEqual(codes, {"OBLIGATION_EVIDENCE_UNRERUN"})

    def test_an_unavailable_frame_run_is_a_custody_wait(self) -> None:
        """B2: a passing, assessed frame rerun whose evaluated outcome is marked UNAVAILABLE (§17.4)."""

        from ._fixtures import record

        r = Runs()
        t0, t1 = r.tree("T0"), r.tree("T1", **{"a.py": "v = 2\n"})
        self.stale_fixed(r, t0, t1)
        x, cand, _ = submit(r.sc, {"a.py": "v = 3\n"}, agent("maker"), "t-b2c")
        real = self.frame_pass(r, x, cand)
        self.assertEqual(self.falls(r, x), (set(), set()))
        r.sc.admit(record("AVAILABILITY", target={"digest": real["fields"]["evaluated"]}, outcome="UNAVAILABLE",
                          actor=HUMAN_B))
        falls, codes = self.falls(r, x)
        self.assertEqual(falls, {("ev", "UNRERUN"), ("qual", "UNRERUN")})
        self.assertEqual(codes, {"OBLIGATION_EVIDENCE_UNRERUN"})



class FrameMemo(unittest.TestCase):
    """``frames.frame_at`` (plan revision 75; L5's Codex check N1): one Frame per History for equal inputs, distinct
    ones for a Transformation differing only in ``adopts``, and none shared across Histories."""

    def test_identity_and_isolation(self) -> None:
        from dataclasses import replace

        from ssds.derivation.frames import frame_at, transformation_of

        r = Runs()
        x, _, _ = submit(r.sc, {"a.py": "v = 3\n"}, agent("maker"), "t-memo")
        s = r.sc.derive().s
        t = transformation_of(s, x)
        one = frame_at(s.h, s.n, t, s.enactment(x))
        self.assertIs(frame_at(s.h, s.n, t, s.enactment(x)), one)
        self.assertIs(frame_state(s.h, s.n, x, s), frame_state(s.h, s.n, x, s), "one State per Frame")
        other = replace(t, adopts=((("ssds.unit", "probe"), None),))
        self.assertIsNot(frame_at(s.h, s.n, other, s.enactment(x)), one)
        fresh = r.sc.derive().s
        self.assertIsNot(frame_at(fresh.h, fresh.n, t, fresh.enactment(x)), one)
        self.assertEqual(frame_at(fresh.h, fresh.n, t, fresh.enactment(x)).write_set, one.write_set)


if __name__ == "__main__":
    unittest.main()
