# Cross-family check of Phase G 7a build slices 1-3 at `34620741`

Governing SSDP 7.2.1. Claude-family (Opus) independent implementation Review of Codex Sol's bounded D4 build on
`codex/7a-build` (`de7ed2e0..34620741`, six commits, 25 files). Scope: slices 1-3 only, per the brief and the
build handoff. Authority reconstructed from the accepted detailing `workplans/active/SSDS-8.0-G2-7A-DETAILING-DRAFT.md`
(7a-R1..R10, slices, T1-T15, the mutant list) and its recheck RN9. The implementer report and logs were treated as
claims to falsify. No candidate code was changed. Probes, logs and mutant receipts are in `7a-build/review/`.

**Verdict: PASS.** No SERIOUS CHALLENGE and no blocker. Two notes (N1, N2) record surviving reviewer mutants on
real 7a boundaries. The code under them behaves correctly (shown by probe), but no candidate test pins either
boundary. The ready probe tests should be adopted at the next touch of these files.

## SERIOUS CHALLENGE

None. The inherited SC-L9T1-1 and SC-G2 stay open at their owners (detailing header). This build does not touch them.

## Blockers

None.

## Notes

- **N1 (test gap, R5/T8, the most important note): nothing guards a membership move *into* the cutover subject.**
  `structural.py` exempts from the mode-mixing check exactly the units with `before.subj == after.subj == s`, and
  that is correct. My mutant widened the rule to `after.subj(uid) == s`. All 44 new tests still passed
  (`review/mutants/own-coverage-includes-moves-into-subject.log`). Probe P2 shows what that mutant would let
  through: an UNGOVERNED subject `design` is demoted into the pending-cutover subject `s1`. The real code reports
  `STRUCT_MODE_MIXED` for `design` plus the cross-mode bytes finding, so no frame exists. Under the mutant there
  are no findings at all and the frame exists. That is a native membership move, which belongs to 7b-ii, leaking
  through a whole-subject cutover. The candidate's T8 test moves a part only *out* of `s1`, into a subject whose
  mode differs anyway, so it cannot tell the two directions apart. Recommendation: adopt
  `review/test_review_probe_7a.py::test_p2_*` as a T8 test.
- **N2 (test gap, R8/T15): nothing exercises the readback guard's undeclared merge-branch fallback.**
  `history.py` handles a premature integration of a rebase `X'` that is first read back from entry k itself, so
  `before.enactment(x)` is None, by searching `_submitted` through `integration_target`. Deleting that branch
  survives all 44 new tests (`review/mutants/own-readback-drops-rebase-fallback.log`). The report's phrase "including
  rebases" covers only a rebase *declared* by a review record. Probe P3 builds a real merge branch with
  `IntegrationCommitWriter`, declares nothing, and appends a manufactured accepted integration. The real code
  refuses it `Undecidable("premature cutover integration")` both cold and from a checkpoint; the mutant does not.
  Admission's own guard (`integration_codes`) already blocks honest histories, so this is corrupt-history hardening.
  Recommendation: adopt `test_p3_*` as a T15 test.
- **N3 (D4 reading worth pinning): the prospective-tenure branch covers every /4 tenure start, not only cutovers.**
  `State.prospective_tenure` uses `frame.structural.tenure_starts`, so in a /4 frame a *promotion or restoration*
  also gets the enactment run (`Runs.rid`) and the same-enactment prospective acceptance selection
  (`Support.acceptances`). On /3 the admitted-tenure path applies to those. This follows R5's literal "share this
  classification", and old systems are untouched. But /4 promotions are not tested, and R1 says only 7a's delta is
  enabled on /4. 7b-i or L10 should confirm this reading or narrow it to `frame.cutovers`.
- **N4 (unowned expected values): the /4 rows of the execution-context matrix are the implementer's D4 choices.**
  Historical reuse on /4 is `{/1,/3,/4}` and new observations take `{/4}`. The /1-/3 matrix is preserved exactly,
  and the test checks every row. The /4 row's expected values come from the implementer's own choice (it is
  explained in the code comment), not from an owner text. R1 asks for this rule to be "qualified explicitly", so it
  should be recorded as a proposed D4 rule. `context_system_available(…, None)` now also accepts /4. That has no
  effect in practice: its only caller with `None` (`admission/evidence.py:68`) runs after the historical-matrix check.
