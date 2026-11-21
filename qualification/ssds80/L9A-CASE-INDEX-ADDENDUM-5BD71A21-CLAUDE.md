# L9a: case-to-test index, addendum (gate-lift plan revision 188, on `5bd71a21`)

Governing SSDP version: 7.2.1. Author: a Claude subagent, drafting L9a's closeout for the gate-lift plan
(`workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` §4.11, "L9a closed out"). This adds to the
[index](L9A-CASE-INDEX-1B4F00DE-CLAUDE.md) and does not rewrite it. It uses the index's paths (`M/`, `T/`, `S/`), its
levels (RA, FX, OL, none) and its rule that every case is also unexecuted on a real ledger (F1, C3, R109). Line numbers
are at `5bd71a21`. No code was changed. No model was run except the repository's `run_models.py --seeds` check, and
this addendum relabels no case.

**Labels since `e54d7aa4` (plan revision 187).** G2 workplan revision 10's bounded check passed, so the 31 selected
cases listed below as `proposed` are now `settled` in the case file; only
`the_unchanged_alternative_keeps_class_veto_and_endpoints` keeps `proposed`. The table keeps the labels at `5bd71a21`.

## 1. Stage S batch 10: `M/cases_gl_cutover.py` (48 cases)

Batch 10 was decided after the index was made (SD-227 to SD-232, record item 141). Its rows bound with G2 workplan
revision 10 at plan revision 187. They are listed here with the label the file gave them at `5bd71a21`:
- `settled`: decided by owner text;
- `proposed`: the recommended branch of C53, C55, C57 or C58, all now decided as recommended, except
  `the_unchanged_alternative_keeps_class_veto_and_endpoints`, the diagnostic of C57 (d)'s unselected alternative,
  which stays a diagnostic (round record, batch 10, "Decided");
- `provisional`: open on SERIOUS CHALLENGE SC-L9T1-1 (SD-226).

Each case's owner is the part of plan §4.11's parts table that builds what the case checks. That table names no
owner per case, so these assignments are this addendum's reading:
- 7a: the subject cutover record's window and form, and the frame's derivation;
- 7b-i: conditions 1-6 at the integrating admission;
- 7b-ii: a unit into `NATIVE`;
- 7b-iii: rollback;
- L9c: template 5 on the item-level review;
- L9b: SD-225's built interim, which SD-227 adopts.

