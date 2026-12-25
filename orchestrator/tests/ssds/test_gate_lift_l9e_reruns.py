"""L9e-R8 / T8: L9a §5 integrating histories through one real ServePass per submission.

Selection inherited from b4cf6171, refreshed at 8ad1ba73 (names below are original tests, retained verbatim):
- §5 row 1: l9d_judgments.ChainClass, both test_an_agent_* methods.
- §5 row 2: l9d_judgments.UnknownLineageOwnerAgent and KnownLineageOwnerAgent,
  test_the_unattested_owner_agent_waits_and_its_supersession_is_refused and
  test_the_attested_owner_agent_has_the_routes_and_supersedes.
- §5 row 4: l9d_publisher.Reapplication.test_the_fence_form / test_the_overtaken_form.
- §5 row 5: l9d_publisher.Regating.test_a_kept_fence_regates_numerics_in_a_new_run.
- §5 rows 6/13: l9d_publisher.LateAfterFence.test_not_kept / test_kept;
  l7e.FenceRoutes.test_a_late_publication_after_a_real_fence /
  test_aba_a_foreign_reset_to_B_n_after_the_swap_is_fenced (conservative overlap).
- §5 row 7: l9d_publisher.CrashAfterSwap.test_pending_before_each_restart_then_the_three_outcomes;
  l7e.FailurePoints.test_compare_and_swap_succeeds_then_crash (conservative overlap).
- §5 row 8: l9d_publisher.NotSettled.test_each_naming_in_one_request / test_decision_codes /
  test_a_successor_admitted_and_its_response_lost / test_fence_publisher_paused.
- §5 row 9: l7e.Branches.test_merge_with_no_declaring_record; l9d_publisher.NotSettled.test_x_prime;
  l9d_publisher.XPrimeFramed.test_a_decision_naming_an_x_prime_framed_record.
- §5 rows 13-17, E15 P7: l7e.FenceRoutes.test_not_settled_on_a_real_request_then_each_fence_decision;
  l9d_publisher.KeptFenceBudget.test_kept_fence_decline_then_budget;
  l9d_publisher.KeptFenceRoutes.test_kept_fence_amend_elsewhere_integrated / test_p7_per_fence.
- §5 rows 21, 31 (PEM #5, #16, A10-R1): l9d_memory_integration.MemoryAtIntegration.
  test_5_16_unrelated_change_then_integration_then_a_dispositioned_change /
  test_16_candidate_result_at_integration_and_after_an_absorption.
- §5 rows 28, 31; cases_gl_pem rows 55, 57 (PEM #17, template 5):
  l7e.Seventeen.test_route_one; l7f_contract.CaseC.test_end_to_end_both_first_request_shapes;
  l9b.UncertaintyDrift.test_a_drifted_cause_waits_for_a_review_that_records_it;
  l9d_memory_integration.NonQualifyingCurrentReview.test_a_non_qualifying_review_alone_does_not_discharge /
  test_no_stranded_review_obligation;
  l9d_memory_integration.PrincipalNonQualifyingCurrentReview.
  test_a_lost_review_ends_x_beside_a_non_qualifying_current_one;
  l9d_memory_integration.MixedIncompleteDiagnostic.test_check_5_one_result_with_a_stale_has_and_template_four;
  l9d_memory_integration.TemplateFourAloneDiagnostic.test_observed_codes_after_recovery.
- §5 row 20 (#4): l9d_pem_foreign.Revert.test_a_revert_with_its_slots_integrates /
  test_a_partial_revert_owes_nothing_and_integrates.
- §5 row 23 (#9): l9d_pem_foreign.NineUnreadable.test_an_item_owing_no_slot_proceeds_and_integrates.
- §5 row 25 (#13): l9d_pem_foreign.MemoryChecksRemoved.test_on_harness_f / test_on_harness_l
  (each has four prescribed reader/templates variants; nested fixtures also journal and use the pass).
- §5 row 27 (#15): l9d_pem_local.Candidates.test_15_candidate_only_owner_bytes_and_a_later_acceptance.
- §5 row 29 (#21): l9d_pem_foreign.SubjectVariant.test_withheld_until_an_acceptance_then_cited /
  test_after_a_rejection_withheld_until_the_reader_reads / test_the_control_reader_published_first.
- §5 row 28, cases_gl_pem row 57 (L9c's item-level continuation): l9c.AtTheHead.
  test_t1_a_passing_independent_review_discharges_the_item / test_t2_a_given_scope_is_refused /
  test_t3_each_member_and_the_frame / test_t5_a_second_passing_review / test_t6_a_part_lineage_reviewer /
  test_t7_template_5 / test_t14_a_valid_adverse_review_is_salvaged /
  test_the_minimum_is_needed_to_discharge / test_an_answered_item_level_review_refuses_a_second;
  l9c.AfterReintegration.test_t4_an_earlier_result /
  test_t14_a_valid_adverse_review_of_an_earlier_result_is_salvaged;
  l9c.SameKeyCopy.test_the_original_items_review_is_admitted_beside_a_copy and its SameKeyCopyAfter variant.
- Additional positive continuations of rows 4 and 28 (S-28 #38/#40 item branch for DriftReady): ReapplicationReady's fence/OVERTAKEN tests,
  RouteOneReady.test_the_reviewed_uncertainty_integrates_through_the_pass and
  ContractReady.test_the_reviewed_contract_integrates_with_empty_claims (both first-request shapes), and
  DriftReady.test_drift_rereview_then_integrates_through_the_pass.
- StopBoundaries: ten ordinary guards, one per WITHHELD entry; every withheld submission is checked.

Selection is per submission: only due submissions by an open task with a pending candidate are rerun.
Excluded Admission controls (the original modules retain their decision/reason assertions unchanged):
- §5 row 28: l7f_contract.CaseC.test_end_to_end_both_first_request_shapes: two not-due review
  probes per first-request shape (four total); its due submissions have ContractReady continuations.
- §5 rows 21/31: l9d_memory_integration.MemoryAtIntegration.
  test_16_candidate_result_at_integration_and_after_an_absorption: both stale-HAS submissions are not due.
- §5 rows 28/31: l9d_memory_integration.MixedIncompleteDiagnostic.
  test_check_5_one_result_with_a_stale_has_and_template_four: unclean conformance, not due.
- §5 row 28: l9d_memory_integration.NonQualifyingCurrentReview.
  test_a_non_qualifying_review_alone_does_not_discharge: current review does not qualify, not due.
- §5 row 28: l9d_memory_integration.PrincipalNonQualifyingCurrentReview.
  test_a_lost_review_ends_x_beside_a_non_qualifying_current_one: candidate ended ("4 review lost").
- §5 row 4: l9d_publisher.Reapplication.test_the_fence_form: both old-task retries are finished;
  the new enactment's due submission has ReapplicationReady's fence continuation.
- §5 row 4: l9d_publisher.Reapplication.test_the_overtaken_form: both old-task retries are finished;
  the new enactment's due submission has ReapplicationReady's OVERTAKEN continuation.
- §5 row 28: l7e.Seventeen.test_route_one: not due before its uncertainty review; RouteOneReady continues.
- §5 rows 28/31: l9d_memory_integration.TemplateFourAloneDiagnostic.test_observed_codes_after_recovery:
  unclean conformance, not due.
- §5 row 28, S-28 #37: l9b.UncertaintyDrift.test_a_drifted_cause_waits_for_a_review_that_records_it:
  not due before the re-review records the current cause; DriftReady continues (#38/#40's item branch).
The two diagnostics stay excluded only while Stage S's template-4 question leaves conformance unclean;
if that changes, reconsider their due submissions for R8. Also excluded: §5 row 23 (PEM #9),
l9d_pem_unavailable.WithACandidate.test_unchanged: not due, CONFORMANCE_FAILED / OBLIGATION_PREDICATE_UNMET.

The ten guards call the unchanged original history on test-free builders. At EACH negative probe they
run the real pass and assert withholding (no Admission entry, no journal REQUEST, expected unmet/finished
kind), then let the original Admission control advance that history, preserving its original assertions.
These direct controls are fixture progression, not pass-produced decisions or R8 reruns. Any due submissions
in the history still use the pass; separate positive continuations omit the negative control prefixes.

Conservative overlap inherited from the first build stays fixed: whole integrating histories even when
final assertions are records-only, L9c Admission histories using work_part, and the named late-fence/crash/
merge trajectories. L7e FailurePoints.test_fence_publisher_paused (§5 row 8) and
FailurePoints.test_publisher_paused_takeover_fences_human_decides_publisher_resumes (row 16) are out:
neither makes its cited row RA; row 8 already has L9d's real-owner rerun, and row 16's added FX history
is outside the required RA selection. No new overlap is added in this bounded repair.
Keep principal one-request AMEND/CONTRACT submissions as fixture preparation: they carry records and
are not I6's integration_request. Exclude records-only L9d request/judgment forms, NoSecondTask
(only principal one-request carriers), the two non-integrating principal-review controls,
reader/derivation/interface-only PEM cases, replay-only #24, L8n's human carrier and group 7 (L9g).

The fixture seam wraps Admission.admit only at the caller boundary. The callback calls the original real
method on the original composition with its original Publisher; no production function is replaced inside
ServePass, derivation, Admission or publication. All expected outcomes remain the original test's cited
literals. Every submitted request additionally asserts ACCEPT, no reasons/refusals and PENDING immediately
at its own ledger entry (I9 / catalogue §22.3), before the successor observation classifies publication.
This ACCEPT-only seam cannot rerun a future merit-REJECT selection: extend the seam's outcome oracle
from that case's cited owner before adding such a case. No current selected due submission expects REJECT.
"""
from __future__ import annotations

