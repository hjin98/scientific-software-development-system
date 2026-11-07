"""Manual amendment A12 (proposed, revision 2): cases for ``a12_model``.

Expectations are written from the proposal's text (``MANUAL-AMENDMENT-A12-PROPOSAL-SSDS-8.0-PENDING-CANDIDATE-
ABSORB.md`` §4) and the accepted texts it cites: Manual §5.2, §5.10, §7.4-§7.6, §8.3 step 4, §10.4, §11.5, §18.4,
§18.5; catalogue §7.1, §7.6, §8.3 step 4 (a), §11.5 (3), §18.4; the Stage S round's S-1, S-2, S-2b, S-8, S-11, S-13
and S-14; the gate-lift plan's R32; F35 (Phase F plan); the integration design (revision 7, accepted for detailing,
SD-164 to SD-170): I1 end 7, I5's branches, I6's merit codes, I11's alignments; F-b and SD-113 to SD-117; SD-161.
Never from running the rules.
``refutes`` names the source each refuted reading is raised against. A shared misreading of the proposal would agree
on both sides; Review checks that.
"""

from __future__ import annotations

from a12_model import (ADMITTED, S14_PLACEMENTS, absorb, admit_absorb, adoption_lost, adverse, after_integration,
                       classify_key, disagreement_route, dispatcher, integration, intake_admitted, realignment_owed,
                       result_admission, route_after_refusal, s14_placement, sigma_after)
from cases_s5_1 import S5Case

K = ("u", "scope")
D = ("abs1", K)                      # the quarantined delta: absorption abs1 set key K to the observed value
CUR = {K: "abs1"}                    # K's current delta is D
FIXED = {"X": [D]}                   # X's A names D
H_FRAME = absorb("ATTESTED_HUMAN", "X")
H_ADMITTED = absorb("ATTESTED_HUMAN", ADMITTED)
STALE = {K: "abs7"}                  # a new run of K: abs7 is its current delta
R1 = adverse("REJECT", "AGENT", id="r1")

