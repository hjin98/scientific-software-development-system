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