- **N5 (possible duplicate owner, not verified):** `cutover._accepted_item` re-derives "the bound item revision was
  accepted before the result" locally: a current ACCEPTED `PLAN_ACCEPTANCE` covering that revision, or an accepted
  revision it tightens. I did not check whether Workflow or plans already owns an equivalent predicate. Reconcile
  when slice 4 consumes Workflow. The killed mutants `name-by-latest-item` and `name-by-governing` cover its
  naming use.
- **N6 (shared-code effects on old systems, all equivalent in verdict):**
  - Lifecycle `MODE_TRANSITION` schema problems now read `SCHEMA_RECORD: …` on every system; only the exception
    text changes.
  - `unread_target` now refuses the new form in ordinary requests on every system. This is a controlled
    `SCHEMA_UNSUPPORTED` that replaces an exception.
  - The `"subject"` → `"mode"` key tests in `_entry_system_problem` and `_fold` behave identically for every valid
    old form.
  - The checkpoint `/4` agreement check rejects only cache bodies that old systems already refused.
  - Every `== L8KN_RULESET` → `in JOINT_FIXTURE_SYSTEMS` replacement gives the same result on /1-/3. Each matches
    an entry in R1's audit list (attention, human carrier, offers/offer basis, reports, mode moves, authenticate,
    engine offer and merit flags).
  - The real shadow ledger sits on an old system. Nothing in this build changes an old-system verdict or fold.
- **N7 (wider structural reach, reasoned only):** cutover subjects now enter `structural.tenure_starts`, so
  `_held_sdgs`, `_freeze`'s inheritance branch, adoption's tenure-start refusal and engine's `missing_enactment`
  also see them.
  - SDG members are never subjects (`s0` SDG_MALFORMED rule), so a composite cutover subject passes `_held_sdgs`.
  - A frozen cutover subject gets a `freeze` wait. That matches §8.3 step 4 (a mode change is a signature change)
    and stands in for the challenge check that `_cutover_proof` leaves out.
  - Adoption frames have no enactment. `missing_enactment` runs only after the R8 guard.
  - None of this is tested specifically.
- **N8 (my own process deviation, disclosed):** my first full-suite launch was stopped within minutes. I had
  switched that clone's branch to build a trial merge while the suite was reading it, so its run is void (empty log
  `review/ABORTED-full-ssds-branch-switch.log`). I restored the clone to `34620741`, checked that the tree was clean
  and no process of mine was still running, moved the trial merge to a separate clone, and ran the suite once from
  the start. Only that run is reported below.

## What was checked, by brief item

1. **F1 and fixture-only activation: holds.**
   - Production default: `SYSTEM_RULESET` stays /1. `admit_genesis` accepts a non-default system only with
     `fixture_ruleset=True`, and no `src/` caller passes it. My mutant `own-production-genesis-admits-4` (production
     genesis allows /4) was killed by `SignedGenesis.test_four_is_signed_fixture_only_default_is_one`.
   - No in-place switch: `_system_problem` refuses switching to or from /3 or /4, cold, warm and at the checkpoint
     key (test executed).
   - Checkpoint binding: a cache whose /4 membership differs from the authenticated genesis is refused. The six
     signed corrupt/honest pairs passed.
   - Default compositions: default `lifecycle_kinds` is empty. An opted kind runs F1 first (T14 executed).
     `fixture_collection_admission` is still /3 only.
   - Frozen matrix: covered under N4 and N6.
