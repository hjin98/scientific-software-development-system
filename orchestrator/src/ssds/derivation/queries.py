"""The query classes of the agent and human interface, over the derived strata (Manual §16.2; catalogue §26.1).

Every function is a pure function of one derived state (a ``Workflow`` over its
``Support``) and its arguments; the Interface adds the qualified head, renders and
transports the answer. Each item carries one epistemic label and an acceptance
status (§16.2). Answers are deterministic for an identical state, query and
policy; ``search`` returns ``CANDIDATE`` items only.
"""

from __future__ import annotations

from collections import deque
from typing import Any

from ssds import analyzers
from ssds.content import (ABSENT, RESIDUAL_SUFFIX, UNCLASSIFIED, UNCOVERED, Tree, TreeView, named_spans,
                          value_to_json, write_set)

from .history import manifest_decl
from .s0 import StructureFacts
from .state import F, P, T, a19, triple_key
from .support import BUDGET_STOP, SearchBudget


class QueryError(ValueError):
    """A query's arguments name nothing it can answer about (the Interface's refusal, never a derivation fault)."""


GOVERNING, IMPLIED, ADJACENT, EVIDENTIAL, HISTORICAL, CANDIDATE = (
    "GOVERNING", "IMPLIED", "ADJACENT", "EVIDENTIAL", "HISTORICAL", "CANDIDATE")
CLASSES = ("DEF", "WARRANT", "GOVERNING", "EXEC", "STRUCT")
_VALUE = {F: "F", P: "P", T: "T"}


def status(w: Any, unit: str) -> str:
    """A unit's acceptance status (§16.2)."""

    s, d = w.s, w.d
    if unit not in s.view.structure.units:
        return "unclassified"
    subject = s.view.structure.subj(unit)
    if subject is None or s.view.structure.kind(subject) == "UNCLASSIFIED":
        return "unclassified"
    if subject in s.s0.affected_subjects or d.quarantines(subject):  # structure, or a QUARANTINE disposition (4b)
        return "quarantined"
    if not s.s0.well_formed(subject):
        return "ill-formed"
    triple = s.subject_triple(subject)
    status1 = s.status1(triple_key(*triple))
    if status1 in ("REVOKED", "BLOCKED"):
        return "challenged"
    acceptances = d.acceptances(subject)
    if acceptances and not any(s.cont(r) for r in acceptances):
        return "loss-withheld"
    if disputes(w, subject):
        return "disputed"
    valid = d.valid(subject)
    if valid == T:
        return "valid"
    if valid == P:
        return "provisional"
    if _drifted(w, subject):
        return "drift"
    if acceptances:
        return "stale"
    return "unclassified" if s.mode(subject) == "UNGOVERNED" else "stale"


def disputes(w: Any, subject: str) -> dict[str, tuple[list[str], list[str]]]:
    """The evidence disagreements about ``subject`` (§6.6-§6.7): per obligation, its current passing assessments
    and the counting adverse ones no disposition settles."""

    a, d = w.d.a, w.d
    out = {}
    for obligation, records in sorted(a.by_obligation.items()):
        adverse = [r for r in a.adverse(subject, obligation, d.base, w._value)
                   if a.disposition(r, w._value, d.base, d.j.nonind) < T]
        passing = [r for r in records if a.passing(r) and a.admissible(r, obligation) and a.about(r, subject)
                   and not a.stale(r, d.base, w._value)]
        if adverse and passing:
            out[obligation] = (passing, adverse)
    return out


def _drifted(w: Any, subject: str) -> bool:
    """An open item obligation whose outputs inside ``subject`` moved since its latest integration (§10.4)."""

    structure = w.s.view.structure
    return any(h.moved and h.discharge() == "OPEN" and any(structure.subj(u) == subject for u in h.outputs
                                                           if u in structure.units)
               for h in w.items.holders)


def _relations(w: Any, classes: frozenset[str]) -> list[Any]:
    from .vocabulary import VOCABULARY

    return [r for r in w.s.s0.relations if VOCABULARY.get(r.type) and VOCABULARY[r.type].completeness in classes]


def _item(w: Any, unit: str, label: str, **extra: Any) -> dict[str, Any]:
    view = w.s.view
    rev = view.rev(unit) if unit in view.structure.units else None
    return {"unit": unit, "rev": rev, "label": label, "status": status(w, unit), **extra}


def governs(w: Any, x: str) -> list[dict[str, Any]]:
    """The governing units of ``x`` with revisions, validity and inclusion path (§16.2): the transitive targets
    of ``x``'s governing relations, each with the relation path that reaches it."""

    relations = _relations(w, frozenset({"GOVERNING"}))
    out: dict[str, list[str]] = {}
    frontier = [(x, [])]
    while frontier:
        unit, path = frontier.pop(0)
        for r in sorted(relations, key=lambda r: (r.subject, r.type, r.object)):
            if r.subject == unit and r.object not in out and r.object != x:
                out[r.object] = path + [f"{r.type} {r.object}"]
                frontier.append((r.object, out[r.object]))
    return [_item(w, unit, GOVERNING, path=path) for unit, path in sorted(out.items())]


def _complete(w: Any, scope: frozenset[str], cls: str) -> bool:
    for rid in w.s.of_kind("COMPLETENESS"):
        record = w.s.record(rid)
        target = record["target"]
        if record["outcome"] == "COMPLETE" and frozenset(target["scope"]) == scope and cls in target["classes"] \
                and w.d.current(rid) > F:
            return True
    return False


