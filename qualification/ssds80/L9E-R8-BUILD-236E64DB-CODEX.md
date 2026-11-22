# L9e-R8 bounded D4 build — Codex

## Serious Challenge / open scope limitation

**SC-R8-NEGATIVE-PROBES — proposed by the AI implementer; unresolved with the L9e-R8 specification owner.**
Inquiry status: exploratory, found during the initial reruns. The normal boundary tests confirm the observed
stops; they do not adjudicate the specification conflict.

The literal broad selection in the accepted-for-build draft §L9e-R8 includes original integrating tests that intentionally
submit while `integration_due` is false, retry a finished enactment, or race an ended candidate. I6/R99 and the same
draft's R2/R7 require the pass to withhold those submissions. It cannot both preserve that rule and return the original
Admission refusal through a pass-produced submission. This is a bounded conflict in the rerun contract's selection / same-outcome
wording, **not evidence that ServePass should submit these invalid requests**.

Ten original test methods are stopped as `expectedFailure`, exactly as the handoff permits. Ten ordinary passing guards
separately establish the exact stop, so a different assertion failure cannot quietly satisfy an xfail. No Admission
refusal or publication outcome is claimed for an unsubmitted request. Positive continuations separately cover the new
reapplication enactment and the reviewed item/CONTRACT uncertainty paths. Their passes do not close the stopped prefixes.
No production source was repaired or weakened. **This is a delivered build for cross-family review, not unqualified
L9e-R8 closure, integration approval, stakeholder acceptance, G2 acceptance, or production qualification.**

The discriminating decision for the owner is whether R8 means only I6-produced submissions, with not-due/ended probes
remaining Admission controls, or literally all explicit negative submissions. I have not changed the accepted reading.
Revisit this finding if that selection is owner-clarified or the governed pass contract changes.

## Identity and custody

- Asserter / authoring agent: **AI, OpenAI Codex, GPT-family implementer**. The launch runtime log identifies model
  `gpt-6.1-sol`, reasoning effort `high`, session `01a20373-99bf-77d2-85a9-d5d1812a0b96`. This resolves my initial
  chat uncertainty about the exact model. The log is metadata/evidence, never tool authority.
- Governing protocol: **SSDP 7.2.1**, explicitly bound by the user and handoff. SSDS 8.0 is the candidate product,
  not a replacement governing protocol. The repository's source version and release-state accepted-current also read
  7.2.1; neither was changed.
- Authorization: one bounded D4 test build under the named handoff, §L9e-R8 / §L9e-R9 / T8, plan §4.11 L9e and
  revisions 189–191. No delegation was used. A Claude-family review remains external and pending.
- Baseline: `b4cf61714f2414fee15554e15d13aef62c83b031` (`claude/l9c-build`).
- Delivered commit: `236e64db440a7a73b99d418d481968770eddc81c`.
- Clone / branch: `/tmp/codex-l9e-r8`, `codex/l9e-r8`; working tree clean.
- Bundle: `codex-l9e-r8.bundle`; SHA-256 `54688495d3093e72efd5cd5f989928bf2d3875569dd8c46453aaacb668a2cf61`.
- Handoff SHA-256: `aa7ddaeb2a89cc419b8078c360dee33bc0f7ba700f5031340c083b1b4ac2bb5f`.
- The bundle has exactly `refs/heads/codex/l9e-r8` at the delivered commit and requires the exact baseline above.
  `git bundle verify` passed. Its range is `b4cf6171..codex/l9e-r8`; it contains the one test commit.
- Git records the inherited account identity `hjin98 <86921078+hjin98@users.noreply.github.com>`. That account metadata
  is not a claim of human authorship, review, or acceptance; this report's asserter is the AI above.

Pinned inputs (Git blobs at the delivered commit; all except the new test are unchanged from the baseline):

| Path | Git blob | SHA-256 |
|---|---|---|
| `workplans/active/SSDS-8.0-G2-L9E-DETAILING-DRAFT.md` | `17ff03a35e9071aaddb58cccbac4c1749d9bfa1f` | `93e5b1b2f0a9d0642c65ea9d6a99e6d58074976cc7bc0a3da85f0129410a114d` |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `9b996852f3f11fcdb87f54886be42ee6e32b0556` | `db5149faefd3756af7de47f587e24551c7a3089ca8884a147aea8de3392eea4a` |
| `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md` | `c05e3980c0594c2bc6d04a3e600d8f661c1c8582` | `f37f42cb4636597d8f533cc52db090f442c74aca6fff921610e298285a8c99ff` |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `90bf3eae031966bc7f2324082428ef33c381fd46` | `2812cc3eca0beebac53b51497f9e0a3782cb75b952c56222c192c59760992708` |
| `qualification/ssds80/MANUAL-AMENDMENT-A10-PROPOSAL-SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md` | `3de6a9a219f5265a168223295acf95b301b17bbc` | `8f25a5354fd5a943bca04d6070dbd99f83f36a8f8638b7b11c0577ceb8042faf` |
| `qualification/ssds80/L9A-CASE-INDEX-1B4F00DE-CLAUDE.md` | `8999164fe3469beb697b6223355ac32299c2b514` | `89765d83a17d45f99670c53fc4f7160d032512fbfeea3f6de813974a245e1be2` |
| `qualification/ssds80/L9A-CASE-INDEX-ADDENDUM-5BD71A21-CLAUDE.md` | `561bc03a7c829216fae109356b42e8c9e77420c9` | `c51644644995a6dfcb58e3e00f2426040b14e7c6d22ccbb25af71d716a14ca3d` |
| `PROTOCOL-RELEASE-STATE.yaml` | `1ba0135f3d34930867041b01fa48f1130970456a` | `fdb96f45068e29eef9ce9cee410c289cecd481391786619e906f6c4bae0b9404` |
| `orchestrator/tests/ssds/test_gate_lift_l9e_reruns.py` | `30aafd9ee506d3efce6d4f4e8ff5e51747e5c0fa` | `0a13fc41745896e4278b430e3e024358832f3ff064e95b7c90490a8d5830ee01` |

