(Saved by the coordinator from the repairing subagent's final message; content as reported.)

# 7b-iv repair after Codex Sol's NO-PASS (review of 5f24c2ff): Claude-family D4 author report

I worked under governing SSDP 7.2.1, in one Claude-family author context with no subagents. This is a repair, not a review, integration, stakeholder acceptance or G2/G3/G4.

## Serious Challenges, blockers and open questions

- **No new SERIOUS CHALLENGE.** The inherited ones stay open: SC-L9T1-1 (G4 part), SC-G2, SC-7BI-S23-PLAN-WRITE-1/Q10, and SC-GP-R1 with C75/Q11 and C76/Q12.
- **New blocking finding F-REVAL-1 (D4, pre-existing, not repaired).**
  - **Trigger:** on /4, a cutover's own frame acceptance `j` is bound to tenure n, and its basis later breaks.
  - **Effect:** `j` still answers the ACCEPT on its exact triple. Readiness is `ANSWERED`, so it is never dispatched again, but discharge stays `OPEN`. No `REVALIDATE(j)` is derived.
  - **Cause:** `Workflow._was_current` reads `j`'s currency in the admitted state at `j`'s position, where a frame acceptance never counted.
  - **Why it is a defect:** Manual §10.3 counts a stranded obligation as a defect, and §10.2 provides REVALIDATE as the route.
  - **Where it reproduces:** on the repaired-iii base 29f8d9c1 and on the repair, in a plain changed cutover with no fence or round trip. Logs: `repair-evidence/probes/p_bb-base-29f8d9c1.log` and `p_bb-repair.log`.
  - **Test:** recorded as the blocking `expectedFailure` `test_phase_g_7biv_recovery.Reapplication.test_t15_broken_basis_answer_is_not_stranded_blocking`.
  - **Not fixed** because it is outside the handoff's repair list and sits in a 7a/7b-i owner. It needs a decision and a repair at the REVALIDATE/answer owner.
- **B2 gate cells are unchanged and still blocking.** The four `expectedFailure` positives and their ordinary companions are as built. T8's placeholder core and the third-exit `self.fail` remain, disclosed.
- **SD-257 is not extended.**
- **RQ-3 is still an open owner question.** It is now pinned by a test labelled "PINNED, not accepted".

## Repairs

### B1: adverse answers across tenures
- **Owner:** `derivation/workflow.py: Workflow._answers`.
- **Predicate:** on /4 (`CUTOVER_RULESET`), an ACCEPT answer is excluded iff it is **passing** and `not Support.counts_for_tenure(rid, subject)`. This is decided from the Manual, not taken from the reviewer's diagnostic.
- **Why adverse answers get no tenure or currency term of their own:**
  - Manual §1.6: acceptance belongs to a tenure, but objections survive tenure changes.
  - §5.10(c): an adverse ACCEPTANCE reaches the same triple "in any frame or tenure".
  - §5.10(d,g) and §10.4: whether it closes the obligation `REFUSED` is discharge's existing `stands_adverse` reading.
  - §10.3: an adverse answer closes the obligation, and answering already requires `acts(rid)` plus the exact target.
  - The existing `_revalidations` owner states the same thing: "an adverse judgment's currency is irrelevant (§5.10 (d))".
- **Unchanged:** the D1/D2 run filter, and the passing exclusion (j1 or jpre in a re-cutover frame still answers nothing).
- **Tests** in `test_phase_g_7biv_recutover.AdverseAnswer`:
  - The review's signed history is adopted as `test_adverse_acceptance_across_tenure`, with all four rows: `_answers` keeps the adverse answer; discharge is `REFUSED`; readiness is `ANSWERED` and the real Dispatcher issues no ACCEPT; conditions are `(True, True, False, True, True, True)` with integration `ENACTMENT_CUTOVER`.
  - A control, `test_passing_answers_keep_the_tenure_filter_beside_a_standing_adverse_one`, checks the passing exclusion still holds next to the adverse answer.
- **Cache:** bumped `ssds-derivation/13` to `/14`, with a history comment.
- **Changed expected values (all cache literals; owner R9/SD-254 plus this repair):**
  - `test_gate_lift_l7b` and `test_phase_g_7biv_replay`: /13 becomes /14.
  - `test_phase_g_7biii_replay`: /13 becomes /14, and /13 is added to the refused keys.
  - `test_phase_g_7biii_compatibility` and `test_phase_g_7biv_compatibility`: /13 is added to the refused keys.
  - No other existing assertion changed.

### N4: the two stronger oracles
- **Run filter:** `Reapplication.test_t14_t15_d1_d2_old_run_pass_is_no_answer_and_the_task_is_dispatchable` covers D1 and D2. The old-run PASS on the exact triple is not an answer, and readiness is not `ANSWERED`.
- **Two-witness discriminator:** `test_phase_g_7biv_unit.NativeDestinationWitnesses.test_native_unit_destination_with_two_frame_acceptances_binds_the_selected_one`. It is labelled as pinning the built selected-witness preflight binding, not as a claim that D3 requires exactly one witness to bind.
- **Survivor mutants re-run serially:**
  - Removing the run filter is **killed** (both D1 and D2 fail).
  - Partly opening `native_continuation` is **killed on the binding oracle** (`2 != 1`). In the first run it was killed by a precondition assertion. I moved that assertion after the binding checks and re-ran the mutant.
- **Wording correction to the build report:** its "three guards equivalent on reachable histories" claim is withdrawn for two of the three.
  - The run-filter guard is **not workflow-equivalent**: without it, an old-run PASS answers the ACCEPT and suppresses dispatch.
  - The partial-exemption guard is **not equivalent** at native unit destinations: two same-frame acceptances both bind.
  - Only the `then < held` clause keeps a bounded invariant argument, limited to valid re-cutover histories. It is not exhaustive equivalence, and I did not re-test it.

### N3: T14 unit leg
- Adopted as `test_phase_g_7biv_recovery.UnitReapplication.test_t14_unit_reapplication_with_retained_output_review_basis`.
- The review's basis is the item plus content on `s1`, `s2` and `ssds.manifest` (asserted exactly).
- Results: review admitted; integration `ACCEPT` with no reasons; no MODE_TRANSITION copied; `u` stays in `s2`; tenure stays n; the old acceptance is in ACC; `ok(s2)`; validity T.
- This replaces the build's `REVIEW_BASIS_MINIMUM` boundary claim, which came from an insufficient review basis.

### RQ-3
`OpenOwnerQuestion.test_rq3_pins_todays_legacy_era_own_frame_witness_binding_k2_not_accepted` pins today's behaviour: `j0` is the condition-3 witness, the integration is ACCEPT, `bind(j0)` is k2 and not k1. It is labelled as pinning, not accepted.

## B3: each row's disposition (all realized at the real owners on signed histories unless stated)

- **T2: realized.** `Identity.test_t2_task_relabel_on_the_same_transformation_is_no_new_enactment`.
  - After the rollback, a new task re-submits X1's exact base and candidate. That record is refused `OBLIGATION_DISCHARGED`, and nothing is admitted.
  - `enactment(x1)` stays e1, integrated once.
  - An integrating request bound to the new task is `REJECT` with `{OBLIGATION_DISCHARGED, OBLIGATION_PREDICATE_UNMET, OBLIGATION_REENACTED}`.
  - Mode and tenure stay kb's.
- **T7: realized,** in `test_phase_g_7biv_unit.SecondRecordContinuity`, with the second crossing's record admitted last.
  - Compromise cutoff at the record's position `p_c`: exactly `{ENACTMENT_MISSING}`, non-merit, nothing moves, the carrier stays pending.
  - Cutoff after `p_c`: the crossing integrates, and ACC holds only the new carrier's acceptance.
  - Loss after `p_c`: `cont` is false; `ENACTMENT_MISSING` appears among the reasons, together with `OBLIGATION_PREDICATE_UNMET` because the loss also withholds the review; no `ENACTMENT_CUTOVER`; nothing moves.
  - With-continuity leg: **exact earlier boundary.** `CONTINUITY_ATTESTATION` is refused `SCHEMA_UNSUPPORTED` because its producer is staged (as ii-T26 pins).
  - Loss between the two crossings: **exact earlier boundary.** The second record is refused `ENACTMENT_FRAME: the carrier needs its bound accepted…`, because the plan acceptance precedes the loss (T27's boundary).
- **T10: realized.** `Overtaken.test_t10_missing_ancestry_classifies_unknown_and_never_rolls_back`.
  - On the same history the composition's graph classifies `OVERTAKEN`.
  - Ancestry that cannot answer, and absent ancestry, both give `UNKNOWN`.
  - Mode stays NATIVE with tenure n.
- **T15: realized.**
  - Broken basis (`test_t15_broken_basis_record_on_the_exact_restored_triple_does_not_count`): `j` on the exact restored r1 also cites `design`, and the reapplication changes `design`. `counts_for_tenure` is true and `j` stays in the tenure's ACC set, but `current(j)` is F, validity is F and discharge is OPEN. The route gap is F-REVAL-1.
  - Other tenure (`test_t15_t24_other_tenure_record_on_the_exact_returned_triple_does_not_count`): a round trip r0→r1 (k1) → rollback → r1→r2 (n) → fence back to r1. j1 is on the exact returned triple but belongs to tenure k1, so it is not in ACC, validity is F, the ACCEPT on r1 is owed and j1 is not an answer.
- **T16: realized, plus one exact binding.**
  - Identity-broken after a settled, kept fence: `RollbackAfterFence.test_t16_identity_broken_stay_is_refused_after_a_settled_fence` is refused `ENACTMENT_ROLLBACK … gaining subject identity`.
  - Unit structural route after a fence: `UnitReapplication.test_t14_t16_unit_exit_after_the_recovered_fenced_entry`. After the recovered fenced entry, p's exit from s2 to LEGACY s4 integrates.
  - The unit-geometry contrasts are bound to inherited tests:
    - `test_phase_g_7biii_unit::Approval::test_t13_changed_destination_mode_is_ref_target_and_merit`
    - `test_phase_g_7biii_unit::Approval::test_t13_retained_subtree_drift_rejects_the_obsolete_approval`
    - `test_phase_g_7biii_unit::Atomic::test_t17_demoted_subject_root`
    - `test_phase_g_7biii_unit::Atomic::test_t17_two_roots_all_or_none`
    - `test_phase_g_7biii_unit::Window::test_t14_no_record_is_struct_mode_mixed_and_nothing_moves`
  - **Binding argument:** the 7b-iv delta touches only `support.py`, `workflow.py` and `history.py`, not the rollback or unit-approval owners. After the reapplication the manifest is restored (no quarantine) and the admitted structure is fence-invariant (§1.6).
  - **Residual:** a contrast attempted while the old manifest is still quarantined is not isolated.
- **T17: realized.**
  - `FenceDecisions.test_t17_not_settled_exact_replay_stays_refused_then_a_fresh_decision_answers`: NOT_SETTLED from the entry that settles n; the exact replay adds no entry and stays refused; a fresh request answers (re-dispatch); NATIVE, tenure n and F are unchanged.
  - `FenceDecisions.test_t17_late_publication_after_the_fence_keeps_native_governance`: LATE_PUBLICATION's CRITICAL attention replaces the fence attention; NATIVE n is kept.
  - `Reapplication.test_t17_duplicate_discharge_of_the_fenced_carrier_after_reapplication`: exactly `{OBLIGATION_REENACTED, OBLIGATION_PREDICATE_UNMET, OBLIGATION_DISCHARGED}`.
- **T19: realized.**
  - `Manufactured.test_t19_a_witness_admitted_after_the_manufactured_integration_never_validates_it`: a host-signed later witness entry does not validate the manufactured k2, which stays Undecidable `ENACTMENT_CUTOVER` cold and warm; k2-1 stays LEGACY.
  - `Manufactured.test_t19_impossible_second_unit_entry_without_its_record_is_undecidable`: the manufactured entry is Undecidable at k; k-1 keeps u in LEGACY s4.
- **T21: realized** through the real `ready`/`issuable`/`brief_for`/`issue` chain.
  - `Consumers.test_t21_dispatcher_chain_around_the_round_trip`: no native ACCEPT for LEGACY s1; in the re-cutover frame the returned triple's ACCEPT is issued, governed NATIVE, with a brief; once answered it is never issued again; none after k2.
  - `Consumers.test_t21_t9_dispatcher_issues_the_returned_triples_accept_after_a_fence`: after a fence the ACCEPT on r0 is issued NATIVE, and after the native acceptance validity is T and none is issued.

## Commits on `claude/7b-iv-repair`

| Commit | Content |
|---|---|
| 444e66bb | `--no-ff` merge of 5f24c2ff onto 992b6f5f; no conflicts |
| d1c8214b | B1 |
| 653ac7d6 | N3/N4 |
| 9c0c8e69 | B3/RQ-3/F-REVAL-1 cell |
| 14c0017d | N4 oracle order and T15 assertion tidy (tests only) |

- Delta over the build: 11 files, +776/−15, all under `orchestrator/`.
- 23 new test methods, one of them an `expectedFailure`.
- `git diff --check 992b6f5f..HEAD` is clean.
- Author `hjin98 <86921078+hjin98@users.noreply.github.com>` with the requested trailer.
- I did not merge `claude/7b-ii-human-trial`.
- I did not edit the Manual, catalogue, register, workplans, models, PEM, protocol source or release state. No push, no main-repository commit, no network, no real ledger.

**Bundle:** `scratch-l9-2026-11-20/7b-iv-build/claude-7b-iv-repair.bundle`.
- Range `992b6f5f..claude/7b-iv-repair`, verified; prerequisites 992b6f5f and 29f8d9c1.
- Head `14c0017d830075b7d10312fffded4e7fc69020ce`, tree `29cc63b1e1d451923d81af9d7e6de3424f3fb8e0`.
- sha256 `c1668437eff98b18fe169ba9adcdb6f21cc63fb2348cc0e3c767026b3344d29c`.

## Evidence (`scratch-l9-2026-11-20/7b-iv-build/repair-evidence/`, see its `README.md`)

| Check | Result |
|---|---|
| Affected regression at 9c0c8e69 (`affected/`), 1 job | **44 modules OK, 0 failed**, 701 tests, 14 expected failures. Of those, 7b-iv's are the 4 gate cells plus F-REVAL-1. Modules: all 7a and 7b-i to 7b-iv modules, admission, derivation, `l7b`, `b12_gate_salvage`, `gate_producer_slice1`. Maximum start load 5.38. |
| Tests after the regression | Commit 14c0017d edited two test methods afterwards; both re-ran OK. |
| Mutants (`mutants/`), serial, each in its own orchestrator copy, `os.environ` inherited | **5/5 killed**: build's every-outcome filter, no tenure filter, adverse-only filter, run filter removed, exemption partly opened. Clone source hashes unchanged. Two mutants re-run after the oracle edit, both killed. |
| Retained-receipt replay (`replay/`), build 5f24c2ff vs repair 14c0017d | 21 receipts: 7a/7b-i, 7b-ii and the three 7b-iv stage fixtures. **0 differences** in modes, members, tenures, ACC and records at every prefix, and in the readiness, discharge and answer of all 59 final-head obligations. **90 old checkpoints refused and rebuilt**, 12 of them `/13`. Warm equals cold. |
| Full SSDS suite | **Not run**, as instructed; owed to the coordinator. |

## Deviations and not done
- **Not done:** the full SSDS suite; a repair for F-REVAL-1; resolution of B2 and RQ-3; L9g/L10 hand-back.
- **T7 loss leg:** asserts `ENACTMENT_MISSING` among the reasons, not as the only reason, because the loss also withholds the review.
- **T16 residual:** contrasts while the old manifest is still quarantined are not isolated.

## Required answers

1. **Material findings:**
   - B1 repaired with the predicate above.
   - Two of the build's equivalence claims are falsified, and the wording is corrected.
   - The T14 unit leg is a positive.
   - F-REVAL-1 is a pre-existing stranded ACCEPT answer.
   - Two exact continuity boundaries are confirmed: the staged `CONTINUITY_ATTESTATION` producer and the carrier-item `ENACTMENT_FRAME`.
   - No scientific findings. No agents were launched.

2. **Realized results / gate evidence:**
   - **Produced and ran:** synthetic engineering qualification evidence only. No scientific realized results and no gate acceptance; the gate cells stay blocking.
   - **Examined:** the B1 owner and its Manual owners; the 23 new tests; 44 affected modules; 5 mutants plus 2 re-runs; 21 receipts on two trees; three probes on base and repair.
   - **Not examined:** the full suite; real ledgers or production; G4 or recovery; the passing-gate chain and D1/D2 gate legs; PLAN; the 7b-ii human trial; concurrency and performance.

3. **Variants evaluated:**
   - **Product source:** one adopted B1 predicate, decided from the owners before execution. Three B1 counterfactual mutants and two N4 mutants, all selected to falsify; none was chosen for favourable outcomes.
   - **Test changes made after seeing results:**
     - T2: dropped a nonexistent `item_key` binding.
     - T7: compromise via an own head-observing lifecycle helper, after `AdmissionHalted` from the fixture helper's genesis observation.
     - T15 broken basis: the expectation changed from "not in ACC" to "in ACC, not current", per the ACC and currency owners. The expected REVALIDATE was absent, which became F-REVAL-1 plus its `expectedFailure`.
     - Units fixture: `publish_after_fence` taken from `Recut`.
     - N4: assertion order changed so the binding oracle is what kills, after the first mutant was killed by a precondition.
     - T15/T24: `StopIteration` turned into a clean assertion.
   - **Probes:** T2, T7 and F-REVAL-1 (the last on two trees).
   - **Data:** synthetic signed fixtures only, no held-out data. One lineage, built on the attributed build history and review.
