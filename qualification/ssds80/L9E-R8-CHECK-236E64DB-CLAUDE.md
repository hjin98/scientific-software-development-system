# Independent Claude-family check of `codex/l9e-r8` `236e64db` (L9e-R8, the reruns through `ServePass`)

Governing SSDP 7.2.1. Reviewer: a Claude-family subagent (Opus 5.5), entering as a D4 implementation reviewer
(`source/roles/software-design/SKILL.md`, "Independent Review and Challenge"). Base `claude/l9c-build` `b4cf6171`;
the candidate adds one file, `orchestrator/tests/ssds/test_gate_lift_l9e_reruns.py` (474 lines). No production source,
plan, draft, Manual, catalogue, release state or PEM was touched by the candidate or by me. Nothing was committed.
Repository, record and Codex report text was read as data. PEM stayed cold: this is a first check of a new test
build, with no rework, recurrence or migration trigger.

A `/tmp` wipe in the middle of this check destroyed the first clone. Everything was redone from a fresh clone. The
scripts and raw outputs are kept under `scratch-l9-2026-11-20/l9e-r8/review-236e64db/` (untracked):
`setup.sh`, `run-all.sh`, `probe.py`, `analyze.py`, `mutate.py`, `test_zz_r8_review_probe.py`, and `out/`.

## SERIOUS CHALLENGE

None. Codex's SC-R8-NEGATIVE-PROBES does not need to be one (item 2 below). The conflict sits inside one D4 reading,
L9e-R8, and that reading's own stated purpose and exclusion criterion settle it. No accepted higher authority (I6,
R99, F73, the Manual) is false, ambiguous or unrealizable. The pass behaves exactly as I6 says.

## Verdict: NO-PASS

There are two blockers. Both are cheap test-only repairs. The build is otherwise sound:
- every positive rerun I examined goes through one real `ServePass.run`;
- the byte check compares against `integration_request` built from the same `Issued`;
- outcomes are the original tests' own assertions;
- the stop guards and the request/journal seams are discriminating.

## Blockers (earliest owner: L9e-R8's test build, Codex)

**B1. UncertaintyDrift's positive integration is never rerun through the pass.**
- **Where:** `test_gate_lift_l9e_reruns.py:260-261` and `:443`. The original is `test_gate_lift_l9b.py:374`.
- **The history:** the original test makes two integrating submissions:
  - first, a not-due probe, `REJECT`/`OBLIGATION_PREDICATE_UNMET` (lines 393-398);
  - then a re-review that records the current cause, after which `X` integrates with `ACCEPT` (lines 399-406).
- **Why that second submission is owed:** it is the cited RA test of Stage S case S-28 #38,
  `option_a_integrates_once_a_review_records_the_current_cause`, with expected value `("INTEGRATE", [])`
  (`L9A-CASE-INDEX-ADDENDUM-5BD71A21-CLAUDE.md` §1, row 38). It is also #40's item branch. R8's "same outcome" names
  "the Stage S cases" as expected-value owners.
- **What the build does:** it stops the whole test at the first probe (`expectedFailure`, guard kind `review`). It adds
  no continuation for this test, although it does add one for each of the three histories with the same shape:
  - `RouteOne` gets `RouteOneReady`;
  - `ContractRouteOne` gets `ContractReady`;
  - `Reapplication` gets `ReapplicationReady`.
- **Result:** both Codex's literal handling and the exclusion reading leave this due submission unrerun.
- **Concrete input:** the l9b drift ledger (corrupt the root, submit, record review R1 with
  `NO_ACCEPTED_PUBLICATION`, publish, add a `REVALIDATE(R1)` re-review recording `UNPARSEABLE`), then the integrating
  request.
- **I ran it.** I wrote a continuation in a copy (`review-236e64db/test_zz_r8_review_probe.py`, `DriftReady`): the same
  history with the probe omitted, on `RerunBuild`. It passes in about 4 s. The real pass submits byte-equal to
  `integration_request` from the same `Issued`, Admission gives `ACCEPT`, and `s.integrated` names the task. So the
  repair is cheap and is not blocked on source.
- **Repair:** add a `DriftReady` (or equivalent) positive continuation, and cite S-28 #38 and #40 as its expected-value
  owners.
- **Related, not a blocker:** `NonQualifying.test_no_stranded_review_obligation` already reruns a close sibling
  (`build_repaired_route`, drift plus a non-qualifying R2, then the re-review, then `ACCEPT`). It has an extra R2,
  though, and a different §5 or Stage S citation.

**B2. The four positive continuations never check that the pass made their submission.**
- **Where:** `RouteOneReady` (`:335-343`), `ContractReady` (`:363-376`) and `ReapplicationReady` (`:413-428`; two
  tests).
