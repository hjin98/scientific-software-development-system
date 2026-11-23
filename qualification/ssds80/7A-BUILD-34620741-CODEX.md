# Phase G 7a bounded D4 build — slices 1–3

Completed bounded build of slices 1–3, with the prescribed qualification, for the stipulated Claude-family Review. Final checks completed on 2026-11-23; exact receipt below.

## Serious Challenges and decision limits

No new `SERIOUS CHALLENGE` was found against the detailing's accepted owners. Inherited SC-G2 and SC-L9T1-1 remain open at their existing owners; this build does not resolve them. An ex-UNGOVERNED subject is not G4-qualifiable under the current text. Human legacy-run enumeration remains an attestation, not something derivation can prove complete.

This is a fixture-only, safely partial implementation for cross-family Review. It is not integrated, independently reviewed, stakeholder accepted, a gate lift, or production/real-ledger qualification. Slice 4 (T9/T13) waits on the exact completed revision-11 build. Actual cutover integration, admitted native tenure and acceptance binding remain 7b work. The temporary 7a integration refusal must be replaced coherently at 7b-i; `/4` receipts here are bound to this implementation commit and stage, and are not replay-stable across that replacement.

Implementer identity: current Codex GPT-family session. The requested exact `gpt-6.1-sol` model identity is not exposed to this session and cannot be verified. This limitation was disclosed before proceeding. No separate reviewer or sub-agent participated; implementer checks have common-mode limits. A Claude-family Review remains required before integration.

## Identity, authority and custody

- Governing protocol: SSDP **7.2.1**, as explicitly bound by the handoff; SSDS 8.0 G2 Phase G part 7a, detailing at plan revision 202.
- Baseline: `de7ed2e0e8070058e46ffd04331559920f3d4ad8`.
- Candidate: `346207417aefe3c5919f11126312fb15f67e6e0e`.
- Clone: `/tmp/codex-7a-build`; branch: `codex/7a-build`. No push, network access or real ledger access.
- Scope authority: [handoff](CODEX-HANDOFF-7A-BUILD.md), SHA-256 `8da07767e364d59ba10e222092dd583c770c814c7ca17673d62e438409792733`; checked detailing `workplans/active/SSDS-8.0-G2-7A-DETAILING-DRAFT.md`, SHA-256 `cc9911bc6bff6752d53041b1df814616d1e6fc6c557b33bcc84964cf26f6d104`.
- Exact owner blobs/hashes, including Manual, catalogue, plans, stakeholder decisions, recheck, release-state and protocol version: [source-bindings.json](checkpoint/source-bindings.json). Release identities were read from their owner, not inferred from branch names.
- Changes: 25 files, 1,251 insertions / 68 deletions. Only `orchestrator/src/ssds/` implementation and five new fixture/test files. No baseline test expected value changed.
- No change to source protocol, generated distributions/snapshots, release state, Manual/catalogue, workplans/plans, models or PEM. The five revision-11-owned implementation files remain unchanged. Original-repository writes are confined to this requested scratch directory. PEM remained cold for this bounded new feature; no memory promotion occurred.
- Bundle: `codex-7a-build.bundle`, prerequisite baseline above; updated immediately after every commit. Final verification passed; SHA-256 `377a3f10ae69ebcfc19a6cf51246b2fa35ef8dba4cbb28f1ad77aceda8cec403`. [Final custody receipt](checkpoint/final-custody.json) binds the bundle, candidate and final evidence hashes.

| Commit | Purpose |
|---|---|
| `afcf2216e73842c4a58b4f4621c94dcb165aa40b` | Slice 1: closed grammar and fixture system |
| `4c346a5e4799bc43442b253eebc4301a8f7bf972` | Slice 2: signed window, replay and staged integration guard |
| `038c85dcbdee98c7484a4c917a1413da73ae25cc` | Slice 3: prospective native frame/tenure and acceptance proof |
| `80d75ac7871a4e5a9e34fe10fd4cff07cb5aa14b` | T4 qualification using a real private Journal |
| `ad115a0bf29599b47d290decfe7000ab192e9363` | Public derivation API and ordinary-request boundary repairs |
| `346207417aefe3c5919f11126312fb15f67e6e0e` | Bind checkpoint `/4` activation to authenticated genesis |

## What was built and why

