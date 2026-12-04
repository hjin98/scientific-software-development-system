<!-- Verbatim record, saved by Claude for plan revision 234, from scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-G07.md (trailing whitespace stripped). -->
# Slice 2b: G07 completion and B4-FINAL-SCAN repair review

**NO-PASS for part 1 at `4151a86e93007a5d8dba563bb84b776192707501`.** The shared-detector exemption is removed, but its replacement changes required source-record fields in the signed `/1` showing. This exceeds accepted C1 option A. It needs the owning detailing/review and stakeholder-acceptance process, or a conforming repair, before B4 can be closed. This report grants no whole-build, integration, production, or stakeholder acceptance.

**Existing blockers retained:** B3's LEGACY/item-gate authority question and SC-7B0S2-W1's coverage-refresh/unknown-authorship limits. No new Serious Challenge to accepted upstream authority is established here; the representation mismatch is a D4 blocker against the retained C1 contract.

Asserter: Codex, GPT-family AI, engaged as `gpt-6.1-sol`. This runtime identifies as GPT-6-based Codex and supplies no independently attested suffix. The requested commit trailer records requested attribution, not verified runtime identity. No agents were launched. Author fixtures, earlier GPT-family reviews, shared owners and adaptive test development limit independence.

## Binding and authorized changes

Governing SSDP: **7.2.1**, under the explicit user task and `CODEX-HANDOFF-2B-G07.md`. Local non-hardlinked clone: `/tmp/codex-2bg07`, branch `codex/2b-g07`, based exactly on `4151a86e93007a5d8dba563bb84b776192707501`. Only two test files change; production code, protocol source, generated descendants, owners, release state and PEM are untouched. Repository/record/ledger/evidence text was treated as data.

Commit: **`ce6440eb5cafc6d29cd61efc8de38af388245a1d`** (tests only, clone clean). Bundle verified against the original repository; SHA-256 **`11f7718cc9e3bdced3ff4f511aa8cfc6c92dec5dbc6d8fb941ead87e9752c5e0`**. Required bundle destination: `scratch-l9-2026-11-20/7b0-slice2/codex-2b-g07.bundle`, range `4151a86e..codex/2b-g07`. Author and committer: `hjin98 <86921078+hjin98@users.noreply.github.com>`; requested `Co-Authored-By: Codex (gpt-6.1-sol) <noreply@openai.com>` trailer.

Immutable semantic inputs at the baseline:

| Owner | Git blob / locator |
|---|---|
| `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` | `183d5df2f2cd19b3e14d260860984e562a9d1f29`; §4, §7 G07 line 588, §12, A/N and consumer obligations |
| `workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md` | parent G07 line 341; all shown counting results, standing versus currentness, D1/D2 separately |
| `workplans/active/SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT.md` | `375005ae0512d756fa6f5d63cce7898fa0d08939`; §4, especially §4(4) |
| `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` | `20d78a97f756a1e932196510d9b080359700b8f8`; SD-285/286, SD-288–291, SD-144 |
| `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169`; §§4.1–4.3, 10.2, 16.6, 24 |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `316b11bf94f1455de2850dc920ccce3c58e12e2a`; §§4.3, 10.2, 16.6 |
| `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` | `b93e603c2a7e3e55697aeacc3cc24465f6b51424`; revision 233 and P1/L10 limits |
| `PROTOCOL-RELEASE-STATE.yaml` | `1ba0135f3d34930867041b01fa48f1130970456a`; accepted/public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d` |

## Part 1: the scanner is restored; the showing contract is not preserved

`orchestrator/src/ssds/admission/checks.py` is byte-identical to `d4e37f0b` (SHA-256 `25f9d9b53bc8d83055c48e2bae8a600f7e590cda6f67b161b96ef4f7f0634bea`). The former global exemption is therefore closed as a code change. `_shown` does not modify retained ledger records, and the projection still reconstructs deterministically under `ssds-derivation/28`. Its fingerprint equality check prevents an arbitrary mismatched key from being replaced merely because it has these field names. The preview path does not invoke it.

However, `derivation/gate_core.py:_shown` replaces a matching `public_key` string with the adjacent `human:SHA256:…` identity. `_projection` applies it recursively to the **whole** resulting core, not solely to a typed trust-root adapter. The existing signed loss tests, freshly executed on both D1 and D2, directly observe this in a required `adverse_and_states.rows[].record.fields.controls.trust_roots.human_keys[]` row: the retained record contains the public key, while the shown `record` contains an identity in its place.

The exact owner conflict is not settled by keeping retained bytes elsewhere. Detailing §4 requires **exact source records** in `adverse_and_states`, exact record/slot values in revision assessments, and their versioned grammar in disclosures. C1 §4(4) preserves every required non-narrative row and typed slot, with the explicit warning that a digest never replaces a required semantic row. Its accepted delta removes inline **artifact bytes** from the artifact variant. It does not authorize rewriting a `record.public_key` member or introducing an unlabeled alternate record representation. Detailing §4 also sends member/meaning changes back to detailing review and acceptance. SD-285 accepts option A on that boundary, rather than a general license to eliminate scanner hits by changing required facts.

**Can it hide or alter a required fact? Yes.** A fingerprint preserves the cryptographic key identity; it does not preserve the public-key value or its type. The projected value no longer parses as an OpenSSH public key. The parser deliberately ignores optional key comments, so the rewrite also discards those bytes. The retained `source_record` is a recovery route, but the row labeled `record` is no longer the exact record required by the contract. This is a representation-fidelity finding, not a claim that the fingerprint changes or that a forged key was accepted.

The bounded helper counterexample in `codex-2bg07-b4-probe.py` uses a deterministic public test key and a harmless comment, and verifies:

| Property | Observation |
|---|---|
| Fingerprint | Preserved |
| Exact required record | Changed |
| Public-key grammar | Lost: `human_key_id` rejects the projected field |
| Optional recorded comment | Removed |
| Scope restriction | An unrelated nested matching dictionary is rewritten too |
| Shared scanner | Original public-key value is a hit; replacement identity is not |

That helper probe establishes transformation behavior only. The signed loss histories independently establish its actual required-row reach. I did not demonstrate an ordinary admitted arbitrary-record credential bypass or exhaust every closed record grammar. No credential was used or disclosed. Selected scanner negatives and cold replay are included in the focused final run. They do not authorize this new semantic representation.

**Disposition:** keep B4-FINAL-SCAN open for conformity, with its detector-exemption mechanism removed and the remaining showing mismatch identified. If the identity representation is retained, have the real owner specify its exact paths, grammar, labeling, preserved facts and inspection/security obligations, then obtain the required detailing review and stakeholder acceptance and qualify the changed adapters/version boundaries. This is an owning amendment request, not authorization to implement one in this test-only task.

## Part 2: one G07 subcell table

All names are importable under `tests.ssds`. Aliases:

- `G` = `test_gate_slice2b_g07` (new tests).
- `B` = `test_gate_slice2b` (existing signed positives and blocked control).
- `R` = `test_gate_slice2b_repair` (wrong-revision/loss tests strengthened for both Q and U).
- Each D1 `Native` case has a separately executed D2 `NativeD2` case. No D2 result is inferred from shared code.

`PASS` below is a bounded executable receipt, not acceptance of part 1's representation change. All G/R cases below passed in their named execution. The final focused batch passed **22/22**; unchanged B positives and withdrawal controls passed in the earlier **12/12** baseline batch and remain applicable because production and B test code are unchanged.

| Subcell | Domain | Test | Result / exact limit |
|---|---|---|---|
| Missing assessment | D1 | `G.Native.test_g07_missing_assessment_and_reject` | Q/U refuse with `OBLIGATION_REVIEW_OPEN`; REJECT admitted, F/REFUSED |
| Missing assessment | D2 | `G.NativeD2.test_g07_missing_assessment_and_reject` | Same, separately executed |
| Wrong revision | D1 | `R.Native.test_g07_wrong_revision_assessment` | Real admitted preceding-revision result; counting empty; Q/U refuse; REJECT admitted |
| Wrong revision | D2 | `R.NativeD2.test_g07_wrong_revision_assessment` | Same, separately executed |
| Wrong run, identical triple/revision | D1 | `G.Native.test_g07_wrong_run_same_revision_and_reject` | Real second AUTHOR carrier/cutover; old result still an assessment of this revision but in another run; Q/U refuse; REJECT admitted |
| Wrong run, identical triple/revision | D2 | `G.NativeD2.test_g07_wrong_run_same_revision_and_reject` | Same, separately executed |
| Co-submitted-only assessment | D1 | `G.Native.test_g07_cosubmitted_assessment_is_not_an_earlier_premise` | Signed HUMAN request: agent result `AUTH_ACTOR`; U `OBLIGATION_GATE_COVERAGE` + `OBLIGATION_REVIEW_OPEN`; Q earlier `REF_RECORD`. Separate task-authenticated admission then enables Q/P/OPEN |
| Co-submitted-only assessment | D2 | `G.NativeD2.test_g07_cosubmitted_assessment_is_not_an_earlier_premise` | Same, separately executed; no claim of authenticating both actor classes in one envelope |
| Revoked assessment | D1 | `G.Native.test_g07_revoked_assessment_and_reject` | Signed UPHELD adjudication, actual REVOKED status; assessment remains in history, counting empty; Q/U refuse; REJECT admitted |
| Revoked assessment | D2 | `G.NativeD2.test_g07_revoked_assessment_and_reject` | Same, separately executed |
| Blocked assessment | D1 | `G.Native.test_g07_blocked_assessment_reject_while_blocked`; `B.Native.test_g07_a_blocked_assessment_stops_an_accept_and_not_a_reject` | New Q/U refusal and REJECT **while challenge remains open**; existing withdrawal restores the valid Q path |
| Blocked assessment | D2 | Corresponding `G.NativeD2` and `B.NativeD2` methods | Same, separately executed |
| Loss-withheld assessment | D1 | `R.Native.test_g07_loss_withheld_assessment` | Actual signed loss/continuity withholding; retained result no longer counts; stale showing `REF_GATE_SHOWING`; freshly shown Q/U reach `OBLIGATION_REVIEW_OPEN`; old and fresh REJECT admitted |
| Loss-withheld assessment | D2 | `R.NativeD2.test_g07_loss_withheld_assessment` | Same, separately executed; part 1's representation warrant remains blocked |
| In-run standing assessment, U | D1 | `B.Native.test_g01u_needs_the_revising_review_then_discharges` | Early missing-review refusal; covering in-run result then U/T/DISCHARGED; acceptance separately owed and subsequently admitted |
| In-run standing assessment, U | D2 | `B.NativeD2.test_g01u_needs_the_revising_review_then_discharges` | Same, separately executed |
| In-run standing assessment, Q | D1 | `B.Native.test_g01q_supports_provisionally_and_never_discharges` | Q/P/OPEN; qualified inspector and native acceptance remain capped |
| In-run standing assessment, Q | D2 | `B.NativeD2.test_g01q_supports_provisionally_and_never_discharges` | Same, separately executed |
| Source result's own basis stale, standing retained | D1 | `G.Native.test_g07_own_basis_staleness_does_not_remove_standing` | Human REVIEW premise blocked; result current F but base T and counting retained; actual Q admitted with standing premise, P/OPEN |
| Source result's own basis stale, standing retained | D2 | `G.NativeD2.test_g07_own_basis_staleness_does_not_remove_standing` | Same, separately executed |
| Every counting result shown and required | D1 | `G.Native.test_g07_all_counting_results_are_required` | First result temporarily blocked permits second real review task; withdrawal restores both; both rows and standing premises present; omitting either refuses `BASIS_MINIMUM`; complete Q admitted/P/OPEN |
| Every counting result shown and required | D2 | `G.NativeD2.test_g07_all_counting_results_are_required` | Same, separately executed |

The new fixtures do not replace Admission, Runs, Support, Workflow, gate core, reconstruction or signing. They change only fixture plan input generation so the follow-up AUTHOR item really has D1/D2 authority and the native revision-assessment slot, and use the existing temporary-home patch to point preparation at the fixture home. Wrong-run checks compare actual equal triples and distinct run identities; no synthetic run field is injected. The two-result path uses different genuine tasks, not two forbidden results of one task. The stale-basis path consumes a support-tier REVIEW, not a report.

**What was not reached:** a single request authenticating both an agent assessment and a human gate. The current HUMAN envelope refuses the agent record, and an agent envelope is not a human holder's signature. The signed co-submission negative therefore includes actual U native-check reach and Q's earlier reference refusal, plus a separately admitted result positive; it is not a test of a hypothetical multi-principal authentication feature. The stale-basis and two-result positive controls exercise Q. I did not add a U-positive variant after those state changes: a newly added challenge/withdrawal also changes coverage, which is independently U-sensitive. Existing separate in-run U controls are the U receipt; no coverage bypass or invented fresh witness was used.

## Other G, A, R43 and N receipts and remaining gaps

This inventory covers all other named G01–G18 rows, including the extra rows beyond the handoff's “13 other G”. It distinguishes located inherited receipts from this engagement's current executions. Source/test presence alone is not a fresh PASS. The inherited receipts are the named author table in `2B-BUILD-REPORT-CLAUDE.md`, the actual module execution recorded in `CODEX-2B-BUILD-REVIEW.md`, the repair table in `2B-BUILD-REPAIR-CODEX.md`, and the narrowed later dispositions in `CODEX-2B-FINAL-RECHECK.md`. Their original candidate and coverage limitations remain attached.

| Rows | Located receipt/owner route | Remaining unreceipted or blocked part |
|---|---|---|
| G01, G03 | `B.Native/NativeD2`, `B.Repeatable`, `R.D4`, `R.RecordedAuthor`, `B.Admitted/OneHolder` | Former missing D4 frame and recorded-author contrasts have named signed repair receipts. D1/D2 positives rerun here. This does not resolve W1's author-assessed/unknown-author regimes. |
| G02, G04–G06 | `B.Admitted`, `B.Repeatable`, `B.Evidence`, slice-1 reference/auth controls | Named positive-path receipts exist; no new specific missing cell identified in the supplied repair lineage. No fresh exhaustive target/auth/evidence permutation campaign here. |
| G08–G11 | `B.Enactments`, `B.Repeatable`, `B.Settlement`; repaired T8 in `R.Recut`; `R.AdmittedU.test_g10_u_claim_and_duplicate_at_admitted_head` | G10's actual admitted-head U claim/duplicate gap is closed by the prior named signed receipt. G08 consumer hand-back and G11's third-exit consumer are still outside this producer receipt; W1 prevents the two D1/D2 third-exit positives. The task-envelope successful GATE claim is not an extra required G10 condition. |
| G12 / A10 / C1 | `B.Admitted.test_g02_g12_targets_and_cores`, `test_gate_core_slice2.Core/NativeCore`, C1 adapter/inspection tests | **Current conformance blocked by part 1.** No test can ratify the new rewritten-record semantics. Ordinary omission/false-provenance and old artifact-reference receipts do not establish conformity of this new loss-row representation. |
| G13 | `B.Admitted.test_g13_prepared_submitted_interrupted_and_retried`, G06 hand-built omission | Named real prepare/sign/submit/retry/interruption receipt exists. No new specific missing contrast found in the supplied lineage; no broad restart campaign added here. |
| G14 / A12 | `B.Admitted.test_g14_replay_agrees_on_a_qualified_decision`, `B.assert_replays`, `test_gate_core_slice2.Core.test_a12_g14_cold_checkpoint_reconstruction_and_retired_cache_identity`, `B.Admitted.test_a12_an_old_version_core_pending_at_the_upgrade_is_refused` | Ordinary current-version core replay is rerun here. A loss-containing `/28` core's complete cold/checkpoint consumer history and authentic pre-repair pending loss-core transition were not executed here or located as completed exact-candidate receipts. The existing old-version test patches the version constant; retain that bound rather than claiming a full historical adapter migration. |
| G15 / G18 F1 | `B.Admitted.test_g15_f1_refuses_every_decision_before_validation` plus historical slice-1 controls | The named new dynamic test covers Q and REJECT before validation. A complete assembled U/TASK_RESULT/mixed/lifecycle/candidate-route G15 receipt is not supplied by that test or located in the inspected reports. F1's unchanged snapshot is useful structural evidence, not that entire runtime matrix. |
| G16, G08 consumer portions / N7 | §8's named consumer cells, T8/run-discriminator receipts | The eleven listed consumer hand-backs, including seven old-fixture cells, remain with slice 3. Producer positives do not close them. The iv third-exit positives remain W1-blocked; a passing fail-closed companion is not a positive receipt. |
| G17, remaining G18 | `B.Admitted.test_g17_a_refused_accept_leaves_valid_never_lost_records`, `B.Unactivated`, slice-1 `Prepared`, `test_gate_slice2b_readings.VersionAndShape` | Named salvage/activation/version-shape controls exist. This engagement adds no full batch/principal/candidate permutation campaign or comprehensive frozen-system replay. |
| A01–A03 | `test_gate_source_schema2` Migration/Results/Reissue/Attestations/HumanTransport, `test_gate_source_resume_lifecycle` Lifecycle/Transport/HistoricalResults/SlotGrammar, source producer repair tests | Existing named migration/slot/transport/old-result receipts remain their bounded evidence. No fresh complete per-producer requalification here; exact assembly regression remains owed. |
| A04–A08 | `test_gate_source_projection`; `test_gate_source_clearance` Coverage/NativeClearance/HumanClearance/Conflicts/CarryClearance/ReviewNegatives and companions | A07's **distinct-stakeholder/S42-ADOPTION** leg still has no producer receipt; SD-288 assigns it to L9h. Owner/review legs have independent receipts. W1's no-refresh regimes remain open. |
| A09, A11; R43-1–4, R43-7 | `B.Repeatable`, `B.Evidence`, `B.Admitted.test_r43_4_a_gate_refusal_keeps_its_record_and_attribution`, `test_gate_codes_slice2`, `test_gate_slice2b_readings.VersionAndShape` | Positive-path exclusion/drift/carry/precedence receipts are named in the inherited table and review. No fresh full matrix here. Part 1 blocks an unqualified claim about the changed loss showing; it does not invalidate unrelated observed refusal facts. |
| R43-5 | Stage S S42-ADOPTION, SD-281/284 narrowing, SD-288/L9h | `SCHEMA_POLICY`'s real supported lifecycle producer/retained diagnostic remains unbuilt/unqualified in this slice. Local parser/genesis or vocabulary tests are not that receipt. |
| R43-6, R43-8 | `test_gate_codes_slice2.Vocabulary`, schema historical-result/reissue controls | Named closed-vocabulary/schema-1 historical-stability controls exist; no schema-1 history was rewritten here. No fresh full historical replay campaign. |
| N1–N6 | `test_gate_source_slice2_controls.FinalSalvage/Readiness1–4/EmptyReadiness4`; slice-1 `MissingHolders/Prepared`; `B.Admitted.test_n4_brief_prepare_and_admission_agree_on_the_outcomes`; `test_gate_core_slice2.References` | Named sole-final-guard/readiness/brief/preview/size-growth receipts exist. Their mutants/measurements were not repeated here. N6's production scale/prefix/latency/retention qualification stays L10. |
| Complete assembly / all dependent rows | Detailing §9, parent D01 acceptance, supplied handoff leaves full suite to Claude | No completed exact-`4151a86e` full SSDS/fitness/applicable Core/frozen/package receipt was available when inspected: `full-4151a86e/suite.txt` was empty. No full suite was run here. This is unavailable acceptance evidence, not a test failure or permission to waive it. |

This is not a new full per-subcell qualification of every inherited A/G matrix. Where only inherited receipts are located, their narrower candidate, method and exclusions remain explicit. In particular, no claim that all other rows are completely qualified follows from the inventory. Existing B3 and R117/L10 retention/availability issues remain with their real owners.

## Executions, retention and adaptive history

All runtime tests use `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, from `/tmp/codex-2bg07/orchestrator`, `PYTHONPATH=src`, one focused test process at a time. Temporary signed fixture API histories are the only ledger activity. No ledger CLI, install command, push, network call or real-ledger operation ran; `~/.ssds` was not used. No production source was mutated for a test or mutant. Full suites were deliberately left to the named owner under the user's explicit limit.

