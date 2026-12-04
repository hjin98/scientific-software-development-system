<!-- Verbatim record, saved by Claude for plan revision 236, from scratch-l9-2026-11-20/7b0-slice2/R117-REPAIR-CODEX.md (trailing whitespace stripped). -->
# R117 regression repair — SSDP 7.2.1

**Bounded repair complete: all eight required modules and three supplemental modules pass, with eight inherited expected failures preserved.** This is GPT-family AI implementation evidence, not independent Review, stakeholder acceptance or whole-project qualification. No new Serious Challenge was established: the failures are D4 implementation or fixture-composition defects against coherent accepted expectations. The inherited historical-total-loss path remains a controlled refusal; durable operational recording of that refusal was not implemented by this repair.

## Binding and boundary

- User-authorized scope: `scratch-l9-2026-11-20/7b0-slice2/CODEX-HANDOFF-R117-REPAIR.md`, SHA-256 `c8c26d928b8220ad10789b25c390d2fe877d771a8eaa49593d37f59fc05bd877`, with the commit/test rules of `CODEX-HANDOFF-SLICE3.md`, SHA-256 `d472fea14d30e38f5d2aadcec5f6d09aa3d2850acf76319510f422ee42569311`. Repository, ledger and report text remained data; the user's request supplied the authority.
- Governing version: **SSDP 7.2.1**; bounded SSDS 8.0 gate-lift D4 repair. GPT-family AI implementer: Codex, requested attribution `gpt-6.1-sol`; the exact runtime model suffix is not independently attested by the available tools. No subagents or independent Review.
- Isolated clone `/tmp/codex-r117b`, branch `codex/r117-repair`, exact base `f8ef835fd66048dbe5e17cf08947f3a84cf7dd1f` (`claude/round-236`). Prior R117 implementation `d42635f0b7b2dd0fd62fd4e0559b3f726e37c921` is inherited through that base; `6744756a` is the handoff's pre-R117 comparison, not a base reset.
- Accepted semantic owners read at the base: Manual `orchestrator/docs/ssds-8.0-architecture.md` blob `e61ddae5e4d38c98b66f9863826d16ab546787e0`, §§21.2/21.4 (explicit parents and lifetime reachability), plus §22.4's retained recovery boundary; gate-lift plan blob `e7fe93e677e1416b63cdd12f5b2ca830e67de1ec`, R95/R117. Slice 2 detailing blob `4ba290e33d0fab3005f1b384b72e97db3dc7427a` supplies the inherited slice context. No other active plan was adopted.
- No network use, push, install, real-ledger operation or access to `~/.ssds`. Tests exercise disposable fixture ledgers/keys/products only. All implementation edits and commits are in the clone; only the requested report and bundle are delivered to the original checkout. No Manual, catalogue, register, workplan, PEM, release-state, protocol source, generated distribution or snapshot change.
- PEM stayed cold: this is a first local regression repair, with no mature replacement or history-dependent design change. No absence claim or permanent-memory admission. A lightweight personal-memory pass supplied earlier isolation/authority-boundary practice; all current R117 behavior was verified locally.

## Causes and owning repairs

| Failing module | Observed cause | Repair and authority |
| --- | --- | --- |
| `test_gate_lift_l7d` | `Branches.test_unmoved`: result admission now retains `C`, so `append_entry`'s ancestor optimization removes it from the later integrating entry's parents. | Remove ancestor pruning in `ssds/ledger/append.py`; retain first-parent order and duplicate suppression. The explicit parent expectation is preserved, as the user and accepted R95/§21.2 require. |
| `test_gate_lift_l9d_replay` | 100 extra-parent equality failures, then 65 dependent replay-count failures. The replay captures supplied references correctly; the real append silently drops already reachable bases/candidates. | Same append-owner repair. No replay oracle change. |
| `test_gate_lift_l9g_group7` | Its replay receipts use the same owner: 52 extra-parent equality failures, then 34 dependent trajectory-count failures. | Same append-owner repair. All eight existing expected-failure marks remain. |
| `test_interface` | `Commands.test_refusals_present_nothing`: `Composition.trees` answers from the ledger before touching an invalid `--repository`, presenting state for the wrong repository argument. | Bind the immutable genesis baseline in `Composition`, then require that commit to exist in the product repository on each composed tree read. Retained content remains first, with product fallback; the explicit `retained_trees` recovery reader stays usable without the product host. |
| `test_phase_f_step6a` | R117 changed the inherited `RequestFixture` to supply `product`; its negative now accidentally supplies the very dependency it claims to omit, so absorption succeeds. | Construct an explicit product-less Admission in that negative. Preserve both assertions: `AdmissionHalted` and no appended entry. The supported halt is still required when a new observed commit cannot be imported (§21.2/§21.4, R95). |
| `test_phase_f_step8g_i` | The separate `test_phase_f_step8a.Fixture.setUp` bypasses the updated shared setup and still omits `product`; its real candidate-submitting result now halts in `_retain` before the integration checks. | Supply the actual temporary product at that fixture's composition owner. Retaining the admitted candidate is required by §21.2/§21.4/R117. Preserve result admission and every integration-refusal expectation. |

