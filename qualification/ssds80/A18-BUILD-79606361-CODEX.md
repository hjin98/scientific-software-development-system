<!-- Verbatim record, saved by Claude for plan revision 235, from scratch-l9-2026-11-20/7b0-slice2/A18-BUILD-CODEX.md (trailing whitespace stripped). -->
# A18 repair after Claude NO-PASS

**B1/Q1 and B2 repaired; no new upstream SERIOUS CHALLENGE.** Governing SSDP **7.2.1**. Developer evidence only: full suite, independent repair Review and acceptance remain owed.

Commit **`796063614f168d1d7ff9d24787c774f79b418e84`**, parent `0155961b`; clean `/tmp/codex-a18b`, branch `codex/a18-build`. The specified author/committer and trailer are present. AI asserter: Codex, GPT family, under the requested `gpt-6.1-sol` label; exact runtime suffix is not independently attested. No agents, network, push, install or real-ledger commands.

- [Bundle](codex-a18-build.bundle), refreshed immediately after the repair commit and verified; prerequisite `922b8a55b64fa00992250c85a67cc654e913f4bd`. SHA256 `c2f700fd88a6a963b7565b674a825cf21186da16fdd490ed144d3bf0232737ff`.
- [Repair evidence](codex-a18-repair-evidence.tar.gz): detailed `REPAIR-NOTES.md`, source/authority manifest, all logs including fixture failures, mutation patches/results/restoration hashes, and the three removed files. SHA256 `7697d8242465263aef2fe4c3e39f30a8d92ffcd49b52712de0d74af2e843d242`.

**Repair.** Only `CoverageRequests.reader` changes production behavior. Following the repair handoff's interpretation of catalogue §10.2, UNKNOWN target authorship additionally excludes this subject's candidate producers (rebase-aware) and producers of all admitted revisions through the current head, using existing authenticated-lineage checks. UNKNOWN stays visible; fully recorded replacements keep exact-revision behavior. Judgment independence is unchanged. B1's authors/continuations and retained-witness failure reproduced on D1/D3 before editing; that reproduction did not itself submit the false gate acceptance reported by Claude.

Cache's external export and baseline-commit lookup are deleted; its signed request/read/gate, cold/warm and old-cache assertions remain. The three requested qualification files are removed and archived. `/29` remains because retained History facts/encoding are unchanged and eligibility is recomputed; the new unknown-authorship histories also compare checkpoint-backed facts. No authority, protocol source, generated descendant or PEM was edited; the generic protocol-release workflow was not triggered. The original evidence archive is unchanged.

**READY:** the same-frame D1 `REVIEW_REVISION` with an exact-target `REVIEW` is also dispatchable while its answer is refused `STALE_BASIS`; clean rebase restores reading admission. That signed comparison passes, so readiness is unchanged. It does not establish identical behavior for every review kind/optional basis.

Tests ran serially with the specified interpreter, `PYTHONPATH=src`, from `orchestrator/`, after load checks, on bytes identical to the commit. New method names below belong to `tests.ssds.test_a18_reader_history.ReaderHistory`.

| Test / check | Result |
|---|---|
| `test_b1_clean_rebase_keeps_candidate_author_and_continuation_excluded` | PASS, D1/D3; issue, admission, witness use, cold/warm |
| `test_q1_partial_foreign_edit_keeps_earlier_author_and_continuation_excluded` | PASS, D1/D3; same boundaries |
| `test_fully_recorded_replacement_does_not_exclude_old_revision_author` | PASS |
| `test_moved_head_reading_and_revising_review_share_frame_currency` | PASS |
| `tests.ssds.test_a18_binding.Cache.test_a18_9_cold_warm_and_old_cache_refusal` | PASS |
| All eight A18 modules: binding, compatibility, controls, coverage, edges, human_transport, reader_history, recovery | **58 tests, 854.211 s, OK**; no failures/errors/skips/expected failures |
| Candidate-subject, historical-subject, UNKNOWN-guard mutants | **3/3 killed** by B1, Q1, replacement assertions; restoration hash matched |
| Committed whitespace, clone cleanliness, bundle verification, original tracked-worktree preservation | PASS |

**1. Material findings:** B1/Q1 and B2 confirmed and repaired; READY matches the tested revising review. No additional material finding or scientific finding. Local shell/Git/Python/test/mutation tools only; no agents.

