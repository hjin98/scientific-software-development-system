<!-- Verbatim record, saved by Claude for plan revision 234, from scratch-l9-2026-11-20/7b0-slice2/2B-BUILD-REPORT-CLAUDE.md (trailing whitespace stripped). -->
# Slice 2b build report (Claude Opus 5.5, implementer; governing SSDP 7.2.1)

- **Final commit:** `92d8cf5b1aa4acf3d3372f6d8ab15d6dd0b34206` on `claude/2b-build` (base `e0733d13`), bundled in `claude-2b-build.bundle`. Not pushed.
- **Both fixture ACCEPT stops are lifted together**, on activated schema-2 `ssds-rules/4` only. F1 is unchanged.
- **Not complete:** the two T9/T24 third-exit cells (D1, D2) cannot pass under accepted text. See the challenge first.
- **A cross-family review and a full suite are owed.** I ran focused modules only.

## SERIOUS CHALLENGE: an UNQUALIFIED gate is impossible on content of unknown authorship (extends SC-7B0S2-W1)

- A coverage witness must be an agent's task result, independent of the subject's authors (catalogue §13.5 as built).
- Manual §5.10 (b) gives genesis baselines, absorbed pushes and **restores** unknown authors. Manual §5.10 (f) says an agent is
  never independent of unknown authors. A human submits no task result.
- So no witness exists there in any domain, and UNQUALIFIED is always refused `OBLIGATION_GATE_COVERAGE`.
- **What it breaks:**
  - A cutover that keeps a legacy baseline's bytes cannot pass its gate.
  - After a fence, the D1/D2 third exit (SD-252; 7b-iv T9/T24) cannot become valid `T`.
- **It matters for Q41.** W1's options A and C add another agent review, so neither helps here. Option B (a human coverage
  statement) would. This is separate from W1's timing problem.
- **Evidence, on signed histories:**
  - `test_gate_slice2b.Admitted.test_w1_content_of_unknown_authors_has_no_witness`
  - `test_phase_g_7biv_fence.GateBound.test_t9_t24_third_exit_gate_fails_closed_sc_7b0s2_w1` (D1 and D2)
  - In a probe, a third exit onto bytes an agent had written in an earlier tenure also had no witness: the restore itself adds
    the unknown author. No decision was submitted there.
- I built no way around it and did not widen the witness rule.

## Owed cells

Tests are in `orchestrator/tests/ssds/test_gate_slice2b.py` unless another module is named.

| Cell | Test | Status |
|---|---|---|
| R43-1 | `Repeatable.test_r43_1_a11_…`, `…_an_unrelated_append_…` | passing |
| R43-2 | `Evidence`: unavailable, disputed, stale and failing, each alone, with complete coverage; the real Executor in the frame | passing |
| R43-3, A09 positive U | `Repeatable.test_a09_five_classes_…`, `…_carried_roots_…` | passing |
| R43-4 | `Repeatable.test_a09_conflict_…`, `…_carried_roots_…`; `Admitted.test_r43_4_…` | passing |
| R43-7 | `Evidence.test_r43_7_…`; `BASIS_MINIMUM` beside `REF_GATE_SHOWING`; `Admitted.test_g17_…`; `VersionAndShape` (earlier module) | passing |
| A11 fresh U, fresh Q | `Repeatable.test_r43_1_a11_…` | passing |
| A12 old-version core | `Admitted.test_a12_…` | passing; the core was prepared with the version constant patched to `/26`, and submission was unpatched |
| G14 positive histories | `assert_replays` after Q, and after U with human dispositions; cold and checkpoint | passing |
| N1, N2 | `test_gate_source_slice2_controls` | passing (existing tests, rerun after the lift) |
| N3 | `test_gate_producer_slice1`, `test_b12_gate_salvage` | passing (existing) |
| N4 | `Admitted.test_n4_…`, `Unactivated.test_n4_g18_…`, `Prepared.test_g18_…` | passing |
| N5 | `Admitted.test_g02_g12_…`: preview refused on ACCEPT, admitted on REJECT | passing |
| N6 | `test_gate_core_slice2.References.test_a12_…` (measurements printed, no threshold) | passing (existing) |
| N7 | every positive uses the real `prepare`; the preview stays only in refusal companions | passing; slice 3's seven cells still use the old fixture |
| G01 Q and U | `Native`, `NativeD2`, `Repeatable` (D3) | passing; D4 not run in a frame |
| G02, G12 | `Admitted.test_g02_g12_…` and existing A10 cells | passing |
| G03 | `Admitted.test_g03_…`, `OneHolder` | passing; a holder who is a *recorded* author not exercised |
| G04, G05 | `Admitted.test_g01q_g04_g05_…`, `Repeatable.test_g05_g09_…` | passing |
| G06 | `Admitted.test_g06_…` (two), two supports in `Evidence` | passing |
| G07 | `Native.test_g01u_…`, `Native.test_g07_…` | passing; loss-withheld and wrong-revision assessments not exercised |
| G08 | `Enactments`, T8 | passing |
| G09 | `Repeatable.test_g05_g09_…`, `…_standing_reject_…`; holder removal in the existing slice 1 test | passing |
| G10 | further decisions, in-cone and unrelated reports, unmet Q claim | passing; a U discharge *claim* and its duplicate not reached |
| G11 | `Settlement` | passing |
| G13, G15, G17 | `Admitted.test_g13_…`, `test_g15_…`, `test_g17_…` | passing |
| G16 | producer and run discriminators in `Native` and T8 | passing here; consumer receipts are slice 3's |
| G18 | activated and unactivated cells; existing `/1`-`/3` controls | passing |
| iv-r T8, D1 and D2 | `test_phase_g_7biv_recutover.GateBound` | **passing**, `expectedFailure` removed |
| iv-f T9/T24, D1 and D2 | `test_phase_g_7biv_fence.GateBound` | **not passing**: challenge above. The `self.fail` stage is replaced by the full trajectory; `expectedFailure` stays; a normal companion pins the refusal |
| W1 case 1 (author-assessed) | `AuthorAssessed` | waiting on W1; fails closed `OBLIGATION_GATE_COVERAGE` |
| W1 case 2 (after the acceptance) | `Native.test_w1_…` | waiting on W1; fails closed `OBLIGATION_GATE_COVERAGE` |

