"""Signed non-native unit transitions on the shared fixture ruleset."""

from dataclasses import replace

from ssds.admission.engine import integration_frame
from ssds.admission.request import EntryInvalid
from ssds.derivation.history import History
from ssds.ledger.read import L8KN_RULESET, read_chain, with_id

from ._fixtures import record, sshsig
from ._scenario import attested, content, on_record
from .test_gate_lift_l8i_integration import LEGACY, NESTED, UNGOVERNED, LegacyReleaseCarrier, author_block
from . import test_gate_lift_l8k_subject_transition as subject_transition

DESTINATION_MODE = {"mode": "LEGACY", "protocol": "7.1.0"}
DESTINATION = """
[[unit]]
id = "s2"
kind = "D3"
role = "composite"
scope = [{ file = "theory.md" }]
"""
INITIAL = NESTED + DESTINATION
MOVED = INITIAL.replace('scope = [{ prefix = "pkg/" }]', 'scope = [{ file = "pkg/a.py" }]').replace(
    'part_of = "s1"', 'part_of = "s2"').replace(
    'scope = [{ file = "theory.md" }]', 'scope = [{ file = "theory.md" }, { prefix = "pkg/sub/" }]')


class SignedUnitMove(LegacyReleaseCarrier):
    SYSTEM = L8KN_RULESET
    INITIAL = INITIAL
    MODES = {"*": UNGOVERNED, "plan.work": {"mode": "NATIVE", "ruleset": L8KN_RULESET},
             "s1": LEGACY, "s2": DESTINATION_MODE}
    FOLLOWUPS = ()
    AUTHOR_SCOPE = '["ssds.manifest","s1","s2","design"]'
    BLOCK = author_block("work", scope=AUTHOR_SCOPE)

    def setUp(self):
        super().setUp()
        self.admission = replace(self.admission, lifecycle_kinds=self.admission.lifecycle_kinds | {"MODE_TRANSITION"})

    def transition(self, uid, release=None, *, modes=(LEGACY, DESTINATION_MODE), transformation=None):
        basis = [on_record(release, mode="identity")] if release else []
        approval = record("MODE_TRANSITION", target=None, actor=self.human(), basis=basis,
                          frame={"transformation": transformation or self.x},
                          fields={"unit": uid, "from": modes[0], "to": modes[1]})
        approval = with_id({**approval, "recorded_at": f"2026-01-01T00:00:{self.last().position:02d}Z"})
        signature = sshsig(self.private, self.admission.lifecycle_message(approval))
        return self.admission.admit_lifecycle(approval, signature, self.head())

    def test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier(self):
        frame, _ = self.prepare_change("item", INITIAL, MOVED)
        self.assertEqual(frame.structure.subj("u"), "s2")
        self.assertEqual(frame.structural.mode_moves[0]["p"].members, ("p", "u"))
        self.review()
        self.assertIn("enactment", self.due().unmet)
        self.assert_enactment_missing()
        self.assertIsNone(self.last().entry["admission"]["integrates"])
        self.assertEqual(self.state().view.structure.subj("u"), "s1")
        with self.assertRaisesRegex(EntryInvalid, "names one release"):
            self.transition("p")
        wrong = self.release("u")
        with self.assertRaisesRegex(EntryInvalid, "exact moved unit"):
            self.transition("p", wrong)
        released = self.release("p")
        with self.assertRaisesRegex(EntryInvalid, "does not have a legal crossing"):
            self.transition("u", released)
        with self.assertRaisesRegex(EntryInvalid, "do not match the exact carrier"):
            self.transition("p", released, modes=(LEGACY, UNGOVERNED))
        approval_position = self.transition("p", released)
        self.assertEqual(self.state().view.structure.subj("u"), "s1")
        with self.assertRaisesRegex(EntryInvalid, "already approves this carrier root"):
            self.transition("p", released)
        self.assertNotIn("enactment", self.due().unmet)
        integrated = self.publish_change()
        self.assertEqual(self.state().view.structure.subj("u"), "s2")
        self.assertEqual(self.derive().acceptances("s2"), [])
        chain = read_chain(self.ledger, "demo")
        cold = History(chain, self.trees, ancestry=self.admission.ancestry, parents=self.admission.parents)
        warm = History(chain, self.trees, cold.checkpoint(approval_position),
                       ancestry=self.admission.ancestry, parents=self.admission.parents)
        for history in (cold, warm):
            self.assertEqual(history.view(approval_position).structure.subj("u"), "s1")
            self.assertEqual(history.view(integrated).structure.subj("u"), "s2")
            self.assertNotIn("u", history.modes(integrated))




