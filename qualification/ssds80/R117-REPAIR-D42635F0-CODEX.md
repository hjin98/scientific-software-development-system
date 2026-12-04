<!-- Verbatim record, saved by Claude for plan revision 236, from scratch-l9-2026-11-20/7b0-slice2/R117-CODEX.md (trailing whitespace stripped). -->
# R117 bounded D4 repair — SSDP 7.2.1

**OPEN: historical content-loss recording needs an owner decision.** The handoff says, “If §21.2 does not settle a point, stop on it and write the smallest question.” §21.2 settles reachability, but does not assign an existing reason code or recovery disposition to an unrelated request when an old candidate is absent from both repositories. Question sent: **May the existing controlled refusal be recorded in operator state, leaving the ledger unchanged and recurrence unknown?** No new ledger field/kind, negative recurrence fallback, or historical rewrite has been introduced. R117 is not declared fully closed.

The settled part is implemented: every admitted submitting `TASK_RESULT` retains its base and candidate through the existing import/append owners. `Composition.trees` reads retained content first, with a product fallback for new submissions and older unretained histories. Dispatcher collection now reuses that reader instead of maintaining a duplicate closure. The common real-Git request fixture supplies its product repository, as production composition does.

## Binding and scope

- Implementer/asserter: Codex, GPT-family AI, engaged as gpt-6.1-sol. The runtime does not provide independently attested suffix evidence; the requested commit trailer is attribution, not certification of a runtime model suffix. No agents were launched.
- Governing version: SSDP 7.2.1. Parent work: SSDS 8.0 gate-lift R117. No other active workplan was adopted.
- Isolated clone: `/tmp/codex-r117`, branch `codex/r117`, baseline `01fb17e5d8d3e51651171cf40cfaa616cefb7991` from local `claude/round-235`.
- Manual: `orchestrator/docs/ssds-8.0-architecture.md`, blob `e61ddae5e4d38c98b66f9863826d16ab546787e0`, §§8.3, 15.7, 21.2, 21.4.
- Catalogue: `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`, blob `e04f944bf674d71069b091c9de6d06bd528a0967`, §21.2.
- Gate-lift plan: `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, blob `3816cf80787ab1a1916e2524748cb0ff6d604ab9`, R117.
- Earlier diagnosis: `qualification/ssds80/7B0-SLICE2B-REPAIRS-B4-A2D0B3E0-CODEX.md`, blob `dcc2d4e05b76cc6021a4058133b54e2a2db5dd18`. This is evidence, not an authorization source independent of the task.
- Release state was read independently: accepted/public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Governing D4/kernel/spec source has no diff from that public source.
- PEM stayed cold: first bounded owning-layer repair, no mature mechanism replacement or history-dependent design choice. The personal-memory quick pass supplied prior handoff practice, not current R117 behavior; current claims were checked locally.

No network, push, install, real-ledger command, full suite, Manual/catalogue/plan/register/PEM/release-state edit occurred. Tests use only disposable repositories, keys, refs, homes and signed fixture ledgers. Git object transfer was local. No project commit is named in a test. No mutation or evidence files were added to the clone's tracked tree. Main checkout retained its pre-existing unrelated state; only the requested scratch report and bundle are delivered there.

## Observations and implementation

Before editing production code, the prior signed probe ran unchanged on the pinned baseline. It admitted a BLOCKED rename candidate, proved live-ref GC protection, observed that the dedicated ledger lacked the candidate, then deleted its product branch, expired disposable reflogs and pruned. A later unrelated typed result raised `GitReadError` through frame/carry evaluation and left the ledger head unchanged. `/tmp/r117-before.log` retains the traceback and parent/object observations. The probe's test says OK because it asserts the defect; it is not a successful-admission result.

Final semantic owners:

- `Admission._admit_once` chooses only actually admitted submitting results for retention, after refusal/cascade decisions. `_retain` imports their objects; `append_entry(referenced=...)` keeps their commits reachable as parents. Objects of unadmitted submissions are not imported by this new path. Existing offer/integration/rerun retention is preserved.
- `Composition.trees` supplies recurrence, frames, Admission, Interface and Dispatcher with the composed reader. Retained candidates survive deletion and collection of product refs. A legacy candidate still present only in product remains readable.
- Existing `Refused` remains the composed unreadable-content outcome. No catch converts it into an empty recurrence set. A new candidate lost before admission gets the existing recorded `REF_TRANSFORMATION` refusal. For already-admitted historical content truly lost from both stores, existing behavior refuses operationally without appending; durable recording of that operational refusal is the open question above.

No existing entry is rewritten. No cached-state format or derivation function changed, so `DERIVATION_VERSION` remains unchanged. The test exercises both fresh replay and checkpoint resume. No frozen `/1`–`/3` resource or derived-state code was edited. Protocol-source/package/Core snapshot workflows are outside this executable-only delta; the handoff explicitly forbids the full suite and install commands.

## Evidence

Interpreter for all tests: `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, from the clone's `orchestrator/` with `PYTHONPATH=src`. One test process at a time, reading `/proc/loadavg` before each job. All actual pruning is confined to disposable product repositories owned by the tests.

