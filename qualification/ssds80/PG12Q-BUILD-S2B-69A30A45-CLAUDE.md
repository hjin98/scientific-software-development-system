(Saved by the coordinator from the building subagent's final message; content as reported.)

# PG12-Q step 2, slice 2b: build report (Claude-family D4 builder, governing SSDP 7.2.1)

I built the Q13 and Q14 rows. There is no SERIOUS CHALLENGE and no confirmed product defect. Three of the new tests fail, and each is held as a labeled `expectedFailure` cell, which brings the module's expected-failure count to 5 and the repository's to **21** (it was 18). Nothing under `orchestrator/src/` changed. The affected regression passes: 28 modules, at most 2 jobs.

**Branch and bundle:** the branch is `claude/pg12q-build` in my own clone at `/tmp/claude-1000/-home-samjin-agent-skills-scientific-software-development-system/b40e5782-cd76-4a02-a1d4-96922b498644/scratchpad/pg12q-s2b`. I confirmed it started at `7183008a` and added two commits:
- `5e7dbef8`: Q14.
- `69a30a45`: Q13.

Both are authored `hjin98 <86921078+hjin98@users.noreply.github.com>` with the Claude trailer. Each was bundled straight away to `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/claude-pg12q-build.bundle` (range `594cb7db..claude/pg12q-build`, head `69a30a45`, sha256 `74b2a699…4f07`). `git bundle verify` says it is okay.

**Boundaries kept:**
- The src tree is `bff77a6a` at both ends.
- Earlier slices' tests are untouched. The only lines deleted are widened imports, and `assertRaises…` lines that gained `as caught` or a stronger assertion; every original assertion is kept.
- No commit to the main repository, no push, no network, no real ledger, no full suite.
- At most 2 jobs; load stayed below 1.8. Mutants ran serially.

## Findings

1. **F-Q14-32: the table's literal value is incomplete.**
   - Owner: the L9g.2Q detail owner for row 14.32, with `admission/currency.py`.
   - The table expects an import citing a superseded consultation to give `(False, ("REF_RECORD",))`.
   - Observed: `(False, ("REF_RECORD", "STALE_BASIS"))`. The import's `on_record` basis entry names a record that is no longer current, so the currency check refuses it as well.
   - The governed claim holds and is asserted: the import is refused, `REF_RECORD` is present, and `valid(model)` is F.
   - Finding cell: `test_gate_lift_l9g_group7::Section20Findings::test_14_32_superseded_import_is_refused_ref_record_alone`.
   - Row 14.77 behaves the same way: a later import citing the retired-superseded consultation gives `(REF_RECORD, STALE_BASIS)`. Since 14.77 names only "refused REF_RECORD", I assert membership there and added no extra cell.

2. **F-Q13-E2: the table's literal value differs.**
   - Owner: the L9g.2Q detail owner for row E-2. What P would be stays with SC-G2/SD-125.
   - The table expects the NATIVE consumer's acceptance (basis `validity(code)`, `code` LEGACY with no import) to be admitted with `current == F`.
   - Observed: Admission refuses it `STALE_BASIS`, so it never enters the ledger. `valid(code) == F` holds.
   - The characterization test pins the refusal.
   - Finding cell: `Section19Findings::test_e_2_native_consumer_is_admitted_and_non_current`.

3. **F-Q13-NOFRAME: the same literal is wrong in four rows (E-5, F-3, H-4, H-12).**
   - Owner: the L9g.2Q detail owner, with `dispatcher.requests.integration_due` and I6 (3a).
   - The table expects `due().unmet == ("frame",)` for a submitted carrier with no frame.
   - Observed in all four rows: `("pending", "frame")`. The carrier ends at its admission for want of a frame, so `Items.pending` is None.
   - The findings themselves, `frame.exists is False`, and `"frame" in unmet` are asserted.
   - Finding cell: `Section19Findings::test_no_frame_carriers_wait_on_the_frame_alone`, with four subtests.

4. **B-15's precondition fails, and the table's own fallback applies.** Fixture genesis refuses the open source mode with `("LEGACY mode of code names no protocol p",)`. That refusal is pinned as the receipt, and B-16's `UnmovedKinds` stub stays LIMITED, as the table says.

5. **14.159's code is observed but not pinned.** The observed code is `AUTH_ROLE_KIND`. The table says the expected value is undetermined and returns to the L8h owner (R178), so the test is unchanged.

6. **Test-side construction fixes made before any expectation was judged** (the account literals were kept unless real Admission differed):

| Row | Problem | Fix |
|---|---|---|
| B-18 | `lifecycle_message` reads the chain | Sign before mocking |
| C-1 | `REF_BASE` from a stale base | Base the request at the observed head |
| D-2 | The observation request gives `REF_BASE` | Use the `Adopting.foreign` pattern, which asserts only that the finding record is admitted |
| F-7 | `applicable()` needs the frame from the same History | Derive the frame from that History |
| F-1, F-4 | `ref()` read before any integration ref exists | Call `set_ref()` first |
| 14.37 | `OBLIGATION_RESULT_MISSING` (C11/SD-159) appears when no result is carried | Carry the task's own TASK_RESULT; the no-result variant is pinned as a subtest |
| H-4 `descendant_only` | The literal construction overlaps s3 (`STRUCT_SIBLING_OVERLAP`) | Keep `pkg/sub/v.py` with p |

## What was built, per row

New code is in `orchestrator/tests/ssds/test_gate_lift_l9g_group7.py`. The module has 79 tests, all OK, with 5 expected failures (2 from slice 2a, 3 new).

**Q14 (class `Section20`)**
- `test_8a_pin_identity_per_member_and_form` (14.13): 11 member changes, the 6 form pairs, the derived-triple leg, and the member-order and tree-change controls.
- `test_8a_genesis_secret_pin_refused_end_to_end` (14.16): leaked, clean and tree_only.
- `test_8a_dispatcher_lists_then_refuses_external_read` (14.24), on fixture `ExternalReadRuns`: the exec_dependency case and its control.
- `test_8c_ii_import_citing_unusable_consultation_refused` (14.31–14.33).
- `test_8c_ii_non_human_import_refused_at_admission` (14.35–14.37).
- `test_8c_ii_outside_standing_set_refused_with_code` (14.53–14.54), with an exact-standing control.
- `test_8d_real_fork_and_retired_chains` (14.76–14.77): a real TEAM fork and a real retirement.
- `test_8d_no_high_water_mark_written` (14.78).

**Q14 strengthened in place**
- `test_phase_g_step8c_ii`:
  - 14.44: `STALE_BASIS`.
  - 14.52: `REF_RECORD`.
  - 14.57: both set-up dispatches asserted.
  - 14.60: `REF_TRANSFORMATION`.
- `test_phase_g_step8d::Reading` (14.64): `of == pinned` and `newer == the producer triple`.
- 14.15 names no strengthening, so it is unchanged.
- The INTEGRITY_HALT real-chain gap (table note 6) is disclosed only.

**Q13, new classes**
- `Section19ModeObject`: A-2 (with the `closed_legacy` control) and A-3.
- `Section19Transitions`:
  - `test_each_gr29_refusal_names_its_reason`: B-1..B-11, exact messages, entries and modes unchanged.
  - `test_unmoved_kinds_on_signed_ledgers`: B-12..B-15, with B-13 as the policy case.
- `Section19Guard`: B-17.
- `Section19Refinement`: C-1.
- `Section19Proposals`: D-2 and D-3.
- `Section19Exclusions`: E-2.
- `Section19L8i`: E-5, F-1 (with its review control), F-2, F-3, F-4 (×3 statuses), F-6 (×3), F-7 (×2) and F-8.
- `Section19L8j`: G-1 (×2), G-2, G-3 and G-4. G-4's policy adoption is appended below Admission, following the l8c pattern.
- `Section19L8k`:
  - H-1 and H-2 (nested governed subject);
  - H-3 (one_of_two, both, joint_release);
  - H-4;
  - H-5 (signed `/3` NATIVE refusals);
  - H-6;
  - H-7 (3×2×2 = 12 subtests);
  - H-8 (`Nested3`);
  - H-9 (the `TwoOwners` two-human discriminator, six legs);
  - H-11.
- `Section19Freeze`: I-2, I-3, I-4 (`/1`, 3 statuses × 3 directions), I-5 (`Subject2`, `/2`), and I-6/I-7.

**Q13 strengthened in place**
- `test_phase_g_step6`:
  - A-1: an exact single-element list.
  - B-18: no state read, checked with mocks.
  - B-19: an AST keyword scan.
  - B-20: the literal `observe_only`.
  - D-1: the composed `shadow_boundary` with an unbounded control.
- `test_gate_lift_gr29_freeze`:
  - I-1: the exact `FREEZE_SOURCE` message.
  - I-8: whole-state `Consequences.snapshot` equality from both checkpoints.
- `test_gate_lift_gr29_freeze_pre3` (B-21): tenure unchanged, and the exact message.
- `test_gate_lift_l8k_unit_transition`:
  - H-10: `move_approval_code is None`, plus a new `second_only` method.
  - H-12: the finding's code, unit and detail, no frame, and `"frame" in unmet`, in the three replacement tests.

**Left as the account says:**
- BLOCKED: E-1, E-4, E-6, F-5, F-9, G-5, 14.23, and the explicit admitted-frame rule.
- LIMITED or kept as stubs: B-16, C-2, E-3.
- The settled AMEND rows.

## Mutants

Each ran serially in its own `orchestrator/` copy, with the no-op first.

| Mutant | Change | Killed by | Survived |
|---|---|---|---|
| M0 | no-op | — | both new tests |
| MQ14 | `named != standing` → `not standing ⊆ named` (`authorize._external_codes`, "and only those" dropped) | the new 14.53 test: `(True, ())` instead of `AUTH_SUPERSEDES` | `step8c_ii::Supersession` (all 4) and `TwoExternal::test_the_standing_set_is_the_triples_own` |
| MB | the NATIVE edge refused under the UNCLASSIFIED reason (`subject_mode_problems`) | the new B test (from_native, to_native) | the old `ModeTransition::test_the_refusals` and the `UnmovedKinds` stubs |

## Checks
- New and changed tests pass, except the 3 labeled cells. `tools/p_findings.py` confirms each fails for its stated reason: 3 expected failures, no unexpected successes.
- Affected regression, 2 jobs, 28 modules, all OK. That covers every module I touched, `test_phase_g_step6`, every `test_phase_g_step8*`, all the L8g/L8h/L8i/L8j/L8k/L9b and GR29 modules, the group-7 module, and the borrowed-fixture modules `test_phase_f_step7a`, `test_phase_f_step7c`, `test_phase_f_step9d_iii` and `test_phase_f_step9f_ii_iii`. The only skip is the one `test_phase_f_step9f_ii_iii` already reports.
- `git diff --check 594cb7db..HEAD` is clean, and no file under `orchestrator/src/` changed.

## Evidence

Everything is under `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/l9g-account/pg12q-evidence/s2b/`:
- `tools/`: the mutant runner, the 2-job regression script, and the probes.
- `mutants/`: `SUMMARY.tsv`, plus a diff and a log per run.
- `regression/`: `SUMMARY.tsv` and a log per module.
- `probes/observed.log`.

## Deviations
- H-10's `second_only` is its own method, because it needs a fresh `setUp`.
- I-4 also covers BLOCKED in the L→U and L→L′ directions. On `/2`, I-5 uses establish/snapshot.
- F-6 re-implements `assert_no_unique_source` locally, so the mixed-mode case can assert that the modes differ.
- 14.24's fixture is the module-level class `ExternalReadRuns`. Fixture classes in the module have their inherited tests disabled, and none is collected (I checked the loader).

## Not done
- Q16 and the RP replay.
- The full suite.
- R8's shadow-boundary record (not run, as in the earlier slices).

## Required answers

1. **Material findings:**
   - F-Q14-32 (with the same mechanism at 14.77), F-Q13-E2 and F-Q13-NOFRAME (E-5, F-3, H-4, H-12).
   - The expected-failure count moving 18 → 21.
   - The B-15 genesis refusal.
   - 14.159's observed code, `AUTH_ROLE_KIND`, unpinned.
   - The existing Supersession receipts and the old 6b refusals test do not discriminate MQ14 or MB.

   I launched no agents. The only tools were my own probes, mutant runs and regression runs.

2. **Realized results / gate evidence: yes.** I produced and ran engineering qualification tests and prepared PG12-Q step-2 evidence. None of it is a scientific result.
   - Examined: the Q13 and Q14 rows listed above, at fixture level on signed scratch ledgers (`/1`, `/2`, `/3`), Scenario chains and helpers, at their real owners.
   - Not examined:
     - Q16 and the RP replay;
     - the full suite;
     - real ledgers and G2/G3/G4;
     - the BLOCKED rows;
     - P semantics (SC-G2);
     - INTEGRITY_HALT on a real chain;
     - security and performance;
     - mutation coverage beyond three mutants;
     - full reason sets where only membership is asserted (14.77; E-5, F-3, H-4, H-12 unmet).

3. **Variants: test-construction, probe and mutant variants only. No analysis or model variants.**
   - **Changes made after seeing results: 11**, all on scratch fixtures, with no held-out data. The selection criterion was to realize the account's case at its real owner without changing any owner expectation; where a difference persisted, the table's value is kept in a finding cell.
     - The 7 construction fixes in finding 6.
     - The B-15 fallback.
     - Splitting three governed-claim / finding-cell pairs (14.32, E-2, NOFRAME, including the H-12 relaxation in `test_gate_lift_l8k_unit_transition`).
   - **Probes: 7 scripts**, each run once.
   - **Mutants: 3**, one run each.
   - **Lineage:** this single session, building on slices 1 and 2a's branch and patterns. No delegated or resumed work.
