"""L8n signed human AMEND controls through real Admission and Publisher."""

import hashlib
from functools import partial
from unittest import mock

from ssds.admission.genesis import admit_genesis
from ssds.admission.request import request_message
from ssds.content import ancestry
from ssds.core.api.v1 import canonical_json
from ssds.derivation.extension import trial_chain
from ssds.derivation.history import History
from ssds.derivation.human_carrier import admitted_carrier, carrier_pair
from ssds.derivation.reports import Reports
from ssds.derivation.workflow import HUMAN, READY, Workflow
from ssds.ledger.read import HUMAN_CARRIER_PREFIX, L8KN_RULESET, transformation_id, with_id

from . import test_gate_lift_l8c as realignment
from ._fixtures import absorption_body, admission_body, record, sshsig
from . import test_admission_requests as requests
from .test_gate_lift_l7f import CLAIMS


class HumanCarrierFixture(realignment.RealignAtAdmission):
    """A real /3 ledger, the standing plan, and the S-1 held coordination."""

    escalated = realignment.HumanAnswersAtAdmission.escalated
    MODES = {"*": {"mode": "NATIVE", "ruleset": L8KN_RULESET}}

    def spec(self, **overrides):
        return super().spec(system=L8KN_RULESET, **overrides)

    def setUp(self):
        with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()
        self.assertEqual(self.state().h.ruleset(0)["system"], L8KN_RULESET)

    def issue_for(self, obligation, contract=None, route="HARNESS"):
        self.branches += 1
        issued = self.issuer.issue(
            task_id=f"t-{self.branches}-{obligation.kind}",
            obligation_id=obligation.id,
            role=obligation.holder,
            contract_revision=contract or self.w().contract_revision(obligation),
            governs={"mode": "NATIVE", "ruleset": L8KN_RULESET},
            route=route,
            issued_at_position=len(self.entries()) - 1,
        )
        self.issued = [*getattr(self, "issued", []), issued]
        return issued

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        record = with_id({**rec, "governs": issued.envelope["governs"]})
        return requests.RequestFixture.bind(self, record, issued, keep_id, keep_actor)

    def human_carrier(self, held, *, candidate_base=None):
        """Sign the whole request at the head, while allowing X to have an earlier base."""
        head = self.entries()[-1]
        base = candidate_base or self.head()
        candidate = self.candidate_on(base, {
            "plans/work.md": self.text("plans/work.md", base) + "\nHuman plan amendment.\n",
        })
        transformation = transformation_id(base, candidate)
        actor = self.human()
        amend = record("COORDINATION_DECISION", target={"records": [held.id]}, outcome="AMEND",
                       actor=actor, fields={"tasks": []})
        task_basis = [head.entry["ledger_id"], actor, held.id, amend["id"], transformation, head.digest]
        task = HUMAN_CARRIER_PREFIX + hashlib.sha256(canonical_json(task_basis)).hexdigest()
        result = record("TASK_RESULT", target={"task": task, "base": base, "candidate": candidate,
                                               "transformation": transformation},
                        outcome="COMPLETE", actor=actor, fields={"slots": dict(CLAIMS)},
                        frame={"transformation": transformation})
        request = self.request([result, amend], base_position=head.position, candidates=[candidate])
        request["binding"] = {"human": {"actor": actor, "signature": sshsig(self.private, request_message(request))}}
        return request, result, amend

    def assert_unenacted(self, decision, request, result, amend, before):
        self.assertEqual(decision.decision, "REJECT", decision)
        self.assertNotIn(result["id"], self.state().records)
        self.assertNotIn(amend["id"], self.state().records)
        self.assertIsNone(self.section()["integrates"])
        self.assertEqual((self.head(), self.ref()), (before, before))
        self.assertNotEqual(self.ref(), request["candidates"][0])