| # | Case (line) | Item | Label | Expected | Owner | Test, level |
|---|---|---|---|---|---|---|
| 1 | a_cutover_record_carries_its_quiescence_list (74) | S-25 | proposed | `("OK", "OK")` | 7a; its unit element 7b-ii | none |
| 2 | an_empty_quiescence_list_is_admitted (78) | S-25 | proposed | `"OK"` | 7a | none |
| 3 | an_absent_quiescence_list_is_refused (84) | S-25 | proposed | `"SCHEMA_RECORD"` | 7a | none |
| 4 | a_run_listed_twice_is_refused (90) | S-25 | proposed | `"SCHEMA_RECORD"` | 7a | none |
| 5 | a_disposition_outside_the_three_is_refused (97) | S-25 | proposed | `("SCHEMA_RECORD", "SCHEMA_RECORD")` | 7a | none |
| 6 | a_rollback_record_names_its_baseline (101) | S-25 | proposed | `("OK", "OK")` | 7b-iii | none |
| 7 | a_rollback_without_its_baseline_is_a_missing_rollback (103) | S-25 | proposed | `"ENACTMENT_ROLLBACK"` | 7b-iii | none |
| 8 | a_rollback_to_ungoverned_is_refused_with_a_baseline (106) | S-25 | proposed | `"ENACTMENT_ROLLBACK"` | 7b-iii | none |
| 9 | a_baseline_is_immutable_identities_never_a_ref_name (110) | S-25 | proposed | `"SCHEMA_RECORD"` | 7b-iii | none |
| 10 | a_release_without_a_public_source_is_named_as_none (117) | S-25 | proposed | `"OK"` | 7b-iii | none |
| 11 | the_baselines_protocol_is_the_target_modes (122) | S-25 | proposed | `"ENACTMENT_ROLLBACK"` | 7b-iii | none |
| 12 | a_native_side_needs_the_shared_form (126) | S-25 | proposed | `("SCHEMA_RECORD", "SCHEMA_RECORD", "OK")` | 7a (subject), 7b-ii (unit); the third element is 6b's form, built | none for the `NATIVE` elements |
| 13 | native_to_native_is_neither_cutover_nor_rollback (132) | S-25 | proposed | `"SCHEMA_RECORD"` | 7a | none |
| 14 | no_transition_into_or_out_of_unclassified (137) | S-25 | proposed | `("REF_MODE", "REF_MODE")` | 7b-ii (into), 7b-iii (out of) | none. Possible conflict, not resolved: L9b reads a signed `UNCLASSIFIED` endpoint as `REF_TARGET` and leaves `REF_MODE` to a carrier really crossing `UNCLASSIFIED`, which no production genesis holds ([L9b record](L9B-REPAIR-SSDS-8.0.md) §4; `T/test_gate_lift_l9b.py:298`). The case expects `REF_MODE` for the signed form; on every reachable ledger the two give different tokens for the same signed record. For 7b-ii's and 7b-iii's detailing; the case is `settled` under SD-228 since `e54d7aa4`, so if their detailing cannot reconcile the two, the S-25 row is the owner |
| 15 | source_mode_readings_agree_by_construction (141) | S-25 | settled | `True` | 7a (definitional, a property of the model) | none owed beyond #16 |
| 16 | a_wrong_source_mode_is_refused_at_the_records_own_admission (145) | S-25 | proposed | `("REFUSED", "OK")` | 7a | none |
| 17 | a_subject_rolls_back_to_the_process_it_was_cut_over_from (151) | S-25 | proposed | `("ADMIT", "ENACTMENT_ROLLBACK")` | 7b-iii | none |
| 18 | a_subject_cut_over_from_ungoverned_has_no_rollback (164) | S-25 | provisional | `"ENACTMENT_ROLLBACK"` | 7b-iii (SC-L9T1-1) | none |
| 19 | a_subject_native_at_genesis_has_no_pre_cutover_baseline (173) | S-25 | proposed | `"ENACTMENT_ROLLBACK"` | 7b-iii (T2, the later Manual batch) | none |
| 20 | a_unit_rolls_back_into_a_legacy_subject (179) | S-25 | settled | `("ADMIT", "REF_TARGET", "ADMIT", "ADMIT", "ADMIT")` | 7b-iii | none |
| 21 | a_unit_that_entered_native_from_ungoverned_has_no_rollback (191) | S-25 | provisional | four `"ENACTMENT_ROLLBACK"` | 7b-iii (SC-L9T1-1) | none |
| 22 | the_signed_record_is_the_cutover_decision (207) | S-26 | proposed | `"ENACT"` | 7b-i | none |
| 23 | the_frame_derives_the_native_subjects_own_obligations (215) | S-26 | proposed | the frame's own obligations, no separate gate | 7a | none |
| 24 | condition_6_is_current_only_in_its_own_enactment (226) | S-26 | settled | `("PENDING", "ENACT")` | 7b-i | none |
| 25 | only_the_designated_human_records_it (230) | S-26 | settled | `("OK", "REFUSED", "REFUSED", "REFUSED")` | 7a | none |
| 26 | once_per_enactment_and_never_after_integration (241) | S-26 | settled | `("REFUSED", "REFUSED")` | 7a | none |
| 27 | an_unmet_condition_is_a_wait_not_a_new_iteration (245) | S-26 | settled | conditions 1-5 each `"PENDING"` | 7b-i (B9-G11: `ENACTMENT_CUTOVER` a non-merit wait) | none |
| 28 | condition_2_names_a_migration_equivalence_on_the_subject (254) | S-27 | proposed | `(True, False)` | 7b-i | none |
| 29 | an_unchanged_revision_holds_condition_2 (264) | S-27 | proposed | `True` | 7b-i | none |
| 30 | the_unchanged_alternative_keeps_class_veto_and_endpoints (273) | S-27 | proposed (diagnostic of the unselected alternative) | `(False, True, False, False, False, False)` | none: a diagnostic, not a build target | none |
| 31 | only_a_migration_class_equivalence_states_it (288) | S-27 | proposed | `False` | 7b-i | none |
| 32 | a_consumer_class_or_vetoed_equivalence_does_not (295) | S-27 | settled | `(False, False)` | 7b-i | none |
| 33 | an_equivalence_states_its_recorded_direction (300) | S-27 | proposed | `False` | 7b-i | none |
| 34 | a_meaning_change_in_the_carrier_is_not_separately_governed (304) | S-27 | proposed | `False` | 7b-i | none |
| 35 | a_units_cutover_reads_the_moved_unit_only (311) | S-27 | settled | `(True, False, True)` | 7b-ii | none |
| 36 | a_drifted_cause_integrates_unaccepted_on_the_built_rules (317) | S-28 | settled (a fact about the rules at `1b4f00de`) | `("INTEGRATE", [("o", "UNPARSEABLE")])` | none: SD-225's interim (L9b item 5) replaced this behaviour | none at HEAD, by design. L9b's drift test fails on `1b4f00de`'s source (L9b record, "Discrimination") |
| 37 | option_a_refuses_the_drifted_integration_as_a_wait (326) | S-28 | proposed | `("PENDING", [])` | L9b (built) | RA: `T/test_gate_lift_l9b.py:374`, lines 393-398 (`OBLIGATION_PREDICATE_UNMET`, not on merits, `X` not integrated) |
| 38 | option_a_integrates_once_a_review_records_the_current_cause (331) | S-28 | proposed | `("INTEGRATE", [])` | L9b (built) | RA: `T/test_gate_lift_l9b.py:374`, lines 399-406 (the re-review admitted, then `ACCEPT`) |
| 39 | option_a_integrates_when_no_current_uncertainty_is_stated (336) | S-28 | proposed | `("INTEGRATE", [])` | L9b (built: `S/derivation/workflow.py:1274-1275` is true when none is stated) | none of this case's form |
| 40 | the_interim_holds_an_items_candidate_and_ends_a_principals (342) | S-28 | proposed | four elements: item pending with `REVALIDATE(review)`; principal ended "4 review lost"; both integrate with no uncertainty | L9b (built) | RA (partial): `T/test_gate_lift_l9b.py:374` (the item branch, `REVALIDATE(review)` at line 388); `:416` (the principal branch, "4 review lost", `CONTRACT` `READY`). The two no-uncertainty elements are untested |
| 41 | the_interim_reads_qualification_not_the_attempt (352) | S-28 | proposed | six elements, before any attempt | L9b (built) | none of this case's form |
| 42 | the_interim_needs_a_passing_review (365) | S-28 | proposed | `(("PENDING", None), ("PENDING", None))` | L9b (built) | none |
| 43 | two_drifted_parts_leave_two_uncertainties_on_the_built_rules (371) | S-28 | settled (a fact about the rules at `1b4f00de`) | `[("o1", "B"), ("o2", "B")]` | L9c (unreachable while item-level reviews are gated, C9-G1) | none |
| 44 | at_most_one_fails_on_the_built_rules (378) | S-28 | settled (as #43) | `False` | L9c | none |
| 45 | option_a_leaves_nothing_carried (382) | S-28 | proposed | `(True, True)` | L9c | none |
| 46 | an_unintegrated_iteration_is_not_judged_work (387) | S-28 | settled | `[]` | L9c (with F-S28b, `S/derivation/briefing.py:456-459`) | none |
| 47 | only_each_parts_latest_integration_is_judged (394) | S-28 | settled | `[]` | L9c | none |
| 48 | a_re_attested_enactment_is_read_on_its_current_result (399) | S-28 | settled | `[]` | L9c (with F-S28b's first-result brief) | none |

**Counts.** By item: S-25 21 (17 `proposed`, 2 `provisional`, 2 `settled`), S-26 6 (2 `proposed`), S-27 8
(6 `proposed`), S-28 13 (7 `proposed`). These match the round record and the plan's revision 185 (A3).
- By owner, a case split across parts counted under its first: 7a 12 (#1-#5, #12, #13, #15, #16, #23, #25, #26),
  7b-i 9, 7b-ii 2 (#14, #35; also the unit elements of #1 and #12), 7b-iii 11, L9b 6 (built), L9c 6, none 2 (#30,
  #36).
- **Unbuilt:** every S-25, S-26 and S-27 case, and S-28's L9c cases.
- **Built:** S-28's #37-#42 (SD-225's interim, L9b item 5, integrated at `65e8d629`). #37, #38 and #40 are exercised
  through the real Admission in part. #39, #41 and #42 have no test of their form.

## 2. R198's rows after L9b

The index marked five S-5 cases UNMATCHED under R198 (its `cases_a11_model` table, #71, #72, #74, #75, #76). L9b
repaired the tokens: each leads its lifecycle `EntryInvalid` reason at the lifecycle gate, and nothing is appended
([L9b record](L9B-REPAIR-SSDS-8.0.md) §4; `T/test_gate_lift_l9b.py:248-336`, `L8kTokens`, on L8k's signed `/3`
fixture). "RA" below means the tests cover the token at the real lifecycle gate; they use `LEGACY` to `LEGACY'`
crossings, not every case's exact crossing (some involve `UNGOVERNED`), which hold by reading `mode_moves.py:138-160`.

| Index # | Case | Now |
|---|---|---|
| 70 | record_must_name_the_two_modes | RA: `REF_TARGET` leads the refusal of signed modes off the legal crossing (`:298`). The index's finding P2 is matched at the lifecycle gate |
| 71 | every_unit_transition_declares_the_carriers_frame | the non-`NATIVE` element: RA, `ENACTMENT_FRAME` for an `ADMITTED` frame and a foreign one (`:285`), and an ended carrier (`:314`). The `NATIVE` element waits on 7b-ii |
| 72 | frame_checked_whatever_the_modes | the non-`NATIVE` element: RA as #71. The `NATIVE` rollback element waits on 7b-iii |
| 74 | no_unit_transition_into_or_out_of_unclassified | still unmatched: `REF_MODE` is unraised because no production genesis holds an `UNCLASSIFIED` mode (L9b's check N1). The signed-endpoint form is `REF_TARGET` (`:298`) |
| 75 | move_out_of_legacy_needs_the_release | the refusal element: RA, `ENACTMENT_RELEASE` for a missing or inapplicable release (`:291`). At integration a missing approval stays `ENACTMENT_MISSING` (`:332`), and a release that goes stale after the approval reads `ENACTMENT_MISSING` there too, with no `ENACTMENT_RELEASE` (L9b N4 (b), disclosed) |
| 76 | move_from_legacy_into_native_needs_the_release | waits on 7b-ii |

## 3. A11 #10: `move_out_of_native_is_a_rollback_to_legacy_only` (index #79)

The case is at `M/cases_a11_model.py:471-476`. It expects `("ENACTMENT_ROLLBACK", "ADMIT", "ENACTMENT_ROLLBACK")`:
a move out of `NATIVE` without a rollback; one with a rollback to `LEGACY(p)`; one with a rollback to `UNGOVERNED`.
Batch 10's B9-G11 reading, under S-25's shared form (SD-228), maps it this way (round record, batch 10, "Readings
without a Stage S item"):
- **Elements 1 and 3** (a record naming no baseline; a rollback to `UNGOVERNED`): refused at the record's own
  admission, as a lifecycle `EntryInvalid` reason with no merit class.
- **Element 2:** admitted.
- **No record at all:** a move out of `NATIVE` with no record at integration stays `STRUCT_MODE_MIXED`. That is not
  this case.

Where the token sits (B9-G19) is deferred to 7b-iii on R198's pattern. An integration-time case, if 7b-iii finds
one, is non-merit. The case is unbuilt and waits on 7b-iii, as the index says, now with this mapping.

## 4. S-9: `incomplete_routes_to_next_iteration_within_budget` (index, `cases_gl_adoption_result` #13)

This was verified for the plan's L9a closeout (plan §4.11, "S-9's `INCOMPLETE` route").
- The case's `("NEXT_ITERATION", "COORDINATE")` holds for a **result-intrinsic** `INCOMPLETE`. That one ends `X`
  (`S/derivation/items.py:378-379`), and the item re-dispatches within budget or takes the `budget-spent` chain
  (`:1418-1423`).
- For a **state-dependent** `INCOMPLETE` (evidence not yet realized, a stale HAS), SD-165 and the integration
  design's I1 keep `X` pending with no budget spent (`:1392-1393`, `state_waits` at `:419`). There the case's value
  does not hold, and the case file is stale.
- Tests: `T/test_gate_lift_l4d.py:208-232`. The `COORDINATE` half at a spent budget is untested for `INCOMPLETE`.
- Not a defect, and the case is not relabelled. Whether catalogue §13.7's and §14.4's wording needs a clarification
  in the SD-120 batch is left for the stakeholder.
