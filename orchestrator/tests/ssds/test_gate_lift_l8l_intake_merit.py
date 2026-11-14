"""Signed offer-clearance waits and merit decisions at the real integration boundary."""

from ssds.admission.request import request_message
from ssds.ledger.read import with_id

from . import test_gate_lift_l8l_admission as admission_fixture
from . import test_gate_lift_l8n_human_carrier as carrier_fixture
from ._fixtures import record, sshsig
from ._scenario import attested, on_record
from .test_gate_lift_l7f_contract import UNCERTAIN


class NamedOffer(admission_fixture.SignedOffer):
    def test_named_wait_preserves_x_and_standing_adverse_ends_exact_x(self):
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        request, result, _, x, candidate, issued = self.principal(
            self.o, files=files, slots=UNCERTAIN, decision=None, candidates=False,
        )
        result = with_id({**result, "fields": {**result["fields"], "offers": [offer["id"]]}})
        request["records"] = [result]
        request["binding"] = issued.binding(request)
        self.assertIn(result["id"], self.put(request).admitted)
        self.assertIsNotNone(self.wf().contract_pending(x))

        waiting = self.put(self.integrating(issued, candidate))
        self.assertEqual((waiting.decision, waiting.reasons), ("REJECT", ("REF_INTAKE",)))
        self.assertIsNone(self.section()["integrates"])
        self.assertIsNotNone(self.wf().contract_pending(x))

        rejection = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="REJECT", actor=self.human(),
                           basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(rejection["id"], self.put(self.human_request([rejection])).admitted)
        adverse = self.put(self.integrating(issued, candidate))
        self.assertEqual((adverse.decision, adverse.reasons), ("REJECT", ("REF_INTAKE",)))
        self.assertEqual(self.section()["integrates"], x)
        self.assertIsNone(self.wf().contract_pending(x))


    def test_named_clearance_waits_for_the_widened_judgment_basis(self):
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        request, result, _, x, candidate, issued = self.principal(
            self.o, files=files, slots=UNCERTAIN, decision=None, candidates=False,
        )
        result = with_id({**result, "fields": {**result["fields"], "offers": [offer["id"]]}})
        request["records"] = [result]
        request["binding"] = issued.binding(request)
        self.assertIn(result["id"], self.put(request).admitted)
        clearance = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                           basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(clearance["id"], self.put(self.human_request(attested(clearance))).admitted)

        decision = self.put(self.integrating(issued, candidate))
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)))
        self.assertIsNone(self.section()["integrates"])
        self.assertIsNotNone(self.wf().contract_pending(x))


class AtomicOfferGuard(carrier_fixture.OfferBoundHumanCarrier):
    def test_copied_human_amend_cannot_clear_offer_in_its_own_request(self):
        held, _ = self.escalated()
        before = self.head()
        provisional, _, _ = self.human_carrier(held)
        offer = record("INTAKE_OFFER", target={"commit": provisional["candidates"][0], "base": before},
                       actor=self.human())
        offer = with_id({**offer, "provenance": {"locator": "fixture:exact-plan-copy"}})
        self.assertIn(offer["id"], self.human_records([offer], attest=False).admitted)

        request, result, amend = self.human_carrier(held)
        absorb = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                        basis=[on_record(offer["id"], mode="identity")])
        request["records"].extend(attested(absorb))
        request["binding"] = {"human": {"actor": self.human(),
                                        "signature": sshsig(self.private, request_message(request))}}
        decision = self.put(request)
        self.assertEqual(decision.reasons, ("REF_REVIEW",))
        self.assert_unenacted(decision, request, result, amend, before)
        self.assertNotIn(absorb["id"], self.state().records)