**2. Realized results/null envelope:** yes, software results and bounded developer gate evidence. Examined signed scratch request/issue/result/witness/gate paths, rebase/absorption, session closures, replacement, caches and all eight A18 modules, including the D1/D2 fence/reapply matrix. Materiality: eligibility, coverage, gate/discharge force and test portability. Unexamined: full/inherited regression, independent repair Review, real ledger/production/F1, full slice-3 qualification, scaling, production crash/concurrency and scientific/numerical validity. No scientific-adequacy conclusion or pipeline retention/projection change. Raw logs/code are retained; not every raw fixture ledger is exported; private homes/keys/credentials are omitted. PEM stayed cold for this local defect repair.

**3. Variants/selection/lineage:** yes: two production versions (parent and repair), three deliberate mutants executed once each, and four adaptive new-test-module versions. Selection used the handoff and signed-owner assertions; fixtures were reused after results, with **no held-out data**. Fixture corrections and failed runs are detailed in the archive. Lineage: `922b8a55 → original build → 0155961b → 79606361`; mutants restored; no delegates. Inherited history below reports 11 executable/build-test stages, 68 fault variants/71 executions and unknown additional uncommitted variants; not re-audited here or represented as an exact aggregate count.

No new design question blocks this bounded repair. Full-suite, independent-review and acceptance steps remain with their owners.

---

## Original build report — historical

Retained for earlier bindings/evidence/search disclosures. Its completion statement, delivery/bundle hash and repository evidence-file paths describe the original build; the repair above supersedes them, and removed evidence is archived.

# A18 bounded D4 build

No upstream **SERIOUS CHALLENGE** was established. The bounded implementation and assigned focused checks are complete. This is developer evidence, not independent Review, stakeholder/G2 acceptance, production/F1 adoption or slice-3 qualification. The full suite remains Claude's step under the handoff.

## Delivery and binding

| Item | Identity |
|---|---|
| Governing work | SSDS 8.0 applied A18/SD-295, under **SSDP 7.2.1**; detailing revision 1 with Claude's N1/N2 |
| Base | `922b8a55b64fa00992250c85a67cc654e913f4bd` |
| Tested candidate | `e02fb02b94d7b41a85e2f56830332eb7410f208a` |
| Delivery commit | `0155961b80a5636497c49fb2a8672f332b7b2a43` — evidence-only child; no executable delta from the tested candidate |
| Checkout | `/tmp/codex-a18b`, branch `codex/a18-build` |
| Bundle | [codex-a18-build.bundle](codex-a18-build.bundle), prerequisite: the base above |
| Bundle SHA256 | `5a321499348c64425f8ca17a061e3350c7c352552f40141ee6a43d9f674a9d45` |
| Evidence | [codex-a18-evidence.tar.gz](codex-a18-evidence.tar.gz) |
| Evidence SHA256 | `c05ce2a4c055f98a7ef88478063bd52ea5e10a4da0b1c79d9373e7f58aa12c26` |

Authority was the applied Manual and catalogue at the base, then `workplans/active/SSDS-8.0-G2-A18-DETAILING-DRAFT.md` and `qualification/ssds80/A18-DETAILING-CHECK-4E102ECE-CLAUDE.md`. The retained amendment's complete acceptance table remained in scope. Q1/Q2 were not reopened. Handoff SHA256: `ace78bdc62e3e75ed69a149a2c0acca41cc01e567ea9f14b5b95e48e9c22da3e`. Exact authority and changed-file hashes are in the archive's `candidate-manifest.json` and `SHA256.json`.

Implementer/asserter: **AI Codex, GPT family**, engaged under the requested `gpt-6.1-sol` label; the exact runtime suffix is not independently attested. No agents were launched. All 12 commits have the specified author/committer and Codex trailer; the bundle was refreshed immediately after every commit. Bundle verification succeeded in the original repository, with the exact delivery head and prerequisite above. Both the clone and original repository had clean tracked state at closeout; unrelated untracked work was preserved.

No network, push, install or command against a real ledger was used. Execution used signed temporary fixtures. Manual, catalogue, register, plans, PEM, release state, generic protocol source and generated resources were not edited.

## What changed, and its accepted basis

