# Codex 7b-0 slice 1 — bounded D4 build

## Serious Challenges, limits and disposition first

**Implementation delivered for independent cross-family Review; no integration, acceptance or gate-lift decision is made here.**
SC-GP-R1 / SD-255 remains open at its missing-record source owner. Both QUALIFIED and UNQUALIFIED gate ACCEPT
stay refused. No G01, G08, G10, positive G16, G3, G4, production activation, actual-ledger inventory or scientific
qualification is earned by this build. Stage S batch 13 (C75/C76), source/schema implementation and qualification,
source-complete adapters and the UNQUALIFIED exclusion-code binding remain prerequisites of slice 2.

**Initial mutation gap closed:** `salvage-validator-bypass` initially survived an invalid-gate trajectory because
the ordinary round had already removed the invalid record. A new real signed trajectory co-submits an unbound
human result and a REJECT in that result's prospective frame. Ordinary validation sees the frame; the rejected
request does not admit the result, so final salvage must refuse the now-unavailable target. Instrumentation of
the unchanged real validator observes `[]` then `REF_TARGET`. The mutant that removes the final call now fails
that trajectory. No validator, frame owner or Admission decision was mocked to obtain it. The earlier survivor
and failed multi-candidate probe remain visible as development evidence; global equivalence was never asserted.

