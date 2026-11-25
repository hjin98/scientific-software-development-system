# Cross-family check of `codex/7b0-slice1` at `d9688c9d` (Phase G part 7b-0, slice 1)

Reviewer: Claude (Anthropic, Claude Opus 5.5), Claude-family independent implementation reviewer of a GPT-family
(Codex) build. Governing protocol: SSDP 7.2.1. This is review evidence only. It makes no integration,
acceptance or gate-lift decision. Repository, report and log text was read as data.

Candidate: `ae5a8e32..d9688c9d`, two commits (`5afde929` build, `d9688c9d` EOF-newline only), 16 files,
+1,089/-30. Authority: the 7b-0 detailing draft (slice 1, R1-R5, Repair 1, G01-G18), SD-255/257/258/259,
S-34 (C73/C74), the B12 validator `gate_reject_salvage_codes`, Manual §§5.10/8.3/16.6, F1 (`_BOUNDARY_KINDS`).

## SERIOUS CHALLENGE

None. The 7b-0 detailing draft and S-34 can be read together without contradiction (N3 below). Nothing I found
needs a D3, D2 or D1 owner to reopen.

## Blockers (candidate)

None.

## Merge report (onto `claude/round-212` at `b2a48409`)

- `git merge --no-ff` of `d9688c9d` onto `b2a48409` (merge base `ae5a8e32`) is **textually clean**: merge commit
  `e088a6a0` in a separate clone. Four files were touched on both sides: `admission/checks.py`, `admission/engine.py`,
  `derivation/__init__.py` and `derivation/workflow.py`. The hunks do not overlap. I read the 7b-ii side for semantic
  interplay (unit cutover, `ENACTMENT_RELEASE`, `unread_target`, `cutover_workflow`) and found none, apart from M1.
- **M1: a semantic merge conflict that integration must reconcile.** 7b-ii added
  `tests/ssds/test_phase_g_7bii_consumers.py::Consumers.test_t23_gate_refusal_premise_is_ordinary_and_pinned`.
  At l.89 it pins `got.reasons == ('SCHEMA_UNSUPPORTED',)` for a `/4` gate ACCEPT, which was the old request-wide
  stop. Slice 1 moves that stop to a per-record step-1 `SCHEMA_UNSUPPORTED` (G18), so on the merged tree the test
  fails for D1 and D2 (`() != ('SCHEMA_UNSUPPORTED',)`). That is the only failing module of the merged full suite.
  - The reconciliation is the same expected-value change Codex made to 7b-i's companion test: assert
    `(decision, reasons) == ('REJECT', ())` and the gate's per-record refusal `('SCHEMA_UNSUPPORTED',)`. Owner:
    the slice-1 step-1 ACCEPT stop (G18) plus SD-257's still-deferred positive cells. The gate stays unadmitted.
  - I applied it **only in my merged clone**, for the test run (`review-s1/merge-reconciliation-7bii-consumers.diff`).
    The reconciled module passes: 4 tests, OK, with its 2 SD-257 expected failures still failing as expected.
  - The integrator must commit this change with its owner listed. Integration is not green without it.

## Findings on the falsification targets

**No passing `GATE_DECISION` is admitted; F1 is unchanged; old systems are unchanged.**
- `_ACCEPTED["GATE_DECISION"] = {"gate"}` is added after `_BOUNDARY_KINDS = frozenset(_ACCEPTED)`, and
  `shadow_boundary` still refuses both outcomes before validation (G15; `f1-widened` mutant).
- On `/4`, an ACCEPT stops twice, at independent places:
  - per record at step 1: `SCHEMA_RECORD` for QUALIFIED with a missing or empty `qualifying`, else
    `SCHEMA_UNSUPPORTED`;
  - in `gated()`: any non-REJECT gate, any gate on a non-`/4` system, and any gate with `support is None`.
- An ACCEPT is never never-lost, so salvage cannot admit it. The other entry paths are lifecycle-only and do not
  take `GATE_DECISION`.
- Prepare refuses both qualifications (`prepare_gate_reject`).
- `/1`-`/3` stay unchanged:
  - `gated` still refuses all their gates;
  - their step-2 `REF_OBJECT` traversal is the same (`gate_cores=False`);
  - core retention and the final salvage validator remain `/4`-only;
  - the Support default, the Workflow wait and the renderer change are each guarded by the system.
- The `legality.py` edit applies on every system but changes no behaviour, because `_frame_codes` is only
  called for passing records (l.167).
- `referenced_objects`' new default `gate_cores=True` is never relied on: all three product callers pass the flag.

**Carried notes, each checked at its owner.**
- **N4 (reconciled; wording carry, see N3).** S-34 C73 A, the owner the B12 check named, says "check actual
  gate/target/core references" and keeps "an old real target" valid. Codex's reading follows it: a never-existing
  triple gives `REF_TARGET`, and a once-real triple stays valid (G02, `n4-ignore-triple`). No veto is lost, because
  a triple that never existed has no gate to veto.
