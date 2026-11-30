<!-- Record, verbatim apart from stripped trailing whitespace: Codex Sol slice 2a build report, blocked (codex/7b0-slice2a-build 29e424c0); source scratch-l9-2026-11-20/7b0-slice2/CODEX-7B0-SLICE2A-BUILD.md. -->

# Phase G 7b-0 slice 2a — BLOCKED partial D4 candidate

**Disposition: incomplete; do not integrate as qualified slice 2a or proceed to 2b.**
This is the implementer's blocked handoff, not independent Review, acceptance, G3,
runtime qualification, publication or production authorization.

Evidence filenames below resolve under `codex-7b0-s2a-evidence/` beside this
report; original working evidence remains in `/tmp/codex-7b0-s2a-evidence/`.
Implementation paths resolve in the bound clone and bundle, not the unchanged
main-repository checkout.

## Blockers and material findings

1. **Required prebuild register freeze unresolved.** The bound detailing §6 explicitly
   says the four proposed codes `REF_GATE_SHOWING`, `OBLIGATION_GATE_EVIDENCE`,
   `OBLIGATION_GATE_MISSING_RECORDS`, and `OBLIGATION_GATE_COVERAGE` need a Stage S
   case and reviewed register disposition, and that if revision 14 only imports
   S-38 the register owner must supply a reviewed supplement before build.
   Bound revision 14 imports S-38's four semantic rows but the named register,
   canonical Stage S (`GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`, blob
   `6ff241e4c8aeb2b1ef5a15d211579c970db01609`), batch-13 and stakeholder owners
   contain no exact-code supplement.
   See `register-freeze-audit.txt` and detailing lines 524–530. This is a bounded
   owner search, not proof that no acceptance exists elsewhere. Register §5.6
   requires model case → row disposition/Review → implementation. I missed this
   prerequisite before implementing the foundation and stopped upon finding it.
   No proposed code was installed. The required owner documents are outside this
   task's write scope; the independent SD-280 run is not presumed to supply these
   separate bindings. Resume requires the actual reviewed owner receipt and a
   fresh applicability binding, not an implementer waiver.
2. **Unreconciled legacy grammar difference in the WIP candidate.** A FINDING
   with boolean `schema: true` passes baseline `record_violations` through
   Python's bool/int equality; this candidate rejects it. Integer 1 passes both.
   `legacy-discriminator-comparison-clean.log` is the clean, direct comparator;
   no real-ledger occurrence or prevalence was examined. Whether this difference
   is admissible under the frozen historical-reader contract is unresolved; it
   is not covered by the new-schema fixture pass. No semantic repair was made
   after the stop.
3. **Required source/core work and coverage are missing.** Only foundation work was
   built; even stage 2a.1 lacks listed subcells. Stages 2a.2 and 2a.3 were not built.
   Their required checks remain unexecuted and block qualification.
4. **New architecture fitness violations.** The 35-test fitness module fails its
   real-repository check with eight new F11/F2 violations: Admission imports ledger
   internals and derivation internals; conformance/History import ledger internals;
   missing_records imports ledger internals/private `_unique_typed` and Core. The
   exact eight paths/lines are in `fitness-final.log`. The same real-repository
   check passes at the starting commit (`baseline-fitness-real-repository.log`).
   These are candidate defects, not inherited failures or permission for new edges.
   No import-graph repair or new public-interface design was attempted after the stop.
5. **Assembled checks are not all green.** Protocol and Core each have inherited,
   baseline-reproduced failures; exact tallies and paths appear below. They remain
   failed checks, not waivers. The full traversal recorded 6 failed modules; the five confirmed stale-expectation cases pass after test-only alignment. Eight import violations remain. Whole failed modules were not rerun after that alignment.

**SERIOUS CHALLENGE:** none established against accepted A14/Manual authority.
The missing prebuild disposition, child compatibility difference and unbuilt work
are blockers; they do not establish that the accepted parent is false or unrealizable.
No design around the missing authority was attempted.

