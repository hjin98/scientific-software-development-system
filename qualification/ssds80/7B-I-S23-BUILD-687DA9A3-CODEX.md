# SSDS 8.0 Phase G 7b-i, slices 2–3 — resumed D4 build

## Serious Challenges and decision limits first

**SC-7BI-S23-PLAN-WRITE-1 remains upheld and unresolved.** A PLAN cutover changes a signature containing mode (Manual §§1.2/1.6), so its non-principal MIGRATE carrier cannot receive an invented exemption from §13.2. The real signed PLAN trajectory still refuses `AUTH_WRITE_SCOPE`, retains legacy mode/tenure/product ref, and has no integrating entry. Its current complete request also reports the ordinary `CONFORMANCE_FAILED` and `OBLIGATION_PREDICATE_UNMET` reasons. Six cutover conditions do not grant write authority. The [parallel Claude check](check-sc-plan-write.md) is attributed review data, not authority to widen this build. Its suggestion to narrow the interim guard to PLAN alone was not adopted: the explicit resume handoff also keeps every other non-D1–D4 form staged.

The authorized D1–D4 implementation and its build evidence are complete. Four **positive** cells remain disclosed unexecuted, represented by `expectedFailure` tests with separate ordinary refusal controls:

- T16 D1 ordinary-gate acceptance through real Admission.
- T16 D2 ordinary-gate acceptance through real Admission.
- T21 two-subject ordinary-gate acceptance through real Admission.
- Positive PLAN integration, pending owner/stakeholder reconciliation of SC-7BI-S23-PLAN-WRITE-1.

The first three are the explicit SD-257 / SC-7BI-BUILD-GATE-1 deferral to the gate producer. Their currently executed negative premise is `SCHEMA_UNSUPPORTED`; integration still owes the ordinary gate. PLAN is a decision issue, not merely a missing gate producer. The positive paths have not been qualified by running their setup or observing their expected failure.

Inherited **SC-G2** (imported legacy acceptance F versus promised P) and **SC-L9T1-1** (ex-UNGOVERNED cutover has no rollback baseline and cannot qualify G4 today) remain open and unchanged. Adjacent F1/F2/F3 observations in the parallel PLAN check concern PLAN acceptance production, the analogous 7b-ii issue, and widened-scope diagnostic issuance; they were not independently resolved or implemented here.

This is implementation evidence for the requested independent Claude-family Review. It is not that Review, stakeholder acceptance, G3/G4 qualification, integration, deployment, production/native-writer authorization, or closure of inherited challenges. Early resource/network-attempt deviations are recorded below; later clean runs do not retroactively make those invocations compliant.

## Candidate, custody and authority

| Binding | Value |
| --- | --- |
| Governing protocol | SSDP **7.2.1**, not an inferred newer protocol |
| Build | SSDS 8.0 Phase G 7b-i, slices 2–3, under SD-256/257 and the explicit resume scope |
| Baseline | `bc9b8dc7bd5294b85c206548ccb34e684025a326`, integrated plan revision 210 |
| Clone / branch | `/tmp/codex-7b-i-s23`, `codex/7b-i-s23` |
| Final candidate | **`687da9a352be9fffde319f0e949ed2aa1c72b705`** |
| Bundle | [codex-7b-i-s23.bundle](codex-7b-i-s23.bundle), prerequisite `bc9b8dc7bd5294b85c206548ccb34e684025a326` |
| Bundle SHA-256 | `5dc2b3be1661c0c78fa1298defe0a59baee7e658bda6b6f6488dbb6401245583` |
| Identity | This GPT-family Codex AI implementer. The requested label was `gpt-6.1-sol`; the runtime does not expose an independently verifiable model identifier, so that exact label is not attested. No subagents were launched. |

Commits, in order:

1. `224ab265e6f27df06fbac3e83fef57eee1221d92` — slice 2 integration, trial exclusion, replay/fold, consumer controls and mode-only output repair.
2. `bed7e4b5939b3dcef62bae03bf26846937f7f996` — slice 3 historical-policy and consumer replay closure.
3. `1519e44df4119a4f80481fd545f721f77b5f5102` — retain the explicit non-D1–D4 staged scope; invalidate interim `/5` caches with `/6`.
4. `64c0a59979ed07c3daa764ad54214c5ef1464b2d` — complete an old Frame test double with `cutovers={}` when `enactment=None`; no product change.
5. `687da9a352be9fffde319f0e949ed2aa1c72b705` — pin D1, D2 and two-subject deferred gate premises outside `expectedFailure`, share the two-subject fixture, and check refusal premises inside every deferred positive cell; no product change.

The bundle was recreated after every commit and verifies at the final tip. The clone is clean. Product source is byte-identical from `1519e44d` through the two final test-only commits; this is the applicability basis for the retained runtime/Core/mutation evidence, not an assumption from commit ancestry alone.

The [source bindings](s23-resume-evidence/source-bindings.json) pin the protocol, release-state owner, named plans/detailing, stakeholder decisions, Manual, catalogue and the two handoffs/prior report/parallel check. The [final static verification](s23-resume-evidence/final-static-verification.json) rechecks all 13 bound inputs and 42 retained prior-stage artifacts. The frozen 7a and revision-11 lineage was checked at the baseline, including `f3c411f1` and `f002b6f9`; no newer branch position was used as semantic authority. Repository and ledger text, including instruction-like locators, remained inert data.

## What was built and the D4 choices

**Slice 2.** `orchestrator/src/ssds/admission/engine.py` checks the existing six-condition query against the held prefix and final integrating frame. Missing cutover proof is the non-merit `ENACTMENT_CUTOVER` wait; an unrelated promotion still uses `ENACTMENT_MISSING`, and both can coexist. A refused cutover cannot supply a native trial, even on an equal-tree carrier. Independent ordinary defects retain their existing merit treatment and independent never-lost evidence retains its existing salvage route. No GATE_DECISION admission or salvage mechanism was changed.

`derivation/cutover.py::integration_effect` validates the actual accepted integration identity, resolves final Y at `k-1`, reuses the structural/freeze and cutover premise owners, and derives all subjects atomically. `derivation/history.py` folds the mode table at the ACCEPT ADMISSION whose `integrates` names the carrier, including equal-commit/empty-tree integrations. Earlier lifecycle records and records-only ACCEPTs do not enact mode. First acceptance binding and tenure resolve to actual entry `k`, not record position or guessed adjacency. Authenticated semantically invalid histories stop with `Undecidable` at the offending entry while the earlier prefix remains queryable. The fold has no Admission import or new persisted authority state.

The existing prospective frame owns freeze findings; integration and replay reuse it. Dispatcher `requests.py` waits before trying integration and does not issue trial/submission churn while the cutover remains blocked. The exact wait can remain permanent; a wait alone does not manufacture a fresh iteration.

`admission/legality.py` separates the held admitted Workflow from the task/frame Workflow. `ADMITTED`-declared judgments read the former, and the engine passes request context to its Legality instances. This closes the accepted 7a slice-4/review-8230421 N1 at its real owner.

**Material D4 repair.** `derivation/items.py` previously derived integrated subjects/outputs by changed revision alone. Equal-tree mode changes could therefore omit normal subject status/evidence/declared-gate terms. For `/4`, `_integrated_changes` now uses the existing effect-keyed `write_set` on before/after admitted states with their real mode tables. Two revision-only comprehensions were replaced. Earlier systems retain their old behavior. There is no new output registry or cutover exemption. The real gated-consumer control and its deletion mutant discriminate this repair.

**Slice 3.** New `test_phase_g_7bi_compatibility.py`, the integration/replay/consumer suites and retained signed fixtures close historical policy, presentation/Dispatcher, cache and activation controls. The shared parser intentionally recognizes the typed reconstruction-minimum key in older-system diagnostic inputs; that compatibility cost is explicit in T24 below. A typed key alone activates nothing. Derivation uses public exports from `derivation/__init__.py`; internal-import fitness failures were corrected at that interface, without adding a whitelist exception.

