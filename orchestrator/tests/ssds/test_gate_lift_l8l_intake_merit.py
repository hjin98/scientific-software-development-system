"""Signed offer-clearance waits and merit decisions at the real integration boundary."""

from ssds.admission.request import request_message
from ssds.derivation.offer_basis import bases_at, DEPENDENCY_CLASSES
from ssds.ledger.read import with_id

from . import test_gate_lift_l8l_admission as admission_fixture
from . import test_gate_lift_l8n_human_carrier as carrier_fixture
from ._fixtures import record, sshsig
from ._scenario import attested, challenge, content, on_record
from .test_gate_lift_l7f_contract import CAUSE, UNCERTAIN


class NamedOffer(admission_fixture.SignedOffer):
    def test_complete_historical_scope_bounds_only_its_own_context(self):
        state = self.state()
        scope = sorted(state.view.structure.units)
        complete = record("COMPLETENESS", actor=self.human(), outcome="COMPLETE",
                          target={"scope": scope, "classes": sorted(DEPENDENCY_CLASSES),
                                  "membership": state.view.membership_digest(tuple(scope))},
                          basis=[content(unit, state.cur(unit)) for unit in scope])
        self.assertIn(complete["id"], self.put(self.human_request(attested(complete))).admitted)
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
        state = self.state()
        basis, = bases_at(state.h, state.n, x)
        self.assertFalse(basis.whole_tree)
        self.assertEqual(basis.certificates, {complete["id"]})
        absorb = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                        basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(absorb["id"], self.put(self.human_request(attested(absorb))).admitted)
        reviewed, review = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})
        self.assertIn(review["id"], reviewed.admitted, reviewed)
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")
        self.assertGreater(self.wf().d.current(review["id"]), 0)

    def test_partial_class_completeness_is_never_a_named_offer_premise(self):
        """§4.6 bounds a reached unit only by a scope complete for every class in R. A smaller scope's judgment
        missing one class bounds nothing, so withdrawing it leaves the review current, whatever the class order
        (cross-family review of 15ec4f3c, B1)."""

        state = self.state()
        whole = sorted(state.view.structure.units)

        def certificate(scope, classes):
            return record("COMPLETENESS", actor=self.human(), outcome="COMPLETE",
                          target={"scope": sorted(scope), "classes": sorted(classes),
                                  "membership": state.view.membership_digest(tuple(sorted(scope)))},
                          basis=[content(unit, state.cur(unit)) for unit in sorted(scope)])

        # Missing the class this process iterates last is the order that collected it before the repair.
        partial = certificate(["plan.work.item"], list(DEPENDENCY_CLASSES)[:-1])
        full = certificate(whole, DEPENDENCY_CLASSES)
        admitted = self.put(self.human_request(attested(partial) + attested(full))).admitted
        self.assertTrue({partial["id"], full["id"]} <= set(admitted))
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
        state = self.state()
        basis, = bases_at(state.h, state.n, x)
        self.assertFalse(basis.whole_tree)
        self.assertEqual(basis.certificates, {full["id"]})
        absorb = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                        basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(absorb["id"], self.put(self.human_request(attested(absorb))).admitted)
        reviewed, review = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})
        self.assertIn(review["id"], reviewed.admitted, reviewed)
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")
        objection = challenge({"record": partial["id"]}, actor=self.human())
        self.assertIn(objection["id"], self.put(self.human_request([objection])).admitted)
        self.assertGreater(self.wf().d.current(review["id"]), 0)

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

    def test_named_offer_context_is_pinned_to_original_base_and_kept_after_integration(self):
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
        absorb = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                        basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(absorb["id"], self.put(self.human_request(attested(absorb))).admitted)
        reviewed, review = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})
        self.assertIn(review["id"], reviewed.admitted, reviewed)
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")
        self.assertGreater(self.wf().d.current(review["id"]), 0)

        self.foreign({"uncovered.md": "a dependency could have been here\n"})
        self.put(self.human_note(), set_ref=False)
        self.assertEqual(self.wf().d.current(review["id"]), 0)

    def test_new_uncovered_content_after_offer_makes_named_integration_stale(self):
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
        absorb = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                        basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(absorb["id"], self.put(self.human_request(attested(absorb))).admitted)
        self.foreign({"uncovered.md": "new context outside the offer\n"})
        self.put(self.human_note(), set_ref=False)
        reviewed, review = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})
        self.assertIn("STALE_BASIS", dict(reviewed.refused)[review["id"]])
        rejected = self.put(self.integrating(issued, candidate))
        self.assertEqual((rejected.decision, rejected.reasons), ("REJECT", ("STALE_RETAINED",)), rejected)
        self.assertEqual(self.section()["integrates"], x)
        self.assertIsNone(self.wf().contract_pending(x))

    def test_two_named_offers_cannot_hide_a_change_from_the_earlier_context(self):
        files = self.contracted()
        earlier, received = self.offered(files)
        self.assertIn(earlier["id"], received.admitted)
        self.foreign({"uncovered.md": "the later offer sees this change\n"})
        self.put(self.human_note(), set_ref=False)
        later, received = self.offered(files)
        self.assertIn(later["id"], received.admitted)
        for offer in (earlier, later):
            absorb = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB",
                            actor=self.human(), basis=[on_record(offer["id"], mode="identity")])
            self.assertIn(absorb["id"], self.put(self.human_request(attested(absorb))).admitted)
        request, result, _, x, candidate, issued = self.principal(
            self.o, files=files, slots=UNCERTAIN, decision=None, candidates=False,
        )
        result = with_id({**result, "fields": {**result["fields"], "offers": [earlier["id"], later["id"]]}})
        request["records"] = [result]
        request["binding"] = issued.binding(request)
        self.assertIn(result["id"], self.put(request).admitted)
        rejected = self.put(self.integrating(issued, candidate))
        self.assertEqual((rejected.decision, rejected.reasons), ("REJECT", ("STALE_RETAINED",)), rejected)
        self.assertEqual(self.section()["integrates"], x)
        self.assertIsNone(self.wf().contract_pending(x))


    def test_named_clearance_with_original_context_allows_review_and_integration(self):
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

        self.assertIn("OBLIGATION_PREDICATE_UNMET", self.put(self.integrating(issued, candidate)).reasons)
        reviewed, review = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})
        self.assertIn(review["id"], reviewed.admitted, reviewed)
        decision = self.put(self.integrating(issued, candidate))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertEqual(self.section()["integrates"], x)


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