## Custody and authority

- Implementer: GPT-family Codex runtime. The requested `gpt-6.1-sol` suffix could
  not be verified or selected through this runtime; that limitation was disclosed.
  No subagents or cross-family reviewer were used. This report is an author report.
- Governing protocol: SSDP 7.2.1, not a successor inferred from current-looking files.
- Clone `/tmp/codex-7b0-s2a`, branch `codex/7b0-slice2a-build`, starting commit
  `9dbe0e2fb50813c3c9fa6647cc143da8aa333a6c` from local `claude/round-224`.
- Semantic/test candidate: `bb22d3a64b8ede1c7e4dc68afa93a5fe8d236ed0`, tree
  `d1d3eb0aea188db99fab5fb2f630b34df1a33c68`. Final delivery head `29e424c0c6622be45cee8e7b494cf5a25b2f3991`, tree
  `b1c61125542ccd8af8cdb759c616ca8cd8419753`, adds only test expectation/negative-control
  maintenance and EOF cleanup; production bytes are identical to `bb22d3a6`.
- Commit `22772fc3b908e86fb84a620a0acf6a9c86b5b5da`: N1/N2 prerequisite controls.
  Commit `bb22d3a64b8ede1c7e4dc68afa93a5fe8d236ed0`: WIP schema-2 foundation.
  Bundle replaced immediately after each commit and verified; prerequisite is the
  exact starting commit above. Final bundle `codex-7b0-s2a.bundle` SHA-256:
  `7a3b91c0c6ce4ab51422377e5b1402b2f8b32e6fa84fbfcaf9978b780372058e`.
  Third commit `29e424c0` aligns the test fixtures and retains the blocked/WIP disposition.
- Main handoff SHA-256 `cfe1b134d0bb5e9d8f85e180bfbb735d8e2a4bb63e3383c274d4bd03d5e2747c`;
  pending-notes SHA-256 `a884b695c0ef2ce9dac309ac5ce7a7cb8f6ab9711085bba2d6458bff3e0b221d`.
- Detailing blob `a35690a1085bb33c9e09f9a072d52e7e8fd502ff`, rechecked at
  `2730ef6c`; register blob `806e538e15eb2761d98d89eaed7c1662a6a94e5a`, revision 14
  accepted by SD-279. Authority read: Manual/catalogue §§13.5,13.6,5.10,16.6,
  A14 as applied, SD-255,257–262,265–267,272,277,280 and slice-1 evidence.
  Models supplied design evidence only; no model execution/output became an oracle.
- No network attempts, push or real ledger. Local signed fixture repositories only.
  No Manual, catalogue, workplan, plan, draft, Stage S, model, PEM, release-state,
  source protocol, generated distribution or Core-resource edits. Main-repository
  writes stayed inside the authorized untracked task scratch folder.

## What the partial candidate contains

