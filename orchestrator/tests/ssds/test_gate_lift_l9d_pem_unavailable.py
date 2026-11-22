"""Proposed SERIOUS CHALLENGE SC-L9d-1's repair (the same-family check of the L9d build ``1dd54798``): A10 §7 #9's
"``PEM_UNAVAILABLE`` is rejected while the reader is ``READABLE``" for a result without a candidate, on harness F
(slice 4's ``test_gate_lift_l9d_pem_foreign``, whose fixtures this module imports and does not edit).

Owners of the expected values, never the code under test:
- A10 §7 #9 (``qualification/ssds80/MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md:263``):
  "``PEM_UNAVAILABLE`` is rejected while the reader is ``READABLE``, accepted while ``UNREADABLE``";
- Manual §16.11 (g) as A10 amends it: the claim "corroborated by derivation, never by assertion";
- the settled case ``pem_unavailable_only_while_unreadable`` (``models/cases_gl_pem.py:404-410``): while
  ``READABLE``, ``{"result": "ADMIT", "passing": "REFUSE", "conformance": "INCOMPLETE"}``, its model ``pem_gl.admit``
  (``models/pem_gl.py:492-498``) refusing the request's passing judgments and principal decisions;
- A10's §14.1 amendment (``:174``): a result without a candidate is evaluated with "the PEM facts of the admitted head
  at its admission", so its template 4 is a fixed fact of the result; for a result with a candidate the integration
  design's I1 (state-dependent templates wait) and R49 govern, unchanged here.

The refusal code is step 7's records-only ``CONFORMANCE_RESULT`` (``legality.conformance_alone``), the code F30's
result-only refusals use. Its bytes are retained (R31's ``Retained``): it is a §16.11 (g) refusal like the ones
A10-R4 names (route 2's, template 5's and C7's), as the stakeholder decided (SD-236), while F30's own result-only
refusals keep theirs unretained. #9 reads the statement in any memory slot, owed or not (SD-236). Every step passes through ``Admission.admit``; each principal decision is
issued by the Dispatcher (``schedule.ready``, ``brief_for``, ``issue``). No real ledger is read or written (F1).
"""

from __future__ import annotations

from ssds.admission.legality import Retained

from . import test_gate_lift_l9d_pem_foreign as f
from ._fixtures import record
from .test_gate_lift_l3c import ITEM_SLOTS
from .test_gate_lift_l3d import NONE, REVIEWER_SLOTS, UNAVAILABLE
from .test_gate_lift_l7f import CLAIMS

TEMPLATE_4 = "OBLIGATION.pem_unavailable_reason"
ANSWERED = {**CLAIMS, "pem_activation": f.activation(("recurrence", False))}


def template_4(slot: str) -> tuple[str, str, str]:
    return (TEMPLATE_4, "INCOMPLETE",
            f"{slot} is NONE with PEM_UNAVAILABLE while the reader is not UNREADABLE in the evaluated state")


class Base(f.Foreign):
    """Helpers. No ``test_`` method."""

    def open(self, d) -> bool:
        return d.id in {o.id for o in self.w().obligations}

    def assert_refused_alone(self, decision, rid, retained: bool = False) -> None:
        why = dict(decision.refused).get(rid)
        self.assertEqual(why, ("CONFORMANCE_RESULT",), decision)
        self.assertEqual(isinstance(why, Retained), retained, "R31 retains the bytes of the (g)-derived refusals only")
        self.assertEqual(decision.decision, "ACCEPT", "refused alone: the request's result is admitted")


class PrincipalDecision(f.RecurrenceBuild, Base):
    """Route 2's owed-slot form (the recurrence ``COORDINATE``, dispatched to its principal; A10 §7 #1's fourth
    occasion owes ``pem_activation``): the principal's result answers it ``NONE``/``PEM_UNAVAILABLE``."""

    def test_the_false_claim_refuses_the_decline_and_leaves_the_decision_open(self) -> None:
        """The discriminator: while ``READABLE`` the result is admitted with template 4's ``INCOMPLETE`` and states no
        uncertainty; its ``DECLINE`` is refused alone and the decision stays open, so the Dispatcher offers it again,
        and a true answer from the redispatched task answers it."""

        self.build_recurrence()
        d, task = self.d, self.task
        self.assertEqual(self.derive().s.pem.facts.state, "READABLE")
        decision, res, decline = self.principal_request(task, {**CLAIMS, "pem_activation": NONE})
        self.assertIn(res["id"], decision.admitted, decision)
        self.assertIn(template_4("pem_activation"), f.hits(self.w(), res["id"]))
        self.assertIsNone(self.w().conformance(res["id"]).uncertainty, "a false claim states no uncertainty")
        self.assert_refused_alone(decision, decline["id"], retained=True)
        self.assertTrue(self.open(), "the decision is not answered")
        self.finish(task)
        self.assertIn(d.id, self.ready_ids(), "no uncertainty, so no human wait: the decision is offered again")
        again, _ = self.dispatch(d)
        decision, _, decline = self.principal_request(again, ANSWERED)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertFalse(self.open(), "the true answer's DECLINE answers the decision")

    def test_an_unowed_slot_stating_the_false_claim(self) -> None:
        """#9 reads the statement, owed or not: ``pem_activation`` answered, ``closeout_learning`` (which this result
        does not owe) ``NONE``/``PEM_UNAVAILABLE`` while ``READABLE``: template 4 hits, the ``DECLINE`` is refused."""

        self.build_recurrence()
        d, task = self.d, self.task
        decision, res, decline = self.principal_request(task, {**ANSWERED, "closeout_learning": NONE})
        self.assertIn(template_4("closeout_learning"), f.hits(self.w(), res["id"]))
        self.assert_refused_alone(decision, decline["id"], retained=True)
        self.assertTrue(self.open())

    def test_control_the_true_claim_while_unreadable(self) -> None:
        """Control: with the reader ``UNREADABLE`` the claim is true (no template 4 hit); route 2's uncertainty refuses
        the ``DECLINE`` (R27), its bytes retained (R31), unchanged by the repair."""

        self.build_recurrence()
        d, task = self.d, self.task
        self.move_root(f.GARBAGE)
        self.assertEqual(self.derive().s.pem.facts.state, "UNREADABLE")
        decision, res, decline = self.principal_request(task, {**CLAIMS, "pem_activation": NONE})
        self.assertNotIn(TEMPLATE_4, {t for t, _, _ in f.hits(self.w(), res["id"])})
        self.assertEqual(self.w().conformance(res["id"]).uncertainty[1], "UNPARSEABLE")
        self.assert_refused_alone(decision, decline["id"], retained=True)
        self.assertTrue(self.open())

    def test_control_the_slot_missing(self) -> None:
        """Control: the owed slot missing is ``slots_filled``'s result-only ``INCOMPLETE`` (F30), unchanged."""

        self.build_recurrence()
        d, task = self.d, self.task
        decision, res, decline = self.principal_request(task, CLAIMS)
        self.assertIn(("OBLIGATION.slots_filled", "INCOMPLETE", "required slot pem_activation is empty or missing"),
                      f.hits(self.w(), res["id"]))
        self.assertNotIn(TEMPLATE_4, {t for t, _, _ in f.hits(self.w(), res["id"])})
        self.assert_refused_alone(decision, decline["id"])
        self.assertTrue(self.open())