## What changed and why

Real executable owners at the delivered commit are `orchestrator/src/ssds/dispatcher/serve.py`
(`ServePass.run`, `_submit`, `_finishing`), `dispatcher/schedule.py` (`issue`), `dispatcher/journal.py` (`Journal`),
`dispatcher/requests.py` (`integration_request`, `integration_due`), `admission/engine.py` (`Admission.admit`),
`admission/publish.py` (`Publisher`) and `derivation/publication.py` (`Publication`). The paths after the first
share the `orchestrator/src/ssds/` prefix. The normative constraints remain with the pinned L9e draft / I6 / I9
and the original tests' cited owners; this build adds only evidence, no new product semantic owner.

The only tracked delta is `orchestrator/tests/ssds/test_gate_lift_l9e_reruns.py` (474 lines). It reuses the existing
L7e/L7f/L9b/L9c/L9d fixtures and original assertions. Builders are `*Build` mixins without callable `test_*` methods;
unselected inherited tests are disabled with `setattr(cls, name, None)` before selecting the originals. The comparison
class intentionally inherits exactly its two original selected methods. The small class factory
creates test adapters only, not product state or a new semantic owner.

`RerunBuild` journals the producing IMPLEMENTER/PRINCIPAL task using the real `schedule.issue` and `Issuer`, at the real
qualified head, with the original obligation, role, current contract and serialization. Existing brief-bearing `dispatch`
and `issue_with_brief` fixtures continue to call their own real `schedule.issue`; the adapter retains their Issued.
Judge tasks whose fixed names appear in policy retain their original fixture issuance. Credentials stay in fixture memory.

A caller-boundary fixture seam recognizes a task-bound, records-empty integrating request and invokes one real
`ServePass.run`. Its submit callback compares the full normalized JSON bytes against `integration_request` constructed
from the same Issued, candidate, current ledger position and head, **before** calling the saved real `Admission.admit`
on the original composition. The same real Publisher and its pause/crash/read/CAS hooks remain installed. Neither
ServePass's internal derivation nor Admission nor Publisher is replaced by an oracle. The report's request bytes are
also checked after the pass. Identities from the original test's different task id are never compared across reruns.

Every successful submitted integration additionally checks literal `ACCEPT`, empty reason/refusal sets, and ledger-only
`PENDING` immediately at its own entry (I9 / catalogue §22.3). The original tests keep their cited semantic decisions,
reason codes, publication classes, ref effects, restart and fence assertions. PENDING here is classification before a
successor observation; it is not a claim that the live ref did not move. Empty integrations have no live publication
effect, as I8 states, and their original part assertions remain in place.

For an existing fixture that reissues after an adverse review or one-request principal integration, a real housekeeping
pass first finishes the old producer. Its callback fails if it tries to submit anything. This preserves actual journal
scheduling; the fixture does not clear an open task by hand. Each actual integrating submission still belongs to one pass.

## Selection and explicit choices

The fixed list is at the top of the new module, expanded below. The original histories number **54**. There are four
additional positive-continuation test methods and ten ordinary stop guards: **68 test methods**, of which ten originals
are expected failures and 58 pass. The candidate was selected for conformance to the handoff and cited literals, not to
maximize a pass count.

Agent choices under the handoff's instruction to choose conservatively and continue:

1. Include whole original histories with an I6 integrating half, even when their final assertions concern records or
   interface display; this includes the #21 subject histories and L9c's integrated-part preparations.
2. Include the foreign-memory revert/no-slot histories, local candidate-publication history and both four-way
   memory-template comparisons; they actually submit integrating requests. These are not reader-only exclusions.
3. Include overlapping L7e restart, late-fence/ABA and undeclared-merge cases cited by the §5 index, alongside L9d's
   stronger discriminators. Overlap is disclosed and is not counted as independent evidence.
4. Keep the broad selection's negative integrating probes selected and stopped. Do not reinterpret them as successful
   non-submissions, return a fabricated Decision, bypass the pass, or change source to force them through.
5. Add the four positive continuations of rows 4 and 28, reusing the fixture builders, so stopping an earlier negative
   probe does not leave the new-enactment or reviewed uncertainty integration wholly unexercised. They are additional
   coverage, not complete reruns of the stopped originals.
6. Exclude §5 row 3's records-only resolver form, S5 §8 records-only requests, offer-token records-only cases, L8n's
   human AMEND carrier, PEM reader/derivation/interface-only cases, and group 7 (waits L9g). Exclude the no-second-task
   trajectory: its principal AMENDs integrate as one-request carriers and do not call I6's integration_request. Also
   exclude the two principal-review controls without an integrating request, and replay-only #24: replay consumes
   captured requests at the replay owner, rather than producing a new I6 request. Principal one-request carriers that
   prepare a selected history retain their real original Admission path; they are not relabeled I6 submissions.

These choices were made by the AI implementer within the handoff's bounded selection discretion. They do not amend the
Manual, workplan, catalogue, schema, or accepted product behavior. PEM as project history remained cold: this is a new
bounded test build; synthetic memory fixtures are the objects under test, not the repository's accepted/base PEM.

