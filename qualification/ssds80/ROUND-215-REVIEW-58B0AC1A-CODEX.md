# Round-215 combined code review — 58b0ac1a

## Serious Challenges, blockers and decisions

**No new SERIOUS CHALLENGE established.** Preserve SC-L9T1-1's G4 part, SC-G2, SC-7BI-S23-PLAN-WRITE-1/Q10, and SC-GP-R1 with C75/Q11 and C76/Q12. SD-250–SD-254 are the task-bound build oracles; the scheduled Manual/catalogue/register amendments remain separate work. This review changes no authority or acceptance state.

**Overall: NO-PASS.** The bounded repairs below conform on the examined surface, but the required passing-gate qualification remains blocking. A green unittest result with expected failures does not qualify those consumers.

| Part | Verdict | Decision |
|---|---|---|
| A — 7b-iv repair | **NO-PASS** | Prior B1 and B3 repaired within the specific coverage limits below; B2 remains blocking pending Q16 and actual qualification. RQ-3/Q17 remains pinned, not accepted. |
| B — F-REVAL-1 | **PASS, bounded /4 repair** | Admission-frame historical currency is supported, including a fresh discriminator against integration-time currency. Frozen-system stranding remains an owner question. |
| C — F-7BII-HUMAN-TRIAL-1 | **PASS, bounded repair** | Failed native effects stay out of the human request trial; qualified controls and ordinary refusal/salvage semantics remain. This does not give the whole 7b-ii/iii work a passing qualification verdict. |

Q15's iii gate cells and Q16's iv cells remain blocking. Any competent stakeholder continuation decision would still leave the unexecuted positive consumers unqualified and would establish neither G3 nor G4. Review PASS on B/C is not stakeholder acceptance, integration, release, production activation or live-ledger qualification.

## Binding and independence

Governing **SSDP 7.2.1**. Asserter: Codex, GPT-family AI reviewer; task-assigned **gpt-6.1-sol**, without independent runtime-model attestation. No agents were launched. Claude-family authorship is attributed by the handoff. This was not blind: author reports, earlier GPT-family review files and resumed probe work were read. Shared authorities, fixtures, oracles and Git/Python/signature tooling limit epistemic independence.

| Object | Immutable identity |
|---|---|
| Candidate `claude/round-215-code` | `58b0ac1aa002ee1a40cd71885fb80cafdf6f05fd` |
| Candidate tree | `b6c5e11bf7c9e9a76262ac92405d3831e415bdbc` |
| Assembly baseline, plan revision 214 | `992b6f5f6ed09c459ef2e7eca18c05035ccf0d50` |
| iv repair endpoint | `14c0017d830075b7d10312fffded4e7fc69020ce` |
| F-REVAL-1 / human-trial repair | `a499c780af3022ed69f7f963cd764dd67172513f` / `6c788891b0abf1c46b62e0b4a5e64ccb7bab6de2` |
| Governing plan blob | `0610541f1ea90498fc920399163c9dc868b95271` |
| Manual / catalogue blobs | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` / `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Stakeholder record / shadow register blobs | `3e6d68728bd800ad6a35eb6af0564c6c9661252e` / `d08bc4b1b132f10e77f616132387c68f036da871` |

Release-state owner: `PROTOCOL-RELEASE-STATE.yaml`, accepted-current 7.2.1; public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. No identity was inferred from branch age or version-looking names. Exact owner blobs and SHA-256s are in [identity.json](review/identity.json). Main's working plan/iii/iv documents differ from the candidate; the frozen candidate owners, including the SD-250–SD-254 rebinding, govern this review. The loaded protocol roles/references match candidate bytes.

The merge has **no overlapping changed files** between the two branches from 992b6f5f. Every human-repair changed file is byte-identical to 6c788891; every other repair changed file is byte-identical to a499c780. Main remained at `bc9b8dc7bd5294b85c206548ccb34e684025a326` with a clean tracked tree. The review clone remained clean. No main-repository commit, push, network tool call or real-ledger operation was performed. Main writes are confined to this report and its authorized `review/` evidence directory. PEM stayed cold: this bounded review needs no history-derived capability or mature-mechanism replacement claim.

## Part A — 7b-iv repair

### B1 closed: adverse answer versus permissive tenure eligibility