class HeldHumanCarrier(HumanCarrierFixture):
    def test_signed_carrier_integrates_both_records_and_reconstructs_plan(self):
        held, _ = self.escalated()
        self.assertEqual((held.holder, held.plan), (HUMAN, "plan.work"))
        self.assertEqual(self.wf().readiness(held).state, READY)
        request, result, amend = self.human_carrier(held)
        candidate, = request["candidates"]
        pair = carrier_pair(self.wf(), request["records"], candidate, self.human())
        self.assertIsNotNone(pair)
        self.assertEqual((pair.task, pair.result, pair.amendment, pair.plan),
                         (result["target"]["task"], result["id"], amend["id"], "plan.work"))

        decision = self.put(request)

        self.assertEqual((decision.decision, decision.reasons, decision.refused), ("ACCEPT", (), ()), decision)
        self.assertTrue({result["id"], amend["id"]} <= set(decision.admitted))
        self.assertEqual((self.head(), self.ref()), (candidate, candidate))
        self.assertEqual(self.section()["integrates"], pair.transformation)
        state = self.state()
        self.assertEqual(admitted_carrier(state.h, state.n), pair)
        self.assertEqual(Reports(self.wf())._admission_plan(state.n), "plan.work")

    def test_signed_carrier_integrates_actual_rebase_with_exact_historical_plan(self):
        held, _ = self.escalated()
        candidate_base = self.head()
        self.foreign({"unrelated.md": "unrelated observation\n"})
        before = self.put(self.human_note(), set_ref=False)
        self.assertEqual(before.decision, "ACCEPT", before)
        self.assertNotEqual(self.head(), candidate_base)
        request, result, amend = self.human_carrier(held, candidate_base=candidate_base)
        x = result["target"]["transformation"]
        decision = self.put(request)
        self.assertEqual((decision.decision, decision.reasons, decision.refused), ("ACCEPT", (), ()), decision)
        self.assertTrue({result["id"], amend["id"]} <= set(decision.admitted))
        y = self.section()["integrates"]
        self.assertNotEqual(y, x)
        self.assertEqual(self.state().h.rebased(y, decision.position), x)
        self.assertEqual(admitted_carrier(self.state().h, decision.position).plan, "plan.work")
        self.assertEqual(self.ref(), self.head())

    def test_replay_requires_the_exact_committed_pair_and_effect(self):
        held, _ = self.escalated()
        request, result, amend = self.human_carrier(held)
        state = self.state()
        history = state.h
        head = history.chain.entries[state.n]
        target = result["target"]
        got = self.admission.admission_entry(
            head, self.head(), "trial:human-carrier-evidence", "ACCEPT", (), [result, amend], (), self.head()
        )
        got["admission"].update(integrates=target["transformation"], admitted_commit=target["candidate"])

        def replay(entry):
            chain = trial_chain(history.chain, entry)
            return admitted_carrier(History(chain, history.trees), state.n + 1)

        pair = replay(got)
        self.assertIsNotNone(pair)
        self.assertEqual((pair.result, pair.amendment, pair.plan), (result["id"], amend["id"], "plan.work"))
        after = Workflow.historical(History(trial_chain(history.chain, got), history.trees), state.n + 1)
        reports = Reports(after)
        self.assertEqual(reports._admission_plan(state.n + 1), "plan.work")
        self.assertEqual(tuple(reports._amend_transformations(amend["id"], amend)), (target["transformation"],))
        wrong = {**got, "admission": {**got["admission"], "integrates": "sha256:" + "a" * 64}}
        self.assertIsNone(replay(wrong))
        self.assertIsNone(replay({**got, "records": [result]}))
        self.assertIsNone(replay({**got, "admission": {**got["admission"], "integrates": None}}))

    def test_late_human_carrier_needs_approval_after_its_publication_event(self):
        held, _ = self.escalated()
        _, result, amend = self.human_carrier(held)
        state = self.state()
        h = state.h
        base, candidate = result["target"]["base"], result["target"]["candidate"]
        position = state.n + 1
        effect = admission_body(position, base, candidate, records=[result, amend],
                                integrates=result["target"]["transformation"])
        chain = trial_chain(h.chain, effect)
        after_effect = Reports(Workflow.historical(History(chain, h.trees, ancestry=ancestry(self.product)), position))
        attention = after_effect.late_attention(position)
        early = record("HUMAN_DECISION", target={"obligation": attention.id}, outcome="ACCEPT", actor=self.human())
        chain = trial_chain(chain, absorption_body(position + 1, base))
        chain = trial_chain(chain, admission_body(position + 2, base, base, records=[early]))
        chain = trial_chain(chain, absorption_body(position + 3, candidate))
        after_late = Reports(Workflow.historical(History(chain, h.trees, ancestry=ancestry(self.product)), position + 3))
        self.assertIn(position, after_late._late)
        self.assertIsNone(after_late.late_answer(position))
        fresh = with_id({**early, "recorded_at": "2026-10-19T00:00:01Z"})
        chain = trial_chain(chain, admission_body(position + 4, candidate, candidate, records=[fresh]))
        approved = Reports(Workflow.historical(History(chain, h.trees, ancestry=ancestry(self.product)), position + 4))
        self.assertEqual(approved.late_answer(position), "ACCEPT")

    def test_stale_base_cannot_supply_a_human_amend(self):
        held, _ = self.escalated()
        request, result, amend = self.human_carrier(held)
        report = self.human_note()["records"][0]
        request["records"].append(report)
        request["binding"]["human"]["signature"] = sshsig(self.private, request_message(request))
        note = self.put(self.human_note())
        self.assertEqual(note.decision, "ACCEPT", note)
        self.assertEqual(self.realign()[0].id, held.id)
        self.assertGreater(self.entries()[-1].position, request["base_position"])
        before = self.head()
        self.assertIsNone(carrier_pair(self.wf(), request["records"], request["candidates"][0], self.human()))

        decision = self.put(request)

        self.assertIn("REF_BASE", decision.reasons)
        self.assertIn(report["id"], decision.admitted)
        self.assert_unenacted(decision, request, result, amend, before)
        self.assertEqual(self.realign()[0].id, held.id)


