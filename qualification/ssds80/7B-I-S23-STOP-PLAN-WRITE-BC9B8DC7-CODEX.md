# 7b-i slices 2–3: STOPPED — SC-7BI-S23-PLAN-WRITE-1

Governing SSDP **7.2.1**. Asserter: **Codex, GPT-family AI implementer**, acting under the supplied S23 handoff (requested runtime label: gpt-6.1-sol). No independent Review or acceptance is asserted. No agents were launched.

**The bounded build is incomplete.** The handoff says to stop if the detailing is wrong or unrealizable. The PLAN carrier/write-authority conflict below triggered that boundary. No implementation commit was made, no implementation bundle was created, and nothing was pushed. The attempted implementation and tests are preserved; the working clone's temporary integration, trial and readback guards have been restored.

## SERIOUS CHALLENGE: PLAN cutover has no reconciled write-authority route

**ID:** SC-7BI-S23-PLAN-WRITE-1. **Earliest affected owner:** D3, the Manual's §1.1/§1.2/§1.6, §13.2 and §19.5 together, consumed by accepted 7a's carrier contract, 7b-i-R2/R8/R11 and SD-256. The accepted owners remain the explicit baseline. This report proposes no exception or authority change.

The literal applicable requirements are:

1. A PLAN subject has domain `plan` (§1.1); subject cutover's carrier is a transformation of an accepted item naming it, a `MIGRATE` item for a subject outside D1–D3 (§19.5; 7a-R3). The current record/window owner admits this form.
2. Mode is in the governance signature (§1.6). The effect-keyed write set includes signature changes, and **every** write-scope check consumes that set (§1.2). An unchanged-tree PLAN cutover therefore writes PLAN units, including the affected parts.
3. The item's write scope must be free of plan units (§13.2). Integration's existing ordinary plan-write refusal is also unconditional for a non-principal carrier (`engine.integration_codes`: `plan is None` and a written unit has kind PLAN). `MIGRATE` is not the principal CONTRACT/COORDINATE route.
4. SD-256 resolves condition 1 outside D1–D4 by an explicit policy key. It does not reconcile the carrier/write prohibition, authorize a new principal carrier, or exempt a derived mode effect from §1.2/§13.2.

**Observed signed trajectory, using the attempted assembled implementation:**

- A separate local product repository and signed `/4` fixture genesis; a real accepted MIGRATE item affecting `plan.work`; a real issued task and admitted result; the designated human's signed cutover at position **5**.
- Explicit `[domains.plan] reconstruction_minimum="OPAQUE"`; existing frame; an independently attested prospective native acceptance and a real transformation review.
- The shared query returns **`(True, True, True, True, True, True)`**, with no missing condition.
- The mode effect's write set is exactly the three PLAN units `plan.work`, `plan.work.item`, `plan.work.objective`.
- With the item scope empty, integration returns `AUTH_WRITE_SCOPE` and `CONFORMANCE_FAILED`; real Admission also reports the failed claimed predicate. Mode and product ref stay legacy/unchanged.
- A diagnostic control with write scope `["plan.work"]` makes conformance completely clean, but integration and real Admission still refuse **only `AUTH_WRITE_SCOPE`**. This widened-scope control is not proposed as a conforming contract: §13.2 forbids that scope. It isolates the second refusal rather than repairing the first.
- The widened-scope result was reproduced twice from the archived attempted source. The last reproduction retains the signed ledger and product histories as verified Git bundles, plus exact genesis/head/policy identities in `s23-evidence/plan-scope-fixture/receipt.json`.

**Inference and limit:** the real implementation exhibits the conflict, while §1.2/§13.2 explains why changing an incidental scope cannot close it under the literal owners. This is an architecture applicability/authorization question, not permission to bypass `AUTH_WRITE_SCOPE` or remove modes from the write set in D4. It is not a claim that every D1–D4 cutover is blocked, or that six cutover conditions alone waive other ordinary requirements. The two scope variants are engineering diagnostics, not positive PLAN qualification or G4 evidence.

