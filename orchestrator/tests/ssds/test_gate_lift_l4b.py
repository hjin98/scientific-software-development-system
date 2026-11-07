"""Gate-lift plan L4b: the rebase frame and its acting (plan §4.6, "L4 detailed"; the integration design I5;
SD-164; checks B4, B5, RB2, RRB1, RRB3; reading R51).

* Step 2 admits a frame record ``{transformation: X', base: B', candidate: C', adopts: A', rebases: X}`` only in
  ``icommit(X, B')``'s merge branch, with ``X'``'s identity, ``B'`` an admitted head, ``A' = A`` and ``A = ∅`` until
  A12, and, for a passing record, ``X`` not integrated.
* ``REF_REBASE_IDENTITY`` refuses a candidate that is another submitted transformation's merge-branch rebase, in
  either order.
* Derivation reads ``X'`` from that record: ``X'``'s enactment, makers and judged content are ``X``'s; one frame
  test (``in_enactment_frame``) counts a frame-``X'`` record in ``X``'s enactment; ``Support.sat``'s "in frame" is
  any frame of the record's enactment (F33).
* Model 3: the direct ``icommit(X, H2)`` equals the chained rebase over richer histories, wherever no own-unit move
  or conflict occurs (always from ``X``, I5).
* R51: the pinned merge refuses a file and a directory of one name, as Git's merge does.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import itertools
import unittest

from ssds.content import Entry, Tree, commit_parents, merge3
from ssds.derivation import Support, frame_state, icommit_spec, in_enactment_frame
from ssds.derivation.frames import Transformation, transformation_of
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import commit, git, record
from ._scenario import Scenario, agent, content, judgment, submit
from .test_frames import UNITS
from .test_phase_f_step4c import AdmissionRequests

M = ".ssds/manifest.toml"
ELEMENT = {"absorption": "sha256:" + "4" * 64, "key": ["guide", "kind"], "value": "D3"}  # an S-8 adopts element


class RebaseInDerivation(unittest.TestCase):
    """X' read from its admitted frame record: its enactment, roles, makers and acting are X's (§5.2, §7.6, F33)."""

    def setUp(self) -> None:
        self.sc = Scenario(UNITS, {"u.md": "1\n", "w.md": "5\n"})
        self.x, self.c, _ = submit(self.sc, {"u.md": "2\n"}, agent("maker"), "task-1")
        self.h = self.sc.absorb({"w.md": "6\n"})                       # an unrelated admitted change
        s = self.sc.derive().s
        spec = icommit_spec(transformation_of(s, self.x), self.h, self.sc.trees.__getitem__, M, "demo")
        self.assertEqual(spec.branch, "merge")
        self.sc.trees[spec.commit] = spec.tree
        self.cp = spec.commit
        self.xp = transformation_id(self.h, self.cp)
        self.frame = {"transformation": self.xp, "base": self.h, "candidate": self.cp, "adopts": [], "rebases": self.x}

    def review(self, basis=()) -> dict:
        return judgment("REVIEW", {"transformation": self.x}, "PASS", actor=agent("reviewer"), actor_class="AGENT",
                        basis=list(basis), frame=self.frame)

    def test_x_prime_is_in_x_enactment(self) -> None:
        rid = self.sc.admit(self.review())[0]["id"]
        s = self.sc.derive().s
        xp = transformation_of(s, self.xp)
        self.assertEqual((xp.base, xp.candidate, xp.rebases), (self.h, self.cp, self.x))
        self.assertEqual(s.enactment(self.xp), s.enactment(self.x))
        self.assertEqual(s.enactment(self.x), "task-1")
        self.assertTrue(in_enactment_frame(s, s.record(rid)["frame"], self.x))
        self.assertTrue(in_enactment_frame(s, {"transformation": self.x}, self.x))
        self.assertFalse(in_enactment_frame(s, {"transformation": "sha256:" + "7" * 64}, self.x))
        self.assertFalse(in_enactment_frame(s, "ADMITTED", self.x))

    def test_before_its_declaration_x_prime_is_unknown(self) -> None:
        s = self.sc.derive().s
        self.assertIsNone(transformation_of(s, self.xp))
        self.assertIsNone(s.enactment(self.xp))

    def test_a_frame_x_prime_record_acts_in_x_frame_not_in_the_admitted_state(self) -> None:
        """§5.2: a record of any frame of X's enactment acts in every frame of it; nothing integrated, so not in the
        admitted state."""

        rid = self.sc.admit(self.review())[0]["id"]
        s = self.sc.derive().s
        framed = frame_state(s.h, s.n, self.x, s)
        self.assertIsNotNone(framed)
        self.assertTrue(framed.acts(rid))
        self.assertFalse(s.acts(rid))

    def test_its_makers_and_judged_content_are_x_s(self) -> None:
        """L4 check B4: an agent's judgment in frame X' keeps X's makers (never UNKNOWN) and X's judged scope."""

        rec = self.sc.admit(self.review())[0]
        s = self.sc.derive().s
        j = Support(s).j
        self.assertEqual(s.h.makers(self.xp, s.n), s.h.makers(self.x, s.n))
        self.assertEqual(s.h.makers(self.x, s.n), [agent("maker")])
        pieces = j._candidate_pieces(rec)
        self.assertTrue(pieces)
        self.assertTrue(all(agent("maker") in makers and "UNKNOWN" not in makers for makers in pieces.values()))
        self.assertEqual(j._transformation_work(self.xp, None), j._transformation_work(self.x, None))

    def test_a_frame_x_prime_before_image_keeps_its_role_in_x_frame(self) -> None:
        """F33 and ``Support.sat``: "in frame" is any frame of the record's enactment, so a frame-X' before-image read
        in ``D_n[X]`` is checked against the head, not taken as a fixed fact. The head then makes X's own change (an
        identical change, so the frame still exists): the before-image no longer holds."""

        before = self.sc.rev("u")
        rec = self.sc.admit(self.review([content("u", before)]))[0]  # u's revision in tree(B'): a before-image
        self.sc.absorb({"u.md": "2\n"})
        s = self.sc.derive().s
        framed = frame_state(s.h, s.n, self.x, s)
        self.assertIsNotNone(framed, "an identical change merges cleanly")
        support = Support(framed)
        self.assertEqual(support.stale_entries(rec, support.frame_of(rec["id"])), [0])


class Model3DirectAgainstChained(unittest.TestCase):
    """The integration design §7's model 3, on the built merge: ``icommit(X, H2)`` from X against rebasing X'_H1 onto
    H2, over histories of three head moves with multi-unit candidates (I5: "always rebased from X")."""

    BASE = {"a.md": "a1\na2\na3\na4\n", "b.md": "b1\nb2\nb3\n", "c.md": "c1\n", "d.md": "d1\nd2\n"}

    def t(self, files: dict[str, str]) -> Tree:
        return Tree({p: Entry("100644", v.encode()) for p, v in files.items()})

    def edits(self):
        """Candidate edits and head moves: line edits in disjoint and shared files, additions and deletions."""

        return [
            {"a.md": "A1\na2\na3\na4\n"}, {"a.md": "a1\na2\na3\nA4\n"}, {"b.md": "b1\nB2\nb3\n"},
            {"c.md": None}, {"e.md": "e1\n"}, {"d.md": "d1\nd2\nd3\n"}, {"a.md": "a1\nA2\na3\na4\n", "b.md": "B1\nb2\nb3\n"},
        ]

    def apply(self, files: dict, edit: dict) -> dict:
        out = dict(files)
        for path, value in edit.items():
            if value is None:
                out.pop(path, None)
            else:
                out[path] = value
        return out

    def test_direct_equals_chained_wherever_both_are_clean(self) -> None:
        edits = self.edits()
        compared = 0
        for cand_edits in itertools.combinations(range(len(edits)), 2):
            cand = self.BASE
            for i in cand_edits:
                cand = self.apply(cand, edits[i])
            for moves in itertools.product(range(len(edits)), repeat=3):
                heads = [self.BASE]
                for i in moves:
                    heads.append(self.apply(heads[-1], edits[i]))
                own = {p for p in set(self.BASE) | set(cand) if self.BASE.get(p) != cand.get(p)}
                if any(h.get(p) != self.BASE.get(p) for h in heads[1:] for p in own):
                    continue  # an own-unit move (each file one unit here) ends X (I1 end 3): outside the domain
                b, c = self.t(self.BASE), self.t(cand)
                chained = c
                prev = b
                ok = True
                for h in heads[1:]:
                    nxt, _ = merge3(prev, self.t(h), chained, M)
                    if nxt is None:
                        ok = False
                        break
                    prev, chained = self.t(h), nxt
                direct, _ = merge3(b, self.t(heads[-1]), c, M)
                if not ok or direct is None:
                    continue
                compared += 1
                with self.subTest(candidate=cand_edits, moves=moves):
                    self.assertEqual(dict(direct.items()), dict(chained.items()))
        self.assertGreater(compared, 100, "the histories exercise the comparison")


class FileAndDirectoryMerge(unittest.TestCase):
    """R51 (L4a check note): the pinned merge refuses a file and a directory of one name, which no Git tree holds."""

    def test_refused(self) -> None:
        b = Tree({"x": Entry("100644", b"1\n")})
        h = Tree({"x": Entry("100644", b"1\n"), "a": Entry("100644", b"file\n")})
        c = Tree({"x": Entry("100644", b"1\n"), "a/b": Entry("100644", b"dir\n")})
        merged, reason = merge3(b, h, c, M)
        self.assertIsNone(merged)
        self.assertIn("a file and a directory", reason)


class RebaseAtAdmission(AdmissionRequests):
    """Step 2 on a rebase frame and on ``REF_REBASE_IDENTITY``, through the real Admission engine (catalogue §8.3 step
    2; I5; gate-lift plan §4.6, L4b)."""

    def setUp(self) -> None:
        super().setUp()
        from ssds.admission.engine import Admission

        f = self.f
        self.adm = Admission(f.home, "demo", f.trees, product=f.product, parents=commit_parents(f.product))
        self.cand = self.candidate({"guide.md": "# Guide\n\n## Introduction\n\nHello again.\n\n## Usage\n\nRun it.\n"})
        (f.product / "notes.md").write_text("an unrelated admitted change\n")
        self.h = commit(f.product, "unrelated")
        self.admit_at(self.h, [with_id({**_finding(), "actor": f.human()})])     # absorbs H: an admitted head
        self.result = self.submitting(self.cand)
        self.x = self.result["target"]["transformation"]
        x = Transformation(self.x, f.baseline, self.cand, ())
        spec = icommit_spec(x, self.h, f.trees, M, "demo")
        self.assertEqual(spec.branch, "merge")
        for oid, loose in spec.objects.items():      # the Dispatcher's writer at L5; here the test writes it
            kind, body = loose.split(b" ", 1)[0].decode(), loose.split(b"\0", 1)[1]
            self.assertEqual(git(f.product, "hash-object", "-w", "-t", kind, "--stdin", data=body), oid)
        self.cp = spec.commit

    def admit_at(self, obs: str, records: list[dict]):
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        f = self.f
        req = f.request(records, base_position=len(f.entries()) - 1)
        req["binding"] = {"human": {"actor": f.human(), "signature": sshsig(f.private, request_message(req))}}
        return self.adm.admit(req, obs)

    def framed(self, frame: dict) -> dict:
        return with_id({**record("ACCEPTANCE", target={"subject": "guide", "scope_id": "sha256:" + "0" * 64,
                                                       "rev": "sha256:" + "0" * 64}, outcome="PASS", frame=frame),
                        "actor": self.f.human()})

    def frame(self, **change) -> dict:
        out = {"transformation": transformation_id(self.h, self.cp), "base": self.h, "candidate": self.cp,
               "adopts": [], "rebases": self.x}
        out.update(change)
        return out

    def codes(self, records: list[dict], rid: str) -> tuple[str, ...]:
        return tuple(dict(self.admit_at(self.h, records).refused).get(rid, ()))

    def test_the_merge_branch_frame_passes_step_two(self) -> None:
        rec = self.framed(self.frame())
        self.assertNotIn("REF_TRANSFORMATION", self.codes([self.result, rec], rec["id"]))

    def test_every_other_rebase_frame_is_refused_at_step_two(self) -> None:
        """L4b: X''s identity, B' admitted, the merge branch with C' = icommit(X, B'), A' = A (checks B5, N9)."""

        other = self.candidate({"guide.md": "# Guide\n\nunrelated\n"})
        cases = {
            "the empty or unmoved branch (X itself at its base)": self.frame(
                transformation=transformation_id(self.f.baseline, self.cand), base=self.f.baseline,
                candidate=self.cand),
            "a wrong C'": self.frame(transformation=transformation_id(self.h, other), candidate=other),
            "X''s field naming X": self.frame(transformation=self.x),
            "a bogus X' field": self.frame(transformation="sha256:" + "8" * 64),
            "B' not an admitted head": self.frame(transformation=transformation_id(other, self.cp), base=other),
            "rebases naming no submission": self.frame(rebases="sha256:" + "9" * 64),
            "A' differing from A": self.frame(
                transformation=transformation_id(self.h, self.cp, [ELEMENT]), adopts=[ELEMENT]),
        }
        for name, frame in cases.items():
            with self.subTest(name):
                rec = self.framed(frame)
                self.assertIn("REF_TRANSFORMATION", self.codes([self.result, rec], rec["id"]))

    def write_spec(self, x: Transformation, head: str):
        spec = icommit_spec(x, head, self.f.trees, M, "demo")
        for oid, loose in (spec.objects or {}).items():
            kind, body = loose.split(b" ", 1)[0].decode(), loose.split(b"\0", 1)[1]
            git(self.f.product, "hash-object", "-w", "-t", kind, "--stdin", data=body)
        return spec

    def test_a_valid_spec_on_a_head_never_admitted_is_refused(self) -> None:
        """B' must be an admitted head: the merge commit onto an unadmitted commit with H's tree is refused."""

        git(self.f.product, "checkout", "--quiet", "-b", "never", self.f.baseline)
        (self.f.product / "notes.md").write_text("an unrelated admitted change\n")
        hn = commit(self.f.product, "the same tree, never admitted")
        git(self.f.product, "checkout", "--quiet", "main")
        spec = self.write_spec(Transformation(self.x, self.f.baseline, self.cand, ()), hn)
        self.assertEqual(spec.branch, "merge")
        rec = self.framed(self.frame(transformation=transformation_id(hn, spec.commit), base=hn, candidate=spec.commit))
        self.assertIn("REF_TRANSFORMATION", self.codes([self.result, rec], rec["id"]))

    def test_an_empty_candidate_has_no_rebase_frame(self) -> None:
        """I5: the empty branch integrates X itself, so no X' exists to declare (Review V1)."""

        empty = self.candidate({"guide.md": (self.f.product / "guide.md").read_text()})
        git(self.f.product, "commit", "--quiet", "--allow-empty", "-m", "drift, nothing to change")
        result = self.submitting(empty)
        x = result["target"]["transformation"]
        spec = icommit_spec(Transformation(x, self.f.baseline, empty, ()), self.h, self.f.trees, M, "demo")
        self.assertEqual((spec.branch, spec.commit), ("empty", self.h))
        rec = self.framed({"transformation": transformation_id(self.h, self.h), "base": self.h, "candidate": self.h,
                           "adopts": [], "rebases": x})
        self.assertIn("REF_TRANSFORMATION", self.codes([result, rec], rec["id"]))

    def test_a_copied_merge_commit_is_refused_in_either_order(self) -> None:
        """I5 ``REF_REBASE_IDENTITY``: a candidate equal to X's merge commit onto its own base."""

        copy = with_id({**self.submitting(self.cp, base=self.h)})
        self.assertIn("REF_REBASE_IDENTITY", self.codes([self.result, copy], copy["id"]))
        self.assertIn("REF_REBASE_IDENTITY", self.codes([copy, self.result], self.result["id"]))

    def test_an_ordinary_candidate_is_not_refused(self) -> None:
        ordinary = self.submitting(self.candidate({"other.md": "x\n"}), base=self.f.baseline)
        self.assertNotIn("REF_REBASE_IDENTITY", self.codes([self.result, ordinary], ordinary["id"]))


def _finding():
    from .test_admission_requests import finding

    return finding()


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------- L4b's check: B1-B3


def _bare_admission(trees, ledger_id: str = "demo", parents=None):
    """The engine's step-2 methods alone, over a fixture's trees (no home is read by them)."""

    from ssds.admission.engine import Admission

    adm = object.__new__(Admission)
    adm.trees, adm.ledger_id, adm.parents, adm.ancestry = trees, ledger_id, parents, None
    return adm


class StepTwoOnAScenario(unittest.TestCase):
    """``_rebase_frame_code`` on a scenario ledger, where an integration can be a fixture entry (L4b check B3)."""

    def setUp(self) -> None:
        from ._fixtures import admission_body

        self.admission_body = admission_body
        self.sc = Scenario(UNITS, {"u.md": "1\n", "w.md": "5\n"})
        self.x, self.c, _ = submit(self.sc, {"u.md": "2\n"}, agent("maker"), "task-1")
        self.h = self.sc.absorb({"w.md": "6\n"})
        s = self.sc.derive().s
        self.spec = icommit_spec(transformation_of(s, self.x), self.h, self.sc.trees.__getitem__, M, "demo")
        self.sc.trees[self.spec.commit] = self.spec.tree
        self.adm = _bare_admission(self.sc.trees.__getitem__)

    def frame(self, **change) -> dict:
        out = {"transformation": transformation_id(self.h, self.spec.commit), "base": self.h,
               "candidate": self.spec.commit, "adopts": [], "rebases": self.x}
        out.update(change)
        return out

    def code(self, rec: dict, records=()) -> str | None:
        s = self.sc.derive().s
        heads = {s.h.head(k) for k in range(s.n + 1)}
        return self.adm._rebase_frame_code(s, rec, rec["frame"], heads, [rec, *records], {})

    def review(self, outcome: str = "PASS", **change) -> dict:
        return judgment("REVIEW", {"transformation": self.x}, outcome, actor=agent("reviewer"), actor_class="AGENT",
                        frame=self.frame(**change))

    def test_the_merge_branch_frame_is_admitted(self) -> None:
        self.assertIsNone(self.code(self.review()))

    def test_c_prime_is_the_commit_not_only_its_tree(self) -> None:
        """N9: ``C' = icommit(X, B')``, the commit identity; another commit with the same tree is refused."""

        other = "e" * 40
        self.sc.trees[other] = self.spec.tree
        self.assertEqual(self.code(self.review(transformation=transformation_id(self.h, other), candidate=other)),
                         "REF_TRANSFORMATION")

    def test_a_rebase_of_a_rebase_is_refused(self) -> None:
        """I5: always rebased from X, never chained."""

        self.sc.admit(self.review())
        xp = transformation_id(self.h, self.spec.commit)
        h2 = self.sc.absorb({"w.md": "7\n"})
        s = self.sc.derive().s
        chained = icommit_spec(transformation_of(s, xp), h2, self.sc.trees.__getitem__, M, "demo")
        self.assertEqual(chained.branch, "merge")
        self.sc.trees[chained.commit] = chained.tree
        rec = judgment("REVIEW", {"transformation": self.x}, "PASS", actor=agent("reviewer"), actor_class="AGENT",
                       frame={"transformation": transformation_id(h2, chained.commit), "base": h2,
                              "candidate": chained.commit, "adopts": [], "rebases": xp})
        self.assertEqual(self.code(rec), "REF_TRANSFORMATION")

    def test_a_declared_x_prime_is_fixed_for_a_later_plain_frame(self) -> None:
        """A later record in plain frame ``{transformation: X'}`` names a fixed transformation (check S29)."""

        self.sc.admit(self.review())
        xp = transformation_id(self.h, self.spec.commit)
        later = judgment("REVIEW", {"transformation": self.x}, "PASS", actor=agent("reviewer"), actor_class="AGENT",
                         frame={"transformation": xp})
        self.assertIn(xp, self.adm._fixed_transformations(self.sc.derive().s, [later]))

    def test_an_integrated_x_refuses_a_passing_record_and_keeps_a_never_lost_one(self) -> None:
        """L4 re-checks RB2, RRB3: once X integrates, a passing frame-X' record is refused; a never-lost one in flight
        (an adverse review, §8.3 step 6, §10.4) is still admitted."""

        self.sc.entries.append(self.admission_body(self.sc.position, self.h, self.spec.commit, integrates=self.x))
        self.assertEqual(self.code(self.review("PASS")), "REF_TRANSFORMATION")
        self.assertIsNone(self.code(self.review("NO_PASS")))

    def test_an_adopting_rebase_frame_waits_for_a12(self) -> None:
        """SD-161: ``A ≠ ∅`` is refused ``SCHEMA_UNSUPPORTED`` until A12."""

        from ._scenario import fresh

        cand = self.sc.add_tree(Tree({**self.sc.trees[self.h], "u.md": Entry("100644", b"3\n")}))
        x = transformation_id(self.h, cand, [ELEMENT])
        result = record("TASK_RESULT", target={"task": "task-a", "candidate": cand, "transformation": x,
                                               "base": self.h, "adopts": [ELEMENT]},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x})
        result["binding"] = fresh(agent("maker"), "task-a")
        self.sc.admit(with_id(result))
        h2 = self.sc.absorb({"w.md": "7\n"})
        s = self.sc.derive().s
        xa = transformation_of(s, x)
        spec = icommit_spec(xa, h2, self.sc.trees.__getitem__, M, "demo")
        self.sc.trees[spec.commit] = spec.tree
        frame = {"transformation": transformation_id(h2, spec.commit, [ELEMENT]), "base": h2,
                 "candidate": spec.commit, "adopts": [ELEMENT], "rebases": x}
        rec = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("reviewer"), actor_class="AGENT",
                       frame=frame)
        self.assertEqual(self.code(rec), "SCHEMA_UNSUPPORTED")

    def test_a_declaration_is_read_only_from_its_position(self) -> None:
        """``History.rebased`` and ``transformation_of`` are position-aware: before the declaring entry, X' is
        unknown."""

        self.sc.admit(self.review())
        at = self.sc.position - 1
        xp = transformation_id(self.h, self.spec.commit)
        self.assertIsNotNone(transformation_of(self.sc.derive(at).s, xp))
        self.assertIsNone(transformation_of(self.sc.derive(at - 1).s, xp))
        self.assertIsNone(self.sc.derive(at - 1).s.h.rebased(xp, at - 1))

    def test_rebase_identity_reads_the_admitted_pool(self) -> None:
        """I5: against every admitted submission, not only co-submitted ones (check S19)."""

        copy = {"task": "t-copy", "candidate": self.spec.commit, "base": self.h,
                "transformation": transformation_id(self.h, self.spec.commit)}
        s = self.sc.derive().s
        self.assertTrue(self.adm._rebase_identity(s, copy, []))
        ordinary = {"task": "t-o", "candidate": self.c, "base": self.h,
                    "transformation": transformation_id(self.h, self.c)}
        self.assertFalse(self.adm._rebase_identity(s, ordinary, []))