def depends(w: Any, x: str, cls: str = "WARRANT", direction: str = "prerequisites") -> dict[str, Any]:
    """Prerequisites or dependents of ``x`` per completeness class, with the widening state: ``EXACT``,
    a widened scope, or ``UNBOUNDED`` (§16.2, §4.5-§4.6)."""

    if cls not in CLASSES or direction not in ("prerequisites", "dependents"):
        raise QueryError(f"depends takes a class in {CLASSES} and prerequisites or dependents")
    classes = frozenset({cls})
    relations = _relations(w, classes)
    s0 = w.s.s0
    complete = lambda scope, c: _complete(w, scope, c)  # noqa: E731

    def label(unit: str, inside: bool) -> str:
        # §16.2: IMPLIED only inside a judged-complete scope; what a missing judgment widens to is CANDIDATE,
        # never authority or closure support (§4.6: missing dependency knowledge never proves independence)
        if cls == "STRUCT":
            return ADJACENT
        return IMPLIED if inside else CANDIDATE

    if direction == "dependents":
        reached, frontier = set(), [x]
        while frontier:
            unit = frontier.pop()
            for r in relations:
                if r.object == unit and r.subject not in reached and r.subject != x:
                    reached.add(r.subject)
                    frontier.append(r.subject)
        # every dependent is known only when every other unit's prerequisites are judged complete in the class
        unbounded = sorted(u for u in w.s.view.structure.units if u != x
                           and next((sc for sc in s0.chain(u) if all(complete(sc, c) for c in classes)), None) is None)
        out = {"widening": "UNBOUNDED" if unbounded else "EXACT",
               "items": [_item(w, u, label(u, not unbounded), via="relation") for u in sorted(reached)]}
        if unbounded:
            out["unbounded"] = unbounded
        return out
    exact, frontier = set(), [x]
    while frontier:
        unit = frontier.pop()
        for r in relations:
            if r.subject == unit and r.object not in exact and r.object != x:
                exact.add(r.object)
                frontier.append(r.object)
    reached, unbounded = s0.closure([x], classes, complete)
    reached = set(reached) - {x}
    widening = "UNBOUNDED" if unbounded else ("EXACT" if reached <= exact else "WIDENED")
    items = [_item(w, u, label(u, not unbounded), via="relation" if u in exact else "widening")
             for u in sorted(reached | exact)]
    out = {"widening": widening, "items": items}
    if widening == "WIDENED":
        out["scope"] = sorted(reached)  # the judged-complete scope the closure widened to
    return out


def explain(w: Any, ref: str) -> dict[str, Any]:
    """A unit, record or obligation: kind, status, basis, why current or not (§16.2)."""

    s, d = w.s, w.d
    if ref in s.view.structure.units:
        subject = s.view.structure.subj(ref)
        out = {"unit": ref, "kind": s.view.structure.kind(ref), "subject": subject, "rev": s.cur(ref),
               "status": status(w, ref)}
        if subject is not None:
            out.update(mode=s.mode(subject), valid=_VALUE[d.valid(subject)],
                       acceptances=[{"record": r, "current": _VALUE[d.current(r)]} for r in d.acceptances(subject)],
                       status1=s.status1(triple_key(*s.subject_triple(subject))),
                       well_formed=s.s0.well_formed(subject), quarantined=subject in s.s0.affected_subjects,
                       under_quarantine=list(d.quarantines(subject)))
        if ref in s.evidence.lint:  # a subject no specification evidences though its domain requires it (Q-F23)
            out["evidence_lint"] = [f"{f.code}: {f.detail}" for f in s.evidence.lint[ref]]
        if ref in s.specs.units:  # the specification's defect and lint (§17.1; review of a0f2e31b, N1)
            out["specification"] = {"defective": s.specs.defective(ref),
                                    "lint": [f"{f.code}: {f.detail}" for f in s.specs.lint.get(ref, ())]}
        return out
    if ref in s.records:
        record = s.record(ref)
        why = []
        for name, holds in (("acts", s.acts(ref)), ("not superseded", not s.superseded(ref)), ("continuity", s.cont(ref)),
                            ("target conditions", s.tgt(ref)), ("not vetoed", not d.j.vetoed(ref)),
                            ("independent", not d.j.nonind(ref))):
            if not holds:
                why.append(f"fails: {name}")
        if d.j.common_mode(ref):  # SD-48: independent only by the owner exception, shown as such (§5.10 (a))
            why.append("common-mode: admitted as independent under the owner exception; its author disposed of it")
        for unit, rev in sorted(d.review_coverage.missing(ref)):
            why.append(f"fails: work-review coverage of {unit} at {rev}")
        basis = [{"entry": e, "sat": _VALUE[d.sat(e, w._value, ref)]} for e in record["basis"]]
        return {"record": ref, "kind": record["kind"], "outcome": record["outcome"], "status1": s.status1(ref),
                "base": _VALUE[d.base(ref)], "current": _VALUE[d.current(ref)], "why": why, "basis": basis}
    for o in w.obligations:
        if o.id == ref:
            readiness = w.readiness(o)
            out = {"obligation": ref, "kind": o.kind, "target": o.target, "holder": o.holder, "plan": o.plan,
                   "readiness": readiness.state, "waiting_on": list(readiness.waiting_on), "discharge": w.discharge(o),
                   "detail": o.detail}
            if o.kind == "INTAKE":
                out["intake"] = intake_object(w, o.target)
            realignment = w.briefing.realignment(o)
            if realignment is not None:  # gate-lift plan A-G4: what the decision's brief shows
                out["realignment"] = realignment
            return out
    raise QueryError(f"{ref} is no unit, record or obligation of this state")


def _closed_kind(kind: Any) -> Any:
    """A proposed unit kind, shown only when it is one (SD-160: no author-chosen token is rendered)."""

    from ssds.content import KINDS

    return kind if kind in KINDS else "(not a unit kind; not shown)"