| Check | Result | Log |
|---|---|---|
| Pre-repair signed crash reproduction on the pinned baseline | Defect reproduced; 1 test OK because it expects the failure; 5.569 s | `/tmp/r117-before.log` |
| Affected regression, including `tests.ssds.test_fitness` | 242/242 pass; 202.510 s | `/tmp/r117-regression-1.log` |
| Final focused + collection + frozen dump batch | 25/26 pass; one test-only `LedgerEntry.admission` accessor error after the reference-refusal assertions passed; 68.220 s | `/tmp/r117-final-focused.log` |
| Corrected final focused module | 7/7 pass; 27.948 s | `/tmp/r117-final-seven.log` |
| Isolated semantic mutants | 9/9 killed by the intended behavior assertions or missing-content exception, no import/setup error | `/tmp/r117-mutants/results.json`, per-mutant logs |
| Whitespace, protected-surface diff, local commit/bundle | `git diff --check` clean; protected paths unchanged; bundle verifies with the pinned baseline prerequisite; clone clean | Git checks reported below |

The 19 collection/dump checks in the mixed batch passed on the final executable code. The final focused rerun corrects only its test accessor; it does not change production behavior. Counts overlap and are not summed as independent evidence. The frozen dump checks fixture copies only, not arbitrary production histories.

The regression command selected these names after `-m unittest -v`:

```text
tests.ssds.test_r117_retention
tests.ssds.test_admission_requests
tests.ssds.test_gate_slice2b_readings
tests.ssds.test_gate_lift_l2b
tests.ssds.test_gate_lift_l7d.Retention
tests.ssds.test_gate_lift_l7e.CompositionRetainedTrees
tests.ssds.test_phase_f_step10b
tests.ssds.test_phase_f_step10c
tests.ssds.test_phase_f_step10d
tests.ssds.test_fitness
```

The additional batch selected `tests.ssds.test_r117_retention`, `tests.ssds.test_gate_lift_l8l_admission`, and `tests.ssds.test_gate_lift_l7e.Dumps`; the corrected rerun selected only `tests.ssds.test_r117_retention`.

Mutants are copies under `/tmp/r117-mutants/`, never edits of the delivered repository. Each ran exactly one targeted test, one job at a time. The driver `/tmp/r117-mutants.py` first ran seven mutants, then resumed with two additional conditions without rerunning the first seven:

| Mutant | Discriminator |
|---|---|
| omit-result-import | admitted candidate absent from entry parents |
| import-without-parent | loose object import without ledger reachability |
| retain-unadmitted | unauthenticated submission imported/parented |
| product-only-reader | real post-GC read raises instead of replaying retained content |
| ledger-only-reader | old unretained product candidate becomes unreadable |
| suppress-proven-recurrence | actual reverting candidate loses its recurrence |
| unknown-as-no-revert | unknown incorrectly yields empty recurrence instead of refusing |
| retain-passing-but-unadmitted | rejected request's unadmitted result imports its candidate |
| unhandled-missing-submission | new missing candidate raises instead of receiving its recorded reference refusal |

The final focused module is `tests.ssds.test_r117_retention`. It checks admitted-object import and entry reachability; real product-ref deletion/collection; repeated warm reads, cold replay and checkpoint resume; the unrelated `REF_TARGET` discriminator and idempotent cold retry; a proven revert whose recurrence remains visible; rejection of unadmitted candidates; an old unretained candidate's product fallback; newly missing submission's recorded reference refusal; and old total-loss controlled refusal with unchanged head and no cached proof of non-reversion. The last case observes the current controlled exception and does not satisfy the still-open durable-recording obligation.

Harness corrections are retained in logs. The first harness used a nonexistent `Workflow.reports` accessor and reissued the signing credential. The second fixed those but incorrectly expected a result to be salvaged from an arbitrary sibling-invalid request. Actual Admission admitted no result. The corrected test asserts non-retention because the result was not admitted; no production salvage rule was changed. A diagnostic-only rerun added the decision to the assertion message. The third harness added checkpoint/revert evidence and passed five tests; the fourth added the two missing-content controls; the fifth corrected its `LedgerEntry` accessor. These repairs did not weaken a product obligation. Initial logs: `/tmp/r117-focused-1.log`, `/tmp/r117-focused-2.log`, `/tmp/r117-salvage-diagnostic.log`, `/tmp/r117-focused-3.log`.

## Coverage and limits

No material empirical scientific finding or new Serious Challenge was found. This code change repairs a coherent D3 retention obligation; it does not adjudicate the earlier SC-7B0S2-W1 coverage-refresh challenge. Its unresolved status is carried from the bound record and was not re-reviewed.

