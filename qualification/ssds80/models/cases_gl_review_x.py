"""Gate-lift plan Stage S round, batch 11 cases (SD-237): S-30, ``REVIEW(X)`` answered by a review that cannot
discharge it (``review_x_gl``).

Expectations are written from the accepted Manual §4.2, §5.3, §5.10 (f)-(g), §8.3 step 7, §10.3, §10.4, §11.5 (3)
and §13.7; catalogue §4.1, §4.3, §10.2 (the ``REVALIDATE`` row), §10.3, §10.4, §10.5, §11.5 (3) and §13.7; the
integration design's I1 and I4; and the G2 register's settled SD-227 row (revision 10), never from running the rules.
The ``built`` reading reproduces what the survey's probes and the batch's drafting probe observed at ``b81769b0``
(``scratch-l9-2026-11-20/stage-s-review-x/probes/``, through signed Admission on scratch ledgers); it is refuted
wherever it strands, by Manual and catalogue §10.3 ("no stranded obligation").

Labels since G2 workplan revision 12 bound (accepted on blob 720efe58 at 548acac5; A13 supplies row 2 (b)'s Manual
§10.2 amendment, SD-263): the four cases whose value is row 2 (b)'s ``REREVIEW`` (P8, the part-naming and human adverse
members, ``c66b_table``) and the post-amendment aggregate are ``settled`` too (``REVISION_12``), and seven diagnostics
that also pin unselected alternatives keep ``proposed``. The two interim companions are kept ``settled`` as history
(the code realizes the interim on ``/1``-``/3``, frozen (SD-300), and row 2 (b) on ``/4`` since 5f0347f89): one pins
the interim's three disclosed strands, the other that every other settled case holds under the interim.
Revision 11 (accepted on blob 2aed7f93 at f8c2f819 after the
bounded GPT-family check and a same-family check passed; SD-241 to SD-246) had made the 24 cases whose expected value
is a chosen branch ``settled`` and kept those five ``proposed``. Before that: ``settled`` is decided by owner text, and its
computing reading is the recommended design, so the case shows
that design keeps the invariant (``built`` is computed beside it); ``proposed`` is the expected value of the batch's
recommended branch (revision 3: C + B; at item level C66 (a) B-i for a lost passing answer and C66 (b) B-ii's
``REREVIEW`` for a lost adverse one, after a Manual §10.2 amendment, the ``interim`` before it leaving (b) a
fail-closed strand; coverage read at admission; the Dispatcher's preference for a judge other than a revoked
review's), not a settlement. A ``*_table`` case (revision 1, the check's
N3) is ``proposed`` too: its expected value is the table of every offered design's value that the batch's questions
quote, so each alternative's quoted value is checked, not only computed. Every other computed, unrefuted reading is an
alternative put to the stakeholder (C65-C68). The partial designs ``A2``, ``B``, ``C`` and ``D`` alone are
components, not offers: where one strands a member it is refuted by §10.3 and named in ``refutes``."""

from __future__ import annotations

from cases_s5_1 import S5Case
from review_x_gl import (DESIGNS, Review, State, answered_before_after, c_refuses, complete, evaluate, on_ledger,
                         pick_judge, revalidate_targets, stranded, two_routes_after_drift)

NO_STRAND = "Manual §10.3 and catalogue §10.3: an answered, undischarged obligation with neither a ready nor a " \
            "waiting route is a defect"


def outcome(state: State, design: str, **kw) -> tuple:
    r = evaluate(state, design)[2]
    return (r[0] if r else "none", complete(state, design, **kw))


def readings(state: State, *alts: str, label: str = "proposed") -> dict:
    """The recommended design's reading under ``label`` (``settled`` once G2 workplan revision 11 bound), with
    ``built`` and the named alternatives beside it."""
    out = {label: lambda: outcome(state, "proposed"), "built": lambda: outcome(state, "built")}
    for a in alts:
        out[a] = lambda a=a: outcome(state, a)
    return out


OFFERED = ("C_A2", "A2_only", "Bi_coord", "Bii", "coord", "D_route")
ADVERSE_IL = ("P8", "P8_part", "human_il_adverse")
PASSING_IL = ("P7", "P7_stale", "human_il", "superseded_successor")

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
HUMAN_IL = State("item_level", (Review("h", bound=False, human=True, status="REVOKED", judge="h"),))
HUMAN_IL_ADVERSE = State("item_level", (Review("h", outcome="NO_PASS", scope="no_part", bound=False, human=True,
                                               status="REVOKED", judge="h"),))
FLIPPED = State("item", (Review("r1", covers=True, covers_now=False, judge="r1"),))
ADVERSE_NONCOVERING = State("item", (Review("n", outcome="NO_PASS", covers=False, judge="n"),))
INTEGRATED_REVOKED = State("integrated", (Review("r1", status="REVOKED", judge="r1"),))
BLOCKED_DRIFTED = State("item", (Review("r1", status="BLOCKED", records_u=False, judge="r1"),))
# an end occurred (r1 revoked alone) and stays ended after the counter-challenge restores r1
COUNTER = State("item", (Review("r1", was_revoked=True, judge="r1"),),
                history=((Review("r1", judge="r1"),), (Review("r1", status="REVOKED", judge="r1"),)))
# Codex's B3 trajectory: R1 and R2 current; R1 revoked beside a current R2; R1 restored; R2's extra read stale. No
# state ever met D's end condition, and R1 discharges
_R2 = Review("R2", bound=False, human=True, judge="h")
CODEX_D = State("item", (Review("R1", was_revoked=True, judge="r1"), Review("R2", bound=False, human=True,
                                                                           basis_ok=False, judge="h")),
                history=((Review("R1", judge="r1"), _R2), (Review("R1", status="REVOKED", judge="r1"), _R2),
                         (Review("R1", was_revoked=True, judge="r1"), _R2)))