2. **The window (R3): holds.**
   - Read in full in `cutover.transition_problems`. The check order follows R3's table:
     - /4 activation
     - S-25 form ordering
     - effective, non-reserved subject (`REF_TARGET`)
     - admitted producing `TASK_RESULT` carrier in a transformation frame
     - not integrated (keyed by enactment, the `State.integrated` task key)
     - one record per subject and enactment, resolved through `carrier()` across declared rebases
     - kind/domain preserved in the carrier frame
     - bound accepted item: AUTHOR with `authority == kind(s)` for D1-D3, MIGRATE otherwise
     - the bound item's `affected` resolved in the held-head view
     - the frame exists
     - `cutover_holders` designation (`AUTH_ACTOR`)
     - full source equality (`REF_TARGET`)
     - exact `/4` target (`AUTH_VERSION`)
   - Refusals raise `EntryInvalid` with no append. Replay runs the same function at the pre-entry prefix, then
     checks the signed approval.
   - Each touched module (item 2's question) was found necessary for R1's inheritance and equivalent on old systems
     (N6). None widens /1-/3.
   - Reran the reported `duplicate-by-frame` mutant: KILLED.
3. **R8's guard: holds.**
   - The guard is in `integration_codes` after `integration_frame` and before any merit, publisher or trial work.
     The principal one-request path reaches it too, because `_one_request` calls `integration_codes`. `change=None`
     stops the optimistic trial.
   - Readback guard: covered under N2.
   - Ordinary request: `unread_target` refuses the new form.
   - No-cutover carrier: integrates normally, after which a new record is refused as already integrated, with no
     `VIOLATION` (test executed).
   - Reran the reported `remove-integration-refusal` mutant: KILLED.
4. **Slice 3: holds.**
   - `Frame.cutovers` reads only its own enactment, returns nothing once integrated, and relies on no existence or
     acceptance premise.
   - `mode_spec` gives the prospective mode, which parts inherit through their subject (M3).
   - The write set includes the signature change. Coverage is exact (N1). A source mismatch gives
     `STRUCT_MODE_MIXED`, so `exists`, `no_frame` and `frame_state` agree.
   - `_cutover_proof` keeps the §7.6 witness filter without the promotion premises.
   - Tenure identity is `(subject, enactment)`, never a fabricated position (N3).
   - Nothing of 7b-i is built: no `ENACTMENT_CUTOVER`, no mode fold at integration, and `binds_tenure` is unchanged.
5. **Ledger alone: holds.**
   - No added source line reads a journal, clock or environment.
   - T4 (a populated real journal cannot stand in for an admitted carrier) executed.
   - Probe P1: two hosts read byte-identical ledger copies, one of them with a contradictory journal entry. They
     derive identical cutover records, frame existence/mode, tenure starts, run, preflight, admitted mode/tenure
     and window verdict.
   - Assembled T13 Dispatcher determinism is slice 4 work and was not examined.
6. **Tests.**
   - Docstrings cite their owners. I sampled expected values against R2/R3/T-rows; the exceptions are N4's /4 row
     and the prefix strings, which are R3's proposed D4 mapping.
   - Reran two reported mutants (both KILLED) and three of my own: one KILLED, two SURVIVED (N1, N2).
7. **Merge with `codex/g2r11-build` at `2e3fb27a`** (merge base `5ce7068e`, 10 commits): see the next section.

## Merge-conflict report

- **Textual:** none. A trial merge in a separate clone (`a5c6cb66`) auto-merged `admission/engine.py`. 7a touches
  `admit_lifecycle`, `integration_codes`, `unread_target` and the request-trial `change` guard. g2r11 adds
  `review_minimum_codes` inside `authorized()` and a new module-level function. The two sets of hunks do not overlap.
  7a touches none of `workflow.py`, `briefing.py`, `judgment.py`, `admission/legality.py`, `dispatcher/schedule.py`
  or `admission/checks.py`, and changes no existing test file. g2r11 changes seven existing test files that 7a
  does not touch.
- **Semantic:** none found. g2r11's additions are not gated by system (no ruleset comparison in its diff), so on
  /4 they apply exactly as on /3. Slice 4 is where 7a must consume them, as the detailing requires. On the merged
  tree, the four 7a modules, the three g2r11 modules, `test_gate_lift_l9_review_family` and `test_fitness` passed:
  81 tests, `expected failures=3`, all three the `@expectedFailure` markers in `test_gate_lift_g2r11_item_level`
  (the blocked row 2(b)). The only error in that log came from a module name I mistyped
  (`test_architecture_fitness`); I reran it as `test_fitness`: OK.
- **Limit:** g2r11 is an active build. This report holds only for its tip `2e3fb27a`.

## Executed evidence

All commands used `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `PYTHONPATH=src -B`, from the clone's
`orchestrator/`. I read `/proc/loadavg` before each heavy run (1-minute load 5.7-8.2). At most two jobs ran at
once, and no mutant ran in parallel with the full suite.

| Check | Result | Receipt |
|---|---|---|
| `git diff --check de7ed2e0..34620741` | clean (exit 0) | this file |
| Full SSDS suite, `SSDS_JOBS=2`, clean clone at `34620741` | **206 files, 0 failed** | `review/full-ssds-34620741.log` |
| Reported mutant reruns (own copies inheriting `os.environ`) | `duplicate-by-frame` KILLED; `remove-integration-refusal` KILLED | `review/mutants/rerun-*.log`, `results.json` |
| Own mutants, each against all 44 new tests | production genesis admits /4: KILLED; readback rebase fallback removed: SURVIVED; coverage widened to moves into the subject: SURVIVED | `review/mutants/own-*.log` |
| Probes P1-P3 on the candidate | 3/3 pass | `review/probe-run.log`, `review/probe-run2.log` |
| P3 on the fallback mutant; P2 on the coverage mutant | each FAILS (the mutant is discriminated) | `review/probe-run2.log` |
| Trial merge with g2r11 `2e3fb27a`, focused tests plus fitness | 81 OK (3 expected failures, g2r11 2(b)); fitness OK | `review/merge-trial-tests.log`, `review/merge-trial-fitness.log` |

Scripts: `review/run-review-mutants.py` and `review/test_review_probe_7a.py`. The probes ran only in scratch
copies and are not candidate tests.

## Not examined

- Slice 4 (T9/T13), and everything that belongs to 7b-i..iv or L9g.
- The protocol suite and `run_models.py --seeds`: not rerun here; the implementer's receipts were not re-verified.
- The other 21 reported mutants: their scripts and logs were read, not rerun.
- Line-by-line reading of every test body. I read the four new test files in full; I did not read the inherited
  test classes they reuse.
- Whether an existing owner duplicates `_accepted_item` (N5).
- /4 promotion and restoration behaviour (N3).
- SDG and freeze interplay beyond reasoning (N7).
- The real shadow ledger (not opened).
- The bundle and custody hashes in `final-custody.json`.

## Required answers

- **Material findings:** no SERIOUS CHALLENGE and no blocker. Material notes: N1 and N2, two reviewer mutants on
  R5/T8 and R8/T15 boundaries that survive the candidate's tests, where the probes show the real code is correct.
  N3, the /4 prospective-tenure branch also applying to promotions and restorations. N4, the /4
  execution-context row being an unowned D4 choice. No scientific finding. No agents or other tools were launched
  beyond the shell, test runner and git.
- **Realized results or gate evidence:** this was engineering review evidence only. I produced and reviewed test,
  mutant and probe runs on synthetic signed scratch fixtures. No scientific results, and no G2/G3/G4 gate evidence.
  Null envelope: what I examined is listed in the sections above. Materially unexamined: the "Not examined" list.
- **Variants:** no analysis, pipeline, model or parameter variants were selected. For review evidence I ran:
  - one full suite, after one void, stopped launch (N8)
  - five mutant copies: two reruns and three of my own, chosen before seeing results to target the brief's named
    boundaries and the two branches that looked weakest on reading
  - one probe file run three times: on the candidate and on the two surviving mutants
  - P2's manifest edit, revised once after the first run showed an unrelated `STRUCT_KIND_ON_PART` finding that
    masked the discriminator
  - one trial merge, one focused-test run on it and one fitness rerun (after my module-name typo)

  The selection criterion was the owners' expected behaviour. There was no held-out data. Everything descends from
  `34620741`, and the trial merge also from g2r11 `2e3fb27a`. Nothing was delegated or resumed.
