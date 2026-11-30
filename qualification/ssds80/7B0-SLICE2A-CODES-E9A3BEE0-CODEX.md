<!-- Record, verbatim apart from stripped trailing whitespace: Codex Sol slice 2a S-43 codes and 2a.3 report, e9a3bee0; source scratch-l9-2026-11-20/7b0-slice2/CODEX-7B0-SLICE2A-CODES.md. -->

# Slice 2a CODES build: S-43 diagnostics and source-complete core readers

## Disposition and remaining blockers

The bounded D4 implementation is committed and bundled for review. Both schema-2 `/4` gate ACCEPT routes remain stopped. This report does **not** declare 2a accepted, the combined producer qualified, G3 passed, or production exposure authorized. No new **SERIOUS CHALLENGE** to the accepted semantic contract was established.

The full final SSDS traversal reports **262/262 modules OK**, with exact-set audit and unchanged tracked-file hashes. Protocol regression still has **two inherited YAML errors**; Core still has **one inherited containment failure**, each reproduced at the untouched bundle base. These are unsuccessful checks, not waived passes. Positive Admission, support/discharge and consumer qualification remain with 2b/3; A07's distinct-stakeholder permission remains with its adoption-time policy owner.

Implementer: GPT-family Codex, engaged in the requested gpt-6.1-sol role. The runtime does not independently expose that exact suffix, so no independently verified model-version claim is made. No subagent or independent reviewer was used in this engagement. The separately commissioned Claude review is not claimed here.

## Custody and governing inputs

Work was confined to `/tmp/codex-7b0-s2a`, branch `codex/7b0-slice2a-build`, under **SSDP 7.2.1**. Existing commit `8869d26598236252b7f81de6b9fb74fbb1828a4a` and all predecessors were preserved. Two commits were added:

| Commit | Change |
|---|---|
| `9e4a3767494d6f0f224d5cba3d29404ee941c652` | S-43 finite vocabulary, source exclusion readers, source-complete `/1`, qualification receipt, adapters, retention and focused negatives; cache `/23`. |
| `e9a3bee0da5030211e4e29d31b0a8f86f3f0b437` | Carried-root screening and three material showing-drift trajectories; closes the earlier EOF whitespace warning. Runtime source is unchanged from the preceding commit. |

The final clone is clean. The bundle was recreated after each commit and verified. [codex-7b0-s2a.bundle](codex-7b0-s2a.bundle) contains the branch above bundle base `9dbe0e2fb50813c3c9fa6647cc143da8aa333a6c`; SHA-256 is `66ec99a1a472a0c508af6d30deb4da11173e0353e28862b313687bb8f09a81fd`. The previous bundle is preserved in the evidence packet.

SD-284, stakeholder record item 150, supplies the accepted S-43/G2 revision-16 binding checked at `31d8b801`, including R43-1–R43-8 and SD-281's `/4`-only narrowing. The local `claude/round-227` was read at `25bb992687d346800ec052ba11c9e629323c3678`. Exact blobs:

| Input | Git blob |
|---|---|
| Stage S batch 16 | `5ee92df83ebf1498cf857c317ef45bde5be08c8c` |
| G2 workplan, revision 16's two rows | `6d75066906b24a513cf564d7e1ba32bd374f81a6` |
| Catalogue, including §8.4/A17 index | `316b11bf94f1455de2850dc920ccce3c58e12e2a` |
| Stakeholder record, item 150 | `b058d16ed83f51ddcb33ef93e94ff15a9463c58f` |
| Bound slice-2 detailing, especially §§3.2, 4–7 | `a35690a1085bb33c9e09f9a072d52e7e8fd502ff` |

These inputs were resolved as task data and semantic evidence. The user/handoff supplied execution scope. The design model was neither executed nor imported as a production oracle. [bindings.json](codex-7b0-s2a-codes-evidence/bindings.json) and [final-custody.json](codex-7b0-s2a-codes-evidence/final-custody.json) retain exact identities and checks.

## Implementation and cell accounting