# Codex's B1 (F-W1): a part's empty re-dispatch, its review covering the (empty) delta but not W's retained unit
FW1 = State("part", (Review("r1", covers=True, covers_retained=False, judge="r1"),))
FW1_FULL = State("part", (Review("r1", judge="r1"),))
# Codex's B4 state: a stale R1 beside a BLOCKED R2 that misses the current uncertainty
STALE_BESIDE_BLOCKED_DRIFT = State("item", (Review("R1", basis_ok=False, judge="r1"),
                                            Review("R2", status="BLOCKED", records_u=False, judge="r3")))
# Codex's N1: a human's covering item-level PASS R1 superseded by the same human's R2, then R2 revoked
SUPERSEDED_SUCCESSOR = State("item_level", (Review("R1", bound=False, human=True, superseded=True, judge="h"),
                                            Review("R2", bound=False, human=True, status="REVOKED", judge="h")))
TWIN_PRE_C = State("item_level", (Review("r1", covers=False, pre_c=True, judge="r1"),))

# Codex's recheck R1 (reached through signed Admission): R1 superseded by its author's R2, then R1 challenged (BLOCKED),
# then R2 revoked; and the transformation-level versions on an item's and a part's pending candidate (RN8)
SUPERSEDED_BLOCKED = State("item_level", (Review("R1", bound=False, human=True, superseded=True, status="BLOCKED",
                                                 judge="h"),
                                          Review("R2", bound=False, human=True, status="REVOKED", judge="h")))
ITEM_SUPERSEDED = State("item", (Review("R1", superseded=True, judge="r1"), Review("R2", status="REVOKED", judge="r1")))
ITEM_SUPERSEDED_BLOCKED = State("item", (Review("R1", superseded=True, status="BLOCKED", judge="r1"),
                                         Review("R2", status="REVOKED", judge="r1")))
PART_SUPERSEDED_BLOCKED = State("part", ITEM_SUPERSEDED_BLOCKED.reviews)
# RN10: a principal's candidate, R1 superseded, R2 revoked: O1's end, "4 review lost", as the built code reads it
PRINCIPAL_SUPERSEDED = State("principal", ITEM_SUPERSEDED.reviews)
UNSUPERSEDED_BLOCKED_BESIDE_REVOKED = State("item", (Review("R1", status="BLOCKED", judge="r1"),
                                                     Review("R2", status="REVOKED", judge="r3")))
# RN9: the member F-W1's fail-closed repair predictably creates (discharge reads all of W, Admission does not): a
# review missing retained W answers REVIEW(X), discharges nothing, and a covering re-review is refused
FW1_TWIN = FW1

MEMBERS = {"P1": P1, "P2": P2, "P3": P3, "P4": P4, "P5": P5, "P6": P6, "P7": P7, "P8": P8, "twin": TWIN,
           "human_noncovering": HUMAN_NONCOVERING, "P7_stale": P7_STALE, "P8_part": P8_PART,
           "human_il": HUMAN_IL, "human_il_adverse": HUMAN_IL_ADVERSE, "superseded_successor": SUPERSEDED_SUCCESSOR,
           "superseded_blocked": SUPERSEDED_BLOCKED, "item_superseded": ITEM_SUPERSEDED,
           "item_superseded_blocked": ITEM_SUPERSEDED_BLOCKED, "part_superseded_blocked": PART_SUPERSEDED_BLOCKED}


def strands(design: str) -> list:
    return sorted(m for m, s in MEMBERS.items() if stranded(s, design))


def _fail_under_interim() -> list:
    """The settled cases, other than G2 workplan revision 12's relabels, whose settled reading misses when the
    recommended design is replaced by the interim."""
    import review_x_gl
    saved = review_x_gl.DESIGNS["proposed"]
    review_x_gl.DESIGNS["proposed"] = review_x_gl.DESIGNS["interim"]
    try:
        return sorted(c.name for c in CASES if "settled" in c.compute and c.name not in _SELF | REVISION_12
                      and c.compute["settled"]() != c.expected)
    finally:
        review_x_gl.DESIGNS["proposed"] = saved


_SELF = {"every_relabelled_case_holds_under_the_binding_interim"}
#: G2 workplan revision 12's relabels (accepted on blob 720efe58; A13 supplies row 2 (b)'s Manual §10.2 amendment,
#: SD-263): the four cases whose value is row 2 (b)'s REREVIEW and the post-amendment aggregate. They compute on that
#: leg, which the interim lacks by construction, so revision 11's companion below keeps its population as history
REVISION_12 = {"p8_a_revoked_item_level_nopass_naming_no_part_takes_rereview_after_the_amendment",
               "a_revoked_humans_unbound_item_level_nopass_takes_rereview_after_the_amendment",
               "a_revoked_item_level_nopass_naming_a_part_takes_rereview_after_the_amendment",
               "c66b_table",
               "the_recommended_design_strands_no_member_and_no_component_closes_them"}


def unclosed(design: str) -> dict:
    """Every member a design does not close (the recheck's RB2): "reaches a decision" where its route stops at a
    COORDINATE(plan) decision whose chain completes only by re-executing the item; "stranded, fail-closed, until the
    amendment" for the interim's adverse leg; "stranded" otherwise."""
    out = {}
    for m, st in MEMBERS.items():
        got = complete(st, design)
        if got == "decision only":
            out[m] = "reaches a decision"
        elif got == "stranded":
            out[m] = "stranded, fail-closed, until the amendment" if design == "interim" and m in ADVERSE_IL \
                else "stranded"
    return out