class TheGuard(unittest.TestCase):
    """``is_rebase_of``: the spec decides, the parents only filter, ``A' = A``, and the merge branch only (I5)."""

    def setUp(self) -> None:
        from .test_gate_lift_l4a import StubTrees

        self.s = StubTrees()
        self.B = self.s.add("B", {"code": b"c0\n", "doc": b"d0\n"})
        self.H = self.s.add("H", {"code": b"c0\n", "doc": b"d1\n"})
        self.C = self.s.add("C", {"code": b"c1\n", "doc": b"d0\n"})
        self.E = self.s.add("E", {"code": b"c0\n", "doc": b"d0\n"})
        self.x = Transformation(transformation_id(self.B, self.C), self.B, self.C, ())
        spec = icommit_spec(self.x, self.H, self.s, M, "demo")
        self.s.t[spec.commit] = spec.tree
        self.copy = Transformation(transformation_id(self.H, spec.commit), self.H, spec.commit, ())

    def test_the_fallback_computes_where_parents_are_unreadable(self) -> None:
        from ssds.derivation.icommit import is_rebase_of

        self.assertTrue(is_rebase_of(self.copy, self.x, self.s, M, "demo", lambda c: None))
        self.assertTrue(is_rebase_of(self.copy, self.x, self.s, M, "demo", None))
        self.assertFalse(is_rebase_of(self.copy, self.x, self.s, M, "demo", lambda c: ("0" * 40,)))

    def test_adoptions_must_match(self) -> None:
        from ssds.derivation.icommit import is_rebase_of

        adopting = Transformation(self.copy.id + "a", self.H, self.copy.candidate, ((("k", "v"), "x"),))
        self.assertFalse(is_rebase_of(adopting, self.x, self.s, M, "demo"))

    def test_an_empty_candidate_has_no_copy_to_refuse(self) -> None:
        """A ``C = B`` result at the moved head (``(H, H)``) is never refused as a copy of an empty X: the empty branch
        admits ``H`` itself, which is no machinery commit (check S26)."""

        from ssds.derivation.icommit import is_rebase_of

        empty = Transformation(transformation_id(self.B, self.E), self.B, self.E, ())
        at_head = Transformation(transformation_id(self.H, self.H), self.H, self.H, ())
        self.assertFalse(is_rebase_of(at_head, empty, self.s, M, "demo"))