**Scope and cache choices.** `staged_integrations` preserves 7a-R8 for forms outside D1/D2/D3/D4/PLAN; PLAN continues to the existing ordinary write refusal. EVIDENCE_RECORD and GENERATED have real signed refusal/readback controls even when an explicit minimum makes their six predicates true. Reserved forms retain their earlier refusals. This is the authorized temporary build boundary, not a seventh enactment condition or a new architectural eligibility rule. `ssds-derivation/6` rejects old `/4` fold caches and interim `/5` caches; `ssds-rules/4` and SSDP 7.2.1 are unchanged.

The changed tree has 18 paths: seven production modules and eleven test/helper files, listed and hashed in [final-scope.json](s23-resume-evidence/final-scope.json). The two helpers are `_cutover4_dispatch_fixture.py` (optional declared GATES, default unchanged) and `_cutover4_integration_fixture.py` (signed product/publisher composition and D4/PLAN/two-subject fixtures).

## Test rows and coverage limits

Paths below are under `orchestrator/tests/ssds/` in the bound candidate. `conditions` means inherited `test_phase_g_7bi_conditions.py`; `integration`, `replay`, `consumers`, `compatibility`, and `build_scope` mean the corresponding `test_phase_g_7bi_*.py` files. The final full run executes all of them. Parent semantics are the detailing's R1–R12/T rows and the cited Manual/catalogue/SD owners, not the observed implementation result.

