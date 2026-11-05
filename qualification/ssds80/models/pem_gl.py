"""Gate-lift plan Stage S round, S-10: A10's catalogue §16.11 mechanism (Manual §16.11; A10 §4.3, §7).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.
PEM meaning stays with the PEM owners (source/shared/references/project-engineering-memory*.md); the model reads
only schema-1 facts those owners or the project's validator name, and invents no PEM field.

* (a) the reader: the accepted publication from the PEM subject's latest counting acceptance by the designated
  actor, never the observed tree; reader state READABLE, or UNREADABLE with the first failing cause in pipeline
  order; an overlay that does not compose makes the reader UNREADABLE where it is observed. Foreign (Manual
  §16.11 (a) as amended by A11, SD-138): a root is foreign unless its `repository` is one of the repository
  identities the ledger declares in the state, compared exactly; a route names this project when its source is a
  declared identity. The root's project_id is never compared.
* (b) occasions, one per row of the Manual's table, and the byte-identical revert predicate; the revert recurrence
  decision derived from the admitted result carrying the reverting candidate; a recurrence occasion on a chain
  decision held for a human owes no slot (E3).
* (d) candidates: bound (every entry for `bind: [PEM]`) and owner-bound never truncated or counted; typed and tag
  matches listed apart and capped together, ranked by (typed first,
  most distinct matched terms, entry id), truncation shown with the omitted count; frame union, marked.
* (e) reference position, stale / current / review required over admitted history, one decision per accepted
  owner change.
* (f) per-entry dependency identities and HAS freshness. (g) PEM_UNAVAILABLE corroboration and its two routes.
  (h) closeout learning.
"""

from __future__ import annotations

import hashlib
import json
import re

READABLE, UNREADABLE = "READABLE", "UNREADABLE"
CAUSES = ("NO_ACCEPTED_PUBLICATION", "ABSENT", "UNPARSEABLE", "UNSUPPORTED_SCHEMA", "PARTIAL_COMPOSITION",
          "CONFLICTING_COMPOSITION")