class MalformedAndUnfixedAtAdmission(RebaseAtAdmission):
    """L4b's check B1 and B2, through the real engine."""

    def test_a_malformed_rebase_frame_is_decided_not_raised(self) -> None:
        """B1: step 1 refuses a malformed frame, and every request is decided (§8.3)."""

        d = "sha256:" + "d" * 64
        for frame in ({"transformation": d, "rebases": ["a"]}, {"transformation": d, "rebases": self.x}):
            with self.subTest(frame=frame):
                rec = self.framed(frame)
                decision = self.admit_at(self.h, [self.result, rec])
                self.assertIn("SCHEMA_RECORD", dict(decision.refused).get(rec["id"], ()))

    def test_a_refused_co_submitted_x_fixes_no_rebase(self) -> None:
        """B2: X's own result refused (its base no admitted head), so its rebase frame fixes nothing, and no
        declaration reaches ``History.rebases``."""

        from ssds.derivation import derive
        from ssds.ledger.read import read_chain

        git(self.f.product, "checkout", "--quiet", "-b", "side", self.f.baseline)
        (self.f.product / "side.md").write_text("never admitted\n")
        side = commit(self.f.product, "a base that is no admitted head")
        cand = self.candidate({"side.md": "never admitted\n", "guide.md": "# Guide\n\nchanged\n"})
        git(self.f.product, "checkout", "--quiet", "main")
        result = self.submitting(cand, base=side)
        x2 = result["target"]["transformation"]
        spec = self.write_spec(Transformation(x2, side, cand, ()), self.h)
        report = with_id({**_finding(), "actor": self.f.human(),
                          "frame": {"transformation": transformation_id(self.h, spec.commit), "base": self.h,
                                    "candidate": spec.commit, "adopts": [], "rebases": x2}})
        decision = self.admit_at(self.h, [result, report])
        self.assertIn("REF_TRANSFORMATION", dict(decision.refused).get(report["id"], ()))
        chain = read_chain(self.f.home.ledger_repository("demo"), "demo")
        self.assertNotIn(transformation_id(self.h, spec.commit), derive(chain, self.f.trees).s.h.rebases)


