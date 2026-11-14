"""Signed refusals for the L8n human carrier through Admission."""

from ssds.admission.request import request_message
from ssds.derivation.human_carrier import carrier_task
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l8n_human_carrier as human_carrier
from ._fixtures import sshsig
from .test_gate_lift_l7f import UNCERTAIN


class HumanCarrierRefusals(human_carrier.HumanCarrierFixture):
    def resign(self, request, records):
        request["records"] = records
        request["binding"] = {"human": {"actor": self.human(),
                                       "signature": sshsig(self.private, request_message(request))}}

    def test_noncomplete_pair_is_refused_but_the_report_is_salvaged(self):
        held, _ = self.escalated()
        before = self.head()
        request, result, amend = self.human_carrier(held)
        partial = with_id({**result, "outcome": "PARTIAL"})
        report, = self.human_note()["records"]
        self.resign(request, [partial, amend, report])

        decision = self.put(request)

        self.assertIn("CONFORMANCE_RESULT", decision.reasons)
        self.assert_unenacted(decision, request, partial, amend, before)
        self.assertEqual(tuple(decision.admitted), (report["id"],))
        self.assertEqual(self.realign()[0].id, held.id)

    def test_complete_result_without_its_amend_is_refused(self):
        held, _ = self.escalated()
        before = self.head()
        request, result, amend = self.human_carrier(held)
        self.resign(request, [result])

        decision = self.put(request)

        self.assert_unenacted(decision, request, result, amend, before)
        self.assertEqual(self.realign()[0].id, held.id)

    def test_memory_members_outside_the_human_contract_are_refused(self):
        held, _ = self.escalated()
        before = self.head()
        request, result, amend = self.human_carrier(held)
        volunteered = with_id({**result, "fields": {"slots": dict(UNCERTAIN)}})
        self.resign(request, [volunteered, amend])

        decision = self.put(request)

        self.assert_unenacted(decision, request, volunteered, amend, before)
        self.assertTrue(any("CONFORMANCE_RESULT" in codes for _, codes in decision.refused), decision)
        self.assertEqual(self.realign()[0].id, held.id)

    def test_candidate_that_writes_no_plan_unit_fails_c8(self):
        held, _ = self.escalated()
        before = self.head()
        request, result, amend = self.human_carrier(held)
        candidate = self.candidate_on(before, {"records.md": self.text("records.md") + "\nNon-plan edit.\n"})
        transformation = transformation_id(before, candidate)
        head = self.entries()[-1]
        task = carrier_task(head.entry["ledger_id"], self.human(), held.id, amend["id"], transformation, head.digest)
        record = with_id({**result, "target": {"task": task, "base": before, "candidate": candidate,
                                               "transformation": transformation},
                          "frame": {"transformation": transformation}})
        request["candidates"] = [candidate]
        self.resign(request, [record, amend])

        decision = self.put(request)

        self.assert_unenacted(decision, request, record, amend, before)
        self.assertIn((amend["id"], ("OBLIGATION_PLAN_CHANGE_MISSING",)), decision.refused)