Paths below are relative to `orchestrator/src/ssds/` at final HEAD. New permanent cases are in `orchestrator/tests/ssds/test_gate_codes_slice2.py` (13) and `test_gate_core_slice2.py` (12). Expected values come from S-43 and the frozen detailing's source/core/exclusion contracts; production output was not used to choose them.

### Vocabulary and independent exclusion ownership

| Cell | Real owner and owned expected value | Implemented evidence and limit |
|---|---|---|
| R43-5/6: closed vocabulary | `admission/checks.py`: schema 2 explicitly adds exactly `REF_GATE_SHOWING`, `OBLIGATION_GATE_EVIDENCE`, `OBLIGATION_GATE_MISSING_RECORDS`, `OBLIGATION_GATE_COVERAGE`, `SCHEMA_POLICY`; schema 1 gets none. | `Vocabulary` checks exact membership, immutable version map, unsupported/future/Boolean versions refused. `SCHEMA_POLICY` is reserved only: **no emitter, lifecycle carrier or policy permission was built**. `/1`–`/3` cannot emit it. |
| R43-7: non-merit | Same owner, existing all-reasons merit criterion: every new member is non-merit, including mixed merit/new-code lists. | Each member and its merit insertion mutant is discriminated. No new member ends a candidate. |
| A09/R43-3: five single roots | `derivation/missing_records.py:gate_exclusions`, consumed by actual `admission/legality.py:Legality.codes`: only MATERIAL_UNCERTAINTY and BLOCKER yield the class code. | Five isolated class contrasts plus cumulative contrast; Q and REJECT return no U exclusion. Unknown coverage independently remains. Actual submitted ACCEPT still receives unchanged `SCHEMA_UNSUPPORTED`. |
| A09: reclassification | Real human-resolution/source owner: benign→BLOCKER gives OPEN/DIRECT/BLOCKER and class exclusion; BLOCKER→benign removes only that exclusion. | `DirectConflicts` uses actual resolutions/answers and complete coverage: class-only contrast, then no class exclusion. Other independent failures are not globally cleared. |
| A08/A09/R43-3/4: DIRECT conflict | Source replacement graph preserves the original class, not latest-write or null. A benign conflict still prevents complete coverage. | Two real roots with incomparable RECLASSIFY/RECOVERED tips: only the original blocker appears in class attribution; both roots appear in coverage conflicts. Both independent codes survive. |
| A09/R43-3/4: CARRY conflict | Same source owner: CONFLICT/CARRY/original BLOCKER yields **both** class and coverage codes, with the same GapRef. | `Carried` verifies root identity, state, applicability and effective class; the old target retains its own source meaning. |
| A09: target-local carry screening | Carry→BLOCKER screens that root into exclusion; NOT_APPLICABLE removes only that root's applicability wait. A second unscreened carry has null effective class and still yields coverage. | `CarryCodes` performs signed target-local reclassification then replacement; final keys are coverage only, with the second root still CARRY/CARRY/null. |
| R43-2/A09: required evidence | Real required-evidence/assessment reader and source exclusion: unavailable, disputed or formally stale required evidence yields the evidence code independently of coverage or gap class. | Actual designated-runner/assessment fixtures exercise UNAVAILABLE→passing→disputed and formal historical staleness (§6.6), with exact identities. The frozen Briefing top-level label `provisional` is retained; actual disputed assessment rows warrant the exclusion. These are **source-reader** receipts, not a claim of otherwise-admissible ACCEPT reaching step 7. |
| R43-4: coverage independent of class | Real S3 coverage cause/identity attribution; a fully witnessed blocker is not itself a coverage failure. | DIRECT conflict, complete-blocker-only, unscreened carry and second-carry controls distinguish the causes. `gate_exclusions` returns separately attributed terms; actual Legality consumes every returned key. |
| A09: objection after recovery | Actual signed native REJECT, human RECOVERED resolution with retained artifact and AVAILABLE evidence, then real Workflow/Judgments. | Supplemental corrected cell: root becomes RESOLVED/null and class exclusion disappears; REJECT remains standing and reaches the same gate target; Workflow remains REFUSED. `eligible_gate_decisions` is correctly **not** used for REJECTs. No positive gate was admitted. |