def classifier_version() -> str:
    """The static classifier's version, read from its one source (``analyzers.classify.CLASSIFIER_VERSION``) when asked:
    what every ``INTAKE`` brief names (gate-lift plan R149)."""

    return analyzers.classify.CLASSIFIER_VERSION


def bears(s: Any, target: dict[str, Any], record_target: Any) -> bool:
    """GR19's matching, the one predicate ``intake_object``'s view and ``INTAKE``'s discharge read (gate-lift plan
    R145): a classification bears on a delta when its target is the delta's; on a foreign change when one of its
    ``paths`` is a path the change changed, added or removed, or a directory holding one."""

    if not isinstance(record_target, dict):
        return False
    if "change" in target:
        change = next((c for c in s.foreign_changes if c.absorption == target["change"]), None)
        if change is None or "paths" not in record_target:
            return False
        named = set(change.paths) | set(change.removed)
        return any(p in named or any(n.startswith(p + "/") for n in named) for p in record_target["paths"])
    return record_target == target


def intake_object(w: Any, target: dict[str, Any]) -> dict[str, Any]:
    """An ``INTAKE`` obligation's intake object (Manual §18.5; Phase G plan §3.2 2d-ii, reading GR19): a delta's
    key, observed and effective values and the absorption that introduced it; a foreign change's position and
    paths, the target its dispositions name and those dispositions (R166); and the classifications bearing on it,
    each a ``CANDIDATE``, never the unit's kind."""

    from .history import manifest_decl

    def shown(field: str, value: Any) -> Any:
        return {"state": "ABSENT"} if value is None else {"state": "PRESENT", "value": value_to_json(field, value)}

    s = w.s
    if "offer" in target:
        from .offers import admitted_dispatcher_collection, admitted_human_offer_base, admitted_offer_position

        rid = target["offer"]
        position = admitted_offer_position(w.d, rid)
        if position is None:
            raise QueryError(f"{rid} is no admitted offer of this state")
        commits = s.record(rid)["target"]
        out = {"offer": rid, "position": position, **commits, "loss_withheld": not s.cont(rid)}
        record = s.record(rid)
        if record["actor_class"] == "HUMAN":
            out["base_position"] = admitted_human_offer_base(w.d, rid, position)
        else:
            collected = admitted_dispatcher_collection(s, record, position)
            if collected is not None:
                out["issued_at"] = collected.issued_at
                out["base_position"] = collected.issued_at if collected.transformation is None else None
                out["base_transformation"] = collected.transformation
        try:
            base, offered = s.h.trees(commits["base"]), s.h.trees(commits["commit"])
        except (LookupError, RuntimeError, OSError, ValueError):
            out["content_unavailable"] = True
        else:
            out["paths"] = sorted(path for path in offered if base.get(path) != offered[path])
            out["removed"] = sorted(base.keys() - offered.keys())
        standing = set(w.intake_dispositions(target))
        out["disposition_target"] = target
        out["dispositions"] = [
            {"id": disposition, "outcome": s.record(disposition)["outcome"],
             "actor": s.record(disposition)["actor"], "stands": disposition in standing}
            for disposition in s.of_kind("INTAKE_DISPOSITION") if s.record(disposition)["target"] == target
        ]
    elif "change" in target:
        change = next((c for c in s.foreign_changes if c.absorption == target["change"]), None)
        if change is None:
            raise QueryError(f"{target['change']} is no foreign change of this state")
        out = {"foreign_change": change.absorption, "position": change.position, "paths": list(change.paths),
               "removed": list(change.removed), "uncovered": list(s.uncovered(change)),
               "proposals": intake_proposals(w, change)}
        # gate-lift plan R166: the target a disposition names (S-2's, not the step's own) and its dispositions, each
        # with whether it stands as the disposition step reads it (R165), so the human-held step is answerable
        disposed, standing = {"absorption": change.absorption}, set(w.intake_dispositions(target))
        out["disposition_target"] = disposed
        out["dispositions"] = [
            {"id": rid, "outcome": s.record(rid)["outcome"], "actor": s.record(rid)["actor"], "stands": rid in standing}
            for rid in sorted(s.of_kind("INTAKE_DISPOSITION"), key=lambda r: (s.position_of(r), r))
            if s.record(rid)["target"] == disposed]
    else:
        key = tuple(target["key"])
        observed = manifest_decl(s.view)
        out = {"delta": list(key),
               "observed": {"state": "UNPARSED"} if observed is None else shown(key[1], observed.get(key)),
               "effective": shown(key[1], s.h.sigma(s.n).get(key))}
        if target["absorption"]:
            position = next((e.position for e in s.h.chain.entries if e.digest == target["absorption"]), None)
            if position is None:
                raise QueryError(f"{target['absorption']} is no entry of this ledger")
            out.update(absorption=target["absorption"], position=position)
        else:
            out["absorption"] = None
            out["note"] = ("no absorption began its run (an unparsed manifest, or a run an admission began): it cannot "
                           "be classified (GR19)")
    out["classifications"] = [
        {"record": rid, "label": "CANDIDATE", "proposed_kind": _closed_kind(s.record(rid)["fields"].get("kind")),
         "actor": s.record(rid)["actor"], "position": s.position_of(rid), "status": s.status1(rid), "acts": s.acts(rid),
         "loss_withheld": not s.cont(rid)}
        for rid in s.of_kind("INTAKE_CLASSIFICATION") if bears(s, target, s.record(rid)["target"])
        and not s.superseded(rid)]
    return out