### Slice 1 — closed grammar and fixture-only activation

Owners: R1/R2, SD-228/229, Manual §19 and §27.3. Files: `ledger/schema.py`, `ledger/read.py`; individually audited version branches in `admission/authenticate.py`, `admission/engine.py`, `derivation/history.py`, `attention.py`, `human_carrier.py`, `offer_basis.py`, `offers.py`, `reports.py`, `mode_moves.py`, `structural.py`, `realization.py`.

The new subject form is exactly `{subject, from, to, quiescence}`. Each mode is a closed mode object. Quiescence is a closed enumeration of the three run kinds and three dispositions, with unique exact `(kind, locator)` identities. An empty list is valid. Locator length is 1–4096 characters; locators are neither normalized nor opened/executed. Grammar permits all four closed mode shapes so semantic transition permissions and S-25 precedence remain a separate owner: equal sides produce `SCHEMA_RECORD`, an UNCLASSIFIED side produces `REF_MODE`, and only LEGACY/UNGOVERNED to NATIVE is implemented. Native-source/rollback directions and unit/baseline forms remain explicitly unsupported pending 7b; RN9 is retained.

`ssds-rules/4` is a signed fixture-genesis system, never the production default (which remains `/1`). No in-place switch to or from `/4` is allowed. Existing genesis machinery enforces fixture opt-in, so `admission/genesis.py` needed no change. Explicit `JOINT_FIXTURE_SYSTEMS={/3,/4}` carries only the inherited capabilities that already belonged to `/3`; it does not indiscriminately widen every supported-system branch. `fixture_collection_admission` remains exactly `/3`-only.

Execution compatibility freezes the old matrix: evaluation on `/1` or `/2` accepts recorded `/1,/2`; `/3` accepts `/1,/3`; `/4` accepts `/1,/3,/4`. Newly recorded `/4` execution observations pin `/4`. Older new-observation behavior remains unchanged. This prevents a growing global supported set from retroactively changing older histories.

Checkpoint resume additionally requires every cached ruleset's `/4` membership to agree with the authenticated genesis. `/4` cannot legally be adopted or dropped later. This blocks an injected/dropped `/4` tag even when the cache body digest is recomputed while its ledger-derived key stays unchanged. This is the specific R1 activation invariant, not a general authentication claim for arbitrary operator cache contents.

### Slice 2 — one ledger-owned carrier/window query and safe staging

Owners: R3/R7/R8/R9, Manual §3.5/§19.5/§21.6/§26.2; catalogue §19.5 and bound-item owners. Files: new cohesive `derivation/cutover.py`, public exports in `derivation/__init__.py`, `admission/engine.py`, `derivation/history.py`.

The shared query resolves an admitted producing TASK_RESULT, its original/rebase transformation frame and producing task, the immutable bound item revision with a pre-result accepted item, and the affected-region naming of the subject. It does not substitute the latest plan, governing set, write scope, Journal or frame existence/currentness/workflow for those facts. D1–D3 requires AUTHOR with authority equal to the held subject kind; D4 requires MIGRATE. Subject kind/domain are preserved. The signer is authenticated separately from membership in the held domain's `cutover_holders`; acceptance authority alone does not grant designation.

The signed source object must equal the full held mode, the target is NATIVE at the exact active `/4` system, the carrier must not be integrated, and one subject/enactment has one record across rebase frames or changed signed bytes. Other named subjects retain their own windows. Fully declared rebase spelling must match a real resolved rebase; no registry or new identity authority was introduced. Refusals reuse the detailed R3 codes, append nothing and do not spend a merit retry.

`admit_lifecycle` and pre-entry replay use that same query. Lifecycle admission records the signed decision/attestation without enacting mode or tenure. Replay evaluates historical policy/source/window at the pre-entry prefix; later designation cannot rewrite an earlier verdict. Old systems refuse the new shape before an old `fields['mode']` fold. Cache invalidation follows the inherited fixture capability boundary.

R8's explicit non-merit `SCHEMA_UNSUPPORTED` guard refuses cutover-carrier integration before publisher effects. Validation avoids an optimistic integration trial once that guard applies. Cold and checkpoint-resumed readback reject manufactured premature integrations, including rebases. A carrier with no cutover can still integrate normally; a subsequent record fails the already-integrated window without inventing a violation.