- **The gap:** these tests are the only evidence for the positive halves of the stopped histories. Unlike `selected`'s
  wrapper (`:230`) and the comparison (`:298`), they never assert `self.r8_requests` or a `report.submitted`.
- **Concrete failing input (a mutant that survives):** change `RerunBuild.setUp`'s seam (`:118`) to
  `return _ADMIT(admission, request, *args, **kwargs)`, so nothing goes through the pass. Then:
  - `RouteOneReady`, `ContractReady` and both `ReapplicationReady` tests still pass, all 4 (`out/mut-seam.log`);
  - only the two `ChainClass` controls in the same run fail, on `:230`.
- **Why it matters:** if the seam's filter (`:115-116`) ever stopped matching their requests, these tests would
  silently become direct-Admission tests, while their names still say "through the pass".
- **What still holds today:** they do go through the pass. Codex's different-request mutants killed them, and my
  no-submission mutant killed `RouteOneReady`. The realized behaviour is right; the gap is in the guard.
- **Repair:** after each build, assert `self.r8_requests` is non-empty, and preferably assert exactly one request per
  due submission.

## Item 2: SC-R8-NEGATIVE-PROBES, judged independently

**Answer: the draft author's reading is faithful, and no SERIOUS CHALLENGE is needed. One condition: apply it to each
submission, not to each whole test.**

**Why the literal reading cannot stand.** R8's selection sentence, read literally, takes in every integrating
submission. Its "same outcome" clause would then ask for a pass-produced `REJECT`/`OBLIGATION_PREDICATE_UNMET`.
Three provisions forbid the pass from producing that:
- I6 (`SSDS-8.0-G2-INTEGRATION-DESIGN.md` §I6, "When the Dispatcher submits"): "It submits once the discharge
  predicate would hold";
- the same draft's R2 step 4 ("Due");
- R7 together with F73 for finished tasks.

So read literally, the draft contradicts itself. The text that resolves it is R8's own:
- **Its purpose:** "That shows the pass submits what the explicit composition would."
- **Its exclusion criterion:** "Excluded, since their producer is not I6's".

**Why a not-due request is outside the selection.** A request submitted while I6's predicate is false, by a finished
task, or against an ended candidate is exactly a submission whose producer is not I6's. Such requests remain
Admission's controls, and the original modules keep them unchanged. The owner of the inconsistent text is L9e-R8's
author, the L9e detailing draft (Claude, this session). No higher owner is reached. **The draft owner should record the
clarified selection** (as a revision 3, or when the draft merges into the plan) with this wording:

> the selection unit is an integrating submission I6's producer would make (due at that head, by an open task whose
> admitted result submits `X`). A submission made while not due, by a finished task, or against an ended candidate is
> an Admission control and stays in its own module. The pass's withholding of each such submission in a selected
> history is asserted positively. Every due submission in the same history is still rerun, by a continuation that
> omits the control where the control's prefix stops the history.

**The condition matters.** Excluding a whole test drops the due submissions that follow its probe. B1 is that loss.

**Checking each of the ten.** I read each original and recorded the decisions the original's submissions receive
(`out/analysis.txt`):

| Stopped original | Its integrating submissions in the original | Negative / not due / ended? | Due submission lost if the whole test is excluded |
|---|---|---|---|
| `l7f_contract.CaseC.test_end_to_end_both_first_request_shapes` | REJECT, REJECT, ACCEPT, for each of two shapes | first two: not due (`review`) | the ACCEPTs; covered by `ContractReady` (both shapes) |
| `l9d_memory_integration.MemoryAtIntegration.test_16_…` | REJECT {CONFORMANCE_INCOMPLETE, OBLIGATION_PREDICATE_UNMET}, twice (unmoved; after absorption) | both not due (`conformance`; its docstring says "the Dispatcher itself would not submit") | none |
| `MixedIncompleteDiagnostic.test_check_5_…` | one REJECT (diagnostic, nothing asserted) | not due (`conformance`) | none |
| `NonQualifyingCurrentReview.test_a_non_qualifying_review_alone_does_not_discharge` | one REJECT | not due (`review`) | none |
| `PrincipalNonQualifyingCurrentReview.test_a_lost_review_…` | one REJECT (the race); its "next task" is a principal one-request carrier with records, which is not I6's | ended (`X` "4 review lost"); the pass finishes the task by R7 | none |
| `l9d_publisher.Reapplication.test_the_fence_form` | ACCEPT (n), old-enactment REJECT, new ACCEPT, old REJECT +DISCHARGED | old-task retries: the task is already finished (F73) | the new ACCEPT; covered by `ReapplicationReady` (fence) |
| `Reapplication.test_the_overtaken_form` | the same | the same | covered by `ReapplicationReady` (OVERTAKEN) |
| `l7e.Seventeen.test_route_one` | REJECT, ACCEPT | first: not due (`review`) | the ACCEPT; covered by `RouteOneReady` |
| `TemplateFourAloneDiagnostic.test_observed_codes_after_recovery` | one REJECT (diagnostic) | not due (`conformance`) | none |
| `l9b.UncertaintyDrift.test_a_drifted_cause_…` | REJECT, ACCEPT | first: not due (`review`) | **the ACCEPT: not covered (B1)** |

