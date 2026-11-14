"""Executable cases for the proposed L8m Stage S attention effects."""

from dataclasses import replace
import unittest

from l8m_attention_model import Attention, Decision, Successor, effect


class ProposedAttention(unittest.TestCase):
    def test_question_requires_an_answer_and_explicit_report_identity(self):
        question = Attention("a", needs_answer=True, report="report")
        seen = Decision("a", "ACKNOWLEDGE", report_identity="report")
        self.assertEqual(effect(question, seen, {}), "OPEN")
        answer = replace(seen, outcome="ANSWER", reason="Proceed using the admitted specification.")
        self.assertEqual(effect(question, answer, {}), "CLOSED")
        self.assertEqual(effect(question, replace(answer, report_identity=None), {}), "REFUSE")
        self.assertEqual(effect(question, replace(answer, target="other"), {}), "REFUSE")
        self.assertEqual(effect(question, replace(answer, human=False), {}), "REFUSE")

    def test_acknowledgment_can_close_notice_without_unblocking_work(self):
        floor = Attention("floor", needs_answer=False, floor=True)
        self.assertEqual(effect(floor, Decision("floor", "ACKNOWLEDGE"), {}), "CLOSED")
        self.assertTrue(floor.blocked)
        self.assertEqual(effect(floor, Decision("floor", "REDIRECT", successor="b"),
                                {"b": Successor(frozenset({"floor"}), current=True, qualified=True)}), "REFUSE")

    def test_lost_answer_reopens_original_attention(self):
        pending = Attention("a", needs_answer=True)
        answer = Decision("a", "ANSWER", reason="Recover the missing base first.")
        self.assertEqual(effect(pending, answer, {}), "CLOSED")
        self.assertEqual(effect(pending, replace(answer, in_force=False), {}), "OPEN")
        self.assertTrue(pending.blocked)

    def test_redirect_needs_a_live_qualified_exact_successor_without_cycle(self):
        pending = Attention("a", needs_answer=True)
        redirect = Decision("a", "REDIRECT", successor="b")
        successor = Successor(frozenset({"a"}), current=True, qualified=True)
        self.assertEqual(effect(pending, redirect, {"b": successor}), "CLOSED")
        self.assertEqual(effect(pending, redirect, {}), "REFUSE")
        self.assertEqual(effect(pending, redirect, {"b": replace(successor, current=False)}), "OPEN")
        self.assertEqual(effect(pending, redirect, {"b": replace(successor, qualified=False)}), "REFUSE")
        self.assertEqual(effect(pending, redirect, {"b": replace(successor, reaches_back=True)}), "REFUSE")
        self.assertEqual(effect(pending, redirect, {"b": replace(successor, matters=frozenset({"unrelated"}))}), "REFUSE")

    def test_moot_needs_an_ended_report_trigger_and_cannot_waive_floor(self):
        report = Attention("a", needs_answer=True, report="x", triggered=False)
        moot = Decision("a", "MOOT", report_identity="x", reason="The target has retired.")
        self.assertEqual(effect(report, moot, {}), "CLOSED")
        self.assertEqual(effect(replace(report, triggered=True), moot, {}), "REFUSE")
        self.assertEqual(effect(replace(report, floor=True), moot, {}), "REFUSE")


if __name__ == "__main__":
    unittest.main()
