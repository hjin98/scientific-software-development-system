"""Manual amendment A11 (proposed, revision 1) cases: offers, reconstruction status and units crossing modes, the
declared repository identity, and the project-memory foreign predicate.

Expectations are written from the proposal's Manual text (MANUAL-AMENDMENT-A11-PROPOSAL-SSDS-8.0-INTAKE-MIGRATION-
EXTERNAL.md §4, cited "A11 §x"), the accepted Manual, SD-111, SD-114 to SD-117, SD-124, SD-126, SD-128, SD-130 and
the real ``ssdp-shadow-3`` genesis and PEM root values, never from running the rules. ``refutes`` names the reading
each case was raised against: a design the round record's checks (batches 2-4, B1-B6; S-10 B1), revision 0's check
(B1-B4) or this proposal rejected. Not run by run_models.py while A11 is a proposal.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from a11_model import (admit_consultation, admit_identity, blobs_given, classification_target, condition_1, consult,
                       declared, foreign, integration, intake_step, offer_disposition, record_offer, reconsult_owed,
                       shared_offers, status, unit_move)

# ---------------------------------------------------------------- point 1 fixtures
HEADS = [(3, "c3"), (5, "c5"), (8, "c8")]
OFFERS = {"o1": {"a.py": "A2", "b.py": "B2"}}


def D(outcome, human=True, attested=True, superseded=False):  # noqa: N802
    return {"outcome": outcome, "human": human, "attested": attested, "superseded": superseded}


def _int(dispositions, change=None, named=frozenset({"o1"}), readings=("settled",)):
    ch = {"a.py": "A2", "c.py": "C1"} if change is None else change
    return {r: (lambda r=r: integration(ch, OFFERS, {"o1": dispositions}, named, r)) for r in readings}


# revision 0's latches (revision 0 check, B1): fixtures for the content reading
INIT = "e69de29b"                                         # an empty __init__.py blob
LATCH_OFFERS = {"o1": {"pkg/__init__.py": INIT, "x.py": "X1", "y.py": "Y1"},        # rejected, or split
                "p1": {"x.py": "X1"},                                                  # o1's part, re-offered
                "o2": {"x.py": "X1", "y.py": "Y2"},                                    # o1 fixed and resubmitted
                "w": {"scratch.py": "S1"}}                                             # a Dispatcher snapshot of T

# ---------------------------------------------------------------- point 2 fixtures
Q = frozenset({"h1", "h2", "bot"})            # policy-qualified actor ids; "bot" is an agent's id


def R(actor, st, rev="r1", pos=1, human=True, scope="k1", superseded=False, subject="s"):  # noqa: N802
    return {"actor": actor, "human": human, "triple": (subject, scope, rev), "status": st, "superseded": superseded,
            "position": pos}


ALL_CUTOVER = dict(source_status_ok=True, equivalence=True, acceptance_of_T_new=True, quiescence=True, gate=True)
TX = lambda a, b: {"from": a, "to": b, "frame": "X"}  # noqa: E731
L = "LEGACY(7.2.1)"

# ---------------------------------------------------------------- point 3 and 4 fixtures (real values where named)
PROTOCOL = "hjin98/scientific-software-development-protocol"   # ssdp-shadow-3 genesis `project`; old PEM `repository`
SYSTEM = "hjin98/scientific-software-development-system"       # this repository (git remote origin)
SYSTEM_URL = "https://github.com/hjin98/scientific-software-development-system"
GENESIS = {"project": PROTOCOL}                                 # declares no repositories (real ssdp-shadow-3)
OLD_ROOT = {"project_id": "hjin98-scientific-software-development-protocol", "repository": PROTOCOL}
NEW_ROOT = {"project_id": "hjin98-scientific-software-development-system", "repository": SYSTEM}  # P1, assumed form
REAL = [(0, "GENESIS", {})]
DECLARED = REAL + [(7, "REPOSITORY_IDENTITY", {"repositories": [SYSTEM, SYSTEM_URL]})]
GIT_A = "https://example.org/producer.git"
GIT_B = "https://example.org/moved/producer.git"
FORKED = "https://example.org/fork.git"
PRODUCER = [(0, "GENESIS", {"repositories": [GIT_A]})]
MOVED = PRODUCER + [(4, "REPOSITORY_IDENTITY", {"repositories": [GIT_B]})]
MOVED_KEEP = PRODUCER + [(4, "REPOSITORY_IDENTITY", {"repositories": [GIT_A, GIT_B]})]
FORK_CHAIN = PRODUCER + [(6, "PROJECT_FORK", {"project": "fork", "repositories": [FORKED]})]
MOVED_FORK = MOVED + [(6, "PROJECT_FORK", {"project": "fork", "repositories": [FORKED]})]

CASES = [
    # point 1: recording an offer --------------------------------------------------------------------------------
    S5Case("human_offer_base_latest_admitted_ancestor",
           "A11 §18.1: a human's offer is compared with the latest admitted position it descends from",
           ("ADMIT", "c5"), {"settled": lambda: record_offer("HUMAN", HEADS, {"x", "c5", "c3"})}),
    S5Case("human_offer_unrelated_history_refused", "A11 §18.1: with no admitted ancestor, offered again rebased",
           ("REF_BASE", None), {"settled": lambda: record_offer("HUMAN", HEADS, {"z"})}),
    S5Case("dispatcher_offer_based_on_the_candidate",
           "A11 §18.1: agent work outside its result is compared with the result's candidate", ("ADMIT", "C"),
           {"settled": lambda: record_offer("DISPATCHER", HEADS, {"C", "c5"}, candidate="C", task_base="c5")}),
    S5Case("an_agent_cannot_offer", "A11 §18.1: an agent's work enters through its own result",
           ("AUTH_ROLE", None), {"settled": lambda: record_offer("AGENT", HEADS, {"c5"})}),
    S5Case("a_removal_gives_no_blob", "A11 §16.5: a change gives a path a blob from B to C; a removal gives none",
           {}, {"settled": lambda: blobs_given({"a.py": "A"}, {})}),
    # point 1: classification and dispositions ---------------------------------------------------------------------
    S5Case("offer_can_be_classified",
           "A11 §18.2: INTAKE_CLASSIFICATION gains the target {offer}; under SD-70's two targets the investigator "
           "step strands (round check B1)", "ADMIT",
           {"settled": lambda: classification_target({"offer": "o1"}, {"o1"}),
            "sd70": lambda: classification_target({"offer": "o1"}, {"o1"}, "sd70")},
           {"sd70": "round check batches 2-4, B1"}),
    S5Case("unknown_offer_cannot_be_classified", "no offer record, no intake object (revision 0 check, M22)",
           "REF_TARGET", {"settled": lambda: classification_target({"offer": "o9"}, {"o1"})}),
    S5Case("offer_intake_steps", "S-3's steps on an offer: investigate, dispose, then discharged",
           ("investigate", "dispose", None),
           {"settled": lambda: (intake_step(False, False), intake_step(True, False), intake_step(True, True))}),
    S5Case("offer_dispositions_that_apply", "A11 §18.3: five outcomes apply to an offer",
           {"ABSORB": "ADMIT", "RECONCILE": "ADMIT", "SPLIT": "ADMIT", "RETAIN_AS_EVIDENCE": "ADMIT",
            "REJECT": "ADMIT", "QUARANTINE": "REF_OUTCOME", "ARCHIVE": "REF_OUTCOME", "MARK_GENERATED": "REF_OUTCOME",
            "DISPOSABLE": "REF_OUTCOME"},
           {"settled": lambda: {o: offer_disposition(o) for o in ("ABSORB", "RECONCILE", "SPLIT",
                                                                  "RETAIN_AS_EVIDENCE", "REJECT", "QUARANTINE",
                                                                  "ARCHIVE", "MARK_GENERATED", "DISPOSABLE")}}),
    # point 1: the integration condition (A11 §8.3 step 7) ---------------------------------------------------------
    S5Case("named_offer_with_no_disposition_refused", "intake not discharged", "REF_INTAKE", _int([])),
    S5Case("naming_an_unknown_offer_refused", "the offers field names admitted offers only", "REF_TARGET",
           {"settled": lambda: integration({"a.py": "A2"}, OFFERS, {}, frozenset({"o9"}))}),
    S5Case("attested_human_absorb_lets_it_integrate", "an independent ABSORB stands", "ADMIT", _int([D("ABSORB")])),
    S5Case("reconcile_routes_rework_and_permits_nothing",
           "A11 §18.3: RECONCILE (\"needs rework\") is no integration permission; the rework is the carrier's own "
           "work, which does not name the offer (revision 0 check, note 1)", "REF_INTAKE",
           _int([D("RECONCILE")], readings=("settled", "reconcile_permits")),
           {"reconcile_permits": "revision 0 check, B1 note 1"}),
    S5Case("standing_reject_discharges_but_refuses",
           "A11 §8.3 step 7: a standing REJECT discharges intake and still refuses a carrier naming the offer "
           "(round check note on \"discharged\")", "REF_INTAKE",
           _int([D("REJECT")], readings=("settled", "discharged")),
           {"discharged": "round record S-4 notes (a standing REJECT also discharges)"}),
    S5Case("absorb_with_reject_refused", "a standing adverse disposition vetoes the ABSORB", "REF_INTAKE",
           _int([D("ABSORB"), D("REJECT")])),
    S5Case("absorb_with_split_refused", "SPLIT alone vetoes (revision 0 check, M4)", "REF_INTAKE",
           _int([D("ABSORB"), D("SPLIT")])),
    S5Case("absorb_with_retain_refused", "RETAIN_AS_EVIDENCE alone vetoes (revision 0 check, M5)", "REF_INTAKE",
           _int([D("ABSORB"), D("RETAIN_AS_EVIDENCE")])),
    S5Case("absorb_with_reconcile_refused", "RECONCILE is adverse and vetoes", "REF_INTAKE",
           _int([D("ABSORB"), D("RECONCILE")])),
    S5Case("unattested_human_absorb_permits_nothing", "SD-115: an unattested human's ABSORB stands for nothing",
           "REF_INTAKE", _int([D("ABSORB", attested=False)])),
    S5Case("agent_absorb_permits_nothing", "an agent is never independent of unknown authors", "REF_INTAKE",
           _int([D("ABSORB", human=False, attested=False)])),
    S5Case("superseded_absorb_permits_nothing", "a superseded disposition no longer stands", "REF_INTAKE",
           _int([D("ABSORB", superseded=True)])),
    S5Case("superseded_reject_vetoes_nothing", "a superseded REJECT no longer stands", "ADMIT",
           _int([D("ABSORB"), D("REJECT", superseded=True)])),
    S5Case("unnamed_copy_is_authored_work_and_signalled",
           "A11 §18.1, §16.5: content the result does not name is the carrier's own authored work; the review "
           "brief lists the offer whose blob it shares", ("ADMIT", {"o1"}),
           {"settled": lambda: (integration({"a.py": "A2"}, OFFERS, {"o1": [D("REJECT")]}, frozenset()),
                                shared_offers({"a.py": "A2"}, OFFERS))}),
    S5Case("signal_needs_the_same_blob", "A11 §16.5: the same path with another blob is no shared offered content",
           set(), {"settled": lambda: shared_offers({"a.py": "A3"}, OFFERS)}),
    # point 1: revision 0's content reading latches (revision 0 check, B1) -----------------------------------------
    S5Case("split_part_reoffered_integrates",
           "A11 §18.3: a part of a SPLIT offer is offered again and named by its carrier; the SPLIT does not defeat "
           "it", "ADMIT",
           {"settled": lambda: integration({"x.py": "X1"}, LATCH_OFFERS,
                                           {"o1": [D("SPLIT")], "p1": [D("ABSORB")]}, frozenset({"p1"})),
            "content": lambda: integration({"x.py": "X1"}, LATCH_OFFERS,
                                           {"o1": [D("SPLIT")], "p1": [D("ABSORB")]}, frozenset({"p1"}), "content")},
           {"content": "revision 0 check, B1 (a SPLIT defeats its own re-offered part)"}),
    S5Case("fixed_resubmission_after_reject_integrates",
           "a fixed resubmission is a new offer; the unchanged files of the rejected one do not refuse it", "ADMIT",
           {"settled": lambda: integration({"x.py": "X1", "y.py": "Y2"}, LATCH_OFFERS,
                                           {"o1": [D("REJECT")], "o2": [D("ABSORB")]}, frozenset({"o2"})),
            "content": lambda: integration({"x.py": "X1", "y.py": "Y2"}, LATCH_OFFERS,
                                           {"o1": [D("REJECT")], "o2": [D("ABSORB")]}, frozenset({"o2"}), "content")},
           {"content": "revision 0 check, B1 (fixed resubmission refused on unchanged files)"}),
    S5Case("common_blob_of_a_rejected_offer_obstructs_nothing",
           "an empty __init__.py in a rejected offer does not refuse a later, unrelated candidate", "ADMIT",
           {"settled": lambda: integration({"pkg/__init__.py": INIT, "z.py": "Z"}, LATCH_OFFERS,
                                           {"o1": [D("REJECT")]}),
            "content": lambda: integration({"pkg/__init__.py": INIT, "z.py": "Z"}, LATCH_OFFERS,
                                           {"o1": [D("REJECT")]}, reading="content")},
           {"content": "revision 0 check, B1 (common blobs latch)"}),
    S5Case("own_snapshot_does_not_bind_the_tasks_next_iteration",
           "A11 §18.1: a Dispatcher snapshot does not bind its own task's later iterations; carrying those bytes is "
           "that task's work", "ADMIT",
           {"settled": lambda: integration({"scratch.py": "S1"}, LATCH_OFFERS, {}),
            "content": lambda: integration({"scratch.py": "S1"}, LATCH_OFFERS, {}, reading="content")},
           {"content": "revision 0 check, B1 (the next iteration waits on a human)"}),
    # point 2: reconstruction status ------------------------------------------------------------------------------
    S5Case("no_status_record_is_opaque", "A11 §19.3: default OPAQUE", "OPAQUE",
           {"settled": lambda: status([], ("s", "k1", "r1"), qualified=Q)}),
    S5Case("investigator_record_counts_for_nothing",
           "A11 §19.3: an investigator's proposal is shown, never counted (round check B2)", "OPAQUE",
           {"settled": lambda: status([R("inv", "RECONSTRUCTED", human=False)], ("s", "k1", "r1"), qualified=Q),
            "any_record": lambda: status([R("inv", "RECONSTRUCTED", human=False)], ("s", "k1", "r1"),
                                         qualified=Q, reading="any_record")},
           {"any_record": "Manual §19.3 (proposals alone enact nothing)"}),
    S5Case("qualified_agent_counts_for_nothing",
           "A11 §19.3: only a human counts, even where policy qualifies an agent's id (revision 0 check, M8)",
           "OPAQUE", {"settled": lambda: status([R("bot", "RECONSTRUCTED", human=False)], ("s", "k1", "r1"),
                                                qualified=Q)}),
    S5Case("unqualified_human_counts_for_nothing", "a human policy neither qualifies nor designates", "OPAQUE",
           {"settled": lambda: status([R("h9", "RECONSTRUCTED")], ("s", "k1", "r1"), qualified=Q)}),
    S5Case("qualified_human_records_the_status", "A11 §19.3", "PARTIAL",
           {"settled": lambda: status([R("h1", "PARTIAL")], ("s", "k1", "r1"), qualified=Q)}),
    S5Case("status_is_the_minimum_over_qualified_humans",
           "A11 §19.3: a later, higher record by another human does not lift a standing lower one (as §5.5's gate "
           "term)", "PARTIAL",
           {"settled": lambda: status([R("h1", "PARTIAL", pos=1), R("h2", "RECONSTRUCTED", pos=2)],
                                      ("s", "k1", "r1"), qualified=Q),
            "latest": lambda: status([R("h1", "PARTIAL", pos=1), R("h2", "RECONSTRUCTED", pos=2)],
                                     ("s", "k1", "r1"), qualified=Q, reading="latest")},
           {"latest": "§5.10 (e): no qualified peer supersedes another actor's record"}),
    S5Case("own_supersession_raises_it", "the author supersedes its own lower record", "RECONSTRUCTED",
           {"settled": lambda: status([R("h1", "PARTIAL", superseded=True), R("h1", "RECONSTRUCTED", pos=2)],
                                      ("s", "k1", "r1"), qualified=Q)}),
    S5Case("representation_only_change_keeps_the_status",
           "A11 §19.3: a current MIGRATION-class equivalence carries it to the new revision (round check, batches "
           "1-4 N5: binding to the triple resets it)", "RECONSTRUCTED",
           {"settled": lambda: status([R("h1", "RECONSTRUCTED", rev="r1")], ("s", "k1", "r2"),
                                      {("s", "r1", "r2", "MIGRATION")}, Q),
            "triple_only": lambda: status([R("h1", "RECONSTRUCTED", rev="r1")], ("s", "k1", "r2"),
                                          {("s", "r1", "r2", "MIGRATION")}, Q, "triple_only")},
           {"triple_only": "round record S-5 notes and batches 1-4 N5 (reset after a MIGRATION-class change)"}),
    S5Case("editorial_equivalence_carries_it", "A11 §19.3 names EDITORIAL (revision 0 check, M9)", "RECONSTRUCTED",
           {"settled": lambda: status([R("h1", "RECONSTRUCTED")], ("s", "k1", "r2"),
                                      {("s", "r1", "r2", "EDITORIAL")}, Q)}),
    S5Case("equivalence_read_in_either_direction",
           "A11 §19.3: equivalences are read in either direction, as §5.10 (c) reads them (revision 0 check, "
           "note 5)", "RECONSTRUCTED",
           {"settled": lambda: status([R("h1", "RECONSTRUCTED", rev="r2")], ("s", "k1", "r1"),
                                      {("s", "r1", "r2", "REPRESENTATION")}, Q),
            "forward_only": lambda: status([R("h1", "RECONSTRUCTED", rev="r2")], ("s", "k1", "r1"),
                                           {("s", "r1", "r2", "REPRESENTATION")}, Q, "forward_only")},
           {"forward_only": "revision 0 check, note 5 (§5.10 (c))"}),
    S5Case("equivalence_on_another_subject_carries_nothing", "the path is on the subject's own revisions (M10)",
           "OPAQUE", {"settled": lambda: status([R("h1", "RECONSTRUCTED")], ("s", "k1", "r2"),
                                                {("other", "r1", "r2", "MIGRATION")}, Q)}),
    S5Case("other_change_resets_the_status", "a CONSUMER-class or no equivalence does not carry it",
           ("OPAQUE", "OPAQUE"),
           {"settled": lambda: (status([R("h1", "RECONSTRUCTED")], ("s", "k1", "r2"),
                                       {("s", "r1", "r2", "CONSUMER:api")}, Q),
                                status([R("h1", "RECONSTRUCTED")], ("s", "k1", "r2"), frozenset(), Q))}),
    S5Case("scope_change_resets_the_status", "A11 §19.3: an equivalence never relates different scopes (§19.4)",
           "OPAQUE",
           {"settled": lambda: status([R("h1", "RECONSTRUCTED", scope="k1")], ("s", "k2", "r1"), frozenset(), Q)}),
    S5Case("condition_1_reads_the_integrating_state",
           "A11 §19.5: a downgrade admitted after the carrier's base counts (round check B3)", False,
           {"settled": lambda: condition_1([R("h1", "RECONSTRUCTED", pos=1), R("h2", "PARTIAL", pos=9)],
                                           [R("h1", "RECONSTRUCTED", pos=1)], ("s", "k1", "r1"), "RECONSTRUCTED", Q),
            "at_base": lambda: condition_1([R("h1", "RECONSTRUCTED", pos=1), R("h2", "PARTIAL", pos=9)],
                                          [R("h1", "RECONSTRUCTED", pos=1)], ("s", "k1", "r1"), "RECONSTRUCTED", Q,
                                          "at_base")},
           {"at_base": "round check batches 2-4, B3"}),
    S5Case("condition_1_holds_exactly_at_the_minimum", "\"at the policy minimum\" includes equality (M12)",
           (True, True, False),
           {"settled": lambda: (condition_1([R("h1", "PARTIAL")], [], ("s", "k1", "r1"), "PARTIAL", Q),
                                condition_1([R("h1", "RECONSTRUCTED")], [], ("s", "k1", "r1"), "RECONSTRUCTED", Q),
                                condition_1([R("h1", "PARTIAL")], [], ("s", "k1", "r1"), "RECONSTRUCTED", Q))}),
    # point 2: units crossing modes -------------------------------------------------------------------------------
    S5Case("cross_mode_move_needs_the_units_record", "Manual §19.1: never silently", "STRUCT_MODE_MIXED",
           {"settled": lambda: unit_move(L, "UNGOVERNED", None)}),
    S5Case("record_must_name_the_two_modes", "a record naming other modes does not cover the move (M14)",
           "REF_TARGET", {"settled": lambda: unit_move(L, "UNGOVERNED", TX("UNGOVERNED", L), release=True)}),
    S5Case("every_unit_transition_declares_the_carriers_frame",
           "A11 §19.1, §7.5: every unit transition travels in frame id(X) and acts at integration (revision 0 "
           "check, B3)", ("ENACTMENT_FRAME", "ENACTMENT_FRAME"),
           {"settled": lambda: (unit_move("UNGOVERNED", L, {"from": "UNGOVERNED", "to": L, "frame": "ADMITTED"}),
                                unit_move("UNGOVERNED", "NATIVE", {"from": "UNGOVERNED", "to": "NATIVE",
                                                                   "frame": "ADMITTED"}, **ALL_CUTOVER)),
            "frame_native_only": lambda: (unit_move("UNGOVERNED", L, {"from": "UNGOVERNED", "to": L,
                                                                      "frame": "ADMITTED"},
                                                    "frame_native_only"), "ENACTMENT_FRAME")},
           {"frame_native_only": "revision 0 check, B3 (the model checked the frame only into NATIVE)"}),
    S5Case("move_out_of_legacy_needs_the_release",
           "A11 §19.1: a move out of LEGACY(p) changes the source's scope_id and keeps §19.6's release (round check "
           "B4)", ("ENACTMENT_RELEASE", "ADMIT"),
           {"settled": lambda: (unit_move(L, "UNGOVERNED", TX(L, "UNGOVERNED")),
                                unit_move(L, "UNGOVERNED", TX(L, "UNGOVERNED"), release=True)),
            "record_suffices": lambda: (unit_move(L, "UNGOVERNED", TX(L, "UNGOVERNED"), "record_suffices"),
                                        "ADMIT")},
           {"record_suffices": "round check batches 2-4, B4 (bypasses §19.4/§19.6's carve-out)"}),
    S5Case("move_from_legacy_into_native_needs_the_release", "release whatever mode it enters (M13)",
           "ENACTMENT_RELEASE", {"settled": lambda: unit_move(L, "NATIVE", TX(L, "NATIVE"), **ALL_CUTOVER)}),
    S5Case("move_into_legacy_from_ungoverned_needs_no_release", "no legacy process releases ungoverned content",
           "ADMIT", {"settled": lambda: unit_move("UNGOVERNED", L, TX("UNGOVERNED", L))}),
    S5Case("move_into_another_domain_needs_the_domain_release",
           "A11 §19.1: §8.3 step 4's release by the old domain's owner, fail-closed under SD-111 (note 3)",
           ("STRUCT_DOMAIN_RELEASE", "ADMIT"),
           {"settled": lambda: (unit_move("UNGOVERNED", L, TX("UNGOVERNED", L), domain_changes=True),
                                unit_move("UNGOVERNED", L, TX("UNGOVERNED", L), domain_changes=True,
                                          domain_release=True))}),
    S5Case("move_out_of_native_is_a_rollback_to_legacy_only",
           "A11 §19.1: §19.7 rolls back only to LEGACY(p); NATIVE to UNGOVERNED has no process to resume (note 2)",
           ("ENACTMENT_ROLLBACK", "ADMIT", "ENACTMENT_ROLLBACK"),
           {"settled": lambda: (unit_move("NATIVE", L, TX("NATIVE", L)),
                                unit_move("NATIVE", L, TX("NATIVE", L), rollback=True),
                                unit_move("NATIVE", "UNGOVERNED", TX("NATIVE", "UNGOVERNED"), rollback=True))}),
    S5Case("move_into_native_reads_the_receiving_subject_and_the_source",
           "A11 §19.5: a unit holds no status or acceptance, so conditions read the source's status and release and "
           "the receiving subject's new revision (round check B4)", "ADMIT",
           {"settled": lambda: unit_move(L, "NATIVE", TX(L, "NATIVE"), release=True, **ALL_CUTOVER),
            "read_for_part": lambda: unit_move(L, "NATIVE", TX(L, "NATIVE"), "read_for_part", release=True,
                                               **ALL_CUTOVER)},
           {"read_for_part": "round check batches 2-4, B4 (conditions 1-6 read for u never hold)"}),
    S5Case("unit_cutover_needs_each_condition",
           "A11 §19.5: dropping any of conditions 1, 2, 3, 5 or 6 refuses the unit's cutover (M15-M18)",
           {"source_status_ok": "ENACTMENT_CUTOVER", "equivalence": "ENACTMENT_CUTOVER",
            "acceptance_of_T_new": "ENACTMENT_CUTOVER", "quiescence": "ENACTMENT_CUTOVER", "gate": "ENACTMENT_CUTOVER"},
           {"settled": lambda: {k: unit_move("UNGOVERNED", "NATIVE", TX("UNGOVERNED", "NATIVE"),
                                             **dict(ALL_CUTOVER, **{k: False}))
                                for k in ("source_status_ok", "equivalence", "acceptance_of_T_new", "quiescence",
                                          "gate")}}),
    # point 3: the repository identity -----------------------------------------------------------------------------
    S5Case("identity_read_at_the_qualified_head",
           "A11 §19.9, §20.3: a repository move after genesis is seen (round check B6)",
           {"outcome": "NOT_ACCEPTED", "repository": GIT_A, "of": False, "reason": "REPOSITORY_NOT_DECLARED"},
           {"settled": lambda: consult(GIT_A, MOVED, 9, "ACCEPTED"),
            "genesis_only": lambda: consult(GIT_A, MOVED, 9, "ACCEPTED", "genesis_only")},
           {"genesis_only": "round check batches 2-4, B6"}),
    S5Case("move_keeping_the_old_locator_still_links", "the list may keep every spelling it answers to",
           {"outcome": "ACCEPTED", "repository": GIT_A, "of": True},
           {"settled": lambda: consult(GIT_A, MOVED_KEEP, 9, "ACCEPTED")}),
    S5Case("not_accepted_with_a_declared_repository_names_no_triple", "of only when a triple is accepted (M19)",
           {"outcome": "NOT_ACCEPTED", "repository": GIT_A, "of": False},
           {"settled": lambda: consult(GIT_A, PRODUCER, 9, "NOT_ACCEPTED")}),
    S5Case("shared_genesis_fork_does_not_link_the_producers_pin",
           "A11 §19.9: a PROJECT_FORK states its own list, so a fork never answers for the producer's repository "
           "(round check: case to add)", ("NOT_ACCEPTED", "ACCEPTED"),
           {"settled": lambda: (consult(GIT_A, FORK_CHAIN, 9, "ACCEPTED")["outcome"],
                                consult(GIT_A, PRODUCER, 9, "ACCEPTED")["outcome"])}),
    S5Case("fork_must_not_inherit_an_identity",
           "A11 §19.9: a PROJECT_FORK naming no list, or sharing one with a list before it, is refused",
           ("SCHEMA_RECORD", "REF_TARGET", "ADMIT"),
           {"settled": lambda: (admit_identity(PRODUCER, 6, "PROJECT_FORK", None),
                                admit_identity(PRODUCER, 6, "PROJECT_FORK", [GIT_A, FORKED]),
                                admit_identity(PRODUCER, 6, "PROJECT_FORK", [FORKED])),
            "inherit": lambda: ("SCHEMA_RECORD", admit_identity(PRODUCER, 6, "PROJECT_FORK", [GIT_A, FORKED],
                                                                "inherit"), "ADMIT")},
           {"inherit": "round check batches 2-4, B6 (a PROJECT_FORK copy carries the producer's identity)"}),
    S5Case("fork_checked_against_every_list_before_it",
           "A11 §19.9: after a move, the fork may not take the moved locator either (revision 0 check, M23)",
           "REF_TARGET",
           {"settled": lambda: admit_identity(MOVED, 6, "PROJECT_FORK", [GIT_B]),
            "genesis_only": lambda: admit_identity(MOVED, 6, "PROJECT_FORK", [GIT_B], "genesis_only")},
           {"genesis_only": "revision 0 check, M23"}),
    S5Case("later_identity_record_on_a_fork_cannot_readd_the_producers",
           "A11 §19.9: every REPOSITORY_IDENTITY after a PROJECT_FORK shares no identity with any list before the "
           "fork (revision 0 check, B2)", ("REF_TARGET", "REF_TARGET", "ADMIT"),
           {"settled": lambda: (admit_identity(MOVED_FORK, 8, "REPOSITORY_IDENTITY", [FORKED, GIT_A]),
                                admit_identity(MOVED_FORK, 8, "REPOSITORY_IDENTITY", [GIT_B]),
                                admit_identity(MOVED_FORK, 8, "REPOSITORY_IDENTITY", [FORKED, "https://x/f2.git"])),
            "fork_record_only": lambda: (admit_identity(MOVED_FORK, 8, "REPOSITORY_IDENTITY", [FORKED, GIT_A],
                                                        "fork_record_only"),
                                         admit_identity(MOVED_FORK, 8, "REPOSITORY_IDENTITY", [GIT_B],
                                                        "fork_record_only"), "ADMIT")},
           {"fork_record_only": "revision 0 check, B2 (mutant M23 of the fork guarantee)"}),
    S5Case("identity_record_without_a_fork_may_restore_a_locator", "outside a fork, a dropped locator may return",
           "ADMIT", {"settled": lambda: admit_identity(MOVED, 6, "REPOSITORY_IDENTITY", [GIT_A, GIT_B])}),
    S5Case("link_failure_recorded_so_reconsult_never_strands",
           "A11 §20.3: a failure is a NOT_ACCEPTED consultation; submitting nothing leaves RECONSULT owed forever "
           "(round check B5)", False,
           {"settled": lambda: reconsult_owed([consult(GIT_A, [(0, "GENESIS", {})], 9, "ACCEPTED")]),
            "submit_nothing": lambda: reconsult_owed([consult(GIT_A, [(0, "GENESIS", {})], 9, "ACCEPTED",
                                                              "submit_nothing")])},
           {"submit_nothing": "round check batches 2-4, B5"}),
    S5Case("non_subject_outcomes_need_no_link", "FORK, ROLLBACK, RETIRED, UNQUALIFIED read no subject",
           {"outcome": "UNQUALIFIED"}, {"settled": lambda: consult(GIT_A, [(0, "GENESIS", {})], 9, "UNQUALIFIED")}),
    S5Case("admission_checks_the_recorded_repository", "A11 §20.3: equal to the local pin's git",
           ("REF_TARGET", "ADMIT", "SCHEMA_RECORD"),
           {"settled": lambda: (admit_consultation(GIT_A, {"outcome": "ACCEPTED", "repository": FORKED}),
                                admit_consultation(GIT_A, consult(GIT_A, MOVED, 9, "ACCEPTED")),
                                admit_consultation(GIT_A, {"outcome": "FORK", "repository": GIT_A}))}),
    # point 4: the project-memory foreign predicate (real values) -------------------------------------------------
    S5Case("real_genesis_declares_nothing_so_every_root_is_foreign",
           "A11 §16.11 (a): ssdp-shadow-3 declares no repository, so both roots are foreign until a declaration",
           (True, True), {"settled": lambda: (foreign(OLD_ROOT, GENESIS, REAL, 9), foreign(NEW_ROOT, GENESIS, REAL, 9))}),
    S5Case("declaration_makes_the_new_memory_local_and_keeps_the_protocols_foreign",
           "A11 §16.11 (a), SD-130: declaring this repository makes the fresh memory local; the protocol "
           "project's root stays foreign", (False, True),
           {"settled": lambda: (foreign(NEW_ROOT, GENESIS, DECLARED, 9), foreign(OLD_ROOT, GENESIS, DECLARED, 9)),
            "genesis_project_vs_repository": lambda: (foreign(NEW_ROOT, GENESIS, DECLARED, 9,
                                                              "genesis_project_vs_repository"),
                                                      foreign(OLD_ROOT, GENESIS, DECLARED, 9,
                                                              "genesis_project_vs_repository")),
            "normalized_project": lambda: (foreign(NEW_ROOT, GENESIS, DECLARED, 9, "normalized_project"),
                                           foreign(OLD_ROOT, GENESIS, DECLARED, 9, "normalized_project"))},
           {"genesis_project_vs_repository": "SD-130 (the genesis label names the protocol project)",
            "normalized_project": "SD-130; S-10 §O-13 (a spelling rule cannot fix a semantic mismatch)"}),
    S5Case("project_id_equality_fails_on_format",
           "S-10 B1: a ledger declaring the protocol repository and its own memory: comparing genesis project "
           "(owner/repo) with project_id (a hyphenated token) makes the same project foreign by spelling", False,
           {"settled": lambda: foreign(OLD_ROOT, GENESIS, [(0, "GENESIS", {"repositories": [PROTOCOL]})], 0),
            "project_id_equality": lambda: foreign(OLD_ROOT, GENESIS, [(0, "GENESIS", {"repositories": [PROTOCOL]})],
                                                   0, "project_id_equality")},
           {"project_id_equality": "S-10 revision 0 check, B1"}),
    S5Case("comparison_is_exact_without_normalization",
           "A11 §19.9: a spelling or case the ledger does not list is foreign; the list carries every spelling (M21)",
           (True, True, False),
           {"settled": lambda: (foreign(NEW_ROOT, GENESIS,
                                        REAL + [(7, "REPOSITORY_IDENTITY", {"repositories": [SYSTEM_URL]})], 9),
                                foreign(NEW_ROOT, GENESIS,
                                        REAL + [(7, "REPOSITORY_IDENTITY", {"repositories": [SYSTEM.upper()]})], 9),
                                foreign(NEW_ROOT, GENESIS, DECLARED, 9))}),
    S5Case("foreign_read_at_the_evaluated_state",
           "A11 §16.11 (a): before the declaration's position the root is foreign (M20)", (True, False),
           {"settled": lambda: (foreign(NEW_ROOT, GENESIS, DECLARED, 6), foreign(NEW_ROOT, GENESIS, DECLARED, 7))}),
    S5Case("declared_list_in_force_at_the_state", "a declaration acts from its position",
           ((), (SYSTEM, SYSTEM_URL)), {"settled": lambda: (declared(DECLARED, 6), declared(DECLARED, 7))}),
]
