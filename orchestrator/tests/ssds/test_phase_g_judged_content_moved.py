"""SD-268 (b), SD-274: I1's end 9, "judged content moved", on ``ssds-rules/4``.

Oracles: the integration design revision 17, I1 end 9 ("at some admitted head ``k`` from ``x``'s admission on,
``D_k[X]`` exists and the support check fails there ... A latch, as end 3") and its build owed; I6's bound list on
``/4`` (a wait on a review is bounded by its ``REVALIDATE`` or ``REVIEW(X)`` while the support check holds, and by end
9 once it does not); Manual §5.10 (b) ("the judgment does not support that integration, and the item takes a new
iteration") and §8.3 step 7; catalogue §10.4 (``REVIEW(X)`` derived "only while what it judged can still be
current"). Stakeholder record item 145, SD-268 (b); SD-274 (option A): the guard reads every byte of ``W``, a shared
composite section ``X`` never wrote included, and end 9 is built under that reach, with the P2a reach test.

The support check is SD-268 (a)'s ``Judgments.same_work_content`` (its own module,
``test_phase_g_judged_content_one_structure``); here its failure ends ``X`` in derivation, cold and warm, with no
integration attempted, and an integrating request racing the end is refused ``OBLIGATION_PREDICATE_UNMET`` (I6 (3)).
``ssds-rules/1`` to ``/3`` are frozen (7a-R1, SD-229): no end 9, so the design's §10 residual stands there.

Not covered here: a ``CONTRACT`` candidate's end 9 (``ContractCandidate`` inherits ``PendingReading._end_at``; the
design's proposal, for the owner to confirm) and the retained same-prose enactment member (the challenge check's F5).
"""

from unittest import TestCase

from ssds.derivation import Workflow, derive
from ssds.ledger.read import read_chain
from .test_gate_lift_l8i_integration import SignedCarrier, author_block
from .test_phase_g_7a_schema import LEGACY, NATIVE
from . import test_phase_g_judged_content_one_structure as one  # its TestCase classes stay out of this namespace
from .test_phase_g_judged_content_one_structure import (
    ANCHORED, G, H, MINE, MINE_H2, PRE, REORDERED, SCOPE, SECTIONS, SECTIONS_MINE, SPLIT, WITH_W, WITH_W_MINE, Members,
    carve, nested, signed,
)

END9 = "9 judged content moved"
#: ``h`` declared a composite, so the head can carve a nested subject out of it (a leaf has no parts)
HC = H.replace('    kind = "D3"\n', '    kind = "D3"\n    role = "composite"\n')
#: a nested subject of another kind carved over the judged heading section ``H1`` of ``h`` (B3, B4's failing members)
K2H = ('    [[unit]]\n    id = "k2"\n    part_of = "h"\n    subject = true\n    kind = "EVIDENCE_RECORD"\n'
       '    scope = [{ file = "docs/h.md", heading = ["H1"] }]\n')
#: P2a: ``pkg/b.py``, a file of composite ``s1`` that ``X`` never writes, made multi-line so the head can anchor it
B = "b0 = 0\n\n\n\nb = 1\n\n\n\nb9 = 0\n"


