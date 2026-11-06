"""Manual amendment A12 (proposed, revision 0): cases for ``a12_model``.

Expectations are written from the proposal's text (``MANUAL-AMENDMENT-A12-PROPOSAL-SSDS-8.0-PENDING-CANDIDATE-
ABSORB.md`` §4) and the accepted texts it cites: Manual §5.2, §5.10, §7.4-§7.6, §8.3 step 4, §10.4, §11.5, §18.4,
§18.5; catalogue §7.1, §7.6, §8.3 step 4 (a), §11.5 (3), §18.4; the Stage S round's S-1, S-2, S-2b, S-8, S-11, S-13
and S-14; the gate-lift plan's R32, R37 and R38; F-b and SD-113 to SD-117; SD-161. Never from running the rules.
``refutes`` names the source each refuted reading is raised against. A shared misreading of the proposal would agree
on both sides; Review checks that.
"""

from __future__ import annotations

from a12_model import (ADMITTED, S14_PLACEMENTS, absorb, admit_absorb, adverse, after_integration, classify_key,
                       disagreement_route, dispatcher, integration, intake_admitted, realignment_owed,
                       result_admission, route_after_refusal, s14_placement, sigma_after)
from cases_s5_1 import S5Case

K = ("u", "scope")
D = ("abs1", K)                      # the quarantined delta: absorption abs1 set key K to the observed value
CUR = {K: "abs1"}                    # K's current delta is D
FIXED = {"X": [D]}                   # X's A names D
H_FRAME = absorb("ATTESTED_HUMAN", "X")
H_ADMITTED = absorb("ATTESTED_HUMAN", ADMITTED)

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
           "R37, R38: on a rebase §10.4 admits, X integrates at the moved head in its own enactment; S-8 keeps A "
           "while the delta is current", "ADOPT",
           {"settled": lambda: integration("X", [D], [H_FRAME], {K: "abs1", ("v", "kind"): "abs3"})}),
    S5Case("a_new_run_of_the_key_refuses_the_adoption_as_a_new_iteration",
           "S-8's rebase rule, read at the integration: a new run is another delta, so A is not kept "
           "(REF_TRANSFORMATION); Manual §10.4: a refused integration of a pending candidate is a new iteration",
           ("REF_TRANSFORMATION", "NEW_ITERATION"),
           {"settled": lambda: (integration("X", [D], [H_FRAME], {K: "abs7"}),
                                route_after_refusal(integration("X", [D], [H_FRAME], {K: "abs7"})))}),
    S5Case("a_realigned_key_refuses_the_adoption", "S-8: a realigned key has no current delta",
           "REF_TRANSFORMATION", {"settled": lambda: integration("X", [D], [H_FRAME], {})}),
    S5Case("records_only_absorb_while_pending_ends_the_candidates_adoption",
           "proposal §4.2 and open decision 2 (a): the admitted-frame ABSORB enacts at once, so at the integration "
           "the delta is no longer current (S-8). The literal reading 2 (b) refuses the admitted-frame ABSORB "
           "instead; it is compared, not refuted", ({K: "v1"}, ("ADMIT", "ADMIT", "REF_TRANSFORMATION")),
           {"settled": lambda: sigma_after([("dispose", H_FRAME), ("dispose", H_ADMITTED), ("integrate", "X")],
                                           FIXED, CUR),
            "literal_pending": lambda: sigma_after([("dispose", H_FRAME), ("dispose", H_ADMITTED),
                                                    ("integrate", "X")], FIXED, CUR, reading="literal_pending")}),
    S5Case("two_candidates_naming_one_delta_the_second_is_refused",
           "S-8: once the first integration adopts it, the delta is not its key's current delta", ("ADOPT",
                                                                                                   "REF_TRANSFORMATION"),
           {"settled": lambda: sigma_after([("dispose", absorb("ATTESTED_HUMAN", "X1")),
                                            ("dispose", absorb("ATTESTED_HUMAN", "X2")),
                                            ("integrate", "X1"), ("integrate", "X2")],
                                           {"X1": [D], "X2": [D]}, CUR)[1][2:]}),
    S5Case("a_promoting_adoption_also_needs_its_prospective_acceptance",
           "Manual §7.6 and §11.5, unchanged: a promotion carries a prospective acceptance that counts; the ABSORB "
           "does not replace it, nor it the ABSORB", ("ENACTMENT_MISSING", "ADOPT", "ENACTMENT_ADOPTION"),
           {"settled": lambda: (integration("X", [D], [H_FRAME], CUR, promotes=True),
                                integration("X", [D], [H_FRAME], CUR, promotes=True, prospective=True),
                                integration("X", [D], [], CUR, promotes=True, prospective=True))}),
    S5Case("frame_absorb_after_the_integration_enacts_nothing_more",
           "proposal §4.2: a frame ABSORB enacts only at its enactment's integration; once that has integrated, "
           "it adds support and changes no Σ", ({K: "v1"}, ("ADMIT", "ADOPT", "ADMIT")),
           {"settled": lambda: sigma_after([("dispose", H_FRAME), ("integrate", "X"),
                                            ("dispose", absorb("ATTESTED_HUMAN", "X"))], FIXED, CUR)}),
    S5Case("an_empty_a_needs_no_absorb", "proposal §4.3: the condition reads each delta of A", "INTEGRATE",
           {"settled": lambda: integration("X", [], [], CUR)}),
    # the Dispatcher -----------------------------------------------------------------------------------------------
    S5Case("dispatcher_waits_for_the_absorb",
           "proposal §4.7 (catalogue §11.5 (3)): the Dispatcher submits once the integration's conditions would "
           "hold, the adoption's included; submitting earlier would be refused and, by Manual §10.4, cost a new "
           "iteration", "WAIT_ADOPTION",
           {"settled": lambda: dispatcher("X", [D], [], CUR),
            "submit_on_review": lambda: dispatcher("X", [D], [], CUR, reading="submit_on_review")},
           {"submit_on_review": "Manual §10.4; catalogue §11.5 (3) as amended"}),
    S5Case("dispatcher_integrates_once_the_absorb_stands", "proposal §4.7", "INTEGRATED",
           {"settled": lambda: dispatcher("X", [D], [H_FRAME], CUR)}),
    # contrary dispositions (§4.4) --------------------------------------------------------------------------------
    S5Case("an_agents_reject_vetoes_a_pending_absorb",
           "Manual §5.10 (d): an adverse judgment objects by existence, in every state, to every passing judgment "
           "in its reach admitted before or after it; proposal §4.4", "ENACTMENT_ADOPTION",
           {"settled": lambda: integration("X", [D], [H_FRAME, adverse("REJECT", "AGENT")], CUR),
            "veto_after_enactment_only": lambda: integration("X", [D], [H_FRAME, adverse("REJECT", "AGENT")], CUR,
                                                             reading="veto_after_enactment_only")},
           {"veto_after_enactment_only": "Manual §5.10 (d), (h) 1"}),
    S5Case("a_relieved_reject_lets_it_integrate",
           "Manual §5.10 (e): the owner's adjudication or the author's reassessment ends the objection", "ADOPT",
           {"settled": lambda: integration("X", [D], [H_FRAME, adverse("REJECT", "AGENT", superseded=True)], CUR)}),
    S5Case("upheld_before_the_integration_owes_no_realignment",
           "SD-117 (upheld: the owner's standing adverse disposition superseding the ABSORB) and S-1 (a realignment "
           "exists only while the adopting admission is the last setter of Σ[k]): nothing was adopted",
           ("ENACTMENT_ADOPTION", False),
           {"settled": lambda: (integration("X", [D], [absorb("ATTESTED_HUMAN", "X", superseded=True),
                                                       adverse("REJECT", "ATTESTED_HUMAN")], CUR),
                                realignment_owed(False, True)),
            "realign_pending": lambda: (integration("X", [D], [absorb("ATTESTED_HUMAN", "X", superseded=True),
                                                              adverse("REJECT", "ATTESTED_HUMAN")], CUR),
                                        realignment_owed(False, True, reading="realign_pending"))},
           {"realign_pending": "S-1 (existence); SD-113"}),
    S5Case("after_the_integration_the_enacted_rule_applies",
           "catalogue §18.4, unchanged for an enacted ABSORB: a later standing adverse disposition vetoes its "
           "support and does not undo the enactment; an upholding owes S-1's realignment",
           (("v1", "VETOED"), True), {"settled": lambda: (after_integration(True), realignment_owed(True, True))}),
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
           ("OPEN_SHOWS_PENDING", "DISCHARGED"),
           {"settled": lambda: (intake_admitted([H_FRAME]), intake_admitted([H_FRAME], {"X"})),
            "pending_discharges": lambda: (intake_admitted([H_FRAME], reading="pending_discharges"),
                                           intake_admitted([H_FRAME], {"X"}))},
           {"pending_discharges": "Manual §5.2; §5.10 (h) 5"}),
    # S-2b and step 4 (a) (§4.5) ----------------------------------------------------------------------------------
    S5Case("echo_of_a_key_a_names_is_the_adoption",
           "proposal §4.5: for a key A names, a merged value equal to the delta's is the adoption; S-2b's ground "
           "(no disposition adopts an echo) does not hold where the enactment condition supplies one", "ADOPTS",
           {"settled": lambda: classify_key("A", "A", "B", "B", named_in_a=True),
            "echo_first": lambda: classify_key("A", "A", "B", "B", named_in_a=True, reading="echo_first")},
           {"echo_first": "proposal §4.5; S-2b's 'Why'"}),
    S5Case("echo_of_a_key_a_does_not_name_still_revalidates", "S-2b, unchanged", "STRUCT_REVALIDATE",
           {"settled": lambda: classify_key("A", "A", "B", "B")}),
    S5Case("untouched_key_carries_or_is_adopted", "S-2b and catalogue §8.3 step 4 (a)", ("CARRIES", "ADOPTS"),
           {"settled": lambda: (classify_key("A", "B", "B", "B"), classify_key("A", "B", "B", "B", True))}),
    S5Case("another_value_over_a_named_key_revalidates",
           "R32: STRUCT_REVALIDATE for an adopted value that is not the observed delta", "STRUCT_REVALIDATE",
           {"settled": lambda: classify_key("A", "B", "B", "C", True)}),
    S5Case("realigning_a_named_key_realigns", "catalogue §8.3 step 4 (a): a merged value equal to Σ realigns",
           "REALIGNS", {"settled": lambda: classify_key("A", "B", "B", "A", True)}),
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