class TheReadersCountAFrameXPrimeRecord(unittest.TestCase):
    """L4 re-check RRB1: the item's reviews, REVIEW(X)'s answers and the brief's resolution read a frame-X' record
    as X's (§5.2, F33)."""

    def setUp(self) -> None:
        from .test_routes import Flow

        self.f = Flow()
        self.x, self.cand = self.f.submit("# Records\nThe solver adapts.\n")
        self.h = self.f.sc.absorb({"notes.md": "unrelated\n"})
        s = self.f.sc.derive().s
        spec = icommit_spec(transformation_of(s, self.x), self.h, self.f.sc.trees.__getitem__, M, "demo")
        self.assertEqual(spec.branch, "merge")
        self.f.sc.trees[spec.commit] = spec.tree
        self.cp = spec.commit

    def frame_review(self, outcome: str, findings=None, obligation: str | None = None) -> dict:
        from ._fixtures import typed_findings
        from ._scenario import fresh

        f = self.f
        f.counter += 1
        task = f"review-{f.counter}"
        before, after = f.sc.view(), f.sc.view(self.cp)
        changed = [u for u in after.structure.units if u not in before.structure.units or before.rev(u) != after.rev(u)]
        frame = {"transformation": transformation_id(self.h, self.cp), "base": self.h, "candidate": self.cp,
                 "adopts": [], "rebases": self.x}
        verdict = judgment("REVIEW", {"transformation": self.x}, outcome, actor=agent("checker"), actor_class="AGENT",
                           basis=[content(u, after.rev(u)) for u in sorted(changed)]
                           + [content("plan.work.item", f.sc.rev("plan.work.item"))],
                           frame=frame, binding={**fresh(agent("checker"), task),
                                                 **({"obligation": obligation} if obligation else {})})
        result = record("TASK_RESULT", target={"task": task}, outcome="COMPLETE", actor=agent("checker"),
                        actor_class="AGENT", fields={"slots": {"claims": [], "findings": typed_findings(findings)
                                                               if findings is not None else {"none": "NONE_FOUND"}}})
        result["binding"] = fresh(agent("checker"), task)
        f.sc.admit(verdict, with_id(result))
        return verdict

    def open_reviews(self) -> list:
        return [o for o in self.f.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == self.x]

    def test_a_frame_x_prime_review_answers_review_x(self) -> None:
        (open_review,) = self.open_reviews()  # REVIEW(X) is derived while X is pending
        self.assertIsNone(self.f.w().answer(open_review))
        verdict = self.frame_review("PASS", obligation=open_review.id)
        self.assertEqual(self.f.w().answer(open_review), verdict["id"], "answered by the review against the rebase (I4)")

    def test_an_adverse_frame_x_prime_review_counts_as_x_s(self) -> None:
        self.assertEqual(self.f.route(), "pending-candidate")
        self.frame_review("NO_PASS", findings=[{"obligation": "o1", "units": ["records"]}])
        self.assertNotEqual(self.f.route(), "pending-candidate", "the item's reviews read it as X's")

    def test_a_later_frame_x_prime_review_resolves_an_earlier_finding(self) -> None:
        from ssds.derivation.briefing import Briefing

        earlier = self.f.review(self.x, self.cand, "PASS", findings=[{"obligation": "o1", "units": ["records"]}])
        self.assertFalse(Briefing(self.f.w())._resolved(earlier["id"]))
        self.frame_review("PASS", findings=[{"finding": {"store": "HOME", "digest": "sha256:" + "f" * 64,
                                                         "media_type": "text/markdown"},
                                             "materiality": "ROUTINE", "of": earlier["id"], "status": "RESOLVED"}])
        self.assertTrue(Briefing(self.f.w())._resolved(earlier["id"]))