class Ends(Members):
    """The readings of I1's end 9 at the real derivation owner (``Items``, ``PendingReading``)."""

    def published(self, f, item, files):
        """An ordinary admitted change of ``item`` moves the head under ``X``; its position."""

        saved = f.saved_carrier() if hasattr(f, "x") else None  # no carrier yet: an earlier change
        f.prepare_candidate(item, files); f.review(); k = f.publish_change()
        if saved is not None:
            f.restore_carrier(saved)
        return k

    def manifest_change(self, f, item, before, after, files=None):
        manifest = (f.product / ".ssds/manifest.toml").read_text()
        self.assertIn(before, manifest)
        return self.published(f, item, {".ssds/manifest.toml": manifest.replace(before, after), **(files or {})})

    def reading(self, f, checkpoint_at=None):
        """The carrier's item obligation in a workflow derived cold, or warm from a checkpoint at ``checkpoint_at``."""

        chain = read_chain(f.ledger, "demo")
        cold = derive(chain, f.trees, ancestry=f.graph, parents=f.admission.parents)
        support = cold if checkpoint_at is None else derive(chain, f.trees, checkpoint=cold.s.h.checkpoint(checkpoint_at),
                                                            ancestry=f.graph, parents=f.admission.parents)
        w = Workflow(support)
        return w, w.items.of(f.o.id)

    def about_x(self, w, x, item):
        """``REVIEW(X)`` and every ``REVALIDATE`` about ``X``: of a review of ``X``, a record in ``X``'s frame, or ``X``'s
        result or a re-attestation of it."""

        s = w.s
        records = {r for r in s.records if s.record(r).get("target") == {"transformation": x}
                   or s.record(r).get("frame") == {"transformation": x}} | {e.result for e in item.enactments}
        return [o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}
                or o.kind == "REVALIDATE" and o.target.get("record") in records]

    def pending_before(self, f):
        """Before the head moves: ``X`` is pending, with ``REVIEW(X)`` derived (so the end's stopping it discriminates)."""

        w, item = self.reading(f)
        self.assertIsNotNone(item.pending)
        self.assertIsNone(item.candidate_end)
        self.assertTrue(any(o.kind == "REVIEW" and o.target == {"transformation": f.x} for o in w.obligations))

    def assert_ended(self, f, k, *, warm=True):
        """End 9 at the carve's position ``k``, in derivation, with no integration attempted: ``X`` is not pending,
        neither ``REVIEW(X)`` nor any ``REVALIDATE`` about ``X`` is derived, and the item's next iteration is. Warm
        readings from a checkpoint before the carve and at it agree with the cold one."""

        self.assertFalse(any(self.supported(f)), "the support check fails (SD-268 (a))")
        for at in (None, k - 1, k) if warm else (None,):
            with self.subTest(checkpoint=at):
                w, item = self.reading(f, at)
                self.assertEqual(item.candidate_end, (END9, k, None))
                self.assertIsNone(item.pending)
                latest = item.enactments[-1]
                self.assertEqual((latest.transformation, latest.integrated, latest.refused), (f.x, None, False),
                                 "ended by derivation: no integration of X attempted")
                self.assertEqual(self.about_x(w, f.x, item), [], "catalogue §10.4; I4's 'after X ends'")
                self.assertEqual(item.route.route, "re-dispatch", "the item takes its next iteration (§5.10 (b))")

    def assert_race_refused(self, f, k):
        """An integrating request racing the end: step 7's pending check refuses it (I6 (3)), and the end stays."""

        self.assertIn("pending", f.due().unmet, "the Dispatcher does not submit an ended candidate")
        got = f.composed().admit(f.integrating_request())
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("OBLIGATION_PREDICATE_UNMET", got.reasons)
        _, item = self.reading(f)
        self.assertEqual(item.candidate_end, (END9, k, None), "a non-merit refusal changes no end")

    def assert_not_ended(self, f):
        _, item = self.reading(f)
        self.assertIsNone(item.candidate_end)
        self.assertIsNotNone(item.pending)


