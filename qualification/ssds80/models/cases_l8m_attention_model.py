"""Illustrative proposals, with challenge cases distinct from runtime tests."""

from dataclasses import replace
import unittest

from l8m_attention_model import Attention, Decision, Successor, admission, replay


class ProposedAttention(unittest.TestCase):
    def test_an_actual_human_question_floor_needs_an_answer_and_identity(self):
        attention = Attention("a", "report-question", floor=True, report="r")
        ack = Decision("a", "ACKNOWLEDGE", report_identity="r")
        self.assertEqual(admission(attention, ack, {}, {}), "RECORD")
        answer = replace(ack, outcome="ANSWER", evidence=True)
        self.assertEqual(admission(attention, answer, {}, {}), "CLOSE")
        for bad in (replace(answer, evidence=False), replace(answer, report_identity=None),
                    replace(answer, target="other"), replace(answer, human=False)):
            self.assertEqual(admission(attention, bad, {}, {}), "REFUSE")
        redirect = replace(ack, outcome="REDIRECT", successor="b")
        self.assertEqual(admission(attention, redirect, {"b": Successor(frozenset({"a"}), True, True)}, {}), "REFUSE")

    def test_loss_reopens_only_active_original_attention(self):
        attention = Attention("notice", "plan-notice", floor=True)
        ack = Decision("notice", "ACKNOWLEDGE")
        self.assertEqual(admission(attention, ack, {}, {}), "CLOSE")
        self.assertEqual(replay(attention, ack, {}), "CLOSED")
        self.assertEqual(replay(attention, replace(ack, in_force=False), {}), "OPEN")
        self.assertEqual(replay(replace(attention, active=False), ack, {}), "INACTIVE")
        self.assertEqual(replay(replace(attention, identity="next-episode"), ack, {}), "OPEN")

    def test_redirect_admission_and_later_lapse_are_distinct(self):
        attention = Attention("a", "report-notice", report="r")
        redirect = Decision("a", "REDIRECT", report_identity="r", successor="b")
        successor = Successor(frozenset({"a"}), current=True, qualified=True)
        self.assertEqual(admission(attention, redirect, {"b": successor}, {}), "CLOSE")
        self.assertEqual(admission(attention, redirect, {}, {}), "REFUSE")
        self.assertEqual(admission(attention, redirect, {"b": successor}, {"b": "c", "c": "a"}), "REFUSE")
        dormant = {"b": replace(successor, current=False)}
        self.assertEqual(admission(attention, redirect, dormant, {}), "REFUSE")
        self.assertEqual(replay(attention, redirect, dormant), "OPEN")
        self.assertEqual(replay(attention, redirect, {"b": replace(successor, current=False, covered=True)}), "CLOSED")

    def test_intake_directions_only_record_while_the_wait_holds(self):
        for kind in ("intake-fe", "intake-budget", "waiting-judge", "integrity"):
            attention = Attention(f"wait-{kind}", kind, floor=True)
            answer = Decision(attention.identity, "ANSWER", evidence=True)
            self.assertEqual(admission(attention, answer, {}, {}), "RECORD")
            self.assertEqual(replay(attention, None, {}), "OPEN")

    def test_moot_requires_changed_live_report_identity_and_evidence(self):
        attention = Attention("a", "report-notice", report="r", target_changed=True)
        moot = Decision("a", "MOOT", report_identity="r", evidence=True)
        self.assertEqual(admission(attention, moot, {}, {}), "CLOSE")
        self.assertEqual(admission(replace(attention, target_changed=False), moot, {}, {}), "REFUSE")
        self.assertEqual(admission(replace(attention, active=False), moot, {}, {}), "REFUSE")

    def test_a_chain_notification_does_not_answer_its_coordination(self):
        notice = Attention("notification", "held-chain-notice")
        ack = Decision("notification", "ACKNOWLEDGE")
        self.assertEqual(admission(notice, ack, {}, {}), "CLOSE")
        self.assertEqual(admission(replace(notice, identity="coordination"), ack, {}, {}), "REFUSE")


if __name__ == "__main__":
    unittest.main()