class ActingAndLineageInAFrameOfXPrime(RebaseInDerivation):
    """F33: in ``D_n[X']``, a frame-X record acts, and X''s lineage is X's (§5.2, §6.4, §7.6)."""

    def test_a_frame_x_record_acts_in_the_frame_of_x_prime(self) -> None:
        rid = self.sc.admit(judgment("REVIEW", {"transformation": self.x}, "PASS", actor=agent("reviewer"),
                                     actor_class="AGENT", frame={"transformation": self.x}))[0]["id"]
        self.sc.admit(self.review())
        s = self.sc.derive().s
        framed = frame_state(s.h, s.n, self.xp, s)
        self.assertIsNotNone(framed)
        self.assertTrue(framed.acts(rid))

    def test_x_prime_s_lineage_is_x_s(self) -> None:
        from ssds.derivation.assessment import Assessments

        rec = self.sc.admit(self.review())[0]
        s = self.sc.derive().s
        framed = frame_state(s.h, s.n, self.xp, s)
        a = Assessments(framed, Support(framed).j)
        lineage = a.lineage(rec["id"])
        self.assertEqual(lineage, "obl", "the producing result's obligation")
        frame_x = self.sc.admit(judgment("REVIEW", {"transformation": self.x}, "PASS", actor=agent("reviewer"),
                                         actor_class="AGENT", frame={"transformation": self.x}))[0]
        s = self.sc.derive().s
        framed = frame_state(s.h, s.n, self.xp, s)
        self.assertTrue(Assessments(framed, Support(framed).j).in_lineage_frame(frame_x["id"]))