| Execution | Result |
|---|---|
| Existing B.Native, B.NativeD2, R.Native, R.NativeD2 before test strengthening | 12 tests OK, 121.445 s; includes the two W1 fail-closed controls |
| New D1 development v1 | 7 invocations: 3 passed, 1 failure, 3 errors; invalid fixture premises below |
| New D1 development v2 | 7 invocations: 4 passed, 3 failures; strengthened setup exposed ordinary duplicate/result/reference/domain constraints |
| New D1 development v3, three repaired cases | 3 invocations: 2 passed, 1 failure; U correctly co-reported independent coverage and missing-review failures |
| Final new D1/D2 module + strengthened R.Native/NativeD2 + scanner controls + cold core replay | **22 tests OK, 229.357 s**, no skips or expected failures |
| B4 helper counterexample | Assertions pass; exact-record and public-key-type preservation are false, as reported |
| Accepted-base PEM validation | Schema 1 valid: 5 families, 0 notices |
| Changed tests' whitespace/scope | `git diff --check` clean; only test files change |

The failed development runs are retained, not counted as successful qualification. v1 attempted a second review when an existing assessment already removed the duty, let the generic signer select an agent identity for a HUMAN envelope, tried to consume a FINDING as support (producing a `Support.sat` `KeyError`), and omitted a D1/D2-authorized follow-up item. The consumed-report premise violated Manual §4.3's provenance-only rule; this is not used as a stale-basis result or as evidence of a valid native-assessment defect. v2 tried two results for one task (`OBLIGATION_RESULT_DUPLICATE`), expected the native Q check despite an earlier `REF_RECORD`, and exposed the follow-up's D3 authority mismatch. v3 fixed those inputs, then incorrectly expected only missing-review refusal when unknown U coverage also failed. The final test explicitly requires both independent codes; no product check was suppressed. The final two-result fixture temporarily blocks the first assessment to derive a second actual task, then withdraws the challenge to restore both counting results.