Owner: `Workflow._answers`, `Support.counts_for_tenure`; Manual §§1.6, 5.10(c,d,g), 10.3–10.4. The added /4 tenure exclusion belongs on **passing ACCEPT answers**. An adverse acceptance's objection reaches the same triple across frames/tenures, independently of its currency. Answering still requires the existing acting-record/exact-target conditions; discharge reads whether the objection stands. `_revalidations` likewise correctly excludes adverse judgments from currency-based revalidation.

The original independent probe now passes: unchanged-byte cutover at **k1=9**, authenticated `ACCEPTANCE FAIL`, rollback at **kb=11**, then another carrier's prospective native frame. The adverse record acts and stands, remains an answer, gives **REFUSED / ANSWERED**, and condition 3 remains missing: `(True, True, False, True, True, True)`. No permissive acceptance is supplied by preserving that refusal. See [fresh A probes](review/a_review_probes.log).

The independent converse control also passes: an adverse record of **another pending enactment** still objects in S1 but does not act in this re-cutover frame. It is **not** an answer and the unanswered obligation stays OPEN. No newly erroneous closure was found. The existing run filter remains: D1/D2 old-run PASS answers nothing and readiness waits on the revising review instead of becoming ANSWERED. See [new controls](review/reviewer_probes.initial.log).

### B2 remains blocking: passing-gate qualification

Fresh diagnostics execute iv's four expected-failure methods and their two ordinary companions. The positive methods fail before admitting a passing gate decision. They do not qualify the D1/D2 second cutover, the gated third exit, or the dependent T8/T9/T10/T14/T17/T24 consumer legs. The companions retain the actual per-record refusal, absent gate, refused integration and preserved governance state.

T8's placeholder core and the third-exit test's unfinished later consumer assertion remain disclosed. Opening a producer alone will not complete those tests: exact bound gate/core and real consumer receipts remain owed. SD-257 has not been extended by this review. Q16 remains with the stakeholder. [Gate traces](review/gate-diagnostics.log) expose the reached failures instead of treating expectedFailure as a pass.

### B3 closed within the following exact dispositions

These methods execute in the fresh full suite on the assembled candidate. Paths below are under `orchestrator/tests/ssds/`.

| Row | Real-owner evidence and disposition |
|---|---|
| T2 | `test_phase_g_7biv_recutover.Identity.test_t2_task_relabel_on_the_same_transformation_is_no_new_enactment`: a new task re-submitting X1 is refused `OBLIGATION_DISCHARGED`; the fresh integrating request retains the actual discharged/predicate/reenactment reasons, e1 remains integrated once, and mode/tenure do not change. |
| T7 | `test_phase_g_7biv_unit.SecondRecordContinuity`: cutoff at the second record removes approval and waits exactly `ENACTMENT_MISSING`; cutoff after it preserves the qualified crossing. Loss withholds approval and yields `ENACTMENT_MISSING` among the actual reasons, without a spurious condition-3 code. With-continuity stops at the staged `CONTINUITY_ATTESTATION` producer's `SCHEMA_UNSUPPORTED`; loss between crossings stops at carrier-item `ENACTMENT_FRAME` because its accepted basis crosses the loss. These are legitimate named earlier boundaries, **not positive continuity qualification**. |
| T10 | `test_phase_g_7biv_fence.Overtaken.test_t10_missing_ancestry_classifies_unknown_and_never_rolls_back`: the same signed history is OVERTAKEN with its graph, UNKNOWN with unavailable/absent ancestry; native mode and tenure persist. |
| T15 | `test_phase_g_7biv_recovery.Reapplication`: the exact-triple broken-basis record remains in the tenure's ACC set but is non-current, leaves discharge OPEN, and now derives REVALIDATE (Part B). The other-tenure exact-triple control neither counts nor answers. No claim that ACC membership alone establishes currency. |
| T16 | `RollbackAfterFence` tests the identity-broken stay and real outer halt/re-sign boundary. `UnitReapplication.test_t14_t16_unit_exit_after_the_recovered_fenced_entry` demonstrates actual realignment then a qualified native-to-legacy exit. Inherited geometry controls are exactly iii `Approval.test_t13_changed_destination_mode_is_ref_target_and_merit`, `Approval.test_t13_retained_subtree_drift_rejects_the_obsolete_approval`, `Atomic.test_t17_demoted_subject_root`, `Atomic.test_t17_two_roots_all_or_none`, and `Window.test_t14_no_record_is_struct_mode_mixed_and_nothing_moves`. The rollback/geometry owners are unchanged; after realignment the retained effective structure and ordinary approval route apply, with the composed positive showing that the prior fence does not bypass them. |
| T17 | `FenceDecisions` tests NOT_SETTLED, idempotent refused replay, fresh later decision, and late publication retaining native governance. `Reapplication.test_t17_duplicate_discharge_of_the_fenced_carrier_after_reapplication` pins the actual three-reason refusal. |
| T19 | `test_phase_g_7biv_replay.Manufactured` tests jpre-only, borrowed witness, a later acceptance witness, and impossible second unit entry, cold/warm, with the bad position Undecidable and earlier prefix readable. The new “future result” test is specifically a **future ACCEPTANCE**, not a fresh future-TASK_RESULT test. The latter premise has a bounded inherited binding to ii `Replay.test_t21_same_entry_first_result_is_not_a_held_carrier`: even a same-entry first result cannot supply the held carrier. Native effects fold before body records enter History; State/transformation discovery restricts to the requested prefix. iv changes no carrier-discovery owner. No future-result qualification is inferred merely from the new test's label. |
| T21 | `test_phase_g_7biv_recovery.Consumers` exercises actual `ready → issuable → brief_for → issue` around rollback/re-cutover and after a fence, with native/legacy routing and no repeated issuance after answering. This closes the previous journal/Renderer-only gap. |

