"""Gate-lift plan Stage S round, batch 6 cases (L4), revision 1: S-11 to S-14 (``rebase_gl``).

Expectations are written from the accepted Manual §5.10 (b), §7.2, §7.4, §7.6, §8.3 steps 2, 7, 9, §9.1, §10.4,
§18.4-§18.5, catalogue §7.6, §8.3 step 2, §10.4, §11.5 (3), §18.4, Phase F's F33, F38 and F39, F-b (SD-117) and the
gate-lift plan's R32, never from running the rules. ``refutes`` names the source each refuted reading is raised
against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from rebase_gl import PLACEMENTS, adopting_integration, after_two_moves, rebase, rebase_route, step9, \
    structural_record_counts

# S-11: two head moves (the batch check's B3 probes)
X = ({"u": {"x": "1"}}, {"u": {"x": "2"}})            # B: x=1, C: x=2
T1 = {"u": {"x": "2"}}                                # the head makes the candidate's change too
T2_ON = {"u": {"x": "3"}}                             # then changes it again
T2_BACK = {"u": {"x": "1"}}                           # or reverts it
# a structural record: the head admits the declaration change the candidate authored
XD = ({"u": {"decl": "D3"}}, {"u": {"decl": "D2"}})
TD = {"u": {"decl": "D2"}}

# S-13
B = {"code": {1: "a", 2: "b"}, "doc": {1: "d"}, "notes": {1: "n"}}
C = {"code": {1: "a", 2: "B"}, "doc": {1: "d"}, "notes": {1: "n"}}
T_UNRELATED = {"code": {1: "a", 2: "b"}, "doc": {1: "d"}, "notes": {1: "N"}}
T_READ = {"code": {1: "a", 2: "b"}, "doc": {1: "D"}, "notes": {1: "n"}}
T_OWN_DISJOINT = {"code": {1: "A", 2: "b"}, "doc": {1: "d"}, "notes": {1: "n"}}
T_CONFLICT = {"code": {1: "a", 2: "X"}, "doc": {1: "d"}, "notes": {1: "n"}}

CASES = [
    # S-11 --------------------------------------------------------------------------------------------------------
    S5Case("two_moves_chain_the_rebase",
           "catalogue §7.6, §8.3 step 2: X' = (B', C') with tree(C') = merge3(B, B', C); a second rebase is of X'",
           {"u": {"x": "3"}},
           {"settled": lambda: after_two_moves(X, T1, T2_ON),
            "merge_at_head": lambda: after_two_moves(X, T1, T2_ON, reading="merge_at_head")},
           {"merge_at_head": "catalogue §7.6, §8.3 step 2; Phase F 5e, F33"}),
    S5Case("a_revert_after_a_rebase_keeps_the_rebased_tree", "the chained rebase (§8.3 step 2)", {"u": {"x": "1"}},
           {"settled": lambda: after_two_moves(X, T1, T2_BACK),
            "merge_at_head": lambda: after_two_moves(X, T1, T2_BACK, reading="merge_at_head")},
           {"merge_at_head": "catalogue §8.3 step 2"}),
    S5Case("a_structural_record_needs_an_unchanged_delta",
           "§7.6: a structural record also needs Δ_Σ(X') = Δ_Σ(X); the head admitted the same declaration change",
           False,
           {"settled": lambda: structural_record_counts(XD, TD),
            "merge_at_head": lambda: structural_record_counts(XD, TD, reading="merge_at_head")},
           {"merge_at_head": "Manual §7.6, catalogue §7.6"}),
    S5Case("a_conflicting_rebase_is_a_new_iteration", "Manual §7.4, §11.5 (K3)", "NEW_ITERATION",
           {"settled": lambda: rebase((B, C), T_CONFLICT)}),
    # S-12 --------------------------------------------------------------------------------------------------------
    S5Case("a_step_nine_race_absorbs_and_revalidates", "Manual §8.3 step 9, §9.1; F38", "ABSORB_THEN_REVALIDATE",
           {"settled": lambda: step9("h2", "h1"), "reject_on_move": lambda: step9("h2", "h1", reading="reject_on_move")},
           {"reject_on_move": "Manual §8.3 step 9, §9.1 (never rejected outright)"}),
    S5Case("a_pending_publication_halts_only_when_an_absorption_is_needed", "F39, §22.3",
           ("HALT_22_3", "VALIDATE"),
           {"settled": lambda: (step9("h2", "h1", pending_publication=True),
                                step9("h1", "h1", pending_publication=True))}),
    # S-13 --------------------------------------------------------------------------------------------------------
    S5Case("a_clean_change_to_an_own_unit_is_a_new_iteration",
           "Manual §8.3 step 7 (judged content no longer matching is refused as a new iteration), §5.10 (b) (W is "
           "content in the candidate's merged tree); catalogue §10.4, which Manual §10.4 makes the route's one "
           "statement", "NEW_ITERATION",
           {"settled": lambda: rebase_route(B, T_OWN_DISJOINT, C, set()),
            "clean_merge_revalidates": lambda: rebase_route(B, T_OWN_DISJOINT, C, set(),
                                                            reading="clean_merge_revalidates")},
           {"clean_merge_revalidates": "Manual §8.3 step 7, §5.10 (b), §10.4; catalogue §10.4"}),
    S5Case("a_change_to_a_read_unit_revalidates_the_result_first",
           "catalogue §10.4: a clean rebase that makes the task result or review non-current derives its REVALIDATE, "
           "the task result's first; §31's read-only-change case", ("REVALIDATE", "TASK_RESULT_FIRST"),
           {"settled": lambda: rebase_route(B, T_READ, C, {"doc"})}),
    S5Case("an_unrelated_change_keeps_the_records", "§7.6: a frame record counts where every entry holds",
           "RECORDS_HOLD", {"settled": lambda: rebase_route(B, T_UNRELATED, C, {"doc"})}),
    S5Case("a_conflict_is_a_new_iteration", "K3", "NEW_ITERATION",
           {"settled": lambda: rebase_route(B, T_CONFLICT, C, set())}),
    # S-14 --------------------------------------------------------------------------------------------------------
    S5Case("no_placement_of_the_absorb_admits_an_adopting_integration",
           "catalogue §18.4 (an ABSORB enacts at its admission), F-b/SD-117 (only a human's disposition stands), "
           "§11.5 (3) (no new judgment), Manual §18.5, gate-lift R32: none yields ADOPT",
           ("REF_TRANSFORMATION", "NOT_STANDING", "NO_NEW_JUDGMENT", "NO_AUTHORITY"),
           {"settled": lambda: tuple(adopting_integration(p) for p in PLACEMENTS)}),
]