Not examined/certified: whole SSDS/G2 or slice acceptance; all possible tree consumers; normal Dispatcher workspace/ref retirement frequency; recovery of already-lost objects; durable recording of historical total-loss refusals; confidential purge; power-loss/crash consistency; witness/network failures; concurrent admission/GC races; scaling/performance; production deployment/runtime qualification; D1/D2 scientific validity. No blanket claim about preserved frozen-state outputs beyond this bounded diff/affected regression is made. Separate independent review and any broader required acceptance remain owed.

## Three required answers

1. **Material findings:** the baseline admits candidate-submitting results without keeping the candidate reachable in the dedicated ledger; actual product collection makes an unrelated request fail without a recorded decision. The delivered retention/reader change prevents that trajectory for newly admitted results and retains legacy readability while product content exists. Historical total loss now reaches the existing controlled `Refused` boundary under the composed reader, but its durable recording remains open. Tool/harness findings are disclosed above; no agents were launched. No empirical scientific finding was identified.
2. **Realized results / gate evidence / null envelope:** yes, technical fixture results were run and this report prepares bounded implementation evidence. Examined: signed result admission, referenced objects/parents, actual GC, recurrence and frames, cold/checkpoint/warm replay, refusals/idempotence and affected regression/fitness. Materiality basis: historical derivability, controlled Admission behavior and retention of referenced evidence. Materially unexamined areas are listed above. No scientific dataset, empirical interpretation or consequential D1/D2 judgment was evaluated. Existing authority fixes retention of referenced commits; ledger-first/product-fallback is the implementer's local concretization. No new ledger field, record kind or product projection was proposed. Logs/report retain fixture observations and AI assertions, not stakeholder acceptance.
3. **Variants / selection / lineage:** yes. This turn evaluated **one unchanged baseline, two successive repair concretizations** (initial retention/reader change, then consolidation of the duplicate collection reader), and **nine deliberately wrong mutants** of the final repair: **12 product configurations**. Representation-only docstring/comment edits add no executable variant. There were **five substantive focused-harness revisions**, plus one diagnostic-message-only revision. The unchanged prior probe ran once. In total, **eight non-mutant test jobs and nine one-test mutant jobs** ran; the mutant driver had two successive versions, the second extending rather than repeating the first seven jobs. Selection criterion: satisfy the admitted-result retention contract while preserving real rejection/unknown behavior; no favorable outcome or score was optimized. Synthetic author fixtures and the earlier probe were reused throughout, including after seeing failures. No held-out dataset, split or held-out qualification exists. Product lineage is pinned baseline to this repair; deliberate wrong mutants branch only from the final repair and are not candidate survivors. Earlier author/review trial counts are not reconstructed as a complete campaign; counts here cover this implementation turn only, with prior history explicitly limited to the bound diagnostic record. No delegated trials were double-counted.

## Deliverables and restart

- Commit: `d42635f0b7b2dd0fd62fd4e0559b3f726e37c921`, branch `codex/r117`, clone `/tmp/codex-r117`. Author and committer: `hjin98 <86921078+hjin98@users.noreply.github.com>`; requested Codex model trailer present. No push. Clone status was clean after committing.
- Bundle: `scratch-l9-2026-11-20/7b0-slice2/codex-r117.bundle`, range `01fb17e5..codex/r117`; `git bundle verify` passed, requiring only the pinned baseline. SHA-256 `b85456f88fbc422b44167c80343bb3afd1dc61a7f334534c16d617e5e929e729`.
- Report: `scratch-l9-2026-11-20/7b0-slice2/R117-CODEX.md`. This and the bundle are the only main-checkout files written. The main checkout's HEAD stayed `e5383ffef79f5aeda88c26be7d14cc63ad9c42ee`, with tracked state unchanged and unrelated untracked state preserved.

Evidence SHA-256:

```text
/tmp/r117-before.log
  af2feadf9c9aed005e0c0e7b26b079564a0b63e9e4b94308b45926b3032eb2e6
/tmp/r117-regression-1.log
  20aa17a805120781ef7d3933a593725095320e1a934cde3a9054c558a767c3ff
/tmp/r117-final-focused.log
  f9eae410a90622d4bdb6139ebaef88c5344648fb3e12d202d3b6fd24e4df2e82
/tmp/r117-final-seven.log
  0e86c7e0c46c7c97178cf583406d560e093874e921ac6549813280112d9ec513
/tmp/r117-mutants.py
  c7d43a32f954447c07c8c9815a6f558018df649a1fcfe75f103bf5013dcbc72e
/tmp/r117-mutants/results.json
  f91ea7ea748ac194ccb3f4907c3be01f937bfb6da058112aae720eb9deb23538
```

For review, inspect the four-file commit against the pinned baseline and rerun the commands above offline. Temporary probes/logs/mutant sources remain under `/tmp`; the permanent test module and bundled commit reproduce the bounded behavior. **Next dependent action waits for the historical-loss recording decision.** No accepted owner or record kind was amended to resolve it by implication.

Asserter: Codex GPT-family AI implementer. Revisit after the missing-history disposition owner answers, a material source/contract changes, or independent review supplies a counterexample. No integration, installation, gate lift or production acceptance is asserted.