import json
from functools import wraps
import unittest
from unittest import mock

from ssds.admission.engine import Admission
from ssds.content.git import commit_parents
from ssds.derivation import Workflow, derive
from ssds.derivation.publication import PENDING, Publication
from ssds.dispatcher import Task, issue, task_id
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.requests import integration_request
from ssds.dispatcher.serve import ServePass
from ssds.ledger.read import read_chain

from . import test_gate_lift_l7e as l7e
from . import test_gate_lift_l7f_contract as contract
from . import test_gate_lift_l9b as l9b
from . import test_gate_lift_l9c as l9c
from . import test_gate_lift_l9d_judgments as judges
from . import test_gate_lift_l9d_publisher as pub
from . import test_gate_lift_l9d_memory_integration as memory
from . import test_gate_lift_l9d_pem_foreign as foreign
from . import test_gate_lift_l9d_pem_local as local

_ADMIT = Admission.admit


def wire_bytes(request):
    return json.dumps(request, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


class RerunStopped(AssertionError):
    """The real pass withholds an excluded Admission control; never fabricate its decision."""


class RerunBuild:
    """Reuse the original ledger builders; journal only producing tasks, leaving judge policy ids alone."""

    def setUp(self):
        self.r8_issued = {}
        self.r8_requests = []
        self.r8_active = False

        def admit(admission, request, *args, **kwargs):
            if self.r8_active or request.get("records") or not request.get("candidates") \
                    or not (request.get("binding") or {}).get("envelope"):
                return _ADMIT(admission, request, *args, **kwargs)
            return self.through_pass(admission, request)

        patch = mock.patch.object(Admission, "admit", admit)
        patch.start()
        self.addCleanup(patch.stop)
        super().setUp()

    def chain(self):
        return read_chain(self.home.ledger_repository("demo"), "demo")

    def r8_workflow(self):
        return Workflow(derive(self.chain(), self.trees, ancestry=getattr(self, "graph", None),
                               parents=commit_parents(self.product)))

    def issue_for(self, o, contract=None, route="HARNESS"):
        if o.holder not in ("IMPLEMENTER", "PRINCIPAL"):
            return super().issue_for(o, contract, route)
        held = self.admission.qualification(self.chain())
        w = self.r8_workflow()
        journal = Journal(self.home, "demo")
        # Existing fixtures issue again after an adverse review or one-request principal integration.
        # Let the real pass finish completed work before reissue. A housekeeping pass must submit nothing.
        if any(t["obligation_id"] == o.id for t in journal.open_tasks()):
            def no_submission(request):
                self.fail("the pre-issue housekeeping pass must not integrate anything")
            report = ServePass(self.home, "demo", self.admission.held_head, self.trees,
                               lambda: self.admission.qualification(self.chain()), no_submission,
                               self.r8_issued.get, ancestry=getattr(self, "graph", None),
                               parents=commit_parents(self.product)).run()
            self.assertIsNone(report.submitted)
        surfaces, plan = w.serialization(o)
        t = Task(task_id(o.id, held.head), o.id, o.kind, o.holder,
                 contract or w.contract_revision(o), surfaces, plan)
        issued = issue(journal, self.issuer, t, held, workflow=w,
                       governs={"mode": "NATIVE", "ruleset": getattr(self, "SYSTEM", "ssds-rules/1")}, route=route)
        self.r8_issued[t.task_id] = issued
        self.issued = [*getattr(self, "issued", []), issued]
        return issued

    def issue_with_brief(self, o):
        issued = super().issue_with_brief(o)  # already schedule.issue, with the actual rendered brief
        self.r8_issued[issued.envelope["task_id"]] = issued
        return issued

    def dispatch(self, o):
        issued, brief = super().dispatch(o)  # existing brief-bearing schedule.issue fixture
        self.r8_issued[issued.envelope["task_id"]] = issued
        return issued, brief

    def through_pass(self, admission, request):
        tid = request["binding"]["envelope"]["task_id"]
        self.assertIn(tid, self.r8_issued, "N4: the producer must have been issued by schedule.issue")
        issued = self.r8_issued[tid]
        expected = integration_request(issued, request["candidates"][0], len(self.entries()) - 1, self.head())
        self.assertEqual(wire_bytes(request), wire_bytes(expected), "the original explicit request at this head")
        journal = Journal(self.home, "demo")
        self.assertTrue(any(e["kind"] == "ISSUED" and e.get("task_id") == tid for e in journal.entries()),
                        "N4: an actual journal issue, not merely a held credential")
        decisions = []
        before_entries = len(self.entries())
        before_requests = [e for e in journal.entries() if e["kind"] == "REQUEST"]

        def submit(actual):
            self.assertEqual(wire_bytes(actual), wire_bytes(expected), "R8: byte equality before real Admission")
            self.r8_requests.append(actual)
            got = _ADMIT(admission, actual)
            decisions.append(got)
            return got

        serve = ServePass(self.home, "demo", admission.held_head, self.trees,
                          lambda: admission.qualification(admission.held_head()), submit, self.r8_issued.get,
                          ancestry=getattr(self, "graph", None), parents=commit_parents(self.product))
        self.r8_active = True
        try:
            report = serve.run()
        finally:
            self.r8_active = False
        if report.submitted and "waiting" in report.submitted:
            self.fail(f"L9e-R8: the pass's own submission raised PublicationWaiting: {report.submitted['waiting']}")
        if not decisions:
            self.assertEqual(len(self.entries()), before_entries, "no Admission decision manufactured")
            self.assertEqual([e for e in journal.entries() if e["kind"] == "REQUEST"], before_requests)
            if report.not_due:
                (cell,) = [c for c in report.not_due if c["task_id"] == tid]
                (kind,) = cell["unmet"]
            elif report.finished:
                self.assertTrue(any(c["task_id"] == tid for c in report.finished))
                kind = "ended"
            else:
                self.assertNotIn(tid, {t["task_id"] for t in journal.open_tasks()})
                kind = "finished"
            stopped = RerunStopped(f"L9e-R8: {kind}; no submission for {tid}; pass report: {report}")
            stopped.kind = kind
            raise stopped
        self.assertEqual(len(decisions), 1, "one pass, one submission")
        self.assertIsNotNone(report.submitted)
        self.assertEqual(wire_bytes(report.submitted["request"]), wire_bytes(expected))
        got = decisions[0]
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(Publication(self.r8_workflow().s.h).classes[got.position], PENDING,
                         "I9: own effect is PENDING before a successor observes it")
        return got


def selected(name, original, methods):
    """Expose only selected original tests; imported fixture tests never leak into collection."""
    cls = type(name, (RerunBuild, original), {"__module__": __name__, "original_fixture": original})
    for method in [n for n in dir(cls) if n.startswith("test_")]:
        setattr(cls, method, None)
    for method in methods:
        original_method = getattr(original, method)
        @wraps(original_method)
        def rerun(self, original_method=original_method):
            original_method(self)
            self.assertTrue(self.r8_requests, "the selected history submitted through the real pass")
        setattr(cls, method, rerun)
    return cls


ChainClass = selected("ChainClass", judges.ChainClass, [
    "test_an_agent_upholding_on_an_agent_chain_is_admitted",
    "test_an_agent_counter_upholding_against_a_human_upholding_is_refused_alone"])
UnknownOwner = selected("UnknownOwner", judges.UnknownLineageOwnerAgent, [
    "test_the_unattested_owner_agent_waits_and_its_supersession_is_refused"])
KnownOwner = selected("KnownOwner", judges.KnownLineageOwnerAgent, [
    "test_the_attested_owner_agent_has_the_routes_and_supersedes"])
ReapplicationBuild = selected("ReapplicationBuild", pub.Reapplication, [])
Regating = selected("Regating", pub.Regating, ["test_a_kept_fence_regates_numerics_in_a_new_run"])
LateAfterFence = selected("LateAfterFence", pub.LateAfterFence, ["test_not_kept", "test_kept"])
CrashAfterSwap = selected("CrashAfterSwap", pub.CrashAfterSwap, [
    "test_pending_before_each_restart_then_the_three_outcomes"])
OriginalCrash = selected("OriginalCrash", l7e.FailurePoints, ["test_compare_and_swap_succeeds_then_crash"])
NotSettled = selected("NotSettled", pub.NotSettled, ["test_each_naming_in_one_request", "test_decision_codes",
    "test_a_successor_admitted_and_its_response_lost", "test_fence_publisher_paused", "test_x_prime"])
XPrimeFramed = selected("XPrimeFramed", pub.XPrimeFramed, ["test_a_decision_naming_an_x_prime_framed_record"])
FenceRoutes = selected("FenceRoutes", l7e.FenceRoutes, ["test_not_settled_on_a_real_request_then_each_fence_decision"])
KeptFenceBudget = selected("KeptFenceBudget", pub.KeptFenceBudget, ["test_kept_fence_decline_then_budget"])
KeptFenceRoutes = selected("KeptFenceRoutes", pub.KeptFenceRoutes, [
    "test_kept_fence_amend_elsewhere_integrated", "test_p7_per_fence"])
MemoryAtIntegration = selected("MemoryAtIntegration", memory.MemoryAtIntegration, [
    "test_5_16_unrelated_change_then_integration_then_a_dispositioned_change"])
MemoryAtIntegrationBuild = selected("MemoryAtIntegrationBuild", memory.MemoryAtIntegration, [])
RouteOneBuild = selected("RouteOneBuild", l7e.Seventeen, [])
ContractRouteOneBuild = selected("ContractRouteOneBuild", contract.CaseC, [])
UncertaintyDriftBuild = selected("UncertaintyDriftBuild", l9b.UncertaintyDrift, [])
NonQualifying = selected("NonQualifying", memory.NonQualifyingCurrentReview, ["test_no_stranded_review_obligation"])
NonQualifyingBuild = selected("NonQualifyingBuild", memory.NonQualifyingCurrentReview, [])
PrincipalReviewBuild = selected("PrincipalReviewBuild", memory.PrincipalNonQualifyingCurrentReview, [])
MixedDiagnosticBuild = selected("MixedDiagnosticBuild", memory.MixedIncompleteDiagnostic, [])
TemplateFourDiagnosticBuild = selected("TemplateFourDiagnosticBuild", memory.TemplateFourAloneDiagnostic, [])
ItemAtHead = selected("ItemAtHead", l9c.AtTheHead, [n for n in l9c.AtTheHead.__dict__ if n.startswith("test_")])
ItemAfterReintegration = selected("ItemAfterReintegration", l9c.AfterReintegration,
                                 [n for n in l9c.AfterReintegration.__dict__ if n.startswith("test_")])
ItemCopy = selected("ItemCopy", l9c.SameKeyCopy, ["test_the_original_items_review_is_admitted_beside_a_copy"])
ItemCopyAfter = selected("ItemCopyAfter", l9c.SameKeyCopyAfter, ["test_the_original_items_review_is_admitted_beside_a_copy"])

ForeignRevert = selected("ForeignRevert", foreign.Revert, ["test_a_revert_with_its_slots_integrates",
    "test_a_partial_revert_owes_nothing_and_integrates"])
ForeignNoSlot = selected("ForeignNoSlot", foreign.NineUnreadable, [
    "test_an_item_owing_no_slot_proceeds_and_integrates"])
ForeignSubject = selected("ForeignSubject", foreign.SubjectVariant, [
    "test_withheld_until_an_acceptance_then_cited", "test_after_a_rejection_withheld_until_the_reader_reads",
    "test_the_control_reader_published_first"])
LocalCandidate = selected("LocalCandidate", local.Candidates, [
    "test_15_candidate_only_owner_bytes_and_a_later_acceptance"])


class ComparisonBuild:
    """Reuse the four-variant comparison with a journaled nested fixture and the real pass."""

    def runs(self, harness=None):
        original_scenario = foreign.scenario
        original = harness or foreign.RequestSet

        class ComparedBuild(RerunBuild, original):
            def build_requests(self):
                out = super().build_requests()
                self.assertTrue(self.r8_requests, "the comparison actually submitted through ServePass")
                return out

        for name in [n for n in dir(ComparedBuild) if n.startswith("test_")]:
            setattr(ComparedBuild, name, None)
        if harness is None:
            # scenario's labelled-decision return shape depends on harness=None.
            with mock.patch.object(foreign, "RequestSet", ComparedBuild):
                return {(readable, removed): original_scenario(readable, removed)
                        for readable in (True, False) for removed in (False, True)}
        return {(readable, removed): original_scenario(readable, removed, ComparedBuild)
                for readable in (True, False) for removed in (False, True)}


class MemoryChecksRemoved(ComparisonBuild, foreign.MemoryChecksRemoved):
    pass


class RouteOneReadyBuild(RerunBuild, l7e.Seventeen):
    """The positive continuation of row 28, without an impossible not-due submission prefix."""

    def build_ready(self):
        result, x = self.submitted()
        uncertainty = {"obligation": self.item.id, "cause": "NO_ACCEPTED_PUBLICATION"}
        req, verdict, _ = self.reviewer_request(x, self.verdict(x, uncertainty=uncertainty, basis=self.judged(x)))
        self.assertIn(verdict["id"], self.admit(req).admitted)
        issued = next(i for i in self.issued if i.envelope["task_id"] == result["binding"]["task"])
        admission = l9b.UncertaintyDrift.admission_with_publisher(self)
        got = admission.admit(integration_request(issued, result["target"]["candidate"], len(self.entries()) - 1,
                                                  self.head()))
        return got, result, issued


for _name in [n for n in dir(RouteOneReadyBuild) if n.startswith("test_")]:
    setattr(RouteOneReadyBuild, _name, None)


class RouteOneReady(RouteOneReadyBuild):
    def test_the_reviewed_uncertainty_integrates_through_the_pass(self):
        """A10 #17 / R114: matching uncertainty accepted by REVIEW(X), ACCEPT, no codes, published."""
        got, result, issued = self.build_ready()
        self.assertEqual(len(self.r8_requests), 1, "the continuation submitted through the pass")
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()))
        self.assertEqual(self.derive().s.integrated, {issued.envelope["task_id"]: got.position})
        from .test_gate_lift_l7d import INTEGRATION_REF
        from ._fixtures import git
        self.assertEqual(git(self.product, "rev-parse", INTEGRATION_REF), result["target"]["candidate"])