One new production helper, `orchestrator/src/ssds/derivation/coverage_requests.py`, owns retained request parsing, historical binding and reader eligibility. Twelve existing owner files receive the necessary integrations; there is no second population engine, service, queue or ledger.

- **Catalogue §10.2:** recognize the closed version-1 tagged object only on the specified nonblocking admitted report. Bind its exact target, original frame/enactment, admission-prefix tenure and canonical native D1/D2 run. No plan, open review, unanswered acceptance or coverage-deficit prerequisite is added. Replay preserves identity; distinct reports remain distinct.
- **§§10.3–10.4 and N1:** add purpose-qualified non-item workflow handling, actual binding lookup, readiness, discharge and frame resolution. A conformant reading can answer with PARTIAL/UNKNOWN coverage. Later ineligibility removes discharge/witness force without granting another reading merely because coverage or eligibility changed. Nonconformance, budgets, reports, withdrawal, loss and ordinary coordination retain their existing owners.
- **§§12.2, 13.6:** use the existing system contract pair `{system: INVESTIGATE, version: ssds-rules/4}`, empty write scope and existing slots/disclosures. Check actual selected launch evidence, authenticated result evidence and each witness use against full established content authors and recorded input closures. UNKNOWN target authorship is disclosed without weakening judgment independence. No judgment, acceptance, revision-assessment or gap-relief permission is added.
- **§13.5:** include q, its linked retained object, obligation and typed source closure before a result exists. Existing SourceRef grammar represents objects through linked-object edges. The requester and earlier gates are examined sources; only an eligible witness's own authenticated request/task receives the existing exemption. Carry, conflict, disposition and gate-exclusion owners remain intact.
- **§15.3/O1:** expose request bindings, parse defects, reader facts, population and limits in existing task/inspector/gate surfaces. No-reader attention names the failed eligibility facts; acknowledgement does not waive the wait. Ordinary requested frames and clean rebases use real Dispatcher/Admission owners.
- **Version boundary:** use `ssds-derivation/29`; retain wire `/4`, schema 2 and frozen vocabularies. No new refusal enum, policy key or protocol release is introduced. F1 defaults remain unchanged.

The S2 producing-context lookup now resolves its item directly instead of enumerating all S3 obligations. The latter evaluated A18 completion during authored-content lookup. The passive trace exercises the real signed history and observes zero completion calls after the repair; it is bounded evidence, not a universal independence proof.

## Cell evidence

Paths below are relative to `orchestrator/tests/ssds/`. The archive logs contain every fully qualified test name and outcome. These are signed scratch software contrasts through the real owners; inventories are fixture disclosures, not scientific completeness judgments.

