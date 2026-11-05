"""Gate-lift plan Stage S round, batch 2 cases: offers (S-4), reconstruction status and mode-crossing membership
(S-5).

Expectations are written from the accepted Manual §18.1, §19.1, §19.3-§19.5 and §0.6, the stakeholder's
decisions SD-124 and SD-126, and the Phase G readings GR14, GR27 and GR1, never from running the rules.
`refutes` names the reading each case was raised against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from offer_mode_gl import (cutover_condition_1, membership_move, offer_admissible, offer_disposition,
                           offer_integration, offered_paths, status)

POS = [(3, "c3"), (5, "c5"), (8, "c8")]
PROV = {"offered_by": "operator: feature branch x", "commit": "o1"}


def _offer(ancestors, actor="HUMAN", prov=None):
    return {"actor_class": actor, "commit": "o1", "ancestors": set(ancestors), "provenance": prov or PROV}


def _oa(rec, readings=("settled",)):
    return {r: (lambda r=r: offer_admissible(POS, rec, r)) for r in readings}


def _od(outcome="ABSORB", offer="r1", basis=None):
    return {"target": {"offer": offer}, "outcome": outcome,
            "basis": [{"offer": offer}] if basis is None else basis}


P = lambda actor, st, pos, standing=True, cls="HUMAN", att=True: {  # noqa: E731
    "actor": actor, "actor_class": cls, "attested": att, "status": st, "standing": standing, "position": pos}

CASES = [
    # S-4 -------------------------------------------------------------------------------------------------
    S5Case("offer_base_is_latest_admitted_ancestor",
           "the basis is computed from the latest admitted head the offer descends from (Manual §18.1: "
           "conservatively from its merge base)", ("ADMIT", 5),
           _oa(_offer({"o1", "x", "c5", "c3"}), ("settled", "first_ancestor")),
           {"first_ancestor": "Manual §18.1 (widening beyond need)"}),
    S5Case("offer_with_no_admitted_ancestor_refused",
           "unrelated history has no admitted base to compute a basis from", ("REF_BASE", None),
           _oa(_offer({"o1", "z"}), ("settled", "empty_base")), {"empty_base": "Manual §18.1, §7.2"}),
    S5Case("an_agent_cannot_offer", "an agent's work enters through its result; an offer is recorded by a human "
           "or the Dispatcher", ("AUTH_ROLE", None), _oa(_offer({"o1", "c5"}, actor="AGENT"))),
    S5Case("offer_provenance_closed", "D-C7-OBJECTS: provenance members are closed", ("SCHEMA_RECORD", None),
           _oa(_offer({"o1", "c5"}, prov=dict(PROV, note="x")))),
    S5Case("offer_widens_over_unadmitted_history",
           "a commit between the basis position and the offer's true merge base is part of the offered change",
           {"a.py", "b.py"},
           {"settled": lambda: offered_paths({5: {"a.py": 1, "b.py": 1, "c.py": 1}}, 5,
                                             {"a.py": 2, "b.py": 2, "c.py": 1})}),
    S5Case("offer_disposition_admitted", "an ABSORB naming the offer with its identity basis", "ADMIT",
           {"settled": lambda: offer_disposition({"r1"}, _od())}),
    S5Case("offer_cannot_be_quarantined",
           "QUARANTINE isolates observed paths; an offer is not in the observed tree", "REF_OUTCOME",
           {"settled": lambda: offer_disposition({"r1"}, _od("QUARANTINE"))}),
    S5Case("offer_disposition_basis_minimum", "the minimum basis is the target", "BASIS_MINIMUM",
           {"settled": lambda: offer_disposition({"r1"}, _od(basis=[]))}),
    S5Case("unknown_offer_refused", "no offer record, no intake object", "REF_TARGET",
           {"settled": lambda: offer_disposition({"r1"}, _od(offer="r9"))}),
    S5Case("named_offer_integrates_only_after_standing_absorb",
           "Manual §18.1: offered content reaches the integration ref after its intake obligations are "
           "discharged (proposed reading, Q-L4; superseded by A11, see cases_a11_model point 1)", ("REF_INTAKE", "ADMIT", "ADMIT"),
           {"settled": lambda: (offer_integration(True, False), offer_integration(True, True),
                                offer_integration(False, False))}),
    # S-5 reconstruction ------------------------------------------------------------------------------------
    S5Case("investigator_proposal_enacts_nothing",
           "Manual §19.3: proposals alone enact nothing; status needs the owner", "OPAQUE",
           {"settled": lambda: status([P("inv", "RECONSTRUCTED", 4, cls="AGENT", att=False)], "own"),
            "any_proposal": lambda: status([P("inv", "RECONSTRUCTED", 4, cls="AGENT", att=False)], "own",
                                           "any_proposal")},
           {"any_proposal": "Manual §19.3"}),
    S5Case("owner_records_the_status", "the owner's proposal on the triple sets it", "PARTIAL",
           {"settled": lambda: status([P("inv", "RECONSTRUCTED", 4, cls="AGENT"), P("own", "PARTIAL", 6)], "own")}),
    S5Case("latest_owner_record_counts", "a later owner record replaces an earlier one", "RECONSTRUCTED",
           {"settled": lambda: status([P("own", "PARTIAL", 6), P("own", "RECONSTRUCTED", 9)], "own")}),
    S5Case("superseded_owner_record_falls_back", "a superseded record no longer stands", "PARTIAL",
           {"settled": lambda: status([P("own", "PARTIAL", 6), P("own", "RECONSTRUCTED", 9, standing=False)], "own")}),
    S5Case("ownerless_subject_needs_attested_human",
           "with no owner, only an attested human records it (SD-117's no-owner rule)", ("OPAQUE", "PARTIAL"),
           {"settled": lambda: (status([P("h", "PARTIAL", 3, att=False)], None),
                                status([P("h", "PARTIAL", 3)], None))}),
    S5Case("cutover_condition_1_against_policy_minimum",
           "Manual §0.6: RECONSTRUCTED for D1-D3, PARTIAL for D4", (False, True, True),
           {"settled": lambda: (cutover_condition_1("PARTIAL", "RECONSTRUCTED"),
                                cutover_condition_1("RECONSTRUCTED", "RECONSTRUCTED"),
                                cutover_condition_1("RECONSTRUCTED", "PARTIAL"))}),
    # S-5 membership ----------------------------------------------------------------------------------------
    S5Case("cross_mode_move_needs_its_record",
           "Manual §19.1: neither an ordinary request nor an adopted foreign declaration moves a unit between "
           "modes silently", "STRUCT_MODE",
           {"settled": lambda: membership_move("LEGACY(7.2.1)", "UNGOVERNED", None),
            "silent_move": lambda: membership_move("LEGACY(7.2.1)", "UNGOVERNED", None, reading="silent_move")},
           {"silent_move": "Manual §19.1"}),
    S5Case("cross_mode_move_with_record", "the unit's MODE_TRANSITION in the same request", "ADMIT",
           {"settled": lambda: membership_move("LEGACY(7.2.1)", "UNGOVERNED",
                                               {"from": "LEGACY(7.2.1)", "to": "UNGOVERNED"})}),
    S5Case("record_must_match_the_modes", "a record naming other modes does not cover the move", "REF_TARGET",
           {"settled": lambda: membership_move("LEGACY(7.2.1)", "UNGOVERNED",
                                               {"from": "UNGOVERNED", "to": "LEGACY(7.2.1)"})}),
    S5Case("move_into_native_is_a_cutover",
           "into NATIVE only as a cutover carried by an integration (Manual §19.5)", ("REF_CUTOVER", "ADMIT"),
           {"settled": lambda: (membership_move("UNGOVERNED", "NATIVE", {"from": "UNGOVERNED", "to": "NATIVE"}),
                                membership_move("UNGOVERNED", "NATIVE", {"from": "UNGOVERNED", "to": "NATIVE"},
                                                carried_by_integration=True))}),
    S5Case("same_mode_move_needs_nothing", "a move between subjects of one mode is ordinary structure", "ADMIT",
           {"settled": lambda: membership_move("UNGOVERNED", "UNGOVERNED", None)}),
]
