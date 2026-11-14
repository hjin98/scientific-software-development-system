"""Investigator reconstruction proposals through the actual envelope verifier."""

from ssds.admission.request import request_message
from ssds.derivation import reconstruction_status
from ssds.ledger.read import with_id

from . import test_admission_genesis as genesis
from . import test_admission_requests as requests
from . import test_phase_g_step2d as investigation
from . import test_phase_g_step6 as adoption
from ._fixtures import commit, record, sshsig


class InvestigatorReconstruction(investigation.AnInvestigatorsEnvelope):
    test_an_investigator_classification_is_admitted = None
    test_a_reviewer_cannot_name_it = None

    chain_state = adoption.Adopting.chain_state
    foreign = adoption.Adopting.foreign
    adopt = adoption.Adopting.adopt
    signed = adoption.Adopting.signed

    def issue(self, route, role="INVESTIGATOR"):
        return self.issuer.issue(
            task_id=f"reconstruct-{route}-{role}",
            obligation_id=self.intake.id,
            role=role,
            contract_revision=self.workflow.contract_revision(self.intake),
            governs={"mode": "LEGACY", "protocol": "7.2.1"},
            route=route,
            issued_at_position=self.chain_state().s.n,
        )

    def status_proposal(self, issued):
        subject, scope, revision = self.chain_state().s.subject_triple("guide")
        return self.bind(record("RECONSTRUCTION_PROPOSAL",
                                target={"subject": subject, "scope_id": scope, "rev": revision},
                                outcome="PROPOSED", fields={"status": "RECONSTRUCTED"}), issued)

    def envelope_request(self, issued, records):
        return investigation.RequestFixture.signed(self, issued, records, base_commit=self.observed)

    def test_manual_investigator_is_candidate_only(self):
        issued = self.issue("MANUAL")
        proposal = self.status_proposal(issued)
        result = self.real.admit(self.envelope_request(issued, [proposal, self.own_result(issued)]), self.observed)
        self.assertIn(proposal["id"], result.admitted, result)
        status = reconstruction_status(self.chain_state(), "guide")
        self.assertEqual((status.status, status.counting, status.candidates), ("OPAQUE", (), (proposal["id"],)))

    def test_reviewer_cannot_use_the_investigator_route(self):
        issued = self.issue("HARNESS", "REVIEWER")
        proposal = self.status_proposal(issued)
        result = self.real.admit(self.envelope_request(issued, [proposal, self.own_result(issued)]), self.observed)
        self.assertNotIn(proposal["id"], result.admitted, result)
        self.assertTrue("AUTH_ENVELOPE" in result.reasons or
                        "AUTH_ENVELOPE" in dict(result.refused).get(proposal["id"], ()), result)

    def test_rewriting_unsigned_base_cannot_move_issue_across_scope_break(self):
        issued = self.issue("MANUAL")
        old = self.status_proposal(issued)
        request = self.envelope_request(issued, [old, self.own_result(issued)])
        alternate = genesis.MANIFEST.replace('scope = [{ path = "guide.md" }]',
                                             'scope = [{ file = "guide.md" }]')
        for manifest in (alternate, genesis.MANIFEST):
            self.observed = self.foreign(manifest, "change guide scope")
            decision = self.adopt(self.observed)
            self.assertEqual(decision.decision, "ACCEPT", decision)
        state = self.chain_state().s
        self.assertEqual(self.status_proposal(issued)["target"], old["target"])
        self.assertGreater(state.tenure("guide"), issued.envelope["issued_at_position"])
        rebased = {**request, "base_position": state.n, "base_commit": self.observed}
        result = self.real.admit(rebased, self.observed)
        self.assertEqual(dict(result.refused).get(old["id"]), ("REF_BASE",), result)
        self.assertNotIn(old["id"], self.chain_state().s.records)

    def test_target_created_after_issue_requires_request_signature(self):
        manual = self.issue("MANUAL")
        git = self.issue("GIT_ENVELOPE")
        harness = self.issue("HARNESS")
        original = self.status_proposal(manual)["target"]
        with (self.product / "guide.md").open("a") as guide:
            guide.write("\nNew guide revision after the task was issued.\n")
        self.observed = commit(self.product, "change guide after task issue")
        report = with_id({**requests.finding(note="observe the new guide revision"), "actor": self.human()})
        reported = self.real.admit(self.human_request([report]), self.observed)
        self.assertIn(report["id"], reported.admitted, reported)
        proposal = self.status_proposal(manual)
        self.assertNotEqual(proposal["target"], original)
        self.assertEqual(proposal["target"]["scope_id"], original["scope_id"])
        request = self.envelope_request(manual, [proposal, self.own_result(manual)])
        signed = {**request, "binding": {**request["binding"], "human": {
            "actor": self.human(), "signature": sshsig(self.private, request_message(request))}}}

        rejected = self.real.admit(request, self.observed)
        self.assertEqual(dict(rejected.refused).get(proposal["id"]), ("REF_TARGET",), rejected)
        unsigned_git = self.status_proposal(git)
        rejected = self.real.admit(self.envelope_request(git, [unsigned_git, self.own_result(git)]), self.observed)
        self.assertEqual(dict(rejected.refused).get(unsigned_git["id"]), ("REF_TARGET",), rejected)
        accepted = self.real.admit(signed, self.observed)
        self.assertIn(proposal["id"], accepted.admitted, accepted)
        credential_signed = self.status_proposal(harness)
        accepted = self.real.admit(
            self.envelope_request(harness, [credential_signed, self.own_result(harness)]), self.observed
        )
        self.assertIn(credential_signed["id"], accepted.admitted, accepted)
        self.assertEqual(reconstruction_status(self.chain_state(), "guide").candidates,
                         (proposal["id"], credential_signed["id"]))
