"""Gate-lift plan §4.6, L4m cases: the pending candidate's lifecycle (``lifecycle_l4``) and I5's branches, readback,
guard and acting (``branches_l4``).

Expectations are written from the accepted texts each case names (catalogue §7.1, §7.4, §8.3 steps 2-7, §10.2-§10.4,
§12.3, §13.4; the integration design I1-I5 and I8, accepted as SD-164 to SD-170; gate-lift plan §4.6's readings),
never from running the rules. ``refutes`` names the source each refuted reading is raised against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
import branches_l4 as Bm
from lifecycle_l4 import (END9, END10, MAX_PARTITIONS, PARTITION_EVENTS, STARTS, TIES, State, admissible, apply,
                          derive, item_work, reachable, run, state_after, stranded, strands,
                          whole_integration_admissible)

DEPTH = 8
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


# ---------------------------------------------------------------- end 10 (design revision 19; SD-282)

FLIGHT = State(candidate=False)              # the whole task in flight, its result not yet admitted
FROZEN = State(frozen=True)


def _ten(events, reading="settled", start=State()):
    """(end, its provenance (position, record)) after ``events``; None where they cannot happen."""

    s = state_after(events, reading, start)
    return None if s is None else (s.end, s.end_at)


def _after(events, reading="settled", start=State()):
    """(end, provenance, obligations about X, the item's route, the item's own work, whole integration admissible)."""

    s = state_after(events, reading, start)
    if s is None:
        return None
    obs, route = derive(s, reading)
    return s.end, s.end_at, obs, route, item_work(s, reading), whole_integration_admissible(s)


def _window(n, reading="settled"):
    """The no-part-progress trajectory: a partition, then ``n`` unrelated admitted entries; whether the state strands."""

    s = state_after(["partition", *["unrelated"] * n], reading)
    return stranded(s, reading)


def _exercised(reading="settled"):
    """Every partition event applies somewhere in the enumeration (its coverage is not vacuous)."""

    states = reachable(DEPTH, reading)
    return all(any(apply(s, e, reading) is not None for s in states) for e in PARTITION_EVENTS)


PARTS_OPEN = {"PARTS": ("READY", "IMPLEMENTER")}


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
    """Order 1: X4 arrives with X3 earlier in ``status``; order 2: X3 arrives with X4 earlier in ``status``."""
    return (Bm.rebase_identity_refused(X4, [X3], {Bm.tid(*X3): status}, readable, reading),
            Bm.rebase_identity_refused(X3, [X4], {Bm.tid(*X4): status}, readable, reading))


B2c = Bm.commit(BT, (Bc,), "another admitted head with the base's tree")
X7 = (B2c, C3, ())                                           # the same candidate on another base
CFAKE = Bm.commit({"code": "c9", "doc": "d1"}, (H, C3), "parents [H, C3] but not the machinery's merge")
XFAKE = (H, CFAKE, ())
C5U = Bm.commit({"code": "c0", "doc": "d1", "other": "o"}, (H,), "an ordinary change\n\nSSDS-Envelope: e6")
X5U = (H, C5U, ())
HEADS = {Bc, H, B2c}
CC = Bm.commit({"code": "c0", "doc": "d9"}, (Bc,), "a change conflicting with H\n\nSSDS-Envelope: e7")
XC = (Bc, CC, ())                                            # a transformation that conflicts onto H
X8 = (Bc, C3, ("k",))                                        # an adopting candidate (A ≠ ∅), refused until A12
_, C8H = Bm.icommit(X8, H)
HNOT = Bm.commit({"code": "c0", "doc": "d2"}, (Bc,), "a commit that was never an admitted head")
_, C3N = Bm.icommit(X3, HNOT)


def _frame(x, b2, c2, adopts=(), transformation=None):
    return {"transformation": transformation or Bm.tid(b2, c2, adopts), "base": b2, "candidate": c2,
            "adopts": list(adopts), "rebases": Bm.tid(*x)}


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
            "freeze_ready": lambda: not strands(DEPTH, "freeze_ready"),
            "tighten_covers": lambda: not strands(DEPTH, "tighten_covers"),
            "no_end9": lambda: not strands(DEPTH, "no_end9")},
           {"no_conflict_end": "L4 check B6; design I1 end 3a ('every conflict')",
            "reviewer_holds_revalidate": "catalogue §12.3 (REVALIDATE of its own result); R44",
            "no_plan_wait": "SD-52; design check B6; catalogue §10.3 (plan coverage)",
            "end5_late": "design I1 end 5; catalogue §10.3",
            "freeze_ready": "catalogue §7.4; design check B1; SD-165",
            "tighten_covers": "catalogue §13.4 (checked against the accepted revision), §11.2; L4m check B2",
            "no_end9": "SD-268 (b); design I1 end 9; Manual §5.10 (b), §8.3 step 7 (SC-F-REBASE-REVIEW-1's strand)"}),
    S5Case("an_own_unit_move_ends_X_into_the_next_iteration", "design I1 end 3, I2; catalogue §10.4",
           ("3 own-unit move", "ITERATE"),
           {"settled": lambda: (_end(["own_unit"]), _route(["own_unit"]))}),
    S5Case("a_conflict_on_an_ungoverned_path_ends_X_by_3a",
           "design I1 end 3a ('every conflict'), I2; catalogue §7.4; L4 check B6", "3a no frame (conflict)",
           {"settled": lambda: _end(["ungoverned_conflict"]),
            "no_conflict_end": lambda: _end(["ungoverned_conflict"], "no_conflict_end")},
           {"no_conflict_end": "L4 check B6"}),
    S5Case("an_anchor_line_conflict_ends_X_by_3a", "design I2 (probe p2); catalogue §7.2, §7.4", "3a no frame (conflict)",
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
    S5Case("each_end_fires_at_its_event_with_its_route",
           "design I1 ends 3a (conflict, ill-formed), 4 (unclean re-attestation, adverse review, investigator), 5, 6, 8; "
           "catalogue §10.4's ordinary route",
           (("3a no frame (conflict)", "ITERATE"), ("3a no frame (ill-formed)", "ITERATE"),
            ("4 result not COMPLETE", "ITERATE"), ("4 adverse review", "ITERATE"),
            ("4 investigator result stale", "ITERATE"), ("5 out of scope", "ITERATE"), ("6 gone", "ITERATE"),
            ("8 unbindable", "ITERATE")),
           {"settled": lambda: tuple((_end(e), _route(e)) for e in (
               ["conflict"], ["ill_forming"], ["context", "reattest_unclean"], ["review_adverse"],
               ["investigator_stale"], ["tighten_out_of_scope"], ["r2"], ["key_retired"]))}),
    S5Case("a_tightening_after_an_uncovered_loosening_still_waits",
           "catalogue §13.4 (r ⊑ r' against the accepted revision), §11.2; L4m check B2", ("WAITING", "PLAN_ACCEPT"),
           {"settled": lambda: _obs(["loosen", "tighten_in_scope"])["REVALIDATE(x)"],
            "tighten_covers": lambda: _obs(["loosen", "tighten_in_scope"], "tighten_covers")["REVALIDATE(x)"]},
           {"tighten_covers": "catalogue §13.4, §11.2"}),
    S5Case("an_adverse_review_in_flight_ends_X_whatever_the_wait",
           "catalogue §8.3 step 6 (never-lost), §10.4 ('a never-lost record from a task in flight'); design I1 end 4",
           ("4 adverse review", "4 adverse review", "4 adverse review"),
           {"settled": lambda: (_end(["context", "review_adverse"]), _end(["freeze", "review_adverse"]),
                                _end(["evidence_missing", "review_adverse"]))}),
    S5Case("relief_of_an_adverse_review_does_not_revive_X", "R48; design I1 (two live candidates)", "4 adverse review",
           {"settled": lambda: _end(["review_adverse", "adverse_relieved"]),
            "end4_state": lambda: _end(["review_adverse", "adverse_relieved"], "end4_state")},
           {"end4_state": "R48; design I1's reason for latching"}),
    S5Case("a_content_changing_re_attestation_is_refused_and_the_route_stays",
           "design I3 (refused REF_TRANSFORMATION); catalogue §10.3", ("READY", "IMPLEMENTER"),
           {"settled": lambda: _obs(["context", "reattest_content_change"])["REVALIDATE(x)"]}),
    S5Case("a_frozen_stale_review_waits_on_the_adjudication", "design I1 ('every REVALIDATE about X'); L4m check B1",
           ("WAITING", "ADJUDICATE(c)"),
           {"settled": lambda: _obs(["review_pass", "context_review_only", "freeze"])["REVALIDATE(review)"]}),
    S5Case("missing_frame_evidence_keeps_the_review's_route_waiting", "R49; SD-165; L4m check B1",
           ("WAITING", "frame evidence (bounded at L5)"),
           {"settled": lambda: _obs(["review_pass", "evidence_missing", "context_review_only"])["REVALIDATE(review)"]}),
    S5Case("no_answer_arrives_where_Admission_or_the_Dispatcher_would_not_admit_it",
           "catalogue §8.3 steps 3, 6 (no re-attestation under an uncovered contract; no review of a stale result)",
           (None, None),
           {"settled": lambda: (run(["loosen", "reattest_clean"]), run(["context", "review_pass"]))}),
    S5Case("a_re_attestation_leaves_a_review_naming_x_non_current", "design I4 ('once x2 is admitted ... non-current')",
           ("READY", "REVIEWER"),
           {"settled": lambda: _obs(["review_pass", "has_stale", "reattest_clean"])["REVALIDATE(review)"]}),
    S5Case("a_tightening_after_a_covered_loosening_is_dispatched",
           "catalogue §11.4 (a control tightening keeps the acceptance current), §13.4; L4m re-check RB1",
           ("READY", "IMPLEMENTER"),
           {"settled": lambda: _obs(["loosen", "plan_accept", "tighten_in_scope"])["REVALIDATE(x)"]}),
    S5Case("missing_frame_evidence_is_shown_beside_a_stale_HAS", "R49 ('both are shown')",
           (("READY", "IMPLEMENTER"), ("WAITING", "frame evidence (bounded at L5)")),
           {"settled": lambda: (_obs(["evidence_missing", "has_stale"])["REVALIDATE(x)"],
                                _obs(["evidence_missing", "has_stale"])["EVIDENCE(X)"])}),
    S5Case("a_clean_candidate_waits_for_integration_in_the_l4_model",
           "gate-lift plan §4.6 (gated until L7; lifted for item claims at L7e, R108, so the expected string is this "
           "L4 model's own wait, kept as built)",
           ("WAITING", "gated (bounded at L7)"),
           {"settled": lambda: _obs(["review_pass"])["INTEGRATE(X)"]}),
    # ---------------------------------------------------------------- model 1: end 9 (design revisions 17 and 18)
    S5Case("a_support_failure_ends_X_at_end_9_into_the_next_iteration",
           "SD-268 (b); design I1 end 9; Manual §5.10 (b), §8.3 step 7; catalogue §10.4 (REVIEW(X) only while what it "
           "judged can still be current)", ((END9, "ITERATE", {}), (END9, "ITERATE", {})),
           {"settled": lambda: tuple((_end(e), _route(e), _obs(e)) for e in (["support_fails"],
                                                                               ["review_pass", "support_fails"])),
            "no_end9": lambda: tuple((_end(e, "no_end9"), _route(e, "no_end9"), _obs(e, "no_end9"))
                                     for e in (["support_fails"], ["review_pass", "support_fails"]))},
           {"no_end9": "SD-268 (b); design I1 end 9"}),
    S5Case("end_9_is_a_latch", "design I1 end 9 ('a latch, as end 3'): a later head restoring the content revives "
           "nothing, and no later head re-fires it", (END9, None),
           {"settled": lambda: (_end(["support_fails", "support_restored"]),
                                run(["support_fails", "support_restored", "support_fails"])),
            "end9_state": lambda: (_end(["support_fails", "support_restored"], "end9_state"),
                                   run(["support_fails", "support_restored", "support_fails"], "end9_state"))},
           {"end9_state": "design I1 end 9 ('a latch'); I1's reason for latching (two live candidates)"}),
    S5Case("end_9_is_not_read_under_a_freeze_and_is_read_at_its_lift",
           "design I1 end 9 ('D_k[X] exists'), revision 18; C19, SD-165 (a freeze waits): pending under the freeze "
           "with the review waiting on its adjudication; at the lift end 9, or end 3 where an own unit also moved "
           "(read first); a freeze that cannot lift is end 3a",
           ((None, ("WAITING", "ADJUDICATE(c)")), END9, "3 own-unit move", "3a no frame (REVOKED)"),
           {"settled": lambda: ((_end(["freeze", "support_fails"]), _obs(["freeze", "support_fails"])["REVIEW(X)"]),
                                _end(["freeze", "support_fails", "unfreeze"]),
                                _end(["freeze", "own_unit", "support_fails", "unfreeze"]),
                                _end(["freeze", "support_fails", "revoke"])),
            "end9_under_freeze": lambda: ((_end(["freeze", "support_fails"], "end9_under_freeze"),
                                           (_obs(["freeze", "support_fails"], "end9_under_freeze") or {}).get(
                                               "REVIEW(X)")),
                                          _end(["freeze", "support_fails", "unfreeze"], "end9_under_freeze"),
                                          _end(["freeze", "own_unit", "support_fails", "unfreeze"],
                                               "end9_under_freeze"),
                                          _end(["freeze", "support_fails", "revoke"], "end9_under_freeze"))},
           {"end9_under_freeze": "design I1 end 9 ('D_k[X] exists'); C19; the build check's mutant mb"}),
    S5Case("an_own_unit_move_reverted_under_a_freeze_is_not_seen_at_its_lift",
           "design I1 end 3 (revision 18, accepted by SD-278): an own-unit move admitted under a live freeze is read at "
           "the first head after the lift where D_n[X] exists, as end 3 there, before end 9; since I2's predicate "
           "compares that head with tree(B), a move reverted before the lift is not seen: X stays pending with its "
           "review ready, and where the support check also failed under the freeze the lift reads end 9",
           ((None, ("READY", "REVIEWER")), END9, "3 own-unit move"),
           {"settled": lambda: ((_end(["freeze", "own_unit", "own_unit_reverted", "unfreeze"]),
                                 _obs(["freeze", "own_unit", "own_unit_reverted", "unfreeze"])["REVIEW(X)"]),
                                _end(["freeze", "own_unit", "own_unit_reverted", "support_fails", "unfreeze"]),
                                _end(["freeze", "own_unit", "own_unit_reverted", "own_unit", "unfreeze"])),
            "sees_reverted_move": lambda: (
                (_end(["freeze", "own_unit", "own_unit_reverted", "unfreeze"], "sees_reverted_move"),
                 (_obs(["freeze", "own_unit", "own_unit_reverted", "unfreeze"], "sees_reverted_move") or {}).get(
                     "REVIEW(X)")),
                _end(["freeze", "own_unit", "own_unit_reverted", "support_fails", "unfreeze"], "sees_reverted_move"),
                _end(["freeze", "own_unit", "own_unit_reverted", "own_unit", "unfreeze"], "sees_reverted_move"))},
           {"sees_reverted_move": "design I1 end 3 ('a move reverted before the lift is not seen'), revision 18; "
                                  "SD-278 (3)"}),
    S5Case("end_9_is_read_last_at_a_head",
           "design revision 18's precedence (accepted, SD-278; SD-268 (b) decided no order): where end 3, 5, 8 or 4 holds at "
           "the same head as end 9's condition, that end is recorded, with its route (R39's COORDINATE kept)",
           (("3 own-unit move", "ITERATE"), ("5 out of scope", "ITERATE"), ("8 unbindable", "ITERATE"),
            ("4 adverse prospective acceptance", "COORDINATE"), ("4 adverse review", "ITERATE")),
           {"settled": lambda: tuple((_end([e]), _route([e])) for e in TIES),
            "end9_before_8": lambda: tuple((_end([e], "end9_before_8"), _route([e], "end9_before_8")) for e in TIES),
            "end9_first": lambda: tuple((_end([e], "end9_first"), _route([e], "end9_first")) for e in TIES)},
           {"end9_before_8": "design revision 18 (end 4's decision-keyed routes); the build check's mutant ma",
            "end9_first": "design revisions 17 and 18 (after ends 3 and 5)"}),
    S5Case("no_reachable_state_strands_with_the_end_9_events_under_the_wrong_readings_of_its_place",
           f"catalogue §10.3 over every event sequence to depth {DEPTH}: reading end 9 under a freeze, or earlier at a "
           f"head, or seeing an own-unit move reverted under a freeze, strands nothing (those readings are refuted by the "
           f"cases above, not by a strand)", (True, True, True, True),
           {"settled": lambda: (not strands(DEPTH, "end9_under_freeze"), not strands(DEPTH, "end9_before_8"),
                                not strands(DEPTH, "end9_first"), not strands(DEPTH, "sees_reverted_move"))}),
    # ---------------------------------------------------------------- model 1: end 10 (design revision 19; SD-282)
    S5Case("a_partition_ends_a_pending_X_at_end_10_on_its_record",
           "SD-282; design I1 end 10 ('the partition's admission if X was already pending'; the record is the admitted "
           "PARTITION); reviewed or not, X ends at p with no review, frame or content move; the whole obligation's "
           "route is the composite's (partitioned), its parts are dispatchable, no whole task, and no integration of "
           "X is admissible",
           ((END10, ("q1", "P1"), {}, "partitioned", PARTS_OPEN, False),) * 2,
           {"settled": lambda: (_after(["partition"]), _after(["review_pass", "partition"])),
            "as_built_window": lambda: (_after(["partition"], "as_built_window"),
                                        _after(["review_pass", "partition"], "as_built_window"))},
           {"as_built_window": "SD-282 (C-F5B-1 option A); design I1 end 10 ('Partition window: decided')"}),
    S5Case("a_late_whole_result_ends_at_its_own_admission_on_the_partition_record",
           "design I1 end 10 ('x's own admission if a valid whole-item partition is already in force'; the "
           "coordinator's reading of SD-282: p = a, q <= k): the in-flight whole task's result is admitted and ends at "
           "a on P1's record, never at q and never unread",
           (END10, ("a", "P1")),
           {"settled": lambda: _ten(["partition", "whole_result"], start=FLIGHT),
            "since_result": lambda: _ten(["partition", "whole_result"], "since_result", FLIGHT),
            "backdated": lambda: _ten(["partition", "whole_result"], "backdated", FLIGHT)},
           {"since_result": "design I1 end 10 ('require q <= k, not ... q >= a'); the B1 mutant",
            "backdated": "design I1 end 10 ('p = a, even when q < a'); 'neither ... reporting end position q passes'"}),
    S5Case("a_partition_invalidated_before_the_result_does_not_end_it",
           "design I1 end 10 ('A partition invalidated before a cannot end a newly arriving candidate solely because it "
           "was once valid'): the pre-a invalidation control; X is pending and its review READY",
           (None, None, ("READY", "REVIEWER")),
           {"settled": lambda: (lambda g: g and (g[0], g[1], g[2].get("REVIEW(X)")))(
               _after(["partition", "r1_invalidate", "whole_result"], start=FLIGHT)),
            "once_valid": lambda: (lambda g: g and (g[0], g[1], g[2].get("REVIEW(X)")))(
                _after(["partition", "r1_invalidate", "whole_result"], "once_valid", FLIGHT))},
           {"once_valid": "design I1 end 10 ('Historical, not current validity'); the counted-invalidated mutant"}),
    S5Case("end_10_derives_no_whole_pending_work_and_no_whole_dispatch",
           "design I1 end 10 Consumers ('pending(X) becomes absent at p ... the Dispatcher submits no integration and "
           "issues no pending-only task') and Continuing work ('the end keys no decision and gives no whole-item "
           "re-dispatch'): no obligation about X, no whole task, the parts dispatchable",
           ({}, "partitioned", PARTS_OPEN),
           {"settled": lambda: (lambda g: g and (g[2], g[3], g[4]))(_after(["partition"])),
            "whole_redispatch": lambda: (lambda g: g and (g[2], g[3], g[4]))(_after(["partition"], "whole_redispatch"))},
           {"whole_redispatch": "design I1 end 10 ('gives no whole-item re-dispatch'); 'dispatch a new whole iteration' "
                                "mutant"}),
    S5Case("the_parts_and_the_item_level_review_keep_their_routes",
           "design I1 end 10 Continuing work (§13.7's composite route, its required parts, item-level review and "
           "eventual discharge): the end is unchanged throughout",
           ((END10, ("q1", "P1"), "partitioned", PARTS_OPEN),
            (END10, ("q1", "P1"), "item-level-review", {"ITEM_REVIEW": ("READY", "REVIEWER")}),
            (END10, ("q1", "P1"), "discharged", {})),
           {"settled": lambda: tuple((lambda g: (g[0], g[1], g[3], g[4]))(_after(e)) for e in (
               ["partition", "part_outside"], ["partition", "part_outside", "part_inside"],
               ["partition", "part_outside", "part_inside", "item_review"]))}),
    S5Case("later_part_integrations_inside_or_outside_delta_X_keep_end_10",
           "design I1 end 10 ('A part integration at a later k cannot replace end 10 with end 3 or 9'); case (b)'s "
           "as-built ends 9 and 3 at k are the window's, refuted",
           ((END10, ("q1", "P1")), (END10, ("q1", "P1"))),
           {"settled": lambda: (_ten(["partition", "part_outside"]), _ten(["partition", "part_inside"])),
            "as_built_window": lambda: (_ten(["partition", "part_outside"], "as_built_window"),
                                        _ten(["partition", "part_inside"], "as_built_window"))},
           {"as_built_window": "SD-282; design I1 end 10; case (b)'s as-built construction"}),
    S5Case("the_no_end_window_is_a_strand_on_4_with_no_part_progress",
           f"SD-282 ('I1's latch purpose does not justify that window'); design I1 end 10's model bullet: the as-built "
           f"window as a refuted /4 reading with a repeatable no-part-progress trajectory that a generic no-strand "
           f"result must not hide; to depth {DEPTH} from every start",
           (True, (False, False, False, False)),
           {"settled": lambda: (not strands(DEPTH), tuple(_window(n) for n in range(4))),
            "as_built_window": lambda: (not strands(DEPTH, "as_built_window"),
                                        tuple(_window(n, "as_built_window") for n in range(4)))},
           {"as_built_window": "SD-282; design I1 end 10 ('Partition window: decided, build owed')"}),
    S5Case("in_the_window_a_ready_review_does_not_make_the_whole_integration_admissible",
           "design I1 end 10's model bullet ('never infer admissibility from a READY review with an admissible "
           "answer'); §13.7's composite predicate and §8.3 step 7: under the refuted window reading REVIEW(X) is READY "
           "with an admissible answer while the separate oracle admits no whole integration",
           (("READY", "REVIEWER"), True, False),
           {"settled": lambda: (lambda s: (derive(s, "as_built_window")[0]["REVIEW(X)"],
                                           admissible(s, "REVIEW(X)", "REVIEWER"),
                                           whole_integration_admissible(s)))(
               state_after(["partition", "unrelated"], "as_built_window"))}),
    S5Case("a_re_partition_or_a_second_whole_partition_keeps_the_first_record",
           "design I1 end 10 ('Preserve it in the end tuple for provenance only: it is not ... latest part-split id'; "
           "N2: with two whole partitions in force end 10 records the earliest while the current partition names the "
           "latest; 'replace its origin with a later partition's record' is a mutant)",
           ((END10, ("q1", "P1")), (END10, ("a", "P1")), (END10, ("a", "P1")), ("P1", "P2")),
           {"settled": lambda: (_ten(["partition", "repartition"]),
                                _ten(["partition", "repartition", "whole_result"], start=FLIGHT),
                                _ten(["partition", "partition", "whole_result"], start=FLIGHT),
                                state_after(["partition", "partition", "whole_result"], start=FLIGHT).partitions),
            "current_partition": lambda: (
                _ten(["partition", "repartition"], "current_partition"),
                _ten(["partition", "repartition", "whole_result"], "current_partition", FLIGHT),
                _ten(["partition", "partition", "whole_result"], "current_partition", FLIGHT),
                state_after(["partition", "partition", "whole_result"], "current_partition", FLIGHT).partitions)},
           {"current_partition": "design I1 end 10 (the first by (position, record id)); N2"}),
    S5Case("an_r1_invalidation_reopens_the_decision_and_revives_nothing",
           "design I1 end 10 ('If an R1 invalidates the partition, SD-175/C27(a) reopens the principal's decision and "
           "retains discharged parts; it does not revive X'; 'Once recorded ... survives re-partition, R1 "
           "invalidation'); no whole task until the decision is answered",
           ((END10, ("q1", "P1"), {}, "COORDINATE", {"COORDINATE(decision)": ("READY", "PRINCIPAL")}, False),
            (END10, ("q1", "P1"), {}, "COORDINATE", {"COORDINATE(decision)": ("READY", "PRINCIPAL"),
                                                     "RETAINED_PART": ("KEPT", None)}, False),
            (END10, ("a", "P1"))),
           {"settled": lambda: (_after(["partition", "r1_invalidate"]),
                                _after(["partition", "part_outside", "r1_invalidate"]),
                                _ten(["partition", "whole_result", "r1_invalidate"], start=FLIGHT)),
            "end10_state": lambda: (_after(["partition", "r1_invalidate"], "end10_state"),
                                    _after(["partition", "part_outside", "r1_invalidate"], "end10_state"),
                                    _ten(["partition", "whole_result", "r1_invalidate"], "end10_state", FLIGHT)),
            "current_partition": lambda: (
                _after(["partition", "r1_invalidate"], "current_partition"),
                _after(["partition", "part_outside", "r1_invalidate"], "current_partition"),
                _ten(["partition", "whole_result", "r1_invalidate"], "current_partition", FLIGHT))},
           {"end10_state": "design I1 end 10 ('does not revive X'); the A-prime mutant",
            "current_partition": "design I1 end 10 ('read current rather than historical partition validity')"}),
    S5Case("end_10_is_read_after_ends_8_and_4_and_before_end_9_at_one_position",
           "design I1 end 10 Order ('end 3a, end 3 ..., end 5 ..., end 8, end 4 ..., then end 10, then end 9'; 'a tie "
           "with end 9 selects 10, including at a late result's admission'); ties forced as the model's TIES",
           (("4 adverse prospective acceptance", None), ("8 unbindable", None), (END10, ("q1", "P1")),
            (END10, ("a", "P1"))),
           {"settled": lambda: (_ten(["partition_tie_4"]), _ten(["partition_tie_8"]), _ten(["partition_tie_9"]),
                                _ten(["partition", "late_tie_9"], start=FLIGHT)),
            "end10_before_4": lambda: (_ten(["partition_tie_4"], "end10_before_4"),
                                       _ten(["partition_tie_8"], "end10_before_4"),
                                       _ten(["partition_tie_9"], "end10_before_4"),
                                       _ten(["partition", "late_tie_9"], "end10_before_4", FLIGHT)),
            "end10_after_9": lambda: (_ten(["partition_tie_4"], "end10_after_9"),
                                      _ten(["partition_tie_8"], "end10_after_9"),
                                      _ten(["partition_tie_9"], "end10_after_9"),
                                      _ten(["partition", "late_tie_9"], "end10_after_9", FLIGHT))},
           {"end10_before_4": "design I1 end 10 Order; SD-278's keyed end-4 routes",
            "end10_after_9": "design I1 end 10 Order ('SD-278's end 9 remains last')"}),
    S5Case("a_live_freeze_does_not_hide_end_10_and_its_lift_revives_nothing",
           "design I1 end 10 ('A live FREEZE_* wait alone is not an end; end 10 is read even while it holds, because "
           "partition admission needs no candidate frame'; 'cannot revive X' at the lift, with or without a reverted "
           "own-unit move); a freeze that cannot lift after p changes nothing",
           ((END10, ("q1", "P1")),) * 4,
           {"settled": lambda: (_ten(["freeze", "partition"]), _ten(["freeze", "partition", "unfreeze"]),
                                _ten(["freeze", "own_unit", "partition", "unfreeze"]),
                                _ten(["freeze", "own_unit", "own_unit_reverted", "partition", "unfreeze"])),
            "end10_framed": lambda: (_ten(["freeze", "partition"], "end10_framed"),
                                     _ten(["freeze", "partition", "unfreeze"], "end10_framed"),
                                     _ten(["freeze", "own_unit", "partition", "unfreeze"], "end10_framed"),
                                     _ten(["freeze", "own_unit", "own_unit_reverted", "partition", "unfreeze"],
                                          "end10_framed"))},
           {"end10_framed": "design I1 end 10 ('gate 10 on a frame (miss the freeze)' mutant)"}),
    S5Case("frozen_systems_keep_the_as_built_window",
           "design I1 end 10 Reach ('No end 10 on frozen /1-/3 (7a-R1, SD-229)'; 'Pin /1-/3 without end 10, preserving "
           "their as-built partition window'): X pending, its review READY, no whole integration admissible, and no "
           "end 9 at a later part integration (none on /1-/3 either); end 3 is read there",
           ((None, None, ("READY", "REVIEWER"), "partitioned", False), (None, None), ("3 own-unit move", None)),
           {"settled": lambda: ((lambda g: g and (g[0], g[1], g[2]["REVIEW(X)"], g[3], g[5]))(
                                    _after(["partition"], start=FROZEN)),
                                _ten(["partition", "part_outside"], start=FROZEN),
                                _ten(["partition", "part_inside"], start=FROZEN)),
            "end10_on_frozen": lambda: ((lambda g: g and (g[0], g[1], g[2].get("REVIEW(X)"), g[3], g[5]))(
                                            _after(["partition"], "end10_on_frozen", FROZEN)),
                                        _ten(["partition", "part_outside"], "end10_on_frozen", FROZEN),
                                        _ten(["partition", "part_inside"], "end10_on_frozen", FROZEN))},
           {"end10_on_frozen": "design I1 end 10 Reach; 7a-R1, SD-229"}),
    S5Case("no_reachable_state_strands_with_the_partition_events_and_every_partition_event_is_exercised",
           f"catalogue §10.3 over every event sequence to depth {DEPTH} from each start (X pending or its whole task in "
           f"flight; /4 or frozen), at most {MAX_PARTITIONS} whole partitions; the refuted end-10 readings other than the "
           f"window strand nothing or are refuted by the cases above, not here",
           (True, True),
           {"settled": lambda: (not strands(DEPTH), _exercised()),
            "as_built_window": lambda: (not strands(DEPTH, "as_built_window"), _exercised("as_built_window"))},
           {"as_built_window": "SD-282"}),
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
    S5Case("an_ordinary_candidate_is_not_refused", "design I5 (the guard costs nothing for ordinary candidates)",
           (False, False),
           {"settled": lambda: (Bm.rebase_identity_refused(X5, [X3], {}),
                                Bm.rebase_identity_refused(X5U, [X3, XC], {}, readable=False))}),
    S5Case("matching_parents_alone_never_refuse", "design I5 ('the decision is still the spec's equality')", False,
           {"settled": lambda: Bm.rebase_identity_refused(XFAKE, [X3], {})}),
    S5Case("the_spec's_message_names_id_X_so_one_candidate_on_two_bases_reads_back_once",
           "design I5 (each reading names at most one X: the message names id(X))", [X3],
           {"settled": lambda: Bm.readback(Bm.entry(X3, H), [X3, X7])}),
    S5Case("step_2_admits_a_rebase_frame_only_in_the_merge_branch",
           "catalogue §8.3 step 2; design I5; gate-lift plan §4.6 L4b (checks B5, RB2, RRB3)",
           (True, False, False, False, False, False, True, False, False, False, False),
           {"settled": lambda: (
               Bm.rebase_frame_admitted(_frame(X3, H, C3H), [X3], HEADS),                       # merge branch
               Bm.rebase_frame_admitted(_frame(X1, H, H), [X1], HEADS),                         # empty: no X'
               Bm.rebase_frame_admitted(_frame(X3, H, C5), [X3], HEADS),                        # a wrong C'
               Bm.rebase_frame_admitted(_frame(X3, H, C3H, transformation=Bm.tid(*X3)), [X3], HEADS),  # X' = X
               Bm.rebase_frame_admitted(_frame(X3, HNOT, C3N), [X3], HEADS),                    # B' not a head
               Bm.rebase_frame_admitted(_frame(X3, H, C3H), [X3], HEADS, {Bm.tid(*X3)}),         # passing, integrated
               Bm.rebase_frame_admitted(_frame(X3, H, C3H), [X3], HEADS, {Bm.tid(*X3)}, True),   # never-lost
               Bm.rebase_frame_admitted(_frame(X3, H, C3H, transformation=Bm.tid(H, C5)), [X3], HEADS),  # bogus X' field
               Bm.rebase_frame_admitted({**_frame(X3, H, C3H), "rebases": "X-never-submitted"}, [X3], HEADS),
               Bm.rebase_frame_admitted(_frame(X8, H, C8H, adopts=()), [X8], HEADS),             # A' ≠ A
               Bm.rebase_frame_admitted(_frame(X8, H, C8H, adopts=("k",)), [X8], HEADS))}),      # A ≠ ∅ until A12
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