def _digest(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# ---------------------------------------------------------------- (a) publication, reader, foreign


def accepted_publication(acceptances, designated: str, mode: str, observed_rev=None, reading="settled"):
    """acceptances: standing ones of the PEM subject in its current tenure, [{kind, rev, actor, position}]."""
    kind = "ACCEPTANCE" if mode == "NATIVE" else "LEGACY_ACCEPTANCE"
    counting = [a for a in acceptances if a["kind"] == kind and (reading == "any_actor" or a["actor"] == designated)]
    if counting:
        return max(counting, key=lambda a: a["position"])["rev"]
    return observed_rev if reading == "observed_tree" else None


def _content_cause(c):
    if not c.get("present", True):
        return "ABSENT"
    if not c.get("parses", True):
        return "UNPARSEABLE"
    if c.get("schema", 1) != 1:
        return "UNSUPPORTED_SCHEMA"
    if c.get("partitions", "ok") != "ok":  # a detail file missing, or its declared digest not matched
        return "PARTIAL_COMPOSITION"
    return None


def reader_state(publication, overlay=None, reading="settled"):
    """publication: content at the accepted revision, or None; overlay: differing observed/candidate content."""
    if publication is None:
        if reading == "observed_tree" and overlay is not None:
            publication, overlay = overlay, None
        else:
            return (UNREADABLE, "NO_ACCEPTED_PUBLICATION")
    cause = _content_cause(publication)
    if cause:
        return (UNREADABLE, cause)
    if overlay is not None:
        cause = _content_cause(overlay) or (None if overlay.get("composes", True) else "CONFLICTING_COMPOSITION")
        if cause and reading != "base_only":
            return (UNREADABLE, cause)
    return (READABLE, None)


def foreign(root: dict, declared, reading="settled", genesis=None) -> bool:
    """declared: the repository identities the ledger declares in the evaluated state (Manual §19.9, A11).
    genesis: {project}, read only by the refuted readings."""
    if reading == "guess_repository":
        return root["repository"] != genesis["project"]
    if reading == "project_id_equality":
        return root["project_id"] != genesis["project"]
    return root.get("repository") not in declared  # compared exactly; a root naming none is foreign


def route_class(source: str, root: dict, declared, locates: bool, reading="settled", genesis=None) -> str:
    """An owner route SOURCE@REV:path#locator: RESOLVED, UNRESOLVED or EXTERNAL (Manual §16.11 (a), (e))."""
    if reading == "source_only":
        names = source == root["repository"]
    elif reading == "source_declared_only":
        names = source in declared
    elif reading == "root_repository_only":
        names = not foreign(root, declared) and source == root["repository"]
    else:
        names = not foreign(root, declared, reading, genesis) and (
            source in declared if reading != "guess_repository" else source == genesis["project"])
    if not names:
        return "EXTERNAL"
    return "RESOLVED" if locates else "UNRESOLVED"


# ---------------------------------------------------------------- (b) occasions and the revert predicate

MATURE_INTENTS = {"rework", "replacement", "consolidation", "optimization", "scaling"}


def detected_revert(write_set, head_rev, held, cand_rev, reading="settled"):
    """Units of the effect-keyed write set whose candidate revision is one they held at an earlier admitted
    position, other than their current one. held[u]: revisions u held at admitted positions (absence is no
    revision)."""
    out = []
    for u in write_set:
        r = cand_rev.get(u)
        hist = held.get(u, [])
        if reading == "previous_only":
            prior = [x for x in hist if x != head_rev.get(u)]
            hist = prior[-1:]
        if reading == "similar" and r is not None:
            r = r.rstrip("'")
        if r is not None and r != head_rev.get(u) and r in hist:
            out.append(u)
    return sorted(out)


def occasions(item_kind="IMPLEMENT", intent=(), scope=(), mature=(), bind=(), revert=False, restore=False,
              recurrence=False, policy=(), reading="settled"):
    """occasion key -> effect. One occasion per row of Manual §16.11 (b)'s table."""
    intent = set(intent)
    occ = {}
    if bind:
        occ["binding"] = "ACTIVATED"
    if item_kind == "MIGRATE" or "migration" in intent:
        occ["migration"] = "ASSESSMENT"
    if reading == "per_source":
        for i in sorted(intent & MATURE_INTENTS):
            occ["mature_change:" + i] = "ASSESSMENT"
        if set(scope) & set(mature):
            occ["mature_change:tag"] = "ASSESSMENT"
    elif intent & MATURE_INTENTS or set(scope) & set(mature):
        occ["mature_change"] = "ASSESSMENT"
    if intent & {"revert", "restoration"} or revert or restore:
        occ["revert_restoration"] = "ASSESSMENT"
    if recurrence:
        occ["recurrence"] = "ASSESSMENT"
    for p in policy:
        occ["policy:" + p] = "ASSESSMENT"
    return occ


def memory_duties(pem_root_named: bool, fired: dict, reading="settled") -> dict:
    """With no PEM root (a ruleset fact, fixed at adoption), no PEM fact is derived and the duties stay at the injected
    owner text (E3)."""
    slots = bool(fired) and (pem_root_named or reading == "slots_anyway")
    return {"owner_text": bool(fired), "slots_owed": slots, "facts": pem_root_named}


def recurrence_occasion(answered_by: str, reading="settled") -> dict:
    """The recurrence occasion on the COORDINATE decision recurrence detection creates. A chain decision held for a
    human (pending G2 register §10.2/§15.5 row) is answered with no TASK_RESULT, so its brief carries the owner text
    and candidates but no slot is owed (E3); a principal's coordination task owes the slots."""
    slots = answered_by != "human" or reading == "slots_on_held"  # SD-133 (b): a human's answer owes no slot
    return {"owner_text": True, "candidates": True, "slots_owed": slots}


RECURRENCE_OUTCOMES = ("AMEND", "DECLINE", "CHALLENGE", "ESCALATE")


def revert_recurrence(x_id: str, reverted, integrated: bool, plan_principal=None, standing_principal=None,
                      reading="settled"):
    """Manual §15.7 "a candidate that reverts integrated work": derived from the admitted result carrying candidate X,
    keyed on id(X), whether or not X integrates."""
    if not reverted or (reading == "on_integration" and not integrated):
        return None
    return {"rule": "recurrence.revert", "target": {"transformation": x_id},
            "holder": plan_principal or standing_principal or "human", "outcomes": RECURRENCE_OUTCOMES}


def template_recurrence(results, plan_principal=None, standing_principal=None, reading="settled"):
    """SD-133 (a), §15.7's "the same HARD template failing on one obligation across iterations": results are the
    admitted results' failures in admission order, [{record, obligation, template}]. The second and each later
    failure of one (obligation, template) derives one COORDINATE decision keyed on its own result record, answered
    once; with the condition as key (reading "condition_keyed") a later failure would add nothing once answered."""
    seen, out = {}, []
    for r in results:
        k = (r["obligation"], r["template"])
        seen[k] = seen.get(k, 0) + 1
        if seen[k] >= 2:
            key = ("recurrence.template", k) if reading == "condition_keyed" else ("recurrence.template", r["record"])
            if key not in [d["key"] for d in out]:
                out.append({"key": key, "holder": plan_principal or standing_principal or "human",
                            "outcomes": RECURRENCE_OUTCOMES})
    return out


def discrepancy_recurrence(results, plan_principal=None, standing_principal=None, reading="settled"):
    """SD-150 (Q-L6 (a)), §15.7's "repeated discrepancies by one route": results are the admitted results in
    admission order, [{record, obligation, discrepancy: bool, template_recurrence: bool}], "one route" being one item
    or part obligation. The second and each later result of one obligation whose conformance holds DISCREPANCY derives
    one COORDINATE decision keyed on its own result record, answered once, unless that record already derives
    recurrence.template. Readings refuted: "chain_held" (the accepted rows before SD-150: a held chain decision, which
    E31's record-keyed DISCREPANCY decisions never reach), "condition_keyed" (one decision per obligation, hiding later
    recurrence, d8ab75c B1), "doubled" (a second decision on a record that already derives recurrence.template),
    "skip_template_records" (such a record left out of the count) and "reset_after_decision" (the count restarting
    after each decision)."""
    if reading == "chain_held":
        return []
    seen, out = {}, []
    for r in results:
        if not r["discrepancy"] or (reading == "skip_template_records" and r.get("template_recurrence")):
            continue
        seen[r["obligation"]] = seen.get(r["obligation"], 0) + 1
        if seen[r["obligation"]] < 2 or (r.get("template_recurrence") and reading != "doubled"):
            continue
        key = ("recurrence.discrepancy", r["obligation"] if reading == "condition_keyed" else r["record"])
        if key not in [d["key"] for d in out]:
            out.append({"key": key, "holder": plan_principal or standing_principal or "human",
                        "outcomes": RECURRENCE_OUTCOMES})
            if reading == "reset_after_decision":
                seen[r["obligation"]] = 0
    return out


def family_recurrence(findings, plan_principal=None, standing_principal=None, reading="settled"):
    """SD-133 (a), §15.7's "the same finding family across items": findings in admission order, [{record, family,
    item}]. A finding that adds a new item to a family already holding a finding on another item derives one
    decision keyed on that finding record; a further finding on an item already in the family adds nothing."""
    items, out = {}, []
    for f in findings:
        fam = items.setdefault(f["family"], set())
        new_item = f["item"] not in fam
        if fam and (new_item or reading == "every_finding"):
            out.append({"key": ("recurrence.family", f["record"]), "holder": plan_principal or standing_principal
                        or "human", "outcomes": RECURRENCE_OUTCOMES})
        fam.add(f["item"])
    return out


def answer_of(key, decisions, reading="settled"):
    """The first admitted COORDINATION_DECISION naming the key answers it; a later one answers nothing."""
    naming = [d["outcome"] for d in decisions if d["names"] == key]
    if not naming:
        return None
    return naming[-1] if reading == "latest_wins" else naming[0]


# ---------------------------------------------------------------- (c) slot templates


def occasions_answered(fired: dict, answers) -> bool:
    assessed = {k for k, v in fired.items() if v == "ASSESSMENT"}
    keys = [a["occasion"] for a in answers]
    return sorted(keys) == sorted(assessed)


def has_owed(fired: dict, answers) -> bool:
    return "binding" in fired or any(a["activates"] for a in answers)


def has_coverage(listed, rows) -> bool:
    """Against the candidates the recorded brief listed (§16.4), never a recomputed set."""
    return set(listed) <= {r["id"] for r in rows}


def has_basis_identity(basis: dict, state: dict) -> bool:
    return (set(basis) == {"accepted_project_state", "accepted_pem", "candidate_overlay_semantic_candidate"}
            and bool(basis["accepted_project_state"]) and basis["accepted_pem"] == state["accepted_pem"]
            and basis["candidate_overlay_semantic_candidate"] == (state.get("overlay") or "NONE"))


def historical_item(entry: dict, reading="settled") -> dict:
    """What a brief or record carries for an entry: identities, digests, enumerations, references (§16.11 (i))."""
    item = {k: entry[k] for k in ("id", "kind", "state", "path", "binding_state", "record_identity")}
    if reading == "with_summary":
        item["summary"] = entry["summary"]
    return item


def memory_amendment_class(old: dict, new: dict) -> str:
    """Manual §13.4 for the memory fields only: added bind entries or intents tighten; any terms change is R2."""
    if old["terms"] != new["terms"]:
        return "R2"
    if set(old["bind"]) <= set(new["bind"]) and set(old["intent"]) <= set(new["intent"]):
        return "R1"
    return "R2"


# ---------------------------------------------------------------- (d) candidates


def norm(s: str) -> str:
    """The PEM validator's presentation-only normalization (`_normalized_semantic_text` for strings)."""
    return re.sub(r"[\W_]+", " ", s, flags=re.UNICODE).strip().casefold()


TEMP_ORDER = {"HOT": 0, "WARM": 1, "COLD": 2, "UNASSESSED": 3}


def _owner_bound_eligible(e) -> bool:
    return (e.get("binding") == "AUTHORITY_BOUND" or (e.get("binding") == "PROPOSED_FOR_PROMOTION"
                                                      and e.get("owner_unit") is not None) or e.get("normative"))


def _paths(e, bind, governing, scope_units, nterms, reading):
    if e["id"] in bind or ("PEM" in bind and reading != "narrowing"):
        return ("bound", 0)
    if not e.get("foreign") and _owner_bound_eligible(e) and e.get("owner_unit") in governing:
        return ("owner_bound", 0)
    if not e.get("foreign") and set(e.get("typed_units", ())) & set(scope_units):
        return ("typed", 0)
    if reading == "substring":
        hay = " ".join([e.get("summary", "")] + [t for t in e.get("tags", ()) if isinstance(t, str)]).lower()
        hits = {t for t in nterms if t in hay}
    else:
        hits = nterms & {norm(t) for t in e.get("tags", ()) if isinstance(t, str)}
    return ("tag", len(hits)) if hits else (None, 0)


PATH_ORDER = {"bound": 0, "owner_bound": 1, "typed": 2, "tag": 3, None: 4}


def candidates(entries, *, bind=(), governing=(), scope_units=(), terms=(), cap=10, reading="settled"):
    """In a frame (entries from frame_entries), an entry the overlay changes or retires is a candidate if either
    version qualifies, on the stronger path (§16.11 (d): the union of the candidates derived from each); reading
    ``overlay_version`` derives them from the overlay's version only."""
    nterms = {norm(t) for t in terms if norm(t)}
    out = {"bound": [], "owner_bound": [], "typed": [], "tag": [], "omitted": 0}
    ranked = []
    for e in entries:
        path, n = _paths(e, set(bind), set(governing), scope_units, nterms, reading)
        if "base_version" in e and reading != "overlay_version":
            bpath, bn = _paths(e["base_version"], set(bind), set(governing), scope_units, nterms, reading)
            if PATH_ORDER[bpath] < PATH_ORDER[path]:
                path, n = bpath, (n if bpath == "tag" else bn)  # tag counts come from the unioned tags
        if path in ("bound", "owner_bound") and reading != "cap_all":
            out[path].append(e["id"])
        elif path is not None:
            if reading == "temperature":
                key = (TEMP_ORDER.get(e.get("temperature"), 9), e["id"])
            else:
                key = (0 if path == "typed" else 1, -n, e["id"])
            ranked.append((key, e["id"], path))
    ranked.sort()
    for _, i, path in ranked[:cap]:
        out[path].append(i)
    out["omitted"] = max(0, len(ranked) - cap)
    return out


def frame_entries(base, overlay, reading="settled"):
    """The union of base- and overlay-derived entries; an entry the overlay changes or retires is marked."""
    ov = {e["id"]: e for e in overlay}
    out = []
    for e in base:
        o = ov.pop(e["id"], None)
        if o is None or o == e:
            out.append(e)
        elif reading == "overlay_only":
            out.append(o)
        else:
            mark = "RETIRED_IN_OVERLAY" if o.get("state") == "RETIRED" else "CHANGED_IN_OVERLAY"
            tags = list(e.get("tags", ())) + [t for t in o.get("tags", ()) if t not in e.get("tags", ())]
            out.append({**o, "tags": tags, "mark": mark, "base_version": e})
    out.extend({**o, "mark": "NEW_IN_OVERLAY"} for o in ov.values())
    return out


# ---------------------------------------------------------------- (e) reference position, binding states, decisions


def reference_position(pubs, entry: str, genesis: int = 0, reading="settled") -> int:
    """pubs: accepted publications in project-history order, re-imports included:
    [{kind, position (of the acceptance record), contains_from (earliest admitted position whose head contains
    the revision; None when it predates genesis), records: {entry: record identity}}]."""
    def effect(p):
        if p["kind"] == "ACCEPTANCE" or reading == "record_position":
            return p["position"]
        return genesis if p["contains_from"] is None else p["contains_from"]
    if reading == "record_position":
        return effect(pubs[-1])
    cur = pubs[-1]["records"][entry]
    i = len(pubs) - 1
    if reading == "earliest_ever":
        return min(effect(p) for p in pubs if p["records"].get(entry) == cur)
    while i > 0 and pubs[i - 1]["records"].get(entry) == cur:
        i -= 1
    return effect(pubs[i])


def reach(bound: str, equiv) -> set:
    """bound plus everything reached by current EDITORIAL/REPRESENTATION judgments in their recorded direction."""
    seen, todo = {bound}, [bound]
    while todo:
        x = todo.pop()
        for a, b in equiv:
            if a == x and b not in seen:
                seen.add(b)
                todo.append(b)
    return seen


def binding_state(ref: int, history: dict, bound: str, equiv=(), *, crosses_loss=False, frame_changes_owner=False,
                  reading="settled") -> str:
    """history: admitted position -> (valid, provisional, owner content), the owner subject's historical views.
    Precedence (A11's §16.11 (e) edit, SD-135): stale, then review required for a loss crossing or a frame, then
    current. Reading ``loss_first`` is §32.2's literal sentence, which lets a loss crossing override stale."""
    r = reach(bound, equiv)
    if crosses_loss and reading == "loss_first":
        return "REVIEW_REQUIRED"
    now = max(history)
    past = [p for p in history if p >= ref] if reading != "endpoint" else [now]
    if any(history[p][0] and not history[p][1] and history[p][2] not in r for p in past):
        return "STALE"
    if (crosses_loss and reading != "loss_ignored") or frame_changes_owner:
        return "REVIEW_REQUIRED"
    valid, prov, content = history[now]
    return "CURRENT" if valid and not prov and content in r else "REVIEW_REQUIRED"


def stale_decisions(entry: str, owner: str, ref: int, history: dict, bound: str, equiv=(), reading="settled"):
    """One COORDINATE decision per accepted owner change, at or after the reference position, to content outside
    the bound content's equivalence reach; keyed on the entry, the owner unit and the change's position."""
    r = reach(bound, equiv)
    out, prev = [], None
    for p in sorted(x for x in history if x >= ref):
        valid, prov, content = history[p]
        if not valid or prov:
            continue
        if content not in r and content != prev:
            out.append(("pem_stale_binding", entry, owner, p))
        prev = content
    return out[:1] if reading == "first_only" else out


def decision_holder(standing_principal):
    return standing_principal or "human"


# ---------------------------------------------------------------- (f) dependency identity and freshness


def record_identity(record: dict) -> str:
    return _digest(record)  # stands for the digest of the canonical record block's bytes


def dependency_identity(record: dict, root: dict, route_states=(), reading="settled") -> str:
    if reading == "listed_fields":
        record = {k: record.get(k) for k in ("id", "kind", "state", "routes", "tags", "lineage")}
    qual = {k: root.get(k) for k in ("memory_schema_version", "coverage_state", "coverage_basis", "accepted_base",
                                     "candidate_overlay")}
    return _digest([record_identity(record), qual, sorted(route_states)])


def has_fresh(dispositioned, candidates_now, deps_basis: dict, deps_now: dict, reader_now=READABLE,
              reading="settled") -> bool:
    if reader_now != READABLE:
        return False
    if reading == "whole_file":
        return deps_basis == deps_now
    check = set(dispositioned) if reading == "dispositioned_only" else set(dispositioned) | set(candidates_now)
    return all(e in deps_basis and deps_basis[e] == deps_now.get(e) for e in check)


def closed_work_reopened(integrated: bool, fresh_now: bool, reading="settled") -> bool:
    if integrated and reading != "re_evaluate":
        return False
    return not fresh_now


# ---------------------------------------------------------------- (g) memory unavailable


def unavailable_reason_ok(reader_eval) -> bool:
    return reader_eval[0] == UNREADABLE


def review_route(carries_candidate: bool, carries_decision: bool = False, reading="settled") -> int:
    """Route 1 iff the result carries a candidate, so REVIEW(X) is derived on its clean conformance (catalogue §10.2)
    and every later item-level or integrated-result review judges that work, and carries no passing judgment or
    principal decision (§16.11 (g)(1): "the result itself carries no passing judgment or decision"); route 2 for
    every other result, a coordination decision with its plan-unit candidate included ((g)(2)). Reading
    ``candidate_only`` (revision 3 of S-10) routes on the candidate alone."""
    if carries_decision and reading != "candidate_only":
        return 2
    return 1 if carries_candidate else 2


def admit(result: dict, reader_eval, human_decisions=(), *, under_review: bool, reading="settled") -> dict:
    """result: {obligation, unavailable: bool, cites: decision id or None}. What Admission does with the request's
    passing judgments and principal decisions, and what it derives."""
    if not result["unavailable"]:
        return {"result": "ADMIT", "passing": "ADMIT"}
    if not unavailable_reason_ok(reader_eval):
        return {"result": "ADMIT", "passing": "REFUSE", "conformance": "INCOMPLETE"}
    cause = reader_eval[1]
    if under_review or reading == "review_brief_only":
        return {"result": "ADMIT", "passing": "NONE_CARRIED", "review_item": cause}
    if reading == "s3_only":
        return {"result": "ADMIT", "passing": "ADMIT", "answers": False}
    for d in human_decisions:
        if (d["id"] == result.get("cites") and d["outcome"] == "ACCEPT" and d["obligation"] == result["obligation"]
                and d["cause"] == cause):
            return {"result": "ADMIT", "passing": "ADMIT", "basis": ("standing", d["id"])}
    return {"result": "ADMIT", "passing": "REFUSE", "attention": ("HUMAN_ATTENTION", result["obligation"], cause)}


def review_pass_admissible(review: dict, obligation: str, cause) -> bool:
    """A passing judgment of the work's review is admitted only with its typed acceptance, the closed member
    memory_uncertainty: {obligation, cause}, naming the result's obligation and cause (template 5)."""
    return review.get("memory_uncertainty") == {"obligation": obligation, "cause": cause}


def obligation_wait(decision, reader_now) -> str:
    """After a route-2 result stated an unaccepted uncertainty: READY, WAITING_HUMAN or WAITING_READER."""
    if reader_now == READABLE or decision == "ACCEPT":
        return "READY"
    return "WAITING_READER" if decision == "REJECT" else "WAITING_HUMAN"


# ---------------------------------------------------------------- (h) closeout learning


CLOSEOUT_INTENTS = {"rework", "replacement", "consolidation", "optimization", "scaling", "revert", "restoration"}


def closeout_owed(item_kind="IMPLEMENT", intent=(), detected_revert_or_restore=False, reading="settled") -> bool:
    intents = CLOSEOUT_INTENTS | ({"migration"} if reading == "with_migration" else set())
    return item_kind == "REPAIR" or bool(set(intent) & intents) or detected_revert_or_restore


def closeout_decision(answer: str, result_id: str):
    if answer != "UPDATE_PROPOSED":
        return None
    return {"kind": "COORDINATE", "key": ("pem_update_proposed", result_id), "holder": "principal",
            "outcomes": ("AMEND", "DECLINE"), "writes_memory": False}
