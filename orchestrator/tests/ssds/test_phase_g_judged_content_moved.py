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

The F5 member's case (b), the whole item's candidate across a ``PARTITION``: its construction is established (the
design revision 19's scratch evidence) and its lifecycle is accepted by SD-282 (stakeholder record item 149, option A):
I1's end 10, "execution partitioned", ends the whole candidate at an admitted, counted, lint-valid whole-item
``PARTITION`` on ``/4``, or at a later whole result's own admission while one is in force (the coordinator's reading
of SD-282). The ``EndTen*`` classes below are its regression tests, written from SD-282 and the design's end-10 build
contract (owned cases 1-6); only the tests here, as run and passing, are regression coverage. The lifecycle model's
partition event and an independent qualification of the production consumers are separate obligations.
"""

import hashlib
import json
from contextlib import contextmanager
from dataclasses import replace
from functools import partial
from unittest import TestCase, mock

from ssds.admission.genesis import admit_genesis
from ssds.admission.request import request_message
from ssds.derivation import Workflow, derive
from ssds.derivation.frames import frame_destination, transformation_of
from ssds.derivation.items import ContractCandidate, ItemObligation, PendingReading
from ssds.derivation.state import triple_key
from ssds.dispatcher.checks import CheckExecutor, CheckProvider
from ssds.dispatcher.effects import IntegrationCommitWriter
from ssds.dispatcher.realize import Budget, RunnerKey
from ssds.dispatcher.requests import integration_due
from ssds.dispatcher.runner import RunnerProvider
from ssds.ledger.read import human_key_id, read_chain, transformation_id, with_id
from . import test_admission_requests as requests
from . import test_gate_lift_l3c as l3c
from . import test_gate_lift_l7d as l7d
from . import test_gate_lift_l7f_contract as l7f  # its TestCase classes stay out of this namespace
from ._cutover_fixture import CutoverFixture
from ._fixtures import git, init_repo, record, sshsig
from ._scenario import adjudication, attested, challenge, content
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS, SignedCarrier, author_block
from .test_gate_lift_l9c import copy_units
from .test_lint import plan_text
from .test_phase_g_7a_schema import LEGACY, NATIVE
from . import test_phase_g_judged_content_one_structure as one  # its TestCase classes stay out of this namespace
from .test_phase_g_judged_content_one_structure import (
    ANCHORED, G, H, MINE, MINE_H2, PRE, REORDERED, SCOPE, SECTIONS, SECTIONS_MINE, SPLIT, WITH_W, WITH_W_MINE, Members,
    carve, nested, signed,
)
from .test_phase_g_7bi_conditions import Premises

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


# -- I1 end 10, "execution partitioned" (the integration design revision 19; SD-282) ---------------------------------

END10 = "10 execution partitioned"
END4 = "4 adverse prospective acceptance"
#: the principal's whole-item split (the design's F5 case (b)): ``o1`` to ``design``, ``o2`` to ``s1``, no order edges
PARTS = ((("o1",), ("design",)), (("o2",), ("s1",)))
#: a third unit of evidence: ``code`` (kind D4, which this fixture's policy gives required evidence) and its
#: specification, so a frame of ``X`` and the admitted head each derive an evidence route (Manual §10.2; R57, R58)
EVIDENCE_UNITS = ('    [[unit]]\n    id = "code"\n    kind = "D4"\n    subject = true\n    scope = [{ file = "ev/a.py" }]\n'
                  '    [[unit]]\n    id = "spec"\n    kind = "EVIDENCE_SPEC"\n    subject = true\n'
                  '    scope = [{ file = "ev/s.py" }, { file = "ev/s.ssds-spec.toml" }]\n')
EVIDENCE_FILES = {
    "ev/a.py": "v = 1\n",
    "ev/s.py": "# ssds:rel EVIDENCES code\ndef check():\n    return 1\n",
    "ev/s.ssds-spec.toml": 'oracle = "EMBEDDED"\nrunner = "ci"\ntime_bound_hours = 24\n'
                           'outputs = [{ name = "x", type = "int" }, '
                           '{ name = "x_verdict", type = "enum", values = ["PASS", "FAIL"] }]\n'
                           'verdicts = [{ output = "x", embedded = "x_verdict" }]\n',
}


#: ``OBLIGATION.mutation_strength`` on both obligations: a runner-read check each result's conformance waits on
CHECKED = author_block("work", scope=SCOPE).replace("secondary = []", f"secondary = {l3c.SECONDARY}")
PROGRAM = RunnerProvider(("/usr/bin/fixture-check", "/out/input.json"), components=(("/usr", "fixture-usr"),))


@contextmanager
def checked():
    """``signed``'s ``/4`` fixture with the evidence units and the runner-read check, the runner class ``ci``
    designating this home's Dispatcher key with a finite bound (``CheckExecutor``'s provider, key and budget
    conditions)."""

    class Checked(Premises):
        FOLLOWUPS = ("concurrent",)
        AUTHOR_SCOPE = SCOPE
        BLOCK = CHECKED
        INITIAL = Premises.INITIAL + EVIDENCE_UNITS
        EXTRA_FILES = {**Premises.EXTRA_FILES, **EVIDENCE_FILES}
        MODES = {**Premises.MODES, "s1": NATIVE, "code": NATIVE, "spec": NATIVE}

        def extra_policy(self):
            return "bound_seconds = 0.01\n" + super().extra_policy() + "[domains.D4]\nevidence = true\n"

        def setUp(self):
            with mock.patch.object(l3c, "RunnerKey", lambda: RunnerKey(self.home, "demo", "ci")):
                super().setUp()

    f = Checked("runTest")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


def executor(f):
    return CheckExecutor(f.home, "demo", lambda: read_chain(f.ledger, "demo"), f.trees,
                         {l3c.MUTATION: CheckProvider("ci", PROGRAM)}, lambda req: f.admission.admit(req, f.head()),
                         governs={"mode": "NATIVE", "ruleset": FOUR}, budget=Budget(2, 1), wall=lambda: 100.0,
                         writer=IntegrationCommitWriter(init_repo(f.product.parent / "check-scratch"),
                                                        governed_product=f.product))


def checks(f):
    """The runner's clean executions of the check on ``X``'s candidate in its frame (both obligations)."""

    return l7d.RerunCommits.checks(f, f.cand, {"transformation": f.x})


def destination(f, x):
    s = f.derive().s
    return frame_destination(s.h, s.n, transformation_of(s, x))[0]


class Partitioned(Ends):
    """The F5 member's case (b) on ``/4`` through real signed Admission and derivation: the whole item's enactment
    ``Z`` integrates, a second human's ``NO_PASS`` of ``Z`` stating no findings routes to a record-keyed finding
    decision (catalogue §13.7; reading E30), the whole item's next candidate ``X`` is pending, and the principal's
    ``PARTITION`` answers that decision (the design I1, case (b), steps 1-3). Every expected value is SD-282's and
    I1's end 10: ``("10 execution partitioned", p, partition record id)`` at the partition's admission ``p``, or at a
    later whole result's own admission ``a``; never one recorded from the implementation."""

    def integrated_z(self, f):
        self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
        z, whole = f.x, f.o
        got = f.submit(f.composed())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        git(f.product, "checkout", "-q", "--detach", f.head())
        return z, whole

    def objection(self, f, x, *, second=True):
        """A human's ``NO_PASS`` of ``x`` stating no findings (out of scope, so record-keyed; reading E30)."""

        actor = human_key_id(f.public_b) if second else f.human()
        adverse = record("REVIEW", target={"transformation": x}, outcome="NO_PASS", actor=actor,
                         frame={"transformation": x})
        req = f.request([adverse], base_position=f.last().position)
        req["binding"] = {"human": {"actor": actor, "signature": sshsig(f.private_b if second else f.private,
                                                                          request_message(req))}}
        got = f.admit(req)
        self.assertIn(adverse["id"], got.admitted, got)
        return adverse

    def finding(self, f, holder_id, adverse):
        holder = f.w().items.holder(holder_id)
        found = {d.id: d for d in (*holder.route.decisions, *holder._record_decisions())
                 if d.target.get("finding") == adverse["id"]}
        (decision,) = found.values()
        return decision

    def answer(self, f, decision, issued, parts=PARTS):
        spec = json.dumps({"parts": [{"obligations": list(o), "write_scope": list(s)} for o, s in parts], "order": []},
                          sort_keys=True, separators=(",", ":"))
        digest = "sha256:" + hashlib.sha256(spec.encode()).hexdigest()
        rec = f.bind(with_id({**record("COORDINATION_DECISION", target={"records": [decision.id]}, outcome="PARTITION",
                                       fields={"tasks": []}),
                              "refs": [{"store": "LEDGER", "digest": digest, "media_type": "application/json"}]}), issued)
        return rec, {digest: spec}

    def partition(self, f, decision, parts=PARTS):
        """The principal's ``PARTITION`` of ``decision`` with its complete result: a records-only entry."""

        issued = f.issue_for(decision)
        answer, objects = self.answer(f, decision, issued, parts)
        result = f.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": {"claims": [{"claim": l3c.REF}]}}), issued)
        head = f.head()
        got = f.admit(f.signed(issued, [answer, result], objects=objects))
        self.assertEqual(f.head(), head, "a records-only entry moves no Git head")
        return got, answer

    def partitioned(self, f, decision, parts=PARTS):
        got, answer = self.partition(f, decision, parts)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        return got.position, answer["id"]

    def pending_x(self, f, *, reviewed=True, files=None):
        if reviewed:
            self.carrier(f, files or {"pkg/a.py": "a = 3\n"}, cutover=False)
        else:
            f.task = f.issue_for(f.o)
            f.result, f.x = f.submission(f.task, files or {"pkg/a.py": "a = 3\n"}, slots=AUTHOR_SLOTS)
            self.assertIn(f.result["id"], f.admit(f.signed(f.task, [f.result])).admitted)
            f.cand = f.result["target"]["candidate"]
            f.acceptance("s1", frame=f.frame())
        _, item = self.reading(f)
        self.assertIsNotNone(item.pending)
        self.assertEqual(item.pending.transformation, f.x)
        self.assertIsNone(item.candidate_end)
        return f.saved_carrier()

    def member(self, f, *, reviewed=True, objections=1):
        """Steps 1-2 of case (b): ``Z`` integrated and objected to, ``X`` pending; ``objections`` record-keyed
        decisions open beside ``pending-candidate``."""

        z, whole = self.integrated_z(f)
        adverse = [self.objection(f, z, second=i == 0) for i in range(objections)]
        saved = self.pending_x(f, reviewed=reviewed)
        return whole, adverse, saved

    def amend(self, f, decision, files):
        """The principal's ``AMEND`` of ``decision`` with its plan change in the same request (§15.5): an R1 or R2
        amendment of the item, integrated by real Admission."""

        issued = f.issue_for(decision)
        cand, head = f.candidate(files), f.head()
        x = transformation_id(head, cand)
        result = f.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand,
                                                      "base": head, "transformation": x},
                               outcome="COMPLETE", frame={"transformation": x},
                               fields={"slots": {"claims": [{"claim": l3c.REF}]}}), issued)
        amend = f.bind(record("COORDINATION_DECISION", target={"records": [decision.id]}, outcome="AMEND",
                              fields={"tasks": []}), issued)
        got = f.admit(f.signed(issued, [result, amend], extra={"candidates": [cand]}))
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(f.last().entry["admission"]["integrates"], x)
        git(f.product, "checkout", "-q", "--detach", f.head())
        return got.position

    def plan_with(self, f, old, new):
        text = (f.product / "plans/work.md").read_text()
        self.assertIn(old, text)
        return {"plans/work.md": text.replace(old, new, 1)}  # the first block is the whole item's

    def tightening(self, f):
        """R1 (§13.4: ``write_scope`` tightens by subset): ``design`` leaves the item's write scope, so the split's
        first part is no longer within it and the partition fails lint (SD-175, C27 (a)); ``X`` writes ``s1`` only,
        so it stays inside the scope (no competing end 5)."""

        return self.plan_with(f, f"write_scope = {SCOPE}", "write_scope = " + SCOPE.replace('"design",', ""))

    def part_work(self, f, part, files, accept=None):
        """A part's enactment, reviewed (and accepted where it changes ``s1``) and integrated; its position."""

        f.o = part.obligation
        f.task = f.issue_for(f.o)
        f.result, f.x = f.submission(f.task, files, slots=AUTHOR_SLOTS)
        self.assertIn(f.result["id"], f.admit(f.signed(f.task, [f.result])).admitted)
        f.cand = f.result["target"]["candidate"]
        if accept:
            f.acceptance(accept, frame=f.frame())
        f.review()
        got = f.submit(f.composed())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        git(f.product, "checkout", "-q", "--detach", f.head())
        return got.position

    def race(self, f, codes):
        """A whole-``X`` integrating request through real Admission, no pending predicate mocked (case 5)."""

        got = f.composed().admit(f.integrating_request())
        self.assertEqual((got.decision, set(got.reasons)), ("REJECT", set(codes)), got)

    def assert_partitioned(self, f, end, *, checkpoints=(), route=None):
        """``X`` ended by end 10 with ``end``'s complete tuple, cold and warm from each checkpoint: not pending, no
        ``REVIEW(X)`` or ``REVALIDATE`` about ``X``, no frame-evidence population, the Dispatcher's ``pending``
        condition unmet; the whole obligation is still derived (§13.7 splits execution, never the item)."""

        for at in (None, *checkpoints):
            with self.subTest(checkpoint=at):
                w, item = self.reading(f, at)
                self.assertIsNotNone(item, "the whole obligation survives")
                self.assertTrue(item.derived)
                self.assertEqual(item.candidate_end, end)
                self.assertIsNone(item.pending)
                self.assertEqual(self.about_x(w, f.x, item), [], "I4: no pending-only work about X")
                self.assertIsNone(w.frame_evidence_population(f.x), "None, not an empty live population")
                self.assertIn("pending", integration_due(w, f.x).unmet)
                if route is not None:
                    self.assertEqual(item.route.route, route)

    def assert_window(self, f, *, checkpoints=()):
        for at in (None, *checkpoints):
            with self.subTest(checkpoint=at):
                _, item = self.reading(f, at)
                self.assertIsNone(item.candidate_end)
                self.assertIsNotNone(item.pending)
                self.assertEqual(item.pending.transformation, f.x)