| Owner | Change and bounded purpose |
|---|---|
| `ledger/evolution.py`, `ledger/schema.py`, `ledger/read.py` | Closed schema-1→2 READ declaration, per-position selector, migration validation on fixture `/4`, reader-version and activation checks, mixed old-record REISSUE reading. Genesis remains 1; historical bytes/replay receipts remain in signed controls. Typed inventory/Gap/Resolution/coverage grammar separates unanswered alternatives from malformed values. |
| `admission/engine.py` | Select entry schema at the held prefix, including refusal, absorption, fence and lifecycle producers; reject version mismatch before retention; opt-in fixture migration; use real retained REISSUE identities and position/kind restrictions. No gate ACCEPT enablement. |
| Dispatcher realization/check/consult producers; derivation offers/extension | Select active schema before hashing/signing REALIZATION, AVAILABILITY, CHECK_EXECUTION, EXTERNAL_CONSULTATION and INTAKE_OFFER; trial integration follows the same selector. |
| `derivation/history.py` | In-force schema in checkpoint keys; derivation identity bumped `ssds-derivation/19` → `/20` because schema/conformance derivation changed. This does not qualify A12 core/replay semantics. |
| `derivation/conformance.py`, `briefing.py`, interface Renderer | Every new schema-2 result owes the typed slot, regardless of role/outcome/scientific flag. Unanswered is readable but INCOMPLETE. Passing co-submitted decisions fail result-only conformance; adverse/report retention controls remain. No retrospective duty synthesized into old schema-1 results. |
| Schema-2 item revalidation in `conformance.py` | Preserve the original issued contract through the existing resolver rather than substitute the generic system contract. The failing discriminator showed empty write scope instead of the original scope; the repair is schema-2-scoped and tested through actual REVALIDATE issuance. |
| `admission/checks.py`, `derivation/missing_records.py` | Retain typed content refs; validate earlier record/task/obligation/root references and target compatibility. Helper reads exactly typed question content and joins actual attention/ANSWER objects. It does **not** implement source closure, witness coverage or disposition authority/effects. |
| Four new `test_gate_source_*` files | Signed real-owner controls described below; bounded external sandbox dependencies are doubled below producers, while Admission, contracts, retention, Workflow, conformance and replay remain real. |