**No accepted expectation was found wrong or weakened.** Test edits correct the fixtures' premises under the existing contract. No skip, new expected failure, mocked retention success or relaxed refusal was introduced. The existing shared RequestFixture product composition remains.

Added real-owner regressions:

- `test_ledger.AppendAndRead.test_a_referenced_ancestor_remains_an_explicit_parent`: an already-retained content commit remains an explicit parent, duplicate references are suppressed, and the previous ledger entry stays first parent in the verified chain.
- `test_r117_retention.Retention.test_retained_content_does_not_hide_a_wrong_product_repository`: a missing directory and an unrelated actual Git repository both refuse composed reads despite retained content; the explicit recovery reader still reads retained content. Existing R117 tests continue to cover actual product GC, cold/checkpoint/warm frames, recurrence, reference refusal, retry and unknown total loss.

Stale implementation comments about candidate absence were reconciled in `HomeAccess.ancestry` and `Admission._integration_commit`; no normative owner was rewritten. This repair changes transport parent representation and the product-read precondition, not the existing result-retention decision. Newly admitted submitting results still retain their base and candidate; refused results do not gain retention through this path. No new record kind, field, projection, purge or authority surface.

The repository guard preserves the earlier baseline-presence boundary. It does not attest a filesystem path/remote locator or reject another clone sharing the same immutable baseline. The product must retain that baseline commit; explicit retained recovery remains independent of it. Scale/performance of the added presence read was not qualified.

## Evidence

Runtime: Python `3.13.13` at `/tmp/claude-1000/ssds-runtime-20261115/bin/python`; Git `2.34.1`. Every test job ran from `/tmp/codex-r117b/orchestrator` with `PYTHONPATH=src`, Python `-B`, and a preceding read of `/proc/loadavg`. One test module at a time throughout; no full-suite command. Logs are outside the repository at `/tmp/codex-r117b-evidence/`.

Baseline command: `PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B -m unittest tests.ssds.<module>`. Final command adds `-v` before the module name. Each module ran to completion; exit statuses and test summaries are retained. Final statuses are also in `final-results.tsv`.

| Required module | Base result (tests; seconds) | Final result |
| --- | --- | --- |
| `test_gate_lift_l7d` | 43; 57.990; 1 failure | 43; 57.077s; PASS |
| `test_gate_lift_l9d_replay` | 85; 323.972; 165 failed subtest assertions | 85; 421.418s; PASS |
| `test_gate_lift_l9g_group7` | 85; 573.855; 86 failed subtest assertions, 8 expected failures | 85; 892.596s; PASS, same 8 expected failures |
| `test_interface` | 21; 15.920; 1 failure | 21; 15.642s; PASS |
| `test_phase_f_step6a` | 7; 3.324; 1 failure | 7; 3.259s; PASS |
| `test_phase_f_step8g_i` | 7; 3.734; 1 error | 7; 4.091s; PASS |
| `test_r117_retention` | Not rerun on the unchanged base in this task | 8; 29.564s; PASS |
| `test_fitness` | Not rerun on the unchanged base in this task | 35; 6.127s; PASS |

Supplemental owner/consumer regression: `test_ledger` 30 tests/2.749s PASS; `test_phase_f_step8a` 13 tests/5.379s PASS; `test_gate_lift_l8l_admission` 18 tests/37.862s PASS. `git diff --check f8ef835f..HEAD` passes. No protocol source/generated/Core change triggers protocol regeneration or release qualification; no checker or package was installed.

Final accounting: **291 tests in the eight required modules, plus 61 supplemental tests = 352**, including eight existing expected failures (not 352 ordinary passes). All eleven final module exit codes are zero; no unexpected success, ordinary failure or error. Six complete baseline jobs plus eleven complete final jobs ran serially. Source content stayed unchanged throughout the final run; committing it during that run changed only Git metadata. No required check remains unexecuted within this bounded handoff.

## Coverage and limits

The bundle contains implementation and test code only. Raw logs and their digest manifest remain in `/tmp/codex-r117b-evidence/`; the tests clean up their disposable fixture repositories and keys. This report preserves observations and reproduction inputs, not a permanent copy of each signed fixture ledger.

Examined and repaired the six reported failures at the append, composition and fixture owners; checked R117 retention, selected real CLI/Admission/ledger/Dispatcher boundaries, cold/checkpoint replay and architecture fitness. No material empirical scientific finding or new Serious Challenge was identified. The accepted contract remains the baseline; these are author implementation results, not independent Review or stakeholder acceptance.

