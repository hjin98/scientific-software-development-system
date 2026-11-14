| Case | Kind | Final result | First discriminating test |
|---|---|---|---|
| M00_noop | noop | SURVIVED |  |
| M01_no_missing_trigger | product | KILLED | ERROR: test_reconsult_when_none_stands (tests.ssds.test_gate_lift_l8h.Triggers.test_reconsult_when_none_stands) |
| M02_no_unqualified_trigger | product | KILLED | FAIL: test_reconsult_after_unqualified (tests.ssds.test_gate_lift_l8h.Triggers.test_reconsult_after_unqualified) |
| M03_no_age_trigger | product | KILLED | FAIL: test_policy_positions_inclusive_and_applies_to_adverse (tests.ssds.test_gate_lift_l8h.Triggers.test_policy_positions_inclusive_and_applies_to_adverse) [ACCEPTED] |
| M04_exclusive_age | product | KILLED | FAIL: test_policy_positions_inclusive_and_applies_to_adverse (tests.ssds.test_gate_lift_l8h.Triggers.test_policy_positions_inclusive_and_applies_to_adverse) [ACCEPTED] |
| M05_wall_clock_age | product | KILLED | FAIL: test_policy_positions_inclusive_and_applies_to_adverse (tests.ssds.test_gate_lift_l8h.Triggers.test_policy_positions_inclusive_and_applies_to_adverse) [ACCEPTED] |
| M06_no_aged_adverse | product | KILLED | FAIL: test_policy_positions_inclusive_and_applies_to_adverse (tests.ssds.test_gate_lift_l8h.Triggers.test_policy_positions_inclusive_and_applies_to_adverse) [NOT_ACCEPTED] |
| M07_oldest_latest | product | KILLED | FAIL: test_reconsult_after_unqualified (tests.ssds.test_gate_lift_l8h.Triggers.test_reconsult_after_unqualified) |
| M08_wrong_local_target | product | KILLED | FAIL: test_pin_moved_and_frames_use_current_triple_without_io (tests.ssds.test_gate_lift_l8h.MoreStanding.test_pin_moved_and_frames_use_current_triple_without_io) |
| M09_missed_compromise | product | KILLED | FAIL: test_compromise_retires_observation_and_advisory (tests.ssds.test_gate_lift_l8h.Compromised.test_compromise_retires_observation_and_advisory) |
| M10_unqualified_supersedes | product | KILLED | FAIL: test_import_survives_latest_unqualified_and_advisory_returns (tests.ssds.test_gate_lift_l8h.LaterUnqualified.test_import_survives_latest_unqualified_and_advisory_returns) |
| M11_historical_accepted | product | KILLED | FAIL: test_unaccepted_tip_retires_advisory_but_old_import_remains (tests.ssds.test_gate_lift_l8h.Producer.test_unaccepted_tip_retires_advisory_but_old_import_remains) |
| M12_wrong_subject | product | KILLED | ERROR: test_newer_recorded_only_when_different_same_qualified_derivation (tests.ssds.test_gate_lift_l8h.Producer.test_newer_recorded_only_when_different_same_qualified_derivation) |
| M13_wrong_head | product | KILLED | ERROR: test_newer_recorded_only_when_different_same_qualified_derivation (tests.ssds.test_gate_lift_l8h.Producer.test_newer_recorded_only_when_different_same_qualified_derivation) |
| M14_omitted_producer | product | KILLED | ERROR: test_newer_recorded_only_when_different_same_qualified_derivation (tests.ssds.test_gate_lift_l8h.Producer.test_newer_recorded_only_when_different_same_qualified_derivation) |
| M15_local_rev_comparison | product | KILLED | FAIL: test_scope_only_unequal_triple_does_not_mean_newer_revision (tests.ssds.test_gate_lift_l8h.Advisory.test_scope_only_unequal_triple_does_not_mean_newer_revision) |
| M16_git_comparison | product | KILLED | FAIL: test_scope_only_unequal_triple_does_not_mean_newer_revision (tests.ssds.test_gate_lift_l8h.Advisory.test_scope_only_unequal_triple_does_not_mean_newer_revision) |
| M17_key_omits_external | product | KILLED | FAIL: test_newer_revision_is_advisory_with_distinct_local_keys (tests.ssds.test_gate_lift_l8h.Advisory.test_newer_revision_is_advisory_with_distinct_local_keys) |
| M18_key_adds_plan | product | KILLED | FAIL: test_issue_plan_survives_routing_change_and_condition_retirement (tests.ssds.test_gate_lift_l8h.IssueBasis.test_issue_plan_survives_routing_change_and_condition_retirement) (standing='plan.other') |
| M19_subject_latch | product | KILLED | ERROR: test_declining_answers_without_latching (tests.ssds.test_gate_lift_l8h.Advisory.test_declining_answers_without_latching) |
| M20_advisory_blocks | product | KILLED | FAIL: test_two_governed_integrations (tests.ssds.test_gate_lift_l8h.MultiRepository.test_two_governed_integrations) |
| M21_wrong_answer_outcomes | product | KILLED | FAIL: test_declining_answers_without_latching (tests.ssds.test_gate_lift_l8h.Advisory.test_declining_answers_without_latching) |
| M22_ignore_issue_role | product | KILLED | FAIL: test_invalid_outcome_and_unbound_agent_do_not_answer (tests.ssds.test_gate_lift_l8h.Advisory.test_invalid_outcome_and_unbound_agent_do_not_answer) |
| M23_head_plan_contract | product | KILLED | ERROR: test_issue_plan_survives_routing_change_and_condition_retirement (tests.ssds.test_gate_lift_l8h.IssueBasis.test_issue_plan_survives_routing_change_and_condition_retirement) (standing='plan.other') |
| M24_own_result_recursion | product | KILLED | FAIL: test_real_principal_amend_and_post_answer_contract (tests.ssds.test_gate_lift_l8h.PrincipalUpdates.test_real_principal_amend_and_post_answer_contract) |
| M25_guard_retained | product | KILLED | ERROR: test_unaccepted_tip_retires_advisory_but_old_import_remains (tests.ssds.test_gate_lift_l8h.Producer.test_unaccepted_tip_retires_advisory_but_old_import_remains) |
| M26_guards_broadly_lifted | product | KILLED | FAIL: test_schema_valid_newer_is_admitted_other_guards_remain (tests.ssds.test_gate_lift_l8h.AtAdmission.test_schema_valid_newer_is_admitted_other_guards_remain) |
| M27_partial_consumer_absent | product | KILLED | ERROR: test_newer_recorded_only_when_different_same_qualified_derivation (tests.ssds.test_gate_lift_l8h.Producer.test_newer_recorded_only_when_different_same_qualified_derivation) |
| M28_absorption_proxy | qualification-instrument | KILLED | FAIL: test_two_governed_integrations (tests.ssds.test_gate_lift_l8h.MultiRepository.test_two_governed_integrations) |
| M29_wrong_display_outcomes | product | KILLED | FAIL: test_newer_revision_is_advisory_with_distinct_local_keys (tests.ssds.test_gate_lift_l8h.Advisory.test_newer_revision_is_advisory_with_distinct_local_keys) |
| M30_standing_accepted_only | product | KILLED | FAIL: test_default_accepted_and_adverse_no_automatic_reconsult (tests.ssds.test_gate_lift_l8h.Triggers.test_default_accepted_and_adverse_no_automatic_reconsult) [NOT_ACCEPTED] |
| M31_scope_only_triggers | product | KILLED | FAIL: test_scope_only_unequal_triple_does_not_mean_newer_revision (tests.ssds.test_gate_lift_l8h.Advisory.test_scope_only_unequal_triple_does_not_mean_newer_revision) |
| M32_newer_without_acceptance | product | KILLED | FAIL: test_unaccepted_tip_retires_advisory_but_old_import_remains (tests.ssds.test_gate_lift_l8h.Producer.test_unaccepted_tip_retires_advisory_but_old_import_remains) |
| M33_advisory_agent_task | product | KILLED | FAIL: test_reconsult_when_none_stands (tests.ssds.test_gate_lift_l8h.Triggers.test_reconsult_when_none_stands) |
| M34_no_standing_base | product | KILLED | FAIL: test_blocked_and_revoked_observations (tests.ssds.test_gate_lift_l8h.Triggers.test_blocked_and_revoked_observations) |