Ordinary signed request submission explicitly refuses the new subject-cutover form before its optimistic trial; only the opted lifecycle entrypoint can write it. Public `cutover_records`/`cutover_problems` exports preserve the Manual §26.2 component boundary. F1 still runs before state access for an explicitly opted lifecycle kind; default production compositions opt into no lifecycle kind and have no publisher.

### Slice 3 — prospective native mode, tenure and proof

Owners: R4/R5 plus the local run consequences of R6, Manual §7.4–§7.6/§19.5, catalogue §1.2/§10.2/§19. Files: `derivation/frames.py`, `structural.py`, `state.py`, `support.py`, `runs.py`, `enactment.py`.

A frame sees only its own enactment's cutovers. The subject and its retained parts acquire prospective NATIVE mode; admitted mode/tenure remain unchanged. The structural mode-mixing exemption covers only that exact retained subject scope. Unrelated membership crossings still fail. A full signed-source mismatch consistently gives no frame, `no_frame='ill-formed'`, absent frame state and false record currentness. Governance-signature changes belong in the frame write set even for unchanged bytes.

One shared tenure-start predicate covers mode-only cutover. The prospective identity is `(subject, enactment)` rather than a fabricated future ledger position; admitted tenure remains an integer position. Exact-triple acceptance selection uses the same enactment, structure, current basis, qualification/independence and uncounted witness requirements. Whole-subject cutover branches away from promotion-only source-subject, parent-scope/acceptance and release premises. Missing acceptance leaves an existing prospective frame with a missing proof.

Pure-mode cutover starts the producing enactment's run. The carrier's earlier result keeps its admission-time named run; later visibility never retargets it. These are structural/run/proof checks only. Assembled D1/D2 counting readiness, obligations and Dispatcher/brief paths remain T9/T13 in slice 4. No new system obligation, cutover gate, duplicate decision record or automatic G4 approval was added.

### D4 deviations and resolved defects

No accepted outcome or parent contract was amended. The helper filename is expressly delegated by the detailing. Existing genesis machinery was sufficient. The two entry guards and checkpoint guard enforce R1/R3/R8 at their real owners. No new state store, persistent cutover registry, plan language, journal-owned semantic fact, UI/projection or evidence-retention mechanism was introduced.

Four implementation defects were found and resolved: optimistic integration trial ordering after the R8 refusal; three internal derivation imports detected by fitness; an ordinary-request `Undecidable` escape instead of controlled refusal; and a recomputed-cache-body `/4` activation bypass. They were coherent-parent D4 defects, not evidence against the accepted owners. Raw failed/interrupted evidence is retained below.

## Qualification and evidence

Runtime: `/tmp/claude-1000/ssds-runtime-20261115/bin/python` (Python 3.13.13); `PYTHONPATH=src`, cwd clone `orchestrator/`. Root protocol checks use the same interpreter. Models use `/home/samjin/miniconda3/bin/python -B -I`, cwd `qualification/ssds80/models`. Load was read before heavy runs; at most two jobs, one when load exceeded 24, and no mutant/full-suite overlap. No network gates or live namespace environment were enabled.

All 44 new test methods have owner/discriminator docstrings; nested signed control combinations are not counted as separate methods. Their files are `test_phase_g_7a_schema.py` (6), `_activation.py` (9), `_admission.py` (21, including inherited old-system instantiations), `_frames.py` (8). `unittest` counts include inherited methods; source-defined method counts differ. No existing expected value was changed.

