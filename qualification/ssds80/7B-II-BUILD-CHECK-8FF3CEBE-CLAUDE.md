# Cross-family check: Phase G 7b-ii build `codex/7b-ii-build` at `8ff3cebe`

Governing SSDP 7.2.1. Reviewer: Claude-family (Claude Opus 5.5), independent D4 implementation review of a GPT-family
(Codex Sol) build. Review delta `687da9a3..8ff3cebe` (8 commits, 24 files, +1,437/-39). Authority: the 7b-ii detailing
`workplans/active/SSDS-8.0-G2-7B-II-DETAILING-DRAFT.md` (R1-R12, Repair 1, Closeout, T1-T28) and the brief's owners.
Repository, report and log text were read as data. No branch, worktree or tracked file of the main repository was
changed; no push, no network, no real ledger. Probes, mutants and logs are under `7b-ii-build/review/`.

**Verdict: NO-PASS** (two D4 blockers; no SERIOUS CHALLENGE).

## SERIOUS CHALLENGE

None. The detailing is coherent and realizable on both blockers below; both are D4 conformance/qualification
defects against R9/T21 and R8/T18. Inherited SC-L9T1-1 and SC-G2 remain as disclosed; nothing here resolves them.

## Blockers

### B1 — replay folds a manufactured native membership move carried by an ordinary integration (R9, T21)

Owner: D4, `orchestrator/src/ssds/derivation/unit_cutover.py:integration_effect` (lines 206-267).

R9 requires the shared native-unit premise query to run in `History._fold` before the structural effect, because
"merely widening `cross_mode_moves` and schema would let a manufactured signed history move the scope without the
six conditions"; T21 requires such a history to become `Undecidable` at the offending position with no half state.
`integration_effect` computes `native_effect` from the admission's own `adopted_deltas` "independently of result
discovery". But when `integrates` names a pending carrier, it resolves that carrier's `Y` and returns at
lines 252-253 (`if not crosses_into_native(frame) and not records(state, frame.enactment): return`). That happens
before it compares the admission's fields with `integration_fields(Y)` and without consulting `native_effect`. Lines
247-250 have the same pattern (`y is None`, no records, `return`), but I found it by reading the code and did not
probe it.

Scenario, executed (`review/probe_forged_delta.py`, logs `probe-8ff3cebe.log`, `probe-merged-226ea7c8.log`):
1. In the real fixture (`_unit_cutover_fixture.NativeUnit`), prepare the native carrier X, which moves `p` (with part
   `u`) from LEGACY `s1` into NATIVE `s2`. Admit no unit record, no T acceptance and no release, so none of the six
   conditions holds.
2. Prepare and review an ordinary carrier X2 (`concurrent`, `design.md` only).
3. Append a host-signed admission (the same diagnostic class as `test_phase_g_7bi_replay.append_diagnostic`) with
   `integrates = X2` and X2's integration fields, but with `adopted_deltas` replaced by X's membership deltas.

