"""Gate-lift plan L6b: the fence attention and its decision (plan §4.8, R80, R81; catalogue §15, §15.4, §22.3;
integration design I10, "one event, one decision").

Hand-built ledgers, as L6a's: integrations stay gated until L7.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation import Workflow
from ssds.derivation.reports import Reports

from ._scenario import judgment
from .test_gate_lift_l6a import integrated


def decide(sc, attention: str, outcome: str) -> dict:
    rec = judgment("HUMAN_DECISION", {"obligation": attention}, outcome)
    sc.admit(rec)
    return rec


class FenceAttention(unittest.TestCase):
    def state(self, sc, ancestry=None):
        w = Workflow(sc.derive(ancestry=ancestry))
        return w, Reports(w)

    def attentions(self, w) -> list:
        return [o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and "fence" in o.target]

    def test_raised_at_the_first_fence_one_per_admission(self) -> None:
        """§15: "raised when the fence is admitted"; one per ``n`` across a chain (R80)."""

        sc, n = integrated()
        w, _ = self.state(sc)
        self.assertEqual(self.attentions(w), [])
        sc.fence(n)
        sc.fence(n, fences=2)
        w, r = self.state(sc)
        (o,) = self.attentions(w)
        self.assertEqual(o.target, {"fence": w.s.h.chain.entries[n].digest}, "keyed by n's entry digest")
        self.assertEqual((o.holder, o.params["materiality"]), ("HUMAN", "CRITICAL"))
        self.assertEqual(o.id, r.fence_attention(n).id)

    def test_it_waits_until_settled(self) -> None:
        """§15: "decidable once it settles"; §22.3: settled once a later entry observes a head other than ``B_n``."""

        sc, n = integrated()
        sc.fence(n)
        w, _ = self.state(sc)
        (o,) = self.attentions(w)
        readiness = w.readiness(o)
        self.assertEqual(readiness.state, "WAITING")
        self.assertIn("not settled", readiness.waiting_on[0])
        sc.refused()  # observes F_k
        w, _ = self.state(sc)
        (o,) = self.attentions(w)
        self.assertEqual(w.readiness(o).state, "READY")

    def test_the_first_decision_answers_it(self) -> None:
        """R81: the first in-force ``ACCEPT`` or ``REJECT`` counts, and the attention is no longer derived; a later
        one does not change the answer."""

        sc, n = integrated()
        sc.fence(n)
        sc.refused()
        w, r = self.state(sc)
        attention = r.fence_attention(n).id
        decide(sc, attention, "REJECT")
        w, r = self.state(sc)
        self.assertEqual((self.attentions(w), r.fence_answer(n)), ([], "REJECT"))
        decide(sc, attention, "ACCEPT")
        w, r = self.state(sc)
        self.assertEqual(r.fence_answer(n), "REJECT", "the first counts")

    def test_a_loss_boundary_reopens_it(self) -> None:
        """R81: only a decision in force counts; a loss boundary abandoning it reopens the attention."""

        from ._fixtures import lifecycle_body, record

        sc, n = integrated()
        sc.fence(n)
        sc.refused()
        _, r = self.state(sc)
        decide(sc, r.fence_attention(n).id, "ACCEPT")
        decided = sc.position - 1
        w, r = self.state(sc)
        self.assertEqual((self.attentions(w), r.fence_answer(n)), ([], "ACCEPT"))
        loss = record("LEDGER_LOSS", target=None, actor="human:SHA256:owner", fields={
            "retained": {"position": decided - 1}, "abandoned": [], "report": "sha256:" + "b" * 64, "controls": {}})
        sc.entries.append(lifecycle_body(sc.position, loss, obs=None))
        w, r = self.state(sc)
        self.assertIsNone(r.fence_answer(n))
        self.assertEqual(len(self.attentions(w)), 1)

    def test_none_once_late_the_late_attention_is_the_decision(self) -> None:
        """I10: one event, one decision. Once ``C_n`` lands after the fence, the fence attention is no longer derived
        and the ``LATE_PUBLICATION`` attention answers the event."""

        sc, n = integrated()
        base = sc.entries[n]["admission"]["base_commit"]
        candidate = sc.entries[n]["admission"]["admitted_commit"]
        sc.fence(n)
        fence_commit = sc.head
        sc.refused()  # settles on F_k: OVERTAKEN
        sc.absorb({})
        sc.entries[-1]["obs"] = candidate
        sc.head = candidate  # the head moves with obs (gate-lift plan §4.9, R116: L6's fixture repaired at L7b)

        def ancestry(a: str, b: str) -> bool:
            return a == b or (a == base and b in (candidate, fence_commit))

        w, r = self.state(sc, ancestry)
        self.assertEqual(self.attentions(w), [])
        late = r.late_attention(n)
        self.assertIn(late.id, {o.id for o in w.obligations})
        decide(sc, late.id, "ACCEPT")
        w, r = self.state(sc, ancestry)
        self.assertEqual(r.late_answer(n), "ACCEPT")
        self.assertNotIn(late.id, {o.id for o in w.obligations})


if __name__ == "__main__":
    unittest.main()
