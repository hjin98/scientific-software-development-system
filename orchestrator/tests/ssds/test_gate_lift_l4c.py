"""Gate-lift plan L4c: the own-unit move under one structure (plan §4.6, "L4 detailed"; the integration design I2;
SD-165; readings R45).

* I2's predicate: at head ``n`` with ``F = Σ_n ⊕ Δ_Σ(X)``, the head has moved an own unit iff some ``u ∈ Δ_F(X)`` has
  ``rev_F(u, T_n) ≠ rev_F(u, tree(B))``, ``rev_F`` being ``ABSENT`` where ``u``'s terms resolve to nothing.
* Model 2 (the design's §7): its structure cases on the built merge and structure.
* ``role_sat`` reads a before-image against ``T_n`` under ``F`` (the design's confirmed defect, probe p1).
* Coverage by containment: an output entry covers every changed unit its region contains.
* R45: why a frame does not exist (a conflict, a freeze, or another finding).

Expected values come from the design's I2 and the catalogue (§1.2, §1.5, §1.8, §7.2-§7.4, §10.4) as written, never
from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation import Support
from ssds.derivation.frames import Frame, transformation_of
from ssds.derivation.workflow import Workflow

from ._scenario import HUMAN, Scenario, agent, content, judgment, submit
from .test_phase_f_step4d import FILES, THREE

M = ".ssds/manifest.toml"
WITH_P = THREE.replace('kind = "D4"\n    scope = [{ path = "notes.md" }]',
                       'kind = "D4"\n    role = "composite"\n    scope = [{ path = "notes.md" }]') + '''
    [[unit]]
    id = "p"
    subject = false
    part_of = "notes"
    scope = [{ file = "notes.md", heading = ["P"] }]
'''
HEADED = {"arch.md": "a1\n", "impl.md": "i1\n", "notes.md": "# N\nn\n# P\np\n"}
WITH_NEW = THREE + '''
    [[unit]]
    id = "newsub"
    kind = "D3"
    scope = [{ path = "new.md" }]
'''
WIDENED = THREE.replace('scope = [{ path = "impl.md" }]', 'scope = [{ path = "impl.md" }, { path = "impl2.md" }]')
GHOST = THREE + '''
    [[unit]]
    id = "ghost"
    kind = "D4"
    scope = [{ path = "ghost.md" }]
'''


def frame(sc: Scenario, x: str) -> Frame:
    s = sc.derive().s
    return Frame(s.h, s.n, transformation_of(s, x), s.enactment(x))


def head_manifest(sc: Scenario, manifest: str, files: dict[str, str] | None = None) -> None:
    """An admitted head change to the structure (and files): another task's integrated change. An absorbed manifest
    change would be quarantined, never entering Σ (catalogue §18.4)."""

    from ._scenario import integrate

    x2, c2, _ = submit(sc, files or {}, agent("other"), "t-head", manifest=manifest)
    integrate(sc, x2, c2)
    sc.manifest = manifest


class TheOwnUnitPredicate(unittest.TestCase):
    """I2's cases, each on the built merge and structure (the design's model 2)."""

    def test_an_unrelated_change_is_no_move(self) -> None:
        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"impl.md": "i2\n"}, agent("maker"), "t")
        sc.absorb({"notes.md": "n2\n"})
        self.assertEqual(frame(sc, x).own_unit_moved, frozenset())

    def test_a_head_change_to_an_own_unit_is_a_move(self) -> None:
        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"impl.md": "i\nj\n"}, agent("maker"), "t")
        sc.absorb({"impl.md": "i\nj\nk\n"})
        self.assertIn("impl", frame(sc, x).own_unit_moved)

    def test_an_identical_change_is_a_move(self) -> None:
        """I2; catalogue §10.4, S-13: the built ``STALE_RETAINED`` alone would leave X pending."""

        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"impl.md": "i2\n"}, agent("maker"), "t")
        sc.absorb({"impl.md": "i2\n"})
        f = frame(sc, x)
        self.assertIsNotNone(f.merged, "an identical change merges cleanly")
        self.assertIn("impl", f.own_unit_moved)

    def test_a_move_before_the_result_is_admitted_is_caught_at_it(self) -> None:
        """I2: the head is compared with tree(B), not with the previous head."""

        sc = Scenario(THREE, dict(FILES))
        base = sc.head
        sc.absorb({"impl.md": "i2\n"})
        x, _, _ = submit(sc, {"impl.md": "i2\n"}, agent("maker"), "t", base=base)
        self.assertIn("impl", frame(sc, x).own_unit_moved)

    def test_a_byte_preserving_refinement_is_no_move(self) -> None:
        """I2 (R6, §19.3): new parts inside a subject the candidate changed change no revision under F."""

        sc = Scenario(THREE, dict(HEADED))
        x, _, _ = submit(sc, {"notes.md": "# N\nn2\n# P\np\n"}, agent("maker"), "t")
        head_manifest(sc, WITH_P)
        self.assertEqual(frame(sc, x).own_unit_moved, frozenset())

    def test_a_new_unit_the_head_declares_over_a_created_file_is_no_move(self) -> None:
        """I2: ABSENT in both tree(B) and T_n."""

        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"new.md": "n\n"}, agent("maker"), "t")
        head_manifest(sc, WITH_NEW)
        f = frame(sc, x)
        self.assertIn("newsub", f.own_units, "the unit's bytes are X's")
        self.assertNotIn("newsub", f.own_unit_moved)

    def test_a_head_region_change_to_an_own_unit_moves_it_iff_its_bytes_differ(self) -> None:
        """I2: under F the regions are the head's; a move iff the bytes they read differ between tree(B) and T_n."""

        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"impl.md": "i2\n"}, agent("maker"), "t")
        head_manifest(sc, WIDENED, {"impl2.md": "more\n"})
        self.assertIn("impl", frame(sc, x).own_unit_moved, "the widened region reads bytes tree(B) lacks")

    def test_the_predicate_reads_the_head_under_the_frame_s_structure(self) -> None:
        """I2's "one structure": X widens ``impl`` over a file it leaves alone, and the head changes only that file.
        Under ``Σ_n`` ``impl`` reads nothing the head changed; under F it does, so it is a move."""

        sc = Scenario(THREE, {**FILES, "impl2.md": "z\n"})
        x, _, _ = submit(sc, {"impl.md": "i2\n"}, agent("maker"), "t", manifest=WIDENED)
        sc.absorb({"impl2.md": "z2\n"})
        f = frame(sc, x)
        self.assertIn("impl", f.own_unit_moved)
        quiet = Scenario(THREE, {**FILES, "impl2.md": "z\n"})
        y, _, _ = submit(quiet, {"impl.md": "i2\n"}, agent("maker"), "t", manifest=WIDENED)
        quiet.absorb({"notes.md": "n2\n"})
        self.assertEqual(frame(quiet, y).own_unit_moved, frozenset(), "an unrelated change: no move under F")

    def test_the_manifest_is_an_own_unit(self) -> None:
        """Catalogue §1.8, §1.2: a head change to the manifest's bytes while X changes them is a move."""

        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"new.md": "n\n"}, agent("maker"), "t", manifest=WITH_NEW)
        head_manifest(sc, THREE + '''
    [[unit]]
    id = "other"
    kind = "D4"
    scope = [{ path = "other.md" }]
''', {"other.md": "o\n"})
        f = frame(sc, x)
        self.assertIn("ssds.manifest", f.own_units)
        self.assertIn("ssds.manifest", f.own_unit_moved)

    def test_a_unit_the_candidate_deletes_and_the_head_changes_has_no_frame(self) -> None:
        """I2: a delete-versus-modify is §7.2's conflict, I1's end 3a (R45)."""

        sc = Scenario(THREE, dict(FILES))
        x, cand, _ = submit(sc, {"arch.md": "a2\n"}, agent("maker"), "t")
        sc.trees[cand] = sc.trees[cand].replace({"notes.md": None})  # the candidate also deletes notes.md
        sc.absorb({"notes.md": "n2\n"})
        self.assertEqual(frame(sc, x).no_frame, "conflict")