class Guard(Ends, TestCase):
    """SD-268 (a)'s guard members end ``X`` at end 9 (the design's build owed, tests)."""

    def test_file_carve_of_x_bytes_into_another_kind_ends_x(self):
        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            self.pending_before(f)
            k = self.manifest_change(f, "concurrent", *carve("EVIDENCE_RECORD"))
            self.relabelled(f)
            self.assert_ended(f, k)
            self.assert_race_refused(f, k)

    def test_anchor_carve_of_x_bytes_into_another_kind_ends_x(self):
        """Check B1's member: the new owner's term resolves only in ``M_k(X)``."""

        with signed(NATIVE, ("concurrent", "cut", "pre")) as f:
            self.published(f, "pre", {"pkg/a.py": PRE})
            self.carrier(f, {"pkg/a.py": MINE}, cutover=False)
            before, after = nested("EVIDENCE_RECORD", '{ file = "pkg/a.py", anchor = "k2" }')
            k = self.manifest_change(f, "concurrent", before, after, {"pkg/a.py": ANCHORED})
            self.assertEqual(f.frame().own_unit_moved, frozenset())
            self.assert_ended(f, k)

    def test_deleted_bytes_carved_into_another_kind_end_x(self):
        for f in one.IntegratedStateAndDeletion.deleting(self, "EVIDENCE_RECORD"):
            self.assert_ended(f, f.last().position, warm=False)

    def test_deleted_bytes_carved_into_the_same_kind_do_not_end_x(self):
        for f in one.IntegratedStateAndDeletion.deleting(self, "D3"):
            self.assertTrue(all(self.supported(f)))
            self.assert_not_ended(f)


class Reach(Ends, TestCase):
    """SD-274 (option A): the guard reads every byte of ``W``, a shared composite section ``X`` never wrote included,
    so a carve of another kind there ends ``X``; the P2a reach test, cold and warm."""

    def untouched(self, kind, anchored):
        with signed(NATIVE, ("concurrent", "cut", "pre")) as f:
            self.published(f, "pre", {"pkg/b.py": B})
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            self.pending_before(f)
            term = '{ file = "pkg/b.py", anchor = "k2" }' if anchored else '{ file = "pkg/b.py" }'
            files = {"pkg/b.py": "# ssds:begin k2\n" + B + "# ssds:end k2\n"} if anchored else {}
            k = self.manifest_change(f, "concurrent", *nested(kind, term), files)
            frame = f.frame()
            self.assertEqual(frame.own_unit_moved, frozenset(), "X never wrote pkg/b.py: no own-unit move")
            self.assertIn("s1", {unit for unit, _ in f.derive().j._transformation_work(f.x, None)[0]},
                          "the composite s1, holding pkg/b.py, is in W")
            if anchored:
                line = frame.view.tree["pkg/b.py"].data.index(b"b = 1")
                self.assertEqual(frame.view.owner_of_line("pkg/b.py", line), "k2", "k2's only in M_k(X)")
                cline = frame.candidate_view.tree["pkg/b.py"].data.index(b"b = 1")
                self.assertNotEqual(frame.candidate_view.owner_of_line("pkg/b.py", cline), "k2", "never in tree(C)")
            yield f, k

    def test_p2a_anchor_carve_over_composite_bytes_x_never_wrote_ends_x(self):
        """Recheck 3's P2a: the owner is visible only across trees (``tree(C)`` to ``M_k(X)``)."""

        for f, k in self.untouched("EVIDENCE_RECORD", anchored=True):
            self.assert_ended(f, k)
            self.assert_race_refused(f, k)

    def test_file_carve_over_composite_bytes_x_never_wrote_ends_x(self):
        for f, k in self.untouched("EVIDENCE_RECORD", anchored=False):
            self.assert_ended(f, k)

    def test_p2a_control_same_kind_does_not_end_x(self):
        for f, _ in self.untouched("D3", anchored=True):
            self.assertTrue(all(self.supported(f)))
            self.assert_not_ended(f)
            self.integrates(f)


class Harmless(Ends, TestCase):
    """A relabel the support check passes does not end ``X`` (I1 end 9: "It does not fire where the head only
    relabels ``X``'s work"): I2's bullets; V1 to V4's other members integrate in the SD-268 (a) module."""

    def test_same_kind_split_does_not_end_x(self):
        with signed(LEGACY) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"})
            self.manifest_change(f, "concurrent", *SPLIT)
            self.relabelled(f)
            self.assertTrue(all(self.supported(f)))
            self.assert_not_ended(f)
            self.integrates(f)

    def test_same_kind_carve_does_not_end_x(self):
        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            self.manifest_change(f, "concurrent", *carve("D3"))
            self.relabelled(f)
            self.assertTrue(all(self.supported(f)))
            self.assert_not_ended(f)
            self.integrates(f)


