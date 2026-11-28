"""SD-268 (a): a transformation review's judged content compared by content and containment under one structure.

Stakeholder record item 145, SD-268 option (D), after SC-F-REBASE-REVIEW-1 and its check (UPHELD NARROWER, variants
V1-V4). Oracles: Manual §1.5 (the Git tree entry is "the one representation ... for every comparison of owned
content"), §5.10 (b) (a judgment supports an integration only where the content the integrated state gives the same
work in the same scope equals ``W``), R14 ("never the name under which it was judged"), register RR-2, the
integration design I2 ("One structure, the frame's"; a byte-preserving refinement and a new unit the head declares
are no move; "a re-review can answer"), and SD-268 (c) (coverage "in the state the review is admitted in").

On ``ssds-rules/4`` a head structural change that relabels ``X``'s work without moving its bytes leaves the old
review supporting ``X`` (or a renewed review admissible and supporting), so ``X`` integrates: a split adding a part
(V1), a term-only rescope (V2), a new unit declared over bytes ``X`` created (V3), and a rename (V4, the label-only
member). The guard: a head change moving ``X``'s bytes into a unit of another kind (and so domain) is a support
failure, never carrying the old review across, whether the new owner's terms resolve in ``tree(C)`` (a file term)
or only in the integrated state (an anchor the head adds: check B1 of ``d60c87da``), over every byte of ``W`` (the
reach taken, check N1), and for content the work deleted, read in ``tree(B)`` (check N2). ``ssds-rules/1`` to ``/3`` are frozen (7a-R1, SD-229; precedent
F-REVAL-1 and SD-259): there the same split leaves ``X`` unsupported, pinned as built.

SD-268 (b)'s I1 end 9, "judged content moved", is built on ``/4`` and tested in ``test_phase_g_judged_content_moved``:
a candidate whose support check fails is ended in derivation, so an integrating request racing the end is refused
``OBLIGATION_PREDICATE_UNMET`` (I6 (3)) beside the merit code ``STALE_RETAINED`` here.
"""

from contextlib import contextmanager
from unittest import TestCase

from ._fixtures import commit, git, record
from ._scenario import attested, content
from .test_gate_lift_l8i_integration import SignedCarrier, author_block
from .test_phase_g_7a_schema import LEGACY, NATIVE
from .test_phase_g_7bi_conditions import Premises

#: The work scope also names the units the head declares, so the head's new unit stays inside ``X``'s write scope
#: (I1 end 5 is out of scope for these members).
SCOPE = '["ssds.manifest","s1","design","p","pa","nu","u2","k2","q","h","g","h1","h2"]'
U = '    scope = [{ file = "pkg/sub/u.py" }]\n'
SPLIT = (U, U + '    [[unit]]\n    id = "pa"\n    part_of = "s1"\n    subject = false\n    scope = [{ file = "pkg/a.py" }]\n')
RESCOPE = ('scope = [{ prefix = "pkg/" }]', 'scope = [{ prefix = "pkg/" }, { file = "pkg/a.py" }]')
NEW_UNIT = (U, U + '    [[unit]]\n    id = "nu"\n    part_of = "s1"\n    subject = false\n    scope = [{ prefix = "pkg/new/" }]\n')
RENAME = ('    id = "u"\n    part_of = "p"\n', '    id = "u2"\n    part_of = "p"\n    renamed_from = ["u"]\n')


def carve(kind):
    """A nested subject of ``kind`` carved over ``pkg/a.py``, the bytes ``X`` writes inside ``s1`` (kind D3)."""

    return (U, U + f'    [[unit]]\n    id = "k2"\n    part_of = "s1"\n    subject = true\n    kind = "{kind}"\n'
               '    scope = [{ file = "pkg/a.py" }]\n')


@contextmanager
def signed(source, followups=Premises.FOLLOWUPS, units="", files=None, modes=None):
    class Signed(Premises):
        FOLLOWUPS = followups
        AUTHOR_SCOPE = SCOPE
        BLOCK = author_block("work", scope=SCOPE)
        INITIAL = Premises.INITIAL + units
        EXTRA_FILES = {**Premises.EXTRA_FILES, **(files or {})}
        MODES = {**Premises.MODES, "s1": source, **(modes or {})}

        def candidate(self, files):
            """A candidate commit; a path mapped to ``None`` is deleted (the work deleting a unit's bytes)."""

            if all(text is not None for text in files.values()):
                return super().candidate(files)
            self.branches += 1
            git(self.product, "checkout", "-q", "-b", f"work-{self.branches}")
            for path, text in files.items():
                if text is None:
                    (self.product / path).unlink()
                else:
                    (self.product / path).parent.mkdir(parents=True, exist_ok=True)
                    (self.product / path).write_text(text)
            cand = commit(self.product, f"candidate {self.branches}")
            git(self.product, "checkout", "-q", "-")
            return cand
    f = Signed("runTest")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