def exact_renames(before: Tree, after: Tree) -> dict[str, str]:
    """Added path -> removed path, for each non-empty blob exactly one removed path and exactly one added path carry
    (Phase G plan §3.3 3c, reading GR22): a pure function of the two observed trees; no Git history is read."""

    removed: dict[bytes, list[str]] = {}
    added: dict[bytes, list[str]] = {}
    for path in before:
        if path not in after and before[path].data and before[path].is_text_file:  # blobs only, not links or gitlinks
            removed.setdefault(before[path].data, []).append(path)
    for path in after:
        if path not in before and after[path].data and after[path].is_text_file:
            added.setdefault(after[path].data, []).append(path)
    return {added[blob][0]: paths[0] for blob, paths in removed.items()
            if len(paths) == 1 and len(added.get(blob, ())) == 1}


def _sole_owner(view: TreeView, path: str) -> str | None:
    """The one unit owning ``path``'s bytes by innermost ownership, a composite's residual mapped to its unit; None
    for no owner, more than one, ``ssds.unclassified`` or uncovered bytes (GR22)."""

    owners = {seg.owner[: -len(RESIDUAL_SUFFIX)] if seg.owner.endswith(RESIDUAL_SUFFIX) else seg.owner
              for seg in view.ownership.get(path, ())}
    return next(iter(owners)) if len(owners) == 1 and not owners & {UNCLASSIFIED, UNCOVERED} else None


def intake_proposals(w: Any, change: Any) -> list[dict[str, Any]]:
    """The static classifier's advisory proposal for each uncovered path of one foreign change (Manual §18.2; plan
    §3.3, reading GR3): consumed by no stratum, never submitted (SD-112), shown as a machinery ``CANDIDATE``. Its
    rename evidence reads the change's own base (``ForeignChange.base``, gate-lift plan R139), the base its paths
    were diffed against."""

    s = w.s
    # the change's own base (gate-lift plan R139): proposals and INTAKE's objects read one diff base
    before_view, after = change.base, s.h.tree(change.position)
    renames = exact_renames(before_view.tree, after)
    out = []
    for path in s.uncovered(change):
        evidence = None
        former = renames.get(path)
        unit = _sole_owner(before_view, former) if former is not None else None
        if unit is not None:
            structure = before_view.structure
            evidence = (former, unit, structure.kind(unit), structure.domain(unit))
        proposal = analyzers.classify.propose(path, after[path], evidence)
        out.append({"path": path, "label": "CANDIDATE", "actor": "machinery:classifier",
                    "class": proposal.content_class, "disposition": proposal.disposition, "kind": proposal.kind,
                    "domain": proposal.domain, "evidence": list(proposal.evidence), "version": proposal.version})
    return out


def evidence(w: Any, claim: str) -> list[dict[str, Any]]:
    """Evidence for a claim: realizations, assessments, disagreement state, binding health (§16.2)."""

    s, a = w.s, w.d.a
    structure = s.view.structure
    subject = structure.subj(claim) if claim in structure.units else None
    disputed = disputes(w, subject) if subject is not None else {}
    out = []
    seen: set[str] = set()
    for obligation, records in sorted(a.by_obligation.items()):
        for rid in records:
            if claim not in a.claim_units(rid):
                continue
            seen.add(obligation)
            stale = a.stale(rid, w.d.base, w._value)
            current = w.d.current(rid)
            if stale:
                status = "stale"
            elif obligation in disputed:
                status = "disputed"
            elif current == F:
                status = "unavailable"  # challenged, withheld or inadmissible: not current at this head
            else:
                status = "current"
            entry = {"assessment": rid, "obligation": obligation, "realization": a.real(rid),
                     "outcome": s.record(rid)["outcome"], "label": EVIDENTIAL, "status": status,
                     "current": _VALUE[current]}
            if status == "unavailable":
                entry["reason"] = "the assessment is not current at this head"
            if a.failing(rid):
                entry["failing_outputs"] = a.failing_outputs(rid)  # F(a⁻): the outputs it found failing (§6.5)
            out.append(entry)
    if subject is not None:
        for obligation in s.evidence.required(subject):
            if obligation not in seen:  # required and never realized: unavailable, never passing (§6 of the plan)
                out.append({"obligation": obligation, "label": EVIDENTIAL, "status": "unavailable"})
    return out


def blocked(w: Any, x: str) -> dict[str, Any]:
    """Why ``x`` is blocked or not current: challenges, quarantine, loss withholding or integrity (§16.2)."""

    s = w.s
    subject = s.view.structure.subj(x) if x in s.view.structure.units else None
    reasons = []
    if s.h.chain.halt is not None:
        reasons.append(f"INTEGRITY_HALT from position {s.h.chain.halt}")
    from .s3 import Consequences

    corrupt = Consequences(w.d).corrupt_from  # §5.7's halt from a corrupt entry (gate-lift plan R116; L7b finding 6)
    if corrupt is not None:
        reasons.append(f"INTEGRITY_HALT from position {corrupt}: a corrupt entry")
    if subject is not None:
        key = triple_key(*s.subject_triple(subject))
        for c in s.targeting.get(key, []):
            record = s.record(c)
            if record["kind"] == "CHALLENGE" and s.open(c):
                reasons.append(f"open {'blocking ' if record['fields']['blocking'] else ''}challenge {c}")
        if subject in s.s0.affected_subjects:
            reasons.append("quarantined structure")
        reasons += [f"under QUARANTINE disposition {rid}" for rid in w.d.quarantines(subject)]
        if not s.s0.well_formed(subject):
            reasons += [f"{d.code}: {d.detail}" for d in s.s0.defects if d.unit == subject]
        for r in w.d.acceptances(subject):
            if not s.cont(r):
                reasons.append(f"acceptance {r} withheld by a loss boundary")
        reasons += _provisional_reliance(w, subject)
    return {"unit": x, "status": status(w, x), "reasons": reasons}