class ContractReadyBuild(RerunBuild, contract.CaseC):
    """The positive R125 continuation, preserving both allowed shapes of the result's first request."""

    def build_ready(self, candidates):
        result, x, cand, issued = self.pending_x(candidates)
        got, verdict = self.review(x, uncertainty={"obligation": self.o.id, "cause": "NO_ACCEPTED_PUBLICATION"})
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()))
        req = self.integrating(issued, cand)
        self.assertEqual(req["claims"], [])
        got = self.put(req)
        return got, x, issued


for _name in [n for n in dir(ContractReadyBuild) if n.startswith("test_")]:
    setattr(ContractReadyBuild, _name, None)


class ContractReady(ContractReadyBuild):
    def test_the_reviewed_contract_integrates_with_empty_claims(self):
        """R124/R125/R127: ACCEPT, no codes, CONTRACT ends and PLAN_ACCEPT is owed."""
        for candidates in (True, False):
            with self.subTest(candidates=candidates):
                if not candidates:
                    self.doCleanups()
                    self.setUp()
                got, x, issued = self.build_ready(candidates)
                self.assertEqual(len(self.r8_requests), 1, "each shape submitted through the pass")
                self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()))
                self.assertEqual(self.section()["integrates"], x)
                self.assertEqual(self.wf().s.integrated, {issued.envelope["task_id"]: got.position})
                self.assertEqual(self.contracts(), [])
                self.assertTrue([o for o in self.wf().obligations if o.kind == "PLAN_ACCEPT"])