class PassingJudgments(Base):
    """The judgment forms: a reviewer's and an acceptor's passing judgment carried with its own candidate-less result
    stating ``PEM_UNAVAILABLE`` while ``READABLE`` (the case's "passing": "REFUSE")."""

    def test_a_reviewers_passing_review_with_its_own_false_claim(self) -> None:
        self.publish()
        _, x = self.submitted(ITEM_SLOTS)
        req, bound, own = self.reviewer_request(x, self.verdict(x), slots={**REVIEWER_SLOTS, "closeout_learning": NONE})
        decision = self.admit(req)
        self.assertIn(own["id"], decision.admitted, decision)
        self.assertIn(template_4("closeout_learning"), f.hits(self.w(), own["id"]))
        self.assert_refused_alone(decision, bound["id"], retained=True)

    def test_control_a_reviewers_passing_review_with_no_claim(self) -> None:
        self.publish()
        _, x = self.submitted(ITEM_SLOTS)
        req, bound, _ = self.reviewer_request(x, self.verdict(x))
        decision = self.admit(req)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)

    def acceptance_request(self, slots):
        from ._scenario import content

        (o,) = [o for o in self.w().obligations if o.kind == "ACCEPT" and o.target.get("subject") == "records"]
        task = self.issue_for(o)
        acc = self.bind(record("ACCEPTANCE", target=dict(o.target), outcome="PASS",
                               basis=[content("records", o.target["rev"])]), task)
        res = self.bind(record("TASK_RESULT", target={"task": task.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots)}), task)
        return self.admit(self.signed(task, [acc, res])), acc, res, o

    def test_an_acceptors_passing_acceptance_with_its_own_false_claim(self) -> None:
        self.publish()
        decision, acc, res, o = self.acceptance_request({**REVIEWER_SLOTS, "closeout_learning": NONE})
        self.assertIn(res["id"], decision.admitted, decision)
        self.assertIn(template_4("closeout_learning"), f.hits(self.w(), res["id"]))
        self.assert_refused_alone(decision, acc["id"], retained=True)
        self.assertTrue(self.open(o), "the acceptance obligation stays open")

    def test_control_an_acceptors_passing_acceptance_with_no_claim(self) -> None:
        self.publish()
        decision, acc, _, o = self.acceptance_request(REVIEWER_SLOTS)
        self.assertIn(acc["id"], decision.admitted, decision)


class WithACandidate(Base):
    """Control, no behaviour change: an item result with a candidate stating ``PEM_UNAVAILABLE`` while ``READABLE``
    (I1, R49): admitted with template 4's ``INCOMPLETE``; ``REVIEW(X)`` waits on its own route; a reviewer's passing
    ``REVIEW`` of ``X`` (whose own result is clean) is admitted, its effect withheld; the integration is refused."""

    def test_unchanged(self) -> None:
        self.publish()
        task, _ = self.dispatch(self.item)
        result, x = self.submission(task, slots=UNAVAILABLE)
        decision = self.admit(self.signed(task, [result]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertIn(template_4("closeout_learning"), f.hits(self.w(), result["id"]))
        review = self.review_obligation(x)
        self.assertEqual(self.w().readiness(review).waiting_on,
                         ("conformance INCOMPLETE on OBLIGATION.pem_unavailable_reason: its own route, not this "
                          "candidate's review",))
        admission = self.composed()
        req, bound, _ = self.reviewer_request(x, self.verdict(x, basis=self.judged(x)))
        decision = admission.admit(req)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertIn(bound["id"], decision.admitted)
        decision = self.integrate(result, admission)
        self.assertEqual(decision.decision, "REJECT", decision)
        self.assertEqual(set(decision.reasons), {"CONFORMANCE_FAILED", "OBLIGATION_PREDICATE_UNMET"}, decision)
        self.assertNotIn(task.envelope["task_id"], self.derive().s.integrated)