class DeeperFileAndDirectory(unittest.TestCase):
    def test_refused_two_levels_up(self) -> None:
        b = Tree({"x": Entry("100644", b"1\n")})
        h = Tree({"x": Entry("100644", b"1\n"), "d/a": Entry("100644", b"file\n")})
        c = Tree({"x": Entry("100644", b"1\n"), "d/a/b/c": Entry("100644", b"dir\n")})
        self.assertIsNone(merge3(b, h, c, M)[0])

    def test_refused_below_the_top(self) -> None:
        b = Tree({"x": Entry("100644", b"1\n")})
        h = Tree({"x": Entry("100644", b"1\n"), "d/a/b": Entry("100644", b"file\n")})
        c = Tree({"x": Entry("100644", b"1\n"), "d/a/b/c": Entry("100644", b"dir\n")})
        self.assertIsNone(merge3(b, h, c, M)[0])


# ---------------------------------------------------------------- L4b's re-check (Codex, gpt-6-astra): R1, R2


class CascadeAtAdmission(RebaseAtAdmission):
    """Re-check R1: X fixed at first (a valid base, a readable candidate), then its own result refused, so the frame
    declaring X' must be dropped by ``cascade`` and no declaration reaches ``History.rebases``."""

    def test_a_rebase_frame_falls_with_its_x(self) -> None:
        from ssds.derivation import derive
        from ssds.ledger.read import read_chain

        report = with_id({**_finding(), "actor": self.f.human(), "frame": self.frame()})
        decision = self.admit_at(self.h, [self.result, report])
        self.assertIn("REF_TRANSFORMATION", dict(decision.refused).get(report["id"], ()))
        s = derive(read_chain(self.f.home.ledger_repository("demo"), "demo"), self.f.trees).s
        self.assertNotIn(report["frame"]["transformation"], s.h.rebases)