class ReapplicationReadyBuild(RerunBuild, pub.Reapplication):
    """Row 4's new-enactment continuation; the old-enactment probes stay Admission controls."""

    def build_reapplication(self, fence):
        from ._fixtures import git
        if fence:
            _, admission, n, _, _, _, base = self.fenced()
            self.assertEqual(admission.admit(self.decision_request(self.fence_attention(n), "ACCEPT")).refused, ())
        else:
            self.review()
            base = self.head()
            publisher = self.publisher()
            admission = self.composed(publisher)
            publisher.before_swap = lambda: self.set_ref(self.foreign_on(base))
            n = self.submit(admission).position
            admission.admit(self.human_request())
            self.assertEqual(self.classes()[n], "OVERTAKEN")
            base = self.head()
        self.assertEqual(self.route(), "re-dispatch")
        old_x = self.x
        self.task = self.issue_for(self.o)
        git(self.product, "checkout", "-q", "--detach", base)
        self.result, self.x = self.submission(self.task, files={"records.md": "# Records\nRe-applied.\n"})
        self.cand = self.result["target"]["candidate"]
        self.assertEqual(self.admit(self.signed(self.task, [self.result])).decision, "ACCEPT")
        self.review()
        before = len(self.r8_requests)
        got = self.submit(admission)
        self.assertEqual(len(self.r8_requests), before + 1, "the new enactment submitted through the pass")
        return got, old_x, base