class Members:
    """The shared history steps and readings of the ``/4`` members."""

    def carrier(self, f, files, cutover=True):
        """``X`` writes ``files`` in ``s1``; it is accepted and reviewed in its frame (a cutover of ``s1`` from LEGACY,
        the challenge's history, or an ordinary change of a NATIVE ``s1``)."""

        if cutover:
            f.proposal(); f.prepare(files=files); f.cutover(); f.equivalence()
        else:
            f.prepare(files=files)
        f.acceptance("s1", frame=f.frame()); f.review()

    def head_change(self, f, change):
        """An ordinary admitted change of the manifest moves the head under ``X``, which stays pending."""

        saved = f.saved_carrier()
        f.prepare_change("concurrent", *change); f.review(); f.publish_change(); f.restore_carrier(saved)

    def renewed_review(self, f):
        d, frame = f.derive(), f.frame()
        basis = [content(f.item, d.s.view.rev(f.item))] + [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        v = record("REVIEW", target={"transformation": f.x}, outcome="PASS", actor=f.human(),
                   frame={"transformation": f.x}, basis=basis)
        got = f.by_human(*attested(v))
        self.assertIn(v["id"], got.admitted, ("SD-268 (c): coverage is read in the state the review is admitted in",
                                              dict(got.refused).get(v["id"]), got.reasons))

    def relabelled(self, f):
        """``W`` of ``id(X)`` and ``W`` over ``M_n(X)`` differ as labels: the member discriminates the repair."""

        d = f.derive()
        fixed, now = d.j._transformation_work(f.x, None)[0], d.j._transformation_work(f.x, d.s.n)[0]
        self.assertNotEqual(fixed, now)
        self.assertEqual(f.frame().own_unit_moved, frozenset(), "I2: no own unit moved")
        return d

    def supported(self, f):
        d = f.derive()
        reviews = [r for r in d.s.of_kind("REVIEW") if d.s.record(r)["target"] == {"transformation": f.x}]
        return [d.j.supports_integration(r, d.s.n) for r in reviews]

    def integrates(self, f):
        self.assertEqual(f.due().unmet, (), "the Dispatcher's integration_due reads the same support check")
        got = f.composed().admit(f.integrating_request())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        integrated, d = f.last().entry["admission"]["integrates"], f.derive()
        self.assertEqual(d.s.h.rebased(integrated, d.s.n) or integrated, f.x, "X, or its rebase X' at the head (I5)")
        self.assertIsNone(f.w().items.of(f.o.id).pending)



class OneStructure(Members, TestCase):
    """``ssds-rules/4``: the repaired support check and coverage, at Admission and the Dispatcher's gate."""

    def test_v1_split_adding_a_part_keeps_the_review(self):
        with signed(LEGACY) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"})
            self.head_change(f, SPLIT)
            self.relabelled(f)
            self.assertTrue(all(self.supported(f)), "I2 bullet 1: a byte-preserving refinement changes no judged content")
            self.integrates(f)

    def test_v2_term_only_rescope_integrates_after_a_renewed_review(self):
        with signed(LEGACY) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"})
            self.head_change(f, RESCOPE)
            self.relabelled(f)
            self.assertTrue(all(self.supported(f)))
            self.assertIn("review", f.due().unmet, "the old review's s1 entry is stale; REVALIDATE routes it (I4)")
            f.proposal(); f.equivalence(); f.acceptance("s1", frame=f.frame())
            self.renewed_review(f)
            self.integrates(f)

    def test_v3_new_unit_over_bytes_x_created(self):
        with signed(LEGACY) as f:
            self.carrier(f, {"pkg/new/n.py": "n = 1\n"})
            self.head_change(f, NEW_UNIT)
            self.relabelled(f)
            self.assertTrue(all(self.supported(f)), "I2 bullet 2: a new unit the head declares is no move")
            self.integrates(f)

    def test_v4_rename_is_label_only(self):
        with signed(LEGACY) as f:
            self.carrier(f, {"pkg/sub/u.py": "u = 2\n"})
            self.head_change(f, RENAME)
            self.relabelled(f)
            self.assertTrue(all(self.supported(f)), "R14: what is compared is never the name under which it was judged")
            self.assertIn("review", f.due().unmet, "the old review names u, which the head renamed")
            self.renewed_review(f)
            self.integrates(f)

    def test_guard_bytes_moved_into_a_unit_of_another_kind_are_changed(self):
        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            self.head_change(f, carve("EVIDENCE_RECORD"))
            self.relabelled(f)
            self.assertFalse(any(self.supported(f)), "SD-268 (a) guard: never carrying the old review across")
            self.assertIn("review", f.due().unmet, "the Dispatcher does not submit")
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET", "STALE_RETAINED")),
                             got)  # X ended at I1 end 9 (SD-268 (b)), so step 7's pending check refuses too

    def test_content_moved_is_a_support_failure(self):
        """The integrated state gives the work other bytes (the head edits ``pkg/sub/u.py`` inside ``s1``, a unit of
        ``Δ_F(X)``): no review supports ``X``. Here I1's end 3 also ends ``X`` (I2's own-unit move)."""

        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            saved = f.saved_carrier()
            f.prepare_candidate("concurrent", {"pkg/sub/u.py": "u = 9\n"})
            f.acceptance("s1", frame=f.frame()); f.review(); f.publish_change(); f.restore_carrier(saved)
            self.assertIn("s1", f.frame().own_unit_moved)
            self.assertFalse(any(self.supported(f)), "Manual §5.10 (b): the content differs from W")

    def test_semantic_declaration_moved_is_a_support_failure(self):
        """Content check 1 alone: the head adds a semantic declaration on ``s1`` (its revision hashes its content and
        its semantic declarations, Manual §1.5), moving no byte of ``W``; no review supports ``X``. Here I1's end 3 also
        ends ``X`` (an own-unit move under I2's ``rev_F``)."""

        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            saved = f.saved_carrier()
            before, after = RESCOPE[0], RESCOPE[0] + '\n    [unit.semantic]\n    defines = ["s1.thing"]'
            f.prepare_change("concurrent", before, after)
            f.acceptance("s1", frame=f.frame()); f.review(); f.publish_change(); f.restore_carrier(saved)
            self.assertIn("s1", f.frame().own_unit_moved)
            self.assertFalse(any(self.supported(f)), "Manual §5.10 (b): what the integrated state gives differs")

    def test_guard_control_same_kind_carve_keeps_the_review(self):
        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            self.head_change(f, carve("D3"))
            self.relabelled(f)
            self.assertTrue(all(self.supported(f)))
            self.integrates(f)