- **N5 (done).** The revision-first rule is now explicitly ACCEPT-only. A valid native D1 or D2 REJECT with no
  counting assessment is admitted, and the direct `_frame_codes` contrast still refuses the ACCEPT (`Native`,
  `NativeD1`).
- **N6 (done).**
  - On `/4`, an absent `gate_holders` becomes `()` in `Support.eligible_gate_decisions`, matching Workflow's `()`
    and the validator's `holders or ()`.
  - Readiness shows a named WAITING reason, and the renderer prints it.
  - `/1`-`/3` keep the permissive reader (`ReaderDefaults1-3`).
- **N7 (measured, still linear).** Codex timed small fixtures and set no threshold. A refused REJECT still walks
  every position to genesis. This remains a real-ledger activation carry.
- **N1r (done).** The check sits in `validate`, where `s.h.ruleset(s.n)` is known, and only for `/4` ACCEPT.
  `record_problems` is untouched (asserted), REJECT keeps its missing or empty list without refusal, and salvage
  is unaffected.
- **N2r (done for its safety half).** The preview carries `format: ssds-gate-preview/pre-source`, and no ACCEPT can
  cite it while both qualifications are stopped. The display half is open (N5 below).

**One validator, and valid holder REJECTs keep their veto.** The ordinary path (`authorized` with checks) and
final salvage both call the single `gate_reject_salvage_codes`, and no second three-condition check exists. The
veto comes from `standing_rejections`, which is independent of holders. It survives:
- holder removal (G09);
- undeclaring and redeclaring the gate (G17);
- cold and checkpoint replay without the product checkout (G14);
- an invalid sibling, stale basis, standing objection, missing native assessment and fence wait (G17, G11).

**The reported mutant and the projection repair.**
- The record-targeted-challenge repair is real. It follows records named by `target.record`, transitively, within
  the selected population. It does not pull in unrelated challenges (contrast test), and its mutant is killed (N1).
- The "salvage-validator-bypass" kill is real, but it holds **only on the refusal code**; N1 gives the detail.

**Tests own their expected values.** All three existing test files with changed expectations are listed with owners
in Codex's report: `test_b12_gate_salvage` (G13/G17, SD-258/259), `test_phase_g_7a_derived` (G18) and
`test_phase_g_7bi_consumers` (G18/SD-257, plus the fixture core changed from rendered prose to the structured
preview). No other existing test changed. The new tests' codes and outcomes are hand-stated from SD-258 and
S-34, not copied from output.

## Notes (non-blocking)

- **N1: the salvage-validator-bypass kill is weaker than the report says.**
  - Under the mutant (final salvage call replaced by `set()`), `CoSubmittedFrame` fails only because the code is
    `('REF_TRANSFORMATION',)` instead of `('REF_TARGET',)`. The invalid REJECT is still **not admitted**: the
    step-9 cascade drops it, because it names a transformation the rejection never applies.
  - I reran the same mutant over `test_gate_producer_slice1`, `_trajectories`, `test_b12_gate_salvage` and
    `test_gate_lift_l8e` (118 tests). That code mismatch was the only failure.
  - Slice 1 also removed the earlier coverage. B12's tests used to reach this call because every `/4` REJECT
    request was rejected. Now that the ordinary path is built, the ordinary validator refuses invalid REJECTs
    before salvage.
  - The path where the final call is the **sole** guard is a rejected request that carries a frame `change`, such
    as an integrating or records-only adoption request. Its never-lost records are re-authorized without per-record
    checks (`engine.py` ~l.1536, `authorized(..., checks=())`).
  - No candidate test reaches that path for a gate REJECT. My own probe
    (`review-s1/test_review_frame_salvage_probe.py`) did not reach it either: no `change` was formed. It passes on
    real code, and the mutant survives it.
  - By inspection, product behaviour is correct: the B12-reviewed final call applies the validator to every
    admitted `/4` REJECT on that path.
  - Recommendation: before slice 2 closes, add a real trajectory for that path in which a rejected integrating or
    adopting request carries a non-holder or undeclared-gate REJECT. This would also make the draft's mandatory
    "holder check bypass on salvage" target discriminating on the salvage path itself.
- **N2: the old-system Workflow wait is not test-discriminated.**
  - My mutant `own-wait-all-systems` removes the `/4` guard on the missing-holder WAITING reason. It **survived**
    253 tests across:
    - the slice-1, B12, obligations and briefs modules;
    - `test_gate_lift_l6_coverage`, `test_gate_lift_l8c`, `test_phase_e_review` and `test_phase_f_step8a`.
  - The product guard is correct. The `/1`-`/3` controls cover Support eligibility only, not readiness or the
    rendered wait.
  - Recommendation: add `/1`-`/3` subclasses of `MissingHolders` that assert no new wait.
- **N3: the draft's wording still conflicts with N4's reading.** The draft's G02 and R4 still list "wrong
  subject/scope/revision, nonexistent revision" as ACCEPT-only. The integrator should reconcile that wording at the
  draft owner, citing S-34 C73 A. The code needs no change.
- **N4: the `/4` gate brief still offers ACCEPT.** Section 5 ("Allowed outcomes and required fields") lists
  "ACCEPT, REJECT", although prepare and Admission refuse both ACCEPTs before slice 2. This is a display accuracy
  item for the holder.