for _name in [n for n in dir(ReapplicationReadyBuild) if n.startswith("test_")]:
    setattr(ReapplicationReadyBuild, _name, None)


class ReapplicationReady(ReapplicationReadyBuild):
    def test_new_enactment_on_the_fence(self):
        self.assert_reapplication(True)

    def test_new_enactment_after_overtaken(self):
        self.assert_reapplication(False)

    def assert_reapplication(self, fence):
        """362af9f N6 / row 4: new enactment ACCEPT, no codes, INTEGRATES onto the held head."""
        got, old_x, base = self.build_reapplication(fence)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()))
        section = self.bodies()[got.position]["admission"]
        self.assertEqual((section["integrates"], section["base_commit"]), (self.x, base))
        self.assertNotEqual(self.x, old_x)
        self.assertEqual(self.state().integrated[self.task.envelope["task_id"]], got.position)
        self.assertEqual(self.ref(), section["admitted_commit"])


class DriftReadyBuild(RerunBuild, l9b.UncertaintyDrift):
    """S-28 #38/#40 item branch: re-review records the drifted cause, then X integrates."""


for _name in [n for n in dir(DriftReadyBuild) if n.startswith("test_")]:
    setattr(DriftReadyBuild, _name, None)


class DriftReady(DriftReadyBuild):
    def test_drift_rereview_then_integrates_through_the_pass(self):
        """L9a addendum #38: (INTEGRATE, []); #40's item branch, after REVALIDATE(R1)."""
        from . import test_gate_lift_l3d as l3d
        from ._fixtures import record
        self.corrupt()
        result, x = self.submitted()
        issued = next(i for i in self.issued if i.envelope["task_id"] == result["binding"]["task"])
        before = {"obligation": self.item.id, "cause": "NO_ACCEPTED_PUBLICATION"}
        req, bound, _ = self.reviewer_request(x, self.verdict(x, uncertainty=before, basis=self.judged(x)))
        self.assertIn(bound["id"], self.admission.admit(req, self.head()).admitted)
        self.publish()
        w = self.w()
        self.assertEqual(w.conformance(result["id"]).uncertainty, (self.item.id, "UNPARSEABLE"))
        self.assertFalse(w.review_records_uncertainty(bound["id"], x))
        (revalidate,) = [o for o in w.obligations if o.kind == "REVALIDATE" and o.target == {"record": bound["id"]}]
        now = {"obligation": self.item.id, "cause": "UNPARSEABLE"}
        admission = self.admission_with_publisher()
        rereviewer = self.issue_for(revalidate)
        verdict = self.bind(self.verdict(x, uncertainty=now, basis=self.judged(x)), rereviewer)
        own = self.bind(record("TASK_RESULT", target={"task": rereviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(l3d.REVIEWER_SLOTS)}), rereviewer)
        decision = self.admission.admit(self.signed(rereviewer, [verdict, own]), self.head())
        self.assertIn(verdict["id"], decision.admitted, decision)
        accepted = self.integrate(admission, issued, result)
        self.assertEqual(len(self.r8_requests), 1, "the drift continuation submitted through the pass")
        self.assertEqual((accepted.decision, accepted.reasons, accepted.refused), ("ACCEPT", (), ()), accepted)
        self.assertEqual(Workflow(self.derive()).s.integrated, {issued.envelope["task_id"]: accepted.position})