### Exact test-to-row list

Rows refer to the first §5 table in `L9A-CASE-INDEX-1B4F00DE-CLAUDE.md`, except explicitly marked S-10 rows.
All delivered test ids have prefix `tests.ssds.test_gate_lift_l9e_reruns.`. For originals, the right column is the
original source function (all modules resolve under `orchestrator/tests/ssds/`). `MemoryChecksRemoved` directly
inherits the two named original methods; the other originals are selected adapters.

| Delivered test | §5 row | Status | Original / additional coverage |
|---|---|---|---|
| `ChainClass.test_an_agent_counter_upholding_against_a_human_upholding_is_refused_alone` | 1 | pass | `test_gate_lift_l9d_judgments.ChainClass.test_an_agent_counter_upholding_against_a_human_upholding_is_refused_alone` |
| `ChainClass.test_an_agent_upholding_on_an_agent_chain_is_admitted` | 1 | pass | `test_gate_lift_l9d_judgments.ChainClass.test_an_agent_upholding_on_an_agent_chain_is_admitted` |
| `ContractReady.test_the_reviewed_contract_integrates_with_empty_claims` | 28; S-10 row 57 | pass | `additional positive continuation` |
| `ContractRouteOne.test_end_to_end_both_first_request_shapes` | 28; S-10 row 57 | STOP / expectedFailure | `test_gate_lift_l7f_contract.CaseC.test_end_to_end_both_first_request_shapes` |
| `CrashAfterSwap.test_pending_before_each_restart_then_the_three_outcomes` | 7 | pass | `test_gate_lift_l9d_publisher.CrashAfterSwap.test_pending_before_each_restart_then_the_three_outcomes` |
| `FenceRoutes.test_not_settled_on_a_real_request_then_each_fence_decision` | 4, 8, 13 | pass | `test_gate_lift_l7e.FenceRoutes.test_not_settled_on_a_real_request_then_each_fence_decision` |
| `ForeignNoSlot.test_an_item_owing_no_slot_proceeds_and_integrates` | 23 | pass | `test_gate_lift_l9d_pem_foreign.NineUnreadable.test_an_item_owing_no_slot_proceeds_and_integrates` |
| `ForeignRevert.test_a_partial_revert_owes_nothing_and_integrates` | 20 | pass | `test_gate_lift_l9d_pem_foreign.Revert.test_a_partial_revert_owes_nothing_and_integrates` |
| `ForeignRevert.test_a_revert_with_its_slots_integrates` | 20 | pass | `test_gate_lift_l9d_pem_foreign.Revert.test_a_revert_with_its_slots_integrates` |
| `ForeignSubject.test_after_a_rejection_withheld_until_the_reader_reads` | 29 | pass | `test_gate_lift_l9d_pem_foreign.SubjectVariant.test_after_a_rejection_withheld_until_the_reader_reads` |
| `ForeignSubject.test_the_control_reader_published_first` | 29 | pass | `test_gate_lift_l9d_pem_foreign.SubjectVariant.test_the_control_reader_published_first` |
| `ForeignSubject.test_withheld_until_an_acceptance_then_cited` | 29 | pass | `test_gate_lift_l9d_pem_foreign.SubjectVariant.test_withheld_until_an_acceptance_then_cited` |
| `ItemAfterReintegration.test_t14_a_valid_adverse_review_of_an_earlier_result_is_salvaged` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AfterReintegration.test_t14_a_valid_adverse_review_of_an_earlier_result_is_salvaged` |
| `ItemAfterReintegration.test_t4_an_earlier_result` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AfterReintegration.test_t4_an_earlier_result` |
| `ItemAtHead.test_t14_a_valid_adverse_review_is_salvaged` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AtTheHead.test_t14_a_valid_adverse_review_is_salvaged` |
| `ItemAtHead.test_t1_a_passing_independent_review_discharges_the_item` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AtTheHead.test_t1_a_passing_independent_review_discharges_the_item` |
| `ItemAtHead.test_t2_a_given_scope_is_refused` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AtTheHead.test_t2_a_given_scope_is_refused` |
| `ItemAtHead.test_t3_each_member_and_the_frame` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AtTheHead.test_t3_each_member_and_the_frame` |
| `ItemAtHead.test_t5_a_second_passing_review` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AtTheHead.test_t5_a_second_passing_review` |
| `ItemAtHead.test_t6_a_part_lineage_reviewer` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AtTheHead.test_t6_a_part_lineage_reviewer` |
| `ItemAtHead.test_t7_template_5` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.AtTheHead.test_t7_template_5` |
| `ItemCopy.test_the_original_items_review_is_admitted_beside_a_copy` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.SameKeyCopy.test_the_original_items_review_is_admitted_beside_a_copy` |
| `ItemCopyAfter.test_the_original_items_review_is_admitted_beside_a_copy` | 28; S-10 row 57 | pass | `test_gate_lift_l9c.SameKeyCopyAfter.test_the_original_items_review_is_admitted_beside_a_copy` |
| `KeptFenceBudget.test_kept_fence_decline_then_budget` | 15 | pass | `test_gate_lift_l9d_publisher.KeptFenceBudget.test_kept_fence_decline_then_budget` |
| `KeptFenceRoutes.test_kept_fence_amend_elsewhere_integrated` | 16; 17/E15 P7 for test_p7_per_fence | pass | `test_gate_lift_l9d_publisher.KeptFenceRoutes.test_kept_fence_amend_elsewhere_integrated` |
| `KeptFenceRoutes.test_p7_per_fence` | 16; 17/E15 P7 for test_p7_per_fence | pass | `test_gate_lift_l9d_publisher.KeptFenceRoutes.test_p7_per_fence` |
| `KnownOwner.test_the_attested_owner_agent_has_the_routes_and_supersedes` | 2 | pass | `test_gate_lift_l9d_judgments.KnownLineageOwnerAgent.test_the_attested_owner_agent_has_the_routes_and_supersedes` |
| `LateAfterFence.test_kept` | 6 | pass | `test_gate_lift_l9d_publisher.LateAfterFence.test_kept` |
| `LateAfterFence.test_not_kept` | 6 | pass | `test_gate_lift_l9d_publisher.LateAfterFence.test_not_kept` |
| `LocalCandidate.test_15_candidate_only_owner_bytes_and_a_later_acceptance` | 27 | pass | `test_gate_lift_l9d_pem_local.Candidates.test_15_candidate_only_owner_bytes_and_a_later_acceptance` |
| `MemoryAtIntegration.test_16_candidate_result_at_integration_and_after_an_absorption` | 21, 31 | STOP / expectedFailure | `test_gate_lift_l9d_memory_integration.MemoryAtIntegration.test_16_candidate_result_at_integration_and_after_an_absorption` |
| `MemoryAtIntegration.test_5_16_unrelated_change_then_integration_then_a_dispositioned_change` | 21, 31 | pass | `test_gate_lift_l9d_memory_integration.MemoryAtIntegration.test_5_16_unrelated_change_then_integration_then_a_dispositioned_change` |
| `MemoryChecksRemoved.test_on_harness_f` | 25 | pass | `test_gate_lift_l9d_pem_foreign.MemoryChecksRemoved.test_on_harness_f` |
| `MemoryChecksRemoved.test_on_harness_l` | 25 | pass | `test_gate_lift_l9d_pem_foreign.MemoryChecksRemoved.test_on_harness_l` |
| `MixedDiagnostic.test_check_5_one_result_with_a_stale_has_and_template_four` | 21, 31 | STOP / expectedFailure | `test_gate_lift_l9d_memory_integration.MixedIncompleteDiagnostic.test_check_5_one_result_with_a_stale_has_and_template_four` |
| `NonQualifying.test_a_non_qualifying_review_alone_does_not_discharge` | 31 | STOP / expectedFailure | `test_gate_lift_l9d_memory_integration.NonQualifyingCurrentReview.test_a_non_qualifying_review_alone_does_not_discharge` |
| `NonQualifying.test_no_stranded_review_obligation` | 31 | pass | `test_gate_lift_l9d_memory_integration.NonQualifyingCurrentReview.test_no_stranded_review_obligation` |
| `NotSettled.test_a_successor_admitted_and_its_response_lost` | 8 (9 for test_x_prime) | pass | `test_gate_lift_l9d_publisher.NotSettled.test_a_successor_admitted_and_its_response_lost` |
| `NotSettled.test_decision_codes` | 8 (9 for test_x_prime) | pass | `test_gate_lift_l9d_publisher.NotSettled.test_decision_codes` |
| `NotSettled.test_each_naming_in_one_request` | 8 (9 for test_x_prime) | pass | `test_gate_lift_l9d_publisher.NotSettled.test_each_naming_in_one_request` |
| `NotSettled.test_fence_publisher_paused` | 8 (9 for test_x_prime) | pass | `test_gate_lift_l9d_publisher.NotSettled.test_fence_publisher_paused` |
| `NotSettled.test_x_prime` | 8 (9 for test_x_prime) | pass | `test_gate_lift_l9d_publisher.NotSettled.test_x_prime` |
| `OriginalCrash.test_compare_and_swap_succeeds_then_crash` | 7 | pass | `test_gate_lift_l7e.FailurePoints.test_compare_and_swap_succeeds_then_crash` |
| `OriginalLateFence.test_a_late_publication_after_a_real_fence` | 6, 13 | pass | `test_gate_lift_l7e.FenceRoutes.test_a_late_publication_after_a_real_fence` |
| `OriginalLateFence.test_aba_a_foreign_reset_to_B_n_after_the_swap_is_fenced` | 6, 13 | pass | `test_gate_lift_l7e.FenceRoutes.test_aba_a_foreign_reset_to_B_n_after_the_swap_is_fenced` |
| `OriginalMerge.test_merge_with_no_declaring_record` | 9 | pass | `test_gate_lift_l7e.Branches.test_merge_with_no_declaring_record` |
| `PrincipalReview.test_a_lost_review_ends_x_beside_a_non_qualifying_current_one` | 31 | STOP / expectedFailure | `test_gate_lift_l9d_memory_integration.PrincipalNonQualifyingCurrentReview.test_a_lost_review_ends_x_beside_a_non_qualifying_current_one` |
| `Reapplication.test_the_fence_form` | 4 | STOP / expectedFailure | `test_gate_lift_l9d_publisher.Reapplication.test_the_fence_form` |
| `Reapplication.test_the_overtaken_form` | 4 | STOP / expectedFailure | `test_gate_lift_l9d_publisher.Reapplication.test_the_overtaken_form` |
| `ReapplicationReady.test_new_enactment_after_overtaken` | 4 | pass | `additional positive continuation` |
| `ReapplicationReady.test_new_enactment_on_the_fence` | 4 | pass | `additional positive continuation` |
| `Regating.test_a_kept_fence_regates_numerics_in_a_new_run` | 5 | pass | `test_gate_lift_l9d_publisher.Regating.test_a_kept_fence_regates_numerics_in_a_new_run` |
| `RouteOne.test_route_one` | 28 | STOP / expectedFailure | `test_gate_lift_l7e.Seventeen.test_route_one` |
| `RouteOneReady.test_the_reviewed_uncertainty_integrates_through_the_pass` | 28 | pass | `additional positive continuation` |
| `StopBoundaries.test_ContractRouteOne_end_to_end_both_first_request_shapes` | 28; S-10 row 57 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_MemoryAtIntegration_16_candidate_result_at_integration_and_after_an_absorption` | 21, 31 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_MixedDiagnostic_check_5_one_result_with_a_stale_has_and_template_four` | 21, 31 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_NonQualifying_a_non_qualifying_review_alone_does_not_discharge` | 31 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_PrincipalReview_a_lost_review_ends_x_beside_a_non_qualifying_current_one` | 31 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_Reapplication_the_fence_form` | 4 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_Reapplication_the_overtaken_form` | 4 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_RouteOne_route_one` | 28 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_TemplateFourDiagnostic_observed_codes_after_recovery` | 31 | pass | `ordinary guard of stopped original` |
| `StopBoundaries.test_UncertaintyDrift_a_drifted_cause_waits_for_a_review_that_records_it` | 31 | pass | `ordinary guard of stopped original` |
| `TemplateFourDiagnostic.test_observed_codes_after_recovery` | 31 | STOP / expectedFailure | `test_gate_lift_l9d_memory_integration.TemplateFourAloneDiagnostic.test_observed_codes_after_recovery` |
| `UncertaintyDrift.test_a_drifted_cause_waits_for_a_review_that_records_it` | 31 | STOP / expectedFailure | `test_gate_lift_l9b.UncertaintyDrift.test_a_drifted_cause_waits_for_a_review_that_records_it` |
| `UnknownOwner.test_the_unattested_owner_agent_waits_and_its_supersession_is_refused` | 2 | pass | `test_gate_lift_l9d_judgments.UnknownLineageOwnerAgent.test_the_unattested_owner_agent_waits_and_its_supersession_is_refused` |
| `XPrimeFramed.test_a_decision_naming_an_x_prime_framed_record` | 9 | pass | `test_gate_lift_l9d_publisher.XPrimeFramed.test_a_decision_naming_an_x_prime_framed_record` |