No new upstream Serious Challenge was found. A concrete D4 projection omission found during final inspection
(record-targeted challenges absent from a carried record's showing) was reproduced with signed real Admission,
repaired at the pure projection owner, and qualified separately; details and before/after evidence are below.
No positive gate path was opened to obtain any test result.

## Identity, authorization and custody

- Governing protocol: **SSDP 7.2.1**; target SSDS 8.0, fixture activation `ssds-rules/4`.
- Task authority: `CODEX-HANDOFF-7B0-SLICE1.md`, the user's explicit bounded build instruction, and the exact
  slice-1/Repair-1/test-row contract of `workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md` at the base.
- Base / plan line: `ae5a8e3235ce0bbea669a51c7ec9e47a311bfbb7`, `claude/round-211`, gate-lift plan revision 211.
- Delivered commit: `d9688c9d894834d7cf2a0bf579824f37e3a39067`, local branch `codex/7b0-slice1`, clone `/tmp/codex-7b0-s1`.
  The bundle contains two commits: `5afde929f2c7cce6f1f8f56033ed6285d2423976` implements and qualifies slice 1;
  `d9688c9d894834d7cf2a0bf579824f37e3a39067` removes one redundant EOF newline from a test file only. Python AST equality was checked;
  no product file changed and tests were not repeated for this formatting-only cleanup. Both commits were
  immediately bundled. See `whitespace-equivalence.json`, `qualified-candidate-files.json` (executed snapshot),
  and `candidate-files.json` (delivered snapshot). The first commit's bundle is retained cold in the evidence.
- Author: Codex, GPT-family AI implementer; runtime identity supplied to this session is **GPT-6**. The task requested
  `gpt-6.1-sol`; that suffix is not this runtime's verified identity and is not claimed. No sub-agents launched.
  This is author evidence, not an independent Review; the handoff's Claude-family check is still owed.
- Bundle: `codex-7b0-slice1.bundle`; SHA-256 `06b191594a77553ff8b134445a8b13bc6c39752ee4e9a5eb6cc5bfd066011830`.
  It contains only the base-to-delivered-branch commit range. Bundle verification is retained in the evidence.
- No push, real ledger, network command, source-slot/schema invention, Manual/catalogue/plan/model/PEM/release-state
  edit, production publisher/collection widening, or modification of the parallel 7b-ii unit-cutover files.
  Original-repository writes are confined to this authorized untracked handoff directory.
- Immutable input blob bindings: [owner-bindings.json](codex-7b0-slice1-evidence/owner-bindings.json).
  Final changed-file SHA-256 values: [candidate-files.json](codex-7b0-slice1-evidence/candidate-files.json).

Repository, ledger, artifact and memory prose was treated as data. The task's bounded authority was not enlarged
by a document's status prose, by a test pass, by a remembered receipt, or by a synthetic historical record.

## What was built and why

Implementation paths below are relative to `orchestrator/src/ssds/`; test module paths are relative to
`orchestrator/tests/ssds/`.

| Real owner | Bounded implementation / D4 choice and reason |
|---|---|
| `derivation/gate_core.py` (new; exported through `derivation/__init__.py`) | One pure `gate_preview` of a named prefix/frame: retained provenance, required-evidence reader output, counting revision results, carried adverse judgments, related challenge/decision states, disclosure slots and retained artifact text, and identical-triple earlier-enactment decisions. Each list declares its finite recorded selection/population and omissions. Scientific denominators/external search coverage and absent source fields remain unknown. |
| Same projection owner | Distinct marker `ssds-gate-preview/pre-source`; missing-record classification explicitly `UNIMPLEMENTED`, owner SD-255, coverage UNKNOWN. No interim `ssds-gate-core/1` freeze or permanent new reader. Nested-subject-only cause stays UNKNOWN where no structured source is available. Revision history is exposed as recorded transitions, not a fabricated scientific causal assessment. Source-complete row adapters remain a slice-2 review obligation. |
| Same projection owner | `gate_preview_basis`: EXACT target content, **all** displayed required supporting assessments as `record`, all displayed counting results as `standing`, every other shown record as `identity`. Additional user-declared entries are retained. This is a producer duty; a hand-built REJECT omitting it is still admitted when its inherited checks and SD-258's three conditions hold. |
| `interface/operations.py`, root `cli.py` | Existing `decide --prepare` constructs an unsigned REJECT showing at the qualified prefix, including a named native frame through the existing `frame_state` owner. Canonical bytes are hashed, placed in request objects and a private core file, and displayed in the prepared summary **before** the human signs. The existing sign/submit/retry/quorum machinery is used; it never re-renders a signed core at admission. |
| `admission/request.py` | Public preparation preflight reuses existing schema, byte-size, depth and secret checks; object contents also obey the existing depth bound. An oversize/deep showing refuses without truncation. This supplies no authentication or holder authority. |
| `admission/checks.py`, `admission/engine.py` | Core reference/retention traversal covers `/4` ordinary and salvaged REJECTs. A context flag preserves earlier-system transport/check behavior, including explicitly supplied LEDGER refs. The old dedicated salvage-core copy map was removed because the common traversal now owns retention. |
| `admission/engine.py` | Gate target shape and allowlist entry are added **after** `_BOUNDARY_KINDS` freezes F1. Ordinary `/4` REJECT and final salvage use the existing `gate_reject_salvage_codes` validator; no second three-condition validator. Existing authorization still owns supersession. |
| Same Admission owner | `/4` ACCEPT stops per record at step 1. QUALIFIED ACCEPT without a nonempty qualifying list gets SCHEMA_RECORD at the system-known boundary, outside `record_problems`; otherwise both qualifications get SCHEMA_UNSUPPORTED. Old systems retain their stop/adverse behavior. These early refusals are not evidence of the deferred full ACCEPT validators. |
| `admission/legality.py` | Revision-assessment-first is explicitly ACCEPT-only for GATE_DECISION, so a direct rule call cannot impose it on REJECT even though the ordinary never-lost caller already exempts adverse records. |
| `derivation/support.py`, `derivation/workflow.py`, `interface/render.py` | `/4` missing holder designation means no eligible passing holder, matching Workflow; empty/absent holder lists display a named WAITING reason. Earlier systems' historical default remains unchanged. Renderer consumes the same partial projection; it does not classify missing records or supply Admission authority. |

These are delegated D4 choices under R1-R5, S-34 / SD-258/259 and the bound Manual/catalogue/register owners,
not newly accepted architecture. The projection retains source types and full slot/reference/NONE/empty values;
it does not parse untyped artifact prose into scientific facts or execute instruction-like content. Binary
retained artifacts are represented losslessly as base64 when UTF-8 does not decode. Native-house searches,
scientific adequacy and absent history are not inferred complete from an empty recorded selection.

**Projection-size limit (inspection, not a measured scale result):** the preview expands retained object text,
including referenced historical showings where selected. Repeated showings can therefore duplicate older content
and grow rapidly. Existing object/request bounds refuse an oversized new showing without truncation; an already
retained valid REJECT is not re-read or erased. No large-prefix/compactness qualification was performed. The
source-complete adapter review before slice 2 must retain this limitation rather than treating the preview's
record-selection coverage as a scale or scientific-completeness claim. No permanent preview wire reader is frozen.

### Final projection repair

A signed fixture admitted a valid REJECT and then a nonblocking CHALLENGE targeting that record. The original
preview carried the REJECT but omitted the CHALLENGE's ID and asserter. The before reproduction is
[record-challenge-before.log](codex-7b0-slice1-evidence/record-challenge-before.log). The final projection follows
related state-record references transitively from the selected sources/carried judgments, includes recorded
withdrawal/adjudication/continuation facts, and reads risk-override subject scope from its existing typed
`continuation.subjects` member. It does not include unrelated challenges merely by kind. This is a local
faithfulness repair, not a classifier, new authority or new gate condition.

## Carried-note dispositions

| Note | Disposition / exact boundary |
|---|---|
| N4 | **Preserved and reconciled at the existing gate-existence owner.** S-34 C73 A explicitly checks actual gate/target/core references; Manual §5.10 binds the gate to its exact subject triple. The existing validator's requirement that this triple existed in a historical admitted state/known frame remains part of “the gate exists.” A never-existing triple refuses REF_TARGET; a once-real old triple remains valid. The draft's ACCEPT-only/additional-reference language is read as prohibiting **new** reconstruction/current-revision/frame/run/basis/receipt requirements on REJECT, not deleting this inherited existence condition. No owner document was rewritten and no new REJECT predicate was added. This interpretation is explicit for cross-family review. |
| N5 | Explicit ACCEPT predicate added at `Legality._frame_codes`; D1 and D2 real-frame REJECT controls plus direct rule contrasts prevent the never-lost early return from masking it. |
| N6 | `/4` Support absent designation becomes empty, Workflow names the missing-holder wait, renderer displays it. Seeded historical passing diagnostics test the real eligibility reader; separate `/1`, `/2`, `/3` fixture genesis controls preserve old behavior. These seeded records are not positive Admission receipts. Removed-holder REJECT existence/veto persists. |
| N7 | Measured existing refused-target scan, without an invented performance threshold or speculative cache: two historical positions, two State constructions, about 0.6–0.7 ms in the retained small-fixture runs. The implementation still scans historical positions and relevant frames; no large-prefix throughput/latency claim. Current-only scan mutant is killed by the historical native-frame control. |
| N1r | Cross-field qualifying-list check resides where Admission knows the system, `/4` QUALIFIED ACCEPT only. REJECT missing/empty list and `/1`–`/3` controls retained. Unknown/co-submitted qualifying-ID validation remains slice 2 because no ACCEPT reaches it now. |
| N2r | Distinct pre-source preview marker, with a killed premature-/1 marker mutant. Both ACCEPT qualifications stop regardless of supplied format, even fabricated complete missing-record coverage. No ACCEPT can cite a preview as a successful new gate core. |

## Owned test rows and expected values

Oracles are SD-255/258/259 and S-34; Manual §§3.5/4.3/5.10/8.3/10.2/16.6/21.4/22.4; catalogue gate/basis rows;
the accepted register §4.3 / SD-35; and 7b0 Repair 1's R1-R5 and G matrix. Expected modes, outcomes and codes
are hand-authored from those owners, not copied from product output. The two new test modules are
`test_gate_producer_slice1.py` and `test_gate_producer_slice1_trajectories.py`; existing `test_b12_gate_salvage.py`
provides the shared-validator historical, missing-core, digest, invalid-gate, holder and old-system controls.

| Cell / slice-1 boundary | Evidence and expected result |
|---|---|
| G02 REJECT | Missing gate / never-existing triple -> REF_TARGET; missing/digest-mismatched core -> REF_OBJECT; present opaque/historical core retained. Real old admitted and native-frame targets remain valid despite movement/conflict. Full foreign-ledger/head/reconstruction ACCEPT checks deferred. |
| G03 | Bad signature admits no gate; nonhuman request cannot manufacture the holder decision; trusted non-holder and absent/empty designation refuse AUTH_ACTOR; an ordinary designated human succeeds without an independence attestation. No separate known-content-authorship producer claim is made. |
| G04 syntax | INADEQUATE ACCEPT -> SCHEMA_RECORD. Source-class/evidence-state exclusion positives/contrasts remain stopped for slice 2, not vacuously passed. |
| G05 reachable control / N1r | `/4` Q missing/empty list -> per-record SCHEMA_RECORD; same REJECT fields add no refusal; existing schemas remain readable. Unknown/co-submitted qualifying sources and P/inspector positives remain deferred. |
| G06 reachable control | Hand-built REJECT with empty minimum / stale declared content survives. Producer-minimum construction preserves two supports, two standing counting results and identity-only history; this helper discriminant is labelled construction evidence, not positive Admission. |
| G07 / N5 | D1 and D2 prospective native-frame REJECTs need no counting assessment. Direct `_frame_codes` contrasts separately show REJECT exempt and ACCEPT requiring the standing assessment. Other ACCEPT assessment/run controls are stopped, not qualified here. |
| G09 negative / reader control | Trusted peer and different-real-triple supersession -> AUTH_SUPERSEDES; author reassessment of the same gate/triple with a newly retained core succeeds. A removed holder's already-admitted REJECT still stands and yields REFUSED. Policy lifecycle extensions and seeded passing eligibility tests are explicitly reader fixtures, not lifecycle/positive gate Admission. |
| G11 adverse | Existing real retained fenced integration/obligation linkage discriminates NOT_SETTLED on the linked counterfactual; the signed linked REJECT remains admitted. Passing settlement cells await slice 2. |
| G12 preview | Deterministic named prefix/frame; required rows, carried judgments, record-targeted challenge chain, disclosures with exact source/asserter/slot and retained artifact content; typed slot/NONE/unknown diagnostics; instruction-like artifact remains data; missing source UNIMPLEMENTED; oversize/depth refused without truncation. Complete labels cover only declared finite recorded selections. |
| G13 REJECT | Real root prepare/show/sign/admit through explicit fixture F1 opt-out; default production composition refuses. Same bytes retained, duplicate appends nothing, core tamper invalidates authentication, quorum interruption reports no admission until restart completes distribution, native-frame showing binds exact triple/run. Records-only admission has no candidate/publication effect. |
| G14 REJECT | Cold and derivation-checkpoint replay use the ledger repository after the product checkout is made unavailable, preserving admitted veto and exact core bytes. Renderer change during resubmission cannot reinterpret signed bytes. No new permanent preview reader or transient journal is needed. |
| G15 | Production default and explicit fixture with F1 refuse before validation, queue or append. Frozen set excludes GATE_DECISION for both outcomes; widened-F1 mutant is killed. No production lifecycle/candidate/publisher opt-in was introduced; inherited entrypoint regression runs in the full suite. |
| G17 | Ordinary valid REJECT gets request ACCEPT; invalid sibling rejects the request while valid REJECT and unrelated never-lost finding survive. Stale basis, standing objection, missing native assessment, settlement wait and opaque core do not become extra refusal grounds. Undeclare/redeclare reader control preserves record and veto. The real co-submitted-frame contrast independently kills the isolated final-salvage bypass mutant. |
| G18 | Both `/4` qualifications stay stopped for preview, fabricated `/1`, and unknown formats; `/1`–`/3` keep their historical request stop/adverse behavior. Gate recognition alone cannot open ACCEPT. |
| G01/G08/G10/G16 positive and other deferred halves | **UNEXECUTED / slice 2 or 3**, not covered by helper/seeded-history tests: Q=P/OPEN; U=T/DISCHARGED; exact minimum enforcement/reconstruction at named head; source exclusions; new-run versus old-run eligibility; post-render append semantics; actual consumer/integration and replay cells, including L9d T9, 7a N4, 7b-i T16/T21 and ii–iv/PG12-Q. |

**Changed inherited expected values and fixture transport (owners explicit):**

- `test_b12_gate_salvage.Rejects4.test_valid_holder_reject_is_salvaged_and_core_survives_replay`: request
  REJECT (old producer stop) becomes request ACCEPT for a valid ordinary `/4` REJECT. Owner: G13/G17,
  SD-258/259. The record remains REJECT; the gate remains REFUSED.
- `test_phase_g_7a_derived.Changed.test_old_run_gate_decision_is_ineligible_in_cutover_run` (also inherited by
  D1Changed): the unsupported ACCEPT remains request REJECT, now with per-record SCHEMA_UNSUPPORTED and no
  request-wide reason. Owner: slice-1 system-known step-1 ACCEPT stop / G18. The diagnostic subsequently
  inserts a historical record only to test run eligibility; it does not claim positive Admission.
- `test_phase_g_7bi_consumers`: companion T16/T21 negatives and the three still-expected-failing positive
  probes assert that same per-record stop. Owner: G18 plus SD-257's still-deferred positive producer cells.
  Its core fixture now stores the same structured `gate_preview` object as the real prepare producer, rather
  than wrapping a rendered section (JSON plus commentary) as an untyped string. Public actor identities
  therefore retain their identity grammar for the **unchanged** secret detector. No detector exemption, core
  truncation, source classifier or positive producer was introduced. Three positive tests remain expected failures.

The other four initially failing modules' expected values were not changed. New gate-only reads were scoped to
applicable GATE_DECISION records; incomplete probes are rejected before accessing their absent gate state.
L8e's older-system R151 expectation and old brief/derivation tests retain their own bounded claims.

## Executed checks and mutation qualification

- Final full SSDS harness: **files: 226, failed: 0**, launched with SSDS_JOBS=3; per-sample load and active-module records are retained below; see [full-ssds.log](codex-7b0-slice1-evidence/full-ssds.log).
  It reports module outcomes, not an invented executed-test count. An earlier two-worker full run was interrupted
  after the signed counterexample made its snapshot obsolete; it is explicitly NOT qualification evidence
  (`interrupted-full-run.json`, `full-ssds-interrupted.log`). The first complete run reported 226 modules / six
  failing modules (`full-ssds-first-complete.log`). Detailed reproduction, scoped Admission repair and inherited
  fixture/oracle reconciliation are retained in `full-failures/`, `full-repair/`, `full-regression-repair.json`,
  and `consumer-repair-final.log`. No failed result was overwritten as a pass. A fresh complete run was required
  after this actual code change; the final full tally above binds the 16-file assembled candidate.
- Focused assembled mechanisms and architecture fitness: 95 tests passed before the final record-state repair;
  the final prepare-boundary/frame rerun passed 8 tests and the repaired-state/salvage/fitness rerun passed 5 tests,
  with their own logs. These sets overlap the full suite and each other. Full regression
  binds the final assembled candidate. Before the first complete run reached their modules, two test-only
  refinements strengthened replay (product checkout unavailable; real ledger repository) and supersession
  (changed cores versus a different real subject triple). Product bytes stayed fixed during those refinements.
  All 16 candidate files then remained fixed throughout the fresh final full run. Before/after hashes and
  timing are in `replay-test-refinement.json` and `supersession-test-refinement.json`.
  Do not sum overlapping focused/installed/full runs as independent cases.
- Protocol regression: **435 tests, OK, 3 skipped**. The skips are conditional remote public-bootstrap checks for
  Protocol 6.2, 6.3 and 6.4. They were not executed or relabelled passes; this orchestrator-only change edits none of
  their frozen resources/release owners. Offline work does not claim a fresh remote bootstrap realization.
- Core: **395 tests / 13 modules, OK, -j 1**. Installed wheel/sdist owner refreshed after final product edits,
  **32 tests, OK** (`installed-post-regression.log`, after the Admission repair), with PIP_NO_INDEX=1, PIP_DISABLE_PIP_VERSION_CHECK=1 and local wheels
  `/tmp/codex-7bi-offline-wheels`; no download or network command was issued.
- Snapshot check: current Protocol 7.2 matches canonical source; 5.16/6.0/6.1/6.2/6.3/6.4/6.5/6.6/7.1 frozen
  snapshots immutable/coherent. Release-state validator: coherent. Accepted PEM schema validation: no errors.
- Whitespace: the final **committed base-to-HEAD** `git diff --check` passed. Packet QA found one redundant
  EOF newline in the new trajectory test, missed by the earlier unstaged diff check while the file was untracked.
  A separate formatting-only commit removed it; before/after hashes and identical Python AST are recorded in
  `whitespace-equivalence.json`. No product bytes or test behavior changed; the complete and mutation runs bind
  the executed snapshot listed above, with this explicit AST-neutral delivery delta. Final commit/bundle checks are retained. No protocol source, generated
  dist/profile or snapshot file changed, so source-to-dist regeneration was not activated by this build.
- Main mutation campaign: 27 distinct deliberately wrong source variants plus a no-op: **26 killed, 1 survived,
  control passed** initially; the final real co-submitted-frame discriminator killed the surviving mutation
  (`final-mutants/salvage-validator-bypass-retarget.log`). Prepare-boundary extension: six distinct mutants plus a no-op: **six killed, control passed**.
  Every copy inherited `os.environ`; source replacements and before/after hashes, exact selected tests, copies,
  outcomes and logs are in `mutants/manifest.json` and `prepare-mutants/manifest.json`. Syntax/import failure was
  not used as a semantic kill. Wrong runtime exception from a deliberately removed input guard is discriminating
  failure of the prepare contract. The final record-state omission mutant was also killed with a passing no-op.
  After the final full suite completed, all 27 main variants (including all seven touching the repaired projection)
  were reapplied to the final bytes: **27 killed, no-op passed** (`post-regression-mutants/manifest.json`).
  The old-system/ACCEPT-stop replacement strings were rebound to the repaired guard's equivalent location; the
  existing final-salvage mutant uses its discriminating co-submitted-frame trajectory. These are repeated variants,
  not new designs. The six prepare-boundary variants were also rerun with a passing control
  (`post-regression-prepare-mutants/manifest.json`), and the state-closure omission plus the already-counted
  final-salvage mutation were rerun with a passing control (`post-regression-state-mutants/manifest.json`): all killed.
  Thus all 34 distinct wrong behaviors have final-assembly mutation evidence, without overwriting earlier campaigns.
  Across these campaigns there are **34 distinct deliberately broken variants, all killed by their final
  discriminating tests**, plus no-op controls; retargeting the existing salvage mutant is not counted as a new variant.
- New refusal/notes mutants cover missing shape, gate existence, holder/core checks, ordinary/final salvage call
  sites, qualifying list, pre-source marker, triple identity, ACCEPT-only revision-first, missing-holder default/wait,
  historical scanning, fabricated coverage, omitted adverse/disclosure rows, weakened minimum modes/counting,
  F1, reconstruction imposed on REJECT, transport retention, producer minimum, depth/size, old-system activation,
  and both ACCEPT stops. Full deferred slice-2 mutations remain unexecuted (one-of-many positive Admission,
  co-submission/bootstrap, P cap/inspector, all consumer trajectories, held-head equality and source exclusions).

Load was read before heavy runs; at most three test jobs ran, Core used one worker, and mutants never ran
beside a full suite. The first complete (failed) run started with three; at load 16.47 its verified launcher was
reduced to one while existing modules drained. A later below-threshold increase was requested but SIGUSR1 was
blocked/pending, so that run remained serial (`full-resource-mode.json`, `full-resource-transitions.jsonl`,
`full-progress.jsonl`). The final complete run unblocked the resource-control signals in its own child before
invoking the exact handoff harness. Its controller monitors only its own verified descendants and requests
one launcher job above load 16, at most three otherwise; every sample/transition and actual active-module list
is retained in `full-second-resource.jsonl`. No outside process or system setting was changed. These are
observed scheduling controls, not a claim that shared external load stayed fixed. Intermediate development failures are retained, including the null-target projection
bug, forbidden Interface import (removed rather than granted a new fitness exception), incorrect fixture branch/
content-reference/withholding oracles, and the late record-targeted-challenge omission. They are not final passes.

## Historical applicability and remaining hand-back

PEM is active through the named memory-bound gate-lift plan. At intake, project-designated integrated `main` independently
resolved to `af02a1ac6236e51e99fec3b981f88c0fa3317699`; accepted PEM blob
`e389eea6f0820760d7fe8e0b9ea1d7e4b923b621` was extracted read-only and freshly schema-validated. All five canonical
family metadata records were searched (not just the hot summary); coverage is UNINITIALIZED for this project.
The candidate's inherited `1561797125622f355f84eb27319f87e8fa4227d9` is not an explicit validated overlay on
that accepted base and was not composed. No memory text was promoted to authority or mutated.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-qualification lesson not independently requalified; Manual 31 independently requires real-owner evidence.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol profile/frozen-resource replacement; local integrity checks nevertheless retained.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No canonical protocol router/package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No fallback/recovery publication.
```

The prior proposal/check, repaired 7b0 draft, batch-12 decisions, existing B12 repair and actual owner code were the
bounded historical fallback; no absence-of-history claim. Generic local Codex memory oriented intake only; all
current branch/owner/receipt facts used here were rebound. Closeout learning assessment: this is an unaccepted
bounded implementation, no demonstrated post-acceptance recurrence/new accepted family; task forbids PEM edits.
The integrator still owns plan/register/exit reconciliation. No plan was closed, archived or marked accepted.

The hand-back preserves all deferred positive producer/consumer cells and the separate source/schema/adapters/
code-binding dependency, bounded mutation/fixture claim limits, future real-ledger/F1 exposure decision,
SC-7BI-S23-PLAN-WRITE-1 / PLAN scope and revision-11 REREVIEW carry through their existing owners. No receipt is
relabelled from Q-cap to discharge or from gate-free cutover integration to a working gate producer.

## Three required answers

1. **Material findings:** no scientific findings. Engineering findings are the carried source/producer boundaries,
   explicit N4 interpretation, still-linear scan cost, preview object-expansion/scale limits, the closed salvage-call mutation gap, and the repaired
   omission of a challenge targeting a carried record. The projection repair is supported by a signed fixture
   counterexample, not a prose-only thought experiment. No other agent/tool findings are omitted.
2. **Realized results / null envelope:** this work prepared **engineering gate/build evidence** and ran synthetic
   signed scratch-ledger tests; it produced no scientific realization or scientific human-gate acceptance.
   Examined: bound owner passages/code, `/4` REJECT ordinary/salvage and caller boundaries, preview/basis/retention,
   authentication, F1, selected frames/fence/quorum/replay, local protocol/Core/package/fitness checks and mutants.
   Materially unexamined: real ledgers, network services/native scientific evidence homes, scientific adequacy of
   future showings, production scale/large-prefix latency, batch-13 source semantics/build, any actual ACCEPT and
   its source/minimum/reconstruction/run/currency path, and the deferred consumers/integration cells. Materiality:
   an omission could authorize support, suppress a valid veto, misstate a showing or falsely close a required cell.
3. **Variants:** one implementation lineage, with at least five runtime-tested working states and subsequent local
   fixes after seeing failures; exact total intermediate snapshot count is not reconstructible and is not asserted.
   Selection was conformity to the fixed owners and discriminating expected values, not a measured scientific
   score. Three main mutation campaigns repeated the same 27 unique wrong behaviors (not 81 independent designs);
   prepare extension repeated six definitions, with control/guard test refinement. The final main campaign ran
   against final bytes after the full suite, with equivalent replacement locations rebound after the guard repair.
   The final salvage retarget reuses one existing mutation and is not a 35th variant. The late projection repair adds
   its own deliberate broken variant. Synthetic fixture data only, tests reused during repair, no held-out scientific
   data or model/parameter selection. Baseline resumed work and earlier authors' global search history are unknown;
   these local counts are not the whole project's search. Full logs/definitions preserve that lineage.

Retention/projection changes are exactly the partial showing and canonical signed-core path described above,
bound to Manual §16.6/§16.8 and the task's R2/R3 scope. Reader: holder/reviewer asking what was shown, what was
relied on, who asserted it, why the gate is refused, and what remains unknown. No extra dashboard, scientific
retention obligation, classification default or product-scope acceptance is proposed.