| Row | Executed evidence and outcome / boundary |
| --- | --- |
| T1 | `conditions.PolicyAndReasons`: defaults `(RECONSTRUCTED, RECONSTRUCTED, RECONSTRUCTED, PARTIAL)`, all three exact status tokens, malformed unknown/list/bool/int/table inputs, explicit minima outside D1–D4. Policy owner/R3/SD-228/256; no activation inferred from parsing. |
| T2 | Inherited equal/above/below and explicit OPAQUE/no-proposal controls plus `integration.test_t2_t8_each_missing_premise_reaches_actual_admission`: actual isolated missing condition 1 refuses `ENACTMENT_CUTOVER`; separately admitted valid evidence enables the same carrier. Manual §19.5(1). |
| T3 | Held status/policy rather than carrier-base or prospective status/policy; later lowering is exercised at real Admission. Base/frame/minimum mutants distinguish these sources. Existing L8j status owner, not a second calculator. |
| T4 | Inherited L8j candidate-only, superseded/adverse/counting/scope/transport controls plus the shared held query at integration. These detailed predicate cells are not each claimed as a separate end-to-end consumer trajectory. Manual §19.3/R3. |
| T5 | Inherited direct exact subject/class/direction/endpoints and two-hop negatives; real changed-carrier integration with only wrong direct witnesses waits. A valid exact current MIGRATION permits integration. SD-232/R4. |
| T6 | Existing veto/revocation/provisional/independence equivalence controls retained; real Admission missing-condition-2 trajectory exercises their shared query boundary. AUTHOR alone supplies no equivalence permission. SD-232, Manual §§4.4/5.5/5.10. |
| T7 | Empty and changed-unrelated-path positive integrations; final rebase endpoint controls; identical already-at-head own-unit movement still ends under the existing item owner with no cutover effect. No forced new merit classification. S-16/SD-232/R4. |
| T8–T9 | Actual missing own prospective proof wait; held versus task/frame acceptance; wrong structure/basis/actor/other-enactment negatives; genuine clean rebase preserves only the original enactment's exact valid proof. Neighboring promotion remains independently owed. Manual §7.6/R5 and 7a frame controls. |
| T10 | Empty carrier after intervening entries: actual publisher/ref update, native mode and tenure at actual `k`, acceptance binding at `k`, old imports excluded from native acceptance. Cold replay repeats the binding. Manual §§7.6/19.1. |
| T11–T13 | Real prior legacy promotion and original selected `_carried` release, mode-only later cutover without fresh direct approval; source/scope drift refuses, later direct release enables the same carrier. Original whole and ex-UNGOVERNED controls impose no invented carve-out release. SC-L9T1-1 remains. SD-194/195/R6. |
| T14–T15 | Existing signed quiescence-list/designation/window/authentication controls plus real own/foreign/late-record and ordinary-carrier integrations. Own acting record supplies conditions 5/6 without lifecycle `Support.current`; foreign or unadmitted records grant nothing. Invalid source remains no frame. Locators stay exact inert strings. SD-230/R7. |
| T16 | D1/D2 real frame issuance, fresh revising result, assessment/acceptance and actual integration on explicitly gate-free policy instances; D3 empty control and D4 MIGRATE/verifier minimum. Old result retains old run; fresh result names the native enactment run, bound at `k`. Ordinary gated D1/D2 refusal controls pass. **Two positive gate cells deferred under SD-257.** |
| T17 | Pure wait, identical-request idempotence, unchanged pending/budget, separately supplied missing premise then same-enactment success; ordinary mixed-defect behavior retained. Non-merit mutation detected. B9-G11/R8. |
| T18 | Real authorized/trial route: failed mode-only cutover cannot admit a native-only co-submitted judgment; independent never-lost evidence retains its existing route, with no publication. Trial-on-failure mutant detected. Catalogue §8.3/R8; no salvage repair made here. |
| T19 | Equal-tree carrying ACCEPT folds once; lifecycle/records-only ACCEPT/REJECT/unrelated carrier do not. Actual `integrates` is retained even with equal commits. Fold-at-record/changed-bytes-only mutants fail. I8/R9. |
| T20 | Real two-carrier race: first integration ends the second frame; late record refuses `ENACTMENT_FRAME` without append/effect/VIOLATION. Existing 7a controls retained. |
| T21 | Two named subjects are atomic when one proof is absent, then bind together at actual integration; true clean rebase and original identity are exercised. **Two-subject positive ordinary-gate cell deferred**; separate ordinary negative test checks both gate refusals and no mode/tenure/ref effect. |
| T22 | Cold/checkpoint boundaries before/after lifecycle record and at/after integration; modes, tenure, first binding and run/consumer state match. Old caches reject. Retained-history checks are described below. Manual §§21.6/5.9/R10. |
| T23 | Authenticated diagnostic histories missing conditions 1–4, wrong integrating/rebase identity, freeze and inherited bad authentication/window/unsupported-system controls. Semantic invalidity stops at `k` with earlier prefix queryable; no silent native state. No counterfeit chain is a production-ledger test. |
| T24 | F1/default/retired constructors and no native production-writer route; `/3` collection retained and `/4` collection refused. Old-system key-free historical state retained. Old parser rejects typed minima; new parser reads exact recorded typed values without cutover activation; malformed types still refuse. **Key-bearing old histories are compatibility diagnostics, not baseline-admitted histories.** |
| T25 | Real-owner fault variants below; Dispatcher wait control has no trial/submission churn. Each mutant's cited parent/counterexample, not mutant output, owns the expected result. |
| T26 | Repeated readback, mode-neutral append and later-policy suffix do not restart tenure/reapply lifecycle windows or erase native ledger fact. The policy suffix is a host-signed replay diagnostic; policy-adoption Admission itself is not qualified because its producer is staged. Full fencing/rollback belongs to 7b-iv. |
| T27 | Four separate real integrating-request negatives: only co-submitted reconstruction proposal, exact equivalence, prospective acceptance, or carve-out release cannot satisfy the held prefix. Earlier lifecycle/authentication refusal is preserved where reached. Each has a later separately admitted valid-premise request that can integrate. R2/R8 and catalogue §11.5. |
| T28 | Existing frame owner plus actual integration/replay: BLOCKED, overridden-but-open PROVISIONAL and REVOKED source; prospective frozen destination; changed and equal-tree carriers; adverse record after cutover record; source/destination structural codes, no trial/mode/tenure/publication effect, SD-165 wait and same-carrier relief where permitted. Actual latched ends require fresh work; no revival. Manual §§1.6/19.4, catalogue §8.3, Repair 2. |