| Cell | Executed test owners and contrasts | Result |
|---|---|---|
| A18-1 | `test_a18_coverage.AuthorAssessed` / `AuthorAssessedD2`: `test_a18_1_author_assessed_no_review_request_reading_and_gate`, answered-review/acceptance contrast, earlier-gate source and deliberate q2. `PolicyGatedD3` / `PolicyGatedD4`. | PASS: no-duty request/read/U routes and no coverage-driven follow-on |
| A18-2 | `UnknownAuthors` / `UnknownAuthorsD2`; `test_a18_edges.Restore.test_a18_2_recorded_and_unrecorded_restores_preserve_all_content_authors`; reader negatives in `test_a18_controls.Controls`, `NoAuthorProof`, `OpenAuthorProof`; all `test_a18_human_transport` cases. | PASS: unknown disclosure, known/restoring authors, overlap/open/missing-proof exclusions and no self-relief. No positive manual-human witness claimed; see limits below. |
| A18-3 | `test_phase_g_7biv_fence.GateBound.test_t9_t24_d1_third_exit_through_its_gate_blocking` and D2 counterpart; `test_a18_recovery.Recovery.test_a18_3_4_keep_fence_and_reapply_pending_third_exits`. | PASS: actual publication/fence/settlement windows, retained tenure/run, immediate F, then reading/U/native acceptance third exit |
| A18-4 | Same Recovery case, **D1/D2 × keep-fence/reapply-pending**, plus inherited fence/recovery negatives. | PASS: all four trajectories reach T/DISCHARGED without reapplication or rollback; settlement alone supplies neither acceptance nor gate |
| A18-5 | `Controls.test_a18_5_closed_content_and_exact_prefix_binding`, agent request, admitted legacy target, `Prospective`; untrusted human and unreadable-object boundary; `test_a18_edges.CoSubmitted.test_a18_5_producer_in_the_same_admission_entry_is_not_strictly_earlier`. | PASS: grammar/identity/replay, prospective-new-subject floor and authentic prefix binding. Invalid object bytes stop at existing `SCHEMA_OBJECT`/`REF_OBJECT`; readable malformed optional content has diagnostics without invented refusal codes. |
| A18-6 | Controls PARTIAL completion, shortfalls/budget/principal, outcome refusals, null envelope and result replay; edges separate identity/content minimum basis and `test_a18_6_retry_keeps_task_identity_and_inconclusive_findings_keep_their_routes`. | PASS: ordinary lifecycle, one result/task, same-task retry and in/out-of-target findings. `COMPLETE/PARTIAL/INFEASIBLE/BLOCKED` are refused as investigator outcome spellings; legal outcomes remain FOUND/NONE_FOUND/INCONCLUSIVE. Coverage state is separate. |
| A18-7 | `test_a18_binding.Integration`, `Controls.BindingDrift`, `test_a18_edges.Tenure`, compatibility Loss, withdrawal/challenges, blocked-result force, later lineage conflict and no-reader ACK cases. Inherited frame-answer revalidation tests. | PASS: rebase/integration, no frame/content/scope/run/tenure retargeting, null-run tenure protection, ordinary withholding and persistent waits. No new A18 REVALIDATE producer was fabricated. |
| A18-8 | `Controls.test_a18_8_request_object_obligation_and_requester_are_not_self_exempt`; edges `test_a18_8_*` carried-blocker/conflict cases; passive S2 trace in Integration; inherited source/code/core controls. | PASS: typed population and eligibility-before-exemption; empty investigator resolutions clear nothing; inherited carry/conflict/unknown and separate U exclusions remain |
| A18-9 | `test_a18_compatibility` frozen systems/schema/migration cases; `test_a18_binding.Cache`; existing cache pins; F1 Production/G15 regression cases. | PASS: new signed fixtures, original opaque boundaries/receipts, old-cache rejection, cold/warm agreement and default F1 refusal before effects |

## Checks and mutation record

Every test job ran serially after reading `/proc/loadavg`, with `PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B` from `orchestrator/`.

| Qualified batch | Tests | Seconds | Outcome |
|---|---:|---:|---|
| A18 functional | 48 | 604.926 | OK |
| Added lifecycle/basis, fresh Cache and three inherited cache pins | 6 | 29.514 | OK |
| Strengthened null assertions and boundary/retry probes | 8 | 43.057 | OK |
| Five named slice modules plus fresh Cache capture | 76 | 637.888 | OK |
| All six 7b-iv modules | 78 | 1896.222 | OK |

Batches overlap; these counts are not a unique-test total. **There were no failures, skips or expected failures in these final batches.** The 48-case batch loaded `068dd3eb`; later test-only descendants added/strengthened probes. The six- and eight-case batches cover those deltas. Production bytes are identical from `ce969b38` through the tested candidate and delivery; the final 76/78-case regressions ran on the clean tested candidate.

`qualification/ssds80/A18-MUTANTS.py` declares **68 distinct guard/call-site patches**. All have a final killing test: **71 executions**, retaining the first 59-case run (57 killed, two survived) and 12 rechecks/additions. The initial run-mode/run-domain survivors exposed a mirrored fixture oracle: both construction and parsing used the same helper. Independent assertions of the accepted null encoding closed that gap. The producer-prefix guard was requalified against an actual signed co-submitted producer/report, and nine frame/reference/result hooks were added.

Exact patches, killing tests, implementation commits, load averages, durations, outcomes and origin logs are retained in `A18-BUILD-MUTATIONS.json` and the archive's first/extra runs. The selected rows match the current driver. Production restoration hashes and clean tracked state were checked before regressions. Some mutations fail through owner exceptions or diagnostics; this is bounded fault evidence, not a branch-coverage percentage or an independent completeness proof. Redundant realizations of a predicate are grouped explicitly in their patches.