def _provisional_reliance(w: Any, subject: str) -> list[str]:
    """A21's inspectability (catalogue §5.5; SD-313's default): which subject's missing acceptance makes ``subject``
    provisional. Only where A21 is in force (A19's activation; elsewhere no ``reliance`` exists and the S2 solve is
    not asked for) and only when ``valid(subject) == P``. First the subject's own line, when ``j₀`` joins its
    validity, with term (3)'s status records in ledger order. Then one line per A21 subject reached through the nodes
    that carry the ``P`` at this state's values: ``Support.carrying_support`` for a subject (members at ``P``,
    required judgments, eligible gate decisions, assessments and disposition judgments at ``P`` in a term or ``qual``
    at ``P``) and ``Support.carrying_premises`` for a record (``record`` entries, equivalence hops, ``validity``
    subjects and execution reads at ``P``). A node at ``T`` or ``F`` carries nothing and is not read. The walk passes
    through every subject and record at ``P``, A21 subjects included (``j₀``'s own factors can carry another A21
    subject's ``P``). Each line names the A21 subject reached and, for term (3), its status records. The lines are
    deduplicated and sorted by subject unit id, so the order depends on no ledger, basis or walk order (signed gate
    cores embed it). Last, one ``BUDGET_STOP_LINE`` per unit, sorted, whose equivalence search stopped at its step
    budget (a ``BUDGET_STOP`` node from ``Support.carrying_equivalences``): the lines then name only subjects reached
    through certified hops and claim no completeness (detailing §11 item 16, SD-315). Every search of
    this call shares one ``SearchBudget``, so the call spends at most ``EQUIVALENCE_STEP_BUDGET`` search steps
    whatever the number of entries it reads; the walk's order is fixed, so the same history gives the same lines."""

    if not a19(w.s):
        return []
    d = w.d
    if d.valid(subject) != P:
        return []
    out = []
    own = d.reliance(subject)
    if own is not None:
        out.append(f"no acting acceptance: provisional under A21 term ({own.term}){_status_records(own)}")
    reached: dict[str, Any] = {}
    seen: set[tuple[str, str]] = {("valid", subject)}
    stopped: set[str] = set()
    budget = SearchBudget()  # one step budget for every equivalence search of this query (§11 item 16, B1)
    # Breadth first, support in reading order and premises in basis order: the visit order is natural, and the sort
    # below alone fixes the output order (A21-I5 (i) reverses it to kill an unsorted walk).
    pending = deque(d.carrying_support(subject))
    while pending:
        node = pending.popleft()
        if node in seen:
            continue
        seen.add(node)
        kind, key = node
        if kind == BUDGET_STOP:
            stopped.add(key)
            continue
        if kind == "current":
            pending += d.carrying_premises(key, budget)
            continue
        reliance = d.reliance(key)
        if reliance is not None:  # no member of ACC(key) acts, and valid(key) == P: j0 carries it
            reached[key] = reliance
        pending += d.carrying_support(key)
    out += [f"provisional through {t}: no acting acceptance (A21 term ({reached[t].term})){_status_records(reached[t])}"
            for t in sorted(reached)]
    out += [BUDGET_STOP_LINE.format(unit) for unit in sorted(stopped)]
    return out


#: A-8's marker line (detailing §11 item 16, SC-A8-CYC): an equivalence search on ``unit`` stopped at
#: ``EQUIVALENCE_STEP_BUDGET``, so the lines above may omit a subject reached only through an uncertified hop.
BUDGET_STOP_LINE = ("attribution incomplete: the equivalence search on {} stopped at its step budget; only hops found "
                    "on a path that visits no revision twice are followed")


def _status_records(reliance: Any) -> str:
    return f"; status records {', '.join(reliance.records)}" if reliance.records else ""


def stale(w: Any, x: str) -> dict[str, Any]:
    """Why ``x``'s acceptances are not current: each basis entry that no longer holds (§16.2)."""

    s, d = w.s, w.d
    subject = s.view.structure.subj(x) if x in s.view.structure.units else None
    entries = []
    for kind in ("ACCEPTANCE", "LEGACY_ACCEPTANCE"):
        for rid in s.of_kind(kind):
            if subject is None or s.record(rid)["target"].get("subject") != subject:
                continue
            for e in s.record(rid)["basis"]:
                value = d.sat(e, w._value, rid)
                if value < T:
                    entries.append({"record": rid, "entry": e, "sat": _VALUE[value]})
    return {"unit": x, "status": status(w, x), "failing_entries": entries}


def impact(w: Any, workspace: Tree) -> dict[str, Any]:
    """The derived impact set of a workspace: its effect-keyed write set against the state, and every unit
    depending on those through any relation class (§16.2, §5.8)."""

    candidate = TreeView(workspace, w.s.view.structure, w.s.h.manifest_path)
    writes = sorted(write_set(w.s.view, candidate))
    relations = _relations(w, frozenset(CLASSES))
    reached, frontier = set(), list(writes)
    while frontier:
        unit = frontier.pop()
        for r in relations:
            if r.object == unit and r.subject not in reached and r.subject not in writes:
                reached.add(r.subject)
                frontier.append(r.subject)
    out = {"write_set": writes, "impacted": [_item(w, u, ADJACENT) for u in sorted(reached)]}
    facts = w.s.pem.facts
    if facts is not None and facts.base is not None:
        # §16.11 (e): "a candidate that would make a binding stale lists it ... in impact(diff)" (gate-lift L2d);
        # absent where the reader derives no PEM fact (C3; S-10 §O-9), so those answers are unchanged
        from .pem import Bindings

        out["memory_bindings"] = Bindings.of(w.d).would_stale(candidate)
    return out


