"""L8n recovery through signed Admission and the real Publisher."""

from unittest import mock

from ssds.admission.request import PublicationWaiting
from ssds.derivation.human_carrier import admitted_carrier
from ssds.derivation.publication import OVERTAKEN, publication_at
from ssds.derivation.reports import Reports

from . import test_gate_lift_l7e as publication
from . import test_gate_lift_l7f as principal
from . import test_gate_lift_l8n_human_carrier as human_carrier


class HumanCarrierPublication(human_carrier.HumanCarrierFixture):
    decision_request = principal.Reapply.fence_decision

    def pause_carrier_publication(self):
        held, _ = self.escalated()
        request, result, amend = self.human_carrier(held)
        base = self.head()
        first = self.composed()
        with mock.patch.object(first.publisher, "compare_and_swap", side_effect=publication.Paused):
            with self.assertRaises(publication.Paused):
                first.admit(request)
        entry = self.entries()[-1]
        self.assertEqual(self.ref(), base)
        self.assertEqual(entry.entry["admission"]["decision"], "ACCEPT")
        self.assertEqual(entry.entry["admission"]["integrates"], result["target"]["transformation"])
        state = self.state()
        pair = admitted_carrier(state.h, entry.position)
        self.assertIsNotNone(pair)
        self.assertEqual((pair.decision, pair.amendment, pair.result, pair.plan),
                         (held.id, amend["id"], result["id"], held.plan))
        self.assertIn(amend["id"], state.records)
        return first, entry.position, base, entry.entry["admission"]["admitted_commit"]

    def assert_no_recovery(self, workflow, position):
        reports = Reports(workflow)
        self.assertEqual(reports._admission_plan(position), "plan.work")
        self.assertEqual(reports._fenced_change(position), ("pending", frozenset(), True))
        digest = self.entries()[position].digest
        self.assertFalse(any(o.kind == "COORDINATE" and digest in (o.target.get("reapply"), o.target.get("late"))
                             for o in workflow.obligations))

    def fence_at_takeover(self, worker):
        with self.assertRaises(PublicationWaiting):
            worker.admit(self.human_note())
        self.now += publication.WAIT
        self.assertEqual(worker.admit(self.human_note()).decision, "ACCEPT")

    def test_fresh_fence_approval_reapplies_under_the_held_plan(self):
        _, position, base, candidate = self.pause_carrier_publication()
        other = self.composed(set_ref=False)
        attention = Reports(self.wf()).fence_attention(position)
        early = self.decision_request(attention.id, "ACCEPT")
        with self.assertRaises(PublicationWaiting):
            other.admit(early)
        self.now += publication.WAIT
        refused = other.admit(early)
        self.assertEqual(dict(refused.refused), {early["records"][0]["id"]: ("NOT_SETTLED",)})
        workflow = self.wf()
        state = workflow.s
        fence, = state.fences[position]
        self.assertNotIn(self.ref(), (base, candidate))
        self.assertEqual(state.h.chain.entries[fence].entry["obs"], base)
        self.assertTrue(state.settled(position))
        self.assert_no_recovery(workflow, position)

        fresh = self.decision_request(attention.id, "ACCEPT")
        approved = other.admit(fresh)

        self.assertEqual((approved.decision, approved.refused), ("ACCEPT", ()), approved)
        self.assertIn(fresh["records"][0]["id"], approved.admitted)
        workflow = self.wf()
        self.assertEqual(Reports(workflow).fence_answer(position), "ACCEPT")
        self.assertIsNone(Reports(workflow).late_answer(position))
        digest = self.entries()[position].digest
        reapply, = [o for o in workflow.obligations if o.kind == "COORDINATE" and o.target.get("reapply") == digest]
        self.assertEqual((reapply.plan, reapply.holder, workflow.readiness(reapply).state),
                         ("plan.work", "PRINCIPAL", "READY"))
        request, result, amend, _, candidate2, _ = self.principal(
            reapply, files={"plans/work.md": self.text("plans/work.md", candidate)},
        )
        recovered = other.admit(request)

        self.assertEqual((recovered.decision, recovered.reasons, recovered.refused), ("ACCEPT", (), ()), recovered)
        self.assertIn(result["id"], recovered.admitted)
        self.assertEqual(self.ref(), candidate2)
        reports = Reports(self.wf())
        self.assertEqual(reports.fence_coordination_state(reapply), ("answered", amend["id"]))
        self.assertEqual(reports._fenced_change(position), ("integrated", frozenset({recovered.position}), False))

    def test_a_fenced_reapplication_requires_its_own_fresh_approval(self):
        _, position, _, candidate = self.pause_carrier_publication()
        other = self.composed(set_ref=False)
        self.fence_at_takeover(other)
        approved = other.admit(self.decision_request(Reports(self.wf()).fence_attention(position).id, "ACCEPT"))
        self.assertEqual((approved.decision, approved.refused), ("ACCEPT", ()), approved)
        digest = self.entries()[position].digest
        reapply, = [o for o in self.wf().obligations if o.kind == "COORDINATE" and o.target.get("reapply") == digest]
        request, _, _, _, _, _ = self.principal(reapply, files={"plans/work.md": self.text("plans/work.md", candidate)})
        with mock.patch.object(other.publisher, "compare_and_swap", side_effect=publication.Paused):
            with self.assertRaises(publication.Paused):
                other.admit(request)
        again = self.state().n
        attention = Reports(self.wf()).fence_attention(again)
        self.assertNotEqual(attention.id, Reports(self.wf()).fence_attention(position).id)
        stale = self.decision_request(attention.id, "ACCEPT")
        third = self.composed(set_ref=False)
        self.fence_at_takeover(third)
        self.assertIsNone(Reports(self.wf()).fence_answer(again))
        self.assertEqual(Reports(self.wf()).fence_answer(position), "ACCEPT")

        refused = third.admit(stale)
        self.assertEqual(dict(refused.refused), {stale["records"][0]["id"]: ("REF_BASE",)}, refused)
        fresh = self.decision_request(attention.id, "ACCEPT")
        approved = third.admit(fresh)

        self.assertEqual((approved.decision, approved.refused), ("ACCEPT", ()), approved)
        self.assertEqual(Reports(self.wf()).fence_answer(again), "ACCEPT")
        digest = self.entries()[again].digest
        next_attempt, = [o for o in self.wf().obligations
                         if o.kind == "COORDINATE" and o.target.get("reapply") == digest]
        self.assertEqual(next_attempt.plan, "plan.work")

    def publish_carrier_late(self):
        first, position, base, candidate = self.pause_carrier_publication()
        other = self.composed(set_ref=False)
        reports = Reports(self.wf())
        late = reports.late_attention(position)
        prior_fence = reports.fence_attention(position)
        stale = self.decision_request(late.id, "ACCEPT")
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_note())
        self.now += publication.WAIT
        with mock.patch.object(other.publisher, "compare_and_swap", side_effect=publication.Paused):
            with self.assertRaises(publication.Paused):
                other.admit(self.human_note())
        fence, = self.state().fences[position]
        self.assertEqual(self.ref(), base)
        self.assertTrue(first.publisher.compare_and_swap(position, base, candidate))
        third = self.composed(set_ref=False)
        self.assertEqual(third.admit(self.human_note()).decision, "ACCEPT")
        self.assertEqual(self.entries()[fence + 1].entry["obs"], candidate)
        workflow = self.wf()
        reached = publication_at(workflow.s.h, workflow.s.n)
        self.assertEqual((reached.classes[position], reached.reaching[position]), (OVERTAKEN, fence + 1))
        ids = {o.id for o in workflow.obligations}
        self.assertIn(late.id, ids)
        self.assertNotIn(prior_fence.id, ids)
        self.assert_no_recovery(workflow, position)
        return third, position, base, candidate, late, prior_fence, stale

    def test_late_approval_must_be_signed_on_a_prefix_that_contains_the_exact_event(self):
        third, position, _, candidate, late, prior_fence, stale = self.publish_carrier_late()
        refused = third.admit(stale)
        self.assertEqual(dict(refused.refused), {stale["records"][0]["id"]: ("REF_BASE",)}, refused)
        wrong = self.decision_request(prior_fence.id, "ACCEPT")
        refused = third.admit(wrong)
        self.assertNotIn(wrong["records"][0]["id"], refused.admitted)
        self.assertIsNone(Reports(self.wf()).late_answer(position))

        fresh = self.decision_request(late.id, "ACCEPT")
        self.assertEqual(third.admit(self.human_note()).decision, "ACCEPT")
        approved = third.admit(fresh)

        self.assertEqual((approved.decision, approved.refused), ("ACCEPT", ()), approved)
        self.assertIn(fresh["records"][0]["id"], approved.admitted)
        reports = Reports(self.wf())
        self.assertEqual(reports.late_answer(position), "ACCEPT")
        self.assertEqual(reports._fenced_change(position), ("integrated", frozenset({position}), False))
        self.assertEqual(self.ref(), candidate)

    def test_late_rejection_opens_revert_of_the_exact_effect_on_the_held_plan(self):
        third, position, base, _, late, _, _ = self.publish_carrier_late()
        refusal = third.admit(self.decision_request(late.id, "REJECT"))
        self.assertEqual((refusal.decision, refusal.refused), ("ACCEPT", ()), refusal)
        workflow = self.wf()
        reports = Reports(workflow)
        self.assertEqual(reports.late_answer(position), "REJECT")
        self.assertEqual(reports._fenced_change(position), ("dead", frozenset(), False))
        digest = self.entries()[position].digest
        revert, = [o for o in workflow.obligations if o.kind == "COORDINATE" and o.target.get("late") == digest]
        self.assertEqual((revert.plan, revert.holder, workflow.readiness(revert).state),
                         ("plan.work", "PRINCIPAL", "READY"))
        request, _, amendment, _, restored, _ = self.principal(
            revert, files={"plans/work.md": self.text("plans/work.md", base)},
        )
        recovered = third.admit(request)

        self.assertEqual((recovered.decision, recovered.reasons, recovered.refused), ("ACCEPT", (), ()), recovered)
        self.assertEqual(self.ref(), restored)
        self.assertEqual(self.text("plans/work.md", restored), self.text("plans/work.md", base))
        self.assertEqual(Reports(self.wf()).fence_coordination_state(revert), ("answered", amendment["id"]))