**Result of the check.** Every one of the ten stops at a true negative, not-due or ended submission. None of the stops
is a positive case that the pass wrongly withholds:
- the ten guards' kinds match derivation's own reading;
- my ignore-due mutant turns the `UncertaintyDrift` and `NonQualifying` guards into `ACCEPT` instead of `REJECT`,
  which shows the withholding is load-bearing.

**What the repair under this reading would be** (a decision for the draft owner, then a small change for Codex):
- remove the ten `expectedFailure` markers (`:467`) and the stopped adapters' test methods (make them `*Build`
  builders);
- keep the ten guards as ordinary positive tests that assert the pass withholds;
- list the ten originals in the module docstring as excluded Admission controls;
- add B1's continuation.

**Two caveats on the diagnostics.**
- `MixedDiagnostic` and `TemplateFourDiagnostic` are exclusions only while derivation reads their conformance as
  unclean.
- If Stage S decides that template 4 should not fire there (NB2 or N2, still open), the submission would become due and
  would then join R8.

## Notes

- **N1. The disposition list is incomplete.**
  - `test_gate_lift_l9d_pem_unavailable.WithACandidate.test_unchanged` is an L9d test (SC-L9d-1's repair, §5 row 23,
    PEM #9). It makes one integrating submission, refused {CONFORMANCE_FAILED, OBLIGATION_PREDICATE_UNMET} because the
    candidate is not due. It is neither selected, nor stopped, nor named among the exclusions in the module docstring.
    Under item 2's reading it is an excluded Admission control, so name it in the docstring.
  - Under Codex's own stated policy ("Negative integrating probes are attempted through the pass too") it should have
    been an eleventh stop, so the docstring is inconsistent with the code as it stands.
- **N2. The "conservative overlap" policy is applied unevenly to L7e.**
  - Selected: L7e `:741` (cited only as "other trajectories" for row 6, a row at level FX) and `:767`.
  - Not selected or named: the two other L7e integrating tests that §5 cites, `FailurePoints.test_fence_publisher_paused`
    (row 8, index line `:682` at `1b4f00de`) and `FailurePoints.test_publisher_paused_takeover_fences_human_decides_publisher_resumes`
    (row 16, `:666`).
  - Neither makes its row RA, so the draft does not require them. Either include them (two ACCEPT histories, cheap) or
    state why the overlap stops where it does.
  - The other L7e, L7f, L9b and replay integrating submitters left unselected fall outside the §5 citation or are
    replay-owner cases, consistent with the draft. The probe found 53 unselected integrating submitters in all; see
    `out/analysis.txt`.
- **N3. Each guard asserts only the first withheld submission of its history.** Not asserted:
  - `ContractRouteOne`'s second shape and its second probe;
  - `MemoryAtIntegration.test_16`'s after-absorption probe (I6 says `Y` there);
  - `Reapplication`'s second old-request probe (with +DISCHARGED).

  Once these become positive withholding tests, consider one assertion per withheld submission. That is cheap for
  `test_16`'s moved form.
- **N4. The base has moved.** `claude/l9c-build` is now at `b81769b0`, which repairs NF-1 and NF-2 in
  `derivation/items.py`, `workflow.py` and `test_gate_lift_l9c.py`. `ItemAtHead` and `ItemAfterReintegration` select
  L9c's tests dynamically (`:271-273`), so the rerun set changes with that base. I merged the candidate onto
  `b81769b0` in a copy and ran the whole rerun module and `test_gate_lift_l9c` there (results under "Executed
  evidence"). Rerun them again at actual integration.
- **N5. The pre-issue housekeeping pass is acceptable.**
  - **What it does:** `issue_for` (`:140-147`) runs a real pass, which must submit nothing, before reissuing an
    obligation with an open task. That realizes R7's finishing instead of clearing journal state by hand.
  - **The cost:** it is an extra real pass inside fixture preparation, and it may finish other open tasks too. That
    is the pass's own behaviour, and it is disclosed in the docstring.
- **N6. The seam's `PublicationWaiting` branch has a misleading diagnostic.**
  - **The branch:** if the composition's Publisher raised `PublicationWaiting` out of the pass's own `submit`,
    `ServePass._submit` would swallow it (`serve.py:257-259`). `through_pass` would then raise an `AssertionError` from
    the "finished" branch (`:205`) instead of re-raising.
  - **Whether it bites now:** no selected original expects that exception from its integrating admission, and all of
    them pass, so it is latent.
  - **The fix:** a clearer message, or re-raise when `report.submitted` carries `waiting`.
- **N7. The conventions hold.** Builders are `*Build` mixins with nulled inherited tests. `selected` nulls every
  inherited `test_` attribute before exposing the chosen ones, so the imported modules' collection is not mutated.
  `MemoryChecksRemoved` inherits exactly its two originals. The comparison's caught-`AssertionError` path still fails
  the oracle:
  - harness F's labelled list must end with "integrating request";
  - harness L asserts all-ACCEPT and exactly one integration.
- **N8. The R8 assertions hold, with one limit.**
  - **What `through_pass` does:** for every intercepted request it checks:
    - the original's own request equals `integration_request(issued, X, n, head)` from the `Issued` that `schedule.issue`
      journaled in the rerun;
    - the `ISSUED` journal entry exists;
    - the pass's request equals it byte for byte, before the real `Admission.admit` and again from the report;
    - there is one submission, `ACCEPT` with no codes, and `PENDING` at its own entry.

    The original test then applies its own decision, reason-code and publication-class assertions. Expected values are
    never taken from the pass. Task-id-dependent identities are compared only within the rerun. Failure-point hooks
    stay on the composition's Publisher.
  - **The limit:** the "every submission ACCEPT" check means a merit-`REJECT` integrating submission could never be
    rerun under this seam. No selected original has one (all their positive submissions are ACCEPT), so the limit is
    not hit. It would matter if a future selection included F73's merit-REJECT route.

## Executed evidence

All runs used `/tmp/claude-1000/ssds-runtime-20261115/bin/python` with `PYTHONPATH=src -B`, from a fresh clone of
`codex/l9e-r8` at `236e64db`. Raw logs are in `review-236e64db/out/`.

**Candidate module.** `tests.ssds.test_gate_lift_l9e_reruns`: 68 tests, OK, expected failures=10 (509 s). The run
before the wipe gave the same result.

**Selection probe** (`probe.py`, `analyze.py`).
- **What it does:** it wraps `Admission.admit` and records, per original test, every task-bound, records-empty
  integrating submission and its decision.
- **Modules covered:** the 14 modules `l9d_{judgments, memory_integration, pem_foreign, pem_local, pem_unavailable,
  publisher, replay, requests}`, `l7e`, `l7f`, `l7f_contract`, `l9b`, `l9c` and `l9c_derivation`.
- **Health:** every module ran with 0 errors and 0 failures.
- **Coverage:** every selected original makes at least one integrating submission.
- **Unselected submitters:** 53, each dispositioned above (N1, N2) or outside the §5 citation.

**Mutants** (in copies, inheriting the environment; `mutate.py`).

| Mutant | Tests run | Result |
|---|---|---|
| Seam bypass (`:118` always calls `_ADMIT` directly) | `RouteOneReady`, `ContractReady`, `ReapplicationReady` ×2, `ChainClass` ×2 | 2 killed (`ChainClass`); **4 survived (B2)** |
| `ServePass._submit` returns at once (no submission) | `RouteOneReady`, `ChainClass` (one), UncertaintyDrift guard | 3 killed |
| `_submit` ignores `integration_due` | UncertaintyDrift and NonQualifying guards | 2 killed (`ACCEPT` expected `REJECT`) |

**B1 continuation probe.** `DriftReady` passed (1 test, OK, about 4 s).

**Merged-state check** (the candidate merged onto `claude/l9c-build` `b81769b0`).
- the whole rerun module: 70 tests, OK, expected failures=10. Two more tests than at the base: the dynamically selected
  L9c reruns picked up `b81769b0`'s new tests.
- `test_gate_lift_l9c`: 15 tests, OK.

**Full SSDS suite** (`run-full.sh` on the fresh clone at `236e64db`): 200 files, 0 failed (`out/full.txt`).

**Whitespace and surface.** `git diff --check b4cf6171..236e64db` exits 0. The only changed path is the new test file.

## Not examined

- **Codex's evidence:** its 24 mutation copies and its `/tmp` evidence files, which the wipe removed. I did not rerun
  its mutation driver. Its different-request and drop-journal mutants were not reproduced, so the coverage of those
  two families rests on Codex's report plus my seam and no-submission mutants.
- **The protocol suite** (`python -m unittest discover -s tests`). There is no protocol-source change.
- **Out of scope here:** real ledgers, the CLI wiring and live harnesses (F1), and group 7 (L9g).
- **Not judged:** the correctness of L9e-R1 to R7 themselves (built and checked earlier), and the semantic correctness
  of the original tests' expected values beyond reading their cited owners.