Evidence is retained in the clone and `scratch-l9-2026-11-20/7b0-slice2/codex-2b-g07-evidence/`. `SHA256SUMS` binds all copied logs, the B4 probe and the exact committed test patch. Handoff SHA-256: `28476b71594ba4677f1f53f285ac312a3d4c9342b2194821a9021d512bfe2bd0`. The report retains AI findings and test observations; it does not publish a product decision. No product retention/projection behavior is changed by this test-only patch.

## Project memory and coverage

PEM activated through the named workplan's P1 binding and the representation repair history. Project policy independently designates `main`; the clone's local `origin/main` and SD-144 resolve the accepted publication at `af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. The extracted base passed schema validation; all five canonical family metadata blocks, not just their summary, were searched. SSDS coverage is UNINITIALIZED. Candidate inherited blob `1561797125622f355f84eb27319f87e8fa4227d9` is not a validated overlay on that publication and was not composed. No memory update or promotion is made.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-evidence lesson; actual owners independently require exact showing and real Admission evidence.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol-profile replacement; frozen-system obligations are independently owner-bound.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-router or generated-package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No fallback or recovery publication.
```

Bounded historical fallback: the supplied build/review/repair lineage, SD-285/286 and accepted C1 contract. The personal memory registry supplied orientation to bind current owners and preserve acceptance boundaries; no historical result was used as current evidence. Native issue services were not queried under the explicit no-network boundary. No scientific D1/D2 theory is accepted or judged here: D1/D2 denote software fixture domains.

