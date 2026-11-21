"""Gate-lift plan Stage S round, batch 10 cases (L9f): S-25 to S-28 (``cutover_gl``).

Expectations are written from the accepted Manual §0.4 (B1-B3), §0.6, §3.5, §16.11 (g), §19.1, §19.3, §19.5-§19.7,
§19.9, §28, §29.7, §31.1 (G4), §32.2; catalogue §3.4, §4.4, §7.4, §7.5, §10.2, §13.3, §19.5 and :2791; A11 §4.6 and
§4.11; the register's §19 and S-5 rows; the gate-lift plan's R46, R156, R157, R158 and §4.2's L2e reading; SD-194;
and, for S-28's fact cases, the built code at `1b4f00de` (``admission/legality.py`` ``memory_refusals``,
``derivation/conformance.py`` ``evaluated``, ``admission/engine.py`` ``review_codes``, ``derivation/briefing.py``
``memory_uncertainties``) with the same-family check's probe ``probe_f_s28a.py`` through the real Admission, never
from running the rules.

Labels: a ``settled`` case is decided by owner text or, since G2 workplan revision 10 bound (the bounded GPT-family
check of ``5bd71a21``, blob ``4ca9ffba``), by the stakeholder's SD-227 to SD-232 as that revision's rows; a
``provisional`` case is settled on the baseline text but provisional on an open SERIOUS CHALLENGE (SC-L9T1-1, routed
by SD-226); the one ``proposed`` case left, ``the_unchanged_alternative_keeps_class_veto_and_endpoints``, computes C57
(d)'s unselected alternative as a diagnostic, not a settlement. ``refutes`` names
the source each refuted reading is raised against; a reading put to the stakeholder is computed and never refuted, so
the case shows where it differs, not which is chosen."""

from __future__ import annotations

from cases_s5_1 import S5Case
from cutover_gl import (L, N, U, UC, at_most_one_on_every_history, carried, carried_is_empty_on_every_history,
                        condition_2, cutover_integration, cutover_record_admission, frame_obligations,
                        integration_outcome, interim_lifecycle, record_admission_source, record_form,
                        source_readings_agree,
                        subject_rollback, unit_rollback)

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


FROM_LEGACY_OWN = (("unit_cutover", L("7.2.1")),)
FROM_LEGACY_SUBJECT = (("subject_cutover", L("7.2.1")),)
#: the check's probe: one unpartitioned item, its review at one cause, its integration at another
PROBE = {"u_review": ("o", "NO_ACCEPTED_PUBLICATION"), "review": "PASS", "integrates": True,
         "u_int": ("o", "UNPARSEABLE")}
ITER2 = {"p1": [{"u_review": ("o1", "A"), "review": "NO_PASS", "integrates": False, "u_int": ("o1", "A")},
                {"u_review": ("o1", "B"), "review": "PASS", "integrates": True, "u_int": ("o1", "B")}]}
REATT = {"p1": [{"u_first": ("o1", "A"), "u_review": ("o1", "B"), "review": "PASS", "integrates": True,
                 "u_int": ("o1", "B")}]}