**T16 residual is legitimate and remains visible:** arbitrary direct rollback contrasts while the old manifest is quarantined are not isolated or qualified. R6 explicitly permits ordinary native realignment first and requires either an actual supported route or an exact blocking owner. The delivered realignment-plus-exit supplies that route; the inherited controls do not establish behavior for every quarantined layout.

### N3/N4 and RQ-3

The adopted T14 unit positive and the fresh original reviewer probe both admit the retained-output review basis on `s1`, `s2`, `ssds.manifest`, integrate cleanly, preserve the native tenure, recover the old same-tenure acceptance, and give validity T. The earlier insufficient-review-basis boundary is not retained as an impossibility claim.

Both stronger N4 oracles are present and pass: old-run PASS is not an answer; two distinct same-frame native-destination acceptances discriminate the selected-witness binding. The latter pins the built mechanism, **not a D3 requirement that exactly one witness bind**. The two broad equivalence claims were correctly withdrawn. Only the `then < held` simplification retains its bounded valid-re-cutover invariant argument; no exhaustive manufactured-state equivalence is credited.

RQ-3 is freshly reachable again: legacy-frame j0 at position 6, first native k1=12, rollback kb=13, original carrier cutover k2=15; j0 binds k2, not k1. This is the existing **pinned, not accepted** behavior outside SD-254's decided actual-NATIVE-at-admission predicate. Q17 and the broader owner decision remain open.

## Part B — F-REVAL-1

No blocker found in the bounded /4 repair. `_was_current` reconstructs a non-acting-at-admission frame judgment's **historical currency in its own admission frame**, not merely its existence. Its result is a routing predicate; it does not make a record current, bind it to a tenure, or transfer a pending frame's permissive support into admitted state.

This follows Manual §8.3 step 6's frame-role currency check, §§10.2–10.3's no-stranding route, catalogue §10.2 and R15. Leaving the original ACCEPT answered is correct; reopening it for dispatch would evade the judgment-obligation rule. The repair belongs in the historical-currentness predicate used by REVALIDATE.

**The integration-time alternative is insufficient.** A new signed ordinary native carrier's acceptance is current in its frame at **p=11**; another item changes its `design` basis before that carrier's clean-rebased integration at **k=16**. The ordinary integration succeeds, but the acceptance is already non-current at k. The candidate derives the human-held READY REVALIDATE while ACCEPT stays ANSWERED/OPEN, and the real admitted-state Dispatcher offers neither an answered ACCEPT nor a human task. The integration-time counterfactual removes that actual route. [Positive](review/reviewer_probes.temporal-final.log), [counterfactual failure](review/reviewer_integration_currency.log).

