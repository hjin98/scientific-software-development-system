"""Gate-lift plan Stage S round, batch 1 cases: intake (S-1, S-2, S-2b, S-3); batch 9 adds S-24 (SD-221).

Expectations are written from the accepted Manual §18.3-§18.5 and §5.10, the stakeholder's decisions SD-113,
SD-115, SD-116 and SD-117, and the Phase G readings GR14, GR17-GR19, GR24, GR26, never from running the rules.
`refutes` names the reading each case was raised against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from intake_gl import (_realign_case, classify_key, foreign_disposition, intake_object, intake_steps, realign, stands,
                       summary)


def _summ(o):
    return None if o is None else (o["kind"], o["key"], o["holder"], o["restore"])


def _rs(h, readings=("settled",)):
    return {r: (lambda r=r: _summ(realign(h, r))) for r in readings}


K0 = ("REALIGN", ("abs1", ("u", "scope")))


def _ans(id_, to, outcome, state=None, human=False):
    return {"id": id_, "to": to, "outcome": outcome, "state": state, "human": human}


def _route(o):
    if o is None:
        return None
    if o["kind"] == "WAIT":
        return ("WAIT", o["key"], o["on"])
    return ("ANSWERED", o["key"]) if o["answered"] else ("OWE", o["key"], o["holder"])


STATE = {"changes": {"a1": {"intake": True, "changed": {"src/x.py"}, "added": {"data/new.h5"},
                            "removed": {"old/y.py"}},
                     "a0": {"intake": False, "changed": set(), "added": set(), "removed": set()}}}


def _d(outcome="REJECT", target=None, paths=None, basis=None, supersedes=()):
    target = {"absorption": "a1"} if target is None else target
    return {"target": target, "outcome": outcome, "paths": paths,
            "basis": [{"absorption": "a1"}] if basis is None else basis, "supersedes": list(supersedes)}


def _fd(rec, readings=("settled",)):
    return {r: (lambda r=r: foreign_disposition(STATE, rec, r)) for r in readings}


OBJ = {"exists": True, "position": 10}


def _steps(obj, cls, dis, result=None, readings=("settled",)):
    return {r: (lambda r=r: summary(intake_steps(obj, cls, dis, result, r))) for r in readings}



def _entry(kind, fence=False, moves=True, accepted=False, effect=False, changed_or_added=(), removed=(), uncovered=()):
    return {"kind": kind, "fence": fence, "moves": moves, "accepted": accepted, "effect": effect,
            "changed_or_added": set(changed_or_added), "removed": set(removed), "uncovered": set(uncovered)}


def _io(entry, readings=("settled",)):
    return {r: (lambda r=r: intake_object(entry, r)) for r in readings}


CASES = [
    # S-1 -------------------------------------------------------------------------------------------------
    S5Case("realignment_owed_after_upheld_adoption",
           "after an enacted ABSORB Σ[k] = decl(T)[k] already holds, yet the upheld objection owes the restoration "
           "of v0 (SC-G1; SD-113), as a principal's COORDINATE decision (Manual §16.11 (e)'s pattern)",
           ("COORDINATE", ("REALIGN", ("abs1", ("u", "scope"))), "principal", "A"),
           _rs(_realign_case(), ("settled", "met_at_once")), {"met_at_once": "SC-G1"}),
    S5Case("restoring_admission_ends_it",
           "once an admission restores v0 the adoption no longer set Σ[k]: the decision is no longer owed", None,
           _rs(_realign_case(last_setter="restored"))),
    S5Case("restored_then_new_foreign_change_does_not_reopen",
           "a later foreign delta on k is its own intake object with its own INTAKE, never a reopened realignment "
           "(SD-36: no latching)", None, _rs(_realign_case(last_setter="restored"), ("settled", "restore_always")),
           {"restore_always": "SD-36; Manual §18.4"}),
    S5Case("veto_without_upholding_derives_no_realignment",
           "a standing adverse disposition only vetoes the ABSORB's support and derives the owner's "
           "adjudication; realignment follows only where the owner upholds it (Manual §18.4; GR26)",
           None, _rs(_realign_case(upheld=False), ("settled", "on_veto")), {"on_veto": "Manual §18.4"}),
    S5Case("authored_change_after_adoption_ends_realignment",
           "once an authored change has set Σ[k] the absorbed value is no longer in effect; restoring v0 would "
           "revert authored work", None, _rs(_realign_case(last_setter="authored"), ("settled", "restore_always")),
           {"restore_always": "Manual §18.4 (an ordinary change, not a revert of later authored work)"}),
    S5Case("later_adoption_ends_realignment",
           "a later ABSORB of a new delta on k set Σ[k]; the old adoption is no longer what is in effect", None,
           _rs(_realign_case(last_setter="adopted_later"))),
    S5Case("realignment_answered_only_by_a_decision_naming_it",
           "the decision is owed unanswered when derived, and answered by the first admitted decision naming its "
           "key (Manual §15.5); a decision naming another delta's realignment, of another absorption or another key, "
           "does not answer it, so the first decision stays owed",
           (("OWE", K0, "principal"), ("WAIT", K0, "AMEND"), ("OWE", K0, "principal"), ("OWE", K0, "principal")),
           {r: (lambda r=r: (
               _route(realign(_realign_case(), r)),
               _route(realign(_realign_case(answers=[_ans("d1", K0, "AMEND", "pending")]), r)),
               _route(realign(_realign_case(answers=[_ans("d1", ("REALIGN", ("abs2", ("u", "scope"))), "AMEND", "pending")]),
                              r)),
               _route(realign(_realign_case(answers=[_ans("d1", ("REALIGN", ("abs1", ("u", "kind"))), "AMEND", "pending")]),
                              r))))
            for r in ("settled", "any_decision")},
           {"any_decision": "Manual §15.5 (\"answered by the first admitted decision naming it\"); P2 attempt 1 "
                            "mutant M01"}),
    S5Case("realignment_route_waits_on_its_answer",
           "an answer is followed by its own work, and the route waits on it, visibly, without a new decision: an "
           "AMEND while its plan change is pending and while the restoring item is open, a CHALLENGE while its "
           "adjudication is pending (SD-113: the discharge needs an integration; the register's post-answer rule)",
           (("WAIT", K0, "AMEND"), ("WAIT", K0, "ITEM"), ("WAIT", K0, "CHALLENGE")),
           {r: (lambda r=r: (
               _route(realign(_realign_case(answers=[_ans("d1", K0, "AMEND", "pending")]), r)),
               _route(realign(_realign_case(answers=[_ans("d1", K0, "AMEND", "open")]), r)),
               _route(realign(_realign_case(answers=[_ans("d1", K0, "CHALLENGE", "pending")]), r))))
            for r in ("settled", "redispatch")},
           {"redispatch": "P2 attempt 2 GB1 (\"do not blindly redispatch an answered decision\")"}),
    S5Case("realignment_continues_after_a_dismissed_challenge",
           "a dismissed CHALLENGE leaves the upholding standing and the adoption in effect: the restoration is "
           "still owed, so the chain's next decision, keyed on the answer it follows, is owed (SD-113; P2 attempt 2 "
           "GB1); an upheld CHALLENGE relieves the upholding and ends the duty",
           (("OWE", K0 + ("d1",), "principal"), None),
           {r: (lambda r=r: (
               _route(realign(_realign_case(answers=[_ans("d1", K0, "CHALLENGE", "dismissed")]), r)),
               _route(realign(_realign_case(upheld=False, answers=[_ans("d1", K0, "CHALLENGE", "upheld")]), r))))
            for r in ("settled", "answered_once")},
           {"answered_once": "P2 attempt 2 GB1: revision 3 ended routing at the first answer"}),
    S5Case("realignment_continues_after_its_item_closes_unrestored",
           "an AMEND whose restoring item closes without integrating the restoration (withdrawn by a later "
           "amendment, its obligation ended otherwise) leaves the duty: the chain's next decision is owed; a second "
           "unsuccessful answer derives the third, keyed on the second",
           (("OWE", K0 + ("d1",), "principal"), ("OWE", K0 + ("d2",), "principal")),
           {r: (lambda r=r: (
               _route(realign(_realign_case(answers=[_ans("d1", K0, "AMEND", "closed")]), r)),
               _route(realign(_realign_case(answers=[_ans("d1", K0, "AMEND", "closed"),
                                                     _ans("d2", K0 + ("d1",), "CHALLENGE", "dismissed")]), r))))
            for r in ("settled", "answered_once")},
           {"answered_once": "P2 attempt 2 GB1"}),
    S5Case("escalated_realignment_goes_to_a_human",
           "an ESCALATE answers the decision and puts the chain's next one to an authenticated human, so the duty "
           "never strands on an escalation (Manual §15.5's ESCALATE: human attention)",
           ("OWE", K0 + ("d1",), "human"),
           {r: (lambda r=r: _route(realign(_realign_case(answers=[_ans("d1", K0, "ESCALATE")]), r)))
            for r in ("settled", "escalate_ends")},
           {"escalate_ends": "P2 attempt 2 GB1 (an explicit waiting or escalation route)"}),
    S5Case("realignment_held_for_a_human_stays_held",
           "after an ESCALATE every later decision of the chain stays held for an authenticated human, as the "
           "register holds a chain's decisions after its recurrence hold; an agent's answer to a held decision "
           "answers nothing (P2 attempt 2 check, mutant R5)",
           (("OWE", K0 + ("d2",), "human"), ("OWE", K0 + ("d1",), "human")),
           {r: (lambda r=r: (
               _route(realign(_realign_case(answers=[_ans("d1", K0, "ESCALATE"),
                                                     _ans("d2", K0 + ("d1",), "CHALLENGE", "dismissed", human=True)]),
                              r)),
               _route(realign(_realign_case(answers=[_ans("d1", K0, "ESCALATE"),
                                                     _ans("d2", K0 + ("d1",), "AMEND", "pending")]), r))))
            for r in ("settled", "hold_once", "any_answerer")},
           {"hold_once": "the register's held-decision rule (\"each further decision of the same chain is held\")",
            "any_answerer": "the register's held-decision rule (\"only an authenticated human's answer counts\")"}),
    S5Case("realignment_first_answer_naming_the_key_counts",
           "a second decision naming an already answered key answers nothing, neither that key again nor the "
           "chain's next one (Manual §15.5: \"answered by the first admitted decision naming it\"; mutants R6, R7)",
           ("OWE", K0 + ("d1",), "principal"),
           {"settled": lambda: _route(realign(_realign_case(answers=[
               _ans("d1", K0, "CHALLENGE", "dismissed"), _ans("d2", K0, "AMEND", "pending")])))}),
    S5Case("amend_without_a_restoring_item_owes_the_next_decision",
           "an AMEND whose integrated plan change adds no restoring item leaves the duty with no work: the chain's "
           "next decision is owed", ("OWE", K0 + ("d1",), "principal"),
           {r: (lambda r=r: _route(realign(_realign_case(answers=[_ans("d1", K0, "AMEND", "no_item")]), r)))
            for r in ("settled", "answered_once")},
           {"answered_once": "P2 attempt 2 GB1"}),
    S5Case("restoration_ends_the_chain",
           "the restoring admission ends the duty, whatever answers the chain holds; so does a later authored "
           "change", (None, None),
           {"settled": lambda: (
               _route(realign(_realign_case(last_setter="restored", answers=[_ans("d1", K0, "AMEND", "open")]))),
               _route(realign(_realign_case(last_setter="authored",
                                            answers=[_ans("d1", K0, "CHALLENGE", "dismissed")]))))}),
    S5Case("no_realignment_without_enactment",
           "an upheld objection to an ABSORB that never enacted owes no realignment", None,
           _rs(_realign_case(enacted=False))),
    # S-2 -------------------------------------------------------------------------------------------------
    S5Case("foreign_change_disposition_admitted", "a REJECT naming the foreign change's absorption", "ADMIT",
           _fd(_d())),
    S5Case("absorption_without_intake_refused",
           "an absorption that moved nothing or derived no INTAKE is no intake object (catalogue §18.4)",
           "REF_TARGET", _fd(_d(target={"absorption": "a0"}, basis=[{"absorption": "a0"}]))),
    S5Case("delta_target_is_not_the_absorption_target",
           "a target with a key is a delta, not the foreign change", "REF_TARGET",
           _fd(_d(target={"absorption": "a1", "key": ["u", "scope"]}))),
    S5Case("basis_minimum_is_the_target", "SD-115: its minimum basis is the target itself", "BASIS_MINIMUM",
           _fd(_d(basis=[]))),
    S5Case("quarantine_names_changed_or_added_paths",
           "catalogue §18.4: for a foreign change, the paths it changed or added", "ADMIT",
           _fd(_d("QUARANTINE", paths=["src/x.py", "data/new.h5"]))),
    S5Case("quarantine_of_a_removed_path_refused",
           "a removed path has no bytes for the disposition to isolate", "REF_PATHS",
           _fd(_d("QUARANTINE", paths=["old/y.py"]), ("settled", "removed_paths_too")),
           {"removed_paths_too": "catalogue §18.4"}),
    S5Case("empty_quarantine_paths_refused", "a QUARANTINE names observed paths (catalogue §18.4)", "REF_PATHS",
           _fd(_d("QUARANTINE", paths=[]))),
    S5Case("basis_on_another_target_is_not_the_minimum", "the identity entry must be on this target",
           "BASIS_MINIMUM", _fd(_d(basis=[{"absorption": "a0"}]))),
    S5Case("supersession_across_target_types_refused",
           "a delta disposition of the same absorption is another target", "REF_SUPERSEDES",
           _fd(_d("ABSORB", supersedes=[_d(target={"absorption": "a1", "key": ["u", "scope"]})]))),
    S5Case("paths_only_on_quarantine", "GR24: paths on any other outcome have no meaning", "REF_PATHS",
           _fd(_d("REJECT", paths=["src/x.py"]))),
    S5Case("supersession_names_the_same_target",
           "SD-115: a superseding disposition names the same target", "REF_SUPERSEDES",
           _fd(_d("ABSORB", supersedes=[_d(target={"absorption": "a0"})]), ("settled", "any_target_supersedes")),
           {"any_target_supersedes": "SD-115"}),
    S5Case("only_a_human_absorb_stands",
           "SD-115, F-b: authors unknown, so only an attested human is independent; an agent's ABSORB is "
           "admitted but does not stand; an adverse disposition stands by existence",
           (False, True, True),
           {"settled": lambda: (stands({"outcome": "ABSORB", "actor_class": "AGENT"}),
                                stands({"outcome": "ABSORB", "actor_class": "HUMAN", "attested": True}),
                                stands({"outcome": "QUARANTINE", "actor_class": "AGENT"})),
            "agent_independent": lambda: (stands({"outcome": "ABSORB", "actor_class": "AGENT"}, "agent_independent"),
                                          stands({"outcome": "ABSORB", "actor_class": "HUMAN", "attested": True},
                                                 "agent_independent"),
                                          stands({"outcome": "QUARANTINE", "actor_class": "AGENT"},
                                                 "agent_independent"))},
           {"agent_independent": "SD-115"}),
    S5Case("unattested_human_absorb_does_not_stand", "independence needs the attested human (F-b)", False,
           {"settled": lambda: stands({"outcome": "ABSORB", "actor_class": "HUMAN", "attested": False})}),
    # S-2b ------------------------------------------------------------------------------------------------
    S5Case("echo_of_foreign_value_from_older_base_revalidates",
           "k in Δ_Σ(X) and merged to the observed foreign value: an echo, not authoring; adoption is only by "
           "ABSORB (§18.4, §18.5)", "STRUCT_REVALIDATE",
           {"settled": lambda: classify_key("A", "A", "B", "B"),
            "echo_is_authoring": lambda: classify_key("A", "A", "B", "B", "echo_is_authoring")},
           {"echo_is_authoring": "Manual §18.5 (no authority by presence)"}),
    S5Case("untouched_key_from_older_base_carries",
           "an older-base candidate that leaves k alone: the merge takes the observed value and k is not in "
           "Δ_Σ(X), so it carries the quarantine (Phase F 4c-ii)", "CARRIES",
           {"settled": lambda: classify_key("A", "A", "B", "A")}),
    S5Case("rebased_candidate_carries_the_quarantine",
           "rebased onto T_n the candidate leaves k unchanged, so it carries the quarantine", "CARRIES",
           {"settled": lambda: classify_key("A", "B", "B", "B")}),
    S5Case("candidate_realigns_the_key", "a merged value equal to Σ_n[k] realigns", "REALIGNS",
           {"settled": lambda: classify_key("A", "B", "B", "A")}),
    S5Case("third_value_on_current_base_revalidates",
           "any other value authored over a quarantined key routes to revalidation (Phase F 4c-ii)",
           "STRUCT_REVALIDATE", {"settled": lambda: classify_key("A", "B", "B", "C")}),
    S5Case("both_sides_changed_differently_is_a_conflict", "§7.2: no frame", "CONFLICT",
           {"settled": lambda: classify_key("A", "A", "B", "C")}),
    # S-3 -------------------------------------------------------------------------------------------------
    S5Case("investigator_step_alone_before_classification", "GR17: the investigator step is derived first",
           (("investigate", "investigator", False),), _steps(OBJ, [], [])),
    S5Case("classification_moves_intake_to_a_human",
           "SD-116: an admitted classification bearing on the object derives the human disposition step, ready "
           "at once, and completes the investigator step",
           (("dispose", "human", False), ("investigate", "investigator", True)),
           _steps(OBJ, [{"position": 12, "standing": True}], [])),
    S5Case("inconclusive_result_does_not_move_intake",
           "SD-116 names the classification as the trigger, not the investigator's TASK_RESULT (GR17's "
           "alternative)", (("investigate", "investigator", False),),
           _steps(OBJ, [], [], "INCONCLUSIVE", ("settled", "result_moves")), {"result_moves": "SD-116"}),
    S5Case("stale_classification_does_not_move_a_new_change",
           "a classification admitted before the object judged older bytes; it is shown (GR19) but moves "
           "nothing", (("investigate", "investigator", False),),
           _steps(OBJ, [{"position": 7, "standing": True}], [], None, ("settled", "any_position")),
           {"any_position": "GR19 (views only)"}),
    S5Case("superseded_classification_moves_nothing", "only a standing classification moves the object",
           (("investigate", "investigator", False),), _steps(OBJ, [{"position": 12, "standing": False}], [])),
    S5Case("standing_disposition_discharges_both",
           "SD-116: discharged when a disposition stands", (("dispose", "human", True), ("investigate", "investigator", True)),
           _steps(OBJ, [{"position": 12, "standing": True}], [{"stands": True}])),
    S5Case("disposition_without_classification_ends_investigation",
           "a human's standing disposition with no classification makes the investigation moot",
           (("investigate", "investigator", True),), _steps(OBJ, [], [{"stands": True}])),
    S5Case("non_standing_absorb_discharges_nothing",
           "an agent's ABSORB of a foreign change does not stand (S-2), so it discharges nothing",
           (("dispose", "human", False), ("investigate", "investigator", True)),
           _steps(OBJ, [{"position": 12, "standing": True}], [{"stands": False}])),
    S5Case("unanswerable_delta_waits_with_human_attention",
           "a delta whose run no absorption began can be neither classified nor disposed (F-e): the investigator "
           "step waits on a human rather than spending budget (Manual §10.3)",
           (("investigate", "investigator", False, "HUMAN_ATTENTION"),),
           _steps({"exists": True, "position": 10, "answerable": False}, [], [])),
    S5Case("ended_delta_derives_no_intake",
           "a delta that realignment or adoption ended is no longer an intake object", (),
           _steps({"exists": False, "position": 10}, [{"position": 12, "standing": True}], [])),
    # S-24 (batch 9; SD-221) -----------------------------------------------------------------------------
    S5Case("integration_adding_unowned_file_is_not_intake",
           "an accepted integration whose change adds a file ssds.unclassified owns is admitted work, not intake: "
           "intake is over content not produced by an admitted request (Manual §18.1), and an item writes unowned "
           "content through its write scope (§1.8)", None,
           _io(_entry("ADMISSION", accepted=True, effect=True, changed_or_added={"notes/a.txt", "src/x.py"},
                      uncovered={"notes/a.txt"}), ("settled", "admission_entry")),
           {"admission_entry": "Manual §18.1, §1.8 (SD-221)"}),
    S5Case("absorbed_unowned_file_is_a_flagged_foreign_change",
           "the same content arriving by an absorbed push is a foreign change, its uncovered path flagged "
           "(GR14, GR2): one INTAKE per change, not per path", ("change", ("notes/a.txt",)),
           _io(_entry("ABSORPTION", changed_or_added={"notes/a.txt", "src/x.py"}, uncovered={"notes/a.txt"}),
               ("settled", "admission_entry"))),
    S5Case("records_only_admission_is_not_intake",
           "an admission with no effect changes no path", None,
           _io(_entry("ADMISSION", accepted=True, effect=False), ("settled", "admission_entry"))),
    S5Case("fencing_absorption_is_not_intake",
           "a fence observes SSDS's own published head (catalogue §22.3), so it is no foreign change", None,
           _io(_entry("ABSORPTION", fence=True, changed_or_added={"notes/a.txt"}, uncovered={"notes/a.txt"}))),
]