#: The checker's probe P1 (check of d60c87da, B1): ``pkg/a.py`` made multi-line by an earlier change, ``X`` edits its
#: middle line, and the head wraps the file in anchor lines and declares an anchor-scoped unit over it. The anchors
#: are normalized out of every revision (Manual §1.5), so no revision moves; the new owner's term resolves only where
#: the anchors are, in ``T_n`` and so in ``M_n(X)``, never in ``tree(C)``.
PRE = "x = 0\n\n\n\na = 1\n\n\n\ny = 0\n"
MINE = "x = 0\n\n\n\na = 2\n\n\n\ny = 0\n"
ANCHORED = "# ssds:begin k2\nx = 0\n\n\n\na = 1\n\n\n\ny = 0\n# ssds:end k2\n"


def nested(kind, term):
    return (U, U + f'    [[unit]]\n    id = "k2"\n    part_of = "s1"\n    subject = true\n    kind = "{kind}"\n'
                   f'    scope = [{term}]\n')


class IntegratedStateAndDeletion(Members, TestCase):
    """The guard read in the state being integrated (check B1), its reach (N1), and content the work deleted (N2)."""

    def anchored(self, kind):
        with signed(NATIVE, ("concurrent", "cut", "pre")) as f:
            f.prepare_candidate("pre", {"pkg/a.py": PRE}); f.acceptance("s1", frame=f.frame()); f.review()
            f.publish_change()
            self.carrier(f, {"pkg/a.py": MINE}, cutover=False)
            saved = f.saved_carrier()
            manifest = (f.product / ".ssds/manifest.toml").read_text()
            before, after = nested(kind, '{ file = "pkg/a.py", anchor = "k2" }')
            f.prepare_candidate("concurrent", {".ssds/manifest.toml": manifest.replace(before, after),
                                               "pkg/a.py": ANCHORED})
            f.review(); f.publish_change(); f.restore_carrier(saved)
            frame = f.frame()
            self.assertEqual(frame.own_unit_moved, frozenset(), "the anchors move no revision (§1.5)")
            line = frame.view.tree["pkg/a.py"].data.index(b"a = 2")
            owner = frame.view.owner_of_line("pkg/a.py", line)
            self.assertEqual((owner, frame.structure.kind(owner)), ("k2", kind), "X's line, in M_n(X), is k2's")
            d = f.derive()
            self.assertEqual(d.j._transformation_work(f.x, None)[0], d.j._transformation_work(f.x, d.s.n)[0],
                             "the labels alone cannot see it")
            yield f

    def test_guard_reads_the_integrated_state_anchor_carve_of_another_kind(self):
        for f in self.anchored("EVIDENCE_RECORD"):
            self.assertFalse(any(self.supported(f)), "SD-268 (a): X's bytes are an EVIDENCE_RECORD unit's there")
            self.assertIn("review", f.due().unmet)
            got = f.composed().admit(f.integrating_request())
            self.assertEqual((got.decision, got.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET", "STALE_RETAINED")),
                             got)  # X ended at I1 end 9 (SD-268 (b))

    def test_guard_anchor_control_same_kind_integrates(self):
        for f in self.anchored("D3"):
            self.assertTrue(all(self.supported(f)))
            self.integrates(f)

    def test_guard_reach_covers_composite_bytes_x_did_not_write(self):
        """Check N1, the reading taken (for the owner to confirm): the guard reads every byte of ``W``, so a carve of
        another kind over a file of composite ``s1`` that ``X`` never touched is a support failure too."""

        with signed(NATIVE, ("concurrent", "cut", "pre")) as f:
            f.prepare_candidate("pre", {"pkg/b.py": "b = 1\n"}); f.acceptance("s1", frame=f.frame()); f.review()
            f.publish_change()
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            self.head_change(f, nested("EVIDENCE_RECORD", '{ file = "pkg/b.py" }'))
            self.assertFalse(any(self.supported(f)))

    def deleting(self, kind):
        """An earlier change declares a composite part ``q`` of ``s1`` (``pkg/q/``) holding one file. ``X`` deletes
        that file, leaving ``q`` with no region in ``tree(C)``, and does not touch the manifest (a manifest change on
        both sides is an own-unit move, I2). The head then carves the deleted bytes into a nested subject ``k2`` of
        ``kind``."""

        with signed(NATIVE, ("concurrent", "cut", "pre")) as f:
            manifest = (f.product / ".ssds/manifest.toml").read_text()
            q = '    [[unit]]\n    id = "q"\n    part_of = "s1"\n    role = "composite"\n    subject = false\n' \
                '    scope = [{ prefix = "pkg/q/" }]\n'
            f.prepare_candidate("pre", {".ssds/manifest.toml": manifest.replace(U, U + q), "pkg/q/w.py": "w = 1\n"})
            f.acceptance("s1", frame=f.frame()); f.review(); f.publish_change()
            self.carrier(f, {"pkg/q/w.py": None}, cutover=False)
            d = f.derive()
            self.assertIn("q", {unit for unit, _ in d.j._transformation_work(f.x, None)[0]})
            self.assertFalse(f.frame().candidate_view.regions.get("q"), "q has no region in tree(C)")
            first = '    [[unit]]\n    id = "s1"\n'
            self.head_change(f, (first, f'    [[unit]]\n    id = "k2"\n    part_of = "q"\n    subject = true\n'
                                        f'    kind = "{kind}"\n    scope = [{{ file = "pkg/q/w.py" }}]\n' + first))
            frame = f.frame()
            self.assertTrue(frame.exists, frame.structural.findings)
            self.assertEqual(frame.own_unit_moved, frozenset())
            yield f

    def test_deleted_bytes_moved_into_a_unit_of_another_kind_are_changed(self):
        """Check N2: content the work deleted is read where its bytes are, ``tree(B)``, under both structures."""

        for f in self.deleting("EVIDENCE_RECORD"):
            self.assertFalse(any(self.supported(f)))

    def test_deleted_bytes_carved_into_a_unit_of_the_same_kind_keep_the_review(self):
        """The control: the deleted bytes' new owner ``k2`` is a new label of the same kind, and labels are not what
        was judged (R14), so the review still supports ``X``."""

        for f in self.deleting("D3"):
            self.assertTrue(all(self.supported(f)))


#: Check B3 of ``08f9ab98``: a NATIVE D3 subject ``h`` scoped to two heading sections of one file, which ``X`` edits.
#: The head adds (or removes) a section ``W`` of another unit ``g`` between them, bytes outside ``W(X)``: the judged
#: region is one span in one tree and two in the other, while every judged byte, revision and owner kind is equal.
H = ('''    [[unit]]
    id = "h"
    kind = "D3"
    scope = [{ file = "docs/h.md", heading = ["H1"] }, { file = "docs/h.md", heading = ["H2"] }]
''')
G = H.replace('id = "h"', 'id = "g"').replace(
    'scope = [{ file = "docs/h.md", heading = ["H1"] }, { file = "docs/h.md", heading = ["H2"] }]',
    'scope = [{ file = "docs/h.md", heading = ["W"] }]')
SECTIONS = "# H1\n\none\n\nbuf\n# H2\n\nbuf\n\ntwo\n\ntail\n"
SECTIONS_MINE = "# H1\n\nmine one\n\nbuf\n# H2\n\nbuf\n\nmine two\n\ntail\n"
WITH_W = "# H1\n\none\n\nbuf\n# W\n\nother\n# H2\n\nbuf\n\ntwo\n\ntail\n"
WITH_W_MINE = "# H1\n\nmine one\n\nbuf\n# W\n\nother\n# H2\n\nbuf\n\nmine two\n\ntail\n"


class SpanCoalescing(Members, TestCase):
    """Check B3: the guard does not depend on how a judged region's spans coalesce in each tree."""

    def sections(self, units, base, mine, head_units, head_text):
        modes = {"h": NATIVE, **({"g": NATIVE} if 'id = "g"' in units else {})}
        with signed(NATIVE, units=units, files={"docs/h.md": base}, modes=modes) as f:
            f.prepare(files={"docs/h.md": mine}); f.acceptance("h", frame=f.frame()); f.review()
            saved = f.saved_carrier()
            manifest = (f.product / ".ssds/manifest.toml").read_text()
            self.assertIn(units, manifest)
            f.prepare_candidate("concurrent", {".ssds/manifest.toml": manifest.replace(units, head_units),
                                               "docs/h.md": head_text})
            f.review(); f.publish_change(); f.restore_carrier(saved)
            frame, d = f.frame(), f.derive()
            self.assertEqual(frame.own_unit_moved, frozenset())
            self.assertEqual(d.j._transformation_work(f.x, None)[0], d.j._transformation_work(f.x, d.s.n)[0])
            self.assertEqual(frame.candidate_view.rev("h"), frame.view.rev("h"))
            self.assertNotEqual(len(frame.candidate_view.region_union(("h",))), len(frame.view.region_union(("h",))),
                                "the member discriminates: the judged region coalesces differently in each tree")
            yield f

    def test_head_inserts_a_section_between_two_judged_sections(self):
        for f in self.sections(H, SECTIONS, SECTIONS_MINE, H + G, WITH_W):
            self.assertTrue(all(self.supported(f)), "SD-268 (a): no judged byte, revision or owner kind moved")
            self.integrates(f)

    def test_head_removes_a_section_between_two_judged_sections(self):
        for f in self.sections(H + G, WITH_W, WITH_W_MINE, H, SECTIONS):
            self.assertTrue(all(self.supported(f)))
            self.integrates(f)


#: Check B4 of ``028ac28a``: the head moves a judged section after another (a clean merge, since ``X`` edits only
#: the other). Each term's content, and so every revision, is unchanged (Manual §1.5: ``cid`` is per term, in term
#: order); only where the judged bytes sit in the file differs.
MINE_H2 = "# H1\n\none\n\nbuf\n# H2\n\nbuf\n\nmine two\n\ntail\n"
REORDERED = "# H2\n\nbuf\n\ntwo\n\ntail\n# H1\n\none\n\nbuf\n"
H1U = '''    [[unit]]
    id = "h1"
    kind = "D3"
    scope = [{ file = "docs/h.md", heading = ["H1"] }]
'''
H2U = H1U.replace('id = "h1"', 'id = "h2"').replace('heading = ["H1"]', 'heading = ["H2"]')


class Reorder(Members, TestCase):
    """Check B4: the guard does not depend on where judged bytes sit in the file."""

    def reordered(self, units, modes, own, accept):
        with signed(NATIVE, units=units, files={"docs/h.md": SECTIONS}, modes=modes) as f:
            manifest = (f.product / ".ssds/manifest.toml").read_text()
            f.prepare(files={"docs/h.md": MINE_H2, **own(manifest)})
            for subject in accept:
                f.acceptance(subject, frame=f.frame())
            f.review()
            saved = f.saved_carrier()
            f.prepare_candidate("concurrent", {"docs/h.md": REORDERED}); f.review(); f.publish_change()
            f.restore_carrier(saved)
            frame, d = f.frame(), f.derive()
            self.assertEqual(frame.own_unit_moved, frozenset())
            self.assertEqual(d.j._transformation_work(f.x, None)[0], d.j._transformation_work(f.x, d.s.n)[0])
            self.assertTrue(frame.view.tree["docs/h.md"].data.startswith(b"# H2"), "the merge reorders the sections")
            yield f, d

    def test_head_reorders_two_judged_sections_of_one_unit(self):
        for f, _ in self.reordered(H, {"h": NATIVE}, lambda manifest: {}, ("h",)):
            self.assertTrue(all(self.supported(f)), "SD-268 (a): no judged byte, revision or owner kind moved")
            self.integrates(f)

    def test_head_reorders_sections_of_two_judged_units(self):
        """Both ``h1`` and ``h2`` are in ``W``: ``X`` edits ``h2``'s section and adds a semantic declaration to ``h1``
        (no line of the moved section changes, so the merge is clean)."""

        def own(manifest):
            self.assertIn(H1U, manifest)
            declared = H1U + '    [unit.semantic]\n    defines = ["h1.thing"]\n'
            return {".ssds/manifest.toml": manifest.replace(H1U, declared)}

        for f, d in self.reordered(H1U + H2U, {"h1": NATIVE, "h2": NATIVE}, own, ("h1", "h2")):
            self.assertLessEqual({"h1", "h2"}, {unit for unit, _ in d.j._transformation_work(f.x, None)[0]})
            self.assertTrue(all(self.supported(f)))
            self.integrates(f)


class FrozenSystems(TestCase):
    """``ssds-rules/1`` to ``/3`` are frozen (7a-R1, SD-229; SD-268 decides ``/4``): the same split leaves ``X``
    unsupported there, as built (SC-F-REBASE-REVIEW-1's strand, unchanged on those systems and not accepted by
    any decision); ``/4`` on the same fixture is the paired control."""

    def split(self, system):
        class Pin(SignedCarrier):
            SYSTEM = system
            FOLLOWUPS = ("concurrent",)
        f = Pin("runTest")
        self.addCleanup(f.doCleanups)
        f.setUp()
        f.prepare_candidate("item", {"pkg/a.py": "a = 2\n"}); f.acceptance("s1", frame=f.frame()); f.review()
        saved = (f.item, f.o, f.task, f.result, f.x, f.cand)
        f.prepare_change("concurrent", *SPLIT); f.review(); f.publish_change()
        f.item, f.o, f.task, f.result, f.x, f.cand = saved
        d = f.derive()
        support = [d.j.supports_integration(r, d.s.n) for r in d.s.of_kind("REVIEW")
                   if d.s.record(r)["target"] == {"transformation": f.x}]
        return support, f.due().unmet, f.composed().admit(f.integrating_request())

    def test_frozen_systems_keep_the_label_comparison(self):
        for system in ("ssds-rules/1", "ssds-rules/2", "ssds-rules/3"):
            with self.subTest(system=system):
                support, unmet, got = self.split(system)
                self.assertEqual(support, [False], "frozen: (unit, rev) labels under two structures")
                self.assertIn("review", unmet)
                self.assertEqual((got.decision, got.reasons), ("REJECT", ("STALE_RETAINED",)), got)

    def test_cutover_ruleset_control(self):
        support, unmet, got = self.split("ssds-rules/4")
        self.assertEqual(support, [True])
        self.assertEqual(unmet, ())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