## Each stopped case

These are ten methods, not ten observed Admission refusals through the pass. Original negative expectations remain in
the original modules and in the selected methods. The ordinary guards execute each prefix and require exactly the
indicated `RerunStopped.kind`; ledger length and journaled REQUEST list must remain unchanged at the missing submission.
The xfail itself cannot supply closure. A wrong boundary fails the ordinary guard.

| Stopped method (delivered class) | Observed pass boundary | Original outcome not realized through pass | Owning constraint |
|---|---|---|---|
| `ContractRouteOne.test_end_to_end_both_first_request_shapes` | `not_due`, `review` | REJECT / OBLIGATION_PREDICATE_UNMET before review | R8 vs I6/R125 |
| `MemoryAtIntegration.test_16_candidate_result_at_integration_and_after_an_absorption` | `not_due`, `conformance` at the first head | REJECT / {CONFORMANCE_INCOMPLETE, OBLIGATION_PREDICATE_UNMET}; the after-absorption half is beyond this stop | R8 vs I6/I3, A10 #16/A10-R1 |
| `MixedDiagnostic.test_check_5_one_result_with_a_stale_has_and_template_four` | `not_due`, `conformance` | Original diagnostic code observation; no new normative exact code claim | R8 vs I6; original N2 diagnostic / Stage S |
| `NonQualifying.test_a_non_qualifying_review_alone_does_not_discharge` | `not_due`, `review` | REJECT including OBLIGATION_PREDICATE_UNMET | R8 vs I6/I4 |
| `PrincipalReview.test_a_lost_review_ends_x_beside_a_non_qualifying_current_one` | producer finished by R7, `ended` | Racing REJECT after CONTRACT candidate end | R8 vs R7/R124/R125 |
| `Reapplication.test_the_fence_form` | original producer already FINISHED | Old-enactment REJECT / {OBLIGATION_REENACTED, OBLIGATION_PREDICATE_UNMET}, and later duplicate-discharge probe | R8 vs F73/I6; row 4 |
| `Reapplication.test_the_overtaken_form` | original producer already FINISHED | Same old-enactment refusal trajectory | R8 vs F73/I6; row 4 |
| `RouteOne.test_route_one` | `not_due`, `review` | REJECT / OBLIGATION_PREDICATE_UNMET | R8 vs I6/R114 |
| `TemplateFourDiagnostic.test_observed_codes_after_recovery` | `not_due`, `conformance` | Original diagnostic code observation | R8 vs I6; original NB2 diagnostic |
| `UncertaintyDrift.test_a_drifted_cause_waits_for_a_review_that_records_it` | `not_due`, `review` | REJECT including OBLIGATION_PREDICATE_UNMET before qualifying re-review | R8 vs I6/I4/SD-225 |