def lineage(w: Any, unit: str) -> list[str]:
    """``unit`` and its predecessors (§1.11): former names folded over every admitted structure (``renamed_from``,
    so a removed declaration keeps its lineage) and ``SUPERSEDES``/``REPLACES`` predecessors, transitively."""

    edges = lineage_edges(w.s)
    names, frontier = {unit}, [unit]
    while frontier:
        for previous in edges.get(frontier.pop(), ()):
            if previous not in names:
                names.add(previous)
                frontier.append(previous)
    return sorted(names)


def lineage_edges(state, evaluated: TreeView | None = None) -> dict[str, set[str]]:
    """Fold admitted names through the prefix and read predecessor relations in the selected view (§1.11)."""

    view = state.view if evaluated is None else evaluated
    own_view = view is state.view
    if own_view and "_lineage_edges" in state.__dict__:
        return state.__dict__["_lineage_edges"]
    edges: dict[str, set[str]] = {}
    for k in range(state.n + 1):
        for name, decl in state.h.view(k).structure.units.items():
            for former in decl.renamed_from:
                edges.setdefault(name, set()).add(former)
    facts = state.s0 if own_view else StructureFacts(view, manifest_decl(view))
    for relation in facts.relations:
        if relation.type in ("SUPERSEDES", "REPLACES"):
            edges.setdefault(relation.subject, set()).add(relation.object)
    if own_view:
        state.__dict__["_lineage_edges"] = edges
    return edges


def content_at(w: Any, unit: str, rev: str) -> bytes | None:
    """The exact bytes of revision ``rev`` of ``unit`` from the admitted history, latest position first; None
    when no admitted state holds that revision (§16.3 (3): governing content at the basis revisions)."""

    for k in range(w.s.n, -1, -1):
        view = w.s.h.view(k)
        if unit in view.structure.units and view.rev(unit) == rev:
            region = view.regions.get(unit)
            if not region:
                return None
            return b"".join(view.tree[sp.path].data[sp.start:sp.end] for sp in region)
    return None


def locate(w: Any, locator: str) -> dict[str, Any]:
    """§1.11 resolution of a locator ``unit[@rev][#name]``: the unit's region and current revision, whether the
    named revision is current, and the named anchor or heading inside it. A former name resolves to the one
    current unit whose lineage holds it."""

    unit, _, name = locator.partition("#")
    unit, _, rev = unit.partition("@")
    view = w.s.view
    via = None
    if unit not in view.structure.units:
        heirs = sorted(u for u in view.structure.units if unit in lineage(w, u))
        if len(heirs) != 1:
            reason = f"{unit} is not a unit" if not heirs else f"{unit} is a former name of {', '.join(heirs)}"
            return {"locator": locator, "resolved": False, "reason": reason}
        via, unit = unit, heirs[0]
    region = view.regions.get(unit)
    out: dict[str, Any] = {"locator": locator, "unit": unit, "rev": view.rev(unit),
                           "current": (rev == view.rev(unit)) if rev else True,
                           "region": [[sp.path, sp.start, sp.end] for sp in region] if region else None}
    if name and region:
        spans = [sp for r in region for sp in named_spans(r.path, view.tree[r.path].data, r, name)]
        out["named"] = [[sp.path, sp.start, sp.end] for sp in spans]
    if via is not None:
        out["former_name"] = via
        out["current"] = not rev  # a revision named under a former name is not the current unit's
    out["resolved"] = region is not ABSENT and (not name or len(out.get("named", [])) == 1)
    return out


def tensions(w: Any, authority: str) -> list[dict[str, Any]]:
    """In-repository ``CHALLENGES`` relations and recorded challenges bound to the authority's identity, its
    earlier revisions and predecessors (§16.2); native homes are listed as searchable elsewhere."""

    s = w.s
    names = set(lineage(w, authority))
    out = []
    for r in s.s0.relations:
        if r.type == "CHALLENGES" and r.object in names:
            out.append({"source": "relation", "unit": r.subject, "attributes": dict(getattr(r, "attrs", {}) or {}),
                        "label": EVIDENTIAL})
    for c in s.of_kind("CHALLENGE"):
        target = s.record(c)["target"]
        bound = target.get("subject") if isinstance(target, dict) else None
        if bound in names:
            out.append({"source": "challenge", "record": c, "rev": target.get("rev"), "open": s.open(c),
                        "asserter": s.record(c)["actor"], "label": EVIDENTIAL})
    # native homes (issue trackers, project evidence) are outside the ledger: listed with the identities to search
    out.append({"source": "native", "searchable_elsewhere": True, "identities": sorted(names), "label": EVIDENTIAL})
    return out


def history(w: Any, x: str) -> list[dict[str, Any]]:
    """The ledger history of ``x``: each position its revision changed and each record about it (§16.2);
    offered only on explicit request or when the PEM predicate fires (``HISTORICAL``)."""

    s = w.s
    out = []
    previous = None
    for k in range(s.n + 1):
        view = s.h.view(k)
        rev = view.rev(x) if x in view.structure.units else None
        if rev != previous:
            out.append({"position": k, "rev": rev, "label": HISTORICAL})
            previous = rev
    for rid, fact in sorted(s.records.items(), key=lambda item: (item[1].position, item[0])):
        target = fact.record["target"]
        if isinstance(target, dict) and (target.get("subject") == x or x in target.get("units", [])):
            out.append({"position": fact.position, "record": rid, "kind": fact.record["kind"], "label": HISTORICAL})
    return sorted(out, key=lambda e: (e["position"], e.get("record", "")))