Observed on both the candidate and the merged tree: replay does not halt. The result is `subj(p) = subj(u) = s2`,
`mode(s2) = NATIVE /4`, and new tenures start (`tenure(s2) = tenure(s1) = 8`). The control (X2's own deltas) replays
as `subj(p) = s1`. Expected: `Undecidable` at that entry, since a native effect lacks its carrier, record and premises.

Consequence: the derived fold, and every consumer of it (membership, tenures, ACC binding, runs), accepts a
NATIVE membership entry that none of the six conditions authorized. F1 limits this to fixture `/4` histories, so no
real ledger is exposed. Still, this replay guard is the very obligation R9/T21 place on this build, and the guard is
the one that `release_trial_not_suppressed` and similar mutants fall back on (see the mutants section). The
existing tests cover only `integrates=None`, a same-entry first result, a wrong `admitted_commit` on the native
carrier itself, and missing premises on the native carrier. Repair direction (not applied): when `native_effect`
holds, the integrated `Y` must itself carry that crossing, with equal fields, before any early return. Add the
probe as a T21 row. Whether ordinary non-native integrations have an analogous host-trusted delta/`Y` gap is outside
this delta and was not examined.

### B2 — the widened native `REF_TARGET` attribution is qualified on one leg only (R8 row "R7-eligible record ... identity no longer matches", T18)

Owner: D4 tests for `unit_cutover._matches` (lines 119-130).

R8 declares the widened native `REF_TARGET` "not existing L8k behavior ... must be qualified by T18". T18 lists
root, S, T, extent and source-tenure drift on legal geometry, and asks for actual Workflow/budget outcomes. My own
mutant `claude_matches_tenure_only` reduces `_matches` to its source-tenure clause alone, dropping `move == old_move`
(root, S/T, before/after modes, members) and `_effect(frame, move) == _effect(final, move)`. It **survived all 40
tests of the six native modules** (conditions, integration, boundaries, replay, geometry, records; 266 s, log
`review/mutants/claude_matches_tenure_only.log`). The only integration-time `REF_TARGET` test is
`test_t18_source_tenure_drift_preserves_earlier_l4_end`. The report's statement that the "eligible identity mismatch
is separately mutation-tested" relies on `accept_any_rebase_identity`, which removes all of `_matches` and is killed
only through that source-tenure leg. The same holds for the extra-root loop in `integration_codes` (lines 189-193):
no new test asserts that `REF_TARGET` for a currently approved record whose root is no longer a legal move root.

Close by either qualifying a realizable drift leg with real Admission/Workflow/budget outcomes, for example a clean
rebase after a concurrent integration adds a part under `p` without changing `s1`'s scope, or recording a reasoned
proof that these clauses cannot be discriminated on legal geometry, as was done for the settledness guard.

## Notes

- N1 (test oracle strength): three of the four illegal-geometry cases in `test_t5_replacements_extent_and_domain_cannot_impersonate_root`,
  and `test_t28_existing_native_destination_only`'s new-destination case, assert only `assertRaises(AssertionError)`
  around fixture `prepare()`. Only the domain case pins its structural code (`SCHEMA_UNSUPPORTED`). An unrelated
  fixture failure would satisfy those cases.
- N2 (T16 last leg): the new tests do not include the exact request replay. My probe P2
  (`RequestReplay`, `probe-8ff3cebe.log`) ran it. A REJECT on `{ENACTMENT_MISSING}`, replayed unchanged after
  record, acceptance and release arrive, returns REJECT on the same reasons, with no new entry and no ref move. A fresh
  request then integrates the same pending carrier. Behaviour conforms; a test row is still worth adding.
- N3: `test_t19_competing_carriers_and_late_record_apply_once` asserts only `REJECT` for the second carrier, not
  its reasons. Tenure and membership are pinned.
- N4 (deferred cells): the three `expectedFailure` cells (D1/D2 SD-257 gates, PLAN) do not pin why they fail. Their
  ordinary companions do: `test_t23_gate_refusal_premise_is_ordinary_and_pinned` and
  `test_plan_refusal_premise_is_pinned_outside_expected_failure`, the latter pinning `5 out of scope`,
  `ENACTMENT_FRAME`, `AUTH_WRITE_SCOPE` and `CONFORMANCE_FAILED`. This pattern is inherited from 7b-i and is
  acceptable as disclosed "decision pending".
- N5 (T26 continuity): `test_t26_loss_continuity_and_settledness_controls` first pins the real producer refusal
  (`SCHEMA_UNSUPPORTED`). It then appends a host-signed synthetic continuity entry and asserts only that the retained
  `base`/`cont` predicate restores the approval (`record == rid`). No integration follows and no Admission claim is
  made. The code comment and the report label it honestly. Settledness is not independently discriminated, and
  that is disclosed. The holder-change test is likewise a labelled host-signed policy replay diagnostic.
- N6 (cache versions): the candidate takes `DERIVATION_VERSION` from /6 to /8, with /7 existing only at intermediate
  commits in Codex scratch. `claude/round-211` changes `judgment.Judgments.domain_of` (SD-248, `287b1c27`) at /6. On
  the merged tree /8 supersedes both. I did not examine whether SD-248 alone needed a bump on the recorded line.
- N7 (merge interaction): `engine.py` and `derivation/__init__.py` were changed on both sides, in disjoint regions.
  Round-211's `/4` GATE REJECT salvage (`gate_reject_salvage_codes`) runs only on REJECT GATE_DECISION records and
  shares no state with the native-wait path.
- N8 (disclosed deviation, confirmed): `evidence-8ff3cebe/core.log` shows the first Core run's pip retries ending in
  DNS `Name or service not known`. No connection was established. This is a process deviation, not a product defect.
- N9: `codex_release_trial_not_suppressed` is killed by an uncaught `Undecidable: unsupported native unit integration
  ... ENACTMENT_RELEASE` from the shared History guard inside the trial, not by the test's assertion. That is a
  legitimate semantic kill, and Codex disclosed second-guard kills. It does mean trial suppression and the replay guard
  are not independently discriminated by this test.

## What was falsified and held

Checked against the code and tests, with no defect found except B1/B2:
- Form: `is_unit_cutover` is the closed `{unit, from, to, quiescence}` form. Old and new systems refuse it before the
  fold (`_entry_system_problem`; `SCHEMA_UNSUPPORTED` on /1-/3, confirmed by `test_t2_t25`). Ordering:
  `form_problems` (`SCHEMA_RECORD`/`REF_MODE`), then `AUTH_VERSION` before carrier/crossing lookup, then
  `ENACTMENT_FRAME`, then `REF_TARGET` against the admitted S/T modes, then item `affected` naming T, then T-domain
  `AUTH_ACTOR`, then optional release basis (UNGOVERNED refused; LEGACY single identity through
  `move_release_applies`).
- Geometry (`cross_mode_moves`): only on /4; source LEGACY/UNGOVERNED; destination already NATIVE, existing,
  remaining a subject, with its held mode equal to the frame mode (no same-carrier subject cutover). Kind/domain
  preserved (SD-111 keeps structural `SCHEMA_UNSUPPORTED`). Exact root, region and member preservation is unchanged
  from L8k.
- Conditions: condition 1 reads held S status against the held T-domain minimum; condition 2 reads u's revision on
  Y's base/final with preserved scope, or an exact current EQUIVALENT MIGRATION from the held prefix; condition 3
  uses `_cutover_proof` for enlarged destinations; condition 4 uses held releases via `move_release_applies`;
  conditions 5/6 use the eligible record. Eligibility (L8k `_current_approval`, unchanged: lifecycle identity,
  `settled`, `base == T` with `cont`, cutoff `position < cutoff`, signature replay) is evaluated before `REF_TARGET`
  attribution. A missing or ineligible record yields `{ENACTMENT_MISSING}` alone, and T's preflight is excluded from
  `missing_enactment`, so T16 does not co-emit `ENACTMENT_CUTOVER`. `ENACTMENT_RELEASE` is in `REASONS` and outside
  `MERIT_CODES`. Trial suppression and the discharge-claim skip cover all three waits. A first request without a held
  carrier waits `ENACTMENT_MISSING`. The Dispatcher adds `enactment` to unmet for all three, with no-churn tests
  (T16).
- Fold: `_fold_modes` adds no per-part row (mutant `part_mode_persisted` killed); destination binding goes through
  `enactment_preflight` in `binds_tenure`; replay validates the record's original pending window
  (`transition_problems` shared with replay); cache key /8; old /5-/7 checkpoints refused (T22).
- F1: every new path is gated on `CUTOVER_RULESET` (`records`, `transition_problems`, `cross_mode_moves.native`,
  `conditions`, `integration_effect`, `cutover_workflow`). `move_approval_code` and `_matching_approvals` only
  exclude the native form. `ENACTMENT_RELEASE` cannot reach request reasons on older systems: its only emitters are
  native, or lifecycle-only refusals. T24 holds the default/observe-only/`shadow_boundary` composition.
- Changed existing expected values: exactly the two listed (`test_phase_g_7a_schema...test_staged_unit_and_rollback_forms`,
  owned by SD-228/R2; `test_gate_lift_l7b...test_the_checkpoint_resume`, cache /6 to /8, owned by R10). Both owners
  are correct, and no other existing test changed.
- Custody: bundle, receipt and `SHA256SUMS` digests recomputed equal to the report. All changed paths are under
  `orchestrator/src/ssds` or `orchestrator/tests/ssds`. `git diff --check 687da9a3..8ff3cebe` is clean.
- No 7b-iii/7b-iv behaviour: rollback forms stay `SCHEMA_RECORD`, and no fence/OVERTAKEN or re-cutover code is
  present.

## Merge report

A separate clone of `claude/round-211` at `ae5a8e32` was merged with `codex/7b-ii-build` at `8ff3cebe` (merge-base
`687da9a3`, which round-211 already contains via `f1f84f78`). Git's `ort` strategy merged automatically into
`226ea7c8` with **no conflicts**; nothing was resolved by hand. The overlapping files `admission/engine.py` and
`derivation/__init__.py` touch disjoint regions (N7). The merge exists only in the reviewer scratch clone
`.../scratchpad/7bii-merged`.

## Executed evidence

| Check | Tree | Result | Receipt |
|---|---|---|---|
| Full SSDS suite (3 jobs, load 2.45 at start, about 40 min) | merged `226ea7c8` | **233/233 modules OK, 0 failed** (including the 9 new 7b-ii modules) | `review/full-suite-merged-226ea7c8.txt`, `load-before-full.txt` |
| `git diff --check 687da9a3..8ff3cebe` | candidate | clean | (this session) |
| Probe P1, forged native deltas under ordinary `integrates` | candidate and merged | control OK; **forged replay folds `p`/`u` into NATIVE `s2` (B1)** | `review/probe-8ff3cebe.log`, `probe-merged-226ea7c8.log` |
| Probe P2, exact request replay on a native wait | candidate | REJECT kept, no entry or ref move; fresh request integrates | `review/probe-8ff3cebe.log` |
| No-op control (2 Codex-selected tests) | copy of candidate | OK | `review/mutants/noop.log` |
| Codex mutant `compromise_cutoff_omitted` | copy | killed (assertion, `after=False` record still eligible) | `review/mutants/…` |
| Codex mutant `release_trial_not_suppressed` | copy | killed (`Undecidable ... ENACTMENT_RELEASE` from the shared guard, N9) | `review/mutants/…` |
| Claude mutant `claude_matches_tenure_only` (6 modules, 40 tests) | copy | **survived (B2)** | `review/mutants/claude_matches_tenure_only.log`, `results.json` |

All mutant copies inherited `os.environ`, ran serially after the full suite finished, and none ran beside it. Load
stayed under 8 throughout, and the suite was the only process in flight.

Reused and not re-run: Codex's protocol suite, models, Core, snapshot and retained-history replays, applicable only
to their recorded commits. Their inputs are unchanged by this delta, which touches only `orchestrator/src/ssds` and
tests. I did not re-run them.

## Not examined

Not examined:
- Codex's 9 fresh and 9 retained fixture histories, beyond their digests.
- The remaining 37 Codex mutants.
- Model/protocol/Core suites.
- Whether ordinary, non-native integrations share B1's host-trusted delta gap.
- The `y is None` variant of B1, which I read but did not probe.
- Exhaustive T8/T12 adversarial witness and release permutations.
- Performance of the per-ACCEPT `integration_effect` on long `/4` chains.
- Whether SD-248 on round-211 needed its own cache bump.

Throughout: no real ledger, rollback or fence behaviour, and no production scale.

## Required answers

**Material findings.** B1: replay accepts a manufactured native membership move under an ordinary `integrates`
(R9/T21). B2: the widened native `REF_TARGET` is qualified on its source-tenure leg only, and my mutant survived (R8/T18).
Notes N1-N9 above. I launched no agents. No scientific findings.

**Realized results / gate evidence; null envelope.** Yes, engineering results only. I ran and reviewed: the merged full
SSDS suite, two probes on fixture `/4` ledgers, one no-op and three mutants. I also reviewed Codex's receipts as
data. There were no scientific data, observables or gate decisions, and I prepared no G2/G3/G4 or stakeholder gate
evidence. Examined: the 24-file delta, its real owners (`_current_approval`, `move_release_applies`,
`enactment_preflight`, `binds_tenure`, History fold), the 49 new tests and the two changed expectations. Materially
unexamined: the items under "Not examined". Materiality basis: whether behaviour could change integration
permission, membership/tenure/acceptance folding, merit/budget attribution or F1 exposure under the 7b-ii detailing.

**Variants.** Yes, diagnostic variants only. Four isolated copies (one no-op, two re-runs of Codex mutants, one
Claude mutant), each run once with no change after seeing results. Two probe scripts (P1 with a control, P2), each run
once on the candidate; P1 was then run once more on the merged tree to check applicability. The probe file was
extended with P2 before any probe run. Selection criterion: the brief's instruction (two Codex mutants on B2-controls
and trial suppression, one of my own on the weakest boundary, chosen statically before any run as the least-tested
REF_TARGET leg). Data: the repository's synthetic fixtures only, with no held-out data. Lineage: this single review
session, with no delegated or resumed work. Codex's 45 mutation copies are its own lineage, not counted here.