Additional controls pass: a vetoed PASS that was never current in its admission frame gives `_was_current=False`; a fenced carrier's old triple and a rolled-back subject create no phantom REVALIDATE; the admitted-answer control remains supported. The historical fact alone is therefore not a revalidation trigger: the acting/dependency/answer/currentness conditions still matter. Ordinary pending-frame Workflow is checked directly; Dispatcher's explicit frame API is limited to pending cutovers, so no ordinary-frame Dispatcher support is claimed. The author's pending-cutover consumer test runs in the full suite and the mutation check.

Fresh serial mutants: author's pre-repair reading is killed by the ordinary and pending-cutover missing-route assertions; admitted and /2 controls pass. The independently designed integration-time reading is killed by the real missing-REVALIDATE assertion after k=16, not by a syntax/import error. [Specifications/restoration](review/b-mutants.json), [author mutant](review/author_m1_pre_repair.log).

/1–/3 retain the gated old reading. The /2 stranding pin passes as **reported defective frozen behavior, not acceptance of it**; whether to repair those systems remains an owner decision. No /1–/3 receipt replay was supplied. Cache `/15` is appropriate and prior cache keys remain refused/rebuilt.

## Part C — human-trial repair and merge

No blocker found in the bounded repair. On a valid resolved final Y, `refused_native_effect` reads the same held-prefix approval predicates as cutover, unit-cutover and rollback fold validation. This is **not** an assertion that it reproduces every malformed-history/identity rejection branch. Those branches retain their own upstream frame/reference owners.

Fresh checks substantiate the previously unexecuted boundaries:

- Real foreign observations create actual quarantined deltas for both native entry and exit adoption probes. Their adoption frames fail `STRUCT_MODE_MIXED`; the requests meet the earlier `REF_ADOPTION` boundary, salvage the independent report, append no integration and pass no native frame to trial. No positive native-adoption qualification is claimed.
- After an equivalent crossing has happened, an old native entry approval still yields `REF_TARGET` with **no crossing left**. The shared guard remains true and the human path does not trial it. The request also has `OBLIGATION_PREDICATE_UNMET` from its ended pending carrier; this is not an assertion that every stale request returns only AUTH_ENVELOPE.
- The atomic unit-entry check uses the held prefix before its first result and refuses `ENACTMENT_MISSING`. `_one_request` returns on integration reasons before its final trial.
- **Merged `/15` interaction:** a same-carrier jpre admitted while NATIVE is excluded by SD-254 at re-cutover; condition 3 is missing, the shared guard is true, and the human request returns exactly AUTH_ENVELOPE with null integration and no native trial. Thus the guard did not retain an obsolete pre-iv witness reading.

Treating a suppressed native effect as `cutover_wait` is correct: there is no post-integration discharge predicate to test. Other legality checks and producing-path native/pending reasons remain. An AUTH_ENVELOPE refusal may append **one REJECT with null integrates and an independently admissible never-lost report** under the ordinary request/ledger owners (Manual §§3.1, 8.3); “nothing appended” described the old exception, not an invariant requiring a crash or loss of the report. Qualified controls still reach their valid trial before ordinary authentication refusal.

The resumed C mutation evidence is reused only after verifying **all 446 tracked files** of its restored copy against exact 6c788891. Author M5 is killed by the extra discharge reason; the overbroad entry guard is killed by the qualified control; the missing-record-only guard is killed by the native conditions/release cases. These are **three reused mutants, 12 serial test invocations including control**, not fresh merged-tree mutation runs. Logs, scripts and restoration binding are hashed in [identity.json](review/identity.json); source is unchanged by the merge, the affected signed tests execute freshly in the full suite, and the new merged SD-254 probe covers the changed derivation interaction.

## Executed evidence and instrument corrections