class SignedRebasedMove(SignedUnitMove):
    FOLLOWUPS = ("concurrent",)
    test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier = None

    def test_unrelated_integration_preserves_the_approved_exact_move(self):
        self.prepare_change("item", INITIAL, MOVED)
        self.review()
        self.transition("p", self.release("p"))
        original = self.item, self.o, self.task, self.result, self.x, self.cand
        self.prepare_candidate("concurrent", {"design.md": "# Design\n\nConcurrent edit.\n"})
        self.review()
        self.publish_change()
        self.item, self.o, self.task, self.result, self.x, self.cand = original

        final = integration_frame(self.cand, self.workflow().d)
        self.assertEqual(final.x.rebases, self.x)
        self.assertTrue(self.due().due, self.due())
        merged = self.publish_change(integrates=final.x.id)
        self.assertEqual(self.state().h.rebased(final.x.id, merged), self.x)
        self.assertEqual(self.state().view.structure.subj("u"), "s2")


    def test_changed_moved_span_cannot_use_the_pre_rebase_approval(self):
        self.prepare_change("item", INITIAL, MOVED)
        self.review()
        self.transition("p", self.release("p"))
        original = self.item, self.o, self.task, self.result, self.x, self.cand
        self.prepare_candidate("concurrent", {"pkg/sub/u.py": "u = 222222\n"})
        self.review()
        self.publish_change()
        self.item, self.o, self.task, self.result, self.x, self.cand = original

        final = integration_frame(self.cand, self.workflow().d)
        self.assertEqual(final.x.rebases, self.x)
        self.assertIn("enactment", self.due().unmet)
        self.assert_enactment_missing()
        self.assertEqual(self.state().view.structure.subj("u"), "s1")


class UnsignedMoveGeometry(SignedUnitMove):
    test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier = None

    def assert_no_retained_move_identity(self):
        """PG12-Q Q13 H-12 (L8k: the identity of the mover; shared activation): the submitted carrier's finding
        itself (``StructuralOwner._release_and_modes``), no frame, and the Dispatcher waiting on the frame alone."""

        frame = self.frame()
        found = [f for f in frame.structural.findings if (f.code, f.unit) == ("STRUCT_MODE_MIXED", "ssds.manifest")]
        self.assertEqual(len(found), 1, frame.structural.findings)
        self.assertTrue(found[0].detail.startswith("cross-mode bytes at "), found[0].detail)
        self.assertTrue(found[0].detail.endswith(" lack a retained move identity"), found[0].detail)
        self.assertIs(frame.exists, False)
        # the table's literal ``due().unmet == ("frame",)`` differs: the carrier with no frame is no item's pending
        # candidate either, so ``("pending", "frame")`` (finding cell
        # test_gate_lift_l9g_group7::Section19Findings::test_no_frame_carriers_wait_on_the_frame_alone)
        self.assertIn("frame", self.due().unmet)

    def test_replacement_unit_cannot_bypass_exact_legacy_move_identity(self):
        renamed = MOVED.replace('id = "p"', 'id = "replacement"').replace('part_of = "p"', 'part_of = "replacement"')
        current = (self.product / ".ssds/manifest.toml").read_text()
        with self.assertRaisesRegex(AssertionError, "lack a retained move identity"):
            self.prepare_candidate("item", {".ssds/manifest.toml": current.replace(INITIAL, renamed)})
        self.assert_no_retained_move_identity()


class UnsignedMoveIntoLegacy(UnsignedMoveGeometry):
    MODES = {**SignedUnitMove.MODES, "s1": UNGOVERNED}
    test_replacement_unit_cannot_bypass_exact_legacy_move_identity = None

    def test_entire_replacement_subtree_cannot_bypass_transition(self):
        renamed = MOVED.replace('id = "p"', 'id = "replacement"').replace(
            'part_of = "p"', 'part_of = "replacement"').replace('id = "u"', 'id = "replacement.child"')
        current = (self.product / ".ssds/manifest.toml").read_text()
        with self.assertRaisesRegex(AssertionError, "lack a retained move identity"):
            self.prepare_candidate("item", {".ssds/manifest.toml": current.replace(INITIAL, renamed)})
        self.assert_no_retained_move_identity()


class EndedCarrier(SignedUnitMove):
    test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier = None

    def test_ended_enactment_cannot_receive_a_new_approval(self):
        frame, _ = self.prepare_change("item", INITIAL, MOVED)
        basis = [content(self.item, self.state().view.rev(self.item))]
        basis.extend(content(unit, frame.candidate_rev(unit)) for unit in sorted(frame.changed))
        verdict = record("REVIEW", target={"transformation": self.x}, outcome="NO_PASS", actor=self.human(),
                         frame={"transformation": self.x}, basis=basis)
        self.assertIn(verdict["id"], self.by_human(*attested(verdict)).admitted)
        self.assertIsNone(self.workflow().items.of(self.o.id).pending)
        released = self.release("p")
        with self.assertRaisesRegex(EntryInvalid, "no longer pending"):
            self.transition("p", released)


class NativeReplacement(UnsignedMoveIntoLegacy):
    MODES = {**SignedUnitMove.MODES, "s1": {"mode": "NATIVE", "ruleset": L8KN_RULESET}, "s2": UNGOVERNED}