class CascadeOnAScenario(StepTwoOnAScenario):
    """Re-checks R1 and R2: ``cascade`` keeps a declaration whose X is fixed and drops an orphan; a repeated identical
    declaration keeps the first position; an unreadable declared rebase fixes nothing."""

    def test_cascade_keeps_a_fixed_declaration_and_drops_an_orphan(self) -> None:
        r = self.review()
        kept, drops = self.adm.cascade([r], self.sc.derive().s.h.chain)
        self.assertEqual((kept, drops), ([r], []))
        self.sc.entries = [e for e in self.sc.entries if not e.get("records")]  # no X submitted any more
        kept, drops = self.adm.cascade([r], self.sc.derive().s.h.chain)
        self.assertEqual(kept, [])
        self.assertIn((r["id"], ("REF_TRANSFORMATION",)), drops)

    def test_a_repeated_valid_declaration_keeps_its_first_position(self) -> None:
        """I5 lets rerun records carry the same frame: the first declaration stands (``History.rebases``)."""

        first = self.review()
        self.assertIsNone(self.code(first))
        self.sc.admit(first)
        at = self.sc.position - 1
        second = self.review("NO_PASS")
        self.assertIsNone(self.code(second))
        self.sc.admit(second)
        historical = self.sc.derive(at).s
        xp = first["frame"]["transformation"]
        self.assertEqual(historical.h.rebased(xp, at), self.x)
        self.assertIsNotNone(transformation_of(historical, xp))

    def test_an_unreadable_declared_rebase_fixes_nothing(self) -> None:
        self.sc.admit(self.review())
        s = self.sc.derive().s
        rec = with_id({**self.review(), "frame": {"transformation": self.frame()["transformation"]}})
        del self.sc.trees[self.spec.commit]
        self.assertNotIn(rec["frame"]["transformation"], self.adm._fixed_transformations(s, [rec]))

    def test_an_orphan_declaration_names_nothing_until_its_x_is_submitted(self) -> None:
        r = self.review()
        xp = r["frame"]["transformation"]
        submission = self.sc.entries[1]
        self.sc.entries = [self.sc.entries[0], self.sc.entries[2]]
        self.sc.admit(r)
        self.assertIsNone(transformation_of(self.sc.derive().s, xp))
        self.sc.entries.append(submission)
        self.assertIsNotNone(transformation_of(self.sc.derive().s, xp))