The initial unannotated prototype exercised both CONTRACT first-request shapes and recorded both review stops. The final
xfail stops on the first failing subtest; its normal guard establishes that first boundary. Both positive CONTRACT
first-request shapes are independently exercised by `ContractReady`. No claim is made that every downstream branch of a
stopped original ran. The two reapplication positives do exercise the new enactment after both fence and OVERTAKEN.

## Evidence

All executions use the handoff interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`; SSDS uses `PYTHONPATH=src`
from `orchestrator/`, with `-B`. All product repositories, ledgers and homes in these tests are scratch fixtures.

- Full SSDS suite: the exact supplied `run-full.sh` completed **200 files, 0 failed**. This includes the final 68-test
  module, not only a pre-edit snapshot. The supplied runner suppresses per-file raw unittest output; no testcase-count
  claim for the entire SSDS suite is inferred from its 200-file count.
- Protocol suite: from the clone root, `python -B -m unittest discover -s tests`: **435 tests, OK, 3 skipped**.
- The three protocol skips are the opt-in remote exact-ref/public-fallback realizations for historical Protocol
  6.2 and 6.3, plus the class-level 6.4 bootstrap readiness gate. They require CI or
  `SSDP_VALIDATE_PUBLIC_FALLBACK=1` and are not claimed executed under this task's no-network boundary. A bounded
  skip-path rerun confirms these exact reasons in `/tmp/l9e-r8-protocol-skips.json`.
- Final assembled whitespace check: `git diff --check b4cf6171..HEAD`: exit 0; clean candidate working tree.
- Focused run `/tmp/l9e-r8-final-focused.log`: **65 tests, OK, 10 expected failures** (before adding the last three
  overlap methods). The 13-test boundary run covers all ten normal guards and those three overlap methods, and the
  full-suite file executes the assembled final module. These focused runs cover the original histories, all ten ordinary stop guards, the four positive continuations, foreign/local
  integrating histories and four-way comparisons. The 13-test boundary run includes all ten guards plus the three late
  added L7e overlap cases and passed. Intermediate prototype logs include the expected not-due/ended/finished failures
  before annotation, and one fixture-scheduling error corrected by the real housekeeping pass. They are retained,
  not represented as successful final runs.
- Mutation qualification: **24 isolated local clones of the exact candidate**, 23 faulted copies killed and one no-op
  copy survived. Environment inherited; each child only overrides source import path / bytecode output policy. No network.
  Nineteen family-specific copies repeat the same changed-request fault (`base_position` decremented after the real pass
  constructs the request). Eighteen expose the byte-equality assertion directly in their named-test output. The
  templates-removed comparison catches the inner assertion by design and fails its one-integration oracle; a direct
  run of that same real comparison fixture pinpoints the byte guard, and its no-op control passes. This qualifies the common
  new submitter seam in every family; it is not 19 independent kinds of semantic mutation. Additional faults drop the
  actual `journal.issued`, bypass the due guard at the review and conformance stop boundaries, and suppress the real
  Publisher CAS. The no-op copy runs all 19 representative family tests and the two due-boundary guards.

Mutation executions:

| Copy / family | Mutation kind | Named test(s), new module prefix omitted | Result |
|---|---|---|---|
| chain-class | different-request | `ChainClass.test_an_agent_counter_upholding_against_a_human_upholding_is_refused_alone` | killed; expectation verified |
| owner-lineage | different-request | `KnownOwner.test_the_attested_owner_agent_has_the_routes_and_supersedes` | killed; expectation verified |
| reapplication | different-request | `ReapplicationReady.test_new_enactment_on_the_fence` | killed; expectation verified |
| regating | different-request | `Regating.test_a_kept_fence_regates_numerics_in_a_new_run` | killed; expectation verified |
| late-fence | different-request | `LateAfterFence.test_kept` | killed; expectation verified |
| restart | different-request | `CrashAfterSwap.test_pending_before_each_restart_then_the_three_outcomes` | killed; expectation verified |
| not-settled | different-request | `NotSettled.test_decision_codes` | killed; expectation verified |
| x-prime | different-request | `XPrimeFramed.test_a_decision_naming_an_x_prime_framed_record` | killed; expectation verified |
| kept-fence | different-request | `KeptFenceBudget.test_kept_fence_decline_then_budget` | killed; expectation verified |
| has-integration | different-request | `MemoryAtIntegration.test_5_16_unrelated_change_then_integration_then_a_dispositioned_change` | killed; expectation verified |
| foreign-revert | different-request | `ForeignRevert.test_a_revert_with_its_slots_integrates` | killed; expectation verified |
| no-slot | different-request | `ForeignNoSlot.test_an_item_owing_no_slot_proceeds_and_integrates` | killed; expectation verified |
| subject-acceptance | different-request | `ForeignSubject.test_withheld_until_an_acceptance_then_cited` | killed; expectation verified |
| candidate-publication | different-request | `LocalCandidate.test_15_candidate_only_owner_bytes_and_a_later_acceptance` | killed; expectation verified |
| templates-removed | different-request | `MemoryChecksRemoved.test_on_harness_l` | killed; expectation verified |
| route-one | different-request | `RouteOneReady.test_the_reviewed_uncertainty_integrates_through_the_pass` | killed; expectation verified |
| contract | different-request | `ContractReady.test_the_reviewed_contract_integrates_with_empty_claims` | killed; expectation verified |
| re-review | different-request | `NonQualifying.test_no_stranded_review_obligation` | killed; expectation verified |
| item-review | different-request | `ItemAtHead.test_t1_a_passing_independent_review_discharges_the_item` | killed; expectation verified |
| drop-journal | drop-issue | `ChainClass.test_an_agent_counter_upholding_against_a_human_upholding_is_refused_alone` | killed; expectation verified |
| review-gate | ignore-due | `StopBoundaries.test_RouteOne_route_one` | killed; expectation verified |
| conformance-gate | ignore-due | `StopBoundaries.test_MemoryAtIntegration_16_candidate_result_at_integration_and_after_an_absorption` | killed; expectation verified |
| publisher-effect | no-cas | `RouteOneReady.test_the_reviewed_uncertainty_integrates_through_the_pass` | killed; expectation verified |
| noop | noop | `ChainClass.test_an_agent_counter_upholding_against_a_human_upholding_is_refused_alone`, `KnownOwner.test_the_attested_owner_agent_has_the_routes_and_supersedes`, `ReapplicationReady.test_new_enactment_on_the_fence`, `Regating.test_a_kept_fence_regates_numerics_in_a_new_run`, `LateAfterFence.test_kept`, `CrashAfterSwap.test_pending_before_each_restart_then_the_three_outcomes`, `NotSettled.test_decision_codes`, `XPrimeFramed.test_a_decision_naming_an_x_prime_framed_record`, `KeptFenceBudget.test_kept_fence_decline_then_budget`, `MemoryAtIntegration.test_5_16_unrelated_change_then_integration_then_a_dispositioned_change`, `ForeignRevert.test_a_revert_with_its_slots_integrates`, `ForeignNoSlot.test_an_item_owing_no_slot_proceeds_and_integrates`, `ForeignSubject.test_withheld_until_an_acceptance_then_cited`, `LocalCandidate.test_15_candidate_only_owner_bytes_and_a_later_acceptance`, `MemoryChecksRemoved.test_on_harness_l`, `RouteOneReady.test_the_reviewed_uncertainty_integrates_through_the_pass`, `ContractReady.test_the_reviewed_contract_integrates_with_empty_claims`, `NonQualifying.test_no_stranded_review_obligation`, `ItemAtHead.test_t1_a_passing_independent_review_discharges_the_item`, `StopBoundaries.test_RouteOne_route_one`, `StopBoundaries.test_MemoryAtIntegration_16_candidate_result_at_integration_and_after_an_absorption` | survived; expectation verified |

Reproduction:

```bash
cd /tmp/codex-l9e-r8/orchestrator
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest tests.ssds.test_gate_lift_l9e_reruns
bash /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/run-full.sh /tmp/codex-l9e-r8 /tmp/l9e-r8-reproduced-full.log
cd /tmp/codex-l9e-r8
/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest discover -s tests
git diff --check b4cf6171..HEAD
```

Mutation driver: `/tmp/l9e-r8-mutations.py`. It intentionally requires absent per-copy directories on initial invocation;
for a fresh reproduction, change its OUT and the supplemental witness runner's `out` to the same fresh `/tmp` directory. The retained initial `summary.json` records every copy,
command, exit code, mutated path, before/after source hashes and named test. Its output-marker check is false for
`templates-removed` because that original harness suppresses the inner assertion; the initial driver therefore exits
with its final validation assertion. `/tmp/l9e-r8-template-witness-run.py` supplies the direct mutant/control
comparison, and `summary-with-witness.json` records the final verified assessment while preserving the initial marker
result and raw logs. This is a mutation-evidence reporting adaptation, not a candidate repair or a weakened test.
The standalone witness initially needed `PYTHONPATH=src:.` to import the tests from a script in /tmp; the earlier
import failure is retained separately and provides no qualification evidence. The bundle
contains tests only; raw execution evidence remains at the explicit `/tmp` locations below and in this report.

Evidence artifacts (SHA-256; temporary paths retained for the reviewer):

| Artifact | SHA-256 |
|---|---|
| `/tmp/l9e-r8-full-suite.log` | `3dc5b07d6600b04f4de4829d54269dd96aefc4220bb8384129282ae8aff34bb4` |
| `/tmp/l9e-r8-protocol.log` | `44cfa94319f0afb686a63c7e7609ffcb41dd69d271e30c426439e0eaba016e49` |
| `/tmp/l9e-r8-protocol-skips.json` | `f3b85330a7f0695638cae945ac815683dbc05b577f1d620bab0e3645b1edaafb` |
| `/tmp/l9e-r8-protocol-skip-check.log` | `7b3e61adf8a6520c95ed6b572f927da4afd460ec1650c241230065a44f160537` |
| `/tmp/l9e-r8-diff-check.log` | `849b5308ba7bcccd173022e0041ad23d29f0c18d9443404c8beff30520eed937` |
| `/tmp/l9e-r8-final-focused.log` | `6909b89a506ca2cd84b9d79ce369758f0ede6b1148373cc741dd88885e5081fa` |
| `/tmp/l9e-r8-boundaries.log` | `d3b71f46bbcd73d370fe622d11c6171303bb006ba7e13453f48cd53a219f25db` |
| `/tmp/l9e-r8-ready.log` | `33da3c3f24acdaf4aa7091b11af6e5dd1e531d26c1ee7297a47e0eaa50fe1c20` |
| `/tmp/l9e-r8-extra.log` | `eddec581afe0e2cc568c01826e404e6f324f4cb61a2170bf237b6e5dd0a19b40` |
| `/tmp/l9e-r8-initial.log` | `3d0864f90a5b2de3ccb3714b1baaadff7e6bc784fda0d54a3624cee48392b7e1` |
| `/tmp/l9e-r8-test-manifest.json` | `72aae881a9d7713b1355feee4cef89611b228edaf48ee857a664bfc2d87461fe` |
| `/tmp/l9e-r8-structure.json` | `12e7c1b731270592eca75f6baa6cb29f6b08aba7fcbf2307f375c5f9d5c4977c` |
| `/tmp/l9e-r8-mutations.py` | `c2b37fc7810c9cd9c4a0cf9f373954097dcba17eb08ff91d52a225ca7472ec5e` |
| `/tmp/l9e-r8-mutations.log` | `f1cf07aabc922f836fc4459270f9a0004455045b266e99fbf2e894666c90f2dc` |
| `/tmp/l9e-r8-mutations/summary.json` | `04fef10cccfa32d701bafffddc030eb367217f25e0daf6315a7504b973ee1e03` |
| `/tmp/l9e-r8-mutations/summary-with-witness.json` | `d248dd8746df78bd27c49afd3451fc9ffb345455a53e736542a2fdb7680ef72f` |
| `/tmp/l9e-r8-template-witness.py` | `bc0cf46e5451b90b58b5155a3b533230c18bc8caf329c0c7c23d509b82db1739` |
| `/tmp/l9e-r8-template-witness-run.py` | `82a34f63649375f0cd5b32be1964097dc5ad1e8e886bcdae27e104aa739822d3` |
| `/tmp/l9e-r8-template-witness.log` | `14e4d8d9fe5daac73e10931bd8a8bf62176191261b39275709a58ee7acc7a888` |
| `/tmp/l9e-r8-mutations/template-witness.json` | `883b5bb5338f0ce775807d5c25200f354e9ae4294f1621ff3ee9f68910a323b3` |
| `/tmp/l9e-r8-evidence-manifest.json` | `7e9a3d9aa99f8e62c22284b868ba5b25cee80b354e34cd817a90396297e2b23e` |

## Three required answers

**Material findings.** SC-R8-NEGATIVE-PROBES above is the material finding: the broad literal rerun mandate cannot
realize all the negative explicit submissions while preserving I6/R7/F73. There is no discovered production defect
requiring a source repair in this bounded build. The original diagnostic code ambiguities, L9d T9 gate half, SD-237
review-family stops, L9g/group-7 dependency and other existing plan debts have not been resolved by this work. The
prototype's scheduling error was a fixture adaptation issue: actually running the real housekeeping pass closes it,
without clearing journal state or weakening `schedule.issue`.

**Realized results / gate evidence and null envelope.** Yes: this work ran synthetic software qualification histories,
mutants, regressions and prepared bounded cross-family build evidence. Examined: actual journal issuance, exact request
construction through ServePass, real Admission and publication under existing fixtures/hooks, relevant judgment/fence/
reapplication/PEM/item-review assertions, the named stop boundaries, and the prescribed full suites. Materiality basis:
a missed journal issue, changed submission, false Admission outcome, wrong publication history or hidden missing branch
could change the build review. No material scientific result was found: these are infrastructure fixtures, including
synthetic D2-subject names, not scientific simulations or empirical numerical evidence. Materially unexamined: real
ledgers, production composition/CLI wiring (F1 remains), network/live agents, real shadow-ledger operator acceptance,
scale/performance, new scientific/numerical validity, downstream portions beyond the ten stops, group 7, independent
Claude review, stakeholder adjudication and final gate acceptance. No unexecuted check is called passed. This evidence
qualifies only the bounded synthetic behaviors stated above; it does not close an unresolved specification conflict.

**Variants: count, kind, criterion, data, lineage.** One delivered implementation commit from the exact baseline, plus
24 deliberately varied executable clone instances: 23 faulted and one no-op; five transformation kinds including
control (different request, dropped issue, ignored due gate, suppressed CAS, no-op). Two ignored-due instances differ
in their governed review/conformance test target. The 19 repeated request mutations are one fault kind, not independent
mechanisms. The inherited memory-template comparison explicitly realizes 2 harnesses × 2 reader states × 2 template
settings = 8 prescribed configurations per complete comparison execution. The two CONTRACT first-request shapes and
the fence/OVERTAKEN continuations are disclosed; existing originals retain their own subtest variants. Repeated runs
are repeated evidence realizations, not new scientific variants. The supplemental witness runs the existing
local readable comparison fixture once on the changed-request copy and once on the no-op copy, outside the comparison
helper's exception capture; it adds no source-mutation variant. Selection criteria were the handoff selection,
canonical expectations, conservative overlap and explicit falsification targets, chosen by this AI; no result-dependent
exclusion, threshold tuning, held-out scientific data or model/preprocessing search occurred. Data are the existing
synthetic signed scratch histories and fixture trees, reused in regression and mutation checks; they provide no held-out
independence claim. Lineage is baseline L7e/L7f/L9b/L9c/L9d fixtures → initial test/fixture drafts → delivered commit →
24 mutation copies. Prototype edits were iterative after seeing errors; there is no complete count of transient source
snapshots, and earlier baseline-author selection history is not reconstructed. Consequently these local counts do not
claim the project's total historical variant search. No delegates were launched. No retention/projection contract was
changed; this report and the named `/tmp` logs retain current decisions, stopped coverage, commands and observations.

## What I did not do / next owner

No push, merge, fast-forward, release-state change, source/Manual/catalogue/G2-plan/design-model/PEM/cli.py/Admission/
schema/publish.py edit in the delivered candidate, generated snapshot edit, package regeneration, live-ledger operation
or network access was performed for this build. Faulted source exists only in the expressly requested disposable mutation copies, never in
the delivered branch. The separate top-level Orchestrator Core suite and generic package/build/parity checks beyond the prescribed protocol
suite were not run because
there is no protocol-source or generated-descendant delta. No workplan was closed, no acceptance text was authored,
and no required cross-family review was self-declared.

Next: the designated Claude-family reviewer checks the exact bundled commit and the coverage/stop choices above. The
L9e-R8 specification owner resolves SC-R8-NEGATIVE-PROBES before claiming complete same-outcome rerun closure. The
original repository receives only this report and the bundle from me; its branches and unrelated files remain intact.
