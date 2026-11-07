"""Gate-lift plan §4.6, L4m cases: the pending candidate's lifecycle (``lifecycle_l4``) and I5's branches, readback,
guard and acting (``branches_l4``).

Expectations are written from the accepted texts each case names (catalogue §7.1, §7.4, §8.3 steps 2-7, §10.2-§10.4,
§12.3, §13.4; the integration design I1-I5 and I8, accepted as SD-164 to SD-170; gate-lift plan §4.6's readings),
never from running the rules. ``refutes`` names the source each refuted reading is raised against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
import branches_l4 as Bm
from lifecycle_l4 import run, strands

DEPTH = 7
WAIT = "WAITING pending-candidate"


def _obs(events, reading="settled"):
    got = run(events, reading)
    return None if got is None else got[0]


def _end(events, reading="settled"):
    got = run(events, reading)
    return None if got is None else got[2]


def _route(events, reading="settled"):
    got = run(events, reading)
    return None if got is None else got[1]


# ---------------------------------------------------------------- branch scenarios (toy commits)

BT = {"code": "c0", "doc": "d0"}
Bc = Bm.commit(BT, (), "genesis")
H = Bm.commit({"code": "c0", "doc": "d1"}, (Bc,), "an unrelated admitted change")
C1 = Bm.commit(BT, (Bc,), "drift, nothing to change\n\nSSDS-Envelope: e1")       # empty, C != B (SD-171)
C2 = Bm.commit(BT, (Bc,), "drift, nothing to change\n\nSSDS-Envelope: e2")
X1, X2 = (Bc, C1, ()), (Bc, C2, ())
C3 = Bm.commit({"code": "c1", "doc": "d0"}, (Bc,), "a change\n\nSSDS-Envelope: e3")
X3 = (Bc, C3, ())
_, C3H = Bm.icommit(X3, H)                                   # the machinery's merge commit of X3 onto H
X4 = (H, C3H, ())                                            # a candidate copying it
C5 = Bm.commit({"code": "c0", "doc": "d1", "new": "n"}, (H,), "an ordinary change\n\nSSDS-Envelope: e5")
X5 = (H, C5, ())
X3P = {"transformation": Bm.tid(H, C3H), "base": H, "candidate": C3H, "adopts": [], "rebases": Bm.tid(*X3)}


def _distinct_empty(reading="settled"):
    return Bm.entry(X1, H, reading)["integrates"] != Bm.entry(X2, H, reading)["integrates"]


def _refused_both_orders(status, readable=True, reading="settled"):
    st = {Bm.tid(*X3): status, Bm.tid(*X4): "pending"}
    return (Bm.rebase_identity_refused(X4, [X3], st, readable, reading),
            Bm.rebase_identity_refused(X3, [X4], st, readable, reading))


CASES = [
    # ---------------------------------------------------------------- model 1: the lifecycle
    S5Case("no_reachable_state_strands_an_obligation",
           f"catalogue §10.3: every ready obligation has an admissible answer and every wait a route, over every event "
           f"sequence to depth {DEPTH}", True,
           {"settled": lambda: not strands(DEPTH),
            "no_conflict_end": lambda: not strands(DEPTH, "no_conflict_end"),
            "reviewer_holds_revalidate": lambda: not strands(DEPTH, "reviewer_holds_revalidate"),
            "no_plan_wait": lambda: not strands(DEPTH, "no_plan_wait"),
            "end5_late": lambda: not strands(DEPTH, "end5_late"),
            "freeze_ready": lambda: not strands(DEPTH, "freeze_ready")},
           {"no_conflict_end": "L4 check B6; design I1 end 3a ('every conflict')",
            "reviewer_holds_revalidate": "catalogue §12.3 (REVALIDATE of its own result); R44",
            "no_plan_wait": "SD-52; design check B6; catalogue §10.3 (plan coverage)",
            "end5_late": "design I1 end 5; catalogue §10.3",
            "freeze_ready": "catalogue §7.4; design check B1; SD-165"}),
    S5Case("an_own_unit_move_ends_X_into_the_next_iteration", "design I1 end 3, I2; catalogue §10.4",
           ("3 own-unit move", "ITERATE"),
           {"settled": lambda: (_end(["own_unit"]), _route(["own_unit"]))}),
    S5Case("a_conflict_on_an_ungoverned_path_ends_X_by_3a",
           "design I1 end 3a ('every conflict'), I2; catalogue §7.4; L4 check B6", "3a no frame",
           {"settled": lambda: _end(["ungoverned_conflict"]),
            "no_conflict_end": lambda: _end(["ungoverned_conflict"], "no_conflict_end")},
           {"no_conflict_end": "L4 check B6"}),
    S5Case("an_anchor_line_conflict_ends_X_by_3a", "design I2 (probe p2); catalogue §7.2, §7.4", "3a no frame",
           {"settled": lambda: _end(["anchor_line"])}),
    S5Case("a_freeze_waits_on_its_adjudication", "design I1 'a freeze waits'; SD-165",
           ("WAITING", "ADJUDICATE(c)"),
           {"settled": lambda: _obs(["freeze"])["REVIEW(X)"],
            "freeze_ready": lambda: _obs(["freeze"], "freeze_ready")["REVIEW(X)"]},
           {"freeze_ready": "catalogue §7.4; design check B1"}),
    S5Case("a_freeze_that_cannot_lift_ends_X", "design I1: REVOKED gives end 3a", "3a no frame (REVOKED)",
           {"settled": lambda: _end(["freeze", "revoke"])}),
    S5Case("a_tightening_revalidates_for_the_implementer", "catalogue §12.3, §4.1; design I3; R44",
           ("READY", "IMPLEMENTER"),
           {"settled": lambda: _obs(["tighten_in_scope"])["REVALIDATE(x)"],
            "reviewer_holds_revalidate": lambda: _obs(["tighten_in_scope"], "reviewer_holds_revalidate")["REVALIDATE(x)"]},
           {"reviewer_holds_revalidate": "catalogue §12.3; R44"}),
    S5Case("an_uncovered_loosening_waits_on_plan_acceptance", "SD-52; catalogue §10.3, §11.2; design I3",
           ("WAITING", "PLAN_ACCEPT"),
           {"settled": lambda: _obs(["loosen"])["REVALIDATE(x)"],
            "no_plan_wait": lambda: _obs(["loosen"], "no_plan_wait")["REVALIDATE(x)"]},
           {"no_plan_wait": "SD-52; design check B6"}),
    S5Case("a_covered_loosening_is_dispatched", "SD-52; design I3", ("READY", "IMPLEMENTER"),
           {"settled": lambda: _obs(["loosen", "plan_accept"])["REVALIDATE(x)"]}),
    S5Case("an_out_of_scope_tightening_ends_X_first", "catalogue §13.4; design I1 end 5; R40", "5 out of scope",
           {"settled": lambda: _end(["tighten_out_of_scope"]),
            "end5_late": lambda: _end(["tighten_out_of_scope"], "end5_late")},
           {"end5_late": "design I1 end 5; catalogue §10.3"}),
    S5Case("a_re_attestation_is_not_an_iteration",
           "catalogue §10.3 counts results bound to o; design I3 ('x2 is not an iteration of o')", "ITERATE",
           {"settled": lambda: _route(["context", "reattest_clean", "context", "reattest_clean", "own_unit"]),
            "x2_counts": lambda: _route(["context", "reattest_clean", "context", "reattest_clean", "own_unit"],
                                        "x2_counts")},
           {"x2_counts": "design I3; catalogue §10.3"}),
    S5Case("a_state_dependent_incomplete_waits", "SD-165; design I1 'waits, not ends'; R49 (bounded at L5)",
           (None, ("WAITING", "frame evidence (bounded at L5)")),
           {"settled": lambda: (_end(["evidence_missing"]), _obs(["evidence_missing"])["REVIEW(X)"]),
            "built_pending": lambda: (_end(["evidence_missing"], "built_pending"),
                                      (_obs(["evidence_missing"], "built_pending") or {}).get("REVIEW(X)"))},
           {"built_pending": "design N4; SD-165"}),
    S5Case("the_review_waits_on_the_re_attestation_then_revalidates", "design I4; catalogue §10.3, §10.4",
           (("WAITING", "REVALIDATE(x)"), ("READY", "REVIEWER")),
           {"settled": lambda: (_obs(["review_pass", "context"])["REVALIDATE(review)"],
                                _obs(["review_pass", "context", "reattest_clean"])["REVALIDATE(review)"])}),
    S5Case("a_context_move_staling_only_the_review_revalidates_it_directly", "design I4", ("READY", "REVIEWER"),
           {"settled": lambda: _obs(["review_pass", "context_review_only"])["REVALIDATE(review)"]}),
    S5Case("a_refused_review_stays_derived_after_the_end", "catalogue §10.4 ('a finding is never retired'); R47",
           ({"REVIEW(X)": ("REFUSED", None)}, "4 adverse review"),
           {"settled": lambda: (_obs(["review_adverse"]), _end(["review_adverse"]))}),
    S5Case("an_adverse_prospective_acceptance_coordinates", "catalogue §10.2; R39", "COORDINATE",
           {"settled": lambda: _route(["adverse_acceptance"])}),
    S5Case("a_key_retirement_ends_X", "catalogue §8.3 step 3, §11.5 (3); design I1 end 8", "8 unbindable",
           {"settled": lambda: _end(["key_retired"])}),
    S5Case("an_unrestorable_entry_waits_on_its_route", "design I3 (check N3); catalogue §4.1, §10.3",
           ("WAITING", "ACCEPT(prerequisite)"),
           {"settled": lambda: _obs(["prerequisite_invalid"])["REVALIDATE(x)"]}),
    S5Case("a_clean_candidate_waits_for_integration_until_L7", "gate-lift plan §4.6 (gated until L7)",
           ("WAITING", "gated (bounded at L7)"),
           {"settled": lambda: _obs(["review_pass", "integrate_attempt"])["INTEGRATE(X)"]}),
    S5Case("a_pending_candidate_keeps_the_item_waiting", "catalogue §10.4 (pending candidate)", WAIT,
           {"settled": lambda: _route(["unrelated"])}),
    # ---------------------------------------------------------------- model 4: branches, readback, guard, acting
    S5Case("two_empty_candidates_at_a_moved_head_integrate_distinctly",
           "catalogue §10.4 (C_n = B_n), §5.2, SD-26; design I5's empty branch; Review V1", True,
           {"settled": _distinct_empty, "empty_as_rebase": lambda: _distinct_empty("empty_as_rebase")},
           {"empty_as_rebase": "Review V1; catalogue §5.2, SD-26"}),
    S5Case("each_empty_entry_reads_back_to_its_own_candidate", "design I5, I8 (reading 1)", ([X1], [X2]),
           {"settled": lambda: (Bm.readback(Bm.entry(X1, H), [X1, X2]), Bm.readback(Bm.entry(X2, H), [X1, X2]))}),
    S5Case("the_no_move_empty_case_integrates_X_itself", "catalogue §10.4; design I5 (N10)",
           {"base_commit": Bc, "admitted_commit": Bc, "integrates": Bm.tid(*X1)},
           {"settled": lambda: Bm.entry(X1, Bc)}),
    S5Case("a_merge_entry_reads_back_to_its_original", "design I5 (reading 2), I8", [X3],
           {"settled": lambda: Bm.readback(Bm.entry(X3, H), [X3, X5])}),
    S5Case("without_the_guard_a_copy_would_make_the_readback_ambiguous",
           "design I5 ('the two readings never both match' only because step 2 refuses the copy)",
           ([X3, X4], True),
           {"settled": lambda: (Bm.readback(Bm.entry(X3, H), [X3, X4]),
                                Bm.rebase_identity_refused(X4, [X3], {Bm.tid(*X3): "pending"}))}),
    S5Case("a_copied_merge_commit_is_refused_in_both_orders_whatever_the_original's_state",
           "design I5 REF_REBASE_IDENTITY; re-check NB2", ((True, True), (True, True), (True, True)),
           {"settled": lambda: tuple(_refused_both_orders(st) for st in ("pending", "ended", "integrated")),
            "guard_pending_only": lambda: tuple(_refused_both_orders(st, reading="guard_pending_only")
                                                for st in ("pending", "ended", "integrated"))},
           {"guard_pending_only": "re-check NB2"}),
    S5Case("unreadable_parents_fall_back_to_computing", "design I5 'its filter and cost'; re-check RB1", (True, True),
           {"settled": lambda: _refused_both_orders("pending", readable=False),
            "ancestry_filter": lambda: _refused_both_orders("pending", readable=False, reading="ancestry_filter")},
           {"ancestry_filter": "re-check RB1"}),
    S5Case("an_ordinary_candidate_is_not_refused", "design I5 (the guard costs nothing for ordinary candidates)", False,
           {"settled": lambda: Bm.rebase_identity_refused(X5, [X3, X4], {})}),
    S5Case("a_frame_X'_record_counts_in_X's_enactment", "catalogue §5.2, §7.6, F33; L4 re-check RRB1", True,
           {"settled": lambda: Bm.in_enactment_frame(X3P, Bm.tid(*X3)),
            "exact_frame": lambda: Bm.in_enactment_frame(X3P, Bm.tid(*X3), "exact_frame")},
           {"exact_frame": "L4 re-check RRB1"}),
    S5Case("a_never_lost_frame_X'_record_in_flight_survives_integration",
           "catalogue §8.3 step 6, §10.4 ('a never-lost record from a task in flight'); L4 re-checks RB2, RRB3",
           (True, False),
           {"settled": lambda: (Bm.frame_record_admitted(True, True), Bm.frame_record_admitted(False, True)),
            "passing_and_never_lost_alike": lambda: (Bm.frame_record_admitted(True, True, "passing_and_never_lost_alike"),
                                                     Bm.frame_record_admitted(False, True, "passing_and_never_lost_alike"))},
           {"passing_and_never_lost_alike": "L4 re-check RRB3"}),
]
