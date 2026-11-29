Verbatim author report of the Claude subagent cleanup batch on claude/cleanup-223 (74205eee..d190b076, base e5383ffe). AI-asserted.

# Claude cleanup 223: report

Governing SSDP 7.2.1. The clone is `/tmp/claude-1000/cleanup-223` on branch `claude/cleanup-223`, based on `e5383ffe` (gate-lift plan revision 222). It has four commits, one per item, and nothing is pushed. No plan, Manual, catalogue, stakeholder record or G2 workplan was edited. The only production change is the docstring in item 3.

## Commits
1. **`74205eee`: SD-277's reach, tested end to end.** `orchestrator/tests/ssds/test_phase_g_7bi_plan_cutover.py` gets the new class `AbsentListReach`, which reuses `_plan_cutover_fixture` (`NoAcceptors`, `PlanCut`, `EarlierNoAcceptors`). The module docstring now cites SD-277. Each request is a human's signed request through the real lifecycle Admission (`by_human`). It carries an ACCEPTANCE of `plan.work` in two non-cutover frames:
   - the ordinary `ADMITTED` frame;
   - a transformation frame with no subject-cutover record. The test asserts that `frame.cutovers` is empty and that `cutover_authorized` is empty.

   The three tests:
   - `test_sd277_absent_list_refused_outside_a_cutover_frame_on_4`: on `/4` with no list, both are REJECT, refused `("AUTH_ACTOR",)`, and absent from the state's ACCEPTANCE records.
   - `test_sd277_named_list_admits_outside_a_cutover_frame`: the control with the human named in the list. Both are ACCEPT and admitted.
   - `test_sd277_earlier_systems_unchanged`: the control on `/1`, `/2` and `/3` with no list. Both are admitted.
2. **`fc0926be`: the lifecycle model's missing event.**
   - `qualification/ssds80/models/lifecycle_l4.py` gains:
     - the event `own_unit_reverted`: under the same live freeze, a later head restores the own unit to `tree(B)`, which clears `own_moved`;
     - the wrong reading `sees_reverted_move`, under which the move stays recorded and the lift reads end 3.
   - The event is in `EVENTS`, so the depth-8 strand search explores it.
   - The stale docstring line saying end 3's text "does not state that exception" now follows I1's end 3 as revision 18 states it (SD-278).
   - `cases_gl_l4m.py` gains the settled case `an_own_unit_move_reverted_under_a_freeze_is_not_seen_at_its_lift`. Its expected values:
     - freeze, move, revert, lift: pending, with `REVIEW(X)` READY for REVIEWER;
     - the same with a support failure under the freeze: end 9 at the lift;
     - move, revert, move again: end 3.
   - `sees_reverted_move` is refuted. It gives `('3 own-unit move', None)`, `'3 own-unit move'` and `None`.
   - The wrong-readings strand case now includes it, and it strands nothing to depth 8. The reachable states at depth 8 are 4074 under both readings.
3. **`4389d500`: the docstring.** `_judged_content_moved` in `orchestrator/src/ssds/derivation/items.py` said "the design's proposal". It now says "the precedence integration design revision 18 states, accepted by SD-278, stakeholder record item 147". Only the comment text changed.
4. **`d190b076`: the relabels for revisions 12 and 13.**
   - **Revision 12** (`cases_gl_review_x.py`): five cases are relabelled `settled`, taking the module from 12 `proposed` to 7:
     - the four `REREVIEW` cases (`p8_..._naming_no_part_...`, `a_revoked_humans_unbound_item_level_nopass_...`, `a_revoked_item_level_nopass_naming_a_part_...`, `c66b_table`);
     - the post-amendment aggregate `the_recommended_design_strands_no_member_and_no_component_closes_them`.
   - **The companion: kept as history, not retargeted.** `every_relabelled_case_holds_under_the_binding_interim` keeps its claim about revision 11's population. Its check now excludes the five revision-12 relabels, named in a new set `REVISION_12`, because they compute on A13's `REREVIEW` leg and the interim lacks that leg by construction. Why history:
     - revision 12 itself proposes keeping the other interim companion (`the_binding_interim_design_strands_exactly_the_disclosed_adverse_members`) as history, so both are treated the same way;
     - the code still realizes the interim until row 2 (b) is built, so "every other settled case holds under the interim" is still worth pinning;
     - retargeting would make the case name false, and the G2 workplan, which I may not edit, refers to it by that name.

     I checked the exclusion: with `REVISION_12` emptied, the cases that miss under the interim are exactly those five. Both companions' why-texts and the module docstring say this.
   - **Revision 13** (`plan_cutover_gl.py`): from 64 `proposed` to 10; 54 are `settled`.
     - Settled: every S-39 and S-41 case (the 49 `case(...)` cases) and option B's S-40 cases except one (5).
     - Kept `proposed`: options A, C and D (3 cases each, 9 in all), as diagnostics of the unchosen options, as the G2 workplan says; and `pc_c77B_agent_class` (the reason is below).
     - The rules' internal design reading is still called `"proposed"`. Only the case labels changed.
   - `run_models.py`: only its module-list comment changed, to say batch 14 is decided and its holder-class default is still proposed.

