"""Gate-lift plan Stage S round, batch 6 cases (L4): S-11 to S-14 (``rebase_gl``).

Expectations are written from the accepted Manual §7.2, §7.4, §7.6, §8.2, §8.3, §9.1, §11.5, catalogue §7.3,
§8.3, §10.4, §11.5 (3), §18.4-§18.5, the register's S-2 and S-8 rows and Phase F's F33 and F38, never from running
the rules. ``refutes`` names the source each refuted reading is raised against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from rebase_gl import adopting_integration, c_prime, integrate, merge3, rebase_route, step9

B = {"code": {1: "a", 2: "b"}, "doc": {1: "d"}, "notes": {1: "n"}}
C = {"code": {1: "a", 2: "B"}, "doc": {1: "d"}, "notes": {1: "n"}}                 # the candidate: code line 2
T_UNRELATED = {"code": {1: "a", 2: "b"}, "doc": {1: "D"}, "notes": {1: "n"}}       # the head moved: doc only
T_OWN_DISJOINT = {"code": {1: "A", 2: "b"}, "doc": {1: "d"}, "notes": {1: "n"}}    # code line 1, merges
T_CONFLICT = {"code": {1: "a", 2: "X"}, "doc": {1: "d"}, "notes": {1: "n"}}        # code line 2 differently

D1 = ("abs1", ("u", "scope"))

CASES = [
    # S-11 --------------------------------------------------------------------------------------------------------
    S5Case("clean_rebase_integrates_the_merge_at_head",
           "Manual §8.2, §9.1: validated against the head it is appended on, never rejected outright; §7.6 admits "
           "exactly M_n(X)", "INTEGRATE",
           {"settled": lambda: integrate(B, T_UNRELATED, C)[0],
            "dispatcher_rebase": lambda: integrate(B, T_UNRELATED, C, reading="dispatcher_rebase")},
           {"dispatcher_rebase": "Manual §8.2, §9.1 (no producer of C' exists, catalogue §11.5 (3) reads either way)"}),
    S5Case("the_materialized_rebase_is_the_same_tree",
           "catalogue §8.3 step 2: tree(C') = merge3(B, B', C); at B' = T_n that is M_n(X)", True,
           {"settled": lambda: integrate(B, T_UNRELATED, C)[1] == integrate(T_UNRELATED, T_UNRELATED,
                                                                              c_prime(B, T_UNRELATED, C))[1]}),
    S5Case("a_conflicting_rebase_is_a_new_iteration", "Manual §7.4, §11.5 (K3)", "NEW_ITERATION",
           {"settled": lambda: integrate(B, T_CONFLICT, C)}),
    # S-12 --------------------------------------------------------------------------------------------------------
    S5Case("a_step_nine_race_absorbs_and_revalidates", "Manual §8.3 step 9; F38", "ABSORB_THEN_REVALIDATE",
           {"settled": lambda: step9("h2", "h1"), "reject_on_move": lambda: step9("h2", "h1", reading="reject_on_move")},
           {"reject_on_move": "Manual §8.3 step 9, §9.1 (never rejected outright)"}),
    S5Case("a_stale_base_is_no_head_moved", "the merge at the head (S-11); §8.4 lists the code but no step emits it",
           "INTEGRATE",
           {"settled": lambda: integrate(B, T_UNRELATED, C)[0],
            "reject_on_move": lambda: integrate(B, T_UNRELATED, C, reading="reject_on_move")},
           {"reject_on_move": "Manual §9.1"}),
    S5Case("a_pending_publication_halts", "F39: §22.3 governs, not a code", "HALT_22_3",
           {"settled": lambda: step9("h2", "h1", pending_publication=True)}),
    # S-13 --------------------------------------------------------------------------------------------------------
    S5Case("own_unit_changed_both_sides_merging_cleanly_revalidates",
           "Manual §11.5 (a clean rebase re-derives conformance; review re-requested only where its basis no longer "
           "holds), §7.2; catalogue §7.3 (a unit changed on both sides is judged at its merged revision)",
           ("REVALIDATE", "TASK_RESULT_FIRST"),
           {"settled": lambda: rebase_route(B, T_OWN_DISJOINT, C, {"code": C["code"]}),
            "own_unit_is_new_iteration": lambda: rebase_route(B, T_OWN_DISJOINT, C, {"code": C["code"]},
                                                              reading="own_unit_is_new_iteration")},
           {"own_unit_is_new_iteration": "Manual §11.5 (only a rebase that does not apply cleanly is a new "
                                         "iteration); catalogue §7.3's output row"}),
    S5Case("an_unrelated_change_keeps_the_records", "§7.6: a frame record counts where every entry holds",
           "RECORDS_HOLD", {"settled": lambda: rebase_route(B, T_UNRELATED, C, {"code": C["code"]})}),
    S5Case("a_change_to_a_unit_the_records_read_revalidates",
           "catalogue §10.4, §31's read-only-change case: a clean rebase that makes the result or review non-current "
           "derives its REVALIDATE, the task result's first", ("REVALIDATE", "TASK_RESULT_FIRST"),
           {"settled": lambda: rebase_route(B, T_UNRELATED, C, {"code": C["code"], "doc": B["doc"]})}),
    S5Case("a_conflict_is_still_a_new_iteration", "K3", "NEW_ITERATION",
           {"settled": lambda: rebase_route(B, T_CONFLICT, C, {"code": C["code"]})}),
    # S-14 --------------------------------------------------------------------------------------------------------
    S5Case("an_adopting_integration_needs_a_standing_human_absorb",
           "S-2: only an attested human's ABSORB stands; §18.5 (no authority by presence)", "REF_ADOPTION",
           {"settled": lambda: adopting_integration([D1], {D1[1]: "abs1"}, set()),
            "result_a_suffices": lambda: adopting_integration([D1], {D1[1]: "abs1"}, set(), reading="result_a_suffices")},
           {"result_a_suffices": "S-2 register row; Manual §18.5"}),
    S5Case("with_it_the_integration_adopts", "catalogue §8.3 step 4 (a)", "ADOPT",
           {"settled": lambda: adopting_integration([D1], {D1[1]: "abs1"}, {D1})}),
    S5Case("the_integration_request_carries_no_absorb",
           "catalogue §11.5 (3): references and no new judgment; an agent's ABSORB is no human's", "AUTH_ROLE_KIND",
           {"settled": lambda: adopting_integration([D1], {D1[1]: "abs1"}, set(), request_absorb=True),
            "absorb_in_request": lambda: adopting_integration([D1], {D1[1]: "abs1"}, set(), request_absorb=True,
                                                             reading="absorb_in_request")},
           {"absorb_in_request": "catalogue §11.5 (3); S-2"}),
    S5Case("a_delta_no_longer_current_refuses_the_transformation", "S-8's rebase rule at the merge at the head",
           "REF_TRANSFORMATION", {"settled": lambda: adopting_integration([D1], {D1[1]: "abs7"}, {D1})}),
]

assert merge3(B, T_UNRELATED, C) != "CONFLICT"