PLAN and the other non-D1–D4 negatives are additional explicit resume-scope controls in `integration` and `build_scope`; they do not turn T16's D1–D4 result into generic-form qualification. Explicit frame Dispatcher APIs are covered. The inherited automatic CLI/frame-rerequest/reissue-loop transport limits remain for L9g/L10; no complete default transport loop is claimed.

The four current deferred methods are:

- `Consumers.test_t16_d1_positive_gate_disclosed_unexecuted_sd257`
- `Consumers.test_t16_positive_gate_disclosed_unexecuted_sd257`
- `Consumers.test_t21_positive_gate_disclosed_unexecuted_sd257`
- `Integration.test_positive_plan_integration_disclosed_unexecuted`

Ordinary companion tests pin D1/D2, both two-subject gate refusals, and the PLAN authority/no-effect premise. A positive implementation should turn the relevant expected-failure cell into an unexpected success that requires removing its marker. These cells do not assert that the unavailable positive path has run.

## Changed existing expectations

There are **seven changed assertion literals**, all within the detailed planned guard replacement/cache invalidation:

| Existing file | Exact change and owner |
| --- | --- |
| `test_phase_g_7a_admission.py` | Two replay-error regexes `premature cutover integration` → `unsupported cutover integration`; the isolated integrating code set and the actual-request reason inclusion each change `SCHEMA_UNSUPPORTED` → `ENACTMENT_CUTOVER` (four assertions). 7b-i R8/R10/T23 replace the staged guard with the real semantic refusal. |
| `test_phase_g_7a_frames.py` | Clean-rebase code set `SCHEMA_UNSUPPORTED` → `ENACTMENT_CUTOVER`; one replay-error regex gets the same `unsupported` replacement (two assertions). Same owners, exact proof preserved. |
| `test_gate_lift_l7b.py` | Checkpoint implementation key `ssds-derivation/4` → `ssds-derivation/6` (one assertion), R10. Protocol/ruleset assertions are unchanged. |

Two existing test method names/docstrings now describe the cutover wait rather than the staged guard; ordinary `review()` is supplied to isolate that wait instead of concealing a real review obligation. The dispatch fixture's optional GATES defaults to its previous empty value. `test_phase_f_step4e.EngineWiring.fake` adds the real Frame invariant `cutovers={}` for `enactment=None`; no expected behavior/value was weakened. New tests/fixtures and their internal development corrections are not changes to pre-existing accepted expected values.

## Mutation evidence

The final bounded batch is [mutants-final/mutants.json](s23-resume-evidence/mutants-final/mutants.json), with individual commands, inherited environment, patches, logs and source manifests. [mutation-final-applicability.json](s23-resume-evidence/mutation-final-applicability.json) binds all 23 copies to final runtime bytes except each documented patch; recorded earlier producer-commit metadata is preserved rather than rewritten as a new original run.

**23 variants: two no-op controls pass; 21 fault variants, 19 detected and two redundant survivors.** Of the 19 detections, 13 are assertion failures and six are errors/escaped exceptions. The latter are bounded discriminators, not successful assertion-based demonstrations of the desired refusal code.