The ordinary Admission step-7 hookup is present behind unchanged ACCEPT stops. Direct `Legality.codes` calls establish that owner's independent-code behavior; they do not establish that an ordinary ACCEPT reached step 7, or that all earlier checks passed. The R43-2/3/4 ordinary Admission trajectories and reached-step precedence remain 2b obligations.

### Source-complete core, adapters, showing and replay

| Cell | Owner and expected value | Evidence and boundary |
|---|---|---|
| A10/G12: actual production of fixture `/1` | `derivation/gate_core.py` through public `gate_core_projection`, `interface/operations.py`, `interface/render.py`, `cli.py`: exact nine-section `ssds-gate-core/1`, closed context, full source/disclosure/adverse/revision/variant adapters and minimum. | Actual qualified prepare→render→sign/submit fixture REJECT; exact canonical shown/retained bytes, classifier/native asserter, source population, context and basis checked. `NativeCore` verifies actual counting revision/variant adapters. No placeholder or model reader substitutes for these owners. |
| A10: reconstruction negatives | Same reader and actual original-prefix reconstruction: omitted root/source/variant/adverse/revision rows, false coverage/denominator/provenance, changed bytes, unknown members or wrong format cannot reconstruct. | Permanent `Core`/`NativeCore` omission and forgery controls. Boolean schema/head position cannot masquerade as integer. Preview/foreign/arbitrary formats fail the `/1` reader. Ordinary ACCEPT-specific refusal-path closure remains 2b. |
| A10: qualification | `ledger/qualification.py` captures `ssds-gate-qualification/1`; real witness qualification replays at the named prefix and verifies signed inputs, witness identities, high-water position/digest and closed shape. | Authentic receipt passes; changed signature, future high-water, absent witness, unknown/missing members fail. Presented state retains those exact inputs without an extra witness read; derivation performs no witness I/O. |
| A10: retention/minimum | `admission/checks.py` and `admission/engine.py`, actual retained-object owner: required core/receipt/transitive available objects persist; minimum binds every shown support with its proper basis mode. | Actual signed REJECT retains core, receipt and all supplied objects byte for byte. Root identity minimum checked; dropping receipt retention and dropping source roots are discriminated mutants. Hand-built REJECT compatibility is retained. |
| A10/N5: historical preview | Existing REJECT owner, not ACCEPT reader: genuinely retained pre-source preview REJECT remains valid, with original bytes and REFUSED effect. | Supplemental actual schema-2 signed REJECT passes. New schema-2 preparation emits `/1` with receipt, not another unqualified preview. Both ACCEPT preparation paths and Admission stops stay closed. |
| A11/R43-1/7: changed showing | `admission/checks.py:gate_reference_diagnostics`, wired at step 2 after valid original H0 reconstruction: material change gives `REF_GATE_SHOWING`; invalid reconstruction gives `REF_OBJECT`; missing minimum independently gives `BASIS_MINIMUM`. | New root, cone report, effective disposition and availability loss each drift after valid H0; drift plus omitted minimum returns both keys. Forged core returns REF_OBJECT without pretending later checks ran. Fresh re-show clears this direct check. Q/U direct helper variants tested; REJECT receives no new freshness check. These are **direct step-2-owner** receipts, not ordinary admitted ACCEPTs. |
| A11: unrelated append | Same material projection: head/cache metadata alone cannot cause drift. | Neutral append control plus actual signed unrelated FINDING advancing H outside target P(H,T), with unchanged guide triple, no drift and original H0 reconstruction still valid. No claim of whole ACCEPT admissibility. |
| G12: evidence remains inert | Complete disclosure adapter retains instruction-like artifact text as evidence. | Signed retained artifact containing a network/ACCEPT instruction is disclosed and reconstructible; it neither executes nor authorizes anything. |
| A12/G14: cold/checkpoint | History, qualification and source readers: same-version cold/warm core bytes, source history, gterm, eligible set, REFUSED discharge and inspector agree. | Actual retained REJECT replay checks pass, including after showing becomes historical. No source checkout or transient request directory is required by the reader. Positive Q inspector/discharge histories remain 2b/3. |
| A12: cache transition | `derivation/history.py`: **`ssds-derivation/22`→`/23`**. Pending old-version core cannot reconstruct; old checkpoint invalid; already-retained bytes unchanged. | Explicit `/22` checkpoint/core negatives and fresh `/23` controls. Four existing tests' current-version expectations were updated (`test_gate_lift_l7b`, `test_phase_g_7biii_replay`, `test_phase_g_7biv_replay`, `test_sd264_ordinary_deltas`); no old-system semantic expectation was relaxed. |
| A12/N6: bounded size/cost | Source traversal, core construction and existing input-object bound; no truncation, invented threshold or partial append. | Twelve-report linked/broad population and repeated actual showings; bounded required-evidence cone; two large retained objects make mandatory expanded showing exceed the existing bound and prepare refuses without append. Metrics below retain their scale limits. |
| R43-8: history | Existing schema-position reading and retained bytes remain authoritative; new gaps cannot add an S2 gap veto or rewrite old refusal/gate history. | Schema-1 vocabulary untouched; carried schema/replay tests included in full regression. New source checks are for new decisions. Positive admitted-old-U/new-gap discrimination remains 2b; no positive-history closure is inferred from REJECT replay. |

