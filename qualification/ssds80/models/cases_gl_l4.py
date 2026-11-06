"""Gate-lift plan Stage S round, batch 6 cases (L4), revision 1: S-11 to S-14 (``rebase_gl``).

Expectations are written from the accepted Manual §5.10 (b), §7.2, §7.4, §7.6, §8.3 steps 2, 7, 9, §9.1, §10.4,
§18.4-§18.5, catalogue §7.6, §8.3 step 2, §10.4, §11.5 (3), §18.4, Phase F's F33, F38 and F39, F-b (SD-117) and the
gate-lift plan's R32, never from running the rules. ``refutes`` names the source each refuted reading is raised
against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from rebase_gl import PLACEMENTS, adopting_integration, merge3, rebase, rebase_frame_record, rebase_route, step9

# S-11: a record declaring a rebase frame (catalogue §8.3 step 2)
X = ({"u": {"x": "1"}, "v": {"y": "1"}}, {"u": {"x": "2"}, "v": {"y": "1"}})   # the candidate changes u
T1 = {"u": {"x": "1"}, "v": {"y": "2"}}                                      # the head changes v only
A = (("abs1", ("u", "scope")),)

# S-13
B = {"code": {1: "a", 2: "b"}, "doc": {1: "d"}, "notes": {1: "n"}}
C = {"code": {1: "a", 2: "B"}, "doc": {1: "d"}, "notes": {1: "n"}}
T_UNRELATED = {"code": {1: "a", 2: "b"}, "doc": {1: "d"}, "notes": {1: "N"}}
T_READ = {"code": {1: "a", 2: "b"}, "doc": {1: "D"}, "notes": {1: "n"}}
T_OWN_DISJOINT = {"code": {1: "A", 2: "b"}, "doc": {1: "d"}, "notes": {1: "n"}}
T_CONFLICT = {"code": {1: "a", 2: "X"}, "doc": {1: "d"}, "notes": {1: "n"}}

CASES = [
    # S-11 --------------------------------------------------------------------------------------------------------
    S5Case("a_rebase_frame_record_with_the_pinned_merge_is_admitted",
           "catalogue §8.3 step 2: a record declaring the frame of a rebase X' carries (B', C', A') and the "
           "transformation it rebases; Admission checks tree(C') is the pinned merge and A' = A; §7.6 'A rebase "
           "produces X''", "ADMIT",
           {"settled": lambda: rebase_frame_record(X, A, {"base": T1, "candidate": merge3(X[0], T1, X[1]), "adopts": A}),
            "merge_at_head": lambda: rebase_frame_record(X, A, {"base": T1, "candidate": merge3(X[0], T1, X[1]),
                                                                "adopts": A}, reading="merge_at_head")},
           {"merge_at_head": "catalogue §7.6, §8.3 step 2; SD-69's rebase frame; Phase F 5e"}),
    S5Case("another_tree_or_adoption_set_is_refused", "catalogue §8.3 step 2", ("REF_TRANSFORMATION",
                                                                              "REF_TRANSFORMATION"),
           {"settled": lambda: (rebase_frame_record(X, A, {"base": T1, "candidate": X[1], "adopts": A}),
                                rebase_frame_record(X, A, {"base": T1, "candidate": merge3(X[0], T1, X[1]),
                                                           "adopts": ()}))}),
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
    S5Case("the_head_making_the_candidates_own_change_is_a_new_iteration",
           "catalogue §10.4 ('a rebase over a change to one of the candidate's own changed units ... is a new "
           "iteration'), which Manual §10.4 makes the route's statement, also where the merged content equals W",
           "NEW_ITERATION",
           {"settled": lambda: rebase_route(B, {**B, "code": C["code"]}, C, set()),
            "content_equality": lambda: rebase_route(B, {**B, "code": C["code"]}, C, set(), reading="content_equality")},
           {"content_equality": "catalogue §10.4; Manual §10.4"}),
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
           "an enumeration of the texts (an illustration): catalogue §18.4 (an ABSORB enacts at its admission), "
           "F-b/SD-117 (only a human's disposition stands), §11.5 (3) (no new judgment), Manual §18.5, gate-lift "
           "R32: none yields ADOPT for a governance-affecting delta",
           ("REF_TRANSFORMATION", "NOT_STANDING", "NO_NEW_JUDGMENT", "NO_AUTHORITY"),
           {"settled": lambda: tuple(adopting_integration(p) for p in PLACEMENTS)}),
]