class Coalescing(Ends, TestCase):
    """B3 (span coalescing): where the support check now passes, no end; where it still fails, end 9."""

    def test_inserted_section_between_judged_sections_does_not_end_x(self):
        for f in one.SpanCoalescing.sections(self, H, SECTIONS, SECTIONS_MINE, H + G, WITH_W):
            self.assertTrue(all(self.supported(f)))
            self.assert_not_ended(f)

    def test_removed_section_between_judged_sections_does_not_end_x(self):
        for f in one.SpanCoalescing.sections(self, H + G, WITH_W, WITH_W_MINE, H, SECTIONS):
            self.assertTrue(all(self.supported(f)))
            self.assert_not_ended(f)

    def test_inserted_section_with_a_judged_section_carved_into_another_kind_ends_x(self):
        with signed(NATIVE, units=HC, files={"docs/h.md": SECTIONS}, modes={"h": NATIVE}) as f:
            f.prepare(files={"docs/h.md": SECTIONS_MINE}); f.acceptance("h", frame=f.frame()); f.review()
            self.pending_before(f)
            k = self.manifest_change(f, "concurrent", HC, HC + G + K2H, {"docs/h.md": WITH_W})
            self.assertEqual(f.frame().own_unit_moved, frozenset())
            self.assert_ended(f, k, warm=False)


class Reordering(Ends, TestCase):
    """B4 (reorder): where the support check now passes, no end; where it still fails, end 9."""

    def test_reordered_judged_sections_do_not_end_x(self):
        for f, _ in one.Reorder.reordered(self, H, {"h": NATIVE}, lambda manifest: {}, ("h",)):
            self.assertTrue(all(self.supported(f)))
            self.assert_not_ended(f)

    def test_reordered_judged_sections_with_one_carved_into_another_kind_end_x(self):
        with signed(NATIVE, units=HC, files={"docs/h.md": SECTIONS}, modes={"h": NATIVE}) as f:
            f.prepare(files={"docs/h.md": MINE_H2}); f.acceptance("h", frame=f.frame()); f.review()
            self.pending_before(f)
            k = self.manifest_change(f, "concurrent", HC, HC + K2H, {"docs/h.md": REORDERED})
            frame = f.frame()
            self.assertEqual(frame.own_unit_moved, frozenset())
            self.assertTrue(frame.view.tree["docs/h.md"].data.startswith(b"# H2"), "the merge reorders the sections")
            self.assert_ended(f, k, warm=False)