Material implementation repairs included retaining original classes during conflict; reading actual disputed assessment status without renaming the old Briefing result; prefix-bounding artifact reads; retaining the receipt at the actual Admission owner; exact Boolean/integer distinctions; and avoiding recursive expansion of retained prior cores after their current source rows are projected. Prior cores remain digest-addressed/readable and no bytes are trimmed. Recursive raw JSON had triggered the unchanged secret detector; the repaired reference path permits repeated showings, and a copied re-expansion mutant reproduces the refusal. This is a narrow current reproduction, not a claim about the unverified historical 7b-i cause.

## Executed checks and evidence quality

All receipts/scripts are in [codex-7b0-s2a-codes-evidence](codex-7b0-s2a-codes-evidence/). The interpreter was `/tmp/claude-1000/ssds-runtime-20261115/bin/python`; tests ran with `-B`, and SSDS with `PYTHONPATH=src` (supplemental script also needs `.`). No network attempts or push were made. Fixture keys/ledgers were synthetic and temporary; no real ledger was used.

| Check | Observed result / receipt |
|---|---|
| Full final SSDS, prescribed `run-full-jobs.sh` once | **262 module lines, all OK**, no missing/extra/duplicate modules; 11,431.378 s. Loader inventory has 4,772 cases; the prescribed runner discards individual case output, so this is a module-level result, not a claim that every case is an unconditional passing test. `full-ssds.log`, `full-audit.json`, `full-run.json`, `test-inventory.json`. |
| Final-source integrity during full | All tracked hashes unchanged; final e9a3bee0 clean. `full-source-hashes.json`, `final-custody.json`. |
| Focused assembled tests | 79 OK (`focused-assembled.log`), five single-class cases OK, two final closure trajectories OK. Counts overlap other runs and are not added into a synthetic total. |
| Supplemental cells | First execution: 4 passed/1 script assertion failed. Corrected execution: **5 OK, 24.810 s**. Both scripts/logs preserved. The first failure wrongly expected a REJECT in a passing-only eligibility list; no candidate source changed. |
| Concurrent append check after full | **1 OK, 2.671 s**, real `StepThreeThirdCheck.test_r1_concurrent_appends_lose_no_entry`, `concurrent-append-clean.log`. |
| Protocol suite | **435 run, 2 errors, 3 skips**, `protocol-final.log`; same two errors at untouched `9dbe0e2f`, `protocol-baseline.log`. G2 front matter's unquoted colon causes both consolidation/index tests to error; candidate/base G2 blob is `806e538e15eb2761d98d89eaed7c1662a6a94e5a`. Main's repair was not ported into forbidden workplan scope. |
| Orchestrator Core/frozen profiles/package tests | **395 tests/13 modules, one failure**, `core-final.log`. Same containment failure at untouched base (`core-baseline.log`): existing `qualification/ssds80/CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/test_review_c1.py` imports SSDS outside `orchestrator/`. Other Core modules, including installed wheel/sdist/frozen-profile checks, pass. |
| Offline package environment | `PIP_NO_INDEX=1`, `PIP_DISABLE_PIP_VERSION_CHECK=1`, local `PIP_FIND_LINKS=/tmp/7b0-codes-offline-wheels`, Core `-j 1`; wheel archive SHA-256 `104b7f956210777fc1e1408ae9cb31a98fb1da1d82131ee1fa92371022f3a2ee`. |
| Architecture fitness | **35 OK**, `fitness-final.log`. Public facade name avoids colliding with the private module-name fitness rule. |
| Snapshot/parity and whitespace | Protocol snapshot `--check` passes. Final `git diff --check 9dbe0e2f..HEAD` passes; first-commit EOF warning and corrected receipt are both retained. Bundle verification passes. Protocol source/generated descendants were unchanged. |