| Matrix | Real-owner evidence and boundary |
|---|---|
| T1 | Closed/nested schema, all 3×3 run/disposition pairs, typed duplicates and locator bounds; authenticated malformed chain halts at prior readable prefix; signed malformed lifecycle refuses without append |
| T2 | Signed fixture opt-in/default `/1`, old `/1,/2,/3` refusals cold/warm, prohibited switches, six corrupt/honest checkpoint pairs, `/3`-only factory, inherited attention/atomic human answers/suspension, frozen execution matrix |
| T3 | Signature versus held-domain designation, missing designation, authenticated nonholder; later policy changes cannot repair old pre-entry proof |
| T4 | Real private Journal INTENT/ISSUED/HANDED/SUBMITTED data cannot satisfy an admitted carrier; actual admitted result can; bogus/ADMITTED frames and ordinary signed submission refuse |
| T5 | Nine real signed author-kind/authority controls, affected versus governing/write scope, actual later plan absorption with bound revision preserved, immutable pre-result acceptance/binding controls |
| T6 | Changed bytes/timestamp and original/rebase frame duplicates refuse by subject/enactment; distinct subjects remain possible; actually integrated no-record carrier closes the late window |
| T7 | Full source equality, exact target system, S-25 ordering, UNCLASSIFIED, staged native-source/rollback/unit/baseline forms; real signed native `/3` envelope on `/4` refuses |
| T8 | Real prospective frame/state and missing-proof preflight, unchanged tree, exact retained scope, unrelated frame and unrelated crossing; admitted mode/tenure unchanged |
| T10 | D3/D4 exact qualified independent native acceptance without promotion baggage; wrong actor/triple/enactment/structure/stale basis refuse; real registered clean rebase preserves preflight proof. Final integration binding remains 7b |
| T11 | Signed legacy release and non-native transition produce real source drift: existence/currentness fail consistently; complete post-cutover two-carrier history remains 7b |
| T12 | Record can precede conditions; actual integration attempt refuses non-merit before publisher, mode change or retry. Explicitly temporary, not condition-1 threshold qualification |
| T14 | Scratch production constructors, valid signatures, default and opted-with-F1 refusal, no append/mode effect; production `/4` genesis cannot opt in |
| T15 | Pre-entry historical policy/source/window and signatures; cold/warm replay, checkpoint activation, old/new contexts; manufactured premature integrations refuse. Corrupt-history diagnostics are not admitted positive trajectories |

T9/T13 are deliberately unexecuted and blocking for slice 4's assembled claims; local run assertions do not close them. Six additional methods in [qualify-extra.py](checkpoint/qualify-extra.py) cover wrong-ledger signature, changed kind/domain, EXTERNAL target, native envelope system, real signed acceptance by a registered non-acceptor, ordinary submission, and a supplied fence receipt that cannot reopen an integrated window. Some methods combine controls. Supplied-history controls are semantic diagnostics after assumed ledger authentication, not claims that malformed/fenced histories were accepted by Admission.

### Commands and results

| Check | Result / output |
|---|---|
| Slice 1 focused/inherited | 61 tests, pass; [slice1-tests.log](checkpoint/slice1-tests.log) |
| Slice 2 focused/inherited | 44 tests, pass plus naming controls; [slice2-tests.log](checkpoint/slice2-tests.log), [slice2-naming-tests.log](checkpoint/slice2-naming-tests.log) |
| Slice 3 focused/inherited | 70 tests, pass; [slice3-tests.log](checkpoint/slice3-tests.log), [slice3-controls.log](checkpoint/slice3-controls.log) |
| Final checkpoint repair | 95 tests, 139.271 s, pass: fitness + all 44 new tests + inherited activation; [checkpoint-repair-tests.log](checkpoint/checkpoint-repair-tests.log) |
| Final root protocol | `python -B -m unittest discover -s tests`: 435 tests, 45.698 s, OK, skipped=3; [protocol-suite-complete.log](checkpoint/protocol-suite-complete.log), exit file 0 |
| Final models | `run_models.py --seeds`: seeds OK, final OK; [models-seeds-complete.log](checkpoint/models-seeds-complete.log), exit file 0 |
| Final extra controls | 6 methods, 15.067 s, OK; [extra-controls-complete.log](checkpoint/extra-controls-complete.log), exit file 0 |
| Final mutation series | No-op 44 tests passed; all 23 faults killed, no harness errors; [mutants-checkpoint/results.json](checkpoint/mutants-checkpoint/results.json) |
| Final full SSDS | **206 module invocations OK, 0 failed**; all tally lines inspected; [full-ssds-final.log](checkpoint/full-ssds-final.log). Exact command below |
| Whitespace/custody | `git diff --check de7ed2e0..HEAD` passed; clean source tree; all 25 candidate-file hashes and bound-source hashes match; scope and bundle verification passed; [final-custody.json](checkpoint/final-custody.json) |

The exact final full-suite command, launched from `/tmp/codex-7a-build` after `cat /proc/loadavg` returned a 1-minute load of 6.48, was:

```bash
SSDS_JOBS=2 bash /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/run-full-jobs.sh /tmp/codex-7a-build /home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7a-build/checkpoint/full-ssds-final.log
```

The file-level full runner discards method summaries and exits zero even when a module fails. The final tally and every `FAIL` line must therefore be inspected. [full-discovery-complete.json](checkpoint/full-discovery-complete.json) inventories 206 module files and 4,061 discovered case executions; that is not a claim of 4,061 individual passes. [full-declared-limits.json](checkpoint/full-declared-limits.json) identifies ten declared skipped executions (slow or live namespace opt-ins off) and two inherited expected-failure cases in `test_gate_lift_l9_review_family` (`RevokedAlone`/`RevokedBesideStale.test_a_route_remains`). Those belong to revision-11 work and are not fixed here. Runtime skip counts are not captured by this wrapper. All 44 new tests and six extra controls have no skips/expected failures.

Root protocol's three skip events are two remote `/6.2` and `/6.3` bootstrap tests and the `/6.4` remote readiness class's `setUpClass` (five methods unexecuted, one skip event). No public fallback fetch was enabled. Exact identities/reasons are in [protocol-skip-identities.json](checkpoint/protocol-skip-identities.json).

The model runner retains historical refuted candidates with recorded misses as intended, plus settled/proposed/provisional labels. Its final OK does not mean every historical reading has zero misses, or that proposed readings became accepted. Current cutover-family output has 48 cases (1 proposed, 2 provisional); review-X has 56 (12 proposed). These remain design evidence, not a replacement for production consumer checks.

### Discriminating mutations

The final script is [run-mutants-checkpoint.py](checkpoint/run-mutants-checkpoint.py). Each copy starts from the exact candidate, inherits `os.environ`, changes one unique AST-parseable source site, runs serially under the pinned runtime, and records load, patch bytes/hash, copy path, test identity, return code and log. No-op ran all 44 new tests and survived (125.353 s unittest time; 126.630 s subprocess wall time). All 23 fault variants were killed, with no harness failures. Each table row is KILLED; full patch sites and individual logs are in `mutants-checkpoint/results.json`. Every fault had an assertion discriminator except `ordinary-request-writer`, whose escaped `Undecidable` itself violates the controlled-refusal requirement. Naming mutants additionally produced downstream errors after violating their expected semantic outcome; those are not counted as extra evidence.

| Fault | Discriminator |
|---|---|
| remove-designation | Authenticated nonholder |
| name-by-governing | Bound affected-region naming |
| name-by-latest-item | Later accepted plan revision |
| omit-authority-equality | AUTHOR mismatch with empty write scope |
| trust-declared-carrier | Real private Journal, no admitted result |
| duplicate-by-bytes | New signed bytes, same subject/enactment |
| duplicate-by-frame | Real clean rebase, same enactment |
| enact-at-record | Faithful early `to` mode fold, unchanged admitted mode/tenure assertion |
| skip-signed-source | Full signed source mismatch |
| ignore-source-mismatch | Pending frame invalid after real source drift |
| inconsistent-no-frame | Existence/currentness/no-frame agreement |
| omit-mode-only-run-start | Unchanged-tree prospective run |
| retroactive-run-name | Earlier result's fixed admission-time run |
| use-admitted-tenure | Other-enactment same-triple witness |
| promotion-proof-for-cutover | Whole subject without parent/release premises |
| exempt-all-mode-mixing | Unrelated membership crossing |
| global-old-execution-set | Entire historical compatibility matrix |
| remove-f1 | Deliberately opted lifecycle under installed F1 |
| remove-lifecycle-optin | Default production composition |
| remove-integration-refusal | Non-merit pre-publisher refusal |
| checkpoint-system-switch | Six genuine signed genesis/cache controls |
| ordinary-request-writer | Real signed ordinary submission |
| remove-replay-integration-refusal | Cold/warm premature integration readback |

Mode-only run and retroactive-name mutations discriminate the local run owner; they do not qualify slice 4's assembled T9 consumer. Journal mutation discriminates T4, not T13's Dispatcher assembly.