**Owner resolution needed before resumption:** establish an explicit, consistent authority route for a PLAN mode effect (and its parts), or explicitly narrow eligibility/carrier semantics. Possible owner choices are a bounded mode-effect authorization exception, a different authorized carrier for PLAN, or an eligibility restriction. Each changes a currently applicable contract; none is selected here. SD-256 alone does not decide between them. Cross-family review should first try to falsify this conflict at these exact owners, including whether an already accepted exception actually applies.

## Bound identities and custody

- Base: `bc9b8dc7bd5294b85c206548ccb34e684025a326`, integrated gate-lift plan revision **210**.
- Working clone: `/tmp/codex-7b-i-s23`, branch `codex/7b-i-s23`, still at the base commit with uncommitted work. This is not an integration-ready branch.
- Immutable baseline owner blobs and SHA-256 values: `s23-evidence/source-bindings.json`, including the handoff, protocol version, release-state owner, detailing, gate-lift plan, stakeholder record, Manual, catalogue and G2 register.
- Attempted source before guard restoration: `s23-evidence/attempted-source.tar.gz` (**11 changed/new files**, overlay on the base), SHA-256 `a9dfecd06a7fe1acf1379adaf61d696f5d5c808d45a12b1efc68bc52fe0ea4f9`. Per-file hashes: `attempted-source-manifest.json`; tracked delta: `attempted-tracked.patch`. These are **unqualified stopped work**, not a release/candidate acceptance.
- Reproduction clone: `/tmp/codex-7bi-stop-repro`, detached at the base plus that exact source overlay. It preserves the attempted integration path needed to reproduce the finding. The primary working clone instead restores containment.
- `plan-scope-fixture/ledger.bundle` and `product.bundle` contain complete synthetic histories; both passed `git bundle verify`. They are fixture evidence bundles, **not** the requested implementation-commit bundle. Fixture private keys were not copied.
- The main repository was written only under `scratch-l9-2026-11-20/7b-i-build/`. No tracked main-repository file was changed by this run. No real ledger, network, Manual, catalogue, workplan, model, PEM or release-state mutation; no push or integration.

## Per-slice implementation status and D4 choices

**Slice 2 was attempted, not completed.** The archive contains:

| Owner | Attempted change and reason |
|---|---|
| `admission/engine.py:integration_codes` | Shared held-prefix cutover query; `ENACTMENT_CUTOVER` for missing cutover premises; unrelated promotion/restoration proofs retain `ENACTMENT_MISSING`. Preserve ordinary review, scope, structural and collateral checks. |
| `engine.py` integrating/trial path | Suppress the cutover effect before `authorized`/Currency/trial when its premise fails, including an empty mode assignment table. A suppressed integration has no post-integration claimed predicate to evaluate; preserve the other claim/legality checks. This repaired an observed artificial `OBLIGATION_PREDICATE_UNMET` caused by evaluating that predicate against a records-only trial. |
| `engine.py:_one_request`, `admission/legality.py` | Pass request context to both Legality instances; retain a distinct admitted Workflow for ADMITTED judgments. This addresses 7a slice-4 review N1 at its real owner. No gate admission/salvage changes. |
| `derivation/cutover.py:integration_effect`, `history.py:_fold` | Resolve deterministic final Y on k−1, compare recorded integration fields, apply the shared structural/premise checks before recording a copied mode table at accepted `integrates`. Equal-tree integration is included. No new durable binding/run/mode registry. |
| `history.py` | Increment cache implementation version from `ssds-derivation/4` to `/5`; this is independent of the `/4` ruleset identity. |
| `dispatcher/requests.py:integration_due` | Check missing cutover premises before constructing the integration trial; use the existing enactment-wait category. |
| New test-local fixture and three test modules | Real signed Admission/product/publisher trajectories, replay diagnostics, native frame consumers and explicitly unexecuted gate cells. No production constructor or permissive fixture factory was added. |