Protocol/Core/fitness/snapshot checks ran at `9e4a3767`; final e9 adds only two tests and removes a blank line. `final-custody.json` mechanically verifies that only test paths changed afterward. The final full traversal covers e9. Raw failed exploratory receipts remain failed evidence, including fixture/cwd/type-position mistakes and initial implementation repairs; they are not relabelled as successful checks.

**Supervision incident.** The first observer miscounted six forked concurrent-append children (inherited unittest argv) as separate module jobs and paused them while their parent ran. The exact-owner repair froze only that observer, resumed those six own descendants, excluded nested unittest children from primary-job counts, and supervised the existing runner without restarting any module. The original observer resumed for final audit. Raw full output nevertheless reports that module OK; the affected concurrent test then passed in isolation. Preserve `full-load-events.jsonl`, `full-supervision-repair.jsonl`, the repair/probe scripts and clean retry; do not claim an incident-free initial traversal or treat the old apparent seven-worker count as seven modules. The corrected observer used a ceiling of three primary modules and one above load 16; observed primary execution remained serial. No unrelated process was signalled. An attempted exact-owner GNU xargs ceiling reset is recorded separately; no achieved parallel speedup is claimed.

### Counterfactuals

The copied campaign is bounded engineering discrimination, not independent Review or a mutation-score acceptance threshold. Each copy has its own preflight/edit, source hashes, selected real test and raw output under `mutants/`; expectations were owned before mutation. Environment inherited `os.environ`. The first campaign used an earlier source state common to the final implementation except the subsequently added strict head-position type guard; its no-op ran 17 cases. A separate copied no-op ran 22 cases before that guard. The guard has its own final-source no-op and removal mutant. Final permanent cases additionally include the two closure trajectories.

Known copied executions this engagement: **28 = 3 no-op controls + 25 altered candidates**. Of the altered copies, 23 were assertion-detected and two error-detected; no tested altered copy survived. This count excludes transient edits on the one evolving implementation line, and does not reconstruct previous BUILD/RESUME mutation campaigns.