Six inherited cache pins changed solely to expect newly generated `/29` output: `test_gate_core_slice2.py`, `test_gate_lift_l7b.py`, `test_gate_slice2b_g14_g15.py`, `test_phase_g_7biii_replay.py`, `test_phase_g_7biv_replay.py`, `test_sd264_ordinary_deltas.py`. The historical `/27` loss receipt remains `/27`. In `test_gate_slice2b.py`, post-q W1 routes now succeed while pre-q refusal/Q=P and unknown-author review controls remain. Exactly the two specified GateBound expected-failure decorators were removed after their actual passes; no other decorator was removed. Whitespace checks passed.

## Required disclosures, questions and limits

**1. Material findings, including tools/agents.** The material implementation findings were the non-item workflow/frame bindings, reader checks, later ineligibility incorrectly granting reread, no-reader notification/ACK resolution, and the S2-to-S3 completion dependency described above. They were repaired and exercised. Mutation testing additionally found the two fixture-oracle gaps. Fixture failures also exposed incorrect assumptions about a replacement incarnation's takeover timer, carry screening, and manifest bytes versus admitted structure; the fixtures were corrected at their real owners, without weakening those rules. Older exploratory runs lack complete intermediate source manifests. No scientific findings were made. No agents or independent-family code Review were used.

**2. Realized results/gate evidence and null envelope.** Yes: this work produced, ran and reviewed realized **software** results and prepared bounded developer gate evidence. It examined signed request/issue/result/U histories, derivation, authenticated lineage, task lifecycle, source population/exemptions, reports/inspection, cache replay and recovery consumers in the declared scratch regime. Materiality was based on their ability to alter eligibility, discharge, coverage or recovery decisions and the mandatory A18 cells. COMPLETE enumeration of the finite fixture population is not scientific completeness or adequacy.

Materially unexamined areas are the full suite, real-ledger/production/F1 adoption, broader slice-3 qualification, production crash/concurrency behavior, scaling/performance, nonempty finding-home configurations, and scientific/numerical validity. Manual human transport was tested negatively: the tested routes cannot provide authenticated closed-session proof, so issuance/admission fail closed. No successful manual-human reading is qualified, and no exclusion was waived. Ordinary REVALIDATE rules/consumers remain; the build grants no new investigator revalidation permission.

The archive retains a representative clean signed q/read/U ledger/product/checkpoint at `raw/28f3b52644402dc1d23ec17c5e7284d8b08f616dcf1f55f2dbda64aa06980a1a`, with exact candidate/source hashes. It does not export every fixture ledger/journal; other histories are developer assertions/logs reproducible from the pinned code. Private fixture homes, signing keys and submission credentials are not included. Earlier snapshots retain their original identities; the earliest snapshot without a complete source manifest is explicitly excluded from final qualification.

**3. Variants, selection and lineage.** Yes. Eleven committed executable/build-test stages precede the evidence-only delivery commit; 68 deliberate fault variants were executed 71 times. Additional uncommitted implementation/fixture variants were evaluated after observing results; their exact intermediate count is not recoverable. These are local counts, not the whole campaign's search history. The committed lineage and raw survivor/failure records are retained; old partial receipts were not relabeled as final qualification.

Selection followed applied A18, N1/N2, real-owner failures, the focused tests and guard checks. Handoff fixtures and developer-written repairs were reused adaptively. **No held-out set** or independent-family implementation Review was used. The survivor is therefore a developer-selected build with the stated common-mode and historical-inspectability limits.

No new design question blocks this bounded build. Integration must still rebind the governing state and cache allocation (`/29` must be incremented if already occupied), run Claude's full suite and obtain the required independent Review/acceptance. This report grants none of those authorities. The generic protocol-source/release acceptance workflow was not triggered by this SSDS runtime/test-only change.

## Task-local historical applicability

Accepted/base PEM was resolved independently at local `origin/main` state `af02a1ac6236e51e99fec3b981f88c0fa3317699`, PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Intake validation passed schema 1, five families, zero notices. No validated candidate overlay was composed. HAS: **DS-001 APPLICABLE**, as evidence-only warning against proxy qualification; **FF-001, PC-001, SP-001, SP-002 NOT_APPLICABLE**, because no release/package/frozen-resource owner changed. Coverage remains UNINITIALIZED/REVIEW_REQUIRED; no absence was inferred and no memory capability was promoted to authority. No PEM update was made.
