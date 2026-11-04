"""Manual amendment A11 (proposed) cases: offers, reconstruction status and parts crossing modes, the declared
repository identity, and the project-memory foreign predicate.

Expectations are written from the proposal's Manual text (MANUAL-AMENDMENT-A11-PROPOSAL-SSDS-8.0-INTAKE-MIGRATION-
EXTERNAL.md §4, cited "A11 §19.x"), the accepted Manual, SD-115 to SD-117, SD-124, SD-126, SD-128, SD-130 and the
real ``ssdp-shadow-3`` genesis and PEM root values, never from running the rules. ``refutes`` names the reading each
case was raised against: a design the round record's checks (batches 2-4, B1-B6; S-10 B1) or this proposal rejected.
Not run by run_models.py while A11 is a proposal.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from a11_model import (admit_consultation, admit_fork, carried_offers, classification_target, condition_1, consult,
                       declared, foreign, integration, intake_step, offer_disposition, offered_change, part_move,
                       reconsult_owed, record_offer, status)

# ---------------------------------------------------------------- point 1 fixtures
HEADS = [(3, "c3"), (5, "c5"), (8, "c8")]
OFFERS = {"o1": {"a.py": "A2", "b.py": "B2"}}


def D(outcome, human=True, attested=True, superseded=False):  # noqa: N802
    return {"outcome": outcome, "human": human, "attested": attested, "superseded": superseded}


def _int(dispositions, change=None, named=frozenset(), readings=("settled",)):
    ch = {"a.py": "A2", "c.py": "C1"} if change is None else change
    return {r: (lambda r=r: integration(ch, OFFERS, {"o1": dispositions}, named, r)) for r in readings}


# ---------------------------------------------------------------- point 2 fixtures
Q = frozenset({"h1", "h2"})


def R(actor, st, rev="r1", pos=1, human=True, scope="k1", superseded=False):  # noqa: N802
    return {"actor": actor, "human": human, "triple": ("s", scope, rev), "status": st, "superseded": superseded,
            "position": pos}


ALL_CUTOVER = dict(source_status_ok=True, equivalence=True, acceptance_of_T_new=True, quiescence=True, gate=True)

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

CASES = [
    # point 1: recording an offer --------------------------------------------------------------------------------
    S5Case("human_offer_base_latest_admitted_ancestor",
           "A11 §18.1: a human's offer is compared with the latest admitted position it descends from",
           ("ADMIT", "c5"), {"settled": lambda: record_offer("HUMAN", HEADS, {"x", "c5", "c3"})}),
    S5Case("human_offer_unrelated_history_refused", "A11 §18.1: with no admitted ancestor, offered again rebased",
           ("REF_BASE", None), {"settled": lambda: record_offer("HUMAN", HEADS, {"z"})}),
    S5Case("dispatcher_offer_based_on_the_candidate",
           "A11 §18.1: agent work outside its result is compared with the result's candidate, so the candidate's own "
           "change is not offered content", ("ADMIT", "C"),
           {"settled": lambda: record_offer("DISPATCHER", HEADS, {"C", "c5"}, candidate="C", task_base="c5")}),
    S5Case("an_agent_cannot_offer", "A11 §18.1: an agent's work enters through its own result",
           ("AUTH_ROLE", None), {"settled": lambda: record_offer("AGENT", HEADS, {"c5"})}),
    S5Case("own_candidate_not_carried_from_its_dispatcher_offer",
           "the candidate's own blobs are not in an offer based on it, so its integration is not conditioned",
           "ADMIT",
           {"settled": lambda: integration({"a.py": "A1"}, {"w": offered_change({"a.py": "A1"},
                                                                                {"a.py": "A1", "n.txt": "N"})},
                                           {}),
            "task_base": lambda: integration({"a.py": "A1"}, {"w": offered_change({"a.py": "A0"},
                                                                                  {"a.py": "A1", "n.txt": "N"})},
                                             {})},
           {"task_base": "A11 §18.1 (a Dispatcher offer based on the task's base would condition its own result)"}),
    S5Case("a_removal_is_not_carried", "an offered removal adds no content a candidate could carry", set(),
           {"settled": lambda: carried_offers({"a.py": None}, {"o": offered_change({"a.py": "A"}, {})})}),
    # point 1: classification and dispositions ---------------------------------------------------------------------
    S5Case("offer_can_be_classified",
           "A11 §18.2 and catalogue §3.4: INTAKE_CLASSIFICATION gains the target {offer}; under SD-70's two targets "
           "the investigator step strands (round check B1)", "ADMIT",
           {"settled": lambda: classification_target({"offer": "o1"}, {"o1"}),
            "sd70": lambda: classification_target({"offer": "o1"}, {"o1"}, "sd70")},
           {"sd70": "round check batches 2-4, B1"}),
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
    S5Case("carried_offer_with_no_disposition_refused", "intake not discharged", "REF_INTAKE", _int([])),
    S5Case("attested_human_absorb_lets_it_integrate", "an independent ABSORB stands", "ADMIT", _int([D("ABSORB")])),
    S5Case("reconcile_lets_reworked_content_integrate",
           "A11 §8.3 step 7: RECONCILE also lets a carrier integrate; requiring ABSORB leaves a RECONCILEd offer "
           "never integrable (S-4 note)", "ADMIT",
           _int([D("RECONCILE")], readings=("settled", "absorb_only")),
           {"absorb_only": "round record S-4 notes (a RECONCILEd offer can never integrate)"}),
    S5Case("standing_reject_discharges_but_refuses",
           "A11 §8.3 step 7: a standing REJECT discharges intake and still refuses carrying (round check note on "
           "\"discharged\")", "REF_INTAKE", _int([D("REJECT")], readings=("settled", "discharged")),
           {"discharged": "round record S-4 notes (a standing REJECT also discharges)"}),
    S5Case("absorb_and_reject_both_standing_refused", "a standing REJECT refuses whatever else stands",
           "REF_INTAKE", _int([D("ABSORB"), D("REJECT")])),
    S5Case("split_and_retain_do_not_carry", "SPLIT re-offers in parts; RETAIN_AS_EVIDENCE keeps it uncarried",
           ("REF_INTAKE", "REF_INTAKE"),
           {"settled": lambda: (integration({"a.py": "A2"}, OFFERS, {"o1": [D("SPLIT")]}),
                                integration({"a.py": "A2"}, OFFERS, {"o1": [D("RETAIN_AS_EVIDENCE")]}))}),
    S5Case("agent_reconcile_permits_nothing",
           "A11 §8.3 step 7: only an independent disposition permits carrying; an adverse one stands by existence "
           "(§5.10 (d)) but an agent's is not independent of unknown authors", "REF_INTAKE",
           _int([D("RECONCILE", human=False, attested=False)], readings=("settled", "standing")),
           {"standing": "§5.10 (d), (f); SD-115 (only a human is independent of unknown authors)"}),
    S5Case("unattested_human_absorb_permits_nothing", "SD-115: an unattested human's ABSORB stands for nothing",
           "REF_INTAKE", _int([D("ABSORB", attested=False)])),
    S5Case("superseded_absorb_permits_nothing", "a superseded disposition no longer stands", "REF_INTAKE",
           _int([D("ABSORB", superseded=True)])),
    S5Case("unnamed_byte_identical_copy_is_carrying",
           "A11 §18.1: carrying is detected from content, so not naming the offer gains nothing (the round's "
           "disclosed limit)", "REF_INTAKE", _int([D("REJECT")], named=frozenset(), readings=("settled", "named")),
           {"named": "round record S-4 disclosed limit; SD-134 brief (do not reward not naming)"}),
    S5Case("modified_copy_is_authored_work",
           "A11 §32.2: content changed before it is carried is the implementer's authored change (disclosed)",
           "ADMIT", _int([D("REJECT")], change={"a.py": "A2-edited"})),
    # point 2: reconstruction status ------------------------------------------------------------------------------
    S5Case("no_status_record_is_opaque", "A11 §19.3: default OPAQUE", "OPAQUE",
           {"settled": lambda: status([], ("s", "k1", "r1"), qualified=Q)}),
    S5Case("agent_record_counts_for_nothing",
           "A11 §19.3: an investigator's proposal is shown, never counted (round check B2: an agent owner cannot "
           "give the judgment)", "OPAQUE",
           {"settled": lambda: status([R("inv", "RECONSTRUCTED", human=False)], ("s", "k1", "r1"), qualified=Q),
            "any_record": lambda: status([R("inv", "RECONSTRUCTED", human=False)], ("s", "k1", "r1"),
                                         qualified=Q, reading="any_record")},
           {"any_record": "Manual §19.3 (proposals alone enact nothing)"}),
    S5Case("unqualified_human_counts_for_nothing", "a human policy does not qualify for the domain", "OPAQUE",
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
           "A11 §19.3: a current MIGRATION-class (or EDITORIAL, REPRESENTATION) equivalence carries it to the new "
           "revision (round check note: binding to the triple resets it)", "RECONSTRUCTED",
           {"settled": lambda: status([R("h1", "RECONSTRUCTED", rev="r1")], ("s", "k1", "r2"),
                                      {("s", "r1", "r2", "MIGRATION")}, Q),
            "triple_only": lambda: status([R("h1", "RECONSTRUCTED", rev="r1")], ("s", "k1", "r2"),
                                          {("s", "r1", "r2", "MIGRATION")}, Q, "triple_only")},
           {"triple_only": "round record S-5 notes (reset after a MIGRATION-class change)"}),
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
    # point 2: parts crossing modes -------------------------------------------------------------------------------
    S5Case("cross_mode_move_needs_the_parts_record", "Manual §19.1: never silently", "STRUCT_MODE_MIXED",
           {"settled": lambda: part_move("LEGACY(7.2.1)", "UNGOVERNED", None)}),
    S5Case("move_out_of_legacy_needs_the_release",
           "A11 §19.1: a move out of LEGACY(p) changes the source's scope_id and keeps §19.6's release (round check "
           "B4)", ("ENACTMENT_RELEASE", "ADMIT"),
           {"settled": lambda: (part_move("LEGACY(7.2.1)", "UNGOVERNED",
                                          {"from": "LEGACY(7.2.1)", "to": "UNGOVERNED", "frame": "ADMITTED"}),
                                part_move("LEGACY(7.2.1)", "UNGOVERNED",
                                          {"from": "LEGACY(7.2.1)", "to": "UNGOVERNED", "frame": "ADMITTED"},
                                          release=True)),
            "record_suffices": lambda: (part_move("LEGACY(7.2.1)", "UNGOVERNED",
                                                  {"from": "LEGACY(7.2.1)", "to": "UNGOVERNED", "frame": "ADMITTED"},
                                                  "record_suffices"),
                                        "ADMIT")},
           {"record_suffices": "round check batches 2-4, B4 (bypasses §19.4/§19.6's carve-out)"}),
    S5Case("move_into_legacy_from_ungoverned_needs_no_release", "no legacy process releases ungoverned content",
           "ADMIT", {"settled": lambda: part_move("UNGOVERNED", "LEGACY(7.2.1)",
                                                  {"from": "UNGOVERNED", "to": "LEGACY(7.2.1)", "frame": "ADMITTED"})}),
    S5Case("move_out_of_native_is_a_rollback", "A11 §19.1: §19.7's rollback rules (round check B4)",
           ("ENACTMENT_ROLLBACK", "ADMIT"),
           {"settled": lambda: (part_move("NATIVE", "UNGOVERNED",
                                          {"from": "NATIVE", "to": "UNGOVERNED", "frame": "ADMITTED"}),
                                part_move("NATIVE", "UNGOVERNED",
                                          {"from": "NATIVE", "to": "UNGOVERNED", "frame": "ADMITTED"},
                                          rollback=True))}),
    S5Case("move_into_native_reads_the_receiving_subject_and_the_source",
           "A11 §19.5: a part holds no status or acceptance, so conditions read the source's status and release and "
           "the receiving subject's new revision (round check B4)", "ADMIT",
           {"settled": lambda: part_move("LEGACY(7.2.1)", "NATIVE",
                                         {"from": "LEGACY(7.2.1)", "to": "NATIVE", "frame": "X"}, release=True,
                                         **ALL_CUTOVER),
            "read_for_part": lambda: part_move("LEGACY(7.2.1)", "NATIVE",
                                               {"from": "LEGACY(7.2.1)", "to": "NATIVE", "frame": "X"},
                                               "read_for_part", release=True, **ALL_CUTOVER)},
           {"read_for_part": "round check batches 2-4, B4 (conditions 1-6 read for u never hold)"}),
    S5Case("move_into_native_fails_without_the_receiving_acceptance", "condition 3 on T's new revision",
           "ENACTMENT_CUTOVER",
           {"settled": lambda: part_move("UNGOVERNED", "NATIVE", {"from": "UNGOVERNED", "to": "NATIVE", "frame": "X"},
                                         **dict(ALL_CUTOVER, acceptance_of_T_new=False))}),
    S5Case("part_cutover_record_declares_the_carriers_frame",
           "A11 §7.5: the part's transition travels in frame id(X) and acts at integration", "ENACTMENT_FRAME",
           {"settled": lambda: part_move("UNGOVERNED", "NATIVE",
                                         {"from": "UNGOVERNED", "to": "NATIVE", "frame": "ADMITTED"}, **ALL_CUTOVER)}),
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
    S5Case("shared_genesis_fork_does_not_link_the_producers_pin",
           "A11 §19.9: a PROJECT_FORK states its own list, so a fork never answers for the producer's repository "
           "(round check: case to add)", ("NOT_ACCEPTED", "ACCEPTED"),
           {"settled": lambda: (consult(GIT_A, FORK_CHAIN, 9, "ACCEPTED")["outcome"],
                                consult(GIT_A, PRODUCER, 9, "ACCEPTED")["outcome"])}),
    S5Case("fork_must_not_inherit_an_identity",
           "A11 §19.9: a PROJECT_FORK naming no list, or sharing one with the list before it, is refused",
           ("SCHEMA_RECORD", "REF_TARGET", "ADMIT"),
           {"settled": lambda: (admit_fork(PRODUCER, 6, None), admit_fork(PRODUCER, 6, [GIT_A, FORKED]),
                                admit_fork(PRODUCER, 6, [FORKED])),
            "inherit": lambda: (admit_fork(PRODUCER, 6, None, "inherit"),
                                admit_fork(PRODUCER, 6, [GIT_A, FORKED], "inherit"), "ADMIT")},
           {"inherit": "round check batches 2-4, B6 (a PROJECT_FORK copy carries the producer's identity)"}),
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
           "A11 §19.9: a spelling the ledger does not list is foreign; the list carries every spelling",
           (True, False),
           {"settled": lambda: (foreign(NEW_ROOT, GENESIS,
                                        REAL + [(7, "REPOSITORY_IDENTITY", {"repositories": [SYSTEM_URL]})], 9),
                                foreign(NEW_ROOT, GENESIS, DECLARED, 9))}),
    S5Case("declared_list_in_force_at_the_state", "a declaration acts from its position",
           ((), (SYSTEM, SYSTEM_URL)), {"settled": lambda: (declared(DECLARED, 6), declared(DECLARED, 7))}),
]