Earlier evidence is retained: [full-ssds.log](checkpoint/full-ssds.log) is the first complete run, **206 modules / one failure (fitness)**, not a pass. [fitness.log](checkpoint/fitness.log) records the three internal imports; [extra-controls.log](checkpoint/extra-controls.log) records the ordinary-request exception. [checkpoint-system-probe.json](checkpoint/checkpoint-system-probe.json) records the cache activation bypass. [full-ssds-interrupted-checkpoint.log](checkpoint/full-ssds-interrupted-checkpoint.log) is the subsequent interrupted run (exit 130), not qualification. Development diagnostics and earlier slice logs remain discoverable under this directory.

The first early-fold mutation merely caused `KeyError`; that was judged an inadequate discriminator and is not claimed as semantic qualification. A faithful refined fold assigning the native target was then killed by an assertion, and the final series directly uses that faithful version. Earlier `mutants/` and `mutants-final/` receipts remain historical overlapping trials; they are not independent corroboration of the final candidate.

## Required questions

**1. Material findings.** Four resolved D4 defects are described above. No new scientific finding, accepted-owner contradiction or Serious Challenge was established. Remaining material uncertainty lies in the expressly deferred consumers/7b integration and inherited challenges, not in a claimed full gate lift.

**2. Realized results or gate evidence; null envelope.** Results are engineering fixture evidence for the bounded slices. Real signed Admission, Journal exclusion, replay/checkpoint, frame construction, qualification and prospective preflight were exercised; some negative semantic histories were explicitly supplied. No scientific result, G2/G3/G4 acceptance, stakeholder ratification, real-ledger/production qualification, or independent Review is claimed. Null claims include completeness of human legacy enumeration, actual cutover binding/native admitted tenure, all six 7b integration conditions, unit-native/rollback/re-cutover semantics, complete two-carrier post-integration behavior, slice 4 T9/T13 revision-11 assembly, live sandbox/network behavior and general hostile operator-cache authentication. Required unexecuted checks remain with those owners.

**3. Variants: count, kind, selection, data and lineage.** One implementation lineage from `de7ed2e0`, six committed states listed above; no exhaustive count of transient editor states or pre-baseline project trials is available. Final mutation qualification comprises 24 fresh copies: one unmodified no-op plus 23 single-fault variants selected to negate the detailing's discriminators and the two discovered entry/cache boundary controls. They use synthetic signed scratch histories/content, not a scientific dataset, and all descend from the exact final candidate. Earlier overlapping mutation executions comprise 25 initial/refined/Journal copies and 23 public-API-stage copies; retain their lineage and do not sum them as independent evidence. Two full model-seed invocations used the mandated existing fixed case families, retaining refuted/proposed/provisional alternatives and their case counts in the logs. These were engineering/design checks rather than parameter fitting or scientific result selection. There is no scientific training/held-out data or claimed empirical generalization. Selection criterion is owner-prescribed pass/refusal behavior, no-op survival and fault discrimination, followed by inherited regression; failed and interrupted runs remain visible.

## Handoff boundary

Slice 4 must bind the exact completed revision-11 implementation and qualify T9/T13 at real Workflow/Dispatcher/brief/envelope/Admission owners, including D1/D2 new-result counting and ledger-only derivation across journals. The five files owned by that build were not touched here.

7b-i owes conditions 1–6 (held pre-cutover triple/domain-minimum and policy parsing, SD-232 condition 2, ordinary gates, applicable promotion/release, quiescence/decision), final §7.6 binding, `ENACTMENT_CUTOVER` placement and mode/tenure fold at integration, including empty-tree/cold/warm cases. Replace R8's temporary refusal and its T12/T15 assertions together; requalify stage-bound `/4` fixtures.

7b-ii owes native unit-entry geometry and source/destination/release conditions; 7b-iii owes baseline closure, rollback signer/origin/timing, `ENACTMENT_ROLLBACK`, UNGOVERNED/stop-Admission and fresh legacy acceptance; 7b-iv owes new-enactment re-cutover, post-cutover fencing/OVERTAKEN, retained native mode on legacy bytes and ordinary native reapplication/rollback. L9g/Phase G step 12 owes real-owner group-7 assembly and post-cutover two-carrier histories. L10 retains inherited Serious Challenges, temporary partial-build and human-attestation limits, later wording/token-placement disclosures and revision-11 dependencies at the detailing's named owners.

No merge, integration, push, acceptance or further implementation is authorized by this report. The deliverable is the bounded candidate and its evidence for the stipulated cross-family Review.
