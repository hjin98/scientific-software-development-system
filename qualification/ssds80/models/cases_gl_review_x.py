"""Gate-lift plan Stage S round, batch 11 cases (SD-237): S-30, ``REVIEW(X)`` answered by a review that cannot
discharge it (``review_x_gl``).

Expectations are written from the accepted Manual §4.2, §5.3, §5.10 (f)-(g), §8.3 step 7, §10.3, §10.4, §11.5 (3)
and §13.7; catalogue §4.1, §4.3, §10.2 (the ``REVALIDATE`` row), §10.3, §10.4, §10.5, §11.5 (3) and §13.7; the
integration design's I1 and I4; and the G2 register's settled SD-227 row (revision 10), never from running the rules.
The ``built`` reading reproduces what the survey's probes and the batch's drafting probe observed at ``b81769b0``
(``scratch-l9-2026-11-20/stage-s-review-x/probes/``, through signed Admission on scratch ledgers); it is refuted
wherever it strands, by Manual and catalogue §10.3 ("no stranded obligation").

Labels: ``settled`` is decided by owner text, and its computing reading is the recommended design, so the case shows
that design keeps the invariant (``built`` is computed beside it); ``proposed`` is the expected value of the batch's recommended branch
(C + A2 + B with B-ii, and the revoked judge excluded), not a settlement. Every other computed, unrefuted reading is
an alternative put to the stakeholder (C65-C68), computed so the case shows where it differs, never refuted. The
partial designs ``A2``, ``B``, ``C`` and ``D`` alone are components, not offers: where one strands a member it is
refuted by §10.3 and named in ``refutes``."""

from __future__ import annotations

from cases_s5_1 import S5Case
from review_x_gl import (DESIGNS, Review, State, answered_before_after, c_refuses, complete, evaluate, on_ledger,
                         revalidate_targets, stranded, two_routes_after_drift)

NO_STRAND = "Manual §10.3 and catalogue §10.3: an answered, undischarged obligation with neither a ready nor a " \
            "waiting route is a defect"


def outcome(state: State, design: str, **kw) -> tuple:
    r = evaluate(state, design)[2]
    return (r[0] if r else "none", complete(state, design, **kw))


def readings(state: State, *alts: str) -> dict:
    out = {"proposed": lambda: outcome(state, "proposed"), "built": lambda: outcome(state, "built")}
    for a in alts:
        out[a] = lambda a=a: outcome(state, a)
    return out


OFFERED = ("Bi", "coord", "D_route", "A2_only", "C_only")

# ---------------------------------------------------------------- the members (survey §2, re-observed at b81769b0)
P1 = State("item", (Review("r1", status="REVOKED", judge="r1"),))
P2 = State("item", (Review("R1", basis_ok=False, judge="r1"), Review("R2", status="REVOKED", judge="r3")))
P3 = State("item", (Review("r1", covers=False, judge="r1"),))
P4 = State("principal", (Review("r1", covers=False, judge="r1"),))
P5 = State("part", (Review("r1", status="REVOKED", judge="r1"),))
P6 = State("part", (Review("r1", covers=False, judge="r1"),))
P7 = State("item_level", (Review("r1", status="REVOKED", judge="r1"),))
P8 = State("item_level", (Review("r1", outcome="NO_PASS", scope="no_part", status="REVOKED", judge="r1"),))
TWIN = State("item_level", (Review("r1", covers=False, judge="r1"),))
# inferred, not probed
HUMAN_NONCOVERING = State("item", (Review("h", bound=False, human=True, covers=False, judge="h"),))
P7_STALE = State("item_level", (Review("r1", basis_ok=False, judge="r1"),))
P8_PART = State("item_level", (Review("r1", outcome="NO_PASS", scope="part", status="REVOKED", judge="r1"),))
BESIDE_BLOCKED = State("item", (Review("R1", basis_ok=False), Review("R2", status="BLOCKED")))
TWIN_PRE_C = State("item_level", (Review("r1", covers=False, pre_c=True, judge="r1"),))

MEMBERS = {"P1": P1, "P2": P2, "P3": P3, "P4": P4, "P5": P5, "P6": P6, "P7": P7, "P8": P8, "twin": TWIN,
           "human_noncovering": HUMAN_NONCOVERING, "P7_stale": P7_STALE, "P8_part": P8_PART}


def strands(design: str) -> list:
    return sorted(m for m, s in MEMBERS.items() if stranded(s, design))


