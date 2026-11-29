Verbatim report of the Claude same-family check of claude/cleanup-223 at eac60ba1; PASS, notes N1-N6 (N3 answered at 9dc691d3). AI-asserted.

# Check: claude/cleanup-223 (e5383ffe..eac60ba1), same-family (Claude)

Governing SSDP 7.2.1. An independent same-family check of five commits (74205eee, fc0926be, 4389d500, d190b076,
eac60ba1). The clone `/tmp/claude-1000/check-cleanup-223` was used read only. Two mutants were applied there
temporarily and reverted, and `git status` was clean afterwards. Nothing was committed. I reconstructed from the
sources first and read the author's report after that.

## Verdict: PASS

No blockers and no SERIOUS CHALLENGE.

## Blockers

None.

## Findings by question

1. **Item 1 tests the real path: holds.**
   - `AbsentListReach` (test_phase_g_7bi_plan_cutover.py:658-711) sends a human's signed request through `by_human`.
     That calls `self.admit`, which calls `self.admission.admit(request, head)`: the real lifecycle Admission built
     by `PlanLedger.setUp` (test_gate_lift_l3c.py:81, :94-160). The refusal comes from the real owner chain:
     `authorize._record_codes` (authorize.py:152), then `trial.qualified`, then `Support.qualified`
     (support.py:507-521).
   - **Outside any cutover frame:**
     - The first acceptance has `frame="ADMITTED"`.
     - The second is in the transformation frame after `prepare()`, with no MODE_TRANSITION admitted. The test
       asserts `dict(frame.cutovers) == {}` and `cutover_authorized(frame) == frozenset()`.
   - **The controls are real:**
     - `PlanCut` has a `[domains.plan] acceptors=[human]` list. The test asserts that list and that both acceptances
       are admitted.
     - `/1`, `/2` and `/3` use `EarlierNoAcceptors` with `SYSTEM` overridden. Each asserts the system and the absent
       key, and both acceptances are admitted on each.
   - The test asserts the exact refusal: `("AUTH_ACTOR",)`, REJECT, nothing admitted, and the record not in the
     state.
2. **Item 2 follows I1's end 3: holds.**
   - **The design text:** an own-unit move under a freeze "is read at the first head after the lift where `D_n[X]`
     exists, as end 3 there, before end 9 ... Since I2's predicate compares that head with `tree(B)`, a move reverted
     before the lift is not seen" (integration design :138-142, SD-278 (3)).
   - **The model** (lifecycle_l4.py:250-255, :288-296):
     - `own_unit_reverted` happens only under the freeze, with a move held, and clears `own_moved`.
     - The lift reads end 3 first if a move is held, and otherwise end 9 if the support check fails.
   - **The real owner agrees.** `PendingReading._end_at` (items.py:309-316) reads `frame.own_unit_moved` at each
     head, against the base, and reads nothing under a freeze.
   - **The wrong reading really differs.** `sees_reverted_move` gives `('3 own-unit move', None)`,
     `'3 own-unit move'` and `None`. The settled reading gives `(None, ('READY','REVIEWER'))`, `END9` and
     `'3 own-unit move'`. The case refutes it on all three legs. The runner reports 0 refuted readings not
     reproduced, so the refutation is not vacuous.
   - The strand case gains the fourth reading, and its expected tuple was widened to match.