CASES = [
    # the record (§4.1-§4.2) --------------------------------------------------------------------------------------
    S5Case("frame_absorb_enacts_nothing_at_its_admission",
           "SD-161 and proposal §4.2 (Manual §18.4): an ABSORB declaring the frame of the candidate whose A names "
           "the delta enacts nothing at its own admission; Manual §5.2: it does not act in the admitted state "
           "before that enactment integrates", ({K: "v0"}, ("ADMIT",)),
           {"settled": lambda: sigma_after([("dispose", H_FRAME)], FIXED, CUR),
            "enact_at_admission": lambda: sigma_after([("dispose", H_FRAME)], FIXED, CUR,
                                                      reading="enact_at_admission")},
           {"enact_at_admission": "SD-161; Manual §5.2 (acting records)"}),
    S5Case("records_only_absorb_still_enacts_at_its_admission",
           "proposal §4.2: an ABSORB declaring the admitted frame keeps catalogue §18.4's records-only meaning "
           "(SD-69): it enacts at its admission", ({K: "v1"}, ("ADMIT",)),
           {"settled": lambda: sigma_after([("dispose", H_ADMITTED)], FIXED, CUR)}),
    S5Case("frame_absorb_of_a_delta_its_a_does_not_name_refused",
           "proposal §4.2: a frame ABSORB names a delta of that transformation's A", "REF_TARGET",
           {"settled": lambda: admit_absorb(absorb("ATTESTED_HUMAN", "X", ("abs1", ("w", "kind"))), FIXED)}),
    S5Case("frame_absorb_naming_no_fixed_transformation_refused",
           "catalogue §8.3 step 2: every identity a record names exists; X is fixed by its task result (§7.1)",
           "REF_TRANSFORMATION", {"settled": lambda: admit_absorb(absorb("ATTESTED_HUMAN", "Y"), FIXED)}),
    S5Case("frame_absorb_of_a_stale_delta_refused",
           "proposal §4.8 (8) (note 7): a frame ABSORB names an element of A that is still its key's current delta",
           "REF_TARGET", {"settled": lambda: admit_absorb(H_FRAME, FIXED, current=STALE)}),
    S5Case("agents_or_stale_records_only_absorb_enacts_nothing",
           "S-2 (an agent's ABSORB stands for nothing) and S-8 (only a current delta is adopted)",
           (({K: "v0"}, ("ADMIT",)), ({K: "v0"}, ("ADMIT",))),
           {"settled": lambda: (sigma_after([("dispose", absorb("AGENT", ADMITTED))], FIXED, CUR),
                                sigma_after([("dispose", H_ADMITTED)], FIXED, STALE))}),
    S5Case("absorb_under_a_standing_adverse_disposition_refused_in_either_frame",
           "catalogue §18.4, unchanged: an ABSORB of a delta on which an adverse disposition already stands is "
           "refused", ("REF_ADVERSE", "REF_ADVERSE"),
           {"settled": lambda: (admit_absorb(H_FRAME, FIXED, [adverse()]),
                                admit_absorb(H_ADMITTED, FIXED, [adverse()]))}),
    S5Case("agents_frame_absorb_admitted_and_counts_for_nothing",
           "S-2 and F-b (SD-115, SD-117): an agent's ABSORB is admitted and stands for nothing; only an attested "
           "human is independent of a delta, whose authors are unknown", ("ADMIT", "ENACTMENT_ADOPTION"),
           {"settled": lambda: (admit_absorb(absorb("AGENT", "X"), FIXED),
                                integration("X", [D], [absorb("AGENT", "X")], CUR)),
            "any_actor": lambda: (admit_absorb(absorb("AGENT", "X"), FIXED),
                                  integration("X", [D], [absorb("AGENT", "X")], CUR, reading="any_actor"))},
           {"any_actor": "Manual §5.10 (f); F-b, SD-117"}),
    S5Case("unattested_humans_absorb_counts_for_nothing",
           "Manual §5.10 (f): a human is independent of unknown authors only with its non-authorship attestation",
           "ENACTMENT_ADOPTION",
           {"settled": lambda: integration("X", [D], [absorb("HUMAN", "X")], CUR),
            "any_actor": lambda: integration("X", [D], [absorb("HUMAN", "X")], CUR, reading="any_actor")},
           {"any_actor": "Manual §5.10 (f); S-2"}),
    # the enactment condition (§4.3) ------------------------------------------------------------------------------
    S5Case("standing_human_absorb_enacts_at_the_integration",
           "SD-161 and proposal §4.3 (Manual §7.6, catalogue §8.3 step 4 (a)): the integration adopts the delta, "
           "validated with the authored change; under catalogue §18.4 as accepted the ABSORB enacted at its "
           "admission and S-8 then refuses the integration (S-14)", ({K: "v1"}, ("ADMIT", "ADOPT")),
           {"settled": lambda: sigma_after([("dispose", H_FRAME), ("integrate", "X")], FIXED, CUR),
            "enact_at_admission": lambda: sigma_after([("dispose", H_FRAME), ("integrate", "X")], FIXED, CUR,
                                                      reading="enact_at_admission")},
           {"enact_at_admission": "SD-161; S-14 (catalogue §18.4 with S-8)"}),
    S5Case("a_alone_adopts_nothing",
           "Manual §18.5 (presence never gives authority) and SD-161: without a standing ABSORB in the candidate's "
           "frame, the integration is refused", "ENACTMENT_ADOPTION",
           {"settled": lambda: integration("X", [D], [], CUR),
            "no_absorb": lambda: integration("X", [D], [], CUR, reading="no_absorb")},
           {"no_absorb": "Manual §18.5; SD-161; S-14"}),
    S5Case("absorb_of_an_earlier_iteration_does_not_carry",
           "Manual §5.2 and R12: a later iteration is a new enactment, and a record of another enactment's frame "
           "does not act there (catalogue §32's note: nothing from a rejected iteration's frame carries)",
           "ENACTMENT_ADOPTION",
           {"settled": lambda: integration("X2", [D], [absorb("ATTESTED_HUMAN", "X1")], CUR),
            "any_enactment": lambda: integration("X2", [D], [absorb("ATTESTED_HUMAN", "X1")], CUR,
                                                 reading="any_enactment")},
           {"any_enactment": "Manual §5.2; R12 (SD-25, SD-26)"}),
    S5Case("absorb_holds_at_a_moved_head_while_the_delta_is_current",
           "integration design I5 (C18, SD-164) and I11 alignment 1: at a moved head the merge branch integrates the "
           "rebase X'_H, in X's enactment (Manual §5.2: a task's transformation with its clean machinery rebases), "
           "so the ABSORB declaring id(X) acts in its frame; the empty branch integrates X itself; S-8 keeps A' = A "
           "while the delta is current", ("ADOPT", "ADOPT"),
           {"settled": lambda: (integration("X'@H1", [D], [H_FRAME], {K: "abs1", ("v", "kind"): "abs3"}),
                                integration("X", [D], [H_FRAME], {K: "abs1", ("v", "kind"): "abs3"})),
            "rebase_new_enactment": lambda: (integration("X'@H1", [D], [H_FRAME], {K: "abs1", ("v", "kind"): "abs3"},
                                                         reading="rebase_new_enactment"),
                                             integration("X", [D], [H_FRAME], {K: "abs1", ("v", "kind"): "abs3"},
                                                         reading="rebase_new_enactment"))},
           {"rebase_new_enactment": "Manual §5.2 (enactments with their clean machinery rebases); integration "
                                    "design I5 (the rebase is in X's enactment) and I11"}),
    S5Case("a_rebase_keeps_a_only_while_the_delta_is_current",
           "S-8's rebase rule (A' = A only while each delta is current, else REF_TRANSFORMATION), checked at step 4 "
           "of the integration of X's enactment, itself or its rebase (I11)", ("REF_TRANSFORMATION", "REF_TRANSFORMATION"),
           {"settled": lambda: (integration("X'@H1", [D], [H_FRAME], STALE), integration("X", [D], [H_FRAME], STALE))}),
    S5Case("a_new_run_of_the_key_ends_the_adoption_in_derivation",
           "S-8: a new run is another delta, so A is not kept, and a request is refused REF_TRANSFORMATION; F35 (kept "
           "by the design's I6): that code does not judge the candidate, so the refusal leaves X pending; the "
           "design's I1 end 7 (adoption lost) ends X in derivation instead, a new iteration (I11 alignment 2)",
           ("REF_TRANSFORMATION", "PENDING", True),
           {"settled": lambda: (integration("X", [D], [H_FRAME], STALE),
                                route_after_refusal(integration("X", [D], [H_FRAME], STALE)),
                                adoption_lost("X", [D], [H_FRAME], STALE)),
            "refusal_ends": lambda: (integration("X", [D], [H_FRAME], STALE),
                                     route_after_refusal(integration("X", [D], [H_FRAME], STALE), "refusal_ends"),
                                     adoption_lost("X", [D], [H_FRAME], STALE))},
           {"refusal_ends": "F35 (Phase F plan), kept by the integration design's I6; I11 alignment 2"}),
    S5Case("only_merit_refusals_end_the_candidate",
           "F35 as built and kept (the design's I6): a REJECT ends X only when every reason judges the candidate "
           "(STRUCT_* included); ENACTMENT_MISSING and, under A12, the adoption condition's refusals wait",
           ("NEW_ITERATION", "PENDING", "PENDING", "PENDING", "INTEGRATED"),
           {"settled": lambda: tuple(route_after_refusal(c) for c in ("STRUCT_REVALIDATE", "ENACTMENT_MISSING",
                                                                       "ENACTMENT_ADOPTION", "REF_TRANSFORMATION",
                                                                       "ADOPT"))}),
    S5Case("derivation_ends_a_candidate_only_once_the_adoption_is_lost",
           "the design's I1 end 7 with proposal §3.1 point 8: lost when a delta is not current (a new run, a "
           "realignment) or an adverse disposition stands in X's frame with no ABSORB there; not lost while an "
           "ABSORB may still come or a vetoed one awaits adjudication, nor for an empty A",
           (True, True, True, False, False, False),
           {"settled": lambda: (adoption_lost("X", [D], [H_FRAME], STALE), adoption_lost("X", [D], [H_FRAME], {}),
                                adoption_lost("X", [D], [R1], CUR), adoption_lost("X", [D], [], CUR),
                                adoption_lost("X", [D], [H_FRAME, R1], CUR), adoption_lost("X", [], [], CUR))}),
    S5Case("a_realigned_key_refuses_the_adoption", "S-8: a realigned key has no current delta",
           "REF_TRANSFORMATION", {"settled": lambda: integration("X", [D], [H_FRAME], {})}),
    S5Case("records_only_absorb_while_pending_ends_the_candidates_adoption",
           "proposal §4.2 and open decision 2 (a): the admitted-frame ABSORB enacts at once, so at the integration "
           "the delta is no longer current (S-8). The literal reading 2 (b) refuses the admitted-frame ABSORB "
           "instead; it is compared, not refuted. The adoption is then lost, so derivation ends X (I1 end 7)",
           ({K: "v1"}, ("ADMIT", "ADMIT", "REF_TRANSFORMATION"), True),
           {"settled": lambda: (*sigma_after([("dispose", H_FRAME), ("dispose", H_ADMITTED), ("integrate", "X")],
                                             FIXED, CUR), adoption_lost("X", [D], [H_FRAME, H_ADMITTED], {})),
            "literal_pending": lambda: (*sigma_after([("dispose", H_FRAME), ("dispose", H_ADMITTED),
                                                      ("integrate", "X")], FIXED, CUR, reading="literal_pending"),
                                        adoption_lost("X", [D], [H_FRAME, H_ADMITTED], CUR))}),
    S5Case("two_candidates_naming_one_delta_the_seconds_adoption_is_lost",
           "S-8: once the first integration adopts it, the delta is not its key's current delta, so a request of "
           "the second is refused and its adoption is lost (I1 end 7)", ("ADOPT", "REF_TRANSFORMATION", True),
           {"settled": lambda: (*sigma_after([("dispose", absorb("ATTESTED_HUMAN", "X1")),
                                              ("dispose", absorb("ATTESTED_HUMAN", "X2")),
                                              ("integrate", "X1"), ("integrate", "X2")],
                                             {"X1": [D], "X2": [D]}, CUR)[1][2:],
                                adoption_lost("X2", [D], [absorb("ATTESTED_HUMAN", "X2")], {}))}),
    S5Case("a_promoting_adoption_also_needs_its_prospective_acceptance",
           "Manual §7.6 and §11.5, unchanged: a promotion carries a prospective acceptance that counts; the ABSORB "
           "does not replace it, nor it the ABSORB", ("ENACTMENT_MISSING", "ADOPT", "ENACTMENT_ADOPTION"),
           {"settled": lambda: (integration("X", [D], [H_FRAME], CUR, promotes=True),
                                integration("X", [D], [H_FRAME], CUR, promotes=True, prospective=True),
                                integration("X", [D], [], CUR, promotes=True, prospective=True))}),
    S5Case("frame_absorb_after_the_integration_is_refused",
           "proposal §4.4 and §4.8 (8): a frame ABSORB enacts only at its enactment's integration; after it the "
           "delta is adopted and no longer current, so a further frame ABSORB is refused and Σ is unchanged",
           ({K: "v1"}, ("ADMIT", "ADOPT", "REF_TARGET")),
           {"settled": lambda: sigma_after([("dispose", H_FRAME), ("integrate", "X"),
                                            ("dispose", absorb("ATTESTED_HUMAN", "X"))], FIXED, CUR)}),
    S5Case("an_empty_a_needs_no_absorb", "proposal §4.3: the condition reads each delta of A", "INTEGRATE",
           {"settled": lambda: integration("X", [], [], CUR)}),
    # the Dispatcher -----------------------------------------------------------------------------------------------
    S5Case("dispatcher_waits_for_the_absorb",
           "proposal §4.5 (3), §4.8 (7): the Dispatcher waits while the adoption condition can still hold, the "
           "intake step showing the candidate; submitting earlier is a request Admission must refuse, which leaves X "
           "pending (F35). ``submit_on_review`` is compared, not refuted", "WAIT_ADOPTION",
           {"settled": lambda: dispatcher("X", [D], [], CUR),
            "submit_on_review": lambda: dispatcher("X", [D], [], CUR, reading="submit_on_review")}),
    S5Case("dispatcher_integrates_once_the_absorb_stands", "proposal §4.5 (3)", "INTEGRATED",
           {"settled": lambda: dispatcher("X", [D], [H_FRAME], CUR)}),
    S5Case("dispatcher_waits_on_nothing_before_review", "catalogue §11.5 (3): review and conformance first", "WAIT",
           {"settled": lambda: dispatcher("X", [D], [H_FRAME], CUR, review_and_conformance=False)}),
    S5Case("a_stale_delta_sends_the_candidate_to_a_new_iteration",
           "catalogue §10.3 (no stranded obligation) and S-8 (the work is a new transformation): the condition can "
           "never hold again, so the Dispatcher does not wait; the candidate is a new iteration once the condition "
           "can no longer hold, ended in derivation with nothing submitted (I1 end 7; I11 alignment 2). Revision 1's "
           "submit-and-refuse route strands it, the refusal not being a merit code (F35); making it one (the design's "
           "weighed alternative) is compared", "NEW_ITERATION",
           {"settled": lambda: dispatcher("X", [D], [H_FRAME], STALE),
            "wait_always": lambda: dispatcher("X", [D], [H_FRAME], STALE, reading="wait_always"),
            "submit_when_lost": lambda: dispatcher("X", [D], [H_FRAME], STALE, reading="submit_when_lost"),
            "merit_codes": lambda: dispatcher("X", [D], [H_FRAME], STALE, reading="merit_codes")},
           {"wait_always": "catalogue §10.3; catalogue §10.4 route 3 (RR-7); S-8",
            "submit_when_lost": "F35 (kept by the integration design's I6); I1 end 7; I11 alignment 2"}),
    S5Case("an_adverse_disposition_with_no_absorb_sends_it_to_a_new_iteration",
           "catalogue §18.4 refuses a later ABSORB, and with no vetoed passing judgment §5.10 (g) derives no "
           "adjudication: nothing could end the wait (catalogue §10.3), so derivation ends the candidate (I1 end 7) "
           "and nothing is submitted", "NEW_ITERATION",
           {"settled": lambda: dispatcher("X", [D], [R1], CUR),
            "wait_always": lambda: dispatcher("X", [D], [R1], CUR, reading="wait_always"),
            "submit_when_lost": lambda: dispatcher("X", [D], [R1], CUR, reading="submit_when_lost")},
           {"wait_always": "catalogue §10.3; Manual §5.10 (g)",
            "submit_when_lost": "F35 (kept by the integration design's I6); I1 end 7"}),
    S5Case("a_vetoed_absorb_waits_on_its_adjudication",
           "Manual §5.10 (g): the veto of an acting ABSORB derives the owner's adjudication in X's frame, whose "
           "answer may still let the condition hold", "WAIT_ADOPTION",
           {"settled": lambda: dispatcher("X", [D], [H_FRAME, R1], CUR)}),
    # contrary dispositions (§4.4) --------------------------------------------------------------------------------
    S5Case("an_agents_reject_vetoes_a_pending_absorb",
           "Manual §5.10 (d): an adverse judgment objects by existence, in every state, to every passing judgment "
           "in its reach admitted before or after it; proposal §4.4", "ENACTMENT_ADOPTION",
           {"settled": lambda: integration("X", [D], [H_FRAME, adverse("REJECT", "AGENT")], CUR),
            "veto_after_enactment_only": lambda: integration("X", [D], [H_FRAME, adverse("REJECT", "AGENT")], CUR,
                                                             reading="veto_after_enactment_only")},
           {"veto_after_enactment_only": "Manual §5.10 (d), (h) 1"}),
    S5Case("an_owners_frame_absorb_superseding_the_reject_relieves_it_for_x",
           "proposal §4.4 (B2): the owner's adjudication supersedes the REJECT with an ABSORB declaring frame id(X) "
           "(catalogue §8.3 step 3, same kind); the refusal of an ABSORB under a standing adverse disposition does "
           "not count the disposition it supersedes; it ends the REJECT only where it acts (catalogue §7.5): in X's "
           "frame, so X adopts, while in the admitted state the REJECT still stands and discharges the INTAKE",
           ("ADMIT", "ADOPT", ("DISCHARGED", ())),
           {"settled": lambda: (admit_absorb(absorb("ATTESTED_HUMAN", "X", supersedes="r1"), FIXED, [H_FRAME, R1], CUR),
                                integration("X", [D], [H_FRAME, R1, absorb("ATTESTED_HUMAN", "X", supersedes="r1")],
                                            CUR),
                                intake_admitted([R1, absorb("ATTESTED_HUMAN", "X", supersedes="r1")]))}),
    S5Case("an_admitted_frame_superseder_adopts_at_once_and_ends_the_candidates_adoption",
           "proposal §4.4: a superseding ABSORB declaring the admitted frame is a records-only adoption, enacting at "
           "its admission (catalogue §18.4), so X's delta is then not current (S-8)",
           ({K: "v1"}, ("ADMIT", "ADMIT", "ADMIT", "REF_TRANSFORMATION")),
           {"settled": lambda: sigma_after([("dispose", H_FRAME), ("dispose", R1),
                                            ("dispose", absorb("ATTESTED_HUMAN", ADMITTED, supersedes="r1")),
                                            ("integrate", "X")], FIXED, CUR)}),
    S5Case("an_upheld_challenge_of_the_reject_relieves_it_everywhere",
           "Manual §5.10 (e) route 4: an upheld challenge against the adverse disposition ends it, needing no ABSORB",
           "ADOPT",
           {"settled": lambda: integration("X", [D], [H_FRAME, adverse("REJECT", "AGENT", superseded=True)], CUR)}),
    S5Case("an_agent_owners_superseder_relieves_nothing",
           "Manual §5.10 (e), (h) 2: only an independent record ends an objection; for a delta only an attested "
           "human is (F-b), so an agent owner is no eligible judge and the disagreement waits with human attention "
           "(§5.10 (h) 4)", "ENACTMENT_ADOPTION",
           {"settled": lambda: integration("X", [D], [H_FRAME, R1, absorb("AGENT", "X", supersedes="r1")], CUR)}),
    S5Case("an_adverse_disposition_in_another_frame_still_vetoes",
           "Manual §5.10 (d): an adverse judgment objects in every state, whatever its frame", "ENACTMENT_ADOPTION",
           {"settled": lambda: integration("X", [D], [H_FRAME, adverse("REJECT", "AGENT", "X2")], CUR)}),
    S5Case("upheld_before_the_integration_owes_no_realignment",
           "SD-117 (upheld: the owner's standing adverse disposition superseding the ABSORB) and S-1 (a realignment "
           "exists only while the adopting admission is the last setter of Σ[k]): nothing was adopted",
           ("ENACTMENT_ADOPTION", False),
           {"settled": lambda: _upheld_before(),
            "realign_pending": lambda: _upheld_before("realign_pending")},
           {"realign_pending": "S-1 (existence); SD-113"}),
    S5Case("after_the_integration_the_enacted_rule_applies",
           "catalogue §18.4, unchanged for an enacted ABSORB: a later standing adverse disposition vetoes its "
           "support and does not undo the enactment; an upholding owes S-1's realignment, ended by a later setter",
           (("v1", "VETOED"), True, False),
           {"settled": lambda: (after_integration(True), realignment_owed(True, True),
                                realignment_owed(True, True, later_setter=True))}),
    S5Case("disagreement_routes_where_the_absorb_acts",
           "Manual §5.10 (g) in the states where the vetoed ABSORB acts (§5.2): X's frame before the integration, "
           "the admitted state after; a delta with no owner waits with human attention (SD-117)",
           (("FRAME_X", "ADJUDICATE_OWNER"), ("ADMITTED_STATE", "ADJUDICATE_OWNER"), ("FRAME_X", "HUMAN_ATTENTION")),
           {"settled": lambda: (disagreement_route(True, False), disagreement_route(True, True),
                                disagreement_route(False, False))}),
    # the admitted state while pending ----------------------------------------------------------------------------
    S5Case("pending_frame_absorb_leaves_the_intake_open",
           "SD-116 (discharged when a disposition stands) read with Manual §5.2 (standing and disposition read only "
           "acting records) and §5.10 (h) 5 (a permissive record of a pending enactment changes no admitted value)",
           (("OPEN", ("X",)), ("DISCHARGED", ())),
           {"settled": lambda: (intake_admitted([H_FRAME], pending={"X"}), intake_admitted([H_FRAME], {"X"})),
            "pending_discharges": lambda: (intake_admitted([H_FRAME], pending={"X"}, reading="pending_discharges"),
                                           intake_admitted([H_FRAME], {"X"}))},
           {"pending_discharges": "Manual §5.2; §5.10 (h) 5"}),
    S5Case("intake_step_shows_a_candidate_before_any_absorb",
           "proposal §4.4 (B1): the human step shows each pending candidate whose A names the delta", ("OPEN", ("X",)),
           {"settled": lambda: intake_admitted([], pending={"X"})}),
    S5Case("superseded_dispositions_discharge_nothing", "SD-116 with Manual §5.10 (e)", (("OPEN", ()), ("OPEN", ())),
           {"settled": lambda: (intake_admitted([absorb("ATTESTED_HUMAN", superseded=True)]),
                                intake_admitted([adverse(superseded=True)]))}),
    # S-2b and step 4 (a) (§4.5) ----------------------------------------------------------------------------------
    S5Case("echo_of_a_key_a_names_is_the_adoption",
           "proposal §4.5: for a key A names, a merged value equal to the delta's is the adoption; S-2b's ground "
           "(no disposition adopts an echo) does not hold where the enactment condition supplies one; open decision 3 (b), "
           "``echo_first``, is compared, not refuted", "ADOPTS",
           {"settled": lambda: classify_key("A", "A", "B", "B", named_in_a=True),
            "echo_first": lambda: classify_key("A", "A", "B", "B", named_in_a=True, reading="echo_first")}),
    S5Case("echo_of_a_key_a_does_not_name_still_revalidates", "S-2b, unchanged", "STRUCT_REVALIDATE",
           {"settled": lambda: classify_key("A", "A", "B", "B")}),
    S5Case("untouched_key_carries_or_is_adopted", "S-2b and catalogue §8.3 step 4 (a)", ("CARRIES", "ADOPTS"),
           {"settled": lambda: (classify_key("A", "B", "B", "B"), classify_key("A", "B", "B", "B", True))}),
    S5Case("another_value_over_a_named_key_revalidates",
           "R32: STRUCT_REVALIDATE for an adopted value that is not the observed delta", "STRUCT_REVALIDATE",
           {"settled": lambda: classify_key("A", "B", "B", "C", True)}),
    S5Case("realigning_a_named_key_is_refused",
           "proposal §4.8 (5) and R32: for a key A names the adoption branch decides, and a merged value other than "
           "the element's (here Σ's) is STRUCT_REVALIDATE; without A it realigns", ("STRUCT_REVALIDATE", "REALIGNS"),
           {"settled": lambda: (classify_key("A", "B", "B", "A", True), classify_key("A", "B", "B", "A"))}),
    S5Case("a_conflicting_named_key_has_no_frame", "Manual §7.2, §7.4: a key changed differently on both sides",
           "CONFLICT", {"settled": lambda: classify_key("A", "C", "B", "D", True)}),
    # R32 (§4.6) --------------------------------------------------------------------------------------------------
    S5Case("result_with_a_and_no_absorb_admitted_and_adopts_nothing",
           "R32 as built (SD-161: it stays) and F42 (a result changes no Σ); A12 makes it a proposal", ("ADMIT", False),
           {"settled": lambda: result_admission([D], CUR, [])}),
    S5Case("result_naming_a_vetoed_or_stale_delta_refused", "R32: REF_ADOPTION, changing no Σ",
           (("REF_ADOPTION", False), ("REF_ADOPTION", False)),
           {"settled": lambda: (result_admission([D], CUR, [adverse()]), result_admission([D], {K: "abs7"}, []))}),
    # S-14 --------------------------------------------------------------------------------------------------------
    S5Case("s14_one_placement_now_adopts",
           "S-14's enumeration with A12's placement added: under the accepted texts none adopts (the SERIOUS "
           "CHALLENGE SD-161 answers); under A12 the attested human's ABSORB in the candidate's frame adopts, and "
           "the other placements still do not",
           ("REF_TRANSFORMATION", "ENACTMENT_ADOPTION", "NO_NEW_JUDGMENT", "ENACTMENT_ADOPTION", "ADOPT"),
           {"settled": lambda: tuple(s14_placement(p) for p in S14_PLACEMENTS),
            "accepted": lambda: tuple(s14_placement(p, "accepted") for p in S14_PLACEMENTS)},
           {"accepted": "SD-161 (S-14: no adopting integration is realizable under the accepted texts)"}),
]


def _upheld_before(reading: str = "settled"):
    """The owner upholds an attested human's REJECT before the integration: the upholding adverse disposition
    supersedes the frame ABSORB (SD-117), so the integration is refused and no adopting admission happened."""
    sigma, log = sigma_after([("dispose", absorb("ATTESTED_HUMAN", "X", id="a1")),
                              ("dispose", adverse("REJECT", "ATTESTED_HUMAN")),
                              ("dispose", adverse("REJECT", "ATTESTED_HUMAN", supersedes="a1")),
                              ("integrate", "X")], FIXED, CUR)
    return (log[-1], realignment_owed("ADOPT" in log, True, reading=reading))