CASES = [
    # the members: each strands on the built rules; the recommended branch's route completes ---------------------
    S5Case("p1_a_revoked_item_review_takes_revalidate_and_discharges",
           "P1 (B1 alone): B1 widens the pending candidate's loss to REVOKED, so REVALIDATE(r1) is derived; a "
           "different judge's re-review bound to it is admitted and REVIEW(X) discharges (D ends X instead)",
           ("REVALIDATE", "DISCHARGED"), readings(P1, "D_route", "Bii", label="settled"), {"built": NO_STRAND}),
    S5Case("p2_a_revoked_review_beside_a_stale_one_revalidates_both",
           "P2 (B1 beside stale): the short-circuit no longer counts the revoked R2, so REVALIDATE(R1) and "
           "REVALIDATE(R2) are derived (the first qualifying re-review ends the other, no longer depended on)",
           (("REVALIDATE", ("R1", "R2")), "DISCHARGED"),
           {"settled": lambda: (evaluate(P2, "proposed")[2], complete(P2, "proposed")),
            "built": lambda: (evaluate(P2, "built")[2], complete(P2, "built")),
            "D_route": lambda: (evaluate(P2, "D_route")[2], complete(P2, "D_route"))},
           {"built": NO_STRAND + "; I4: a context move that stales only R1 derives its REVALIDATE"}),
    S5Case("p3_a_noncovering_item_review_is_refused_and_review_x_stays_ready",
           "P3 (F1, item): under C the non-covering PASS is refused at admission (Manual §4.2: an actor never "
           "removes from the minimum), so REVIEW(X) stays unanswered and ready, and a covering review discharges it",
           ("READY", "DISCHARGED"), readings(P3, "C_A2", "A2_only", "B", label="settled"),
           {"built": NO_STRAND, "B": "B alone: a current non-covering review is not lost, so no route fires"}),
    S5Case("p4_a_noncovering_principal_review_leaves_contract_answerable",
           "P4 (F1, principal): as P3 on a CONTRACT candidate; O1's end needs a lost review and none is lost",
           ("READY", "DISCHARGED"), readings(P4, "C_A2", "A2_only", "D", label="settled"), {"built": NO_STRAND, "D": NO_STRAND}),
    S5Case("p5_a_revoked_part_review_takes_revalidate",
           "P5 (part, revoked): a part's pending candidate takes the same _review_revalidations path as an item's",
           ("REVALIDATE", "DISCHARGED"), readings(P5, "D_route", label="settled"), {"built": NO_STRAND}),
    S5Case("p5_a_revoked_part_review_beside_a_stale_one_revalidates_both",
           "P5 with P2's history on a part's pending candidate (inferred from P2 and P5): the part takes the pending "
           "candidate's _review_revalidations path, so both lost reviews are revalidated, not only the answer",
           (("REVALIDATE", ("R1", "R2")), "DISCHARGED"),
           {"settled": lambda: (evaluate(State("part", P2.reviews), "proposed")[2],
                                 complete(State("part", P2.reviews), "proposed")),
            "built": lambda: (evaluate(State("part", P2.reviews), "built")[2],
                              complete(State("part", P2.reviews), "built"))},
           {"built": NO_STRAND}),
    S5Case("p6_a_noncovering_part_review_is_refused",
           "P6 (part, non-covering): as P3", ("READY", "DISCHARGED"), readings(P6, "C_A2", "A2_only", label="settled"),
           {"built": NO_STRAND}),
    S5Case("p7_a_revoked_item_level_pass_takes_revalidate",
           "P7 (item level, a covering PASS revoked, re-observed at b81769b0 with the minimum): B-i derives "
           "REVALIDATE of the lost review (§10.2's general trigger, its item restriction read as not reaching an "
           "item-level review, SC-SX-2's first reading); a qualifying re-review bound to it discharges the item. "
           "NF-2's repair closed the fixture-envelope exit (a second bound PASS is refused OBLIGATION_ANSWERED)",
           ("REVALIDATE", "DISCHARGED"), readings(P7, "Bii", "coord", "D_route", "Bii0", label="settled"), {"built": NO_STRAND}),
    S5Case("p8_a_revoked_item_level_nopass_naming_no_part_takes_rereview_after_the_amendment",
           "P8: the objection gone, route 4's COORDINATE is gone; REVALIDATE cannot take a lost adverse answer. C66 (b), "
           "revision 3: REREVIEW after the Manual §10.2 amendment (recommended) discharges; the interim leaves a "
           "fail-closed strand; COORDINATE(plan) now reaches a decision that completes only by re-executing the item",
           ("REREVIEW", "DISCHARGED"), readings(P8, "interim", "Bi_coord", "coord", "D_route", "Bii0", label="settled"),
           {"built": NO_STRAND}),
    S5Case("a_revoked_humans_unbound_item_level_pass_takes_revalidate",
           "the check's B1 member (probe_check_human_il.py at b81769b0): a human's unbound covering item-level PASS "
           "answers and discharges; revoked, it stays the answer and strands. Revision 0's B-ii, a re-keyed REVIEW "
           "on the same target, is answered at once by that human record under §10.3's answer rule, so the strand "
           "recurs; REVALIDATE has no answer kind and completes (held by a human, as _revalidations holds a "
           "human's)",
           ("REVALIDATE", "DISCHARGED"), readings(HUMAN_IL, "Bii", "coord", "Bii0", label="settled"),
           {"built": NO_STRAND, "Bii0": NO_STRAND + " (§10.3's answer rule: 'or recorded on its target by an "
                                                    "authenticated human')"}),
    S5Case("a_revoked_humans_unbound_item_level_nopass_takes_rereview_after_the_amendment",
           "the check's B1, adverse variant (inferred, not probed): as P8; revision 0's re-keyed REVIEW strands",
           ("REREVIEW", "DISCHARGED"), readings(HUMAN_IL_ADVERSE, "interim", "Bi_coord", "coord", "Bii0", label="settled"),
           {"built": NO_STRAND, "Bii0": NO_STRAND}),
    S5Case("the_item_level_coverless_twin_is_refused_and_stays_ready",
           "the item-level twin of F1 (b81769b0's fail-closed NF-1 repair: a coverless item-level PASS is admitted, "
           "answers, discharges nothing; a fresh covering PASS is refused OBLIGATION_ANSWERED): under C it is "
           "refused at admission and the item-level REVIEW stays ready",
           ("READY", "DISCHARGED"), readings(TWIN, "C_A2", "A2_only", "B", label="settled"),
           {"built": NO_STRAND, "B": "B alone: the coverless review is current, not lost"}),
    S5Case("a_humans_unbound_noncovering_pass_is_refused_too",
           "inferred, not probed: a human's unbound non-covering PASS answers as 'recorded on its target by an "
           "authenticated human' (Manual §10.3); C refuses it and A2 skips it alike",
           ("READY", "DISCHARGED"), readings(HUMAN_NONCOVERING, "C_A2", "A2_only", label="settled"), {"built": NO_STRAND}),
    S5Case("an_item_level_review_stale_with_no_part_moved_takes_revalidate",
           "inferred, not probed: an item-level reviewer's own recorded read moves, no part's outputs move "
           "(catalogue §13.7's wait does not apply)", ("REVALIDATE", "DISCHARGED"),
           readings(P7_STALE, "Bii", "coord", label="settled"), {"built": NO_STRAND}),
    S5Case("a_revoked_item_level_nopass_naming_a_part_takes_rereview_after_the_amendment",
           "inferred, not built: once revoked, the named part's predicate holds again and nothing re-derives the "
           "item-level review; as P8", ("REREVIEW", "DISCHARGED"),
           readings(P8_PART, "interim", "Bi_coord", "coord", label="settled"), {"built": NO_STRAND}),
    S5Case("a_coverless_record_admitted_before_c_stays_a_disclosed_residual",
           "revision 1 (C alone, the check's N6): a coverless PASS admitted before C existed would stay on the ledger "
           "and strand. None exists: fixture ledgers are rebuilt per test run, their fixtures carry the minimum since "
           "b81769b0, and no real ledger reaches the target (F1). C + A2 closes it, at A2's cost",
           ("none", "stranded"), readings(TWIN_PRE_C, "C_A2", "A2_only", label="settled")),
    S5Case("a_superseded_answers_revoked_successor_is_the_record_revalidated",
           "Codex's N1 (probed by Codex at b81769b0): a human's covering item-level PASS R1, superseded by the same "
           "human's R2, then R2 revoked: R1 stays the answer (monotone) with currency F, R2 is REVOKED, nothing is "
           "derived. B-i revalidates the unsuperseded lost successor R2; revalidating the superseded answer R1 ends "
           "at once (catalogue §10.2: a REVALIDATE ends when its target is superseded) and strands",
           (("REVALIDATE", ("R2",)), "DISCHARGED"),
           {"settled": lambda: (evaluate(SUPERSEDED_SUCCESSOR, "proposed")[2],
                                 complete(SUPERSEDED_SUCCESSOR, "proposed")),
            "built": lambda: (evaluate(SUPERSEDED_SUCCESSOR, "built")[2], complete(SUPERSEDED_SUCCESSOR, "built")),
            "Bi_first": lambda: (evaluate(SUPERSEDED_SUCCESSOR, "Bi_first")[2],
                                 complete(SUPERSEDED_SUCCESSOR, "Bi_first"))},
           {"built": NO_STRAND, "Bi_first": NO_STRAND + " (catalogue §10.2: it ends when its target is superseded)"}),
    S5Case("a_superseded_blocked_answer_does_not_hide_its_successors_revalidate",
           "Codex's recheck R1, reached through signed Admission at b81769b0: a human's covering item-level PASS R1, "
           "superseded by the same human's R2, then R1 challenged (BLOCKED), then R2 revoked. R1 stays the answer; "
           "being superseded it can never be current again (Manual §5.5), so its open challenge is no wait for the "
           "item-level REVIEW and suppresses nothing; its ADJUDICATE stays its own obligation. B-i revalidates R2. "
           "Revision 4's model returned WAIT(ADJUDICATE) here",
           (("REVALIDATE", ("R2",)), "DISCHARGED"),
           {"settled": lambda: (evaluate(SUPERSEDED_BLOCKED, "proposed")[2], complete(SUPERSEDED_BLOCKED, "proposed")),
            "built": lambda: (evaluate(SUPERSEDED_BLOCKED, "built")[2], complete(SUPERSEDED_BLOCKED, "built"))},
           {"built": NO_STRAND}),
    S5Case("supersession_controls_table",
           "R1's controls and RN8's transformation-level versions: CLEAR-superseded R1 (N1) and BLOCKED-superseded R1 "
           "(R1) both give REVALIDATE(R2) at item level, on an item's and on a part's pending candidate; an "
           "unsuperseded BLOCKED R1 that otherwise qualifies keeps the ADJUDICATE wait and suppresses R2's "
           "revalidation; a superseded R1 is never counted as another qualifying review (RN8); on a principal's "
           "candidate, R1 superseded and R2 revoked end X, \"4 review lost\", as the built code does (RN10)",
           {"item_level_clear": ("REVALIDATE", ("R2",)), "item_level_blocked": ("REVALIDATE", ("R2",)),
            "item_clear": ("REVALIDATE", ("R2",)), "item_blocked": ("REVALIDATE", ("R2",)),
            "part_blocked": ("REVALIDATE", ("R2",)), "unsuperseded_blocked": ("WAIT", "ADJUDICATE"),
            "unsuperseded_blocked_targets": (), "principal_clear": ("END", "4 review lost")},
           {"settled": lambda: {
               "item_level_clear": evaluate(SUPERSEDED_SUCCESSOR, "proposed")[2],
               "item_level_blocked": evaluate(SUPERSEDED_BLOCKED, "proposed")[2],
               "item_clear": evaluate(ITEM_SUPERSEDED, "proposed")[2],
               "item_blocked": evaluate(ITEM_SUPERSEDED_BLOCKED, "proposed")[2],
               "part_blocked": evaluate(PART_SUPERSEDED_BLOCKED, "proposed")[2],
               "unsuperseded_blocked": evaluate(UNSUPERSEDED_BLOCKED_BESIDE_REVOKED, "proposed")[2],
               "unsuperseded_blocked_targets": revalidate_targets(UNSUPERSEDED_BLOCKED_BESIDE_REVOKED, "proposed"),
               "principal_clear": evaluate(PRINCIPAL_SUPERSEDED, "proposed")[2]}}),
    S5Case("the_predicted_f_w1_twin_is_refused_by_c",
           "the same-family recheck's RN9 (inferred, not built): repaired fail-closed as NF-1 was, F-W1 makes "
           "discharge read all of W while Admission still admits a review missing retained W; that review answers "
           "REVIEW(X), discharges nothing, and a covering re-review is refused OBLIGATION_ANSWERED: F1's P3 on "
           "retained units. C on W refuses the review, so REVIEW(X) stays ready. At b81769b0 the same review "
           "discharges wrongly instead (F-W1 itself)",
           ("READY", "DISCHARGED"),
           {"settled": lambda: outcome(FW1_TWIN, "proposed"), "built_fw1": lambda: outcome(FW1_TWIN, "built_fw1"),
            "built": lambda: outcome(FW1_TWIN, "built")},
           {"built_fw1": NO_STRAND}),
    S5Case("c_refuses_a_review_missing_ws_retained_units",
           "Codex's B1 (F-W1, executed at b81769b0 through signed Admission): a part's empty re-dispatch keeps its "
           "earlier output; a passing review with no content entry on that retained unit is admitted, covers_outputs "
           "(frame.changed only) is vacuously true, and REVIEW(X) discharges and integrates: a wrong discharge, a "
           "pre-existing D4 defect outside SD-237's strand family, repaired separately (F-W1). C stated on W (the "
           "register's §4.3 row: every unit of W; Manual §5.10 (b)) refuses it; C stated as the helper's coverage "
           "(revision 3) does not",
           ([], "OPEN"),
           {"settled": lambda: (on_ledger(FW1, "proposed"), evaluate(FW1, "proposed")[0]),
            "built": lambda: (on_ledger(FW1, "built"), evaluate(FW1, "built")[0]),
            "C_delta": lambda: (on_ledger(FW1, "C_delta"), evaluate(FW1, "C_delta")[0])},
           {"built": "the register's §4.3 row ('a content entry on every unit of W'), Manual §5.10 (b): a wrong "
                     "discharge",
            "C_delta": "the same: a refusal on the delta's coverage admits the review that misses retained W"}),
    S5Case("discharge_reads_the_same_w_as_admission",
           "Codex's B1, 'every claimed discharge consumer enforce[s] that same set': a review missing W's retained "
           "unit that is on the ledger anyway (admitted before C, pre_c) discharges nothing under the recommended "
           "design, whose discharge term reads W too; at b81769b0 it discharges (F-W1)",
           "OPEN",
           {"settled": lambda: evaluate(State("part", (Review("r1", covers_retained=False, pre_c=True),)),
                                         "proposed")[0],
            "built": lambda: evaluate(State("part", (Review("r1", covers_retained=False, pre_c=True),)), "built")[0]},
           {"built": "the register's §4.3 row and Manual §5.10 (b): a wrong discharge (F-W1)"}),
    S5Case("a_review_covering_all_of_w_discharges_the_redispatch",
           "F-W1's full-coverage control: with content entries on every unit of W, retained ones included, the "
           "review is admitted and discharges", (["r1"], "DISCHARGED"),
           {"built": lambda: (on_ledger(FW1_FULL, "built"), evaluate(FW1_FULL, "built")[0]),
            "settled": lambda: (on_ledger(FW1_FULL, "proposed"), evaluate(FW1_FULL, "proposed")[0]),
            "C_delta": lambda: (on_ledger(FW1_FULL, "C_delta"), evaluate(FW1_FULL, "C_delta")[0])}),
    S5Case("a_stale_review_beside_a_blocked_one_missing_the_uncertainty_revalidates_both",
           "Codex's B4 state: R2's open challenge is not its only defect (it misses X's current uncertainty, "
           "SD-227), so it is no otherwise-qualifying review and suppresses nothing; both lost reviews take "
           "REVALIDATE (I4 for R1, SD-227 for R2); only a review whose sole defect is an open challenge keeps the "
           "wait and suppresses its siblings (ii_a_blocked_review_beside_a_stale_one_derives_no_revalidate)",
           (("REVALIDATE", ("R1", "R2")), "DISCHARGED"),
           {"settled": lambda: (evaluate(STALE_BESIDE_BLOCKED_DRIFT, "proposed")[2],
                                 complete(STALE_BESIDE_BLOCKED_DRIFT, "proposed")),
            "built": lambda: (evaluate(STALE_BESIDE_BLOCKED_DRIFT, "built")[2],
                              complete(STALE_BESIDE_BLOCKED_DRIFT, "built"))}),
    S5Case("the_recommended_design_strands_no_member_and_no_component_closes_them",
           "§10.3's expectation (no member strands), met by the recommended design once C66 (b)'s amendment is "
           "accepted; A2, B, C and D alone, revision 0's B-ii and the built rules do not meet it",
           [],
           {"settled": lambda: strands("proposed"),
            "built": lambda: strands("built"),
            "Bii0": lambda: strands("Bii0"),
            "components": lambda: sorted({m for d in ("A2", "B", "C", "D") for m in strands(d)})},
           {"built": NO_STRAND, "Bii0": NO_STRAND + " (the check's B1)",
            "components": NO_STRAND + " (the one-predicate proposal alone, A2, does not close the family, as "
                                      "Codex's B1 said)"}),
    S5Case("the_binding_interim_design_strands_exactly_the_disclosed_adverse_members",
           "G2 workplan revision 11's acceptance (the same-family check's A1, Codex's N1): until the later Manual §10.2 "
           "amendment the binding design is the interim (row 2 (b) deferred, SD-243), under which exactly the three "
           "disclosed lost adverse item-level members strand, fail-closed; every other member closes. Kept settled "
           "as that history at revision 12 (the code realizes the interim on /1-/3, frozen (SD-300), and row 2 (b) on "
           "/4 since 5f0347f89); the "
           "post-amendment aggregate is settled since revision 12",
           ["P8", "P8_part", "human_il_adverse"],
           {"settled": lambda: strands("interim"), "post_amendment": lambda: strands("proposed")}),
    S5Case("every_relabelled_case_holds_under_the_binding_interim",
           "G2 workplan revision 11's acceptance: the settled cases compute on the recommended design, which "
           "includes row 2 (b)'s REREVIEW; with that leg removed (the interim, the design that bound then and that "
           "the code still realizes on /1-/3, frozen (SD-300); on /4 row 2 (b) is built since 5f0347f89), every one of "
           "them still meets its expected value, as "
           "Codex's check of f8c2f819 found for the 24 relabelled cases. Kept as that history at revision 12: its "
           "population excludes revision 12's five relabels (REVISION_12), which compute on the REREVIEW leg",
           [],
           {"settled": lambda: _fail_under_interim()}),
    S5Case("unclosed_members_table",
           "the recheck's RB2: what each design leaves unclosed. The recommended design and C + A2, A2 alone and B-ii "
           "close every member; the interim leaves C66 (b)'s three adverse members a fail-closed strand until the "
           "amendment; COORDINATE(plan) for the adverse leg (Bi_coord), for every loss (coord) or under D reaches a "
           "decision that completes only by an R2 amendment, a withdrawal or a PARTITION, each re-executing the item",
           {"proposed": {}, "C_A2": {}, "A2_only": {}, "Bii": {},
            "interim": {m: "stranded, fail-closed, until the amendment" for m in ADVERSE_IL},
            "Bi_coord": {m: "reaches a decision" for m in ADVERSE_IL},
            "coord": {m: "reaches a decision" for m in ADVERSE_IL + PASSING_IL + ("superseded_blocked",)},
            "D_route": {m: "reaches a decision" for m in ADVERSE_IL + PASSING_IL + ("superseded_blocked",)}},
           {"proposed": lambda: {d: unclosed(d) for d in ("proposed", "C_A2", "A2_only", "Bii", "interim",
                                                          "Bi_coord", "coord", "D_route")}}),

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
           "invariant (ii): Manual §10.4, catalogue §10.5: P discharges provisionally only inside an override's scope "
           "or where policy permits provisional continuation for its kind (the policy leg is not modelled); outside "
           "it, OPEN with the ADJUDICATE wait (not probed; reasoned from Support.base and discharge)",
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
           {"settled": lambda: (evaluate(BESIDE_BLOCKED, "proposed")[2],
                                 revalidate_targets(BESIDE_BLOCKED, "proposed")),
            "built": lambda: (evaluate(BESIDE_BLOCKED, "built")[2], revalidate_targets(BESIDE_BLOCKED, "built"))}),
    S5Case("ii_a_blocked_pass_missing_the_uncertainty_takes_sd227s_revalidate",
           "the recheck's RN3: a BLOCKED pass that does not record X's current route-1 uncertainty does not qualify "
           "(SD-227's row: it 'neither discharges REVIEW(X) nor stays current'), so its challenge's wait is no "
           "route for REVIEW(X); SD-227's REVALIDATE(review) is derived as for a CLEAR one",
           ("REVALIDATE", ("r1",)),
           {"built": lambda: evaluate(BLOCKED_DRIFTED, "built")[2],
            "settled": lambda: evaluate(BLOCKED_DRIFTED, "proposed")[2]}),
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

    S5Case("i_an_adverse_noncovering_review_is_neither_refused_nor_skipped",
           "invariant (i) through acting and answer (the check's N3): an adverse review objects by existence "
           "(Manual §5.10 (d)), so C does not refuse it and A2 does not skip it: REFUSED, end 4",
           ("REFUSED", "ANSWERED", ("END", "next-iteration")),
           {"built": lambda: evaluate(ADVERSE_NONCOVERING, "built"),
            "settled": lambda: evaluate(ADVERSE_NONCOVERING, "proposed")}),
    S5Case("a_review_revoked_after_integration_takes_route_6",
           "the check's N5 control (probe_check_integrated.py at b81769b0): after integration REVIEW(X) is no longer "
           "derived and no REVALIDATE follows (SD-40); the item's predicate fails and route 6 re-dispatches",
           (("not derived", "-", ("REDISPATCH",)), "re-dispatch"),
           {"built": lambda: (evaluate(INTEGRATED_REVOKED, "built"), complete(INTEGRATED_REVOKED, "built")),
            "settled": lambda: (evaluate(INTEGRATED_REVOKED, "proposed"), complete(INTEGRATED_REVOKED, "proposed")),
            "D_route": lambda: (evaluate(INTEGRATED_REVOKED, "D_route"), complete(INTEGRATED_REVOKED, "D_route"))}),
    S5Case("v_coverage_read_at_admission_keeps_a_flipped_review_discharging",
           "the check's B2: covers_outputs reads the current head's frame while X is unintegrated "
           "(frames.py:315-322), so a review admitted covering can read non-covering later. Read at admission "
           "(the state C reads), it keeps discharging; read at the head, it strands under C alone",
           ("none", "DISCHARGED"), readings(FLIPPED, "C_A2", "cov_now", label="settled"),
           {"cov_now": NO_STRAND}),
    S5Case("v_answered_is_monotone_under_a_coverage_flip",
           "the check's B2 with A2: answer must read coverage in the admission state too, or a review admitted "
           "covering stops answering when the head's frame changes, against 'answered once' (I4; §10.3)", ("r1", "r1"),
           {"built": lambda: answered_before_after(State("item", (Review("r1"),)), {"covers_now": False}, "built"),
            "settled": lambda: answered_before_after(State("item", (Review("r1"),)), {"covers_now": False},
                                                     "C_A2"),
            "C_A2_cov_now": lambda: answered_before_after(State("item", (Review("r1"),)), {"covers_now": False},
                                                          "C_A2_cov_now")},
           {"C_A2_cov_now": "Manual and catalogue §10.3, I4: 'answered once'"}),

    # the stakeholder's choices, computed -------------------------------------------------------------------------
    S5Case("c65_table",
           "C65's quoted values: B derives REVALIDATE and discharges P1, P2 and P5, and after a counter-challenge "
           "of the upholding the review discharges again ('current again', §10.2); D ends X, latched, and the "
           "candidate stays discarded after the counter-challenge (an end occurred and stays ended); where another "
           "review prevented any end (Codex's trajectory), D ends nothing",
           {"proposed": {"P1": ("REVALIDATE", "DISCHARGED"), "P2": ("REVALIDATE", "DISCHARGED"),
                         "P5": ("REVALIDATE", "DISCHARGED"), "counter": ("none", "DISCHARGED"),
                         "codex_d": ("none", "DISCHARGED")},
            "D_route": {"P1": ("END", "next-iteration"), "P2": ("END", "next-iteration"),
                        "P5": ("END", "next-iteration"), "counter": ("END", "next-iteration"),
                        "codex_d": ("none", "DISCHARGED")}},
           {"proposed": lambda: {d: {m: outcome(st, d) for m, st in (("P1", P1), ("P2", P2), ("P5", P5),
                                                                       ("counter", COUNTER), ("codex_d", CODEX_D))}
                                 for d in ("proposed", "D_route")}}),
    S5Case("d_replays_its_end_condition_not_a_revocation_flag",
           "Codex's B3: D's end is the historical end condition (a qualifying review revoked with no other current "
           "qualifying review), replayed over the history. On Codex's four-state trajectory no state met it, so R1 "
           "discharges; revision 3's model read a per-review was_revoked flag and invented an end",
           ("DISCHARGED", "ANSWERED", None),
           {"proposed": lambda: evaluate(CODEX_D, "D_route"), "D_flag": lambda: evaluate(CODEX_D, "D_flag")},
           {"D_flag": "option D's own condition ('with no other current qualifying review'): no end occurred"}),
    S5Case("c66a_table",
           "C66 (a), a lost passing item-level answer: B-i's REVALIDATE (recommended) discharges all four, the "
           "superseded answer's revoked successor included (Codex's N1); B-ii's REREVIEW discharges them too, with a "
           "new kind; coord reaches a decision that completes only by re-execution; revision 0's re-keyed REVIEW "
           "strands the human ones",
           {"proposed": {m: ("REVALIDATE", "DISCHARGED") for m in PASSING_IL},
            "Bii": {m: ("REREVIEW", "DISCHARGED") for m in PASSING_IL},
            "coord": {m: ("COORDINATE", "decision only") for m in PASSING_IL},
            "Bii0": {"P7": ("REKEYED", "DISCHARGED"), "P7_stale": ("REKEYED", "DISCHARGED"),
                     "human_il": ("none", "stranded"), "superseded_successor": ("none", "stranded")}},
           {"proposed": lambda: {d: {m: outcome(MEMBERS[m], d) for m in PASSING_IL}
                                 for d in ("proposed", "Bii", "coord", "Bii0")}}),
    S5Case("c66b_table",
           "C66 (b), a lost adverse item-level answer: B-ii's REREVIEW after the Manual §10.2 amendment "
           "(recommended) discharges all three; before it (the interim) each is a fail-closed strand, the item "
           "OPEN; COORDINATE(plan) now (Bi_coord, coord) reaches a decision that completes only by re-executing the "
           "item; B-i's REVALIDATE cannot take an adverse answer; revision 0's re-keyed REVIEW strands the human one",
           {"proposed": {m: ("REREVIEW", "DISCHARGED") for m in ADVERSE_IL},
            "interim": {m: ("none", "stranded") for m in ADVERSE_IL},
            "Bi_coord": {m: ("COORDINATE", "decision only") for m in ADVERSE_IL},
            "coord": {m: ("COORDINATE", "decision only") for m in ADVERSE_IL},
            "Bii0": {"P8": ("REKEYED", "DISCHARGED"), "P8_part": ("REKEYED", "DISCHARGED"),
                     "human_il_adverse": ("none", "stranded")},
            "interim_item": {m: "OPEN" for m in ADVERSE_IL}},
           {"settled": lambda: {**{d: {m: outcome(MEMBERS[m], d) for m in ADVERSE_IL}
                                    for d in ("proposed", "interim", "Bi_coord", "coord", "Bii0")},
                                 "interim_item": {m: evaluate(MEMBERS[m], "interim")[0] for m in ADVERSE_IL}}}),
    S5Case("c67_table",
           "C67's quoted values: C alone (recommended) refuses every coverless member at admission and leaves "
           "REVIEW(X) ready; C + A2 and A2 alone close them too; only C keeps the record off the ledger; an adverse "
           "non-covering review is neither refused nor skipped under any of the three; a pre-C "
           "record strands under C alone; SD-237's literal one-predicate proposal (A1 alone) closes F1 but not B1 "
           "and doubles the route after a drift (refuted, v_a_cause_drift_...), and A3 re-dispatches an answered "
           "REVIEW(X) (refuted, v_answered_is_monotone_under_revocation)",
           {"proposed": {"members": ("READY", "DISCHARGED"), "on_ledger": [], "pre_c": ("none", "stranded"),
                         "adverse": ("END", "next-iteration")},
            "C_A2": {"members": ("READY", "DISCHARGED"), "on_ledger": [], "pre_c": ("READY", "DISCHARGED"),
                     "adverse": ("END", "next-iteration")},
            "A2_only": {"members": ("READY", "DISCHARGED"), "on_ledger": ["r1"], "pre_c": ("READY", "DISCHARGED"),
                        "adverse": ("END", "next-iteration")},
            "A1": {"P3": ("READY", "DISCHARGED"), "P1": ("none", "stranded")},
            "A3": {"P1": ("READY", "DISCHARGED")}},
           {"proposed": lambda: {
               **{d: {"members": sorted({outcome(st, d) for st in (P3, P4, P6, TWIN, HUMAN_NONCOVERING)})[0]
                      if len({outcome(st, d) for st in (P3, P4, P6, TWIN, HUMAN_NONCOVERING)}) == 1 else "differ",
                      "on_ledger": on_ledger(TWIN, d), "pre_c": outcome(TWIN_PRE_C, d),
                      "adverse": outcome(ADVERSE_NONCOVERING, d)}
                  for d in ("proposed", "C_A2", "A2_only")},
               "A1": {"P3": outcome(P3, "A1"), "P1": outcome(P1, "A1")}, "A3": {"P1": outcome(P1, "A3")}}}),
    S5Case("c68_table",
           "C68's quoted values: the recommended Dispatcher preference picks a judge other than every revoked "
           "review's and, with none, lets the revoked judge re-review (eligibility unchanged, nothing waits); an "
           "eligibility exclusion of every revoked judge (a Manual §5.10 (f) amendment) waits on an eligible judge; "
           "revision 0's row (exclude only the targeted review's judge) lets P2's revoked R2's judge answer "
           "REVALIDATE(R1), the check's B4; in P2 only R2 is revoked, so R1's judge (stale, not revoked) is not "
           "excluded by the preference (Codex's N2); for a human's lost item-level review, whose REVALIDATE a human holds, the "
           "preference means another authenticated human (the recheck's RN5)",
           {"prefer": {"P1_only_r1": "DISCHARGED", "P2_only_r3": "DISCHARGED", "P2_r3_r2_pick": "r2",
                       "human_il_pick": "h2", "P2_r1_r2_pick": "r1"},
            "exclude_all": {"P1_only_r1": "waits on an eligible judge", "P2_only_r3": "waits on an eligible judge",
                            "P2_r3_r2_pick": "r2", "human_il_pick": "h2", "P2_r1_r2_pick": "r1"},
            "exclude_own": {"P1_only_r1": "waits on an eligible judge", "P2_only_r3": "DISCHARGED",
                            "P2_r3_r2_pick": "r3", "human_il_pick": "h2", "P2_r1_r2_pick": "r2"}},
           {"proposed": lambda: {rule: {
               "P1_only_r1": complete(State("item", P1.reviews, judges=("r1",)), "proposed", judge_rule=rule),
               "P2_only_r3": complete(State("item", P2.reviews, judges=("r3",)), "proposed", judge_rule=rule),
               "P2_r3_r2_pick": pick_judge(State("item", P2.reviews, judges=("r3", "r2")),
                                           evaluate(P2, "proposed")[2], rule),
               "P2_r1_r2_pick": pick_judge(State("item", P2.reviews, judges=("r1", "r2")),
                                           evaluate(P2, "proposed")[2], rule),
               "human_il_pick": pick_judge(State("item_level", HUMAN_IL.reviews, judges=("h", "h2")),
                                           evaluate(HUMAN_IL, "proposed")[2], rule)}
               for rule in ("prefer", "exclude_all", "exclude_own")}}),
    S5Case("c67_c_keeps_a_coverless_pass_off_the_ledger_and_a2_alone_does_not",
           "C67: under C the coverless PASS is refused at admission, so no reader of admitted records (Admission's "
           "OBLIGATION_ANSWERED, HUMAN_ATTENTION's _open, briefs, the inspector) sees a pass that discharges "
           "nothing; under A2 alone it is admitted and only answer skips it", ([], []),
           {"settled": lambda: (on_ledger(P3, "proposed"), on_ledger(TWIN, "proposed")),
            "A2_only": lambda: (on_ledger(P3, "A2_only"), on_ledger(TWIN, "A2_only"))}),
    S5Case("the_named_components_compute_the_minimum_on_w",
           "Codex's recheck N4: the components C and A2 alone carry revision 4's minimum on W, so on the F-W1 review "
           "C refuses it and A2 skips it; the delta-only minimum is only the refuted C_delta and the built rules",
           ([], "READY", ["r1"]),
           {"proposed": lambda: (on_ledger(FW1, "C"), evaluate(FW1, "A2")[1], on_ledger(FW1, "C_delta"))}),
    S5Case("c_is_scoped_away_from_the_real_ledgers_kinds",
           "design C refuses a coverless passing review only of a transformation or item-level target; a subject-"
           "triple REVIEW or ACCEPTANCE (boundary kinds on the real ledger, engine.py _BOUNDARY_KINDS) and an "
           "adverse review (§5.10 (d)) are untouched", (True, True, False, False),
           {"settled": lambda: (c_refuses("transformation", Review("r", covers=True, covers_retained=False)),
                                 c_refuses("item_level", Review("r", covers=False)),
                                 c_refuses("subject", Review("r", covers=False)),
                                 c_refuses("transformation", Review("r", outcome="NO_PASS", covers=False)))}),
]

assert set(OFFERED) | {"proposed"} <= set(DESIGNS)