class EndTenAtPartition(Partitioned, TestCase):
    """Case 1: at ``p`` the content-support check still holds, the Git head is unchanged, the whole obligation is still
    derived, and ``X`` ends at end 10 with no integration attempted; reviewed or not."""

    def at_p(self, reviewed):
        with signed(NATIVE) as f:
            whole, (adverse,), saved = self.member(f, reviewed=reviewed)
            w, item = self.reading(f)
            iterations = item.iterations
            self.assertEqual(iterations, 2, "Z and X")
            if not reviewed:
                review_x = [o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": f.x}]
                self.assertEqual([w.readiness(o).state for o in review_x], ["READY"],
                                 "an unreviewed X's REVIEW(X) is actually derived and READY before p (case 4)")
            head = f.head()
            p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
            d = f.derive()
            self.assertTrue(d.j.same_work_content(f.x, p), "the support check still holds at p")
            self.assertEqual(f.head(), head)
            self.assertEqual(f.frame().own_unit_moved, frozenset())
            self.assert_partitioned(f, (END10, p, rid), checkpoints=(p - 1, p), route=f"partitioned:{rid}")
            w, item = self.reading(f)
            latest = item.enactments[-1]
            self.assertEqual((latest.transformation, latest.integrated, latest.refused), (f.x, None, False),
                             "no integration of X attempted")
            self.assertEqual(item.iterations, iterations, "partition admission charges no whole iteration")
            shares = [(p_.share[0], p_.share[1], p_.share[2], p_.share[3]) for p_ in item.parts]
            self.assertEqual(shares, [(rid, 0, frozenset({"o1"}), ("design",)), (rid, 1, frozenset({"o2"}), ("s1",))],
                             "the split's required parts, unchanged")
            self.assertEqual({w.readiness(p_.obligation).state for p_ in item.parts}, {"READY"}, "part work eligible")
            self.assertEqual(self.about_x(w, f.x, item), [])
            self.race(f, {"OBLIGATION_PREDICATE_UNMET"})
            self.assert_partitioned(f, (END10, p, rid))
            return f

    def test_a_reviewed_x_ends_at_the_partition(self):
        self.at_p(reviewed=True)

    def test_an_unreviewed_x_ends_at_the_partition(self):
        self.at_p(reviewed=False)

    def test_a_lint_invalid_partition_is_refused_and_does_not_end_x(self):
        """Negative control: a split whose parts do not partition the item's obligations answers nothing (reading
        E32); Admission refuses it, and ``X`` stays pending."""

        with signed(NATIVE) as f:
            whole, (adverse,), _ = self.member(f)
            got, answer = self.partition(f, self.finding(f, whole.id, adverse), parts=((("o1",), ("design",)),))
            self.assertNotIn(answer["id"], got.admitted, got)
            self.assert_window(f)

    def test_another_items_partition_does_not_end_x(self):
        """Negative control: the other item ``concurrent`` is partitioned while ``X`` is pending."""

        with signed(NATIVE) as f:
            self.carrier(f, {"pkg/a.py": "a = 2\n"}, cutover=False)
            saved = f.saved_carrier()
            f.prepare_candidate("concurrent", {"design.md": "# Design\nby concurrent\n"})
            f.review()
            f.publish_change()
            y, other = f.x, f.o
            f.restore_carrier(saved)
            adverse = self.objection(f, y)
            p, rid = self.partitioned(f, self.finding(f, other.id, adverse))
            self.assertEqual(f.w().items.of(other.id).partition.decision, rid, "the other item is partitioned")
            self.assert_window(f, checkpoints=(p - 1, p))

    def test_a_part_candidate_and_a_part_re_partition_do_not_take_end_10(self):
        """Reach: only the whole item's candidate ends this way. A part's pending candidate is not ended by the whole
        split in force, nor by its own part's re-partition (``replaces`` is not ``None``); the whole end keeps the
        whole split's record while the current ``partition`` names the re-partition (provenance only)."""

        with signed(NATIVE) as f:
            whole, adverse, saved = self.member(f)
            p, rid = self.partitioned(f, self.finding(f, whole.id, adverse[0]))
            part = f.w().items.of(whole.id).parts[1]
            f.o = part.obligation
            f.task = f.issue_for(f.o)
            f.result, f.x = f.submission(f.task, {"pkg/sub/u.py": "u = 7\n"}, slots=AUTHOR_SLOTS)
            self.assertIn(f.result["id"], f.admit(f.signed(f.task, [f.result])).admitted)
            y = f.x
            holder = f.w().items.holder(part.obligation.id)
            self.assertIsNone(holder.candidate_end, "a part's candidate under the whole split: no end 10")
            self.assertEqual(holder.pending.transformation, y)
            objection = self.objection(f, y)
            r, rerid = self.partitioned(f, self.finding(f, part.obligation.id, objection), parts=((("o2",), ("s1",)),))
            f.restore_carrier(saved)
            w, item = self.reading(f)
            self.assertEqual([(q.decision, q.replaces) for q in item.partitions],
                             [(rid, None), (rerid, part.obligation.id)])
            self.assertEqual(item.partition.decision, rerid, "the current split names the re-partition")
            self.assertEqual(item.route.route, f"partitioned:{rerid}")
            self.assert_partitioned(f, (END10, p, rid), checkpoints=(p, r - 1, r))
            self.assertIsNone(w.items.holder(part.obligation.id)._partitioned_at(r), "never a part's")
            # the owner, forced to see the re-partition alone (as after an R1 left only a retained part's re-split):
            # it is not a whole-item partition
            only = (item.partitions[1],)
            with mock.patch.object(ItemObligation, "partitions", property(lambda reading: only)):
                self.assertIsNone(item._partitioned_at(r))

    def test_a_contract_candidate_reads_no_partition(self):
        """``CONTRACT`` candidates share ``PendingReading`` but never take end 10: the hook is ``PendingReading``'s,
        which reads nothing (I12's ends are unchanged; ``ContractMember`` keeps its end 9 and end 4)."""

        self.assertIs(ContractCandidate._partitioned_at, PendingReading._partitioned_at)
        self.assertIsNot(ItemObligation._partitioned_at, PendingReading._partitioned_at)


class EndTenLater(Partitioned, TestCase):
    """Case 2: later heads keep the latch. Part integrations outside and inside ``Δ(X)``, a re-partition, an R1
    invalidation (SD-175 reopens the decision, ``X`` is not revived), completion and an R2 replacement."""

    def test_part_integrations_outside_and_inside_delta_x_keep_the_end(self):
        """Case (a)'s controls end at 9 and 3 (``SameKeyEnactment``); here ``X`` ended at ``p`` first. A racing whole
        integration after either part's is refused ``OBLIGATION_PREDICATE_UNMET`` and ``STALE_RETAINED``."""

        for files, accept in (({"design.md": "# Design\nby the part\n"}, None), ({"pkg/sub/u.py": "u = 7\n"}, "s1")):
            with self.subTest(files=sorted(files)), signed(NATIVE) as f:
                whole, (adverse,), saved = self.member(f)
                p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
                index = 0 if accept is None else 1
                k = self.part_work(f, f.w().items.of(whole.id).parts[index], files, accept)
                f.restore_carrier(saved)
                self.assertFalse(f.derive().j.same_work_content(f.x, k), "end 9's condition holds at k")
                self.assert_partitioned(f, (END10, p, rid), checkpoints=(p - 1, p, k - 1, k), route=f"partitioned:{rid}")
                self.race(f, {"OBLIGATION_PREDICATE_UNMET", "STALE_RETAINED"})
                self.assert_partitioned(f, (END10, p, rid))

    def test_an_r1_invalidation_keeps_the_end_and_revives_nothing(self):
        """The split invalidated before any part integration: ``partition is None``, the principal's decision is owed
        again (SD-175, C27 (a)), and ``X``, still inside the tightened scope, is not revived."""

        with signed(NATIVE) as f:
            whole, (a1, a2), saved = self.member(f, objections=2)
            p, rid = self.partitioned(f, self.finding(f, whole.id, a1))
            n = self.amend(f, self.finding(f, whole.id, a2), self.tightening(f))
            f.restore_carrier(saved)
            w, item = self.reading(f)
            self.assertEqual(item.partitions, ())
            self.assertIsNone(item.partition)
            decision = self.finding(f, whole.id, a1)
            self.assertEqual(item.route.route, f"COORDINATE:finding:{a1['id']}", "the decision reopens")
            self.assertIn(decision.id, {d.id for d in item.route.decisions})
            self.assertIsNone(item._end_at(item.enactments[-1], n), "no other end of X holds there: X is viable")
            self.assert_partitioned(f, (END10, p, rid), checkpoints=(p - 1, p, n - 1, n))

    def test_an_r1_invalidation_after_a_part_integration_keeps_the_retained_part_and_the_end(self):
        with signed(NATIVE) as f:
            whole, (a1, a2), saved = self.member(f, objections=2)
            p, rid = self.partitioned(f, self.finding(f, whole.id, a1))
            first = f.w().items.of(whole.id).parts[0]
            k = self.part_work(f, first, {"design.md": "# Design\nby the part\n"})
            f.restore_carrier(saved)
            self.assertEqual(f.w().items.of(whole.id).parts[0].discharge(), "DISCHARGED")
            n = self.amend(f, self.finding(f, whole.id, a2), self.tightening(f))
            w, item = self.reading(f)
            self.assertIsNone(item.partition)
            self.assertEqual([q.obligation.id for q in item.parts], [first.obligation.id], "C27 (a): retained")
            self.assert_partitioned(f, (END10, p, rid), checkpoints=(p, k, n - 1, n))

    def test_completion_takes_the_composite_to_discharge_without_reviving_x(self):
        """Both parts and an item-level review discharge the whole (§13.7); a further whole claim is refused
        ``OBLIGATION_DISCHARGED``, with the codes that also apply."""

        with signed(NATIVE) as f:
            whole, (adverse,), saved = self.member(f)
            p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
            self.part_work(f, f.w().items.of(whole.id).parts[0], {"design.md": "# Design\nby the part\n"})
            self.part_work(f, f.w().items.of(whole.id).parts[1], {"pkg/sub/u.py": "u = 7\n"}, "s1")
            f.restore_carrier(saved)
            w, item = self.reading(f)
            self.assertEqual(item.route.route, "item-level-review")
            review = record("REVIEW", target=item.item_level_target, outcome="PASS", actor=f.human(),
                            basis=[content(u, w.s.view.rev(u)) for u in ("design", "s1")])
            self.assertIn(review["id"], f.by_human(*attested(review)).admitted)
            w, item = self.reading(f)
            self.assertEqual(item.discharge(), "DISCHARGED")
            self.assertEqual(item.route.route, "discharged")
            self.assert_partitioned(f, (END10, p, rid))
            got = f.composed().admit(f.integrating_request())
            self.assertEqual(got.decision, "REJECT", got)
            self.assertIn("OBLIGATION_DISCHARGED", got.reasons)
            self.assert_partitioned(f, (END10, p, rid))

    def test_an_r2_replacement_keeps_the_old_obligation_gone(self):
        with signed(NATIVE) as f:
            whole, (a1, a2), saved = self.member(f, objections=2)
            p, rid = self.partitioned(f, self.finding(f, whole.id, a1))
            self.amend(f, self.finding(f, whole.id, a2),
                       self.plan_with(f, "Make the solver adaptive.", "Make the solver adaptive, by a new route."))
            f.restore_carrier(saved)
            w = f.w()
            self.assertIsNone(w.items.of(whole.id), "R2 derives another obligation (§10.4)")
            self.assertFalse(any(i.pending is not None and i.pending.transformation == f.x for i in w.items.all))
            self.assertEqual([o for o in w.obligations if o.target.get("transformation") == f.x], [])


class EndTenOrder(Partitioned, TestCase):
    """Case 3: a live freeze does not hide end 10; same-position ties keep the earlier ends' labels and select 10 over
    9; two whole partitions admitted in one entry record the smaller record id through real discovery."""

    def frozen_member(self, f, move):
        """``move``: ``None``, ``"standing"`` (an own-unit move under the freeze, still there at the lift) or
        ``"reverted"`` (the move's unit restored to its content in ``tree(B)`` before the partition and the lift)."""

        manifest = (f.product / ".ssds/manifest.toml").read_text()
        z, whole = self.integrated_z(f)
        adverse = self.objection(f, z)
        if move == "reverted":
            # Another item changes s1 before X's base, so the restored s1 is not the content Z's standing NO_PASS
            # judged: a passing review of that same content is vetoed (§5.10 (c), ``Judgments.vetoed``), so the
            # restoring integration would be refused OBLIGATION_PREDICATE_UNMET (its review term F in the trial)
            f.prepare_candidate("later", {"pkg/b.py": "b = 1\n"}); f.acceptance("s1", frame=f.frame())
            f.review(); f.publish_change()
        f.prepare(files={"pkg/a.py": "a = 3\n", ".ssds/manifest.toml": manifest.replace(HC, HC + H1_PART)})
        f.acceptance("s1", frame=f.frame()); f.acceptance("h", frame=f.frame()); f.review()
        c = challenge(dict(zip(("subject", "scope_id", "rev"), f.state().subject_triple("h"))), actor=f.human())
        self.assertIn(c["id"], f.by_human(c).admitted)
        self.assertEqual(f.frame().no_frame, "freeze")
        saved = f.saved_carrier()
        original = (f.product / "pkg/sub/u.py").read_text()
        if move:  # an own-unit move under the freeze: s1's pkg/sub/u.py, by another item; I1 does not read it there
            f.prepare_candidate("concurrent", {"pkg/sub/u.py": "u = 9\n"}); f.acceptance("s1", frame=f.frame())
            f.review(); f.publish_change(); f.restore_carrier(saved)
            frame = f.frame()
            self.assertEqual((frame.no_frame, frame.own_unit_moved), ("freeze", frozenset({"s1"})))
        if move == "reverted":  # the third item restores pkg/sub/u.py's bytes, under the same live freeze
            f.prepare_candidate("cut", {"pkg/sub/u.py": original}); f.acceptance("s1", frame=f.frame())
            f.review(); f.publish_change(); f.restore_carrier(saved)
            frame = f.frame()
            self.assertEqual((frame.no_frame, frame.own_unit_moved), ("freeze", frozenset()),
                             "restored: I2 compares the head with tree(B)")
        if move:
            self.assert_window(f)  # a freeze waits (C19): the move under it ended nothing
        p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
        self.assertEqual(f.frame().no_frame, "freeze", "the freeze is live at p")
        self.assert_partitioned(f, (END10, p, rid), checkpoints=(p - 1, p))
        lift = adjudication(c["id"], "DISMISSED", actor=f.human())
        self.assertIn(lift["id"], f.by_human(*attested(lift)).admitted)
        frame = f.frame()
        self.assertIsNone(frame.no_frame, "lifted")
        self.assertEqual(frame.own_unit_moved, frozenset({"s1"}) if move == "standing" else frozenset(),
                         "end 3's condition holds at the lift only with the standing move")
        self.assert_partitioned(f, (END10, p, rid), checkpoints=(p, f.last().position - 1))

    def test_a_partition_under_a_live_freeze_ends_x_and_the_lift_revives_nothing(self):
        """The lift with no own-unit move, and with one made under the freeze and still standing at the lift."""

        for move in (None, "standing"):
            with self.subTest(own_unit_move=move), \
                    signed(NATIVE, units=HC, files={"docs/h.md": SECTIONS}, modes={"h": NATIVE}) as f:
                self.frozen_member(f, move)

    def test_a_partition_under_a_live_freeze_after_a_reverted_own_unit_move_ends_x_and_the_lift_revives_nothing(self):
        """Case 3's reverted form (SD-278's distinction): an own-unit move admitted under the live freeze and restored
        before the partition, both by real integrations; the partition under the freeze ends ``X`` at ``p``, and the
        lift, which sees no own-unit move, revives nothing."""

        with signed(NATIVE, ("concurrent", "cut", "later"), units=HC, files={"docs/h.md": SECTIONS},
                    modes={"h": NATIVE}) as f:
            self.frozen_member(f, "reverted")

    def test_same_position_ties_keep_the_earlier_ends_and_select_10_over_9(self):
        """Forced at the owner at ``p`` (no natural same-entry tie of a records-only partition with these ends): a
        keyed end 4 and end 8 keep their labels and record keys; end 9's condition there yields end 10."""

        from ssds.derivation import trust

        with signed(NATIVE) as f:
            whole, (adverse,), _ = self.member(f)
            p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
            real4 = PendingReading._iteration_end
            with mock.patch.object(PendingReading, "_iteration_end",
                                   lambda r, latest, at: (END4, at, "acc") if at == p else real4(r, latest, at)):
                self.assertEqual(self.reading(f)[1].candidate_end, (END4, p, "acc"))
            real = trust.trust_roots

            def retired_at_p(entries):
                roots = real(entries)
                return replace(roots, retired={**roots.retired, "tie-key": ("", frozenset())}) \
                    if len(entries) > p else roots

            with mock.patch.object(PendingReading, "_issue_key", lambda r, result: ("tie-key", None)), \
                    mock.patch.object(trust, "trust_roots", retired_at_p):
                self.assertEqual(self.reading(f)[1].candidate_end, ("8 unbindable", p, None))
            with mock.patch.object(PendingReading, "_judged_content_moved", lambda r, x, at: at >= p):
                self.assertEqual(self.reading(f)[1].candidate_end, (END10, p, rid))

    def test_two_whole_partitions_in_one_entry_record_the_smaller_record_id(self):
        """Both counted and lint-valid, admitted in one entry, the larger record id supplied first: real ``_discover``
        returns them ascending by ``(position, record id)`` and the end records the first; reversing discovery's
        input changes nothing. The item's current ``partition`` names the last (provenance only)."""

        with signed(NATIVE) as f:
            whole, (a1, a2), _ = self.member(f, objections=2)
            d1, d2 = self.finding(f, whole.id, a1), self.finding(f, whole.id, a2)
            issued = f.issue_for(d1)
            first, objects = self.answer(f, d1, issued)
            second, more = self.answer(f, d2, issued, parts=((("o1",), ("s1",)), (("o2",), ("design",))))
            answers = sorted([first, second], key=lambda r: r["id"], reverse=True)
            result = f.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                   fields={"slots": {"claims": [{"claim": l3c.REF}]}}), issued)
            got = f.admit(f.signed(issued, [*answers, result], objects={**objects, **more}))
            self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
            p = got.position
            low, high = sorted(r["id"] for r in answers)
            _, item = self.reading(f)
            self.assertEqual([(q.position, q.decision) for q in item._discover((item,))], [(p, low), (p, high)])
            self.assertEqual(item.partition.decision, high)
            self.assert_partitioned(f, (END10, p, low), checkpoints=(p - 1, p))
            real = ItemObligation._record_partitions
            with mock.patch.object(ItemObligation, "_record_partitions", lambda r: list(reversed(real(r)))):
                self.assertEqual(self.reading(f)[1].candidate_end, (END10, p, low))