def memory(w: Any, x: str, *terms: str) -> dict[str, Any]:
    """PEM facts bearing on ``x`` (§16.2; Manual §16.11; gate-lift L2c), answered on explicit request: the reader state
    and cause and the accepted publication's, its acceptance's and the overlay's identities. ``candidates``: for a
    derived obligation, its candidates as its brief reads them (its contract's ``memory.bind``; the given terms, else
    its ``memory.terms``; the units its brief carries as ``GOVERNING``); for a unit, those with ``x`` and, when ``x``
    is a subject, every unit of that subject as the governing units, no binding, and the given terms; None while the
    reader is ``UNREADABLE`` (§16.11 (g)). ``bindings``: the accepted publication's resolved owner bindings (§16.11
    (e)'s reverse impact) whose owner unit, or a composite it is part of, is among those units, each with its binding state, ``healthy``
    only when ``CURRENT``, and its reference position. Labeled ``HISTORICAL``; no lesson text (§16.11 (i)). Raises
    ``QueryError`` when ``x`` is neither an obligation derived here nor a unit; ``reader`` None, and nothing else,
    where the reader is unpinned or names no PEM root (C3; S-10 §O-9)."""

    from .pem import Bindings

    s = w.s
    facts = s.pem.facts
    out: dict[str, Any] = {"x": x, "label": HISTORICAL}
    obligation = next((o for o in w.obligations if o.id == x), None)
    structure = s.view.structure
    if obligation is None and x not in structure.units:
        raise QueryError(f"{x} is neither a derived obligation nor a unit at this head")
    if facts is None:
        out["reader"] = None  # the reader is unpinned or names no PEM root here: no PEM fact (C3; S-10 §O-9)
        return out
    out["reader"] = {"state": facts.state, "cause": facts.cause, "acceptance": facts.acceptance,
                     "publication": facts.publication, "overlay": facts.overlay, "foreign": facts.foreign}
    b = Bindings.of(w.d)
    if obligation is not None:
        work = w.briefing.work(obligation)
        contract = work.item.contract if work.item is not None else None
        bind = contract.memory_bind if contract is not None else ()
        terms = terms or (contract.memory_terms if contract is not None else ())
        governing = {u for u, _ in w.briefing.governing(obligation)}
    else:
        bind = ()
        governing = {x} | {u for u in structure.units if structure.subj(u) == x}
    candidates = b.candidates(bind, terms, governing)
    out["candidates"] = candidates.to_json() if candidates is not None else None
    out["bindings"] = [{"entry": eid, "owner": route.unit, "route": route.text, "binding_state": b.states[eid],
                        "healthy": b.states[eid] == "CURRENT", "reference": s.pem.reference(eid)}
                       for eid, route in b.owner_bound if route.bears_on(governing, structure)]
    return out


def search(w: Any, text: str) -> list[dict[str, Any]]:
    """A deterministic substring search over governed content; every hit is ``CANDIDATE`` (§16.2)."""

    view = w.s.view
    needle = text.encode("utf-8")
    hits = []
    for path in view.governed_paths:
        data = view.tree[path].data
        index = data.find(needle)
        if index >= 0:
            hits.append({"path": path, "offset": index, "owner": view.owner_of_line(path, index), "label": CANDIDATE})
    return hits


def changed(w: Any, since: int, units: list[str] | None = None) -> list[dict[str, Any]]:
    """Admitted changes since position ``since`` intersecting ``units`` (all units when none given) (§16.2)."""

    s = w.s
    out = []
    for k in range(max(since, 0) + 1, s.n + 1):
        before, after = s.h.view(k - 1), s.h.view(k)
        moved = sorted(u for u in after.structure.units
                       if (units is None or u in units) and (u not in before.structure.units or before.rev(u) != after.rev(u)))
        if moved:
            out.append({"position": k, "entry": s.h.chain.entries[k].digest, "units": moved})
    return out


def verify(w: Any, item_unit: str, workspace: Tree) -> dict[str, Any]:
    """Advisory pre-flight (§14.4): the pure templates of the item's contract on a workspace, labeled advisory;
    never a stand-in for the designated runner, and an agent's report of it is a finding, never evidence."""

    if item_unit not in w.s.plans.items:
        raise QueryError(f"{item_unit} is not an item of a plan in this state")
    rev = w.s.cur(item_unit)
    advisory = _Advisory(w, item_unit, rev, workspace)
    return {"advisory": True, "item": item_unit, "classes": sorted(advisory.classes), "view": advisory.view(),
            "note": "advisory pre-flight: runner checks are not executed and nothing here is evidence"}


class _Advisory:
    """Conformance of a workspace as if submitted against the item's current contract (no record, no frame)."""

    def __new__(cls, w: Any, item_unit: str, rev: str, workspace: Tree) -> Any:
        from .conformance import Conformance

        class Workspace(Conformance):
            @property
            def transformation(self) -> str | None:
                return None

            @property
            def frame(self) -> Any:
                return None

            @property
            def base_view(self) -> TreeView:
                return w.s.view

            @property
            def candidate_view(self) -> TreeView:
                return TreeView(workspace, w.s.view.structure, w.s.h.manifest_path)

            @property
            def has_candidate(self) -> bool:
                return True

            @property
            def changed_files(self) -> dict[str, tuple[bytes | None, bytes | None]]:
                base, cand = w.s.view.tree, workspace
                return {p: (base[p].data if p in base else None, cand[p].data if p in cand else None)
                        for p in sorted(set(base) | set(cand))
                        if (base[p].data if p in base else None) != (cand[p].data if p in cand else None)}

        instance = Workspace.__new__(Workspace)
        instance.w, instance.s, instance.d, instance.rid = w, w.s, w.d, ""
        instance.record = {"kind": "TASK_RESULT", "outcome": "PARTIAL", "target": {"task": "advisory"}, "frame": "ADMITTED",
                           "binding": {"item": {"unit": item_unit, "rev": rev}}, "fields": {"slots": {}}, "basis": []}
        return instance


# -- consulting another ledger (Manual §20.3; Phase G plan §3.7 8d, GR37, SD-128) -----------------------------