class NoPlanHumanCarrier(HumanCarrierFixture):
    def extra_policy(self):
        return f'[domains.D4]\nowner = "{self.human()}"\n'

    def test_human_held_without_a_plan_cannot_borrow_the_accepted_plan(self):
        (held,) = self.realign()
        self.assertEqual((held.holder, held.plan), (HUMAN, None))
        self.assertTrue(self.wf().items.all, "the control has an accepted plan to try borrowing")
        before = self.head()
        request, result, amend = self.human_carrier(held)
        self.assertIsNone(carrier_pair(self.wf(), request["records"], request["candidates"][0], self.human()))

        decision = self.put(request)

        self.assert_unenacted(decision, request, result, amend, before)
        self.assertEqual(self.realign()[0].id, held.id)


class OfferBoundHumanCarrier(HumanCarrierFixture):
    def composed(self, set_ref=True):
        from dataclasses import replace

        return replace(super().composed(set_ref), fixture_offers=True)

    def test_atomic_human_amend_waits_for_independent_clearance(self):
        held, _ = self.escalated()
        before = self.head()
        provisional, _, _ = self.human_carrier(held)
        offer = record("INTAKE_OFFER", target={"commit": provisional["candidates"][0], "base": before},
                       actor=self.human())
        offer = with_id({**offer, "provenance": {"locator": "fixture:exact-plan-copy"}})
        offered = self.human_records([offer], attest=False)
        self.assertIn(offer["id"], offered.admitted)
        request, result, amend = self.human_carrier(held)
        refused = self.put(request)
        self.assertIn("REF_REVIEW", refused.reasons)
        self.assert_unenacted(refused, request, result, amend, before)

        from ._scenario import on_record

        clearance = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB",
                           actor=self.human(), basis=[on_record(offer["id"], mode="identity")])
        accepted = self.human_records([clearance])
        self.assertIn(clearance["id"], accepted.admitted)
        fresh, result, amend = self.human_carrier(held)
        integrated = self.put(fresh)
        self.assertEqual(integrated.decision, "ACCEPT", integrated)
        self.assertTrue({result["id"], amend["id"]} <= set(integrated.admitted))