Interpreter **Python 3.13.13**, `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, from the clone's `orchestrator/`, `TMPDIR=/tmp PYTHONPATH=src:.`, `-B`. At most three test jobs; no mutants beside the full suite. The prescribed full runner was invoked **once**, `SSDS_JOBS=3`; its tally was parsed independently of exit status: **246 unique modules OK, 0 failed**. [Full tally](review/full-suite.txt).

Thirteen unique reviewer methods have passing realizations after the disclosed fixture corrections: original A five; C three; new controls five. [A source/log](review/a_review_probes.py), [C final adoption log](review/c_review_probes.adoption-final.log), [C unchanged atomic/stale controls](review/c_review_probes.initial.log), [new unchanged controls](review/reviewer_probes.initial.log), [temporal final log](review/reviewer_probes.temporal-final.log). AST comparison confirms that the earlier passing control methods are unchanged in final probe sources.

The prepared probes initially failed at **instrument boundaries**, retained without suppression:

1. C used a fictitious absorption and hit STRUCT_REVALIDATE. A real observed delta was then attempted through the fixture's uncomposed Admission, which has no product observer and halted on `obs=None`. The corrected publisher-composed observer preserves the foreign ref and reaches the intended structural boundary.
2. The temporal probe tried Dispatcher on original X, then final Y. Both calls are outside its explicit **ordinary-frame** API. The corrected probe keeps the pending Workflow route assertion and exercises Dispatcher after actual integration. Its admission-time/integration-time expectation is unchanged.

Initial sources are recovered against their pre-execution hashes; intermediate exact-delta snapshots and all failure logs are retained in `review/`. These failed executions are not product blockers or passing evidence for their unreached boundaries. No candidate assertion, source or authority was changed to fix a probe.

The gate diagnostic records **18 methods, 16 expected failures, 2 ordinary passes, no unexpected successes, ordinary failures, errors or skips**. The inventory includes non-gate Manual-amendment/PLAN cells as well as gates; all remain separately visible. [Inventory](review/expected-failures.json), [runtime tally](review/gate-diagnostics.json).

Both fresh mutation copies were restored: **453 tracked files each** match the merged candidate; the clean review clone and main tracked state are unchanged. `git diff --check 992b6f5f..58b0ac1a` passes. Evidence hashes are in [SHA256SUMS](review/SHA256SUMS).

## Coverage limits and required answers

**Not examined/qualified:** real ledgers, production activation, G3 outcomes, G4/baseline recovery, networked services, concurrency/performance, the passing-gate chain and its unreached downstream consumers, PLAN cutover, arbitrary direct rollback while quarantined, the RQ-3 policy decision, newly declared subject binding, or positive GATE/PLAN_ACCEPT revalidation histories. B's fresh semantic discriminator is ACCEPT; the shared predicate's broader kind reach is not independent positive qualification of those unsupported producers. No global /4 receipt-stability claim or legacy-system repair is made.

1. **Material findings:** the prior adverse-answer defect and listed non-gate evidence gaps are repaired within the recorded bounds; the integration-time currency alternative is concretely insufficient; the human-trial guard remains consistent with merged SD-254 derivation. B2 gates, RQ-3/Q17, frozen-system stranding and inherited challenges remain. No new scientific finding or Serious Challenge was established; no delegates were launched.
2. **Realized results / null envelope:** this work produces and reviews **synthetic engineering qualification/gate-support evidence**, not scientific realized results or gate acceptance. Examined: exact parent owners, changed routing/currentness/approval mechanisms, assembled suite, signed counterexample trajectories, real Admission/History/Workflow/Dispatcher consumers and the enumerated mutations. Materiality is the possibility of incorrect governance, lost findings, suppressed dispatch, false closure or invalid replay. The materially unexamined areas are listed immediately above; no null is asserted for them.
3. **Variants and lineage:** no product repair variant was authored or selected. This run evaluates one merged product candidate, **two fresh product counterfactuals** selected to falsify the REVALIDATE repair, and reuses **three distinct C counterfactuals** plus control from the verified resumed lineage. Five distinct examined mutation predicates is a lower bound for the combined fresh/reused review evidence, not the project's whole search. B and C each had **three executed probe-instrument versions**, with the two correction steps described above; unchanged passing controls were reused per method. Data are synthetic signed fixtures, reused after inspecting failures; there is no held-out dataset or claim of held-out confirmation. Earlier author reports disclose additional product/test/mutant iterations (including two sequential B and C product variants); their complete search history is not independently reconstructed and overlapping author/reviewer trials are not added as independent corroboration. The delivered conclusion is bounded conformance, not comparative superiority or an unqualified global acceptance claim.