class Latch(Ends, TestCase):
    """End 9 is a latch, as end 3 (I1): it fires once, at the first failing head, and does not pre-empt an end I1
    records before it at the same head."""

    def test_a_later_head_restoring_the_kind_revives_nothing(self):
        with signed(NATIVE, ("concurrent", "cut", "later")) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            before, after = carve("EVIDENCE_RECORD")
            k = self.manifest_change(f, "concurrent", before, after)
            self.manifest_change(f, "later", after, before)  # the head removes the carve again
            d = f.derive()
            self.assertTrue(d.j.same_work_content(f.x, d.s.n), "the member discriminates: the check holds at the head")
            self.assertFalse(d.j.same_work_content(f.x, k))
            self.assert_ended_at(f, k)

    def assert_ended_at(self, f, k):
        for at in (None, k, f.last().position - 1):
            with self.subTest(checkpoint=at):
                w, item = self.reading(f, at)
                self.assertEqual(item.candidate_end, (END9, k, None), "the first failing head; never re-fired later")
                self.assertIsNone(item.pending)

    def test_a_later_failing_head_does_not_fire_it_again(self):
        with signed(NATIVE, ("concurrent", "cut", "later")) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            before, after = carve("EVIDENCE_RECORD")
            k = self.manifest_change(f, "concurrent", before, after)
            self.published(f, "later", {"design.md": "# Design\n\nIndependently revised.\n"})
            d = f.derive()
            self.assertFalse(d.j.same_work_content(f.x, d.s.n))
            self.assert_ended_at(f, k)

    def test_the_next_iteration_is_not_ended_by_the_old_move(self):
        """The item's next iteration, based on the moved head, is pending: end 9 belongs to ``X`` alone."""

        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            k = self.manifest_change(f, "concurrent", *carve("EVIDENCE_RECORD"))
            old = f.x
            self.assert_ended(f, k, warm=False)
            f.prepare(files={"pkg/sub/u.py": "u = 3\n"})
            self.assertNotEqual(f.x, old)
            self.assertTrue(f.derive().j.same_work_content(f.x, f.derive().s.n))
            self.assert_not_ended(f)

    def test_own_unit_move_is_end_3_not_9(self):
        """The head edits ``pkg/sub/u.py`` inside ``s1``, a unit of ``Δ_F(X)``: the support check fails too, and I1's
        end 3 is recorded (the design's proposal: where end 3, 3a or 5 holds at the same head, that end is)."""

        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            saved = f.saved_carrier()
            f.prepare_candidate("concurrent", {"pkg/sub/u.py": "u = 9\n"})
            f.acceptance("s1", frame=f.frame()); f.review(); k = f.publish_change(); f.restore_carrier(saved)
            self.assertFalse(any(self.supported(f)))
            self.assertFalse(f.derive().j.same_work_content(f.x, k), "end 9's condition holds at the same head")
            _, item = self.reading(f)
            self.assertEqual(item.candidate_end, ("3 own-unit move", k, None))


class FrozenSystems(TestCase):
    """``ssds-rules/1`` to ``/3`` are frozen (7a-R1, SD-229): no end 9. The same file-scoped carve of ``X``'s bytes
    into a nested ``EVIDENCE_RECORD`` subject leaves ``X`` unsupported and pending, with no end (the design §10's
    interim residual, which stands on those systems, stated, not repaired); ``/4`` is the paired control."""

    def carved(self, system):
        class Pin(SignedCarrier):
            SYSTEM = system
            FOLLOWUPS = ("concurrent",)
            AUTHOR_SCOPE = SCOPE
            BLOCK = author_block("work", scope=SCOPE)
        f = Pin("runTest")
        self.addCleanup(f.doCleanups)
        f.setUp()
        f.prepare_candidate("item", {"pkg/a.py": "a = 2\n"}); f.acceptance("s1", frame=f.frame()); f.review()
        saved = (f.item, f.o, f.task, f.result, f.x, f.cand)
        f.prepare_change("concurrent", *carve("EVIDENCE_RECORD")); f.review(); k = f.publish_change()
        f.item, f.o, f.task, f.result, f.x, f.cand = saved
        d = f.derive()
        support = [d.j.supports_integration(r, d.s.n) for r in d.s.of_kind("REVIEW")
                   if d.s.record(r)["target"] == {"transformation": f.x}]
        return support, f.due().unmet, f.w().items.of(f.o.id), k

    def test_frozen_systems_have_no_end_9(self):
        for system in ("ssds-rules/1", "ssds-rules/2", "ssds-rules/3"):
            with self.subTest(system=system):
                support, unmet, item, _ = self.carved(system)
                self.assertEqual(support, [False])
                self.assertIn("review", unmet)
                self.assertNotIn("pending", unmet, "SC-F-REBASE-REVIEW-1's wait stands on the frozen systems (§10)")
                self.assertIsNone(item.candidate_end)
                self.assertIsNotNone(item.pending)

    def test_cutover_ruleset_control(self):
        support, unmet, item, k = self.carved("ssds-rules/4")
        self.assertEqual(support, [False])
        self.assertIn("pending", unmet)
        self.assertEqual(item.candidate_end, (END9, k, None))