class UngovernedSourceMove(SignedUnitMove):
    MODES = {**SignedUnitMove.MODES, "s1": UNGOVERNED}
    test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier = None

    def test_ungoverned_move_requires_transition_and_no_legacy_release(self):
        self.prepare_change("item", INITIAL, MOVED)
        self.review()
        self.assert_enactment_missing()
        self.transition("p", modes=(UNGOVERNED, DESTINATION_MODE))
        self.assertTrue(self.due().due, self.due())
        self.publish_change()
        self.assertEqual(self.state().view.structure.subj("u"), "s2")
        self.assertEqual(self.state().mode_spec("s2"), DESTINATION_MODE)


class CompromisedUnitApproval(SignedUnitMove):
    test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier = None

    def test_compromise_at_approval_position_withholds_an_otherwise_ready_move(self):
        self.prepare_change("item", INITIAL, MOVED)
        self.review()
        approved = self.transition("p", self.release("p"))
        self.assertTrue(self.due().due, self.due())
        self.lifecycle("COMPROMISED", {"role": "HUMAN", "id": self.human(), "public_key": self.public},
                       from_position=approved)
        self.assert_enactment_missing()
        self.assertEqual(self.state().view.structure.subj("u"), "s1")


class DisappearingCrossing(SignedUnitMove):
    test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier = None

    def extra_policy(self):
        return super().extra_policy() + f'"7.1.0" = "{self.human()}"\n'

    def test_signed_crossing_that_disappears_is_refused(self):
        self.assert_changed_destination_refused(LEGACY)

    def test_signed_crossing_to_a_different_destination_mode_is_refused(self):
        self.assert_changed_destination_refused(UNGOVERNED)

    def assert_changed_destination_refused(self, destination_mode):
        self.prepare_change("item", INITIAL, MOVED)
        self.review()
        self.transition("p", self.release("p"))
        self.assertTrue(self.due().due, self.due())
        release = self.release("s2")
        subject_transition.WholeSubjectTransition.transition(self, "s2", destination_mode, release)
        self.assertEqual(self.state().mode_spec("s2"), destination_mode)
        final = integration_frame(self.cand, self.workflow().d)
        self.assertEqual(set(final.structural.mode_moves[0]), {"p"} if destination_mode != LEGACY else set())
        self.assertTrue(self.due().due, self.due())
        previous = self.head()

        refused = self.composed().admit(self.integrating_request())

        self.assertEqual(refused.reasons, ("REF_TARGET",), refused)
        self.assertEqual(refused.decision, "REJECT")
        self.assertEqual(self.last().entry["admission"]["integrates"], self.x)
        self.assertEqual(self.head(), previous)
        self.assertIsNone(self.workflow().items.of(self.o.id).pending)


class RecurringMoveEffect(UngovernedSourceMove):
    FOLLOWUPS = ("concurrent", "restore")
    test_ungoverned_move_requires_transition_and_no_legacy_release = None

    def test_return_to_first_effect_restores_only_its_approval(self):
        self.prepare_change("item", INITIAL, MOVED)
        self.review()
        modes = (UNGOVERNED, DESTINATION_MODE)
        self.transition("p", modes=modes)
        original = self.item, self.o, self.task, self.result, self.x, self.cand
        source = (self.product / "pkg/sub/u.py").read_text()

        for item, content_ in (("concurrent", "u = 222222\n"), ("restore", source)):
            self.prepare_candidate(item, {"pkg/sub/u.py": content_})
            self.review()
            self.publish_change()
            self.item, self.o, self.task, self.result, self.x, self.cand = original
            if item == "concurrent":
                self.assertIn("enactment", self.due().unmet)
                self.transition("p", modes=modes)

        final = integration_frame(self.cand, self.workflow().d)
        self.assertTrue(self.due().due, self.due())
        # PG12-Q Q13 H-10: exactly one applicable approval matches (more than one would be REF_TARGET)
        from ssds.derivation.mode_moves import move_approval_code

        self.assertIsNone(move_approval_code(self.workflow().d, final))
        self.publish_change(integrates=final.x.id)
        self.assertEqual(self.state().view.structure.subj("u"), "s2")

    def test_second_only_approval_does_not_enact_the_restored_effect(self):
        """PG12-Q Q13 H-10 ``second_only`` (L8k: "Re-validate original carrier effect"): with no approval of the
        first effect, an approval signed after the concurrent change (on the changed effect) does not enact the
        carrier once the first effect is restored."""

        self.prepare_change("item", INITIAL, MOVED)
        self.review()
        modes = (UNGOVERNED, DESTINATION_MODE)
        original = self.item, self.o, self.task, self.result, self.x, self.cand
        source = (self.product / "pkg/sub/u.py").read_text()
        for item, content_ in (("concurrent", "u = 222222\n"), ("restore", source)):
            self.prepare_candidate(item, {"pkg/sub/u.py": content_})
            self.review()
            self.publish_change()
            self.item, self.o, self.task, self.result, self.x, self.cand = original
            if item == "concurrent":
                self.transition("p", modes=modes)
        self.assertIn("enactment", self.due().unmet)
        self.assert_enactment_missing()