D4 choices: one ledger-owned schema selector shared by producers avoids independent
version guesses; the READ declaration is generated from the closed kind fields and
compared exactly, rather than treating free-form migration prose as executable.
The REISSUE exception reads retained real history, not a helper-seeded list.
Typed reference validation and question decoding are separate from clearance
eligibility; no mere parser join is reported as human authorization. The revalidation
repair reuses the existing original-contract resolver. The new cross-component
imports violate existing fitness rules and remain an explicit unfinished defect;
no new edge is requested or accepted. No new authority route, ledger, policy
evaluator or authoritative cache was introduced.
Impact/documentation closure for the unfinished build is incomplete (including
the ledger schema module's version-1-only introductory docstring); no readiness
claim rests on documentation polish.

## Carried controls and case coverage

| Cell | Executed evidence and remaining limit |
|---|---|
| N1 | Signed rejected records-only adoption with actual out-of-scope delta, non-null change and `one=None`; passive tracing proves the no-check salvage reaches the final guard. Invalid nonholder/undeclared REJECTs dropped, unrelated report survives, valid holder veto retained. Removing only final guard is detected. |
| N2 | Actual Workflow readiness and Renderer contrasts `/1`–`/3` against absent/empty-holder `/4`. Frozen variants add no holder wait; activated `/4` waits. Guard-removal mutant detected. |
| R2N1 | A real retained refusal after migration cannot borrow the old-schema exception; SCHEMA_UNSUPPORTED before retention. Separate mutation of the refusal-position rule detected. |
| R2N2 | TASK_RESULT cannot borrow a genuinely listed refused identity; direct `never_lost` AND `kind != TASK_RESULT` rule, separate discriminator/mutant. `_reissue_obligations` is not treated as a kind guard. |
| A01 partial | Signed migration, declarations, version boundary, historical prefix bytes, idempotent old receipt, supported-schema-set-1 reader stop, checkpoint schema, all listed production schema producers, actual retired-key REISSUE report/challenge/adverse review and failing assessment, retained attestation/fresh fallback, changed schema/content/binding/provenance auth negatives. Missing: execution of the original pre-change reader against the new ledger (the stop control uses the current reader with READABLE_SCHEMAS constrained to 1), full pre-signed never-admitted in-flight/rebrief trajectory, explicit wrong-ledger migration, ordinary schema-1 REALIZATION contrast, duplicate REISSUE citation, wrong-target/unauthenticated attestation and all detailed retrospective controls. Test names containing A01 do not close the full row. |
| A02 partial | Slot absent/null/untyped empty/general NONE/ref versus typed values; malformed PEM_UNAVAILABLE; signed implementer four outcomes/investigator three; reviewer PASS refusal with adverse/report retention; principal BLOCKED records-only; actual item REVALIDATE BLOCKED absent/typed and original contract scope. Missing complete principal/decision and revalidation family and full cross-product of roles/outcomes/contracts/slot alternatives; old-schema retrospective conformance requires its explicit complete receipt. |
| A03 partial | Actual typed question object, derived attention and earlier signed ANSWER retained/parsed; typed earlier references, invalid root/cross-root/target, co-submitted source refusal and unrelated survivor controls. This is transport/join evidence only. Full missing/duplicate/swapped/format/currentness/no-relief negatives and cold object-only complete trajectory are unfinished. |
| A04–A09 | Unbuilt/unexecuted: finite P(H,T), witnessed examined population, actual independently issued review relief, human authorization/effects, conflict/replacement/carry graphs and independent class/evidence/coverage exclusions. No source-completeness or owner/review-clearance pass. |
| A10–A12; G12/G14 slice-2 negatives | Unbuilt/unexecuted: full `ssds-gate-core/1` adapters, qualification receipt, named-head reconstruction/minimum, material projection comparison, complete cold/checkpoint core history and bounded size/cost experiments. The schema/checkpoint controls above do not substitute for these. |

Stage 2a.1 is not qualified; dependent 2a.2/2a.3 never started. A07's distinct
stakeholder subcell remains waiting on accepted SD-280 Stage S/register binding;
`missing_record_stakeholders` was not added to Policy.parse. Its owner/review legs
are also unbuilt because of this stop, not falsely counted as completed.

Both Q and U ACCEPT routes remain stopped, with no temporary Q-only opening and
no production/default path. Slice 2b G01–G18 positives remain unexecuted. Every
one of detailing §8's eleven gate methods (bi:3, bii:2, biii:2, iv-r:2, iv-f:2),
its four additional 7a/L9d subcells and the Phase-F/group-3 positive Admission row
remain disclosed; this build closes none. Slice-3 consumer/replay hand-back,
PG12-Q/L9g claims, historical blocked-cell accounting and stakeholder acceptance
remain with their named owners.

## Tests, mutations and evidence limits

Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python` (3.13.13), `-B`,
SSDS cwd `orchestrator/`, `PYTHONPATH=src`; no repository TMPDIR. Load checked
before heavy runs; focused/mutation work used at most three test jobs and one
above load 16. The prescribed full-suite script started with SSDS_JOBS=1. Two documented
SIGUSR1 requests at load 2.80 did not yield parallel dispatch at the observed
readouts. To avoid extending serial execution unnecessarily, I paused only the
dispatcher, let its current test finish, then closed dispatch. Its 105 completed
module results are preserved in `full-ssds-batch1.log`. The remaining 150 modules
continued through `resume_full_jobs.py`, with the same interpreter, cwd, -B unittest
command and discarded child output; no test source or expected result changed.
Its ceiling is three below load 16 and one new dispatch above it; in-flight
modules finish normally. Each module is selected once across the two batches,
with a final exact-set/duplicate audit. This is a disclosed launcher deviation
from one uninterrupted invocation of the prescribed script, not a second full
pass. `full-dispatch-handoff.json` proves the current child was finished before
closing dispatch; `full-batch2-events.jsonl` records each continuation start/end.
The original adjustment/monitor evidence is also retained. No mutants ran beside
the full suite. Network-live tests were not enabled.

| Check | Receipt |
|---|---|
| N1/N2 no-op | 6 tests OK; `noop.log` (and `/tmp/codex-7b0-s2a-controls.log`). |
| Foundation final no-op | 27 tests OK in 123.481s; `stage1-mutants/noop.log`, candidate Python hash manifest exactly matched `bb22d3a6`. |
| Full SSDS module traversal | 255 modules: 249 OK, 6 FAIL at `bb22d3a6`; two dispatch batches (105 + 150), no missing/duplicate modules. `full-ssds.log`, batch logs, `full-coverage-audit.json`. All four new gate-source modules pass. Original failures retained; see focused corrections below. |
| Protocol regression | 435 tests, 2 errors, 3 skipped; `protocol.log`. Both errors are malformed G2-workplan YAML in consolidation tests; unchanged base targeted module reproduces 2 errors among 5 tests (`baseline-protocol-consolidation.log`). Public network tests explicitly disabled by unsetting CI/SSDP_VALIDATE_PUBLIC_FALLBACK. |
| Core, one worker, offline | 395 tests/13 modules; one failure in containment. Installed wheel/sdist 32 tests and frozen-profile modules pass. `core-offline.log`; baseline targeted containment cell reproduces the same failure (qualification/ssds80/CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/test_review_c1.py imports ssds outside containment), `baseline-core-containment.log`. No out-of-scope file was repaired or hidden. |
| Offline dependency provenance | `PIP_NO_INDEX=1`, `PIP_DISABLE_PIP_VERSION_CHECK=1`, local `PIP_FIND_LINKS`; 60 cached wheels restored by basename from existing task archive, no fetch. `offline-wheels.json` binds archive/wheel SHA-256 hashes. |
| Architecture fitness | 35 tests, 1 failure with 8 candidate import violations (F11/F2); `fitness-final.log`. Baseline real-repository check passes (1 test); `baseline-fitness-real-repository.log`. |
| Frozen/current snapshot | `snapshot-check.log` passes: current 7.2 snapshot matches canonical source and frozen 5.16,6.0–6.6,7.1 resources coherent. |
| Accepted PEM schema | 5 families, 0 notices; `accepted-pem-validation.log`. |
| Whitespace/bundle/path audit | PASS after test maintenance: `diff-check-final.log`, `bundle-verify-final.log`, `final-audit.json`, `test-maintenance-proof.json`. Clone and main tracked trees clean; 25 changed files confined to allowed source/tests; no protected diffs. Production hashes still match the mutation snapshot; only 6 test files differ. |

Every existing expectation/input change is listed here; no expectedFailure was removed:

| Existing test owner/case | Before → after; independent warrant |
|---|---|
| `test_ledger.ChainVerification.test_an_unreadable_schema_version_is_not_corruption` (N8) | Unknown-version input 2 → 3; expected `(halt=None, unreadable=1, readable_through=0)` unchanged. Schema 2 now has a reader; unactivated use is an integrity error. Detailing §3.1/A01 owns this fixture migration. |
| `test_gate_lift_l7b.EquivalentSuccessors.test_the_checkpoint_resume` | Current checkpoint key `/19` → `/20`, required by the handoff's derivation-bump rule and detailing §9. Existing cold/resume and old-cache rejection assertions remain. |
| `test_phase_g_7biii_replay.Replay.test_t19_cold_and_warm_checkpoints_agree_across_cutover_rollback_and_import` | Current derivation identity `/19` → `/20`, same cache owner/rule. |
| `test_phase_g_7biv_replay.Replay.test_t18_cold_and_warm_agree_around_every_round_trip_event` | Current derivation identity `/19` → `/20`, same cache owner/rule. |
| `test_sd264_ordinary_deltas.StrictOnFour.test_version_bump_refuses_earlier_checkpoints` | Current identity `/19` → `/20`. The existing rejected-cache input `/15` is retained, with newly retired `/19` added as another rejection input through the real History constructor. This checks cache eviction, not A12's unbuilt signed-core semantics. |
| `test_gate_lift_l8g.F1.test_the_boundary_is_unchanged_and_the_opt_in_names_them` | Closed opt-in set gains `SCHEMA_MIGRATION`, required for the explicitly opted-in fixture transition (§3.1). Its Phase-F boundary-set assertions stay unchanged; this supplies no production permission. |

Full-pass failed modules were `test_fitness`, `test_gate_lift_l7b`,
`test_gate_lift_l8g`, `test_phase_g_7biii_replay`, `test_phase_g_7biv_replay`, and
`test_sd264_ordinary_deltas`. The runner discarded their child output as prescribed.
Focused raw captures then confirmed exactly the four old current-version literals
and old opt-in-set expectation in the selected cases; each failed before correction
and passes afterward (5 case methods; `failure-capture-selection.json`,
`failure-details/`, `corrected-cases/`). Selection targeted the literal-bearing
cases; other cases in those five modules were not rerun by this diagnostic.
The original six full-module failures remain recorded, and no all-modules-green
claim is made for the final head. Fitness remains a confirmed candidate defect.

Commit `29e424c0` contains only these test-only alignments, the explicit prior-cache
negative, and removal of one trailing blank EOF line. The EOF edit has identical
AST before/after. `final-audit.json` proves zero production delta from `bb22d3a6`;
`test-maintenance-proof.json` binds the whitespace edit. No second whole traversal
was run for this test-only delta. Mutant/no-op receipts remain bound to `bb22d3a6`;
final test maintenance is covered by the separate focused receipts, not silently
attributed to the earlier snapshot.

Mutation runners inherit `os.environ`, copy the orchestrator outside the checkout,
and include unmodified controls. The foundation runner separately compile-checks
its mutations before running tests; the prerequisite runner imports them through
the actual test execution without a separate compile precheck.
`prerequisite_mutants.py`/JSON: no-op 6 pass, N1-final-guard and N2-frozen-guard
produce assertion failures. `stage1_mutants.py`/`stage1-mutants/results.json`:
no-op 27 pass, 18 assertion-failing mutants, plus one ERROR diagnostic. Thus there
are **21 non-noop mutations: 20 assertion detections, one non-qualifying test-error
diagnostic; no observed survivor**. This is not an exhaustive mutation score or
coverage of the unbuilt refusals. The error is `schema-in-content-equality`: omitting
schema from content equality leaves the expected refused ID absent and the test
raises KeyError. No stronger clean-kill claim is made.

The foundation mutation names are R2N1-refusal-position, R2N2-kind-and-neverlost,
version-refusal-code, migration-open-declaration, typed-slot-shape, item-duty-escape,
narrative-satisfies-duty, revalidation-generic-contract, missing-record-reference,
missing-task-reference, missing-obligation-reference, replacement-target,
schema-in-content-equality, realization-schema, availability-schema, check-schema,
consultation-schema, collection-schema, integration-trial-schema. Literal edits,
selected tests, status and logs are retained in the runners/JSON; candidate source
hashes bound the copied no-op to the semantic candidate. No four unbuilt new-code
refusal mutations were executed; that required coverage remains missing.

Earlier logs retain failed fixture-development attempts and corrections. In
particular `stage1-affected.log` has 133 tests with one stale schema-2 unknown-version
failure, one nonexistent `test_history` module error, one skip; `stage1-assembled.log`
has 53 tests and an import error. Neither is a pass. Fixture/import mistakes were
corrected before the final no-op/full run; the generic-contract discriminator
failed before the code repair and passed afterward. The earlier legacy comparator's
float attempt failed canonical JSON construction and supplies no float evidence;
only the clean integer/boolean comparator is relied on. Earlier intermediate
snapshots were not all hash-bound, so those logs are development provenance, not
immutable final-candidate qualification.

No protocol source/generated package changes were made; protocol package
regeneration/parity was not triggered. Installed-product/Core and snapshot checks
were run as required, with the failures above retained. Full traversal receipts
are per-module and discard child output; loader inventory is explicitly
not an execution or skip-count receipt.

## PEM applicability

Resolved designated integrated publication line independently: accepted/base
`main` at `af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob
`e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`, schema valid. Candidate PEM blob
`1561797125622f355f84eb27319f87e8fa4227d9` is structurally schema-valid (5 families,
0 notices) but declares the SSDP protocol project and a 6.6 overlay over
`23e46543`, not this SSDS project/base. It was not composed or promoted. SD-144
(record lines 917–921) independently accepts `e389eea6` and publishes it on local
main at `af02a1ac`; the file's retained candidate-era wording does not override
that real publication decision. `pem-publication-audit.json` records both
metadata sets and canonical family IDs, and `candidate-pem-schema-validation.log`
records the separate schema-only check. Task-local HAS: DS-001 materially applicable only as external
evidence, with binding health REVIEW_REQUIRED, informs the real-owner/proxy boundary; PC-001, FF-001, SP-001,
SP-002 NOT_APPLICABLE to this bounded implementation (their source-project scope
is retained). Canonical metadata searched across all five families; SSDS-local
coverage remains UNINITIALIZED, which is not absence evidence. No memory edit.
Frozen-profile duties bind through this task/register, not a PEM capability claim.

## Three required answers

1. **Material findings:** missing reviewed code disposition; unreconciled legacy
   boolean-schema difference; schema-2 revalidation original-contract defect found
   and locally repaired; eight candidate import-fitness violations; inherited YAML/containment failures; incomplete source,
   core and test coverage. No empirical scientific finding or campaign result was
   generated. These findings can change integration/qualification, so they were
   surfaced instead of hidden behind green foundation tests.
2. **Realized results/gate evidence and null envelope:** retained code/tests and logs from signed synthetic
   fixture trajectories, refusal/admission/replay results, mutation outputs,
   baseline comparators and package/snapshot checks are developer gate-support
   evidence. Transient fixture repositories and installed artifacts were cleaned by
   their tests and are not claimed archived; the bundle preserves reproducible
   source/test inputs, not every generated key or exact ledger byte history.
   There is no scientific production RSR, real ledger or live campaign.
   The bounded inquiry covered the named detailing/register/Stage S/stakeholder
   owners, changed producer/reader/conformance paths, four new test modules,
   affected regression, mutations, full SSDS and offline protocol/Core checks.
   It did not search real user ledgers, scientific datasets, all external owner
   records, or execute the unbuilt source/core/gate cells. Consequently there is
   no global 'no findings', completeness, accepted-clearance, statistical reliability
   or production-null claim. Material uncertainty remains explicitly open.
3. **Variants and selection:** exactly 23 deliberately enumerated diagnostic
   configurations (21 mutation variants and 2 no-op controls) are retained in the
   two manifests; these counts are separate from iterative implementation edits.
   More than one implementation version was evaluated after seeing test results,
   including generic versus original-contract-preserving revalidation. Exact
   all-history configuration count is unknown because intermediate byte snapshots
   were not all retained; this is a disclosure gap, not 'one pre-specified variant'.
   Selection used authority-derived signed synthetic fixtures, failing assertions,
   exploratory diagnostics and regression results, then stopped for missing
   authority. The same tests were reused during development and support the
   reported selected candidate, so these are selection-set engineering results,
   not independent confirmatory or held-out scientific validation. No model output,
   scientific dataset, held-out data or numerical parameter search was used. Lineage:
   local base → prerequisite tests → iterative foundation/revalidation repair →
   frozen WIP candidate → test-only cache/opt-in alignment after the observed full failures;
   mutations are independent copies with literal edits and
   inherited environment, not independent agents or independent model-family evidence.

## Handoff to the real owners

First resolve the required four-code Stage S case/reviewed register supplement
and bind the actual receipt. Keep SD-280's distinct-stakeholder decision separate.
Reconcile the legacy-reader difference under the real frozen-version owner and
resolve the eight candidate import violations through existing component interfaces; repair
ordinary child defects within the existing authorized scope after the prebuild
freeze is resolved. Finish and independently qualify
all A01–A03 subcells before dependent source work, then A04–A09 and A10–A12/full-core
negatives. Bind exact assembled commit, derivation version, receipts, remaining
waits and affected checks. No branch integration, gate opening, push, production
use or stakeholder acceptance follows from this handoff.