3. **Each relabel is warranted by accepted text: holds.**
   - **Revision 12** (G2 workplan, its Evidence bullet; accepted). It names exactly the four REREVIEW cases and the
     post-amendment aggregate. Those five, and no others, are relabelled.
     - They compute on row 2 (b)'s design, not its build. Revision 12 orders the relabel even though row 2 (b) is
       not built, and the model qualifies no code (DS-001). So depending on an unbuilt row is not a defect here.
     - The seven remaining `proposed` cases are the diagnostics revision 11 kept, which pin unselected alternatives.
       Revision 12 does not move them.
   - **The companion's exclusion is honest.** I ran it independently. With the interim substituted and no
     `REVISION_12` exclusion, the settled cases that miss are exactly those five names (symmetric difference
     empty). The exclusion therefore hides nothing beyond the owed population.
     - Keeping `the_binding_interim_design_strands_exactly_the_disclosed_adverse_members` settled as history is what
       revision 12 proposed.
     - Treating `every_relabelled_case_holds_under_the_binding_interim` the same way is the "disposition owed with
       them" that revision 12 leaves open. The choice is reasoned and disclosed.
   - **Revision 13** (accepted by SD-276 and SD-277).
     - All 49 S-39/S-41 `case()` cases are settled by rows 1 and 3. None reads a C77 option or the holder class.
     - The five option B cases are settled. Options A, C and D (9 cases) stay `proposed`, as revision 13 says.
     - `condition3` returns only (holds, obligation label). No settled case encodes the holder class.
   - **L4m.** `end_9_is_read_last_at_a_head` is settled by SD-278 (1) ("end 9 is read last at each head, after ends
     3a, 3, 5, 8 and 4"), and its expected tuple is that order. No `proposed` case is left in cases_gl_l4m.
4. **The production change is only a comment: holds.** `git diff e5383ffe -- orchestrator/src` touches only the
   `_judged_content_moved` docstring (items.py:348-352).

## Notes (not blocking)

- **N1: `pc_c77B_agent_class` is kept `proposed`** (plan_cutover_gl.py:323-331, :349-351).
  - Revision 13 says "the cases of the chosen readings, C77 option B's included, are to be relabelled `settled`".
  - The case's value, that a named `class:AGENT` qualifies, is row 2's accepted text ("a human, or `class:AGENT` if
    named").
  - The author keeps it `proposed` because the positive value is realizable only if an agent is issued the derived
    ACCEPT. Only the still-proposed holder default (REVIEWER) gives that.
  - This is defensible and conservative, and it is disclosed in the module docstring. But it departs from revision
    13's literal list.
  - **Repair** (either): the plan revision that records these relabels states the deviation and its reason; or the
    case is split into a settled qualification case and a proposed issuance case.
- **N2: the `run_models.py` comment cites a revision that is not on this line** (run_models.py:43). It says A14's
  "register rows proposed in G2 revision 14".
  - The G2 workplan on this line has no revision 14. It says "S-38's register rows owed" (workplan :23 and
    revision 13's still-open list).
  - Revision 14 exists only on the unintegrated branch `claude/g2-rev14` (8af544a2..995bad68), which is not an
    ancestor of eac60ba1.
  - **Repair:** say "its register rows owed (proposed as G2 revision 14 on claude/g2-rev14, not integrated)", or
    defer the wording until that branch lands.
- **N3: two lines of the integration design changed with no revision entry** (:141-142, :322-323). The edit replaces
  "owed" with a statement that the model now holds the event. The SD-278-accepted sentence before it is unchanged.
  The status line (:7) still describes revision 18 without this. **Repair:** have the next design revision or the
  plan revision record the edit.
- **N4: presentation.** Several added lines are over 120 characters, for example the module docstring line at
  test_phase_g_7bi_plan_cutover.py:7 (145 characters). The file already has such lines. `git diff --check` is clean,
  and no line-length lint is configured.
- **N5: an existing test already catches the Support-level mutant.** T37 (`test_t37_n10_absent_plan_acceptors_still_qualify_on_earlier_systems`,
  :431-445) calls `Support.qualified` directly on an `ADMITTED` record on `/4`. It also kills the Support-level
  mutant. Item 1's added value is the real Admission end to end plus the transformation-frame leg. Mutant M2 below
  shows that value: an Admission-level frame-conditional bypass is killed only by the new test.
- **N6: a stale comment, not in this diff.** `condition3`'s `built` branch (plan_cutover_gl.py:181) still says
  "today: Support.qualified, an absent list qualifies anyone". That has not been true on `/4` since 7b-i-R13.
  **Repair:** leave it for a later cleanup.

## Mutants (both reverted; clean tree confirmed)

- **M1: frame-conditional at the owner.**
  - **The change:** in `Support.qualified`, the `/4` absent-list branch applies only when the record's frame is a
    transformation frame in which a MODE_TRANSITION is admitted.
  - **The result:** the whole module ran 35 tests with 3 failures:
    - the new test, both subtests (`frame='ADMITTED'` and `frame='transformation'`, `'ACCEPT' != 'REJECT'`);
    - T37's `/4` subtest.
  - T42 (`ConditionThree`, 6 tests) passed, so the mutant is frame-conditional rather than a deletion. **Killed.**
- **M2: frame-conditional at Admission.**
  - **The change:** in `authorize._record_codes`, `AUTH_ACTOR` is dropped for a plan-domain ACCEPTANCE outside a
    frame with a MODE_TRANSITION.
  - **The result:** the whole module ran 35 tests with 2 failures, both of them the new test's subtests. Nothing
    else in the module kills it. **Killed, only by item 1.**

## Runs (one job at a time; load average below 2.5 at each start)

- **`run_models.py`:** `PYTHONPATH=orchestrator/src .../python -B qualification/ssds80/models/run_models.py`
  exited 0 and printed `OK`. All 23 S5 modules show 0 misses and 0 refuted readings not reproduced:
  - cases_gl_l4m: 49 cases;
  - cases_gl_review_x: 56 cases, 7 proposed;
  - plan_cutover_gl: 64 cases, 10 proposed.

  Against `round-218/run_models_relabelled.txt`, the only differences are these:
  - l4m: 43 cases there, 49 here (48 at e5383ffe);
  - the companion's miss there is gone;
  - plan_cutover_gl: 64 proposed there, 10 here;
  - `FAILED` there, `OK` here.

  The candidate-ruleset miss blocks at the top of the output are identical to that file.
- **`tests.ssds.test_phase_g_7bi_plan_cutover`:** 35 tests, OK (137 s).
- **`tests.ssds.test_phase_g_judged_content_moved`:** 28 tests, OK (241 s).
- **`git diff --check e5383ffe`:** clean, exit 0.

## Not checked

- The full suite, and the author's other modules (`test_conformance`, `test_phase_f_step4c`, `test_phase_f_step5d`,
  and the 21-module record command).
- Whether `the_binding_interim...`'s "history" disposition is what the G2 owner wants rather than retargeting. That
  is a decision for the plan revision.
- Whether a real `/4` history exists whose meaning row 2's reach changes (revision 13's flagged `/5` question).
- A cross-family check.
- The seven `proposed` review_x diagnostics, beyond confirming that revision 12 does not name them.

## Answers

1. **Material findings:** none blocking. The notes are N1 (`pc_c77B_agent_class` departs from revision 13's literal
   relabel list, defensibly), N2 (a G2 revision 14 that is not on this line) and N3 (a design edit with no revision
   entry). N4 to N6 are minor.
2. **Realized results or gate evidence:** no. These are qualification runs of symbolic models and tests on scratch
   fixture ledgers. No real ledger was touched and nothing is gate evidence, so the null envelope is not applicable.
3. **More than one variant:** yes, two mutant variants (M1 at Support, M2 at Admission). Both are kill checks, run
   once each and reverted. Nothing was selected from them, and their lineage is the brief's falsification item 1.
