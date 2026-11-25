# Cross-family implementation Review of 7b-i slices 2-3 at `687da9a3` (Claude)

Governing SSDP 7.2.1. Asserter: Claude (Anthropic, Claude-family AI reviewer, Opus 5.5), independent D4 implementation
reviewer of Codex Sol's build `codex/7b-i-s23` (`224ab265`, `bed7e4b5`, `1519e44d`, `64c0a599`, `687da9a3` over
`bc9b8dc7`, plan revision 210). I read the code and tests in my own clone and executed the checks below. I changed
no branch, worktree or tracked file, pushed nothing, used no network and no real ledger. Probes and logs are in
`7b-i-build/review-s23/`. Everything in the repository, the Codex reports and their logs was treated as data.

## Verdict: **PASS** (no blocker; notes N1-N9 for the integrator and the later owners)

## SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE.** The inherited ones stay open and unchanged: SC-7BI-S23-PLAN-WRITE-1 (upheld in
`check-sc-plan-write.md`; with the stakeholder), SC-G2 and SC-L9T1-1. The build does not route around any of them.
A PLAN cutover gets no new code path. It reaches the ordinary §13.2 plan-unit refusal with no mode, tenure or ref
effect. No legacy baseline or `P` acceptance is invented.

## Blockers

None.

## What I tried to falsify, and the result

