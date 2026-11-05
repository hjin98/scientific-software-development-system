"""Gate-lift plan Stage S round, S-10 cases: A10's catalogue §16.11 mechanism.

Expectations are written from the accepted Manual §13.4 and §16.11 (a)-(i), A10 §5 and §7 (its discriminators,
cited as "A10 §7 #n"), the PEM owners' schema-1 text, the stakeholder's decisions SD-65 and SD-130, the real
`ssdp-shadow-3` genesis (`orchestrator/scripts/shadow_genesis.py`), and the pending G2 register §10.2/§15.5 row, never
from running the rules. `refutes` names the reading each case was raised against.
"""

from __future__ import annotations

from cases_s5_1 import S5Case
from pem_gl import (READABLE, UNREADABLE, accepted_publication, admit, answer_of, binding_state, candidates,
                    closed_work_reopened, closeout_decision, closeout_owed, decision_holder, dependency_identity,
                    detected_revert, foreign, frame_entries, has_basis_identity, has_coverage, has_fresh, has_owed,
                    historical_item, memory_amendment_class, memory_duties, obligation_wait, occasions,
                    occasions_answered, reader_state, recurrence_occasion, reference_position, revert_recurrence,
                    template_recurrence, family_recurrence, discrepancy_recurrence,
                    review_pass_admissible, review_route, route_class, stale_decisions)

GEN = {"project": "hjin98/scientific-software-development-protocol"}  # ssdp-shadow-3's genesis (shadow_genesis.py)
URL = "https://github.com/hjin98/scientific-software-development-system"  # the git remote form (A11 §5)
PROTO = {"project_id": "hjin98-scientific-software-development-protocol",  # this repository's PEM today (A10 §8)
         "repository": "hjin98/scientific-software-development-protocol"}
FRESH = {"project_id": "hjin98-scientific-software-development-system",  # P1's fresh memory, as A11 §5 presumes
         "repository": "hjin98/scientific-software-development-system"}
DECL = (PROTO["repository"],)  # a declared list holding the root's repository (a fixture, not ssdp-shadow-3)
OK = {"present": True}
ACC = [{"kind": "LEGACY_ACCEPTANCE", "rev": "r1", "actor": "pem-gov", "position": 3},
       {"kind": "LEGACY_ACCEPTANCE", "rev": "r2", "actor": "pem-gov", "position": 9}]
UNR = (UNREADABLE, "UNPARSEABLE")


def _r(*readings):
    """reading -> thunk builder: _r('settled', 'x')(f, *args, **kw)."""
    def build(f, *a, **kw):
        return {r: (lambda r=r: f(*a, reading=r, **kw)) for r in readings}
    return build


def _tagged(i, tags, **kw):
    return {"id": i, "tags": tags, **kw}


def _hist(*contents, valid=True):
    return {p: (valid, False, c) for p, c in enumerate(contents)}


ROOT0 = {"memory_schema_version": 1, "coverage_state": "PARTIAL", "coverage_basis": "b", "accepted_base": "s1",
         "candidate_overlay": "NONE"}
E1 = {"id": "PC-001", "kind": "PRESERVATION_CAPABILITY", "assessments": ["AS01:ADMISSIBLE"], "tags": ["t"]}
E2 = {"id": "FF-001", "kind": "FAILURE_FAMILY", "assessments": ["AS01:ADMISSIBLE"], "tags": ["u"]}


def _deps(entries, root=ROOT0, routes=None, reading="settled"):
    return {e["id"]: dependency_identity(e, root, (routes or {}).get(e["id"], ()), reading) for e in entries}


def _fresh(basis_entries, now_entries, dispositioned, cands, reading="settled", root_now=ROOT0, routes_now=None,
           reader_now=READABLE):
    return has_fresh(dispositioned, cands, _deps(basis_entries, reading=reading),
                     _deps(now_entries, root_now, routes_now, reading), reader_now,
                     reading if reading in ("whole_file", "dispositioned_only") else "settled")


def _fresh_readings(*readings, **kw):
    return {r: (lambda r=r: _fresh(reading=r, **kw)) for r in readings}


E1_REASSESSED = {**E1, "assessments": ["AS01:ADMISSIBLE", "AS02:CHALLENGED"]}
E2_CHANGED = {**E2, "assessments": ["AS02:REJECTED_OR_INVALID"]}

UNAVAIL = {"obligation": "item:o7", "unavailable": True, "cites": None}
HD = [{"id": "hd1", "outcome": "ACCEPT", "obligation": "item:o7", "cause": "UNPARSEABLE"},
      {"id": "hd2", "outcome": "ACCEPT", "obligation": "item:o7", "cause": "NO_ACCEPTED_PUBLICATION"},
      {"id": "hd3", "outcome": "ACCEPT", "obligation": "item:o9", "cause": "UNPARSEABLE"}]

PUB_EARLY = {"kind": "LEGACY_ACCEPTANCE", "position": 8, "contains_from": 2, "records": {"E": "h"}}
PUB_REIMPORT = {"kind": "LEGACY_ACCEPTANCE", "position": 12, "contains_from": 2, "records": {"E": "h"}}
PUB_CHANGED = {"kind": "LEGACY_ACCEPTANCE", "position": 15, "contains_from": 14, "records": {"E": "h2"}}
ABA_AFTER_2 = {2: (True, False, "A"), 3: (True, False, "B"), 4: (True, False, "A"), 8: (True, False, "A")}