## Mutant (item 1)
I added a frame-conditional branch to `Support.qualified`: the `/4` absent-list refusal applied only when the record's frame is a transformation frame in which the subject has a cutover (`frame_state(...).frame.cutovers`). The whole module, `test_phase_g_7bi_plan_cutover`, ran 35 tests: 32 passed and 3 failed.
- The new test failed in both subtests (`frame='ADMITTED'` and `frame='transformation'`, `'ACCEPT' != 'REJECT'`).
- The existing T37 support-level pin also failed (`system='ssds-rules/4'`, `True != False`).
- T42's cutover-frame tests passed under the mutant. So the mutant really is frame-conditional, and before this work only the `Support.qualified` pin killed it: no Admission-level test did.

I restored `support.py` with `git checkout`, and the module then ran 35 tests, all OK. The mutant was never committed.

## Test and model results
The load average was below 2 before every run, and jobs ran one at a time.
- **Record command:** the 21 listed modules ran once, with no `FAIL` line, and printed `done`. I created no new module, since the tests went into `test_phase_g_7bi_plan_cutover`, which is already in the list. That module alone ran 35 tests, OK.
- **The three extra modules:**
  - `test_conformance`: 13 tests, OK;
  - `test_phase_f_step4c`: 74 tests, OK;
  - `test_phase_f_step5d`: 10 tests, OK.
- **`run_models.py`:** exit 0, `OK`. All 23 S5 modules show 0 misses and 0 refuted readings not reproduced.
  - `cases_gl_l4m`: 49 cases, 1 proposed;
  - `cases_gl_review_x`: 56 cases, 7 proposed;
  - `plan_cutover_gl`: 64 cases, 10 proposed.
- **`git diff --check e5383ffe`:** clean, exit 0.

## Cases kept `proposed`, and why
- **`plan_cutover_gl`, holder-class dependent: `pc_c77B_agent_class`.** Its value is `(True, None)`: an agent's ACCEPTANCE counts when the list names `class:AGENT`. The qualification itself is accepted (SD-273: "a human, or `class:AGENT` if named"). But for that positive value to happen, an agent must be issued the derived `ACCEPT`. Only the holder-class default (REVIEWER when the list names a non-human class) does that, and the default is still proposed: G2 revision 13 flags it, and SD-273 names no holder. The test `test_t42_agent_class_named_gives_a_reviewer_holder` likewise calls it the proposed default.
- **No other case encodes the holder.** `condition3` returns only (holds, obligation label).
- **`plan_cutover_gl`, diagnostics:** the 9 cases of options A, C and D.
- **`cases_gl_review_x`:** the 7 diagnostics of revision 11, which also pin unselected alternatives: `unclosed_members_table`, `c65_table`, `d_replays_its_end_condition_not_a_revocation_flag`, `c66a_table`, `c67_table`, `c68_table` and `the_named_components_compute_the_minimum_on_w`.

## Anything that looked like it needed a behaviour change
None. Every item was done with tests, models and comments only.

## Answers
1. **Material findings:**
   - **F-1, closed:** before this work, no Admission-level test killed a frame-conditional `/4` absent-list mutant. T42 covers only the cutover frame, and only the `Support.qualified` pin killed it. Item 1 closes that gap.
   - **F-2, owed and not done (outside the brief):** `cases_gl_l4m`'s `end_9_is_read_last_at_a_head` still carries the label `proposed`, and `lifecycle_l4.py`'s docstring and `ORDERS` comment still say the precedence is "proposed". SD-278 accepted that precedence, so the case is due for `settled` like item 3's docstring. I left it because item 4 named only revisions 12 and 13.
   - **F-3, for the design owner:** integration design I1's end 3 (line 141, "the lifecycle model has no such event (owed)") and the end-9 models bullet (line 321, "stays owed") are now met by `fc0926be`. I did not edit the design.
   - **F-4, note:** the brief called `every_relabelled_case_holds_under_the_binding_interim` "the interim companion". G2 revision 12 gives that name to `the_binding_interim_design_strands_exactly_the_disclosed_adverse_members`; the other case is the one that conflicted. Both are dispositioned above.
2. **Realized results or gate evidence:** no. The test and model runs are qualification checks on symbolic fixtures and scratch signed ledgers, not realized scientific results. No real ledger was used and `~/.ssds` was not touched. The null envelope is not applicable.
3. **More than one variant:** one mutant variant, the frame-conditional branch above. It was run once as a kill check and reverted, and nothing was selected from it. For the revision-12 companion I weighed two options, keep-as-history and retarget, and chose history by the reasons above, without running the retargeted form. Its lineage: revision 12's evidence bullet, and the conflict in `round-218/run_models_relabelled.txt`.
