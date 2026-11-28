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

The design revision 18 (after the build check of ``500994d0``): end 9 is read last at each head, after ends 3a, 3, 5,
8 and 4, so a same-head tie records the other end (pinned here at the owner, with the tie forced); under a live freeze
it is not read; and a pending ``CONTRACT`` candidate (I12's proposal, inherited) ends at end 9 when a one-request
``CONTRACT`` integration of another item of its plan carves plan bytes it wrote into a unit of another kind, on a
``/4`` port of L7f's ``ContractLedger`` (real ``Admission`` and ``Publisher``).

The retained same-prose enactment member (the challenge check's F5; the design revision 18's case (a), after the bounded
recheck's probe): a second plan's item with ``X``'s item id, prose and fixed fields shares its work key (Manual §13.4),
so its enactment is ``X``'s work too (§5.10 (b): "in any part, plan or partition"). Its integration after ``X``'s base
ends ``X`` at end 9, or at end 3 where it writes inside ``Δ(X)``.

Not covered here: the F5 member's case (b), the whole item's candidate across a ``PARTITION`` (owed, unestablished).
"""

from dataclasses import replace
from functools import partial
from unittest import TestCase, mock

from ssds.admission.genesis import admit_genesis
from ssds.derivation import Workflow, derive
from ssds.derivation.items import ContractCandidate, PendingReading
from ssds.derivation.state import triple_key
from ssds.dispatcher.requests import integration_due
from ssds.ledger.read import read_chain, with_id
from . import test_admission_requests as requests
from . import test_gate_lift_l7f_contract as l7f  # its TestCase classes stay out of this namespace
from ._scenario import adjudication, attested, challenge
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS, SignedCarrier, author_block
from .test_gate_lift_l9c import copy_units
from .test_lint import plan_text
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


class Precedence(Ends, TestCase):
    """The design revision 18: end 9 is read last at each head. Where end 8 or end 4 holds at the carve's head, that end
    is recorded, with its route (a keyed end 4's ``COORDINATE``), never end 9. The tie is forced at its owner (no
    natural same-head tie of these ends is built): the carve is real, so end 9's condition holds at the same head."""

    def carved(self, f):
        self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
        k = self.manifest_change(f, "concurrent", *carve("EVIDENCE_RECORD"))
        self.assertFalse(f.derive().j.same_work_content(f.x, k), "end 9's condition holds at the same head")
        return k

    def test_a_keyed_end_4_at_the_carve_head_is_recorded_with_its_route(self):
        with signed(NATIVE) as f:
            k = self.carved(f)
            d = f.derive()
            (rid,) = [r for r in d.s.of_kind("REVIEW") if d.s.record(r)["target"] == {"transformation": f.x}]
            real = PendingReading._iteration_end

            def tie(reading, latest, at):
                return ("4 adverse prospective acceptance", at, rid) if at == k else real(reading, latest, at)

            with mock.patch.object(PendingReading, "_iteration_end", tie):
                _, item = self.reading(f)
                self.assertEqual(item.candidate_end, ("4 adverse prospective acceptance", k, rid))
                self.assertEqual(item.route.route, f"COORDINATE:acceptance:{rid}", "R39's keyed route is kept")

    def test_end_8_at_the_carve_head_is_recorded(self):
        from ssds.derivation import trust

        with signed(NATIVE) as f:
            k = self.carved(f)
            real = trust.trust_roots

            def retired_at_k(entries):
                roots = real(entries)
                return replace(roots, retired={**roots.retired, "tie-key": ("", frozenset())}) \
                    if len(entries) > k else roots

            with mock.patch.object(PendingReading, "_issue_key", lambda reading, result: ("tie-key", None)), \
                    mock.patch.object(trust, "trust_roots", retired_at_k):
                _, item = self.reading(f)
                self.assertEqual(item.candidate_end, ("8 unbindable", k, None))


class SameKeyEnactment(Ends, TestCase):
    """The F5 member, case (a) (the design revision 18): ``plan.aaa``, accepted while ``X`` is pending, holds an item
    with ``plan.work.item``'s item id, prose and fixed fields (one work key, Manual §13.4; the copy's plan file needs
    one trailing newline for equal prose), and the same write scope. Its enactment ``Y``, reviewed and integrated
    after ``X``'s base, is part of ``X``'s work (§5.10 (b)), so the recomputed ``W`` over ``M_k(X)`` gains what ``Y``
    changed, which ``tree(C)`` does not give."""

    def integrated_copy(self, files):
        with signed(NATIVE, units=copy_units("aaa"), files={"plans/aaa.md": plan_text(author_block("work", scope=SCOPE))
                                                            + "\n"}, modes={"plan.aaa": NATIVE}) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            self.pending_before(f)
            s = f.derive().s
            acceptance = f.plan_acceptance(units=("plan.aaa",), objective={"unit": "plan.aaa.objective",
                                                                           "rev": s.view.rev("plan.aaa.objective")},
                                           items=[{"unit": "plan.aaa.item", "rev": s.view.rev("plan.aaa.item")}])
            self.assertIn(acceptance["id"], f.by_human(acceptance).admitted)
            keys = {item.unit: item.key for item in f.w().items.all}
            self.assertEqual(keys["plan.aaa.item"], keys["plan.work.item"], "one work key (§13.4)")
            self.assert_not_ended(f)
            before = f.last().position
            saved = f.saved_carrier()
            f.item = "plan.aaa.item"
            f.o = next(item.obligation for item in f.w().items.all if item.unit == f.item)
            f.task = f.issue_for(f.o)
            f.result, f.x = f.submission(f.task, files, slots=AUTHOR_SLOTS)
            self.assertIn(f.result["id"], f.admit(f.signed(f.task, [f.result])).admitted)
            f.cand = f.result["target"]["candidate"]
            if "s1" in f.frame().changed:
                f.acceptance("s1", frame=f.frame())
            f.review()
            got = f.submit(f.composed())
            self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
            k, y = f.last().position, f.x
            self.assertEqual(f.last().entry["admission"]["integrates"], y)
            f.restore_carrier(saved)
            yield f, k, before

    def test_a_same_key_integration_outside_delta_x_ends_x_at_end_9(self):
        """``Y`` writes ``design.md``: inside ``X``'s scope, outside ``Δ(X)``. Cold, and warm from checkpoints before
        ``Y``'s integration (before the copy plan's acceptance, and at ``k - 1``) and at it."""

        for f, k, before in self.integrated_copy({"design.md": "# Design\nby the copy\n"}):
            d = f.derive()
            self.assertEqual({u for u, _ in d.j._transformation_work(f.x, None)[0]}, {"s1"})
            self.assertEqual({u for u, _ in d.j._transformation_work(f.x, d.s.n)[0]}, {"design", "s1"},
                             "Y's change is X's work (§5.10 (b))")
            self.assertEqual(f.frame().own_unit_moved, frozenset())
            self.assert_ended(f, k)
            _, item = self.reading(f, before)
            self.assertEqual(item.candidate_end, (END9, k, None))

    def test_a_same_key_integration_inside_delta_x_is_end_3(self):
        """The control: ``Y`` writes ``pkg/sub/u.py`` inside ``s1``, a unit of ``Δ(X)``: end 3, read before end 9."""

        for f, k, _ in self.integrated_copy({"pkg/sub/u.py": "u = 7\n"}):
            self.assertFalse(f.derive().j.same_work_content(f.x, k), "end 9's condition holds at the same head")
            _, item = self.reading(f)
            self.assertEqual(item.candidate_end, ("3 own-unit move", k, None))


#: a part of ``h`` over its heading section ``H1``: ``X`` declares it, so ``Δ_Σ(X)`` changes ``h``'s membership
H1_PART = ('    [[unit]]\n    id = "h1"\n    part_of = "h"\n    subject = false\n'
           '    scope = [{ file = "docs/h.md", heading = ["H1"] }]\n')


class FreezeAndCarve(Ends, TestCase):
    """C19's freeze wait with a carve under it (the build check's N2): ``X`` writes ``pkg/a.py`` and declares a part of
    ``h``; a blocking challenge on ``h`` freezes ``X``'s frame (``FREEZE_*``); the head then carves ``pkg/a.py`` into a
    unit of another kind. Under the live freeze ``D_k[X]`` does not exist, so no end 9 is read, although the support
    check fails there. When the freeze lifts, the end at that head is read: here end 3 (the head and ``X`` both
    changed the manifest, an own-unit move I1 does not read under a freeze), recorded before end 9, whose condition
    also holds there."""

    def test_no_end_9_under_a_live_freeze(self):
        with signed(NATIVE, units=HC, files={"docs/h.md": SECTIONS}, modes={"h": NATIVE}) as f:
            manifest = (f.product / ".ssds/manifest.toml").read_text()
            self.assertIn(HC, manifest)
            f.prepare(files={"pkg/a.py": "a = 2\n", ".ssds/manifest.toml": manifest.replace(HC, HC + H1_PART)})
            f.acceptance("s1", frame=f.frame()); f.acceptance("h", frame=f.frame()); f.review()
            self.pending_before(f)
            c = challenge(dict(zip(("subject", "scope_id", "rev"), f.state().subject_triple("h"))), actor=f.human())
            self.assertIn(c["id"], f.by_human(c).admitted)
            k = self.manifest_change(f, "concurrent", *carve("EVIDENCE_RECORD"))
            frame = f.frame()
            self.assertEqual(frame.no_frame, "freeze", frame.structural.findings)
            self.assertFalse(f.derive().j.same_work_content(f.x, k), "the member discriminates: the check fails at k")
            for at in (None, k - 1, k):
                with self.subTest(checkpoint=at):
                    _, item = self.reading(f, at)
                    self.assertIsNone(item.candidate_end, "a freeze waits (C19): no end 9 is read")
                    self.assertIsNotNone(item.pending)
                    self.assertEqual(item.state_waits(),
                                     ("ADJUDICATE(c): a challenge freezes the candidate's structure (SD-165)",))
            lift = adjudication(c["id"], "DISMISSED", actor=f.human())
            self.assertIn(lift["id"], f.by_human(*attested(lift)).admitted)
            n = f.last().position
            self.assertEqual(f.state().status1(triple_key(*f.state().subject_triple("h"))), "CLEAR")
            self.assertFalse(f.derive().j.same_work_content(f.x, n), "end 9's condition holds at the lift too")
            _, item = self.reading(f)
            self.assertEqual(item.candidate_end, ("3 own-unit move", n, None), "end 3 is read before end 9")
            self.assertIsNone(item.pending)


# -- a CONTRACT candidate (I12; the design revision 18's expected end) -------------------------------------------------

FOUR = "ssds-rules/4"
#: a second item of the plan, also without a contract, so its CONTRACT task is the principal's writer of plan structure
SECOND = ("\n## Item two\n\nA second item.\n\n### o1\n\nThe convergence evidence passes.\n\n### o2\n\n"
          "The change is reviewed.\n\n```ssds-item\n" + l7f.NOCONTRACT.replace('item = "work"', 'item = "two"') + "```\n")
TWO = ('[[unit]]\nid = "plan.work.two"\npart_of = "plan.work"\nsubject = false\n'
       'scope = [{ file = "plans/work.md", heading = ["Item two"] }]\n')
#: plan bytes the composite ``plan.work`` owns itself (no part), padded so the head's declaration and X's edit merge
NOTES = "\n## Notes\n\nn0\n\n\n\nnotes\n\n\n\nn9\n"


class ContractLedger4(l7f.ContractLedger):
    """L7f's ``ContractLedger`` on a fixture genesis of ``ssds-rules/4`` (as ``test_sd264_ordinary_deltas`` ports L7f's
    principal), with a second contract-less item and a ``Notes`` section ``plan.work`` owns: ``X``, the first item's
    ``CONTRACT`` candidate, writes its contract and the notes and stays pending (case C's route-1 uncertainty, R124);
    the second item's ``CONTRACT`` task, a clean one-request integration (I12), declares the head's carve."""

    PLAN = l7f.ContractLedger.PLAN + SECOND + NOTES
    EXTRA_UNITS = l7f.ContractLedger.EXTRA_UNITS + TWO
    MODES = {**l7f.ContractLedger.MODES, "*": {"mode": "NATIVE", "ruleset": FOUR}}
    reviewed = l7f.Ends.reviewed

    def race(self, issued, cand, x):
        """An integrating request racing the end: refused at step 7 (I6 (3)), ``X`` not integrated."""

        got = self.put(self.integrating(issued, cand), set_ref=False)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("OBLIGATION_PREDICATE_UNMET", got.reasons)
        h = self.state().h
        self.assertNotIn(x, [h.integrations[n].transformation for n in h.integrations])

    def spec(self, **overrides):
        return super().spec(**{"system": FOUR, **overrides})

    def setUp(self):
        with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()
        self.assertEqual(self.state().h.ruleset(0)["system"], FOUR)

    def accept_plan(self):
        s = self.derive().s
        acceptance = self.plan_acceptance(items=[{"unit": u, "rev": s.view.rev(u)}
                                                 for u in ("plan.work.item", "plan.work.two")])
        got = self.by_human(acceptance)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return acceptance

    def contract(self, unit="plan.work.item"):
        (o,) = [o for o in self.wf().obligations if o.kind == "CONTRACT" and o.target["item"] == unit]
        return o

    def issue_for(self, obligation, contract=None, route="HARNESS"):
        self.branches += 1
        return self.issuer.issue(task_id=f"t-{self.branches}-{obligation.kind}", obligation_id=obligation.id,
                                 role=obligation.holder,
                                 contract_revision=contract or self.w().contract_revision(obligation),
                                 governs={"mode": "NATIVE", "ruleset": FOUR}, route=route,
                                 issued_at_position=len(self.entries()) - 1)

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        return requests.RequestFixture.bind(self, with_id({**rec, "governs": issued.envelope["governs"]}), issued,
                                            keep_id, keep_actor)

    def contracted_item(self, notes=None):
        """The first item's contract added (``PLAIN``), and, with ``notes``, the plan's own notes line rewritten."""

        text = self.text("plans/work.md")
        self.assertEqual(text.count(l7f.NOCONTRACT), 1)
        text = text.replace(l7f.NOCONTRACT, l7f.PLAIN)
        return {"plans/work.md": text.replace("\nnotes\n", f"\n{notes}\n") if notes else text}

    def carve(self, kind):
        """The second item's one-request ``CONTRACT`` integration declaring ``k2``, a nested part of ``plan.work`` over
        its ``Notes`` section: a subject of ``kind``, or (``None``) a part of the plan's own kind."""

        declared = f'subject = true\nkind = "{kind}"\n' if kind else "subject = false\n"
        manifest = self.text(".ssds/manifest.toml") + f'[[unit]]\nid = "k2"\npart_of = "plan.work"\n{declared}' \
            'scope = [{ file = "plans/work.md", heading = ["Notes"] }]\n'
        req, _, _, y, _, _ = self.principal(self.contract("plan.work.two"), files={".ssds/manifest.toml": manifest},
                                            slots=l7f.CLAIMS, decision=None)
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.section()["integrates"], y, "a one-request principal integration is unchanged (I12)")
        w = self.wf()
        self.assertFalse([o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": y}],
                         "no REVIEW precedes or follows it (R120)")
        self.assertIn("k2", w.s.view.structure.units)
        return got.position

    def pending_reviewed(self):
        result, x, cand, issued = self.reviewed(files=self.contracted_item("notes, mine"))
        w = self.wf()
        self.assertIsNotNone(self.candidate_reading().pending)
        self.assertTrue([o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}])
        d = w.d
        self.assertIn("plan.work", {u for u, _ in d.j._transformation_work(x, None)[0]}, "the composite is in W")
        return result, x, cand, issued


class ContractMember(ContractLedger4):
    """The build check's B1: a pending ``CONTRACT`` ``X`` whose plan bytes the head carves into a unit of another kind
    (the design revision 18's expected end)."""

    def test_the_carve_ends_x_at_end_9(self):
        """No end of the candidate's own holds at the carve's head (its result's and review's basis revisions are
        kept), so end 9 is recorded; ``REVIEW(X)`` stops, the racing request is refused, ``CONTRACT`` is ``READY``
        and its next task's one-request integration is admitted."""

        result, x, cand, issued = self.pending_reviewed()
        k = self.carve("EVIDENCE_RECORD")
        w = self.wf()
        reading = w.contract_candidates[self.o.id]
        self.assertFalse(w.d.j.same_work_content(x, k), "SD-268 (a): X's notes bytes are k2's, another kind")
        self.assertEqual(reading.candidate_end, (END9, k, None))
        latest = reading.enactments[-1]
        self.assertIsNone(reading._iteration_end(latest, k), "no end 4 of its own at that head (I12, R124)")
        self.assertIsNone(reading.pending)
        self.assertFalse([o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}],
                         "catalogue §10.4; I4's 'after X ends'")
        self.assertIn("pending", integration_due(w, x).unmet)
        self.race(issued, cand, x)
        self.assertEqual(self.candidate_reading().candidate_end, (END9, k, None), "a non-merit refusal changes no end")
        self.assertEqual(self.wf().readiness(self.o).state, "READY", "R124: READY again")
        self.assertIn(self.o.id, self.ready(), "dispatchable again")
        req, _, _, y, _, _ = self.principal(self.o, files=self.contracted_item(), slots=l7f.CLAIMS, decision=None)
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.section()["integrates"], y, "the next task's one-request integration (SD-179)")

    def test_a_same_kind_part_does_not_end_x(self):
        """The control: ``k2`` a part of ``plan.work``'s own kind relabels ``X``'s bytes only, so the support check
        holds, ``X`` stays pending and its reviewed integration is admitted (R125)."""

        result, x, cand, issued = self.pending_reviewed()
        k = self.carve(None)
        w = self.wf()
        self.assertTrue(w.d.j.same_work_content(x, k))
        self.assertIsNone(w.contract_candidates[self.o.id].candidate_end)
        self.assertEqual(integration_due(w, x).unmet, ())
        got = self.put(self.integrating(issued, cand))
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)

    def test_its_own_end_4_at_the_carve_head_is_recorded(self):
        """The design revision 18: where the candidate's own end 4 holds at the carve's head, that end is recorded,
        not end 9 (forced at its owner, ``ContractCandidate._extra_end``)."""

        result, x, cand, issued = self.pending_reviewed()
        _, review = self.last_review
        k = self.carve("EVIDENCE_RECORD")
        real = ContractCandidate._extra_end
        lost = "4 review lost (no REVALIDATE for a principal, §10.3)"

        def tie(reading, w, latest, result, at):
            return (lost, at, review["id"]) if at == k else real(reading, w, latest, result, at)

        with mock.patch.object(ContractCandidate, "_extra_end", tie):
            self.assertEqual(self.candidate_reading().candidate_end, (lost, k, review["id"]))