class WhyThereIsNoFrame(unittest.TestCase):
    """R45: a conflict has no structural findings; any finding other than a freeze is ill-formed."""

    def test_an_ungoverned_conflict_is_a_conflict(self) -> None:
        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"loose.txt": "mine\n"}, agent("maker"), "t")
        sc.absorb({"loose.txt": "theirs\n"})
        f = frame(sc, x)
        self.assertEqual((f.merged, f.no_frame), (None, "conflict"))

    def test_an_ill_formed_structure_is_ill_formed(self) -> None:
        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {}, agent("maker"), "t", manifest=GHOST)  # a term naming a file that does not exist
        self.assertEqual(frame(sc, x).no_frame, "ill-formed")

    def test_a_freeze_alone_is_the_freeze_wait(self) -> None:
        """R45, SD-165: a frame absent for challenge freezes alone waits on the challenge."""

        from ._scenario import challenge
        from .test_phase_f_step4c import NESTED, NESTED_FILES, frame_for

        sc = Scenario(NESTED, NESTED_FILES)
        sc.admit(challenge(sc.triple("s1")))
        rescoped = NESTED.replace('scope = [{ prefix = "pkg/" }]', 'scope = [{ prefix = "pkg/" }, { path = "theory.md" }]')
        f = frame_for(sc, rescoped, NESTED_FILES)
        self.assertEqual(f.no_frame, "freeze")

    def test_a_frame_that_exists_has_no_reason(self) -> None:
        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"impl.md": "i2\n"}, agent("maker"), "t")
        self.assertIsNone(frame(sc, x).no_frame)


