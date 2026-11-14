"""Signed whole-subject release consumption through Admission and cold/warm replay."""

from dataclasses import replace

from ssds.admission.request import EntryInvalid
from ssds.derivation.history import History
from ssds.ledger.read import L8KN_RULESET, read_chain, with_id

from ._fixtures import record, sshsig
from ._scenario import on_record
from .test_gate_lift_l8i_integration import (
    LEGACY, NESTED, PROMOTED, UNGOVERNED, LegacyReleaseCarrier,
)

OTHER_LEGACY = {"mode": "LEGACY", "protocol": "7.1.0"}


class WholeSubjectTransition(LegacyReleaseCarrier):
    SYSTEM = L8KN_RULESET
    MODES = {"*": UNGOVERNED, "s1": LEGACY, "plan.work": {"mode": "NATIVE", "ruleset": L8KN_RULESET}}

    def setUp(self):
        super().setUp()
        self.admission = replace(self.admission, lifecycle_kinds=self.admission.lifecycle_kinds | {"MODE_TRANSITION"})

    def extra_policy(self):
        return super().extra_policy() + f'"7.1.0" = "{self.human()}"\n'

    def transition(self, subject, mode, release=None, *, basis=None):
        if basis is None:
            basis = [on_record(release, mode="identity")] if release else []
        record_ = record("MODE_TRANSITION", target=None, actor=self.human(), basis=basis,
                         fields={"subject": subject, "mode": mode})
        record_ = with_id({**record_, "recorded_at": f"2026-01-01T00:00:{self.last().position:02d}Z"})
        signature = sshsig(self.private, self.admission.lifecycle_message(record_))
        return self.admission.admit_lifecycle(record_, signature, self.head())

    def test_direct_proof_changes_protocol_and_leaves_only_with_fresh_approval(self):
        before = self.last().position
        with self.assertRaisesRegex(EntryInvalid, "names one LEGACY_RELEASE"):
            self.transition("s1", OTHER_LEGACY)
        self.assertEqual(self.last().position, before)
        part = self.release("p")
        with self.assertRaisesRegex(EntryInvalid, "exact legacy protocol, tenure and scope"):
            self.transition("s1", OTHER_LEGACY, part)
        whole = self.release("s1")
        with self.assertRaisesRegex(EntryInvalid, "names one LEGACY_RELEASE"):
            self.transition("s1", OTHER_LEGACY, basis=[on_record(whole)])
        switch = self.transition("s1", OTHER_LEGACY, whole)
        self.assert_held_mode("s1", OTHER_LEGACY)
        self.assertEqual(self.state().tenure("s1"), switch)
        with self.assertRaisesRegex(EntryInvalid, "exact legacy protocol, tenure and scope"):
            self.transition("s1", UNGOVERNED, whole)
        renewed = self.release("s1")
        stopped = self.transition("s1", UNGOVERNED, renewed)
        self.assert_held_mode("s1", UNGOVERNED)
        returned = self.transition("s1", LEGACY)
        with self.assertRaisesRegex(EntryInvalid, "exact legacy protocol, tenure and scope"):
            self.transition("s1", UNGOVERNED, whole)

        chain = read_chain(self.ledger, "demo")
        cold = History(chain, self.trees, ancestry=self.admission.ancestry, parents=self.admission.parents)
        cached = History(chain, self.trees, cold.checkpoint(switch),
                         ancestry=self.admission.ancestry, parents=self.admission.parents)
        for history in (cold, cached):
            self.assertEqual(history.mode(switch, "s1"), OTHER_LEGACY)
            self.assertEqual(history.mode(stopped, "s1"), UNGOVERNED)
            self.assertEqual(history.mode(returned, "s1"), LEGACY)

    def test_release_can_be_carried_through_actual_signed_promotion(self):
        parent = self.acceptance("s1", legacy=True)
        release = self.release("p")
        frame, _ = self.prepare_change("item", NESTED, PROMOTED)
        self.review()
        self.acceptance("p", frame=frame, basis=[*self.source_basis(parent), on_record(release, mode="identity")])
        promotion = self.publish_change()
        self.assert_held_mode("p", LEGACY)
        departure = self.transition("p", UNGOVERNED, release)
        self.assert_held_mode("p", UNGOVERNED)
        self.assert_held_mode("s1", LEGACY)

        chain = read_chain(self.ledger, "demo")
        cold = History(chain, self.trees, ancestry=self.admission.ancestry, parents=self.admission.parents)
        warm = History(chain, self.trees, cold.checkpoint(promotion),
                       ancestry=self.admission.ancestry, parents=self.admission.parents)
        for history in (cold, warm):
            self.assertEqual(history.mode(promotion, "p"), LEGACY)
            self.assertEqual(history.mode(departure, "p"), UNGOVERNED)