After stopping, the primary clone restores the temporary integration guard, request-trial suppression guard and the original readback guard. The two existing 7a guard-test files were restored to their base contents; their attempted changed oracles remain in the archive. Other stopped edits/new tests remain uncommitted. The new positive tests are not claimed to pass against the restored-guard workspace.

**Slice 3 was not completed or qualified.** The new integration-fixture composition was drafted, but no stage-complete fixture migration/inventory, historical-policy replay, consumer closeout or final regression exists. Prior 7a receipts were neither rewritten nor counted as new evidence. Historical signed fixtures not retained by earlier ephemeral producers were not reconstructed during this stopped run; no receipt-preservation completion claim is made.

Consequential product choices are limited to the above D4 attempt under the detailing. Test-local D1/D2 integration-only controls explicitly choose an empty ordinary-gate policy; their separate gate cells retain the ordinary gate. They are distinct synthetic policy instances, not evidence that an owed gate may be bypassed. No scientific result/analysis pipeline or retention/projection behavior was changed. The retained diagnostic bundles and report are agent-chosen engineering evidence surfaces.

## Tests by row: observed development evidence and outstanding acceptance

**No slice acceptance is asserted.** The test scripts evolved during development; most earlier intermediate test-source byte identities were not retained. Logs record actual executions, including failures/interruption, but cannot substitute for a final committed-candidate run. The final attempted source is archived separately.

| Rows | What was observed before the stop / what remains owed |
|---|---|
| T1 | Inherited slice-1 parser coverage was not requalified to completion. SD-256 PLAN explicit-key behavior was exercised in the challenge probes. |
| T2/T8 | A development test exercised missing conditions 1, 2 and 3 through real Admission, refusal, separately supplied premise and integration. Later co-submission additions to this test were not completed in a green run. Full T2–T4/T8–T9 matrices remain owed. |
| T3–T7 | Clean rebase with original-enactment binding passed in a development run. Later added lowering/wrong-witness/unchanged-subject/identical-own-unit controls were not completed. Inherited predicate tests are not substituted for integration coverage. |
| T10/T19 | Real equal-tree integration passed; native mode, tenure at k and first acceptance binding were checked. Records-only ACCEPT and an unrelated carrier left mode/tenure unchanged in a passing development trajectory. |
| T11–T13 | Real prior promotion, invalidated carried release, later direct approval and cutover integration passed in a development run. The later co-submitted-release addition was not fully run. Other release/UNGOVERNED matrices remain owed. |
| T14–T15 | Own-record/window semantics were consumed by fixtures; no complete assembled record/quiescence matrix was qualified. |
| T16 | Native D1/D2 consumers and gate tests were authored but not reached by a complete run. Required real positive gates remain disclosed unexecuted under SD-257/SC-7BI-BUILD-GATE-1. |
| T17 | Pure non-merit wait, null merit-attributed integrates, unchanged pending task/iteration/budget, identical-request idempotency, and later same-enactment integration passed in a development run after the predicate-trial repair. Mixed-merit controls remain owed. |
| T18 | **Unresolved test failure.** Development instruments first hit early reference refusals; a later instrument observed real legacy-mode trials but its supposedly independent report was not admitted. The fixture's default report targets a unit absent from this fixture; this was diagnosed but not repaired/run before the stop. No trial/salvage closure claim. |
| T20 | Second-carrier/source-mismatch integration control was added but not qualified in a complete run. Existing late-record/refusal tests were not fully rerun. |
| T21 | Two-subject all-or-none refusal, later proof and both witnesses bound at the same integrating k passed in a development run. Full clean-rebase/two-subject checkpoint and ordinary-gate cells remain owed. |
| T22/T26 | A development cold/checkpoint comparison passed at boundaries before/after the mode record and at/after integration, comparing historical mode, tenure, binding, runs, ACC and workflow; old `/4` cache-version key refusal included. Full policy-change/final fixture coverage remains owed. |
| T23 | The initial missing-premise replay instrument incorrectly recorded the candidate commit on an empty branch and correctly hit identity/effect refusal first. It was corrected to use `integration_fields`, but a complete green replay-negative run was not reached. Full authenticated missing-condition/window/identity/old-system matrix remains owed. |
| T24 | Unexecuted: shared old-system typed-policy historical replay, malformed policy control, complete activation/F1 and consumer closure. |
| T25 | All requested mutants and no-op controls are **unexecuted**. No mutation score or kill claim. |
| T27 | Separate request-local proposal/equivalence/acceptance/release additions were authored; their finalized integration trajectories remain unqualified. Earlier schema/authentication/refusal placement must be preserved. |
| T28 | BLOCKED/PROVISIONAL/REVOKED integration refusals and same-carrier relief for non-latched cases passed in a development test. Full r0/r1 source/destination variants, every trial caller and authenticated replay/checkpoint closure remain owed. |