REVS0 = {"s": "s0", "p1": "a0", "p2": "b0"}
REVS1 = {"s": "s1", "p1": "a1", "p2": "b1"}
PART_EQ = {("p1", "a0", "a1", "MIGRATION"), ("p2", "b0", "b1", "MIGRATION")}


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
    S5Case("source_mode_readings_agree_by_construction",
           "definitional, not evidence: the member's admission check forces from to the held mode, so the frames agree "
           "on every admitted history; the choice (C53 (a)) is representational", True,
           {"settled": source_readings_agree}),
    S5Case("a_wrong_source_mode_is_refused_at_the_records_own_admission",
           "C53 (a), decided by SD-228: the member's one behavioural difference, a record misnaming the mode it leaves fails "
           "early instead of as a lost frame later", ("REFUSED", "OK"),
           {"settled": lambda: (record_admission_source(L("7.1.0"), L("7.2.1"), "member"),
                                 record_admission_source(L("7.1.0"), L("7.2.1"), "held"))}),
    # S-25 (c): whose baseline: C53 (c) -----------------------------------------------------------------------------
    S5Case("a_subject_rolls_back_to_the_process_it_was_cut_over_from",
           "C53 (c), decided by SD-228: Manual §19.7 \"back to LEGACY(p)\", \"resume\", \"pre-cutover\"; §0.4 B1. Its "
           "alternatives are put to the stakeholder, not refuted: repository_baseline (§0.4 B3 \"the pre-cutover "
           "baseline is resolved from PROTOCOL-RELEASE-STATE.yaml\"; §29.7 \"currently 7.2.1\") and any_legacy",
           ("ADMIT", "ENACTMENT_ROLLBACK"),
           {"settled": lambda: (subject_rollback(L("7.1.0"), N(), BACK(to=L("7.1.0"))),
                                 subject_rollback(L("7.1.0"), N(), BACK(to=L("7.2.1")))),
            "any_legacy": lambda: (subject_rollback(L("7.1.0"), N(), BACK(to=L("7.1.0")), "any_legacy"),
                                   subject_rollback(L("7.1.0"), N(), BACK(to=L("7.2.1")), "any_legacy")),
            "repository_baseline": lambda: (subject_rollback(L("7.1.0"), N(), BACK(to=L("7.1.0")),
                                                             "repository_baseline"),
                                            subject_rollback(L("7.1.0"), N(), BACK(to=L("7.2.1")),
                                                             "repository_baseline"))}),
    S5Case("a_subject_cut_over_from_ungoverned_has_no_rollback",
           "provisional on SC-L9T1-1 (settled on the baseline text SD-226 keeps): Manual §19.1, \"an UNGOVERNED "
           "subject cut over has none\" (and §32.2's \"no way back\"); no process to resume, under every reading of "
           "C53 (c). "
           "Against G4's \"demonstrated rollback\" (§31.1): SC-L9T1-1, routed by SD-226", "ENACTMENT_ROLLBACK",
           {"provisional": lambda: subject_rollback(U, N(), BACK(to=L("7.2.1"))),
            "repository_baseline": lambda: subject_rollback(U, N(), BACK(to=L("7.2.1")), "repository_baseline"),
            "any_legacy": lambda: subject_rollback(U, N(), BACK(to=L("7.2.1")), "any_legacy")},
           {"any_legacy": "Manual §19.1"}),
    S5Case("a_subject_native_at_genesis_has_no_pre_cutover_baseline",
           "C53 (c), decided by SD-228: no cutover made it NATIVE, so it has no pre-cutover process; under repository_baseline "
           "it could roll back to 7.2.1 (the alternative, not refuted). G4 does not apply: no cutover",
           "ENACTMENT_ROLLBACK",
           {"settled": lambda: subject_rollback(None, N(), BACK()),
            "repository_baseline": lambda: subject_rollback(None, N(), BACK(), "repository_baseline")}),
    S5Case("a_unit_rolls_back_into_a_legacy_subject",
           "Manual §19.1: a unit leaving NATIVE \"goes only to a LEGACY(p) subject\", naming that process's baseline; "
           "a record naming another mode than the destination's is the existing REF_TARGET. The allowed origins: its "
           "own or its subject's cutover from LEGACY(p), or NATIVE at genesis (no text bars it); with two NATIVE "
           "stays, the cutover that began the current one decides",
           ("ADMIT", "REF_TARGET", "ADMIT", "ADMIT", "ADMIT"),
           {"settled": lambda: (unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit"), FROM_LEGACY_OWN),
                                unit_rollback(L("7.2.1"), BACK(to=L("7.1.0"), who="unit"), FROM_LEGACY_OWN),
                                unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit"), FROM_LEGACY_SUBJECT),
                                unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit"), ()),
                                unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit"),
                                              (("subject_cutover", L("7.2.1")), ("unit_cutover", L("7.1.0")))))}),
    S5Case("a_unit_that_entered_native_from_ungoverned_has_no_rollback",
           "provisional on SC-L9T1-1 (settled on the baseline text SD-226 keeps): Manual §19.1, \"a unit that entered "
           "NATIVE from UNGOVERNED has no way back\", whether it entered by its own cutover or its subject's (parts "
           "share their subject's mode, §19.1, M3; §32.2: it \"inherits the subject-level gap\"); the origin is the "
           "mode before the cutover that began its current NATIVE stay, so an earlier stay from LEGACY(p), ended by a "
           "rollback, does not lift it",
           ("ENACTMENT_ROLLBACK", "ENACTMENT_ROLLBACK", "ENACTMENT_ROLLBACK", "ENACTMENT_ROLLBACK"),
           {"provisional": lambda: (unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit"),
                                                  (("unit_cutover", U),)),
                                    unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit"),
                                                  (("subject_cutover", U),)),
                                    unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit"),
                                                  (("unit_cutover", L("7.2.1")), ("subject_cutover", U))),
                                    unit_rollback(L("7.1.0"), BACK(to=L("7.1.0"), who="unit"),
                                                  (("subject_cutover", L("7.2.1")), ("unit_cutover", U))))}),
    # S-26: condition 6: C55 ----------------------------------------------------------------------------------------
    S5Case("the_signed_record_is_the_cutover_decision",
           "C55, decided by SD-230: Manual §19.5 (6) \"human-gated\", the Manual's word for a lifecycle record by an "
           "authenticated human (§3.5, §19.6, §19.9); §19.3 designates a human \"for its cutover decision\", and "
           "catalogue §19.5 has that human record the MODE_TRANSITION directly. separate_gate is the alternative "
           "(a Manual question if chosen); §31.1's G4 approvals are program evidence outside the ledger",
           "ENACT",
           {"settled": lambda: cutover_integration(ALL, "e1", "e1"),
            "separate_gate": lambda: cutover_integration(ALL, "e1", "e1", reading="separate_gate")}),
    S5Case("the_frame_derives_the_native_subjects_own_obligations",
           "C55, decided by SD-230: catalogue §19.5, once the record acts \"REVIEW(s, r), ACCEPT(s) and the cutover gate are "
           "derived there like any frame obligation\", read as the carrier item's gates on s (§7.5, §10.2); none "
           "before",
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
           "codes judge the candidate itself); 61cd09b N6 (b)'s test asserts nothing about a retry",
           {k: "PENDING" for k in (1, 2, 3, 4, 5)},
           {"settled": lambda: {k: cutover_integration({**ALL, k: False}, "e1", "e1") for k in (1, 2, 3, 4, 5)},
            "on_merits": lambda: {k: cutover_integration({**ALL, k: False}, "e1", "e1", reading="on_merits")
                                  for k in (1, 2, 3, 4, 5)}},
           {"on_merits": "admission/checks.py MERIT_CODES (F35); ENACTMENT_MISSING's class"}),
    # S-27: condition 2: C57 ----------------------------------------------------------------------------------------
    S5Case("condition_2_names_a_migration_equivalence_on_the_subject",
           "C57, decided by SD-232 (literal): Manual §19.5 (2) \"a current MIGRATION-class equivalence\", catalogue §19.5 (2) "
           "\"a current EQUIVALENCE of class MIGRATION\", for the subject; part and composite equivalences do not "
           "entail each other (catalogue :2791, Manual §32.2). per_part (A11's per-unit status pattern) is the "
           "alternative", (True, False),
           {"settled": lambda: (condition_2("s", ("p1", "p2"), REVS0, REVS1, {("s", "s0", "s1", "MIGRATION")}),
                                 condition_2("s", ("p1", "p2"), REVS0, REVS1, PART_EQ)),
            "per_part": lambda: (condition_2("s", ("p1", "p2"), REVS0, REVS1, {("s", "s0", "s1", "MIGRATION")},
                                             reading="per_part"),
                                 condition_2("s", ("p1", "p2"), REVS0, REVS1, PART_EQ, reading="per_part"))}),
    S5Case("an_unchanged_revision_holds_condition_2",
           "C57 (d), decided by SD-232: catalogue §19.5 allows a carrier \"for a mode change with no content change, ... "
           "tree(C) = tree(B)\", and this draft reads condition 2 as then needing no equivalence. Not settled: "
           "§4.4's sat is about a content basis entry, not condition 2. needs_equivalence_on_unchanged is the "
           "alternative. A MIGRATE carrier's review records one anyway (§13.3)", True,
           {"settled": lambda: condition_2("s", ("p1",), {"s": "s0", "p1": "a0"}, {"s": "s0", "p1": "a0"}),
            "needs_equivalence_on_unchanged": lambda: condition_2("s", ("p1",), {"s": "s0", "p1": "a0"},
                                                                  {"s": "s0", "p1": "a0"},
                                                                  reading="needs_equivalence_on_unchanged")}),
    S5Case("the_unchanged_alternative_keeps_class_veto_and_endpoints",
           "C57 (d)'s alternative, as the batch offers it (computed under its proposal, not accepted): an unchanged "
           "revision needs the subject's own current, unvetoed MIGRATION equivalence relating its equal revisions; "
           "it changes only the exemption, so no equivalence, another class, other endpoints, a vetoed one, or one on "
           "a part only do not hold it (Codex's recheck of c49cbce5, R1)",
           (False, True, False, False, False, False),
           {"proposed": lambda: tuple(
               condition_2("s", ("p",), {"s": "r0", "p": "p0"}, {"s": "r0", "p": "p0"}, eq, vetoed=v,
                           carrier="AUTHOR", reading="needs_equivalence_on_unchanged")
               for eq, v in ((frozenset(), frozenset()),
                             ({("s", "r0", "r0", "MIGRATION")}, frozenset()),
                             ({("s", "r0", "r0", "CONSUMER:api")}, frozenset()),
                             ({("s", "old", "other", "MIGRATION")}, frozenset()),
                             ({("s", "r0", "r0", "MIGRATION")}, {("s", "r0", "r0")}),
                             ({("p", "p0", "p0", "MIGRATION")}, frozenset())))}),
    S5Case("only_a_migration_class_equivalence_states_it",
           "C57, decided by SD-232 (literal): the owner text names MIGRATION only; §4.4's covering rule is stated for entries, "
           "and Manual §19.3 lists all three classes for status while §19.5 does not. covering_classes is the "
           "alternative (a wording clarification)", False,
           {"settled": lambda: condition_2("s", (), {"s": "s0"}, {"s": "s1"}, {("s", "s0", "s1", "EDITORIAL")}),
            "covering_classes": lambda: condition_2("s", (), {"s": "s0"}, {"s": "s1"},
                                                    {("s", "s0", "s1", "EDITORIAL")}, reading="covering_classes")}),
    S5Case("a_consumer_class_or_vetoed_equivalence_does_not", "catalogue §4.4 (classes; a NOT_EQUIVALENT vetoes)",
           (False, False),
           {"settled": lambda: (condition_2("s", (), {"s": "s0"}, {"s": "s1"}, {("s", "s0", "s1", "CONSUMER:api")}),
                                condition_2("s", (), {"s": "s0"}, {"s": "s1"}, {("s", "s0", "s1", "MIGRATION")},
                                            vetoed={("s", "s0", "s1")}))}),
    S5Case("an_equivalence_states_its_recorded_direction",
           "C57, decided by SD-232: the equivalence states representation changed from the pre-cutover revision to the native "
           "one (catalogue §4.4: hops keep their recorded direction)", False,
           {"settled": lambda: condition_2("s", (), {"s": "s0"}, {"s": "s1"}, {("s", "s1", "s0", "MIGRATION")})}),
    S5Case("a_meaning_change_in_the_carrier_is_not_separately_governed",
           "C57, decided by SD-232: \"separately governed\" is a change other than the carrier, so an AUTHOR carrier changing "
           "s with no MIGRATION equivalence fails condition 2; authoring_route (the carrier's own governance) is the "
           "alternative, a Manual question if chosen", False,
           {"settled": lambda: condition_2("s", (), {"s": "s0"}, {"s": "s1"}, carrier="AUTHOR"),
            "authoring_route": lambda: condition_2("s", (), {"s": "s0"}, {"s": "s1"}, carrier="AUTHOR",
                                                   reading="authoring_route")}),
    S5Case("a_units_cutover_reads_the_moved_unit_only",
           "Manual §19.5 (A11) item 2: \"on the moved unit's content\"", (True, False, True),
           {"settled": lambda: (condition_2("u", (), {"u": "c0"}, {"u": "c0"}),
                                condition_2("u", (), {"u": "c0"}, {"u": "c1"}),
                                condition_2("u", (), {"u": "c0"}, {"u": "c1"}, {("u", "c0", "c1", "MIGRATION")}))}),
    # S-28 and SC-L9f-1: C58 ----------------------------------------------------------------------------------------
    S5Case("a_drifted_cause_integrates_unaccepted_on_the_built_rules",
           "SC-L9f-1, confirmed by the check's probe through the real Admission (probe_f_s28a.py): a passing REVIEW(X) "
           "recorded (o, NO_ACCEPTED_PUBLICATION), a publication moved the cause to UNPARSEABLE, and the integration "
           "was ACCEPT with no reason. Code: template 5 at the review's admission (legality.py:437-447); evaluated "
           "fixed at the merge head (conformance.py:839-849); review_codes re-reads no uncertainty "
           "(engine.py:2382-2407)", ("INTEGRATE", [("o", "UNPARSEABLE")]),
           {"settled": lambda: integration_outcome(PROBE),
            "review_guarantees": lambda: ("INTEGRATE", carried({"p": [PROBE]}, reading="review_guarantees"))},
           {"review_guarantees": "SC-C9-1's hypothesis; the check's probe"}),
    S5Case("option_a_refuses_the_drifted_integration_as_a_wait",
           "C58 option A, decided by SD-227: Manual §16.11 (g) \"No permissive effect of a result "
           "that states an uncertainty therefore exists before the uncertainty is accepted\"; the integration waits "
           "(non-merit, X pending), as A11's offer items are read again at integration (Manual §8.3 step 7)",
           ("PENDING", []), {"settled": lambda: integration_outcome(PROBE, "option_a")}),
    S5Case("option_a_integrates_once_a_review_records_the_current_cause",
           "C58 option A, decided by SD-227: REVALIDATE(review) is derived (SD-225's route; REVIEW(X) "
           "is answered once, Manual §10.3, I4), and its re-review recording (o, UNPARSEABLE) lets the same X "
           "integrate with nothing unaccepted",
           ("INTEGRATE", []), {"settled": lambda: integration_outcome({**PROBE, "rereview": True}, "option_a")}),
    S5Case("option_a_integrates_when_no_current_uncertainty_is_stated",
           "C58 option A, decided by SD-227: SD-225's predicate is true when the result states no current route-1 uncertainty "
           "(workflow.py review_records_uncertainty); a review that recorded (o, UNPARSEABLE) does not block it, as "
           "the probe's drift-to-ABSENT control integrated on both sources", ("INTEGRATE", []),
           {"settled": lambda: integration_outcome({"u_review": ("o", "UNPARSEABLE"), "review": "PASS",
                                                     "integrates": True, "u_int": None}, "option_a")}),
    S5Case("the_interim_holds_an_items_candidate_and_ends_a_principals",
           "C58 option A, decided by SD-227 (SD-225's built interim, the l9b repair's item 5): an item's X stays pending with "
           "REVALIDATE(review); a principal's CONTRACT candidate has no review revalidation (§10.3), so once every "
           "passing review is lost X ends \"4 review lost\" and CONTRACT is ready; with no current uncertainty both "
           "integrate. States only: no derivation or issuability is proved",
           (("PENDING", "REVALIDATE(review)"), ("ENDED: 4 review lost", "CONTRACT ready"), ("INTEGRATE", None),
            ("INTEGRATE", None)),
           {"settled": lambda: (interim_lifecycle(PROBE, "item"), interim_lifecycle(PROBE, "CONTRACT"),
                                 interim_lifecycle({**PROBE, "u_int": None}, "item"),
                                 interim_lifecycle({**PROBE, "u_int": None}, "CONTRACT"))}),
    S5Case("the_interim_reads_qualification_not_the_attempt",
           "C58 option A, decided by SD-227 (SD-225's predicate is read in the state, before any attempt): with no integration "
           "attempted, a review recording the current uncertainty, or no current uncertainty, leaves X pending with no "
           "route on both holders; the drifted case takes its branch before any attempt, as the real owners derive it "
           "(Codex's recheck of c49cbce5, R2, which reproduced the principal's end before an attempt)",
           (("PENDING", None), ("PENDING", None), ("PENDING", None), ("PENDING", None),
            ("PENDING", "REVALIDATE(review)"), ("ENDED: 4 review lost", "CONTRACT ready")),
           {"settled": lambda: tuple(
               interim_lifecycle({**PROBE, "integrates": False, **over}, holder)
               for over, holder in (({"u_int": ("o", "NO_ACCEPTED_PUBLICATION")}, "item"),
                                    ({"u_int": ("o", "NO_ACCEPTED_PUBLICATION")}, "CONTRACT"),
                                    ({"u_int": None}, "item"), ({"u_int": None}, "CONTRACT"),
                                    ({}, "item"), ({}, "CONTRACT")))}),
    S5Case("the_interim_needs_a_passing_review",
           "C58 option A, decided by SD-227 (the interim's domain): with no passing review neither branch applies, since "
           "REVALIDATE(review) needs a stale passing review and items.py ends X only when there are reviews and all "
           "are lost; X stays pending", (("PENDING", None), ("PENDING", None)),
           {"settled": lambda: (interim_lifecycle({**PROBE, "review": "NO_PASS"}, "item"),
                                 interim_lifecycle({**PROBE, "review": "NO_PASS"}, "CONTRACT"))}),
    S5Case("two_drifted_parts_leave_two_uncertainties_on_the_built_rules",
           "the same code path in a partitioned item: one unaccepted uncertainty per part at the item-level review "
           "(unreachable at runtime today, since item-level reviews are gated, C9-G1)", [("o1", "B"), ("o2", "B")],
           {"settled": lambda: carried({"p1": [drifted("o1")], "p2": [drifted("o2")]}),
            "review_guarantees": lambda: carried({"p1": [drifted("o1")], "p2": [drifted("o2")]},
                                                 reading="review_guarantees")},
           {"review_guarantees": "SC-C9-1's hypothesis; the check's probe"}),
    S5Case("at_most_one_fails_on_the_built_rules",
           "every history of up to two parts, one enactment each (causes None, A, B at review and integration; every "
           "outcome; with and without a re-review): the built rules reach two", False,
           {"settled": lambda: at_most_one_on_every_history("built")}),
    S5Case("option_a_leaves_nothing_carried",
           "C58 option A, decided by SD-227: on the same enumeration, and on one part, nothing is carried. A tautology of the "
           "decided rule (integration and carry read the same records), not independent evidence", (True, True),
           {"settled": lambda: (at_most_one_on_every_history("option_a"),
                                 carried_is_empty_on_every_history("option_a"))}),
    S5Case("an_unintegrated_iteration_is_not_judged_work",
           "Manual §16.11 (g)(1): the review carries the uncertainty \"where an independent review judges the result's "
           "work\"; the item-level target is the parts' latest integrations (catalogue §3.4 type 3; "
           "items.py:1020-1035). The brief lists every enactment (briefing.py:456-459)", [],
           {"settled": lambda: carried(ITER2),
            "as_built": lambda: carried(ITER2, reading="as_built")},
           {"as_built": "Manual §16.11 (g)(1); catalogue §3.4's type-3 target"}),
    S5Case("only_each_parts_latest_integration_is_judged",
           "the item-level target names each part's latest integration (catalogue §3.4 type 3; items.py:1020-1035): "
           "an earlier integration of the same part is not the work the review judges", [],
           {"settled": lambda: carried({"p1": [drifted("o1"), {"u_review": ("o1", "B"), "review": "PASS",
                                                               "integrates": True, "u_int": ("o1", "B")}]})}),
    S5Case("a_re_attested_enactment_is_read_on_its_current_result",
           "R46 and template 5 read X's current result; the brief reads the enactment's first (briefing.py:458). "
           "Re-attestation itself is S-17's, proposed and not checked", [],
           {"settled": lambda: carried(REATT), "first_result": lambda: carried(REATT, reading="first_result")},
           {"first_result": "plan R46; legality.py memory_refusals (current_result)"}),
]