| Altered copy | Selected owner check / observed outcome |
|---|---|
| `vocabulary-REF_GATE_SHOWING` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `merit-REF_GATE_SHOWING` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `vocabulary-OBLIGATION_GATE_EVIDENCE` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `merit-OBLIGATION_GATE_EVIDENCE` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `vocabulary-OBLIGATION_GATE_MISSING_RECORDS` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `merit-OBLIGATION_GATE_MISSING_RECORDS` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `vocabulary-OBLIGATION_GATE_COVERAGE` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `merit-OBLIGATION_GATE_COVERAGE` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `vocabulary-SCHEMA_POLICY` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `merit-SCHEMA_POLICY` | `test_gate_codes_slice2.Vocabulary`; assertion-detected, exit 1. |
| `all-classes-exclude` | `test_gate_codes_slice2.Classes`; assertion-detected, exit 1. |
| `conflict-class-erased` | `test_gate_codes_slice2.Carried`; assertion-detected, exit 1. |
| `coverage-ignored` | `test_gate_codes_slice2.DirectConflicts.test_a09_conflict_original_class_and_independent_failures`; assertion-detected, exit 1. |
| `required-evidence-ignored` | `test_gate_codes_slice2.RequiredEvidence`; assertion-detected, exit 1. |
| `dispute-provisional-label` | `test_gate_codes_slice2.RequiredEvidence`; error-detected, exit 1. |
| `step7-owner-disconnected` | `test_gate_codes_slice2.Classes`; assertion-detected, exit 1. |
| `q-wrongly-excluded` | `test_gate_codes_slice2.Classes`; assertion-detected, exit 1. |
| `reconstruction-disabled` | `test_gate_core_slice2.Core.test_a10_omissions_forged_coverage_provenance_bytes_and_formats_refuse_reader`; assertion-detected, exit 1. |
| `showing-drift-ignored` | `test_gate_core_slice2.References.test_r43_1_7_reconstruction_then_drift_and_minimum_are_independent`; assertion-detected, exit 1. |
| `minimum-ignored` | `test_gate_core_slice2.References.test_r43_1_7_reconstruction_then_drift_and_minimum_are_independent`; assertion-detected, exit 1. |
| `receipt-authentication-ignored` | `test_gate_core_slice2.Core.test_a10_receipt_real_signature_highwater_and_unknown_members`; assertion-detected, exit 1. |
| `root-row-omitted` | `test_gate_core_slice2.Core.test_a10_g12_actual_prepare_closed_adapters_source_provenance_and_basis`; assertion-detected, exit 1. |
| `receipt-not-retained` | `test_gate_core_slice2.Core.test_a10_g12_actual_prepare_closed_adapters_source_provenance_and_basis`; assertion-detected, exit 1. |
| `prior-core-expanded` | `test_gate_core_slice2.References.test_a12_size_bounds_no_partial_append_and_fixture_growth_measurements`; error-detected, exit 1. |
| Strict head-position Boolean/integer guard removed | Final-source `EarlyCore` case; assertion-detected (`head-mutants.json`, `head-bool-alias.log`). |

The two error detections are not asserted semantic mismatches: omitting disputed-required evidence causes the test's expected-code lookup to raise `KeyError`; recursively re-expanding a historical core causes actual `SECRET_DETECTED` during prepare. Passing copied controls and all raw outputs are retained. No broad untested-mutant or independence claim follows.

## Bounded cost and storage observations

The permanent A12 fixture creates twelve independent reports linked into a chain, then performs two real complete showings. Core bytes grow **18,210→31,998**; source IDs **12→13**, graph vertices **15→18**, edges **11→37**, linked objects **0→2**, and already-retained artifact bytes **169→24,795**. Its log reports about 14 MB peak **Python traced heap** and about nine seconds with tracing; that heap statistic is not filesystem peak storage.

The corrected supplemental receipt separately samples actual Git-ledger file sizes at completed states: **49,513→56,538→67,063 bytes**, with two showing core sizes above and 1.881 s measured for those showings. This is a **sampled completed-state maximum of 67,063 bytes**, not continuous high-water, allocated-block/RSS, all-HOME or production storage. The bounded required-evidence cone uses one required obligation/assessment with real all-basis-mode links: **10 source IDs, 18 vertices, 12 edges**, ledger files **41,492→49,348 bytes**, 4.179 s. It is not a broad scientific campaign or production-scale evidence population. First and corrected samples differ slightly due to real fixture Git storage; both receipts are kept.

Two separately retained approximately 675 kB objects cause required source-complete expansion to exceed the existing input-object bound. Real preparation refuses without truncation or partial ledger append. These measurements expose repeated-showing/retention costs at the stated synthetic scale; they establish no throughput target, production latency, total peak-storage bound or scalability qualification. Future real-ledger exposure remains L10's owner's responsibility.

## Explicit remaining work and authority limits