# The expected count includes EVERY negative submission, including both CONTRACT shapes and late retries.
WITHHELD = (
    (ContractRouteOneBuild, "test_end_to_end_both_first_request_shapes", "review", 4),
    (MemoryAtIntegrationBuild, "test_16_candidate_result_at_integration_and_after_an_absorption", "conformance", 2),
    (MixedDiagnosticBuild, "test_check_5_one_result_with_a_stale_has_and_template_four", "conformance", 1),
    (NonQualifyingBuild, "test_a_non_qualifying_review_alone_does_not_discharge", "review", 1),
    (PrincipalReviewBuild, "test_a_lost_review_ends_x_beside_a_non_qualifying_current_one", "ended", 1),
    (ReapplicationBuild, "test_the_fence_form", "finished", 2),
    (ReapplicationBuild, "test_the_overtaken_form", "finished", 2),
    (RouteOneBuild, "test_route_one", "review", 1),
    (TemplateFourDiagnosticBuild, "test_observed_codes_after_recovery", "conformance", 1),
    (UncertaintyDriftBuild, "test_a_drifted_cause_waits_for_a_review_that_records_it", "review", 1),
)


class StopBoundaries(unittest.TestCase):
    """Every excluded control is withheld; the original Admission control only advances fixture history."""


def stop_guard(cls, name, kind, count):
    def check(self):
        fixture = cls()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        through_pass = fixture.through_pass
        withheld = []  # survives CaseC's setUp between its two first-request shapes

        def checked(admission, request):
            before = len(fixture.r8_requests)
            try:
                return through_pass(admission, request)
            except RerunStopped as stopped:
                self.assertEqual(stopped.kind, kind)
                self.assertEqual(len(fixture.r8_requests), before, "the pass withheld this control")
                withheld.append(stopped.kind)
                # Keep the original control's real Admission result, never synthesize a pass decision.
                return _ADMIT(admission, request)

        fixture.through_pass = checked
        getattr(cls.original_fixture, name)(fixture)
        self.assertEqual(withheld, [kind] * count, "every negative submission in the original history")
    check.__doc__ = f"{cls.original_fixture.__name__}.{name}: all {count} {kind} controls withheld (I6/R7/F73)."
    return check


for _cls, _method, _kind, _count in WITHHELD:
    setattr(StopBoundaries, f"test_{_cls.__name__.removesuffix('Build')}_{_method.removeprefix('test_')}",
            stop_guard(_cls, _method, _kind, _count))
del _cls, _method, _kind, _count


# Conservative overlap: §5 rows 6/13 cite these RA trajectories as well as L9d's stronger discriminators.
OriginalLateFence = selected("OriginalLateFence", l7e.FenceRoutes, [
    "test_a_late_publication_after_a_real_fence", "test_aba_a_foreign_reset_to_B_n_after_the_swap_is_fenced"])
OriginalMerge = selected("OriginalMerge", l7e.Branches, ["test_merge_with_no_declaring_record"])