Three authored gate cells use `expectedFailure` citing SD-257/SC-7BI-BUILD-GATE-1: T16 D1, T16 D2 and T21 two-subject. A companion T16 refusal-premise test was authored. **None was executed to a final result**, so no expected-failure tally or future gate-producer readiness is claimed. Their gate cores use rendered retained fixture text, not a seeded positive gate. Removing the temporary guards is not qualified by these unexecuted cells.

### Execution receipts and failures

All paths below are under `s23-evidence/`:

- `integration-dev1.log`: test import did not run because the initial file-write path was wrong.
- `integration-dev2.log`: source indentation error from the initial edit; repaired.
- `integration-dev3.log`: `_Submitted` versus `Transformation` API mismatch in replay resolution; repaired at the existing transformation resolver.
- `integration-dev4.log`: **1 test passed**, equal-tree signed integration/binding.
- `slice2-affected-dev1.log`: **interrupted**, with three visible failure markers; no final summary/closure. Stale guard-oracle reconciliation and other failures were not all resolved.
- `integration-dev5.log`: **interrupted**, no completion tally. This run was stopped when an earlier run was still active and the load exceeded 16; the transient overlap is a resource-control deviation, not qualified evidence. Subsequent heavy runs were serialized until containment checks, when load was below 16.
- `slice2-new-dev1.log`: **3 tests, 1 failure**; exposed the records-only claimed-predicate defect described above.
- `slice2-new-dev2.log`: **10 tests, 1 failure**; nine completed tests passed, then the malformed empty-branch replay instrument failed its expected diagnostic. Not a slice pass.
- `slice2-new-dev3.log`, `slice2-dev4.log`, `slice2-dev5.log`: respectively **5/1**, **1/1**, **5/1** tests/failures, all ending at successive T18 instrument failures. These failures are retained, not reclassified as passes.
- `probe-plan-boundary.log`: empty-scope signed PLAN diagnostic; six true conditions, scope/conformance refusal, no effect.
- `probe-plan-scope.log`, `probe-plan-scope-reproduced.log`, `probe-plan-scope-retained.log`: **three successful executions of the scope-widened diagnostic**; clean conformance, exactly AUTH_WRITE_SCOPE, no effect. The last retains ledger/product histories and receipt identities.
- `restored-guards.log`: **2 tests passed in 8.388 s** after containment: real non-merit integration refusal and undeclared clean-rebase readback refusal. This only qualifies the restored guards, not slices 2–3.
- `git diff --check` on the stopped primary clone: clean.

**Required checks not executed to completion because the explicit stop fired:** final committed-candidate full SSDS suite; complete stage-local affected regression; protocol suite; model seeds; mutants/no-op; architecture fitness/Core/snapshot/frozen checks; slice-3 fixture migration and consumer closure. No protocol/generated descendant change was made, so no distribution regeneration is claimed. No commit exists on which to claim the required final full suite.

### Existing expected values changed in the attempted archive

Only two existing test modules were edited in the attempted source:

- `test_phase_g_7a_admission.Window`: the integration guard's `SCHEMA_UNSUPPORTED` oracle was tentatively replaced by `ENACTMENT_CUTOVER`; premature-integration replay diagnostics by `unsupported cutover integration` in the undeclared-rebase and corruption tests.
- `test_phase_g_7a_frames.Prospective.test_clean_rebase_preserves_exact_witness_at_preflight_and_staged_guard`: same tentative integration-token/replay-diagnostic replacement.

Owners: 7b-i-R8/R9/T23 and the detailing's explicit replacement of 7a-R8/T12/T15, under SD-257. These replacements were not fully reconciled with independent ordinary refusals and were not accepted. Both existing files are now restored exactly to base in the primary clone. No existing test was deleted, weakened or converted to expectedFailure to conceal a defect.

## Reproduction of the retained challenge

The archive overlay is the exact stopped attempt; do not apply it to a working repository or regard it as qualified. From a new scratch clone, check out the base, extract `attempted-source.tar.gz` over it, and run:

```bash
SSDS_7BI_ROOT=/tmp/codex-7bi-stop-repro \
  /tmp/claude-1000/ssds-runtime-20261115/bin/python -B \
  /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b-i-build/s23-evidence/probe-plan-boundary.py --plan-scope
```

Omit `--plan-scope` for the empty-scope variant. The reproduction clone already exists. The script performs only synthetic local fixture work and cleans its temporary keys/home. The retained fixture receipt binds one concrete signed realization; repeated executions intentionally create new identities. No historical signature or receipt was edited.

## Remaining boundaries and required answers

**Material findings:** SC-7BI-S23-PLAN-WRITE-1; the repaired attempted-path claimed-predicate defect; unfinished T18 evidence; incomplete qualification listed above. No scientific finding. Inherited SC-G2 (disputed legacy-acceptance P behavior), SC-L9T1-1 (ex-UNGOVERNED rollback/G4 limit), revision-11 row 2(b), the gate-producer gap and 7b-ii–iv/L9g/L10 obligations remain with their owners. No gate admission, salvage or neighboring SD-248/SD-255 repair was attempted.

**Realized results/gate evidence and null envelope:** engineering fixtures/test observations and this build-stop decision-support evidence were produced. No scientific results, G2/G3/G4 acceptance, production qualification or stakeholder ratification. Examined: bound owners, attempted held-state integration/trial/fold/Dispatcher/Legality paths, the disclosed development trajectories, PLAN scope counterexample, saved synthetic histories, restored containment. Materially unexamined: all incomplete rows/checks above, live ledgers, production scheduling/publication scale, rollback/re-cutover/fencing qualification, real scientific workloads. Materiality basis: whether accepted ordinary authority and the required carrier can admit the stated cutover without an unauthorized exception. Project PEM stayed cold; no memory capability was promoted. External/native issues were not reached because no network was permitted; no claim of an exhaustive tension search or absence is made.

**Variants/data/selection/lineage:** one evolving implementation line, with four identifiable attempted product edit states (initial edit, indentation repair, transformation API repair, claimed-predicate repair), followed by a fifth, guarded containment state; earlier intermediate byte snapshots were not all retained. Test instruments evolved across the eleven named development invocations above, including two interrupted runs and feedback-driven fixes/additions; exact total intermediate test-source variant count is not recoverable. No passing survivor was selected or delivered as qualified. The PLAN diagnostic has **two scope variants**, selected to distinguish missing contract scope from the unconditional integration prohibition; the widened-scope variant was run three times, with the last two on a fresh reconstruction of the archived source. All data are generated local fixtures using inherited 7a/L8i producers; no held-out dataset, no scientific model/parameter search, no delegates, and no resumed external work. Earlier agents' fixture/model histories are inherited lineage, not this run's variants and are not double-counted. Claim limit: a reproducible bounded architecture challenge, not evidence of broader implementation readiness.

**Next action:** cross-family review/adjudication of SC-7BI-S23-PLAN-WRITE-1 at the pinned D3 owners. Resume the build only under a resolved applicable contract or explicit authorized narrowing. Re-establish all still-owed acceptance before either guard is finally removed or any implementation is committed as complete.