CASES = [
    # the members: each strands on the built rules; the recommended branch's route completes ---------------------
    S5Case("p1_a_revoked_item_review_takes_revalidate_and_discharges",
           "P1 (B1 alone): B1 widens the pending candidate's loss to REVOKED, so REVALIDATE(r1) is derived; a "
           "different judge's re-review bound to it is admitted and REVIEW(X) discharges (D ends X instead)",
           ("REVALIDATE", "DISCHARGED"), readings(P1, "D_route", "Bi"), {"built": NO_STRAND}),
    S5Case("p2_a_revoked_review_beside_a_stale_one_revalidates_both",
           "P2 (B1 beside stale): the short-circuit no longer counts the revoked R2, so REVALIDATE(R1) and "
           "REVALIDATE(R2) are derived (the first qualifying re-review ends the other, no longer depended on)",
           (("REVALIDATE", ("R1", "R2")), "DISCHARGED"),
           {"proposed": lambda: (evaluate(P2, "proposed")[2], complete(P2, "proposed")),
            "built": lambda: (evaluate(P2, "built")[2], complete(P2, "built")),
            "D_route": lambda: (evaluate(P2, "D_route")[2], complete(P2, "D_route"))},
           {"built": NO_STRAND + "; I4: a context move that stales only R1 derives its REVALIDATE"}),
    S5Case("p3_a_noncovering_item_review_is_refused_and_review_x_stays_ready",
           "P3 (F1, item): under C the non-covering PASS is refused at admission (Manual §4.2: an actor never "
           "removes from the minimum), so REVIEW(X) stays unanswered and ready, and a covering review discharges it",
           ("READY", "DISCHARGED"), readings(P3, "A2_only", "C_only", "B"),
           {"built": NO_STRAND, "B": "B alone: a current non-covering review is not lost, so no route fires"}),
    S5Case("p4_a_noncovering_principal_review_leaves_contract_answerable",
           "P4 (F1, principal): as P3 on a CONTRACT candidate; O1's end needs a lost review and none is lost",
           ("READY", "DISCHARGED"), readings(P4, "A2_only", "C_only", "D"), {"built": NO_STRAND, "D": NO_STRAND}),
    S5Case("p5_a_revoked_part_review_takes_revalidate",
           "P5 (part, revoked): a part's pending candidate takes the same _review_revalidations path as an item's",
           ("REVALIDATE", "DISCHARGED"), readings(P5, "D_route"), {"built": NO_STRAND}),
    S5Case("p6_a_noncovering_part_review_is_refused",
           "P6 (part, non-covering): as P3", ("READY", "DISCHARGED"), readings(P6, "A2_only", "C_only"),
           {"built": NO_STRAND}),
    S5Case("p7_a_revoked_item_level_pass_is_rekeyed",
           "P7 (item level, a covering PASS revoked, re-observed at b81769b0 with the minimum): B-ii derives a "
           "fresh item-level REVIEW keyed on the lost answer; its answer discharges the item. NF-2's repair "
           "closed the fixture-envelope exit (a second bound PASS is refused OBLIGATION_ANSWERED)",
           ("REKEYED", "DISCHARGED"), readings(P7, "Bi", "coord", "D_route"), {"built": NO_STRAND}),
    S5Case("p8_a_revoked_item_level_nopass_naming_no_part_is_rekeyed",
           "P8: the objection gone, route 4's COORDINATE is gone; B-ii re-keys the item-level review on the lost "
           "adverse answer (REVALIDATE is for a passing judgment, so B-i falls back to COORDINATE(plan))",
           ("REKEYED", "DISCHARGED"), readings(P8, "Bi", "coord", "D_route"), {"built": NO_STRAND}),
    S5Case("the_item_level_coverless_twin_is_refused_and_stays_ready",
           "the item-level twin of F1 (b81769b0's fail-closed NF-1 repair: a coverless item-level PASS is admitted, "
           "answers, discharges nothing; a fresh covering PASS is refused OBLIGATION_ANSWERED): under C it is "
           "refused at admission and the item-level REVIEW stays ready",
           ("READY", "DISCHARGED"), readings(TWIN, "A2_only", "C_only", "B"),
           {"built": NO_STRAND, "B": "B alone: the coverless review is current, not lost"}),
    S5Case("a_humans_unbound_noncovering_pass_is_refused_too",
           "inferred, not probed: a human's unbound non-covering PASS answers as 'recorded on its target by an "
           "authenticated human' (Manual §10.3); C refuses it and A2 skips it alike",
           ("READY", "DISCHARGED"), readings(HUMAN_NONCOVERING, "A2_only", "C_only"), {"built": NO_STRAND}),
    S5Case("an_item_level_review_stale_with_no_part_moved_is_rekeyed",
           "inferred, not probed: an item-level reviewer's own recorded read moves, no part's outputs move "
           "(catalogue §13.7's wait does not apply)", ("REKEYED", "DISCHARGED"),
           readings(P7_STALE, "Bi", "coord"), {"built": NO_STRAND}),
    S5Case("a_revoked_item_level_nopass_naming_a_part_is_rekeyed",
           "inferred, not built: once revoked, the named part's predicate holds again and nothing re-derives the "
           "item-level review", ("REKEYED", "DISCHARGED"), readings(P8_PART, "Bi", "coord"), {"built": NO_STRAND}),
    S5Case("a_coverless_record_admitted_before_c_is_skipped_by_a2",
           "defence in depth: a coverless PASS admitted before C existed (fixture ledgers only; no real ledger holds "
           "one, F1) stays on the ledger; A2 keeps it from answering. C alone strands it",
           ("READY", "DISCHARGED"), readings(TWIN_PRE_C, "A2_only", "C_only"), {"built": NO_STRAND}),
    S5Case("every_offered_design_closes_every_member_and_no_component_does",
           "the expectation is §10.3's (no member strands); the recommended design and each offered alternative "
           "meet it, C alone except on a pre-C record; A2, B, C and D alone and the built rules do not",
           {"proposed": [], "Bi": [], "coord": [], "D_route": [], "A2_only": []},
           {"settled": lambda: {d: strands(d) for d in ("proposed", "Bi", "coord", "D_route", "A2_only")},
            "C_only": lambda: strands("C_only"),
            "built": lambda: strands("built"),
            "components": lambda: {d: strands(d) for d in ("A2", "B", "C", "D")}},
           {"built": NO_STRAND, "components": NO_STRAND + " (the one-predicate proposal alone, A2, does not close "
                                                          "the family, as Codex's B1 said)"}),

    # invariants (i)-(v) and the controls (survey §3.6) -----------------------------------------------------------
    S5Case("i_a_standing_in_scope_nopass_stays_refused_and_ends_x",
           "invariant (i): Manual §5.10 (g), §10.4: REFUSED while it stands; I1 end 4 takes the next iteration",
           ("REFUSED", "ANSWERED", ("END", "next-iteration")),
           {"built": lambda: evaluate(State("item", (Review("n", outcome="NO_PASS"),)), "built"),
            "settled": lambda: evaluate(State("item", (Review("n", outcome="NO_PASS"),)), "proposed"),
            "D_route": lambda: evaluate(State("item", (Review("n", outcome="NO_PASS"),)), "D_route")}),
    S5Case("i_an_item_level_nopass_naming_no_part_goes_to_the_principal",
           "invariant (i) at item level: route 4 (catalogue §10.4; register RR-6 row): REFUSED, COORDINATE(plan)",
           ("REFUSED", "ANSWERED", ("COORDINATE",)),
           {"built": lambda: evaluate(State("item_level", (Review("n", outcome="NO_PASS", scope="no_part"),)),
                                        "built"),
            "settled": lambda: evaluate(State("item_level", (Review("n", outcome="NO_PASS", scope="no_part"),)),
                                         "proposed")}),
    S5Case("iv_a_revoked_nopass_after_end_4_revives_nothing",
           "invariant (iv), P9: I1's end 4 is latched (R48); REVIEW(X) is no longer derived and the item "
           "re-dispatches", ("next-iteration"),
           {"built": lambda: complete(State("item", (Review("n", outcome="NO_PASS", status="REVOKED"),),
                                              ended4=True), "built"),
            "settled": lambda: complete(State("item", (Review("n", outcome="NO_PASS", status="REVOKED"),),
                                               ended4=True), "proposed")}),
    S5Case("ii_a_blocked_review_waits_on_its_adjudication",
           "invariant (ii), P10: Manual §5.3: an open blocking challenge suspends; ADJUDICATE(c) is the wait, no "
           "REVALIDATE, REVIEW(X) not re-dispatched; a DISMISSED adjudication then discharges",
           (("OPEN", "ANSWERED", ("WAIT", "ADJUDICATE")), "DISCHARGED"),
           {"built": lambda: (evaluate(State("item", (Review("r1", status="BLOCKED"),)), "built"),
                                complete(State("item", (Review("r1", status="BLOCKED"),)), "built")),
            "settled": lambda: (evaluate(State("item", (Review("r1", status="BLOCKED"),)), "proposed"),
                                 complete(State("item", (Review("r1", status="BLOCKED"),)), "proposed"))}),
    S5Case("ii_a_blocked_item_level_review_waits",
           "invariant (ii), P11", ("OPEN", "ANSWERED", ("WAIT", "ADJUDICATE")),
           {"built": lambda: evaluate(State("item_level", (Review("r1", status="BLOCKED"),)), "built"),
            "settled": lambda: evaluate(State("item_level", (Review("r1", status="BLOCKED"),)), "proposed")}),
    S5Case("ii_a_provisional_review_discharges_only_inside_an_override_listing_review",
           "invariant (ii): catalogue §10.5: P discharges provisionally inside the scope; outside it, OPEN with the "
           "ADJUDICATE wait (not probed; reasoned from Support.base and discharge)",
           (("DISCHARGED_PROVISIONAL", "ANSWERED", None), ("OPEN", "ANSWERED", ("WAIT", "ADJUDICATE"))),
           {"built": lambda: (evaluate(State("item", (Review("r1", status="PROVISIONAL"),), override_review=True),
                                         "built"),
                                evaluate(State("item", (Review("r1", status="PROVISIONAL"),)), "built")),
            "settled": lambda: (evaluate(State("item", (Review("r1", status="PROVISIONAL"),),
                                                override_review=True), "proposed"),
                                 evaluate(State("item", (Review("r1", status="PROVISIONAL"),)), "proposed"))}),
    S5Case("ii_a_blocked_review_beside_a_stale_one_derives_no_revalidate",
           "B1 keeps a BLOCKED qualifying review as present: no REVALIDATE of a stale sibling while its challenge "
           "is open (no route around a pending challenge)", (("WAIT", "ADJUDICATE"), ()),
           {"proposed": lambda: (evaluate(BESIDE_BLOCKED, "proposed")[2],
                                 revalidate_targets(BESIDE_BLOCKED, "proposed")),
            "built": lambda: (evaluate(BESIDE_BLOCKED, "built")[2], revalidate_targets(BESIDE_BLOCKED, "built"))}),
    S5Case("iii_a_nonindependent_pass_does_not_answer",
           "invariant (iii): Manual §10.3, §5.10 (f)-(g): it does not answer; its class is fixed at admission",
           ("OPEN", "READY", ("READY",)),
           {"built": lambda: evaluate(State("item", (Review("r1", nonind=True),)), "built"),
            "settled": lambda: evaluate(State("item", (Review("r1", nonind=True),)), "proposed")}),
    S5Case("v_answered_is_monotone_under_revocation",
           "invariant (v): Manual and catalogue §10.3 ('never dispatched again'), I4 ('answered once'): the answer "
           "is the same record after revocation", ("r1", "r1"),
           {"built": lambda: answered_before_after(State("item", (Review("r1"),)), {"status": "REVOKED"}, "built"),
            "settled": lambda: answered_before_after(State("item", (Review("r1"),)), {"status": "REVOKED"},
                                                      "proposed"),
            "A3": lambda: answered_before_after(State("item", (Review("r1"),)), {"status": "REVOKED"}, "A3")},
           {"A3": "§10.3, I4: A3 makes 'answered' depend on currency and re-dispatches REVIEW(X)"}),
    S5Case("v_a_cause_drift_keeps_the_answer_and_derives_one_route",
           "the settled SD-227 row: a passing review no longer recording the current uncertainty neither discharges "
           "nor stays current; REVALIDATE(review) follows and REVIEW(X) stays answered", (False, True),
           {"built": lambda: two_routes_after_drift(State("item", (Review("r1", records_u=False),)), "built"),
            "settled": lambda: two_routes_after_drift(State("item", (Review("r1", records_u=False),)), "proposed"),
            "A1": lambda: two_routes_after_drift(State("item", (Review("r1", records_u=False),)), "A1")},
           {"A1": "SD-227's row and §10.3: A1 makes REVIEW(X) ready again beside REVALIDATE, two routes for one "
                  "loss"}),
    S5Case("a_revoked_principal_review_already_ends_x",
           "the principal path closes revocation already (O1, the ContractCandidate reading): X ends '4 review "
           "lost' and CONTRACT is ready again; B leaves it unchanged", ("END", "CONTRACT ready"),
           {"built": lambda: outcome(State("principal", (Review("r1", status="REVOKED"),)), "built"),
            "settled": lambda: outcome(State("principal", (Review("r1", status="REVOKED"),)), "proposed")}),
    S5Case("a_stale_item_review_takes_i4s_revalidate",
           "I4: a context move that stales only the review derives its REVALIDATE directly",
           ("REVALIDATE", "DISCHARGED"),
           {"built": lambda: outcome(State("item", (Review("r1", basis_ok=False),)), "built"),
            "settled": lambda: outcome(State("item", (Review("r1", basis_ok=False),)), "proposed")}),
    S5Case("an_item_level_review_waits_while_a_part_moved",
           "catalogue §13.7: it waits on a part's re-dispatch while that part's outputs have moved",
           ("WAIT", "part re-dispatch"),
           {"built": lambda: evaluate(State("item_level", (Review("r1", basis_ok=False),), part_moved=True),
                                        "built")[2],
            "settled": lambda: evaluate(State("item_level", (Review("r1", basis_ok=False),), part_moved=True),
                                         "proposed")[2]}),
    S5Case("p12_a_humans_unbound_covering_pass_exits_outside_derivation",
           "P12: an authenticated human's unbound covering PASS discharges (Manual §10.4 reads any current "
           "judgment), but nothing derives or names that task, so it is no §10.3 route", "DISCHARGED",
           {"built": lambda: evaluate(State("item", P1.reviews + (Review("h", bound=False, human=True),)),
                                        "built")[0],
            "settled": lambda: evaluate(State("item", P1.reviews + (Review("h", bound=False, human=True),)),
                                         "proposed")[0]}),

    # the stakeholder's choices, computed -------------------------------------------------------------------------
    S5Case("c65_a_counter_challenge_restores_the_review_under_b_not_under_d",
           "C65: after a successful counter-challenge of the upholding the review is current again: under B its "
           "REVALIDATE ends ('current again', §10.2) and REVIEW(X) discharges; under D the end is latched and the "
           "candidate is discarded", "DISCHARGED",
           {"proposed": lambda: complete(State("item", (Review("r1", was_revoked=True),)), "proposed"),
            "D_route": lambda: complete(State("item", (Review("r1", was_revoked=True),)), "D_route")}),
    S5Case("c68_the_revoked_reviews_judge_is_excluded_from_its_revalidate",
           "C68: with only the revoked review's own judge eligible, the recommended reading waits on an eligible "
           "judge (human attention, SD-51); the alternative lets that judge re-review",
           "waits on an eligible judge",
           {"proposed": lambda: complete(State("item", P1.reviews, judges=("r1",)), "proposed"),
            "judge_allowed": lambda: complete(State("item", P1.reviews, judges=("r1",)), "proposed",
                                              exclude_revoked_judge=False)}),
    S5Case("c67_c_keeps_a_coverless_pass_off_the_ledger_and_a2_alone_does_not",
           "C67: under C the coverless PASS is refused at admission, so no reader of admitted records (Admission's "
           "OBLIGATION_ANSWERED, HUMAN_ATTENTION's _open, briefs, the inspector) sees a pass that discharges "
           "nothing; under A2 alone it is admitted and only answer skips it", ([], []),
           {"proposed": lambda: (on_ledger(P3, "proposed"), on_ledger(TWIN, "proposed")),
            "A2_only": lambda: (on_ledger(P3, "A2_only"), on_ledger(TWIN, "A2_only"))}),
    S5Case("c_is_scoped_away_from_the_real_ledgers_kinds",
           "design C refuses a coverless passing review only of a transformation or item-level target; a subject-"
           "triple REVIEW or ACCEPTANCE (boundary kinds on the real ledger, engine.py _BOUNDARY_KINDS) and an "
           "adverse review (§5.10 (d)) are untouched", (True, True, False, False),
           {"proposed": lambda: (c_refuses("transformation", Review("r", covers=False)),
                                 c_refuses("item_level", Review("r", covers=False)),
                                 c_refuses("subject", Review("r", covers=False)),
                                 c_refuses("transformation", Review("r", outcome="NO_PASS", covers=False)))}),
]

assert set(OFFERED) | {"proposed"} <= set(DESIGNS)
