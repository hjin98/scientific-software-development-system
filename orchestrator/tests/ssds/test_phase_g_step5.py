"""Phase G step 5: an offered candidate never reaches the integration ref (plan §3.5; Manual §18.1, §19.9 Case E;
SD-70; reading GR27).

Manual §18.1: content "offered as a candidate (an external or foreign-agent branch, agent work outside its
result) ... reaches the integration ref only through ordinary Admission after its intake obligations are
discharged". No owner text records an offer or gives it an intake object (plan §3.5; Q-G14), and an integration
stays ``SCHEMA_UNSUPPORTED`` (SD-70), so what is built here is the refusal at the real Admission, on an external
branch's commit that no admitted head is an ancestor of. Two owners refuse it: the integrating request's step 2,
since no admitted ``TASK_RESULT`` submits the transformation (``REF_TRANSFORMATION``; a result submitted beside it
is not admitted first, and a result alone is gated), and, were that check passed, SD-70's gate (``gated``).
"""

from __future__ import annotations

from ssds.derivation import Workflow, derive
from ssds.ledger.read import read_chain, transformation_id, with_id

from ._fixtures import commit, git, record, sshsig
from .test_admission_requests import RequestFixture, finding


class OfferedCandidate(RequestFixture):
    def setUp(self) -> None:
        from ssds.admission.engine import Admission

        super().setUp()
        self.real = Admission(self.home, "demo", self.trees, product=self.product)
        self.branch = git(self.product, "rev-parse", "--abbrev-ref", "HEAD")
        git(self.product, "checkout", "--quiet", "--orphan", "external")  # an external branch: no shared history
        (self.product / "guide.md").write_text("# Guide\n\nForeign text.\n")
        self.offered = commit(self.product, "an external branch")
        git(self.product, "checkout", "--quiet", "--force", self.branch)

    def submit(self, records, candidates):
        from ssds.admission.request import request_message

        req = self.request(records, base_position=len(self.entries()) - 1, base_commit=self.baseline,
                           candidates=list(candidates))
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return self.real.admit(req, self.baseline)

    def test_the_offered_candidate_never_reaches_the_ref(self) -> None:
        ref = git(self.product, "rev-parse", f"refs/heads/{self.branch}")
        x = transformation_id(self.baseline, self.offered)
        result = with_id({**record("TASK_RESULT", target={"task": "task-offered", "candidate": self.offered,
                                                           "transformation": x, "base": self.baseline},
                                   outcome="COMPLETE", frame={"transformation": x}), "actor": self.human()})
        before = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        obligations = sorted(o.id for o in Workflow(before).obligations)
        decision = self.submit([result], [self.offered])
        self.assertNotIn(result["id"], decision.admitted)
        self.assertEqual(tuple(decision.reasons), ("REF_TRANSFORMATION",), (decision.reasons, decision.refused))
        self.assertEqual(git(self.product, "rev-parse", f"refs/heads/{self.branch}"), ref, "a guard: no SSDS code writes a product ref")
        after = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        self.assertEqual(after.s.h.head(after.s.n), self.baseline, "nothing integrated or observed from it")
        self.assertEqual(sorted(o.id for o in Workflow(after).obligations), obligations,
                         "no intake object is derived for an offer (Q-G14)")
        alone = self.submit([result], [])
        self.assertIn("SCHEMA_UNSUPPORTED", alone.reasons, "a human's unbound result alone stays gated (R23, SD-158)")
        plain = self.submit([with_id({**finding(), "actor": self.human()})], [])
        self.assertTrue(plain.admitted, "the same human's records-only request is admitted: the refusal is the offer's")

    def test_sd70s_gate_refuses_any_offer(self) -> None:
        """At the gate itself: a request carrying a candidate is gated whatever it carries (SD-70)."""

        from ssds.admission.engine import gated

        self.assertTrue(gated(self.request([], candidates=[self.offered]), [], None, None))
        self.assertFalse(gated(self.request([]), [], None, None), "a request without one is not, by this clause")