def consulted(support: Any, pin: Any, head: int) -> dict[str, str] | None:
    """The consulted ledger's triple a git pin names (GR37): at the latest position at or below ``head`` whose
    observed head is the pin's commit, the one effective subject whose region is exactly the pin's path (the whole
    file, or every governed file under a directory). ``None`` for any other pin, an unreached commit, or no or several
    such subjects. ``support`` is the consulted ledger's, derived by the caller from a chain it passed in (GR10)."""

    return _pin_reading(support, pin, head)[0]


def unconsulted_reason(support: Any, pin: Any, head: int) -> str | None:
    """Why :func:`consulted` names no triple for a git ``pin`` (gate-lift plan R169; R159's closed reasons, SD-187):
    ``COMMIT_NOT_HELD`` when no position at or below ``head`` observed the pin's commit; ``NO_SINGLE_SUBJECT`` when
    the path is absent or ungoverned at that commit, or zero or several subjects have exactly its region. ``None``
    when it names one, and for a pin without ``git``, which the Dispatcher never consults (GR37). A sibling of
    :func:`consulted`, whose return is unchanged."""

    return _pin_reading(support, pin, head)[1]


def _pin_reading(support: Any, pin: Any, head: int) -> tuple[dict[str, str] | None, str | None]:
    if not isinstance(pin, dict) or set(pin) != {"git", "commit", "path"}:
        return None, None
    h = support.s.h
    reached = [k for k in range(min(head, support.s.n) + 1) if h.head(k) == pin["commit"]]
    if not reached:
        return None, "COMMIT_NOT_HELD"
    view = h.view(reached[-1])
    path = pin["path"]
    if path in view.tree and view.governed(path):
        expected = [(path, 0, len(view.tree[path].data))]
    else:
        expected = sorted((p, 0, len(view.tree[p].data)) for p in view.tree if p.startswith(path + "/") and view.governed(p))
    if not expected:
        return None, "NO_SINGLE_SUBJECT"
    found = [u for u, unit in view.structure.units.items() if unit.subject and view.regions.get(u) not in (None, ABSENT)
             and sorted((s.path, s.start, s.end) for s in view.regions[u]) == expected]
    if len(found) != 1:
        return None, "NO_SINGLE_SUBJECT"
    return {"subject": found[0], "scope_id": view.scope_id(found[0]), "rev": view.rev(found[0])}, None


def imported_status(support: Any, triple: dict[str, str]) -> bool:
    """SD-128's reading on the consulted ledger's own derived state: some admitted passing ``ACCEPTANCE`` or
    ``LEGACY_ACCEPTANCE`` on exactly ``triple`` acts, is not superseded, not vetoed, and its own ``status1`` is not
    ``REVOKED``. A newer accepted revision does not undo it (§20.4)."""

    s = support.s
    return any(support.passing(rid) and s.record(rid)["target"] == triple and s.acts(rid) and not s.superseded(rid)
               and not support.j.vetoed(rid) and s.status1(rid) != "REVOKED"
               for rid in s.of_kind("ACCEPTANCE", "LEGACY_ACCEPTANCE"))


def newer_accepted(support: Any, of: dict[str, str]) -> dict[str, str] | None:
    """R175: the mapped subject's accepted current triple in this same qualified derivation, if different.

    This deliberately uses SD-128's acceptance predicate, not validity or the latest historical acceptance.
    Neither a replacement subject at the pinned path nor an unaccepted current tip supplies ``newer``.
    """

    s = support.s
    unit = s.view.structure.units.get(of["subject"])
    if unit is None or not unit.subject:
        return None
    current = dict(zip(("subject", "scope_id", "rev"), s.subject_triple(of["subject"])))
    return current if current != of and imported_status(support, current) else None


def external_pin(state: Any, subject: str) -> dict[str, str] | None:
    """The effective git-pinned EXTERNAL subject, or none (R173). No external reads."""

    unit = state.view.structure.units.get(subject)
    if unit is None or not unit.subject or state.view.structure.kind(subject) != "EXTERNAL":
        return None
    pins = [term.to_json() for term in unit.scope if term.is_pin]
    return pins[0] if len(pins) == 1 and "git" in pins[0] else None


def external(w: Any, subject: str) -> dict[str, Any] | None:
    """R173/R174/R179: one standing/latest reader and the facts both mechanical work and briefs consume.

    Standing reads base (including visibly provisional observations), not an outcome-specific pass. Latest
    includes UNQUALIFIED, which can retire an advisory without superseding an older imported acceptance.
    The age is local admitted positions, inclusive; it applies independently of the latest outcome.
    """

    s, d = w.s, w.d
    pin = external_pin(s, subject)
    if pin is None:
        return None
    target = dict(zip(("subject", "scope_id", "rev"), s.subject_triple(subject)))
    standing = sorted((rid for rid in s.of_kind("EXTERNAL_CONSULTATION")
                       if s.record(rid)["target"] == target and d.base(rid) > F),
                      key=lambda rid: (s.position_of(rid), rid))
    consultations = [{"record": rid, "position": s.position_of(rid), "outcome": s.record(rid)["outcome"],
                      "base": _VALUE[d.base(rid)], **s.record(rid)["fields"]} for rid in standing]
    latest = consultations[-1] if consultations else None
    after = s.policy.reconsult_after
    triggers = []
    if latest is None:
        triggers.append("NO_STANDING_CONSULTATION")
    else:
        if latest["outcome"] == "UNQUALIFIED":
            triggers.append("UNQUALIFIED")
        if after is not None and s.n - latest["position"] >= after:
            triggers.append("POLICY_AGE")
    return {"subject": subject, "target": target, "pin": pin, "position": s.n, "reconsult_after": after,
            "consultations": consultations, "latest": latest, "triggers": triggers, "advisory": True}