CASES = [
    # (a) publication, reader, foreign ---------------------------------------------------------------------
    S5Case("no_acceptance_no_publication",
           "never inferred from the observed tree; with no acceptance there is no accepted publication (§16.11 "
           "(a); SD-65: none in the shadow until a LEGACY_ACCEPTANCE is imported)", None,
           _r("settled", "observed_tree")(accepted_publication, [], "pem-gov", "LEGACY", observed_rev="r0"),
           {"observed_tree": "A10 §7 #15 (B1)"}),
    S5Case("only_the_designated_actor_publishes",
           "an acceptance counts only by the actor policy designates under PEM governance (§16.11 (a), §3.5)", None,
           _r("settled", "any_actor")(accepted_publication, [{**ACC[0], "actor": "agent-7"}], "pem-gov", "LEGACY"),
           {"any_actor": "§16.11 (a)"}),
    S5Case("latest_counting_acceptance_of_the_mode",
           "the latest standing acceptance in the tenure; a NATIVE subject counts only ACCEPTANCE", ("r2", None),
           {"settled": lambda: (accepted_publication(ACC, "pem-gov", "LEGACY"),
                                accepted_publication(ACC, "pem-gov", "NATIVE"))}),
    S5Case("reader_without_publication_unreadable",
           "observed PEM content is an overlay over nothing; the cause is no accepted publication (§16.11 (a))",
           (UNREADABLE, "NO_ACCEPTED_PUBLICATION"), _r("settled", "observed_tree")(reader_state, None, OK),
           {"observed_tree": "A10 §7 #15 (B1)"}),
    S5Case("reader_causes_in_pipeline_order",
           "the Manual's causes; each later stage needs the earlier one, so the first failure is the cause, and a "
           "missing partition is not read around (\"never a guess\")",
           ("ABSENT", "UNPARSEABLE", "UNSUPPORTED_SCHEMA", "PARTIAL_COMPOSITION", "UNPARSEABLE"),
           {"settled": lambda: tuple(reader_state(c)[1] for c in (
               {"present": False}, {"parses": False}, {"schema": 2}, {"partitions": "missing"},
               {"parses": False, "schema": 2}))}),
    S5Case("invalid_overlay_unreadable_where_observed",
           "an overlay composes only when it validates; partial or conflicting composition is an UNREADABLE cause, "
           "and the overlay is seen only where observed (§16.11 (a); PEM schema: conflicting composition is "
           "REVIEW_REQUIRED)", ((UNREADABLE, "CONFLICTING_COMPOSITION"), (READABLE, None)),
           {"settled": lambda: (reader_state(OK, {"composes": False}), reader_state(OK)),
            "base_only": lambda: (reader_state(OK, {"composes": False}, "base_only"), reader_state(OK))},
           {"base_only": "§16.11 (a) \"what it cannot read with certainty makes it UNREADABLE\""}),
    S5Case("undeclared_root_is_foreign",
           "a root whose repository the ledger does not declare is foreign (ssdp-shadow-3's genesis declares none), "
           "so every route is external and no owner-bound candidate or stale binding is derived (§16.11 (a) as "
           "amended by A11; the genesis project is a name, never compared)", ("EXTERNAL", True),
           {"settled": lambda: (route_class(PROTO["repository"], PROTO, (), True), foreign(PROTO, ())),
            "guess_repository": lambda: (route_class(PROTO["repository"], PROTO, (), True, "guess_repository", GEN),
                                         foreign(PROTO, (), "guess_repository", GEN)),
            "source_only": lambda: (route_class(PROTO["repository"], PROTO, (), True, "source_only"),
                                    foreign(PROTO, ()))},
           {"guess_repository": "A11 §4.7, §4.9 (§19.9: the genesis project identity is a name)",
            "source_only": "A10 §7 #8"}),
    S5Case("project_id_never_compared",
           "a root whose repository is declared is local although its project_id (a hyphenated token) differs from "
           "every declared identity and the genesis project (§16.11 (a) as amended by A11)", False,
           {"settled": lambda: foreign(FRESH, (FRESH["repository"],)),
            "project_id_equality": lambda: foreign(FRESH, (FRESH["repository"],), "project_id_equality", GEN)},
           {"project_id_equality": "A11 §4.9: the root's project_id is never compared"}),
    S5Case("route_classes", "under a declared list holding the root's repository: names this project and locates "
           "a unit; names it and locates none; names another", ("RESOLVED", "UNRESOLVED", "EXTERNAL"),
           {"settled": lambda: (route_class(PROTO["repository"], PROTO, DECL, True),
                                route_class(PROTO["repository"], PROTO, DECL, False),
                                route_class("other/repo", PROTO, DECL, True))}),
    S5Case("route_from_another_declared_spelling_names_this_project",
           "a route whose source is another declared spelling of the repository names this project (§16.11 (a) as "
           "amended by A11: the list holds every spelling); one the list lacks, even a case variant, is external",
           ("RESOLVED", "EXTERNAL"),
           {"settled": lambda: (route_class(URL, FRESH, (FRESH["repository"], URL), True),
                                route_class(FRESH["repository"].upper(), FRESH, (FRESH["repository"], URL), True)),
            "root_repository_only": lambda: (
                route_class(URL, FRESH, (FRESH["repository"], URL), True, "root_repository_only"),
                route_class(FRESH["repository"].upper(), FRESH, (FRESH["repository"], URL), True,
                            "root_repository_only"))},
           {"root_repository_only": "A11 §4.9: a route names this project when its source is a declared identity"}),
    S5Case("route_of_a_foreign_root_is_external_even_from_a_declared_source",
           "a foreign root's owner routes are external, even one whose source is a declared identity: the protocol "
           "project's root on a ledger declaring only the fresh repository (§16.11 (a): every entry foreign, its "
           "owner routes external)", "EXTERNAL",
           {"settled": lambda: route_class(FRESH["repository"], PROTO, (FRESH["repository"],), True),
            "source_declared_only": lambda: route_class(FRESH["repository"], PROTO, (FRESH["repository"],), True,
                                                        "source_declared_only")},
           {"source_declared_only": "§16.11 (a): a foreign root's owner routes external"}),
    S5Case("root_repository_compared_exactly",
           "the root's repository is compared exactly with the declared list, never normalized: a case variant, a "
           "hyphenated form, a substring of a declared locator, and a root whose project_id (not repository) equals a "
           "declared identity are all foreign (§16.11 (a) as amended by A11; §19.9 exact equality)",
           (True, True, True, True),
           {"settled": lambda: (
               foreign({"project_id": "x", "repository": FRESH["repository"].upper()}, (FRESH["repository"],)),
               foreign({"project_id": "x", "repository": FRESH["project_id"]}, (FRESH["repository"],)),
               foreign(FRESH, (URL,)),
               foreign({"project_id": FRESH["repository"], "repository": "other/repo"}, (FRESH["repository"],)))}),
    S5Case("declared_list_read_whole_and_exactly",
           "a root naming no repository is foreign; a root whose repository is the list's second spelling is local; "
           "with a local root, a hyphenated or truncated spelling of a declared identity names nothing (§16.11 (a) "
           "as amended by A11; §19.9 exact equality; G2 revision 6 Review note 1)",
           (True, False, "EXTERNAL", "EXTERNAL"),
           {"settled": lambda: (
               foreign({"project_id": "x"}, (FRESH["repository"],)),
               foreign({"project_id": "x", "repository": URL}, (FRESH["repository"], URL)),
               route_class(FRESH["project_id"], FRESH, (FRESH["repository"],), True),
               route_class(FRESH["repository"][:-3], FRESH, (FRESH["repository"],), True))}),
    S5Case("foreign_entry_only_by_tag",
           "foreign entries are never owner-bound or typed candidates; a tag match shows them as external evidence",
           {"bound": [], "owner_bound": [], "typed": [], "tag": ["PC-001"], "omitted": 0},
           {"settled": lambda: candidates(
               [{"id": "PC-001", "foreign": True, "binding": "AUTHORITY_BOUND", "owner_unit": "u",
                 "typed_units": ["w"], "tags": ["frozen profile"]}],
               governing=["u"], scope_units=["w"], terms=["frozen profile"])}),
    # (b) occasions and the revert predicate ----------------------------------------------------------------
    S5Case("one_answer_per_occasion_row",
           "a MIGRATE item, optimization, a mature-tagged write scope and a recurrence decision each need one "
           "answer; optimization and a mature tag are one row, one occasion (A10 §7 #1, §5 item 4)",
           {"migration": "ASSESSMENT", "mature_change": "ASSESSMENT", "recurrence": "ASSESSMENT"},
           _r("settled", "per_source")(occasions, item_kind="MIGRATE", intent=["optimization"], scope=["m"],
                                       mature=["m"], recurrence=True),
           {"per_source": "§16.11 (c) \"one answer per fired assessment occasion\""}),
    S5Case("no_occasion_no_owner_text", "an item with no occasion owes nothing and gets no PEM text (A10 §7 #1)",
           ({}, {"owner_text": False, "slots_owed": False, "facts": True}),
           {"settled": lambda: (occasions(), memory_duties(True, occasions()))}),
    S5Case("no_pem_root_duties_stay_e3",
           "with no PEM root named (a ruleset fact, fixed at adoption), no fact is derived and duties stay at the "
           "injected owner text (§16.11 (a): E3, so no E2 slot)", {"owner_text": True, "slots_owed": False,
                                                                    "facts": False},
           _r("settled", "slots_anyway")(memory_duties, False, occasions(item_kind="MIGRATE")),
           {"slots_anyway": "§16.11 (a): a slot would owe a basis no derived fact can check"}),
    S5Case("revert_to_any_earlier_admitted_revision",
           "returns to a revision held at an earlier admitted position, not only the previous one (§16.11 (b))",
           ["u"], _r("settled", "previous_only")(detected_revert, ["u"], {"u": "C"}, {"u": ["A", "B", "C"]},
                                                 {"u": "A"}),
           {"previous_only": "§16.11 (b)"}),
    S5Case("partial_revert_not_detected",
           "byte identity only: a partial revert raises no occasion (A10 §7 #4; Manual §32.2)", [],
           _r("settled", "similar")(detected_revert, ["u"], {"u": "B"}, {"u": ["A", "B"]}, {"u": "A'"}),
           {"similar": "A10 §7 #4"}),
    S5Case("deletion_is_no_revert", "absence is no revision a unit held", [],
           {"settled": lambda: detected_revert(["u"], {"u": "B"}, {"u": ["A", "B"]}, {"u": None})}),
    S5Case("detected_revert_owes_slots_and_closeout",
           "a revert detected on the candidate raises the occasion at conformance and owes closeout_learning "
           "(A10 §7 #4; §16.11 (c), (h))", ({"revert_restoration": "ASSESSMENT"}, True),
           {"settled": lambda: (occasions(revert=True), closeout_owed(detected_revert_or_restore=True))}),
    S5Case("declared_revert_answer_covers_detection",
           "already answered at issue: one answer per occasion covers the detected revert (A10 §5 item 4)", True,
           {"settled": lambda: occasions_answered(occasions(intent=["revert"], revert=True),
                                                  [{"occasion": "revert_restoration", "activates": False}])}),
    # (c) slots and templates -------------------------------------------------------------------------------
    S5Case("binding_owes_has_assessment_false_does_not",
           "memory.bind requires a HAS whatever pem_activation says; all-false assessments require none "
           "(A10 §7 #2)", (True, False),
           {"settled": lambda: (has_owed({"binding": "ACTIVATED"}, []),
                                has_owed({"migration": "ASSESSMENT"}, [{"occasion": "migration",
                                                                        "activates": False}]))}),
    S5Case("missing_answer_fails", "every fired occasion has an answer (§16.11 (c))", False,
           {"settled": lambda: occasions_answered({"migration": "ASSESSMENT", "mature_change": "ASSESSMENT"},
                                                  [{"occasion": "migration", "activates": False}])}),
    S5Case("coverage_against_recorded_brief",
           "a HAS missing a listed candidate fails; an entry that became a candidate after issue is freshness's, "
           "not coverage's (A10 §7 #3)", (False, True),
           {"settled": lambda: (has_coverage(["PC-001", "NT-001"], [{"id": "PC-001"}]),
                                has_coverage(["PC-001"], [{"id": "PC-001"}]))}),
    S5Case("basis_identity_canonical_fields",
           "the three canonical pem_basis fields, the accepted publication and overlay of the state the HAS was "
           "made in; aliases are not substituted (PEM owner: HAS shape)", (True, False),
           {"settled": lambda: (
               has_basis_identity({"accepted_project_state": "c9", "accepted_pem": "r2",
                                   "candidate_overlay_semantic_candidate": "NONE"}, {"accepted_pem": "r2"}),
               has_basis_identity({"accepted_project_state": "c9", "accepted_base": "r2",
                                   "candidate_overlay_semantic_candidate": "NONE"}, {"accepted_pem": "r2"}))}),
    S5Case("no_lesson_text_in_records_or_briefs",
           "identities, digests, enumerations and content references only (§16.11 (i); A10 §7 #13)",
           {"id": "PC-001", "kind": "PRESERVATION_CAPABILITY", "state": "CURRENT", "path": "owner_bound",
            "binding_state": "STALE", "record_identity": "d1"},
           _r("settled", "with_summary")(historical_item, {
               "id": "PC-001", "kind": "PRESERVATION_CAPABILITY", "state": "CURRENT", "path": "owner_bound",
               "binding_state": "STALE", "record_identity": "d1", "summary": "Successor work must preserve..."}),
           {"with_summary": "§16.11 (i)"}),
    S5Case("terms_change_r2_bind_and_intent_r1",
           "a memory.terms change is R2 (it can displace a required candidate under the cap); added bind entries "
           "or intents tighten (Manual §13.4; A10 §7 #18)", ("R2", "R1", "R1", "R2"),
           {"settled": lambda: tuple(memory_amendment_class(
               {"terms": ["a"], "bind": ["E1"], "intent": []}, n) for n in (
               {"terms": ["a", "b"], "bind": ["E1"], "intent": []},
               {"terms": ["a"], "bind": ["E1", "E2"], "intent": []},
               {"terms": ["a"], "bind": ["E1"], "intent": ["rework"]}, {"terms": ["a"], "bind": [], "intent": []}))}),
    # (d) candidates ----------------------------------------------------------------------------------------
    S5Case("owner_bound_survive_the_cap",
           "bound and owner-bound candidates are never truncated and never count against the cap; truncation is "
           "shown with the omitted count (§16.11 (d); A10 §7 #10)",
           {"bound": [], "owner_bound": ["PC-1", "PC-2", "PC-3"], "typed": [],
            "tag": [f"SP-{i:02d}" for i in range(10)], "omitted": 2},
           _r("settled", "cap_all")(candidates,
                                    [{"id": f"PC-{i}", "binding": "AUTHORITY_BOUND", "owner_unit": "g", "tags": ["x"]}
                                     for i in (1, 2, 3)] + [_tagged(f"SP-{i:02d}", ["x"]) for i in range(12)],
                                    governing=["g"], terms=["x"]),
           {"cap_all": "A10 §7 #10"}),
    S5Case("cap_ranks_by_matched_terms_then_id",
           "a deterministic function of the terms and PEM facts; temperature is salience only and never selects "
           "applicability (PEM owner)",
           {"bound": [], "owner_bound": [], "typed": [], "tag": ["FF-3", "FF-1"], "omitted": 1},
           _r("settled", "temperature")(candidates, [_tagged("FF-1", ["a"]), _tagged("FF-2", ["b"], temperature="HOT"),
                                                     _tagged("FF-3", ["a", "b"])], terms=["a", "b"], cap=2),
           {"temperature": "PEM owner: temperature selects nothing"}),
    S5Case("tag_match_exact_after_normalization",
           "exact equality after normalization: case and punctuation fold, a sub-word does not match (§16.11 (d))",
           ({"bound": [], "owner_bound": [], "typed": [], "tag": ["PC-001"], "omitted": 0},
            {"bound": [], "owner_bound": [], "typed": [], "tag": [], "omitted": 0}),
           {"settled": lambda: (candidates([_tagged("PC-001", ["frozen profile"])], terms=["Frozen-Profile"]),
                                candidates([_tagged("PC-001", ["frozen profile"])], terms=["profile"])),
            "substring": lambda: (candidates([_tagged("PC-001", ["frozen profile"])], terms=["Frozen-Profile"],
                                             reading="substring"),
                                  candidates([_tagged("PC-001", ["frozen profile"])], terms=["profile"],
                                             reading="substring"))},
           {"substring": "§16.11 (d) \"exact equality\""}),
    S5Case("bound_entry_outside_the_cap", "a bound entry that also matches a tag uses no cap slot",
           {"bound": ["E1"], "owner_bound": [], "typed": [], "tag": ["E2"], "omitted": 0},
           {"settled": lambda: candidates([_tagged("E1", ["x"]), _tagged("E2", ["x"])], bind=["E1"], terms=["x"],
                                          cap=1)}),
    S5Case("overlay_retired_entry_still_a_candidate",
           "in a frame the candidates are the union of base and overlay, an entry the overlay retires or narrows "
           "marked (§16.11 (d); A10 §7 #11)", (["FF-1"], "RETIRED_IN_OVERLAY"),
           {"settled": lambda: (lambda es: (candidates(es, terms=["x"])["tag"], es[0].get("mark")))(
               frame_entries([_tagged("FF-1", ["x"], state="CURRENT")], [_tagged("FF-1", [], state="RETIRED")])),
            "overlay_only": lambda: (lambda es: (candidates(es, terms=["x"])["tag"], es[0].get("mark")))(
               frame_entries([_tagged("FF-1", ["x"], state="CURRENT")], [_tagged("FF-1", [], state="RETIRED")],
                             "overlay_only"))},
           {"overlay_only": "A10 §7 #11"}),
    # (e) bindings, reference position, decisions --------------------------------------------------------------
    S5Case("owner_change_stale_equivalence_current",
           "an owner change without an equivalence makes the binding stale; an EDITORIAL hop leaves it current "
           "(§16.11 (e); A10 §7 #6)", ("STALE", "CURRENT"),
           {"settled": lambda: (binding_state(0, _hist("A", "B"), "A"),
                                binding_state(0, _hist("A", "B"), "A", [("A", "B")]))}),
    S5Case("restored_owner_change_still_counts",
           "A->B->A, accepted, no equivalence: stale, whatever the owner is now and whatever the reader state was "
           "meanwhile (§16.11 (e); A10 §7 #7, #19)", "STALE",
           _r("settled", "endpoint")(binding_state, 0, _hist("A", "B", "A"), "A"),
           {"endpoint": "A10 §7 #19 (B5)"}),
    S5Case("owner_not_valid_now_review_required", "owner not valid now, or only provisionally (§16.11 (e))",
           ("REVIEW_REQUIRED", "REVIEW_REQUIRED"),
           {"settled": lambda: (binding_state(0, {0: (True, False, "A"), 1: (False, False, "A")}, "A"),
                                binding_state(0, {0: (True, False, "A"), 1: (True, True, "A")}, "A"))}),
    S5Case("loss_boundary_review_required",
           "an interval crossing a recorded loss boundary is review required, not current; a retained owner change "
           "still makes it stale, so its decisions derive (§16.11 (e) as A11's edit orders it, SD-135; A10 §7 #22)",
           ("REVIEW_REQUIRED", "STALE"),
           {"settled": lambda: (binding_state(0, _hist("A", "A"), "A", crosses_loss=True),
                                binding_state(0, _hist("A", "B"), "A", crosses_loss=True)),
            "loss_ignored": lambda: (binding_state(0, _hist("A", "A"), "A", crosses_loss=True, reading="loss_ignored"),
                                     binding_state(0, _hist("A", "B"), "A", crosses_loss=True,
                                                   reading="loss_ignored")),
            "loss_first": lambda: (binding_state(0, _hist("A", "A"), "A", crosses_loss=True, reading="loss_first"),
                                   binding_state(0, _hist("A", "B"), "A", crosses_loss=True, reading="loss_first"))},
           {"loss_ignored": "A10 §7 #22 (N2)",
            "loss_first": "P2 attempt 2 GB2; SD-135: stale takes precedence over a loss crossing"}),
    S5Case("stale_outranks_a_frame",
           "a retained owner change keeps a binding stale in a frame too: a frame never makes a stale binding less "
           "than stale (A11 §4.13 item 2, SD-135; mutant P1)", "STALE",
           {"settled": lambda: binding_state(0, _hist("A", "B"), "A", frame_changes_owner=True)}),
    S5Case("candidate_content_never_current",
           "in a frame, a binding to content the candidate changes is review required (§16.11 (e); A10 §7 #15)",
           "REVIEW_REQUIRED", {"settled": lambda: binding_state(0, _hist("A", "A"), "A", frame_changes_owner=True)}),
    S5Case("late_import_keeps_reference_position",
           "a LEGACY_ACCEPTANCE imported after A->B->A takes effect where the head first contained the revision, so "
           "the change counts (§16.11 (e); A10 §7 #22, N2/B5)", "STALE",
           {"settled": lambda: binding_state(reference_position([PUB_EARLY], "E"), ABA_AFTER_2, "A"),
            "record_position": lambda: binding_state(reference_position([PUB_EARLY], "E", reading="record_position"),
                                                     ABA_AFTER_2, "A")},
           {"record_position": "A10 §7 #22 (N2)"}),
    S5Case("reimport_keeps_record_change_moves",
           "re-importing or requalifying an unchanged publication never moves the reference position; a "
           "publication changing the entry's record does (§16.11 (e))", (2, 14),
           {"settled": lambda: (reference_position([PUB_EARLY, PUB_REIMPORT], "E"),
                                reference_position([PUB_EARLY, PUB_REIMPORT, PUB_CHANGED], "E")),
            "record_position": lambda: (reference_position([PUB_EARLY, PUB_REIMPORT], "E", reading="record_position"),
                                        reference_position([PUB_EARLY, PUB_REIMPORT, PUB_CHANGED], "E",
                                                           reading="record_position"))},
           {"record_position": "A10 §7 #22 (N2)"}),
    S5Case("reference_is_the_current_records_run",
           "\"first carried the entry's current record identity\": the start of its latest run, so a record "
           "changed and changed back is reconciled at the change back", 10,
           _r("settled", "earliest_ever")(reference_position, [
               {"kind": "LEGACY_ACCEPTANCE", "position": 3, "contains_from": 2, "records": {"E": "h"}},
               {"kind": "LEGACY_ACCEPTANCE", "position": 7, "contains_from": 6, "records": {"E": "h2"}},
               {"kind": "LEGACY_ACCEPTANCE", "position": 11, "contains_from": 10, "records": {"E": "h"}}], "E"),
           {"earliest_ever": "§16.11 (e): only an accepted publication that changes the record moves it"}),
    S5Case("pre_genesis_interval_endpoint_only",
           "a revision predating genesis takes effect at genesis: a pre-genesis change shows as different content "
           "there (stale); a pre-genesis A->B->A is not in admitted history (E3, Manual §32.2)",
           (0, "STALE", "CURRENT"),
           {"settled": lambda: (
               reference_position([{"kind": "LEGACY_ACCEPTANCE", "position": 5, "contains_from": None,
                                    "records": {"E": "h"}}], "E"),
               binding_state(0, _hist("B", "B"), "A"), binding_state(0, _hist("A", "A"), "A"))}),
    S5Case("one_decision_per_owner_change",
           "each accepted owner change derives its own decision, also while already stale; keyed on entry, owner "
           "unit and position (§16.11 (e); A10 §7 #23)",
           [("pem_stale_binding", "PC-001", "u", 1), ("pem_stale_binding", "PC-001", "u", 2),
            ("pem_stale_binding", "PC-001", "u", 4)],
           _r("settled", "first_only")(stale_decisions, "PC-001", "u", 0, _hist("A", "B", "C", "A", "B"), "A"),
           {"first_only": "A10 §7 #23 (A10-R2)"}),
    S5Case("no_standing_plan_decision_to_human", "the human where there is no standing plan (§16.11 (e); A10 §7 #20)",
           ("human", "principal:P"), {"settled": lambda: (decision_holder(None), decision_holder("principal:P"))}),
    # (f) freshness -----------------------------------------------------------------------------------------
    S5Case("unrelated_entry_change_stales_none",
           "a change to an unrelated entry stales no HAS (§16.11 (f); A10 §7 #5, #16)", True,
           _fresh_readings("settled", "whole_file", basis_entries=[E1, E2], now_entries=[E1, E2_CHANGED],
                           dispositioned=["PC-001"], cands=["PC-001"]),
           {"whole_file": "A10 §10 re-Review note: per entry, never a whole-file digest"}),
    S5Case("assessment_change_stales_dependants",
           "a change to a dispositioned entry's evidence assessment alone stales the HAS (A10 §7 #16, B2)", False,
           _fresh_readings("settled", "listed_fields", basis_entries=[E1, E2], now_entries=[E1_REASSESSED, E2],
                           dispositioned=["PC-001"], cands=["PC-001"]),
           {"listed_fields": "A10 §7 #16 (B2)"}),
    S5Case("new_candidate_stales", "an entry new since the basis that is now a candidate is not fresh (A10 §7 #5)",
           False, _fresh_readings("settled", "dispositioned_only", basis_entries=[E1], now_entries=[E1, E2],
                                  dispositioned=["PC-001"], cands=["PC-001", "FF-001"]),
           {"dispositioned_only": "A10 §7 #5"}),
    S5Case("root_qualifier_change_stales_every_dependant",
           "schema, coverage, accepted base and overlay fields qualify every entry (§16.11 (f); A10 §10 re-Review "
           "note)", False,
           {"settled": lambda: _fresh([E1], [E1], ["PC-001"], ["PC-001"], root_now={**ROOT0, "accepted_base": "s2"})}),
    S5Case("route_state_change_stales", "a derived binding state is part of the dependency identity (§16.11 (f))",
           False, {"settled": lambda: _fresh([E1], [E1], ["PC-001"], ["PC-001"],
                                             routes_now={"PC-001": ["owner:STALE"]})}),
    S5Case("unreadable_at_evaluation_not_fresh",
           "the evaluated state decides (§16.11 (g)); freshness cannot be established while unreadable", False,
           {"settled": lambda: _fresh([E1], [E1], ["PC-001"], ["PC-001"], reader_now=UNREADABLE)}),
    S5Case("integrated_verdict_stands", "later memory reopens no closed work (§16.11 (f); A10 §7 #5)", False,
           _r("settled", "re_evaluate")(closed_work_reopened, True, False), {"re_evaluate": "A10-R1"}),
    # (g) memory unavailable ----------------------------------------------------------------------------------
    S5Case("pem_unavailable_only_while_unreadable",
           "rejected while READABLE; while UNREADABLE, work under review carries it as a required review item "
           "(§16.11 (g)(1); A10 §7 #9)",
           ({"result": "ADMIT", "passing": "REFUSE", "conformance": "INCOMPLETE"},
            {"result": "ADMIT", "passing": "NONE_CARRIED", "review_item": "UNPARSEABLE"}),
           {"settled": lambda: (admit(UNAVAIL, (READABLE, None), under_review=True),
                                admit(UNAVAIL, UNR, under_review=True))}),
    S5Case("records_only_passing_refused_until_human",
           "a records-only result's passing judgments are refused, the result admitted, human attention keyed on "
           "obligation and cause (§16.11 (g)(2); A10 §7 #21, N1/B3)",
           {"result": "ADMIT", "passing": "REFUSE", "attention": ("HUMAN_ATTENTION", "item:o7", "UNPARSEABLE")},
           _r("settled", "s3_only", "review_brief_only")(admit, UNAVAIL, UNR, under_review=False),
           {"s3_only": "A10 §7 #21 (N1/B3)", "review_brief_only": "A10 §7 #17 (B3)"}),
    S5Case("coordination_decline_answers_nothing",
           "a principal's DECLINE of a recurrence decision stating PEM_UNAVAILABLE is refused, so the decision stays "
           "unanswered and human attention is derived (A10 §7 #17)",
           {"result": "ADMIT", "passing": "REFUSE", "attention": ("HUMAN_ATTENTION", "coord:rec1", "UNPARSEABLE")},
           _r("settled", "s3_only")(admit, {"obligation": "coord:rec1", "unavailable": True, "cites": None}, UNR,
                                    under_review=False),
           {"s3_only": "A10 §7 #17 (B3)"}),
    S5Case("human_acceptance_same_cause_same_obligation",
           "only a standing HUMAN_DECISION accepting the same cause for the same obligation, cited by a standing "
           "basis entry (§16.11 (g)(2))", ("REFUSE", "ADMIT", "REFUSE"),
           {"settled": lambda: tuple(admit({**UNAVAIL, "cites": c}, UNR, HD, under_review=False)["passing"]
                                     for c in ("hd2", "hd1", "hd3"))}),
    S5Case("review_passes_only_with_its_acceptance",
           "the review's passing judgment is admitted only with its typed acceptance of the same cause "
           "(§16.11 (g)(1), §16.5), on the same obligation (template 5)", (True, False, False, False),
           {"settled": lambda: tuple(review_pass_admissible(r, "item:o7", "UNPARSEABLE") for r in (
               {"memory_uncertainty": {"obligation": "item:o7", "cause": "UNPARSEABLE"}}, {},
               {"memory_uncertainty": {"obligation": "item:o7", "cause": "ABSENT"}},
               {"memory_uncertainty": {"obligation": "item:o9", "cause": "UNPARSEABLE"}}))}),
    S5Case("waiting_route", "waits on the human or a readable reader; after a rejection only the reader "
           "(§16.11 (g)(2), §10.3)", ("WAITING_HUMAN", "READY", "WAITING_READER", "READY"),
           {"settled": lambda: (obligation_wait(None, UNREADABLE), obligation_wait("ACCEPT", UNREADABLE),
                                obligation_wait("REJECT", UNREADABLE), obligation_wait("REJECT", READABLE))}),
    # (h) closeout learning ------------------------------------------------------------------------------------
    S5Case("closeout_owed_classes",
           "REPAIR or a listed intent owes closeout_learning; migration alone does not (§16.11 (h); A10 §7 #12)",
           (True, True, False, False),
           {"settled": lambda: (closeout_owed("REPAIR"), closeout_owed(intent=["optimization"]),
                                closeout_owed("MIGRATE", ["migration"]), closeout_owed()),
            "with_migration": lambda: (closeout_owed("REPAIR", reading="with_migration"),
                                       closeout_owed(intent=["optimization"], reading="with_migration"),
                                       closeout_owed("MIGRATE", ["migration"], reading="with_migration"),
                                       closeout_owed(reading="with_migration"))},
           {"with_migration": "§16.11 (h)"}),
    S5Case("update_proposed_derives_a_decision_and_writes_nothing",
           "UPDATE_PROPOSED derives a principal COORDINATE with AMEND or DECLINE; NOT_MATERIAL derives nothing "
           "(§16.11 (h); A10 §7 #12)",
           ({"kind": "COORDINATE", "key": ("pem_update_proposed", "res1"), "holder": "principal",
             "outcomes": ("AMEND", "DECLINE"), "writes_memory": False}, None),
           {"settled": lambda: (closeout_decision("UPDATE_PROPOSED", "res1"), closeout_decision("NOT_MATERIAL", "r"))}),

    # Revision 1: recurrence (B2), whole-memory binding (B3), route predicate, discriminating cases (B5) ------
    S5Case("template_recurrence_one_decision_per_detecting_result",
           "SD-133 (a): the second and each later failure of one HARD template on one obligation derives a decision "
           "keyed on that result record; a condition key would answer once and hide later recurrence (d8ab75c B1); "
           "another obligation's first failure derives nothing",
           (("recurrence.template", "r2"), ("recurrence.template", "r3")),
           {"settled": lambda: tuple(d["key"] for d in template_recurrence([{"record": "r1", "obligation": "o", "template": "T"}, {"record": "r2", "obligation": "o", "template": "T"}, {"record": "r3", "obligation": "o", "template": "T"}, {"record": "r4", "obligation": "o2", "template": "T"}])),
            "condition_keyed": lambda: tuple(d["key"] for d in template_recurrence([{"record": "r1", "obligation": "o", "template": "T"}, {"record": "r2", "obligation": "o", "template": "T"}, {"record": "r3", "obligation": "o", "template": "T"}, {"record": "r4", "obligation": "o2", "template": "T"}], reading="condition_keyed"))},
           {"condition_keyed": "SD-133; d8ab75c B1"}),
    S5Case("template_recurrence_holder_and_outcomes",
           "SD-133 (a): answered by the principal, the human with no plan; the detected-recurrence outcomes",
           ("principal:P", "human", ("AMEND", "DECLINE", "CHALLENGE", "ESCALATE")),
           {"settled": lambda: (template_recurrence([{"record": "r1", "obligation": "o", "template": "T"}, {"record": "r2", "obligation": "o", "template": "T"}, {"record": "r3", "obligation": "o", "template": "T"}, {"record": "r4", "obligation": "o2", "template": "T"}], "principal:P")[0]["holder"],
                                template_recurrence([{"record": "r1", "obligation": "o", "template": "T"}, {"record": "r2", "obligation": "o", "template": "T"}, {"record": "r3", "obligation": "o", "template": "T"}, {"record": "r4", "obligation": "o2", "template": "T"}])[0]["holder"],
                                template_recurrence([{"record": "r1", "obligation": "o", "template": "T"}, {"record": "r2", "obligation": "o", "template": "T"}, {"record": "r3", "obligation": "o", "template": "T"}, {"record": "r4", "obligation": "o2", "template": "T"}])[0]["outcomes"])}),
    S5Case("family_recurrence_on_a_new_item",
           "SD-133 (a): a finding that adds a new item to a family derives one decision keyed on it; a further "
           "finding on an item already in the family adds nothing",
           (("recurrence.family", "f2"),),
           {"settled": lambda: tuple(d["key"] for d in family_recurrence([
               {"record": "f1", "family": "F", "item": "i1"}, {"record": "f2", "family": "F", "item": "i2"},
               {"record": "f3", "family": "F", "item": "i2"}, {"record": "f4", "family": "G", "item": "i3"}])),
            "every_finding": lambda: tuple(d["key"] for d in family_recurrence([
               {"record": "f1", "family": "F", "item": "i1"}, {"record": "f2", "family": "F", "item": "i2"},
               {"record": "f3", "family": "F", "item": "i2"}, {"record": "f4", "family": "G", "item": "i3"}],
               reading="every_finding"))},
           {"every_finding": "Manual §15.7 (across items)"}),
    # SD-150 (Q-L6 (a)): signal 1's discrepancy part ------------------------------------------------------
    S5Case("discrepancy_recurrence_one_decision_per_detecting_result",
           "SD-150: the second and each later result of one obligation holding DISCREPANCY (from any HARD template) "
           "derives a decision keyed on that result record; a result with no DISCREPANCY counts nothing; a record "
           "already deriving recurrence.template derives no second decision; another obligation's first adds nothing",
           (("recurrence.discrepancy", "r3"), ("recurrence.discrepancy", "r5")),
           {"settled": lambda: tuple(d["key"] for d in discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": False}, {"record": "r3", "obligation": "o", "discrepancy": True}, {"record": "r4", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r5", "obligation": "o", "discrepancy": True}, {"record": "r6", "obligation": "o2", "discrepancy": True}])),
            "chain_held": lambda: tuple(d["key"] for d in discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": False}, {"record": "r3", "obligation": "o", "discrepancy": True}, {"record": "r4", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r5", "obligation": "o", "discrepancy": True}, {"record": "r6", "obligation": "o2", "discrepancy": True}], reading="chain_held")),
            "condition_keyed": lambda: tuple(d["key"] for d in discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": False}, {"record": "r3", "obligation": "o", "discrepancy": True}, {"record": "r4", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r5", "obligation": "o", "discrepancy": True}, {"record": "r6", "obligation": "o2", "discrepancy": True}], reading="condition_keyed")),
            "doubled": lambda: tuple(d["key"] for d in discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": False}, {"record": "r3", "obligation": "o", "discrepancy": True}, {"record": "r4", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r5", "obligation": "o", "discrepancy": True}, {"record": "r6", "obligation": "o2", "discrepancy": True}], reading="doubled"))},
           {"chain_held": "SD-150 (SC1: E31 keys DISCREPANCY decisions on records)",
            "condition_keyed": "SD-150; d8ab75c B1", "doubled": "SD-150 (one decision per detecting record)"}),
    S5Case("discrepancy_recurrence_holder_and_outcomes",
           "SD-150: answered by the principal, the human with no plan; the detected-recurrence outcomes",
           ("principal:P", "human", ("AMEND", "DECLINE", "CHALLENGE", "ESCALATE")),
           {"settled": lambda: (discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": False}, {"record": "r3", "obligation": "o", "discrepancy": True}, {"record": "r4", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r5", "obligation": "o", "discrepancy": True}, {"record": "r6", "obligation": "o2", "discrepancy": True}], "principal:P")[0]["holder"],
                                discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": False}, {"record": "r3", "obligation": "o", "discrepancy": True}, {"record": "r4", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r5", "obligation": "o", "discrepancy": True}, {"record": "r6", "obligation": "o2", "discrepancy": True}])[0]["holder"],
                                discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": False}, {"record": "r3", "obligation": "o", "discrepancy": True}, {"record": "r4", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r5", "obligation": "o", "discrepancy": True}, {"record": "r6", "obligation": "o2", "discrepancy": True}])[0]["outcomes"])}),
    S5Case("discrepancy_recurrence_counts_a_template_record",
           "SD-150: a discrepant record that derives recurrence.template derives no second decision but still counts, "
           "so the next discrepant result is the second",
           (("recurrence.discrepancy", "r3"),),
           {"settled": lambda: tuple(d["key"] for d in discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": False}, {"record": "r2", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r3", "obligation": "o", "discrepancy": True}])),
            "skip_template_records": lambda: tuple(d["key"] for d in discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": False}, {"record": "r2", "obligation": "o", "discrepancy": True, "template_recurrence": True}, {"record": "r3", "obligation": "o", "discrepancy": True}], reading="skip_template_records"))},
           {"skip_template_records": "SD-150 (every discrepant result of the route counts)"}),
    S5Case("discrepancy_recurrence_on_consecutive_results",
           "SD-150: the second and each later discrepant result derives one, with no reset after a decision",
           (("recurrence.discrepancy", "r2"), ("recurrence.discrepancy", "r3")),
           {"settled": lambda: tuple(d["key"] for d in discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": True}, {"record": "r3", "obligation": "o", "discrepancy": True}])),
            "reset_after_decision": lambda: tuple(d["key"] for d in discrepancy_recurrence([{"record": "r1", "obligation": "o", "discrepancy": True}, {"record": "r2", "obligation": "o", "discrepancy": True}, {"record": "r3", "obligation": "o", "discrepancy": True}], reading="reset_after_decision"))},
           {"reset_after_decision": "SD-150 (the second and each later)"}),
    S5Case("principal_answered_recurrence_owes_slots",
           "SD-133: a principal's coordination task owes the memory slots (E2); a human's answer owes none (b)",
           (True, False),
           {"settled": lambda: (recurrence_occasion("principal")["slots_owed"],
                                recurrence_occasion("human")["slots_owed"])}),
    S5Case("revert_recurrence_on_the_admitted_result",
           "\"a candidate that reverts integrated work\" (Manual §15.7, §16.11 (b)): derived when the result carrying "
           "the candidate is admitted, keyed on id(X), whether or not X integrates",
           {"rule": "recurrence.revert", "target": {"transformation": "X1"}, "holder": "principal:P",
            "outcomes": ("AMEND", "DECLINE", "CHALLENGE", "ESCALATE")},
           _r("settled", "on_integration")(revert_recurrence, "X1", ["u"], False, "principal:P"),
           {"on_integration": "Manual §15.7 (a candidate, not an enactment)"}),
    S5Case("revert_recurrence_holder", "the item's plan's principal; else the standing plan's; else the human "
           "(§12.5); no revert, no decision", ("principal:S", "human", None),
           {"settled": lambda: (revert_recurrence("X1", ["u"], False, None, "principal:S")["holder"],
                                revert_recurrence("X1", ["u"], False)["holder"],
                                revert_recurrence("X1", [], False, "principal:P"))}),
    S5Case("recurrence_decision_answered_once",
           "answered by the first admitted COORDINATION_DECISION naming it (catalogue §15.5); a later one answers "
           "nothing", "DECLINE",
           _r("settled", "latest_wins")(answer_of, ("recurrence.revert", "X1"),
                                        [{"names": ("recurrence.revert", "X1"), "outcome": "DECLINE"},
                                         {"names": ("recurrence.revert", "X1"), "outcome": "AMEND"}]),
           {"latest_wins": "catalogue §15.5"}),
    S5Case("held_chain_decision_owes_no_slot",
           "a chain decision held for a human (pending register §10.2/§15.5 row) is answered with no TASK_RESULT: "
           "its brief carries the owner text and candidates, the activation judgment is E3; a principal's task "
           "owes the slots (§10.3: no stranded obligation)",
           ({"owner_text": True, "candidates": True, "slots_owed": False},
            {"owner_text": True, "candidates": True, "slots_owed": True}),
           {"settled": lambda: (recurrence_occasion("human"), recurrence_occasion("principal")),
            "slots_on_held": lambda: (recurrence_occasion("human", "slots_on_held"),
                                      recurrence_occasion("principal", "slots_on_held"))},
           {"slots_on_held": "Manual §10.3 (no stranded obligation)"}),
    S5Case("whole_memory_binding_binds_every_entry",
           "\"entries or the project memory bound\" (Manual §13.1, §16.11 (d)(1)): bind [PEM] makes every entry a "
           "bound candidate, never truncated", {"bound": [f"FF-{i:02d}" for i in range(12)], "owner_bound": [],
                                                "typed": [], "tag": [], "omitted": 0},
           _r("settled", "narrowing")(candidates, [_tagged(f"FF-{i:02d}", ["x"]) for i in range(12)], bind=["PEM"],
                                      terms=["x"]),
           {"narrowing": "Manual §13.1, §16.11 (d)(1)"}),
    S5Case("route_predicate",
           "route 1 iff the result carries a candidate (REVIEW(X) derived) and no passing judgment or principal "
           "decision (§16.11 (g)(1)); a coordination decision with its plan-unit candidate is route 2 ((g)(2))",
           (1, 2, 2), {"settled": lambda: (review_route(True), review_route(False), review_route(True, True)),
                       "candidate_only": lambda: (review_route(True), review_route(False),
                                                  review_route(True, True, "candidate_only"))},
           {"candidate_only": "§16.11 (g)(1)-(2); P2 attempt 1 probe candidate_with_coordination_decision"}),
    S5Case("normative_notice_is_owner_bound",
           "a normative notice whose owner route resolves to a GOVERNING unit is an owner-bound candidate, whatever "
           "its binding (§16.11 (d)(2))", ["N"],
           {"settled": lambda: candidates([{"id": "N", "normative": True, "owner_unit": "g", "tags": []}],
                                          governing=["g"])["owner_bound"]}),
    S5Case("overlay_cannot_drop_a_typed_base_match",
           "the frame union holds on every path: an entry typed to the task's scope in the publication stays a "
           "typed candidate when the overlay drops the binding (§16.11 (d))", (["T"], []),
           {"settled": lambda: (lambda c: (c["typed"], c["tag"]))(candidates(
               frame_entries([{"id": "T", "typed_units": ["w"], "tags": [], "state": "CURRENT"}],
                             [{"id": "T", "typed_units": [], "tags": [], "state": "CURRENT"}]), scope_units=["w"]))}),
    S5Case("overlay_cannot_drop_an_owner_bound_base_entry",
           "in a frame the candidates are the union of those derived from the publication and from the overlay "
           "(§16.11 (d)): a candidate that downgrades and retires an AUTHORITY_BOUND entry leaves it owner-bound, "
           "marked", (["E"], "RETIRED_IN_OVERLAY"),
           {"settled": lambda: (lambda es: (candidates(es, governing=["g"])["owner_bound"], es[0].get("mark")))(
               frame_entries([{"id": "E", "binding": "AUTHORITY_BOUND", "owner_unit": "g", "state": "CURRENT"}],
                             [{"id": "E", "binding": "EVIDENCE_ONLY", "owner_unit": None, "state": "RETIRED"}])),
            "overlay_version": lambda: (lambda es: (candidates(es, governing=["g"], reading="overlay_version")
                                                    ["owner_bound"], es[0].get("mark")))(
               frame_entries([{"id": "E", "binding": "AUTHORITY_BOUND", "owner_unit": "g", "state": "CURRENT"}],
                             [{"id": "E", "binding": "EVIDENCE_ONLY", "owner_unit": None, "state": "RETIRED"}]))},
           {"overlay_version": "§16.11 (d) (\"the union of those derived from the accepted publication and from the "
                               "overlay\"); P2 attempt 1 probe owner_union"}),
    S5Case("publication_cause_before_overlay_cause",
           "the publication is read before any overlay composes against it", "UNPARSEABLE",
           {"settled": lambda: reader_state({"parses": False}, {"composes": False})[1]}),
    S5Case("schema_before_partitions", "an unsupported schema cannot say what a partition is", "UNSUPPORTED_SCHEMA",
           {"settled": lambda: reader_state({"schema": 2, "partitions": "missing"})[1]}),
    S5Case("declaration_only_change_is_no_revert",
           "a write-set unit whose revision is unchanged (a declaration change) returns to no earlier revision", [],
           {"settled": lambda: detected_revert(["u"], {"u": "B"}, {"u": ["A", "B"]}, {"u": "B"})}),
    S5Case("mature_tag_outside_scope_no_occasion", "the write scope must intersect a mature-tagged unit", {},
           {"settled": lambda: occasions(scope=["x"], mature=["m"])}),
    S5Case("basis_identity_checks_overlay_and_project_state",
           "a wrong overlay identity fails; an empty accepted_project_state fails", (False, False),
           {"settled": lambda: (
               has_basis_identity({"accepted_project_state": "c9", "accepted_pem": "r2",
                                   "candidate_overlay_semantic_candidate": "NONE"},
                                  {"accepted_pem": "r2", "overlay": "o4"}),
               has_basis_identity({"accepted_project_state": "", "accepted_pem": "r2",
                                   "candidate_overlay_semantic_candidate": "NONE"}, {"accepted_pem": "r2"}))}),
    S5Case("foreign_entry_never_typed",
           "foreign entries are never typed candidates (§16.11 (d)); typed and tag are listed apart",
           {"bound": [], "owner_bound": [], "typed": [], "tag": ["DS-1"], "omitted": 0},
           {"settled": lambda: candidates([{"id": "DS-1", "foreign": True, "typed_units": ["w"], "tags": ["x"]}],
                                          scope_units=["w"], terms=["x"])}),
    S5Case("evidence_only_with_owner_route_not_owner_bound",
           "only AUTHORITY_BOUND, owner-recorded PROPOSED_FOR_PROMOTION and normative notices are owner-bound",
           {"bound": [], "owner_bound": ["PC-2"], "typed": [], "tag": [], "omitted": 0},
           {"settled": lambda: candidates([{"id": "PC-1", "binding": "EVIDENCE_ONLY", "owner_unit": "g"},
                                           {"id": "PC-2", "binding": "PROPOSED_FOR_PROMOTION", "owner_unit": "g"},
                                           {"id": "PC-3", "binding": "PROPOSED_FOR_PROMOTION", "owner_unit": None}],
                                          governing=["g"])}),
    S5Case("typed_ranks_before_tag", "typed matches rank before tag matches under the cap",
           {"bound": [], "owner_bound": [], "typed": ["ZZ-1"], "tag": [], "omitted": 1},
           {"settled": lambda: candidates([_tagged("AA-1", ["x"]), {"id": "ZZ-1", "typed_units": ["w"]}],
                                          scope_units=["w"], terms=["x"], cap=1)}),
    S5Case("reference_walks_back_over_the_run",
           "two publications carrying the same record take effect at the first of the run", 2,
           {"settled": lambda: reference_position([
               {"kind": "LEGACY_ACCEPTANCE", "position": 4, "contains_from": 2, "records": {"E": "h"}},
               {"kind": "LEGACY_ACCEPTANCE", "position": 9, "contains_from": 6, "records": {"E": "h"}}], "E")}),
    S5Case("change_at_the_reference_position_counts", "\"at its reference position or some later\" (§16.11 (e))",
           "STALE", {"settled": lambda: binding_state(2, {2: (True, False, "B"), 3: (False, False, "B")}, "A")}),
    S5Case("provisional_validity_is_no_accepted_change",
           "a provisional validity at other content is no accepted owner change: no staleness, no decision",
           ("CURRENT", []),
           {"settled": lambda: (binding_state(0, {0: (True, False, "A"), 1: (True, True, "B"),
                                                  2: (True, False, "A")}, "A"),
                                stale_decisions("E", "u", 0, {0: (True, False, "A"), 1: (True, True, "B"),
                                                              2: (True, False, "A")}, "A"))}),
    S5Case("repeated_content_is_one_change", "A->B->B is one owner change, one decision",
           [("pem_stale_binding", "E", "u", 1)],
           {"settled": lambda: stale_decisions("E", "u", 0, _hist("A", "B", "B"), "A")}),
    S5Case("coverage_state_change_stales", "coverage qualifies every entry (§16.11 (f))", False,
           {"settled": lambda: _fresh([E1], [E1], ["PC-001"], ["PC-001"],
                                      root_now={**ROOT0, "coverage_state": "RECONCILED_FOR_DECLARED_SCOPE"})}),
    S5Case("unrelated_change_stales_only_with_root_unchanged",
           "#5's control holds only while the root's qualifying fields are unchanged (§O-6)", (True, False),
           {"settled": lambda: (_fresh([E1, E2], [E1, E2_CHANGED], ["PC-001"], ["PC-001"]),
                                _fresh([E1, E2], [E1, E2_CHANGED], ["PC-001"], ["PC-001"],
                                       root_now={**ROOT0, "accepted_base": "s2"}))}),
    S5Case("cited_rejection_admits_nothing",
           "only a HUMAN_DECISION that accepts admits passing judgments; a cited REJECT leaves them refused", "REFUSE",
           {"settled": lambda: admit({**UNAVAIL, "cites": "hd4"}, UNR,
                                     [{"id": "hd4", "outcome": "REJECT", "obligation": "item:o7",
                                       "cause": "UNPARSEABLE"}], under_review=False)["passing"]}),
    S5Case("duplicate_answers_fail", "exactly one answer per fired occasion", False,
           {"settled": lambda: occasions_answered({"migration": "ASSESSMENT"},
                                                  [{"occasion": "migration", "activates": False},
                                                   {"occasion": "migration", "activates": True}])}),
    S5Case("overlay_marks", "an overlay-new entry and a changed (not retired) entry are marked",
           ["CHANGED_IN_OVERLAY", "NEW_IN_OVERLAY"],
           {"settled": lambda: [e.get("mark") for e in frame_entries(
               [_tagged("FF-1", ["x"], state="CURRENT")],
               [_tagged("FF-1", ["x", "y"], state="CURRENT"), _tagged("FF-2", ["z"], state="CURRENT")])]}),
    S5Case("native_subject_needs_the_designated_actor",
           "a NATIVE subject's ACCEPTANCE counts only by the designated actor", None,
           {"settled": lambda: accepted_publication([{"kind": "ACCEPTANCE", "rev": "r3", "actor": "agent-7",
                                                      "position": 4}], "pem-gov", "NATIVE")}),

    # Revision 2: the re-check's survivors (R-B3) ------------------------------------------------------------
    S5Case("revert_holder_item_plan_first", "the item's plan's principal before the standing plan's (§12.5)",
           "principal:P", {"settled": lambda: revert_recurrence("X1", ["u"], False, "principal:P",
                                                               "principal:S")["holder"]}),
    S5Case("each_iteration_derives_a_fresh_decision",
           "keyed on id(X): a later iteration's reverting candidate X2 derives its own decision, and an answer to "
           "another key answers nothing here", ({"transformation": "X2"}, "AMEND"),
           {"settled": lambda: (revert_recurrence("X2", ["u"], False, "principal:P")["target"],
                                answer_of(("recurrence.revert", "X2"),
                                          [{"names": ("recurrence.revert", "X1"), "outcome": "DECLINE"},
                                           {"names": ("recurrence.revert", "X2"), "outcome": "AMEND"}]))}),
    S5Case("whole_memory_binding_includes_foreign_and_retired",
           "bind [PEM] binds every entry: foreign ones shown external, retired ones shown with their state (state "
           "does not filter)", ["DS-1", "FF-9"],
           {"settled": lambda: candidates([{"id": "DS-1", "foreign": True}, {"id": "FF-9", "state": "RETIRED"}],
                                          bind=["PEM"])["bound"]}),
    S5Case("strongest_path_bound_first", "an entry both bound and owner-bound is placed on the bound path",
           (["PC-1"], []),
           {"settled": lambda: (lambda c: (c["bound"], c["owner_bound"]))(candidates(
               [{"id": "PC-1", "binding": "AUTHORITY_BOUND", "owner_unit": "g"}], bind=["PC-1"], governing=["g"]))}),
    S5Case("no_decision_ready_once_readable", "\"until the human decides or the reader is READABLE\" (§16.11 (g)(2))",
           "READY", {"settled": lambda: obligation_wait(None, READABLE)}),
    S5Case("restoration_detected_or_declared",
           "a candidate restoring a subject (§19.4) and a declared restoration each raise the occasion; closeout is "
           "owed for a restoration intent (§16.11 (b), (h))",
           ({"revert_restoration": "ASSESSMENT"}, {"revert_restoration": "ASSESSMENT"}, True),
           {"settled": lambda: (occasions(restore=True), occasions(intent=["restoration"]),
                                closeout_owed(intent=["restoration"]))}),
    S5Case("coverage_is_inclusion", "a HAS may disposition more than the listed candidates", True,
           {"settled": lambda: has_coverage(["PC-1"], [{"id": "PC-1"}, {"id": "NT-2"}])}),
    S5Case("removing_an_intent_is_r2", "removing a change_intent value loosens: R2 (§13.4)", "R2",
           {"settled": lambda: memory_amendment_class({"terms": [], "bind": [], "intent": ["rework"]},
                                                      {"terms": [], "bind": [], "intent": []})}),
]