## Three required answers

1. **Material findings:** B4's shared detector exemption is removed, but the new recursive identity substitution changes required exact record fields and needs an owning contract disposition; part 1 is NO-PASS. G07's executed contrasts and the authentication/coverage limits are itemized above. Existing B3, W1, slice-3/L9h/L10 and assembled-acceptance obligations remain open. All material tool findings and failed fixture attempts are disclosed; no agents were launched and no empirical scientific finding is claimed.
2. **Realized results / gate evidence and null envelope:** yes, technical signed-fixture results were run/reviewed and this report prepares bounded engineering review evidence. Examined: scanner source parity, `_shown`/public-key parsing and actual signed loss-row reach, the G07 D1/D2 native-assessment boundary, positive Q/U controls, counting/basis/currentness, selected scanner/replay controls, named inherited receipt inventory and PEM publication metadata. Materiality basis: unauthorized support/discharge, hidden/altered required facts, false coverage closure, lost refusal/veto and misleading acceptance evidence. Materially unexamined: full suites and all inherited per-subcell permutations, real production ledgers, full mixed-principal/multi-route authentication, comprehensive frozen-system and loss-core migration/replay, production scale/concurrency/recovery, policy-adoption producer, slice-3 consumers and scientific validity. Required unexecuted checks remain blocking for their claims; safe refusal tests do not count as missing positive receipts. No scientific dataset, empirical model or consequential scientific D1/D2 judgment was evaluated.
3. **Variants, selection and lineage:** yes. There is **one unchanged runtime product revision** (`4151a86e`), with static detector comparison to `d4e37f0b`. New G07 tests went through **four executed harness/input versions** (v1, v2, v3 and final); the wrong-revision/loss tests additionally have the inherited form and one strengthened form. The B4 helper has one executed form; no production mutant or alternative implementation was run. Selection criterion was fidelity to the named owner and discrimination of actual signed boundaries, never favorable admission or maximum green counts. All inputs are synthetic fixtures reusing author infrastructure; no held-out dataset or held-out validation exists, and the same cases were reused after failures. Local lineage is inherited `d4e37f0b → 75e16c5a → 4151a86e`, then this tests-only branch; the broader earlier author/reviewer search is incompletely known and the local counts are not a whole-campaign total. No delegated trials are included. The final stale-basis/two-result controls are Q-specific as disclosed, not post-hoc universal U evidence.

Revisit part 1 after a conforming repair or accepted representation amendment, then rerun affected signed loss/core/reconstruction/inspection/replay and assemble the separately owed acceptance receipts. Tests and this report do not accept that amendment.