2b must enable **Q and U together only after the qualified 2a dependency**, and exercise actual ordinary Admission step 1/2/6/7 ordering with otherwise admissible bases: target/reference failures, valid H0 then material drift, fresh re-show then each U exclusion, independent reached-step diagnostics, present-premise staleness versus minimum, Q qualifying identities and both native prerequisites. Direct helper/Legality calls here cannot close those cells. Positive Q cap/inspector, U support/discharge, admitted-old-U followed by a new gap, earlier-run exclusion, supersession/relief/settlement and all related G01–G18 positive producer trajectories remain owed. No surrogate ACCEPT admission or success flag was used.

The eleven named consumer cells and four additional 7a/L9d subcells remain assigned by detailing §8, including the D1/D2 7b-iv T8 and third-exit families begun at 2b and rebound at slice 3. Real Workflow→ready/issuable→brief→issue/publication/fold/replay receipts remain required; this report does not turn inherited smoke tests into consumer closure.

A07's distinct-stakeholder leg remains unbuilt. S42-ADOPTION's policy grammar validation, refusal diagnostic retention/transport and current adoption authority require their real owner; reserving `SCHEMA_POLICY` grants none of them. The domain-owner/review clearance lineage is carried from earlier slice2a commits without a new stakeholder permission. Required unexecuted cells remain blocking for their respective later claims.

The new delta changes only 18 runtime/test paths. No Manual, catalogue, workplan, Stage S, model, PEM, release-state, canonical protocol source, distribution or snapshot was edited. Production F1, frozen `/1`–`/3`, both ACCEPT stops and original history remain intact. Main-repository writes were restricted to the authorized scratch subtree (bundle, this report, new evidence copy); no older BUILD/RESUME report or unrelated work was replaced. No push, network, real ledger, production migration, human acceptance or scientific ratification occurred.

## Project history applicability and required answers

Task-bound PEM was independently resolved from integrated `main` at accepted project state `af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Extracted base validation: schema 1, five families, zero notices; all five canonical metadata blocks searched. Coverage is UNINITIALIZED, so no absence-of-history claim follows. No validated candidate overlay was composed and PEM was not edited. HAS: **DS-001 REVIEW_REQUIRED**, acted on through actual owner tests and explicit proxy/positive-gate limits; **PC-001, FF-001, SP-001, SP-002 NOT_APPLICABLE** (no profile/bootstrap/router/fallback/recovery replacement). General Codex memory supplied no task-dependent fact; task bindings were locally verified.

1. **Material findings.** Engineering findings and repairs are the conflict-class loss, underlying disputed-evidence reading, qualification/retention/reconstruction fidelity, historical-core expansion/secret interaction, exact type guard, and cost/compatibility observations above. The inherited protocol/Core failures and observer/script mistakes are explicit. No scientific discovery or new semantic authority is claimed; no new Serious Challenge arose.
2. **Realized results / gate evidence and null envelope.** This engagement produced synthetic signed-fixture engineering evidence for source exclusion, retained showing/receipt, REJECT behavior, replay, diagnostics and package/regression decision support. It produced no physical/scientific realization or scientific adequacy/human-gate ratification. Examined the named canonical contracts and actual source/owners; did not execute a model oracle, actual Q/U admission, positive discharge, consumer campaign, real-ledger exposure, production-scale study or scientific validation. A result that could grant unauthorized relief, conceal a source/uncertainty, remove a veto, alter history or falsely close a later gate is material. No scientific dataset, held-out evaluation or scientific envelope exists here.
3. **Variants, selection, data and lineage.** One evolving implementation line adds the two commits above to the protected candidate. The known bounded copied search is 28 executions (3 no-ops/25 single counterfactual alterations), selected to break the named S-43/core/retention contracts, not to optimize a score. Exact total transient source/fixture edits is unknown and no exact lifetime count is invented. Supplemental evidence had two script versions/5-cell executions, first 4/5 then corrected 5/5, with no candidate change; concurrent retry is separate. All use synthetic fixture keys, records, trees and bounded retained text; expectations derive from accepted source, not tuned observations. Earlier BUILD/RESUME and inherited model search histories remain their own authors' lineage and were not independently recounted. No scientific data selection, parameter tuning, held-out reuse, independent replication or delegated trial is claimed.