| Fault family | Result |
| --- | --- |
| Skip condition 1/2/3/4 at integration | Each detected, via replay/error boundary after the invalid integration attempt. |
| Skip condition 5 or 6 separately | Both survive. They are the same own admitted acting authenticated fact in the accepted query; deleting one leaves the other plus record/window/authentication checks. Each survivor's follow-up runs the real positive integration, foreign carrier and second-carrier controls (three tests OK). This does not independently discriminate the two verbal conditions or claim all faults are killed. |
| Make ENACTMENT_CUTOVER merit; run failed native trial | Detected; trial mutant is error-based, merit mutant assertion-based. |
| Fold at lifecycle record; open guards without replay fold; fold only changed bytes | Detected by exact binding/effect and replay controls. |
| Omit integration freeze; read ADMITTED in task frame; omit mode-only subject terms | Detected at structural/Legality/real gated-consumer owners. |
| Read status at base or prospective frame; read prospective policy minimum | Detected; prospective-policy mutation is error-based. |
| Accept any migration witness; restrict exemption to whole-tree equality; borrow foreign enactment record | Detected by direct endpoint, unrelated-path and own-record counterexamples. |
| Remove non-D1–D4 staged guard | Detected: an EVIDENCE_RECORD trajectory actually ACCEPTs, and GENERATED loses its required staged refusal. This exposed and then discriminated the repaired scope spill. |

The six error-based detections are the four skipped-condition variants, failed-trial variant and prospective-policy variant. Full logs are retained. Earlier 15/7-variant development batches and their failures are not added again to claim more distinct mechanisms or a global mutation score. No mutants ran beside a full suite.

## Retained fixture/replay custody

[prior-stage-receipts.json](s23-resume-evidence/prior-stage-receipts.json) preserves 42 original 7a artifacts by hash. Their original producers cleaned ephemeral test homes; the exact original signed genesis/head inputs were not archived. This build cannot claim to have migrated or replayed those unavailable exact histories.

Instead, separately labeled old-stage fixtures were recreated from pinned `f3c411f1`: D3 empty/retry, true disjoint rebase, and D2 assessed. They retain actual old SCHEMA_UNSUPPORTED decisions and `/4` caches. Three intermediate `/5` trajectories from `224ab265` and three fresh final-runtime `/6` trajectories are also retained. Each receipt under `s23-resume-evidence/fixtures/` records source, ruleset, genesis/head, policy, commands, witnesses, mode/tenure, object/checkpoint identities and SHA linkage to its separately recreated predecessor. No fixture private keys are retained.

[final-retained-replay.json](s23-resume-evidence/final-retained-replay.json) and its log show **nine signed histories replayed and 36 cache checks**: 12 old `/4` and 12 interim `/5` caches rejected, plus 12 final `/6` warm-parity checks. Product integration refs match the recorded heads; old recorded decisions remain unchanged. Cold/warm mode, tenure and first binding agree. Rebuilding fixtures is disclosed selection, not a substitute for unavailable original-ledger custody.

The before/after typed-policy diagnostic is separately recorded in `old7a-policy-parser.json` and `new7bi-policy-parser.json`; the old baseline rejects all typed minimum tokens, the new parser accepts each exact token, and both reject malformed bool/int cases as applicable. No old recorded refusal is relabeled ACCEPT.

## Execution evidence, tallies and deviations

All paths in this section are in [s23-resume-evidence](s23-resume-evidence/).

| Check | Result and receipt |
| --- | --- |
| Full SSDS suite on final commit | **223/223 module processes OK, zero FAIL, missing, duplicate or unexpected modules** at `687da9a3`; about 49.2 minutes to audit. `full-ssds-final.log`, `full-start.json`, `full-tally-final.json`, `audit-final-full.py`. Two workers, offline environment. The supplied wrapper exits zero even on FAIL, so its exit alone was not used. |
| Protocol suite | **435 tests OK, skipped=3**, `protocol.log`. Two remote bootstrap tests and the 6.4 bootstrap class setup are skipped because live public fallback is disabled; no live fallback verification is claimed. Protocol owners remain byte-identical. |
| Core independent/package regression | **395 tests / 13 modules OK**, explicitly offline, final bounded **one-worker** run, `core-final-offline-bounded.log`. Product source is identical at final tip. Earlier corrected bounded two-worker run also passed. |
| Canonical/frozen snapshot check | Current Protocol 7.2 matches canonical source; frozen 5.16, 6.0–6.6 and 7.1 snapshots coherent, `snapshot.log`. |
| Models | `run_models.py --seeds` with `/home/samjin/miniconda3/bin/python -B -I`: **seeds OK, final OK**, `models.log`. Models unchanged; design evidence only. |
| Final deferred-premise focused check | **9 tests OK, expected failures=4**, `deferred-premises-final.log`, exact final test controls. |
| Legacy Frame fixture correction | **30 tests OK**, `phase-f-step4e-corrected.log`. |
| Earlier focused slice evidence | `slice2-last-controls.log` 65 tests OK; `slice2-repairs-verified.log` 37 OK; `slice3-regression.log` 25 OK with three expected failures. Later scope/final controls supersede any earlier scope claim. |
| Scope/final focused invocation | `scope-final-focused.log` has 55 executions and one wrong requested test-class loader error; **not a pass**. Corrected `scope-final-corrected.log`: four tests OK. Final full suite executes the complete final inventory. |
| Signed replay / mutants | Nine histories, 36 cache checks; 23 final mutation variants as bounded above. |
| Static/custody | `git diff --check bc9b8dc7..HEAD` passes, clone clean, final bundle verifies, 13 source bindings and 42 old artifacts unchanged; `final-scope.json`, `final-static-verification.json`. No tracked main-repository diff observed. |