## Decisions to review

1. **Further decisions need a gate that is already answered.** Prepare and reconstruction found a gate only while it was owed, so
   nobody could decide again after a Q or U. `Workflow.required_gate` now reads it from policy.
2. **Evidence obligations are citable.** The source population lists them, but Admission refused a witness citing one
   (`REF_OBLIGATION`). Coverage could never be complete once an assessment existed. Admission now accepts the ones admitted
   assessments name.
3. **Failing evidence now excludes U.** Required evidence with a counting failure and no pass was not excluded: I saw a signed U
   admitted and the gate discharged. I read it as disputed (catalogue §5.5, `undisputed < T`). §16.6 does not name it, so check this.
4. **Refused gate decisions keep their record bytes** when an S-43 code refuses them. The offending sources are derived again from the
   preceding prefix, not stored.
5. **A core with another declared format** gets `SCHEMA_UNSUPPORTED`. A core with no format gets `REF_OBJECT`.
6. **The `/4` gate brief text changed before activation too**, as N4 requires. `/1`-`/3` text is unchanged.
7. **`DERIVATION_VERSION` stays `/27`:** no derived state or core projection changed.
8. **T8's first cutover writes new bytes**, because the genesis bytes have unknown authors. Its second cutover is still unchanged.

## Other findings, not repaired

- An item may declare a gate that policy does not require. Nothing can decide it, so the item cannot integrate. Same before this build.
- An ordinary item on a LEGACY subject in a gated domain stopped at `gates`. Only a NATIVE subject's gate can be decided. Seen once
  in a probe, not investigated.

## Mutants

15 run, 14 killed. The survivor removes the schema condition in `gated`; `validate` refuses the same record first, so it is a second
stop. Killed: holder check, preview marker, schema condition in `validate`, empty qualifying list, step-2 diagnostics, answered-gate
lookup, evidence-obligation citation, failing evidence, kept refusal bytes, brief text, prepare at schema 1, U exclusions removed, U
exclusions applied to Q, F1's kind set grown.

## Older tests changed

| Test | Change and reason |
|---|---|
| `test_gate_core_slice2…test_a10_g12_…` | ACCEPT after a REJECT: `SCHEMA_UNSUPPORTED` → `REF_GATE_SHOWING` (the stop is lifted; A14 makes the REJECT a source) |
| `test_gate_codes_slice2…test_a09_five_classes_…` | placeholder core: `SCHEMA_UNSUPPORTED` → `REF_OBJECT` (the stop is lifted) |
| `test_gate_source_resume_lifecycle…test_a03_…` | **already failing at `e0733d13`**; two answers now expect SD-290's refusals (detailing §12.2) |
| `test_gate_producer_slice1_trajectories` | `prepare_gate_reject` renamed `prepare_gate_decision` |
| `_fixtures.record` and `entry` | build at a settable schema, default 1 |

## Checks run

- The last broad run had 359 tests: 1 failure, 1 error, 9 expected failures. The failure is the `test_a03` row above. The error was
  mine (`gated` read a test double). Both are repaired and their tests rerun. I did not rerun the whole set afterwards.
- Layout and fitness (21 tests) passed in that run.
- The nine expected failures are slice 3's seven cells and the two third-exit cells.

## Required answers

1. **Findings:** the challenge, decisions 1 to 3, the two findings above and the `test_a03` failure. No agents were launched.
2. **Realized results or gate evidence:** software test results only, on signed scratch ledgers. No scientific result and no evidence for
   a human scientific gate. *Examined:* the cells above. *Not examined:* the full suite, model checks, protocol suites, real ledgers,
   slice 3's consumers, production scale, A07's stakeholder leg, R117 and end-10 N1. Materiality: could it grant
   unsupported relief, hide a failed check or falsely close a cell.
3. **Variants:** yes.
   - 15 mutants, each one edit, plus the unmutated code.
   - The T8 fixture has two versions. The first kept genesis bytes and was refused; I changed it after seeing that.
   - The third exit has two versions, with agent-written and with genesis bytes. Neither had a witness; the simpler one is kept.
   - `gate_exclusions` changed after a probe showed the failing-evidence case.
   - Selection: accepted text, then passing signed tests. No held-out data. All work is in this one session.