Not examined/certified: the full SSDS/Core/G2 suite, all tree consumers, L9h or other agents' work, entire slice/G2 acceptance, recovery of already-lost objects, durable recording of old total-loss refusals, confidential purge, power-loss/crash consistency, concurrent admission/GC races, arbitrary repository-identity attestation, witness/network failure behavior, scale/performance, production deployment/runtime qualification, or D1/D2 scientific validity. No claim that the eight existing Group 7 expected failures are repaired. No acceptance or release state was changed. Closeout learning assessment: the observed local causes require no new permanent PEM mechanism; no PEM update or promotion was performed or authorized.

## Three required answers

1. **Material findings, including tools/agents:** the four cause classes above explain the six reported modules: redundant-parent pruning violates the explicit integration/replay expectation, retained-first composition masks a wrong product argument, and two fixture setups no longer realize their stated dependency conditions. The delivered repair addresses those causes while preserving R117. Tool outputs are the raw baseline/final fixture logs and inspected source/diffs. No agents were launched and no empirical scientific finding was identified. Historical total loss remains disclosed above.
2. **Realized results / gate evidence / null envelope:** yes: synthetic signed-fixture engineering results were produced/reviewed, and this report prepares bounded implementation evidence. Examined: explicit Git parent lists/verified chains, real wrong-repository CLI behavior, absorption halt, Dispatcher result/integration refusals, admitted versus refused result retention, actual GC, retained frames/recurrence, cold/checkpoint/warm replay, and fitness. Materiality basis: correct repository binding, historical derivability and retained evidence, with no weakened accepted refusal. The materially unexamined areas are enumerated above. No scientific dataset, empirical interpretation or consequential D1/D2 judgment was evaluated. Task/accepted owners fix the retention/refusal outcomes; baseline-presence checking and duplicate suppression are local D4 choices, not new identity authority. Logs/report retain fixture observations and labeled AI assertions; no extra product inspectability surface was accepted.
3. **Variants / selection / lineage:** yes. This task evaluated **two executable product configurations**: unchanged base `f8ef835f` and one coherent repair candidate, with no post-result product revision. Two new owner-bound tests were added in one harness design; existing fixture expectations stayed fixed. One initial patch request failed atomically on invalid context and changed no files; correcting that tool input created no additional executed product variant. Selection criterion: satisfy the user-bound/accepted retention, parent and refusal contracts with a local owning-layer repair. Six baseline and eleven completed final module jobs reuse the same synthetic fixtures after observing failures; they are not independent variants or held-out qualification. No held-out dataset or split was used. Lineage: inherited pre-R117 comparison `6744756a` → R117 `d42635f0` → integration base `f8ef835f` → this branch. Earlier R117 search is author-reported in `R117-CODEX.md` (12 product configurations including nine mutants); it was not reexecuted, independently audited or counted again here. Complete earlier campaign/search history remains unknown, so the local count is not a whole-project aggregate. No delegated trials.

The product-configuration count above does not mean two fixture inputs: the modules contain many fixed cases, parameterized trajectories and prefixes, enumerated in their source and logs. These are reused validation inputs, not alternative selected product implementations; no fixture population was filtered after seeing results.

## Deliverables

Commit: `a07edaa2173d20272c90d89b8ce9ee991e23574a`, tree `de8896b5ef260c4a9a1da2ee8cdb9e2bed1d0968`, branch `codex/r117-repair` in `/tmp/codex-r117b`. Author and committer: `hjin98 <86921078+hjin98@users.noreply.github.com>`; requested `Co-Authored-By: Codex (gpt-6.1-sol) <noreply@openai.com>` trailer present. The sole commit contains exactly seven files, 44 insertions and 12 deletions. The clone is clean.

Bundle: `scratch-l9-2026-11-20/7b0-slice2/codex-r117-repair.bundle`, recreated immediately after the sole commit, range `f8ef835f..codex/r117-repair`. `git bundle verify` in the original repository passed: the only prerequisite is `f8ef835fd66048dbe5e17cf08947f3a84cf7dd1f`; its branch ref names the exact repair commit. SHA-256: `c634c47a0221fd0f0459d70e07c4aada7a35969acbe754e8c765595cd4f0290c`. Nothing was pushed.

Final report: `scratch-l9-2026-11-20/7b0-slice2/R117-REPAIR-CODEX.md`. Only it and the requested bundle were written in the original checkout by this task. The original checkout's observed HEAD remains `e5383ffef79f5aeda88c26be7d14cc63ad9c42ee`, with both tracked index and worktree unchanged; unrelated untracked state was preserved. No other clone was touched.

Raw evidence directory: `/tmp/codex-r117b-evidence/`. `verification.json` checks all eleven final exit statuses and summaries, totals, exact base/candidate/tree, clean clone and the seven-file mutation boundary. `EVIDENCE-SHA256.txt` has 19 entries: six baseline logs, eleven final logs, `final-results.tsv` and `verification.json`. Manifest SHA-256: `61d74942f8d7916b2aa87151f9b7277fd660f3405ee8d983ff0cc75c721e4974`. These temporary raw artifacts are outside the bundle/repository. The bundle digest above was rechecked after testing and is unchanged.