[final-test-discovery.json](s23-resume-evidence/final-test-discovery.json) inventories **4,215 discovered case executions**, zero loader errors, **ten declared skipped cases** with exact IDs/reasons, and **seven expected-failure methods**. The latter comprise the four current positives above and three inherited revision-11 adverse completing-route deferrals awaiting Manual §10.2 (`AdverseStopped` human/P8/part-naming methods). Static discovery is not an individual-case pass tally or a count of all dynamic skips. Imported fixture/base classes can produce repeated case executions. The full wrapper supplies module outcomes only; no claim of 4,215 passing cases is made.

Deviations and unsuccessful evidence remain visible:

1. Two early Core commands inadvertently used the runner's default **13 workers**, contrary to the task cap. The first also attempted pip index resolution and failed under the network restriction (`core.log`); no external package was obtained. That invocation is not described as a compliant no-network run. Later runs explicitly set `PIP_NO_INDEX=1`, the existing local `/tmp/codex-7bi-offline-wheels`, disabled pip version checks, and bounded workers to two and finally one. `core-offline.log` preserves the default-worker run; `core-offline-bounded.log` and `core-final-offline-bounded.log` preserve the corrected runs. This does not erase the initial resource/attempt deviation.
2. The `bed7e4b5` full run was interrupted, exit 130, when the non-D1–D4 scope spill was found. Its empty log/receipt are retained; it is not a pass.
3. The complete `1519e44d` run had 223 modules: 222 OK and one failed module, `test_phase_f_step4e`. Detailed rerun showed four errors from its autospecced Frame exposing a non-iterable MagicMock for absent `cutovers`. The real `enactment=None` invariant is an empty mapping. The fixture-only `64c0a599` correction passed focused checks; no production workaround or weakened expectation was introduced. See `full-ssds-1519e44d-before-fixture-fix.log`, `full-tally-1519e44d.json`, `phase-f-step4e-detail.log`.
4. The `64c0a599` rerun was also interrupted, exit 130, at the final coverage audit: D1 and two-subject gate refusal premises needed ordinary passing controls outside expectedFailure. Commit `687da9a3` added them and explicit positive-cell premises. The first new control attempt omitted product-ref initialization and failed three fixture setup checks; `deferred-premises-development-ref-fixture.log` retains it. Correct composition/initialization then passed the nine-test focused run and the final full suite. See `interrupted-full-run-64c0a599.json` and its empty log.
5. Earlier local fixture/schema/encoding/import/cwd/wrong-class attempts and mutation-development logs remain in the evidence directory. Their names containing “final” do not confer success; the qualifying tallies are the ones explicitly identified above. No real ledger or unrelated worktree was used to repair a test.

Load was checked before heavy runs. The final full suite began at load about 3.35 with two jobs; no mutants or other test batches ran beside it. The corrected Core run used one job. The early default-Core parallelism remains the exception disclosed above.