class BeforeImageUnderTheFramesStructure(unittest.TestCase):
    """The design's confirmed defect (check N1, probe p1): with no head move, a before-image entry for a unit X widens
    held F in the frame, because ``role_sat`` read ``T_n`` under ``Σ_n`` while the roles read ``tree(B)`` under F."""

    def test_a_widened_unit_s_before_image_holds_in_its_frame(self) -> None:
        from ssds.derivation import frame_state

        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"impl2.md": "added\n"}, agent("maker"), "t", manifest=WIDENED)
        f = frame(sc, x)
        before = f.base_view.rev("impl")
        self.assertEqual(f.role("impl", before), "before-image")
        rec = judgment("REVIEW", {"transformation": x}, "PASS", actor=HUMAN, basis=[content("impl", before)],
                       frame={"transformation": x})
        sc.admit(rec)
        s = sc.derive().s
        support = Support(frame_state(s.h, s.n, x, s))
        self.assertEqual(support.stale_entries(rec, support.frame_of(rec["id"])), [])


class CoverageByContainment(unittest.TestCase):
    """I2: an output entry on a unit covers every changed unit its region contains, at its recorded revision."""

    def test_a_composite_s_entry_covers_its_changed_part(self) -> None:
        sc = Scenario(WITH_P, dict(HEADED))
        x, cand, _ = submit(sc, {"notes.md": "# N\nn\n# P\np2\n"}, agent("maker"), "t")
        f = frame(sc, x)
        self.assertEqual({"notes", "p"} & set(f.changed), {"notes", "p"})
        rec = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("checker"), actor_class="AGENT",
                       basis=[content("notes", f.candidate_rev("notes"))], frame={"transformation": x})
        sc.admit(rec)
        self.assertTrue(Workflow(sc.derive()).covers_outputs(rec["id"], x))

    def test_an_entry_at_another_revision_covers_nothing(self) -> None:
        sc = Scenario(WITH_P, dict(HEADED))
        x, cand, _ = submit(sc, {"notes.md": "# N\nn\n# P\np2\n"}, agent("maker"), "t")
        f = frame(sc, x)
        rec = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("checker"), actor_class="AGENT",
                       basis=[content("notes", f.base_view.rev("notes"))], frame={"transformation": x})
        sc.admit(rec)
        self.assertFalse(Workflow(sc.derive()).covers_outputs(rec["id"], x))

    def test_an_entry_on_one_unit_does_not_cover_an_unrelated_one(self) -> None:
        """Containment is by region (I2), never "any entry at its revision" (the L4c-L4d check's over-cover
        survivor): with independent impl and notes changed, an entry on impl leaves notes uncovered."""

        sc = Scenario(THREE, dict(FILES))
        x, _, _ = submit(sc, {"impl.md": "i2\n", "notes.md": "n2\n"}, agent("maker"), "t")
        f = frame(sc, x)
        self.assertLessEqual({"impl", "notes"}, set(f.changed))
        rec = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("checker"), actor_class="AGENT",
                       basis=[content("impl", f.candidate_rev("impl"))], frame={"transformation": x})
        sc.admit(rec)
        self.assertFalse(Workflow(sc.derive()).covers_outputs(rec["id"], x))


class AbsentRevision(unittest.TestCase):
    """I2: ``rev_F`` is ``ABSENT`` (``None``) where a unit's terms resolve to nothing, the sentinel the predicate
    compares (the L4c-L4d check's ``c_absent`` survivor), and a revision where they resolve."""

    def test_the_absent_sentinel(self) -> None:
        sc = Scenario(GHOST, dict(FILES))  # ghost.md does not exist
        s = sc.derive().s
        self.assertIsNone(Frame.rev_f(s.view, "ghost"))
        self.assertIsNone(Frame.rev_f(s.view, "no-such-unit"))
        self.assertEqual(Frame.rev_f(s.view, "impl"), s.view.rev("impl"))

    def test_a_unit_created_by_the_candidate_is_absent_before(self) -> None:
        sc = Scenario(GHOST, dict(FILES))
        x, _, _ = submit(sc, {"ghost.md": "g\n"}, agent("maker"), "t")
        f = frame(sc, x)
        self.assertIsNone(Frame.rev_f(f.base_view, "ghost"))
        self.assertIsNotNone(Frame.rev_f(f.candidate_view, "ghost"))
        self.assertIn("ghost", f.own_units, "ABSENT to present is a change of rev_F")


if __name__ == "__main__":
    unittest.main()