class EndTenConsumers(Partitioned, TestCase):
    """Case 4: the pending-only consumers derive positive work for ``X`` before ``p`` and none after, while part,
    other-candidate and admitted-head work continues, and a standing adverse answer keeps its routes."""

    def test_result_and_review_revalidations_before_p_are_absent_at_p(self):
        with signed(NATIVE) as f:
            z, whole = self.integrated_z(f)
            adverse = self.objection(f, z)
            f.task = f.issue_for(whole)
            f.result, f.x = f.submission(f.task, {"pkg/a.py": "a = 3\n"}, slots=AUTHOR_SLOTS)
            f.result = with_id({**f.result, "basis": [*f.result.get("basis", []),
                                                      content("design", f.derive().s.view.rev("design"))]})
            self.assertIn(f.result["id"], f.admit(f.signed(f.task, [f.result])).admitted)
            f.cand = f.result["target"]["candidate"]
            f.acceptance("s1", frame=f.frame())
            saved = f.saved_carrier()
            w, frame = f.w(), f.frame()
            basis = [content(f.item, w.s.view.rev(f.item)), content("design", w.s.view.rev("design"))]
            basis += [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
            review = record("REVIEW", target={"transformation": f.x}, outcome="PASS", actor=f.human(),
                            frame={"transformation": f.x}, basis=basis)
            self.assertIn(review["id"], f.by_human(*attested(review)).admitted)
            f.prepare_candidate("concurrent", {"design.md": "# Design\ncontext moved\n"})  # another work key
            f.review(); f.publish_change(); f.restore_carrier(saved)
            w, item = self.reading(f)
            self.assertIsNotNone(item.pending)
            wanted = {f.result["id"]: "READY", review["id"]: "WAITING"}
            found = {o.target["record"]: o for o in w.obligations if o.kind == "REVALIDATE"
                     and o.target.get("record") in wanted}
            self.assertEqual({r: w.readiness(o).state for r, o in found.items()}, wanted)
            self.assertIn(found[f.result["id"]].id, " ".join(w.readiness(found[review["id"]]).waiting_on))
            p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
            self.assert_partitioned(f, (END10, p, rid), checkpoints=(p - 1, p))

    def test_dispatcher_issues_no_whole_task_while_required_part_work_is_eligible(self):
        from ssds.content.git import commit_parents
        from ssds.dispatcher.schedule import ready

        with signed(NATIVE) as f:
            whole, (adverse,), _ = self.member(f)
            p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
            chain = read_chain(f.ledger, "demo")
            held = f.composed(set_ref=False).qualification(chain)
            issued = {t.obligation_id for t in ready(chain, f.trees, held, ancestry=f.graph,
                                                     parents=commit_parents(f.product))}
            parts = {q.obligation.id for q in f.w().items.of(whole.id).parts}
            self.assertNotIn(whole.id, issued, "no whole-item task")
            self.assertLessEqual(parts, issued, "the required parts are eligible")
            self.assertEqual(integration_due(f.w(), f.x).unmet[0], "pending", "no submission for X")

    def test_a_late_adverse_answer_keeps_review_x_refused_and_its_finding_route(self):
        """A human's never-lost ``NO_PASS`` of ``X`` admitted after ``p``: ``REVIEW(X)`` is kept as ``REFUSED`` (R47)
        and its record-keyed finding decision is owed beside the composite route; the end is unchanged."""

        with signed(NATIVE) as f:
            whole, (adverse,), _ = self.member(f, reviewed=False)
            p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
            late = self.objection(f, f.x)
            w, item = self.reading(f)
            (review_x,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": f.x}]
            self.assertEqual(w.discharge(review_x), "REFUSED")
            decision = self.finding(f, whole.id, late)
            self.assertIn(decision.id, {d.id for d in item.route.decisions}, "its finding route is owed")
            self.assertIn(decision.id, {o.id for o in w.obligations})
            self.assertEqual(item.route.route, f"partitioned:{rid}")
            self.assertEqual(item.candidate_end, (END10, p, rid))
            self.assertIsNone(item.pending)

    def test_frame_evidence_and_check_runs_stop_for_x_only(self):
        """The blocking consumer test: before ``p`` ``Workflow._frame_evidence`` derives ``X``'s frame evidence
        routes over a non-empty population, and ``CheckExecutor.runs`` selects ``X``'s missing runner-read checks
        with provider, key and budget conditions met (``held`` ``None``, ``READY``). From ``p`` neither selects
        ``X``, its population is ``None`` and the earlier run is no longer runnable; the admitted head's evidence
        routes stay, and a part's candidate is selected by both."""

        with checked() as f:
            ex = executor(f)
            f.item = "plan.work.item"
            f.o = next(i.obligation for i in f.w().items.all if i.unit == f.item)
            whole = f.o
            self.submitted(f, {"pkg/a.py": "a = 2\n"})
            self.assertEqual(f.by_runner(*checks(f)).decision, "ACCEPT")
            f.acceptance("s1", frame=f.frame()); f.review()
            got = f.submit(f.composed())
            self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
            git(f.product, "checkout", "-q", "--detach", f.head())
            adverse = self.objection(f, f.x)
            self.submitted(f, {"pkg/a.py": "a = 3\n"})
            f.acceptance("s1", frame=f.frame())
            x = f.x
            w, before = f.w(), ex.runs(f.derive())
            head_routes = {o.id for o in w.obligations if o.kind == "REALIZE" and "frame" not in o.target}
            self.assertTrue(head_routes, "admitted-head evidence routes")
            mine = [r for r in before if r.transformation == x]
            self.assertEqual(sorted((r.obligation, r.held, r.state) for r in mine), [("o1", None, "READY"),
                                                                                     ("o2", None, "READY")])
            routes = [o for o in w._frame_evidence() if o.target.get("frame") == destination(f, f.x)]
            self.assertTrue(routes, "a selectable frame evidence route for X")
            self.assertTrue(w.frame_evidence_population(x))
            p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
            support = f.derive()
            w = Workflow(support)
            self.assertEqual(w.items.of(whole.id).candidate_end, (END10, p, rid))
            self.assertIsNone(w.frame_evidence_population(x))
            self.assertEqual([o for o in w._frame_evidence()], [], "no pending candidate is left")
            self.assertEqual([r for r in ex.runs(support) if r.transformation == x], [])
            with self.assertRaisesRegex(ValueError, "no longer runnable"):
                ex.run(support, mine[0])
            self.assertEqual({o.id for o in w.obligations if o.kind == "REALIZE" and "frame" not in o.target},
                             head_routes, "admitted-head evidence work continues")
            part = w.items.of(whole.id).parts[1]
            f.o = part.obligation
            self.submitted(f, {"pkg/sub/u.py": "u = 7\n"})
            w, support = f.w(), f.derive()
            self.assertEqual([(r.obligation, r.held, r.state) for r in ex.runs(support) if r.transformation == f.x],
                             [("o2", None, "READY")], "a part's candidate keeps its check runs")
            self.assertTrue([o for o in w._frame_evidence() if o.target.get("frame") == destination(f, f.x)],
                            "and its frame evidence")
            self.assertTrue(w.frame_evidence_population(f.x))

    def submitted(self, f, files):
        f.task = f.issue_for(f.o)
        f.result, f.x = f.submission(f.task, files, slots=AUTHOR_SLOTS)
        self.assertIn(f.result["id"], f.admit(f.signed(f.task, [f.result])).admitted)
        f.cand = f.result["target"]["candidate"]


class EndTenLateResult(Partitioned, TestCase):
    """Case 5's late whole result (the coordinator's reading of SD-282): a whole task in flight across a valid
    partition admitted at ``q`` returns its result ``X2`` at ``a > q``; real signed Admission accepts it, and end 10
    latches at ``a`` on the partition's record, never at ``q`` and never by refusal."""

    def in_flight(self, f):
        """The realistic path: ``Z`` integrates, another item's change of ``Z``'s output makes the whole item's drift
        re-dispatch ``READY``, its task is issued then, and only afterwards are the objections admitted."""

        z, whole = self.integrated_z(f)
        f.prepare_candidate("concurrent", {"pkg/a.py": "a = 4\n"})
        f.acceptance("s1", frame=f.frame()); f.review(); f.publish_change()
        f.o, f.item = whole, "plan.work.item"
        w = f.w()
        self.assertEqual(w.items.of(whole.id).route.route, "re-dispatch", "drift (§10.4)")
        self.assertEqual(w.readiness(whole).state, "READY")
        task = f.issue_for(whole)
        self.assertEqual((task.envelope["obligation_id"], task.envelope["role"], task.envelope["issued_at_position"],
                          task.envelope["contract_revision"]),
                         (whole.id, "IMPLEMENTER", f.last().position,
                          {"unit": "plan.work.item", "rev": w.s.view.rev("plan.work.item")}))
        objections = (self.objection(f, z), self.objection(f, z, second=False))
        return whole, task, objections

    def returned(self, f, task):
        f.task = task
        f.result, f.x = f.submission(task, {"pkg/a.py": "a = 3\n"}, slots=AUTHOR_SLOTS)
        got = f.admit(f.signed(task, [f.result]))
        f.cand = f.result["target"]["candidate"]
        return got

    def test_a_late_whole_result_ends_at_its_own_admission(self):
        with signed(NATIVE) as f:
            whole, task, (a1, a2) = self.in_flight(f)
            q, rid = self.partitioned(f, self.finding(f, whole.id, a1))
            got = self.returned(f, task)
            self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
            self.assertIn(f.result["id"], got.admitted, "the result is retained")
            a = got.position
            self.assertGreater(a, q)
            self.assertTrue(f.derive().j.same_work_content(f.x, a))
            self.assertEqual(f.frame().own_unit_moved, frozenset(), "viable: no end 3 or 9 can mask end 10")
            self.assert_partitioned(f, (END10, a, rid), checkpoints=(q, a - 1, a), route=f"partitioned:{rid}")
            earlier = Workflow.historical(f.derive().s.h, a - 1).items.of(whole.id)
            self.assertNotEqual(earlier.enactments[-1].transformation, f.x)
            self.assertIsNone(earlier.candidate_end, "no end for X2 before its admission")
            w, item = self.reading(f)
            self.assertEqual([q_.share[3] for q_ in item.parts], [("design",), ("s1",)])
            with mock.patch.object(PendingReading, "_judged_content_moved", lambda r, x, at: at >= a):
                self.assertEqual(self.reading(f)[1].candidate_end, (END10, a, rid), "a tie with end 9 selects 10")
            n = self.amend(f, self.finding(f, whole.id, a2), self.tightening(f))
            self.assertIsNone(f.w().items.of(whole.id).partition)
            self.assert_partitioned(f, (END10, a, rid), checkpoints=(a, n - 1, n))

    def test_two_whole_partitions_at_different_positions_and_a_part_integration(self):
        """N2: with two whole partitions in force at ``q1 < q2``, end 10 records the earlier one's record while the
        item's current ``partition`` names the later; a later part integration keeps the complete tuple."""

        with signed(NATIVE) as f:
            whole, task, (a1, a2) = self.in_flight(f)
            q1, first = self.partitioned(f, self.finding(f, whole.id, a1))
            q2, later = self.partitioned(f, self.finding(f, whole.id, a2))
            got = self.returned(f, task)
            self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
            a = got.position
            saved = f.saved_carrier()
            _, item = self.reading(f)
            self.assertEqual(item.partition.decision, later)
            self.assert_partitioned(f, (END10, a, first), checkpoints=(q2, a - 1, a))
            part = next(q for q in item.parts if q.share[0] == later and q.share[3] == ("design",))
            k = self.part_work(f, part, {"design.md": "# Design\nby the part\n"})
            f.restore_carrier(saved)
            self.assert_partitioned(f, (END10, a, first), checkpoints=(a, k - 1, k))

    def test_a_partition_invalidated_before_admission_does_not_end_x(self):
        """The pre-``a`` invalidation control: the split, invalidated by an R1 before the result's admission, was
        once valid but is not in force at ``a``; ``X2`` (its task issued under the amended contract) is pending."""

        with signed(NATIVE) as f:
            whole, task, (a1, a2) = self.in_flight(f)
            q, rid = self.partitioned(f, self.finding(f, whole.id, a1))
            self.amend(f, self.finding(f, whole.id, a2), self.tightening(f))
            self.assertIsNone(f.w().items.of(whole.id).partition)
            got = self.returned(f, f.issue_for(whole))
            self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
            a = got.position
            self.assert_window(f, checkpoints=(q, a - 1, a))


class EndTenFrozenSystems(Partitioned, TestCase):
    """``ssds-rules/1`` to ``/3`` are frozen (7a-R1, SD-229): no end 10. Their partitions keep the as-built window
    (``X`` pending, the route ``partitioned:<record>``, integration refused on the composite predicate); ``/4`` is the
    paired control. N1: a ``/4`` whole result on an item partitioned under ``/3`` keeps the old window too."""

    def pinned(self, system):
        class Pin(CutoverFixture):
            SYSTEM = system
            FOLLOWUPS = ("concurrent",)
            AUTHOR_SCOPE = SCOPE
            BLOCK = author_block("work", scope=SCOPE)
            MODES = {**CutoverFixture.MODES, "s1": NATIVE}
        f = Pin("runTest")
        self.addCleanup(f.doCleanups)
        f.setUp()
        f.prepare_candidate("item", {"pkg/a.py": "a = 2\n"}); f.acceptance("s1", frame=f.frame()); f.review()
        whole, z = f.o, f.x
        got = f.submit(f.composed())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        git(f.product, "checkout", "-q", "--detach", f.head())
        adverse = self.objection(f, z)
        f.prepare_candidate("item", {"pkg/a.py": "a = 3\n"}); f.acceptance("s1", frame=f.frame()); f.review()
        p, rid = self.partitioned(f, self.finding(f, whole.id, adverse))
        return f, p, rid

    def test_frozen_systems_keep_the_window(self):
        for system in ("ssds-rules/1", "ssds-rules/2", "ssds-rules/3"):
            with self.subTest(system=system):
                f, p, rid = self.pinned(system)
                self.assert_window(f, checkpoints=(p,))
                _, item = self.reading(f)
                self.assertEqual(item.route.route, f"partitioned:{rid}")
                unmet = integration_due(f.w(), f.x).unmet
                self.assertIn("predicate", unmet, "the composite predicate: refused OBLIGATION_PREDICATE_UNMET")
                self.assertNotIn("pending", unmet)

    def test_cutover_ruleset_control(self):
        f, p, rid = self.pinned(FOUR)
        self.assert_partitioned(f, (END10, p, rid), route=f"partitioned:{rid}")

    def test_n1_a_whole_result_on_an_item_partitioned_under_3_keeps_the_window(self):
        """N1, pinned at the owner (no ruleset adoption is built): the partition's position reads ``/3`` and a later
        position ``/4``; the earlier partition is not read as a ``/4`` event, so the old window is kept."""

        from ssds.derivation.history import History

        f, p, rid = self.pinned(FOUR)
        self.assertEqual(f.by_human(with_id({**requests.finding(units=("design",)), "actor": f.human()})).decision,
                         "ACCEPT")
        n = f.last().position
        self.assertGreater(n, p)
        _, item = self.reading(f)
        self.assertEqual(item._partitioned_at(n), (END10, n, rid), "the control: both under /4")
        real = History.ruleset
        with mock.patch.object(History, "ruleset",
                               lambda h, k: {**real(h, k), "system": "ssds-rules/3"} if k <= p else real(h, k)):
            _, item = self.reading(f)
            self.assertIsNone(item._partitioned_at(n))
