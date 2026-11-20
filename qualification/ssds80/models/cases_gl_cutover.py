"""Gate-lift plan Stage S round, batch 10 cases (L9f): S-25 to S-28 (``cutover_gl``).

Expectations are written from the accepted Manual §0.4 (B1-B3), §3.5, §16.11 (g), §19.1, §19.3, §19.5-§19.7, §19.9,
§28, §29.7; catalogue §3.4, §4.4, §7.4, §7.5, §10.2, §13.3, §19.5; A11 §4.6 and §4.11; the register's §19 and S-5
rows; the gate-lift plan's R46, R156, R157, R158 and §4.2's L2e reading; SD-194; and, for S-28's fact case, the
built code at `1b4f00de` (``admission/legality.py`` ``memory_refusals``, ``derivation/conformance.py``
``evaluated``, ``admission/engine.py`` ``review_codes``, ``derivation/briefing.py`` ``memory_uncertainties``), never
from running the rules. ``refutes`` names the source each refuted reading is raised against. Readings computed but
not refuted are the alternatives put to the stakeholder (C53, C55, C57, C58): the case shows where they differ, not
which is chosen.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from cutover_gl import (L, N, U, UC, at_most_one_on_every_history, carried, carried_is_empty_on_every_history,
                        condition_2, cutover_integration, cutover_record_admission, frame_obligations, integrates,
                        record_admission_source, record_form, source_readings_agree, subject_rollback, unit_rollback)

C40 = "a" * 40
C40B = "b" * 40
RUN = {"run": {"kind": "BRANCH", "locator": "refs/heads/legacy-edit"}, "disposition": "PINNED"}
RUN2 = {"run": {"kind": "WORKPLAN", "locator": "workplans/active/X.md"}, "disposition": "DRAINED"}


def CUT(q=None, who="subject", frm=None):  # noqa: N802
    f = {who: "s", "from": frm or L("7.2.1"), "to": N()}
    if q is not None:
        f["quiescence"] = q
    return f


def BACK(to=None, baseline="default", who="subject"):  # noqa: N802
    t = to or L("7.2.1")
    f = {who: "s", "from": N(), "to": t}
    if baseline == "default":
        baseline = {"protocol": t.get("protocol", "7.2.1"), "public_source": C40, "recovery": C40B}
    if baseline is not None:
        f["baseline"] = baseline
    return f


ALL = {1: True, 2: True, 3: True, 4: True, 5: True}
HOLDERS = frozenset({"human:h"})
ELIGIBLE = frozenset({"human:a"})


def drifted(o):
    return {"u_review": (o, "A"), "review": "PASS", "integrates": True, "u_int": (o, "B")}


CASES = [
    # S-25: the form ------------------------------------------------------------------------------------------------
    S5Case("a_cutover_record_carries_its_quiescence_list",
           "catalogue §19.5 (5): the cutover record lists every known in-flight legacy run; R157: one form shared by "
           "subject and unit records", ("OK", "OK"),
           {"settled": lambda: (record_form(CUT([RUN, RUN2])), record_form(CUT([RUN], who="unit")))}),
    S5Case("an_empty_quiescence_list_is_admitted",
           "\"every known\" run can be none, and the signed record attests that (catalogue §19.5); R158's fork list "
           "precedent", "OK",
           {"settled": lambda: record_form(CUT([])),
            "nonempty_quiescence": lambda: record_form(CUT([]), "nonempty_quiescence")},
           {"nonempty_quiescence": "catalogue §19.5 (5) \"every known\"; R158"}),
    S5Case("an_absent_quiescence_list_is_refused",
           "condition 5 needs the list attested complete; an absent list states nothing, unlike an empty one",
           "SCHEMA_RECORD",
           {"settled": lambda: record_form(CUT()),
            "optional_quiescence": lambda: record_form(CUT(), "optional_quiescence")},
           {"optional_quiescence": "Manual §19.5 (5); catalogue §19.5 (5)"}),
    S5Case("a_run_listed_twice_is_refused",
           "one disposition per run; a duplicate, even with another disposition, is contradictory (S-8's B8, R3 and "
           "R9's uniqueness precedents)", "SCHEMA_RECORD",
           {"settled": lambda: record_form(CUT([RUN, {**RUN, "disposition": "DRAINED"}])),
            "duplicates_allowed": lambda: record_form(CUT([RUN, {**RUN, "disposition": "DRAINED"}]),
                                                      "duplicates_allowed")},
           {"duplicates_allowed": "round record batch 1-4 checks, B8; R157's LEGACY_RELEASE scope rule"}),
    S5Case("a_disposition_outside_the_three_is_refused", "catalogue §19.5 (5): DRAINED, PINNED or MIGRATED",
           ("SCHEMA_RECORD", "SCHEMA_RECORD"),
           {"settled": lambda: (record_form(CUT([{**RUN, "disposition": "ABANDONED"}])),
                                record_form(CUT([{"run": "legacy-edit", "disposition": "PINNED"}])))}),
    S5Case("a_rollback_record_names_its_baseline", "Manual §19.1, §19.7: a human-gated record naming the baseline",
           ("OK", "OK"), {"settled": lambda: (record_form(BACK()), record_form(BACK(who="unit")))}),
    S5Case("a_rollback_without_its_baseline_is_a_missing_rollback",
           "A11 §4.11: a missing rollback is ENACTMENT_ROLLBACK", "ENACTMENT_ROLLBACK",
           {"settled": lambda: record_form(BACK(baseline=None))}),
    S5Case("a_rollback_to_ungoverned_is_refused_with_a_baseline",
           "Manual §19.1: no process resumes in an UNGOVERNED subject", "ENACTMENT_ROLLBACK",
           {"settled": lambda: record_form(BACK(to=U, baseline={"protocol": "7.2.1", "public_source": C40,
                                                                "recovery": C40B}))}),
    S5Case("a_baseline_is_immutable_identities_never_a_ref_name",
           "Manual §19.7 \"never guessed\", B2 \"an immutable baseline\": a branch or tag name moves", "SCHEMA_RECORD",
           {"settled": lambda: record_form(BACK(baseline={"protocol": "7.2.1", "public_source": "main",
                                                          "recovery": C40B})),
            "ref_names": lambda: record_form(BACK(baseline={"protocol": "7.2.1", "public_source": "main",
                                                            "recovery": C40B}), "ref_names")},
           {"ref_names": "Manual §19.7, §0.4 B2"}),
    S5Case("a_release_without_a_public_source_is_named_as_none",
           "the release state's historical entries may have public_source_ref NONE (5.16.0, 6.0.0); §29.7: public "
           "fallback and recovery distinct", "OK",
           {"settled": lambda: record_form(BACK(to=L("6.0.0"), baseline={"protocol": "6.0.0", "public_source": "NONE",
                                                                        "recovery": C40B}))}),
    S5Case("the_baselines_protocol_is_the_target_modes",
           "§19.1: \"the baseline from which that process resumes\", the target LEGACY(p)'s", "ENACTMENT_ROLLBACK",
           {"settled": lambda: record_form(BACK(to=L("7.2.1"), baseline={"protocol": "7.1.0", "public_source": C40,
                                                                        "recovery": C40B}))}),
    S5Case("a_native_side_needs_the_shared_form",
           "R157: NATIVE moves to L9 in one shared form; 6b's {subject, mode} stays non-NATIVE (GR29)",
           ("SCHEMA_RECORD", "SCHEMA_RECORD", "OK"),
           {"settled": lambda: (record_form({"subject": "s", "mode": N()}),
                                record_form({"unit": "u", "from": L("7.2.1"), "to": N()}),
                                record_form({"subject": "s", "mode": U}))}),
    S5Case("native_to_native_is_neither_cutover_nor_rollback",
           "Manual §19.5: a cutover is from LEGACY(p) or UNGOVERNED; §19.7: a rollback is to LEGACY(p); GR29's latent "
           "ruleset-only difference stays unreachable", "SCHEMA_RECORD",
           {"settled": lambda: record_form({"subject": "s", "from": N("ssds-rules/4"), "to": N("ssds-rules/5"),
                                            "quiescence": []})}),
    S5Case("no_transition_into_or_out_of_unclassified", "GR29 (the model's REF_MODE)", ("REF_MODE", "REF_MODE"),
           {"settled": lambda: (record_form({"unit": "u", "from": UC, "to": N(), "quiescence": []}),
                                record_form({"unit": "u", "from": N(), "to": UC}))}),
    # S-25: the source mode -----------------------------------------------------------------------------------------
    S5Case("source_mode_readings_agree_on_every_admitted_history",
           "catalogue §7.4 and §19.5 compare \"the record's source mode\" with s's admitted mode; a signed member "
           "checked at the record's admission and a mode read at its position give the same frame", True,
           {"settled": source_readings_agree}),
    S5Case("a_wrong_source_mode_is_refused_at_the_records_own_admission",
           "the member's only behavioural difference: a record misnaming the mode it leaves fails early, not as a "
           "lost frame later", ("REFUSED", "OK"),
           {"settled": lambda: (record_admission_source(L("7.1.0"), L("7.2.1"), "member"),
                                record_admission_source(L("7.1.0"), L("7.2.1"), "held"))}),
    # S-25: whose baseline -------------------------------------------------------------------------------------------
    S5Case("a_subject_rolls_back_to_the_process_it_was_cut_over_from",
           "Manual §19.7 \"back to LEGACY(p)\", \"resume the pinned baseline process\", \"pre-cutover\"; B1: older "
           "version-bound work stays under its declared version", ("ADMIT", "ENACTMENT_ROLLBACK"),
           {"settled": lambda: (subject_rollback(L("7.1.0"), N(), BACK(to=L("7.1.0"))),
                                subject_rollback(L("7.1.0"), N(), BACK(to=L("7.2.1")))),
            "any_legacy": lambda: (subject_rollback(L("7.1.0"), N(), BACK(to=L("7.1.0")), "any_legacy"),
                                   subject_rollback(L("7.1.0"), N(), BACK(to=L("7.2.1")), "any_legacy")),
            "repository_baseline": lambda: (subject_rollback(L("7.1.0"), N(), BACK(to=L("7.1.0")),
                                                             "repository_baseline"),
                                            subject_rollback(L("7.1.0"), N(), BACK(to=L("7.2.1")),
                                                             "repository_baseline"))},
           {"any_legacy": "Manual §19.7 (\"back\", \"resume\"); §19.1",
            "repository_baseline": "Manual §19.7; §0.4 B1"}),
    S5Case("a_subject_cut_over_from_ungoverned_has_no_rollback",
           "Manual §19.1 and §32.2: \"an UNGOVERNED subject cut over has none\"; no process to resume",
           "ENACTMENT_ROLLBACK",
           {"settled": lambda: subject_rollback(U, N(), BACK(to=L("7.2.1"))),
            "any_legacy": lambda: subject_rollback(U, N(), BACK(to=L("7.2.1")), "any_legacy")},
           {"any_legacy": "Manual §19.1, §32.2"}),
    S5Case("a_subject_native_at_genesis_has_no_pre_cutover_baseline",
           "Manual §19.7: rollback is to the pre-cutover baseline; a subject no cutover made NATIVE has none",
           "ENACTMENT_ROLLBACK", {"settled": lambda: subject_rollback(None, N(), BACK())}),
    S5Case("a_unit_rolls_back_into_any_legacy_subject",
           "Manual §19.1: a unit leaving NATIVE \"goes only to a LEGACY(p) subject\", naming that process's baseline; "
           "a record naming another mode than the destination's is the existing REF_TARGET", ("ADMIT", "REF_TARGET"),
           {"settled": lambda: (unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit")),
                                unit_rollback(L("7.2.1"), BACK(to=L("7.1.0"), who="unit")))}),
    # S-26: condition 6 ----------------------------------------------------------------------------------------------
    S5Case("the_signed_record_is_the_cutover_decision",
           "Manual §19.5 (6) \"human-gated\", the Manual's word for a lifecycle record by an authenticated human "
           "(§3.5, §19.6, §19.9); §19.3 designates a human \"for its cutover decision\", and catalogue §19.5 has "
           "that human record the MODE_TRANSITION directly", "ENACT",
           {"settled": lambda: cutover_integration(ALL, "e1", "e1"),
            "separate_gate": lambda: cutover_integration(ALL, "e1", "e1", reading="separate_gate")}),
    S5Case("the_frame_derives_the_native_subjects_own_obligations",
           "catalogue §19.5: once the record acts, \"REVIEW(s, r), ACCEPT(s) and the cutover gate are derived there "
           "like any frame obligation\"; §7.5 and §10.2: the carrier item's gates on s's revision; none before",
           (frozenset(), frozenset({"ACCEPT(s)", "REVIEW(s,r)", "GATE(d2-owner-review)"}), frozenset({"ACCEPT(s)"})),
           {"settled": lambda: (frame_obligations("D2", ("d2-owner-review",), False),
                                frame_obligations("D2", ("d2-owner-review",), True),
                                frame_obligations("D4", (), True)),
            "separate_gate": lambda: (frame_obligations("D2", ("d2-owner-review",), False, "separate_gate"),
                                      frame_obligations("D2", ("d2-owner-review",), True, "separate_gate"),
                                      frame_obligations("D4", (), True, "separate_gate"))}),
    S5Case("condition_6_is_current_only_in_its_own_enactment",
           "catalogue §19.5: once per enactment; a new iteration is a new enactment and needs its own record",
           ("PENDING", "ENACT"),
           {"settled": lambda: (cutover_integration(ALL, "e1", "e2"), cutover_integration(ALL, "e2", "e2"))}),
    S5Case("only_the_designated_human_records_it",
           "catalogue §19.5 \"the actor policy designates\"; R156's cutover_holders; with none, refused (B9-G6, "
           "SD-194's pattern)", ("OK", "REFUSED", "REFUSED", "REFUSED"),
           {"settled": lambda: (cutover_record_admission("human:h", HOLDERS, ELIGIBLE),
                                cutover_record_admission("human:a", HOLDERS, ELIGIBLE),
                                cutover_record_admission("agent:x", HOLDERS, ELIGIBLE),
                                cutover_record_admission("human:a", None, ELIGIBLE)),
            "acceptance_branch": lambda: tuple(cutover_record_admission(a, d, ELIGIBLE, reading="acceptance_branch")
                                               for a, d in (("human:h", HOLDERS), ("human:a", HOLDERS),
                                                            ("agent:x", HOLDERS), ("human:a", None)))},
           {"acceptance_branch": "catalogue §19.5; SD-194 (R156's absent-key sentence read as status counting only)"}),
    S5Case("once_per_enactment_and_never_after_integration", "catalogue §19.5; register §19 row",
           ("REFUSED", "REFUSED"),
           {"settled": lambda: (cutover_record_admission("human:h", HOLDERS, ELIGIBLE, already_in_enactment=True),
                                cutover_record_admission("human:h", HOLDERS, ELIGIBLE, carrier_integrated=True))}),
    S5Case("an_unmet_condition_is_a_wait_not_a_new_iteration",
           "B9-G11: conditions 1-6 are records outside the candidate that a later record can supply (F35: merit "
           "codes judge the candidate itself); 61cd09b N6 (b) asserts no retry and so says nothing otherwise",
           {k: "PENDING" for k in (1, 2, 3, 4, 5)},
           {"settled": lambda: {k: cutover_integration({**ALL, k: False}, "e1", "e1") for k in (1, 2, 3, 4, 5)},
            "on_merits": lambda: {k: cutover_integration({**ALL, k: False}, "e1", "e1", reading="on_merits")
                                  for k in (1, 2, 3, 4, 5)}},
           {"on_merits": "admission/checks.py MERIT_CODES (F35); ENACTMENT_MISSING's class"}),
    # S-27: condition 2 ----------------------------------------------------------------------------------------------
    S5Case("every_changed_unit_of_the_subject_needs_its_equivalence",
           "catalogue §3.4: EQUIVALENCE targets (u, r_from, r_to, class); A11's per-unit pattern for composites",
           (True, False),
           {"settled": lambda: (condition_2(("p1", "p2"), {"p1": "a0", "p2": "b0"}, {"p1": "a1", "p2": "b1"},
                                            {("p1", "a0", "a1", "MIGRATION"), ("p2", "b0", "b1", "MIGRATION")}),
                                condition_2(("p1", "p2"), {"p1": "a0", "p2": "b0"}, {"p1": "a1", "p2": "b1"},
                                            {("p1", "a0", "a1", "MIGRATION")})),
            "whole_subject": lambda: (condition_2(("p1", "p2"), {"p1": "a0", "p2": "b0"}, {"p1": "a1", "p2": "b1"},
                                                  {("p1", "a0", "a1", "MIGRATION"), ("p2", "b0", "b1", "MIGRATION")},
                                                  reading="whole_subject"),
                                      condition_2(("p1", "p2"), {"p1": "a0", "p2": "b0"}, {"p1": "a1", "p2": "b1"},
                                                  {("p1", "a0", "a1", "MIGRATION")}, reading="whole_subject"))},
           {"whole_subject": "catalogue §3.4's EQUIVALENCE target; §19.3's per-unit test (A11)"}),
    S5Case("an_unchanged_tree_holds_condition_2",
           "catalogue §19.5: \"for a mode change with no content change, ... tree(C) = tree(B)\"; an equivalence "
           "relates two revisions, and none changed", True,
           {"settled": lambda: condition_2(("p1",), {"p1": "a0"}, {"p1": "a0"}),
            "needs_equivalence_on_unchanged": lambda: condition_2(("p1",), {"p1": "a0"}, {"p1": "a0"},
                                                                  reading="needs_equivalence_on_unchanged")},
           {"needs_equivalence_on_unchanged": "catalogue §19.5's unchanged-tree carrier"}),
    S5Case("an_editorial_or_representation_equivalence_covers_it",
           "catalogue §4.4: EDITORIAL and REPRESENTATION cover every class, and MIGRATION's coverage includes \"the "
           "cutover condition\"", True,
           {"settled": lambda: condition_2(("p1",), {"p1": "a0"}, {"p1": "a1"}, {("p1", "a0", "a1", "EDITORIAL")}),
            "strict_class": lambda: condition_2(("p1",), {"p1": "a0"}, {"p1": "a1"}, {("p1", "a0", "a1", "EDITORIAL")},
                                                reading="strict_class")},
           {"strict_class": "catalogue §4.4's covering rule"}),
    S5Case("a_consumer_class_or_vetoed_equivalence_does_not", "catalogue §4.4 (classes; a NOT_EQUIVALENT vetoes)",
           (False, False),
           {"settled": lambda: (condition_2(("p1",), {"p1": "a0"}, {"p1": "a1"},
                                            {("p1", "a0", "a1", "CONSUMER:api")}),
                                condition_2(("p1",), {"p1": "a0"}, {"p1": "a1"}, {("p1", "a0", "a1", "MIGRATION")},
                                            vetoed={("p1", "a0", "a1")}))}),
    S5Case("a_hop_counts_in_its_recorded_direction",
           "catalogue §4.4: \"hops keep their recorded direction\"; A11's undirected walk is stated for the status "
           "alone (§19.3), so an equivalence recorded from the native revision back does not state condition 2",
           False,
           {"settled": lambda: condition_2(("p1",), {"p1": "a0"}, {"p1": "a1"}, {("p1", "a1", "a0", "MIGRATION")})}),
    S5Case("a_meaning_change_in_the_carrier_is_not_separately_governed",
           "the reading (C57): \"separately governed\" is a change other than the carrier; an AUTHOR carrier changing "
           "a unit with no covering equivalence fails condition 2 (authoring_route, the alternative, passes)", False,
           {"settled": lambda: condition_2(("p1",), {"p1": "a0"}, {"p1": "a1"}, carrier="AUTHOR"),
            "authoring_route": lambda: condition_2(("p1",), {"p1": "a0"}, {"p1": "a1"}, carrier="AUTHOR",
                                                   reading="authoring_route")}),
    S5Case("a_units_cutover_reads_the_moved_unit_only",
           "Manual §19.5 (A11) item 2: \"on the moved unit's content\"", (True, False),
           {"settled": lambda: (condition_2(("u",), {"u": "c0"}, {"u": "c0"}),
                                condition_2(("u",), {"u": "c0"}, {"u": "c1"}))}),
    # S-28: template 5 on an item-level review ------------------------------------------------------------------------
    S5Case("two_drifted_parts_leave_two_uncertainties_on_the_built_rules",
           "built code at 1b4f00de: template 5 reads X's current result in the frame at the review's head "
           "(legality.py:438-447); once integrated the result is evaluated at the head its integration merged onto "
           "(conformance.py:839-849); review_codes re-reads no uncertainty (engine.py:2382-2407). So a cause that "
           "changes between the review and the integration leaves one per part", [("o1", "B"), ("o2", "B")],
           {"settled": lambda: carried({"p1": [drifted("o1")], "p2": [drifted("o2")]}),
            "review_guarantees": lambda: carried({"p1": [drifted("o1")], "p2": [drifted("o2")]},
                                                 reading="review_guarantees")},
           {"review_guarantees": "SC-C9-1's condition (survey C); the code cited in this case's reason"}),
    S5Case("at_most_one_fails_on_the_built_rules_and_holds_under_option_a",
           "every history of up to two parts (causes None, A, B at review and integration; every outcome; with and "
           "without a re-review): the built rules reach two, option A's integration re-read reaches none",
           (False, True, True),
           {"settled": lambda: (at_most_one_on_every_history("built"), at_most_one_on_every_history("option_a"),
                                carried_is_empty_on_every_history("option_a"))}),
    S5Case("option_a_waits_for_a_review_recording_the_integrated_uncertainty",
           "C58 option A: Manual §16.11 (g) \"No permissive effect of a result that states an uncertainty therefore "
           "exists before the uncertainty is accepted\"; the integration waits, and a re-review recording it lets it "
           "integrate; the built rule integrates at once", (False, True, True, []),
           {"settled": lambda: (integrates(drifted("o1"), "option_a"),
                                integrates({**drifted("o1"), "rereview": True}, "option_a"),
                                integrates(drifted("o1"), "built"),
                                carried({"p1": [{**drifted("o1"), "rereview": True}],
                                         "p2": [{**drifted("o2"), "rereview": True}]}, "option_a"))}),
    S5Case("an_unintegrated_iteration_is_not_judged_work",
           "Manual §16.11 (g)(1): the review carries the uncertainty \"where an independent review judges the result's "
           "work\"; the item-level target is the parts' latest integrations (catalogue §3.4 type 3; "
           "items.py:1020-1035). "
           "The brief lists every enactment (briefing.py:461-464)", [],
           {"settled": lambda: carried({"p1": [{"u_review": ("o1", "A"), "review": "NO_PASS", "integrates": False,
                                                "u_int": ("o1", "A")},
                                               {"u_review": ("o1", "B"), "review": "PASS", "integrates": True,
                                                "u_int": ("o1", "B")}]}),
            "as_built": lambda: carried({"p1": [{"u_review": ("o1", "A"), "review": "NO_PASS", "integrates": False,
                                                 "u_int": ("o1", "A")},
                                                {"u_review": ("o1", "B"), "review": "PASS", "integrates": True,
                                                 "u_int": ("o1", "B")}]}, reading="as_built")},
           {"as_built": "Manual §16.11 (g)(1); catalogue §3.4's type-3 target"}),
    S5Case("only_each_parts_latest_integration_is_judged",
           "the item-level target names each part's latest integration (catalogue §3.4 type 3; items.py:1020-1035): "
           "an earlier integration of the same part is not the work the review judges", [],
           {"settled": lambda: carried({"p1": [drifted("o1"), {"u_review": ("o1", "B"), "review": "PASS",
                                                               "integrates": True, "u_int": ("o1", "B")}]})}),
    S5Case("a_re_attested_enactment_is_read_on_its_current_result",
           "R46 and template 5 read X's current result; the brief reads the enactment's first (briefing.py:464). "
           "Re-attestation itself is S-17's, proposed and not checked", [],
           {"settled": lambda: carried({"p1": [{"u_first": ("o1", "A"), "u_review": ("o1", "B"), "review": "PASS",
                                                "integrates": True, "u_int": ("o1", "B")}]}),
            "first_result": lambda: carried({"p1": [{"u_first": ("o1", "A"), "u_review": ("o1", "B"),
                                                     "review": "PASS", "integrates": True, "u_int": ("o1", "B")}]},
                                            reading="first_result")},
           {"first_result": "plan R46; legality.py memory_refusals (current_result)"}),
]