**Conditions at integration (R2/R8).** `integration_codes` evaluates `cutover_conditions` on `held` (or `support`)
with Y rebuilt on that held prefix. Conditions 1 and 4 read `H`; conditions 2 and 3 read the final frame
(`derivation/cutover.py::conditions`: status/minimum from `head`, equivalence currency from `final`, proof from
`enactment_preflight(head, frame)`). Co-submitted request evidence cannot reach it: the ordinary path passes the held
`support`, not a trial. The check runs only `if frame.exists`, so a structural or freeze no-frame is never recoded as
`ENACTMENT_CUTOVER` (T28 asserts its absence). `ENACTMENT_MISSING` is partitioned by `proof.subject not in
frame.cutovers` on the mode-inheritance systems. `ENACTMENT_CUTOVER` is in `REASONS` and not in `MERIT_CODES`
(`checks.py`; Codex's merit mutant is detected). Held.

**Trial exclusion and salvage (R8/T18).** `change` is set to `None` whenever `ENACTMENT_CUTOVER` is present, also
when `inherits_modes` is empty, before `Currency`/`authorized`/the trial see it. The claimed-discharge trial is also
skipped under the wait (`cutover_wait`). Never-lost salvage still goes through the existing head-read
`authorized(..., never_lost)` route. I reran Codex's `trial_on_cutover_failure` mutant: it is detected, but as an
error (the trial fold raises `Undecidable: ... ENACTMENT_CUTOVER missing [('s1', (3,))]`), not by T18's
LEGACY-trial assertion. Held, with the replay fold as a second line of defence (N6).

**Fold placement (R9/T19).** `History._fold` calls `integration_effect` only for `ssds-rules/4`, an `ADMISSION`,
`ACCEPT` and a truthy `integrates`. A subject-cutover lifecycle record has no `mode` field, so the `LIFECYCLE`
branch never folds it. The effect is overlaid as a copied table (`{**mode, **cutover_modes}`), so `_modes[k-1]` is
immutable. `integrates` is registered on equal commits too, so tenure (`State.tenure`, from the mode signature per
position) and `binds_tenure` resolve to the actual `k`. Every subject in `frame.cutovers` is validated, then all
are applied together or `Undecidable` is raised (atomic; T21 checks two subjects cold and warm). The effect is
validated on `State(k-1)` with the exact Y, `base_commit == head(k-1)` and every `integration_fields` value. Failure
raises `Undecidable` at `k`, and the constructor's loop keeps the earlier prefix queryable (T23, T28 replay). There
is no Admission import in derivation (`cutover.py`, `history.py`, `items.py`). Held.
- Codex mutant rerun, `fold_at_record`: **detected** (T10/T19 fails by assertion).
- **My mutant `fold_at_records_only_accept`.** It is the weakest boundary: any `ACCEPT`, records-only included,
  folds a pending fully qualified cutover, bypassing the identity check. It is **detected by assertion** at exactly
  that boundary. T15/T19's equal-commit records-only ACCEPT shows `({'mode': 'NATIVE', ...}, 8) != (LEGACY, 0)`, and
  T10/T19 also fails.

**Guard replacement order and caches (R8-R10).** The admission guard and the readback guard are replaced in the same
commit (`224ab265`) as the integration, replay, cold/checkpoint parity and trial tests. `DERIVATION_VERSION` is
`ssds-derivation/6`. T22 rejects tampered `/4` and `/5` keys and checks parity of every historical observable at
four checkpoint positions. `test_gate_lift_l7b` pins `/6`. Held, with one caveat about intermediate commits (N8).

**F1 and old systems (R12).** The diff does not touch `_BOUNDARY_KINDS`, compositions, the CLI or genesis.
`cutover.records` returns `()` off `ssds-rules/4`, so conditions, staged forms, the Dispatcher wait and
`integration_effect` are inert on `/1`-`/3`. `items._integrated_changes` keeps the revision rule off `/4`. The
`legality.py` change affects only requests for which `task_workflow` returns a framed workflow. That is
`cutover_workflow`, `/4` only; elsewhere `task_workflow` returns `self`, so `admitted_w is w`. The cache-version bump
rebuilds real-shadow checkpoints; R12 allows this. Held.

**N1 of 7a slice 4 (`_one_request`/Legality).** `Legality._workflow(head)` now returns the held admitted Workflow;
the task/frame Workflow stays `self.w` for envelope and obligation checks. Both `_one_request` Legality instances now
receive `request=`. The test `test_frame_request_keeps_admitted_judgments_at_held_workflow` and Codex's mutant cover
it. Held.

**Deferred cells.** All four positive cells are `expectedFailure`, and each has an ordinary companion test asserting
today's refusal and no effect:
- `test_t16_gate_refusal_premise_and_wait` covers D1 and D2: gate `SCHEMA_UNSUPPORTED`, `gates` unmet, integration
  REJECT, LEGACY, tenure/ref unchanged.
- `test_t21_gate_refusal_premise_and_wait` covers two gates for two subjects.
- `test_plan_write_refusal_premise` covers PLAN.

A broken setup therefore cannot hide inside an expected failure: the companion shares the setup and would fail as
an ordinary test. Nothing silently passes. The thinness of the positive cells is N7.

**Corrections from the PLAN check.**
- **Correction 1 (narrow to PLAN) was not adopted. I judge that acceptable fail-closed.** The governing resume
  handoff explicitly kept "PLAN (and any other non-D1-D4 subject)" in today's refusal. The corrections file says
  they were owed *after* the run, so Codex did not have them. EVIDENCE_RECORD and GENERATED keep 7a-R8's
  `SCHEMA_UNSUPPORTED` at Admission (no `integrates`, pending and tenure unchanged) and at replay (cold and warm).
  The Dispatcher keeps its `enactment` wait (`build_scope` tests, and Codex's guard-removal mutant). It is narrower
  than the detailing and SD-256 contemplate, not wider. It leaves an unbuilt obligation (N1).
- **Correction 2 met.** The ordinary test pins:
  - six true conditions;
  - the exact isolated code set `{AUTH_WRITE_SCOPE, CONFORMANCE_FAILED}`;
  - the full request set `{AUTH_WRITE_SCOPE, CONFORMANCE_FAILED, OBLIGATION_PREDICATE_UNMET}`;
  - the write set `{plan.work, plan.work.item, plan.work.objective}`;
  - unchanged mode, tenure and ref, and `integrates` null.

  No widened-scope variant is used as a premise.
- **Correction 3 met in substance.** The docstring says "owner reconciliation owed", and the report calls it "a
  decision issue, not merely a missing gate producer". One generic sentence in the report ("turn the relevant
  expected-failure cell into an unexpected success") still reads as if it applies to PLAN. At L10 PLAN should read
  "decision pending (option A/B/C)".
- **Correction 4 met.** `test_mode_only_d3_needs_subject_write_scope` (empty write scope gives `AUTH_WRITE_SCOPE`,
  no effect) and `test_nested_plan_is_not_written_by_enclosing_d3_cutover` (the nested PLAN is not in the write set
  and its mode/tenure are unchanged after the D3 cutover integrates).

**Changed existing expectations.** I checked all seven assertion literals against the diff. Each is owned by R8,
R10 or T23 as Codex lists them. The diff also adds `self.review()` to two existing 7a tests, a setup change. It
isolates the pure wait from an owed ordinary review rather than masking it (R8's isolated-failure control), and
Codex discloses it. The step-4e fake gains the real `cutovers={}` invariant for `enactment=None`. No expectation was
weakened.

## Notes

- **N1 (scope; for the handoff author / L10).** EVIDENCE_SPEC, EVIDENCE_RECORD and GENERATED cutovers stay staged.
  `cutover.staged_integrations` is a temporary build boundary. It must not become a durable eligibility rule.
  7b-i is not closed for those kinds: SD-256's explicit-key route works only as far as condition 1. Either hand
  correction 1 to a bounded follow-up or record the deferral at L10 with its owner.
- **N2 (PLAN refusal composition).** The pinned PLAN refusal is co-caused by `CONFORMANCE_FAILED`: the code comment
  calls it a "nonconforming mode-only output". Both `AUTH_WRITE_SCOPE` and `CONFORMANCE_FAILED` are `MERIT_CODES`,
  yet the observed entry has `integrates` null. That is today's behaviour and is pinned. If option A is chosen, the
  mode-only PLAN conformance failure needs its own owner as well as the §13.2 exception. Add this to Q10's
  materials.
- **N3 (`items._integrated_changes`).** For `/4` this widens `out(o)`/`subjects` from revision changes to the
  effect-keyed `write_set` for every integration, not only cutovers. It supports Manual §1.2, the deletion mutant
  discriminates it, it is fixture-only and Codex discloses it. But `items.py` is outside the detailing's slice-2 file
  list, and the change alters declaration- or membership-only outputs of ordinary `/4` integrations. Record it as a
  D4 reading at L9g/L10.
- **N4 (one-request path, defence in depth).** In `_one_request`, `premise_frame = integration_frame(candidate, held,
  head)`. That is always a string there (`REF_TRANSFORMATION`), because X is submitted by the request itself, so the
  cutover check is skipped silently. Today this is unreachable: a cutover record needs an admitted producing result
  bound to an accepted AUTHOR or MIGRATE item (`cutover.transition_problems`). Principal and human-carrier results on
  this path are new and unbound. If it ever became reachable, the trial fold would raise `Undecidable` rather than
  refuse. A fail-closed code when `frame.cutovers` is non-empty but `premise_frame` is not a Frame would make this
  explicit. Not required now.
- **N5 (conditions 5/6).** Both are the single value `acting = frame.exists and frame.cutovers.get(subject) == fact`.
  Inside the `frame.exists` guard they are always true for an own admitted record, so Codex's two survivors are
  equivalent mutants under reachable states, as disclosed. This matches R7: the signed own record is conditions 5
  and 6.
- **N6 (error-based detections).** Skipped conditions 1-4, trial-on-failure and the prospective-policy mutant are
  caught when the trial or replay fold raises `Undecidable`. An Admission defect there would crash the request rather
  than record a refusal. The unmutated build's T2/T8/T17/T21/T27 assert `ENACTMENT_CUTOVER` at the real owner, so
  this is redundancy, not a gap.
- **N7 (positive gate cells).** The three SD-257 positive cells assert only gate admission and a successful
  `publish_change`. When 7b-0 lands and the markers are removed, add native mode, tenure `k`, `binds_tenure` and the
  gate's run binding, so the cell is a real positive.
- **N8 (intermediate commits).** `224ab265` briefly opened non-D1-D4 integration (the scope spill repaired in
  `1519e44d`). `test_phase_f_step4e` failed from `224ab265` until `64c0a599`. Integrate the tip as one unit; do not
  cherry-pick or bisect onto `224ab265`/`bed7e4b5` as a qualified state.
- **N9 (claim evaluation under the wait).** Under `ENACTMENT_CUTOVER` the post-integration claimed-predicate trial is
  skipped (`after=None`), so an independent predicate failure surfaces only on a later request. This is consistent
  with R8's pure wait and T17's exact `{ENACTMENT_CUTOVER}`. It is a D4 choice without explicit detailing text;
  mention it with R8's L10 disclosures.

## Merge report

`codex/b12-repairs` is **not a branch in the main repository**. Its in-progress bundle exists:
`scratch-l9-2026-11-20/b12-repairs/codex-b12-repairs.bundle`, head `683d39e4`, three commits over `bc9b8dc7`. Its
own full-suite run was still running when I copied it at about 21:53, so it is not that run's delivered candidate.
In a separate clone (`scratchpad/merge-trial-s23-b12`):
- `git merge --no-commit --no-ff` of `683d39e4` into `687da9a3` gave **no conflicts**. `admission/engine.py` and
  `derivation/__init__.py` auto-merged, and `git diff --check` is clean.
- Semantically, b12's `/4` GATE_DECISION REJECT salvage lives in `admit`'s ACCEPT-salvage block, on its own REJECT
  trial, which never folds an integration. It looks up NATIVE subjects across historical states, so subjects made
  NATIVE by a cutover qualify from `k`. That is consistent; I found no interaction with `integration_codes` or the
  trial exclusion.
- Focused modules on the merged tree, one job, load 17-21:
  - `test_b12_gate_salvage`: 18 OK;
  - `test_phase_g_7bi_integration`: 21 OK, expected failures=1;
  - `test_phase_g_7bi_consumers`: 7 OK, expected failures=3;
  - `test_gate_lift_f_w2`: 15 OK.
- The merged tree's full suite was **not run**. Re-check when the final b12 candidate is delivered.

## Executed evidence (all on `687da9a3`, my clone)

| Check | Result | Receipt (`review-s23/`) |
|---|---|---|
| `git diff --check bc9b8dc7..687da9a3` | clean | — |
| Full SSDS suite, `SSDS_JOBS=2`, load 8.5 at start | **223/223 module files OK, 0 FAIL** (21:51-22:44) | `full-suite-687da9a3.txt` (sha256 `e97f6b73…`) |
| Mutants, sequential, one job, copies inheriting `os.environ`, after the suite | `noop` OK (3 tests); `trial_on_cutover_failure` detected (error); `fold_at_record` detected (assertion); own `fold_at_records_only_accept` detected (2 assertion failures) | `run_review_mutants.py`, `review-mutants.json`, `mutant-*.log` |
| Merge trial focused modules | as above | `merge-*.log` |

Reused, not rerun, with applicability: Codex's protocol suite (435 OK, skipped=3), Core (395 OK), snapshots,
models, retained-fixture replay (nine histories, 36 cache checks), the other 19 mutants, and test discovery
(4,215 cases, seven expected-failure methods). Product source is byte-identical from `1519e44d` to the tip, which
I confirmed from the commit stats. They are implementer evidence, not mine.

## Not examined

- The protocol suite, Core, snapshots, models and the 42 retained 7a artifacts: not rerun.
- Fixture rebuild receipts: not re-verified by hash.
- The individual T1-T15/T27 condition-predicate cells beyond the reading above.
- `_cutover4_integration_fixture.py`'s publisher composition in detail.
- The compatibility tests' parser contents (T24/T26), beyond their names and Codex's receipts.
- Repair 2's `structural._freeze` internals, except through T28.
- Whether the PLAN `CONFORMANCE_FAILED` cause is intrinsic.
- The merged tree's full suite, and b12's own correctness (another review owns it).
- Native issue trackers (no network).

## Required answers

- **Material findings:** No blocker and no new SERIOUS CHALLENGE. The notes are N1-N9 above:
  - non-D1-D4 kinds staged and unbuilt;
  - the PLAN refusal co-caused by `CONFORMANCE_FAILED`;
  - `items.py` widens `/4` outputs for all integrations;
  - an unreachable silent skip on the one-request path;
  - equivalent condition-5/6 mutants;
  - error-based detections;
  - thin positive gate cells;
  - non-green intermediate commits;
  - the claim skip under the wait.

  No scientific findings. I launched no agents. My tools were the test runner, the mutant driver and git.
- **Realized results or gate evidence:** No realized scientific results. I ran and reviewed synthetic engineering
  test results (the full suite, four mutants, merged-tree modules). They are Review evidence for the integration
  decision, not scientific gate evidence.
  - Null envelope, examined: the source diff (7 production files); the new and changed tests for T10, T15-T19,
    T21-T23, T25 and T28, the PLAN and build-scope tests and the deferred cells; the guard/replay/cache path; F1
    reachability; and the b12 merge.
  - Not examined: the items under "Not examined".
  - Materiality basis: whether a cutover can take effect anywhere other than its qualified integrating ACCEPT, or
    leak into a trial, an old system or the real shadow ledger.
- **Variants:**
  - Four executable mutant copies: one no-op, two reruns of Codex's mutants and one of my own. Plus one merge-trial
    tree. No parameter or data variants; nothing was changed after seeing results.
  - Selection criterion: the brief's named boundaries and the weakest fold boundary I identified (records-only ACCEPT
    at equal commit). Data: the repository's synthetic fixtures, reused across all copies; there is no held-out data.
  - Lineage: single run, nothing delegated or resumed. Codex's 23 mutants and its development variants are its own
    lineage; I did not add them here.