- **N5 (N2r display half).** The earlier-decisions and inspector displays do not show a retained core's format
  marker. Slice 2's ACCEPT format check should also refuse `ssds-gate-preview/pre-source` explicitly, not only by
  the blanket stop.
- **N6: preview and render cost are unmeasured.**
  - `gate_preview`'s state closure rescans all records on each fixed-point pass.
  - On `/4`, the renderer now computes a preview for every gate brief.
  - Repeated showings expand, which Codex disclosed.
  - None of this is measured. It is a real-ledger carry, like N7.
- **N7: the 7b-i consumer fixture change rests on Codex's account.** Codex says the fixture core changed because the
  secret detector refused rendered prose. I did not reproduce that cause independently. The change is test-only and
  affects no gate admission, since the ACCEPT stops at step 1.

## Executed evidence

- `git diff --check ae5a8e32..d9688c9d`: clean (exit 0).
- **Merged full SSDS suite**, run once on `e088a6a0` (unreconciled), `SSDS_JOBS=2`:
  **files: 235, failed: 1**. The failure is `test_phase_g_7bii_consumers` (M1). Output:
  `review-s1/full-suite-merged-e088a6a0.txt`.
  - That module with the M1 reconciliation: 4 tests OK, 2 expected failures
    (`review-s1/merged-7bii-consumers-reconciled.log`). Unreconciled: `review-s1/merged-7bii-consumers.log`.
  - Implied tally of the reconciled merged tree: 235 modules, 0 failing. That rests on one module rerun, not a
    second full run.
- **Mutants**, run on copies of the candidate tree inheriting `os.environ` (+`PYTHONPATH=src`); script
  `scratchpad/tools/mutant.py`, results `review-s1/mut-*.json|log`:
  - no-op control (RecordedStateClosure + CoSubmittedFrame): **CONTROL_PASS**, 3 tests.
  - `salvage-validator-bypass-retarget` (reported): **KILLED**, but only on the refusal code (N1). Before/after
    hashes `5c7c30b9…`/`a68ca60f…` equal Codex's manifest.
  - `record-targeted-state-omitted` (reported): **KILLED** (the record-targeted challenge is missing from the
    preview). Hashes `f12064cb…`/`d0ebef5c…` equal Codex's.
  - own `own-wait-all-systems`: **SURVIVED**, 253 tests (N2).
  - own `own-salvage-bypass-vs-frame-probe`: **SURVIVED** my probe. The probe never formed a frame `change`, so it
    did not reach the sole-guard path (N1).
  - own `own-salvage-bypass-wide`: KILLED, 118 tests, by the code-only failure (N1).
- Probe on real code: `test_review_frame_salvage_probe`, 3 tests OK (`review-s1/probe-frame-salvage-real.log`).
  An invalid gate and a core-less REJECT were refused, and a valid one was kept.
- Load was read before each heavy run: suite at 2 jobs (load ≤ 6.3), mutants at most 2 jobs and never beside the
  suite.

## Not examined

- Codex's protocol, Core and installed-package runs and its 34-variant mutation campaign (I reran 2 of them).
- The prepare-boundary mutants, the depth/size bound tests beyond reading them, and the N7 timings.
- A constructed integrating or adopting rejected-request trajectory (N1).
- Real ledgers, the network, scientific adequacy of any showing, scale or latency.
- All slice-2/3 positive cells (G01, G08, G10, positive G16) and batch-13 source semantics.

## Verdict

**PASS** for the candidate `d9688c9d` (slice 1): no blocker and no Serious Challenge. **Integration** onto
`b2a48409` must first commit reconciliation M1. N1 and N2 are recommended test additions, not conditions of
this verdict.

## Required answers

1. **Material findings:** M1 (merge-only expected-value conflict); N1 (the final-salvage mutant is killed only on
   the refusal code, and its sole-guard path is untested); N2 (old-system wait guard not test-discriminated);
   N3-N7 as above. No scientific findings. No agents were launched.
2. **Realized results / gate evidence:** I prepared engineering review evidence for the gate-lift line by running
   synthetic signed scratch-fixture tests, the merged full suite and mutants. No scientific results were produced
   or reviewed.
   - Examined: the candidate diff and its Admission, derivation, interface and CLI owners; the merged tree; the
     reported mutants; my own mutants and probe.
   - Not examined: the areas listed under "Not examined".
   - Materiality basis: an omission could admit a passing gate, suppress a valid veto, change an old system or
     misstate a showing.
3. **Variants:** I reviewed no analysis, pipeline, model or parameter variants and made no selection.
   Engineering mutation variants, all deliberately broken, none selected:
   - 2 rerun of Codex's;
   - 2 of my own (the wait guard; the final-salvage removal, which is the same replacement as Codex's
     `salvage-validator-bypass`, run against wider and different test sets);
   - 1 no-op control.
   My probe test went through one version, with no edits after seeing results. The M1 reconciliation is a single
   merge-only test change, made in my clone and not chosen among alternatives. No held-out data. No delegated or
   resumed work.