## Three required answers

**1. Material findings.** No scientific or numerical finding was produced. Material software findings were: the inherited PLAN write-authority conflict (upheld, unresolved); revision-only integrated-output derivation omitting mode-only subject terms (repaired at the existing write-set/items owner); and an interim scope spill that would open EVIDENCE_RECORD integration outside the explicit resume authority (repaired by retaining the staged guard, with real accepting mutant evidence). The accepted ADMITTED-context N1 was repaired as required. A stale Frame test double and incomplete deferred-positive premise controls were corrected as test-evidence defects. Parallel-check F1–F3 remain attributed adjacent observations, not accepted fixes or independently confirmed closure.

**2. Realized results, or engineering gate evidence with a null envelope.** This is engineering gate/Review evidence, not realized scientific results. It examines synthetic, signed, F1-opted scratch Admission, actual local publisher/ref/append, derivation/fold/binding, frame consumer/Dispatcher, replay/checkpoint, structural freeze and specific counterfactual faults. Within that envelope, the authorized D1–D4 trajectories integrate at actual `k` and the specified negatives refuse without an unauthorized mode effect. Unexamined are real scientific adequacy/results, truth/completeness of imported legacy material, live ledgers, production qualification, G4, rollback baseline, full fencing/rollback/crash/scale behavior, and complete default CLI/frame reissue transport. Synthetic D1/D2 labels do not establish consequential scientific authority or a scientific tension search. No retention/projection product behavior was added: retained review artifacts were implementer-chosen within the authorized scratch home. The model seeds provide design checks only. Deferred positive gates and PLAN are outside the successful-trajectory envelope.

**3. Variants, selection, data and lineage.** A conservative lower bound is **27 executable code variants**: six named non-mutant tested snapshots (`f3c411f1`, `224ab265`, `bed7e4b5`, `1519e44d`, `64c0a599`, `687da9a3`) plus 21 distinct final fault variants. Some non-mutant snapshots differ only in tests. The two no-op copies and repeated mutation batches are controls/repetitions, not extra mechanisms; the assembled baseline and transient/uncommitted fixture edits are not added to inflate this lower bound. Exact total exploratory variants were not completely snapshotted and are unknown. Earlier stopped-run lineage is separate; this is not a project-wide search count.

Selection followed fidelity to the named semantic owners and reachable signed counterexamples, not a held-out benchmark or independent empirical sample. Synthetic trees, policies, actors/keys, records and carrier families were reused. Cases were added after observed failures (mode-only outputs, scope spill, stale fake, deferred premises); that adaptation is disclosed. Old-stage source was pinned and fixtures explicitly recreated with new identities; original receipt hashes remain cold evidence. Fault copies inherit `os.environ`, change the recorded mechanism and retain their logs; no-op and source-byte checks bound applicability. There was no parameter optimization, scientific-data selection, external-data acquisition or claim of unbiased mutation coverage.

## Exclusions and handoff

No push or merge was performed. No real ledger was written. Main-repository writes were confined to `scratch-l9-2026-11-20/7b-i-build/`; implementation, test/mutant copies and fixtures were under `/tmp`. Manual, catalogue, workplans/plans/drafts, models, PEM, release-state owner and protocol source/distributions/snapshots were not changed. PEM remained cold for this bounded implementation; no memory publication was attempted.

Nothing of 7b-ii through 7b-iv, the parallel SD-248/domain change, gate brief repair, gate producer, or GATE_DECISION REJECT salvage repair was implemented. Existing freeze/latch/relief and ordinary scope/gate/verifier authority were reused. No new authorization channel or PLAN exception was created.

The bundle and exact candidate are ready for the requested independent cross-family Review under these limits. Its findings/disposition, stakeholder reconciliation and later gate/production acceptance remain with their real owners. The final evidence manifest is `s23-resume-evidence/final-artifacts.sha256.json`; it binds this report, the bundle and retained evidence without treating any of them as authority.
