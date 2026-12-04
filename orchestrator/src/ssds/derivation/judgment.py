"""Judgment disagreement: the one owner of reach, vetoes, relief and independence (Manual §5.10; catalogue §5.10).

Everything here reads only S0 and S1 facts, so ``base`` stays an S2 constant
and the support system stays monotone (§5.6).

Phase D scope: the subject- and name-keyed kinds (acceptance, subject-triple
review, gate decision, equivalence chains, completeness unions, product scope,
intake disposition), and plan acceptances: a rejection reaches by the content
meet of §5.10 (b)'s row (``plans.meet_key``) and is relieved on the exact judged
revisions, by a later passing judgment only (gate-lift plan R130, R131; SD-184,
SD-185). Judgments about work, whose reach and independence read ``W`` (§5.10 (b)),
are added with frames.
"""

from __future__ import annotations

import json

from dataclasses import dataclass
from functools import cached_property, lru_cache
from typing import Any

from ssds.content import GOVERNED_KEY, RESIDUAL_SUFFIX, UNCLASSIFIED
from ssds.ledger.read import CUTOVER_RULESET, MODE_INHERITANCE_SYSTEMS, TARGET_TYPES, submits

from .frames import Frame, Transformation, frame_at, transformation_of
from .outcomes import ADVERSE, PASSING, adverse, covers, passing
from .context import _issue_position, derived_context, item_context
from .reading import is_reading
from .reading import read as read_reading
from .state import UNKNOWN, State, target_key, triple_key
from .plans import intersects
from .writescope import _unclassified_pieces, scope_on
from .writescope import _within as _within_write_scope

#: Kinds whose records carry an independence requirement (§5.10 (f)); machinery records never do.
REQUIREMENT = frozenset({"REVIEW", "CONFORMANCE", "ACCEPTANCE", "PLAN_ACCEPTANCE", "EQUIVALENCE", "COMPLETENESS",
                         "INTAKE_DISPOSITION", "IMMATERIALITY", "ADJUDICATION"})


def _delta_key(record: dict[str, Any]) -> tuple[str, str] | None:
    """The key of a record whose target is a quarantined delta ``{absorption, key}``, else ``None``."""

    target = record.get("target")
    if isinstance(target, dict) and set(target) == {"absorption", "key"} and isinstance(target["key"], list) \
            and len(target["key"]) == 2:
        return target["key"][0], target["key"][1]
    return None


def plan_judged(target: Any) -> tuple[Any, tuple[tuple[Any, Any], ...]]:
    """What a plan acceptance judged, or what a ``PLAN_ACCEPT`` asks (§5.10 (b)'s target): the Objective revision and
    the set of item revisions, from a record's ``fields`` or an obligation's target (gate-lift plan R131)."""

    target = target if isinstance(target, dict) else {}
    objective = target.get("objective") if isinstance(target.get("objective"), dict) else {}
    items = {(i.get("unit"), i.get("rev")) for i in target.get("items") or [] if isinstance(i, dict)}
    return (objective.get("unit"), objective.get("rev")), tuple(sorted(items, key=json.dumps))


def is_work(record: dict[str, Any]) -> bool:
    """A judgment about work: a transformation's review or conformance, or an integrated-result review."""

    return record["kind"] in ("REVIEW", "CONFORMANCE") and ("transformation" in record["target"]
                                                             or "integrated" in record["target"])



def _scope_units(head: Any, view: Any, work: set[str], entries: Any | None,
                 changes: dict[str, list[tuple[Any, Any]]] | None = None) -> set[str]:
    """The units of ``work`` inside a work target's scope (§5.10 (b)), declared in ``view``, the state ``W`` reads.

    "Inside" is the one write-scope owner's rule (``writescope``): a unit lies within the scope when its region is
    contained in the entries' byte regions on both sides, so a unit is inside whether the scope names it, a file
    holding it or a prefix above it (F-S24b: raw entries dropped a unit covered only by a path entry, and with it
    its authors). A scope naming a composite holds its members; one naming a member does not hold the composite.
    A unit with a region in neither view (one the work deleted) is inside when it lay within the scope at a change
    of the work that changed it (``changes``: unit to its changes' ``(before, after)`` views), by the same rule
    (same-family check of b6cf8417, B2).

    ``ssds.unclassified`` is inside only when the scope names it. Its region is every unowned byte, so as a piece of
    ``W`` it would bring in unrelated content and make every reach depend on it; the Manual does not say how it
    enters ``W`` (SC-F1). Its producers are counted by ``_unpieced_makers`` instead. ``None`` (no scope) means every
    unit; an empty scope holds none."""

    units = view.structure.units
    if entries is None:
        return {u for u in work if u in units}
    named = set(entries)

    def inside(u: str) -> bool:
        if u in named:
            return True
        if u == UNCLASSIFIED:
            return False
        if view.regions.get(u) or head.regions.get(u):
            return _within_write_scope(head, view, u, entries)
        return any(_within_write_scope(b, a, u, entries) for b, a in (changes or {}).get(u, ()))

    return {u for u in work if u in units and inside(u)}


def _unowned_touches(before: Any, after: Any, entries: Any | None) -> bool:
    """A change of unowned content touches the scope: some changed file's unowned bytes meet the scope's byte
    regions on either side (SC-F1's interim). This is the fail-closed reading for authorship, not the write-scope
    owner's permission test, which asks that every changed piece lie inside (recheck of 5c9376f6, B1r). A change of
    unowned declarations alone, with no byte moved, is read as the write-scope owner reads it."""

    if entries is None or UNCLASSIFIED in set(entries):
        return True
    old, new = before.unclassified_owned, after.unclassified_owned
    changed = {p for p in set(old) | set(new) if old.get(p) != new.get(p)}
    if not changed:
        return _within_write_scope(before, after, UNCLASSIFIED, entries)
    for view, other in ((before, after), (after, before)):
        scope, pieces = scope_on(view, other, entries), _unclassified_pieces(view)
        if any(intersects(view, scope, a[1], a[2], a[3]) for path in changed for a in pieces.get(path, ())):
            return True
    return False


def _undeclared_touches(before: Any, after: Any, unit: str, entries: Any | None) -> bool:
    """A change that removed ``unit``'s declaration touches the scope: the scope names it, or its region before the
    change, or a file its declaration names, meets the scope (rechecks of 5c9376f6, B2u, and of 304d7537, R1: a unit
    whose file an earlier change deleted has an empty region). The unit is no piece of ``W``, as before, since the
    judged state does not declare it; whether its removal is "a unit ... the work has changed" (§5.10 (b)) is the
    Manual's reading to settle, so its makers are counted meanwhile, failing closed."""

    if entries is None or unit in set(entries):
        return True
    scope = scope_on(before, after, entries)
    spans = [(span.path, span.start, span.end) for span in before.regions.get(unit) or ()]
    spans += [(term.file, 0, 0) for term in before.structure.units[unit].scope if term.file]
    return any(intersects(before, scope, *span) for span in spans)


def _undeclared_kept(before: Any, after: Any, unit: str, entries: Any | None) -> bool:
    """A unit whose declaration a change removed while some of its state before the change survives within the
    scope, so that, when the work wrote it, its producers before the change remain authors of ``W``. Its state
    survives file by file (rechecks of 304d7537, R2; of 02dfdbe9, B1; of 7cd1d124, B1v):
    - its bytes that stay in the tree, as unowned content;
    - a declared file an earlier change already deleted, since that deletion still stands.
    Bytes the change itself deletes do not survive: for them only its remover counts. Content the work never changed
    is not judged (§5.10 (b))."""

    spans = [(span.path, span.start, span.end) for span in before.regions.get(unit) or () if span.path in after.tree]
    spans += [(term.file, 0, 0) for term in before.structure.units[unit].scope
              if term.file and term.file not in before.tree]
    if not spans:
        return False
    if entries is None or unit in set(entries):
        return True
    scope = scope_on(before, after, entries)
    return any(intersects(before, scope, *span) for span in spans)


def _undeclared(before: Any, after: Any) -> list[str]:
    return sorted(u for u in before.structure.units if u not in after.structure.units)


def _split(view: Any, units: Any) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The units with a region in ``view``, and those without one (a unit the work deleted, or one whose terms
    resolve to nothing there)."""

    present = tuple(u for u in sorted(units) if u in view.structure.units and view.regions.get(u))
    return present, tuple(u for u in sorted(units) if u not in present)


def _region(view: Any, units: tuple[str, ...]) -> tuple[Any, ...]:
    """The coalesced union of ``units``' regions in ``view`` (each has one there), empty for no unit."""

    return tuple(view.region_union(units) or ()) if units else ()


def _owner_runs(view: Any, region: tuple[Any, ...]) -> tuple[tuple[str, Any, Any, bytes], ...]:
    """The content of ``region`` in ``view``, per path in tree order, as runs of one innermost owner's kind and domain
    (a residual part read as its composite; an uncovered byte has neither), each with its bytes in the §1.5
    representation (``TreeView.owned_pieces``).

    Pieces that normalize to nothing (anchor lines) are dropped, and adjacent runs of one path, kind and domain are
    coalesced, across the region's span boundaries too. A path with no bytes at all (a byteless file's coverage) keeps
    its owner as one empty run. Its callers fix what a byte is: one region on one tree (offsets), or one term's
    resolution, whose bytes are in that term's content order (``_term_runs``)."""

    out: list[tuple[str, Any, Any, bytes]] = []
    first: dict[str, tuple[str, Any, Any, bytes]] = {}
    for _, path, owner, data in view.owned_pieces(region):
        unit = owner[:-len(RESIDUAL_SUFFIX)] if owner.endswith(RESIDUAL_SUFFIX) else owner
        known = unit in view.structure.units
        kind = view.structure.kind(unit) if known else None
        domain = view.structure.domain(unit) if known else None
        first.setdefault(path, (path, kind, domain, b""))
        if not data:
            continue
        if out and out[-1][:3] == (path, kind, domain):
            out[-1] = (path, kind, domain, out[-1][3] + data)
        else:
            out.append((path, kind, domain, data))
    covered = {run[0] for run in out}
    return tuple(sorted(out + [run for path, run in first.items() if path not in covered], key=lambda r: r[0]))


def _term_runs(view: Any, units: tuple[str, ...]) -> tuple[tuple[str, int | None, Any], ...]:
    """The owner runs of each judged unit's content, keyed as its content identity is (Manual §1.5): per term of the
    unit, in its declared term order, over that term's resolution (``TreeView.term_resolutions``, the regions its
    ``cid`` hashes). ``ssds.unclassified``, whose identity is the bytes it owns per path (``TreeView.content``), keeps
    that one reading.

    Read in two trees under one structure, after check 1 has found every unit's revision equal, each term's content is
    the same bytes in the same order in both. So equal runs say exactly that every byte at each position of each
    judged term's content keeps its innermost owner's kind and domain. Where the term or the bytes sit in the file is
    no part of it: a head that reorders judged sections, or adds or removes other bytes between them, changes nothing
    here (checks B3 of ``08f9ab98`` and B4 of ``028ac28a``)."""

    out: list[tuple[str, int | None, Any]] = []
    for unit in sorted(units):
        if unit == UNCLASSIFIED:
            out.append((unit, None, _owner_runs(view, tuple(view.regions.get(unit) or ()))))
            continue
        for index, region in enumerate(view.term_resolutions.get(unit, ())):
            out.append((unit, index, _owner_runs(view, tuple(region or ()))))
    return tuple(out)


def _kinds(view: Any, units: tuple[str, ...]) -> tuple[tuple[Any, Any], ...]:
    found = [(view.structure.kind(u), view.structure.domain(u)) if u in view.structure.units else (None, None)
             for u in units]
    return tuple(sorted(found, key=repr))


class Judgments:
    def __init__(self, state: State) -> None:
        self.s = state

    # -- asserting and standing (S0/S1) ------------------------------------------------------

    def asserts(self, rid: str) -> bool:
        s = self.s
        return (s.acts(rid) and not s.superseded(rid) and s.status1(rid) not in ("REVOKED", "BLOCKED")
                and s.cont(rid) and s.tgt(rid) and not self.nonind(rid))

    def stands(self, rid: str) -> bool:
        """A disposing record stands: acts, unsuperseded, CLEAR, held and independent."""

        s = self.s
        return s.acts(rid) and not s.superseded(rid) and s.status1(rid) == "CLEAR" and s.cont(rid) and not self.nonind(rid)

    @lru_cache(maxsize=None)  # noqa: B019
    def stands_adverse(self, rid: str) -> bool:
        """``stands⁻``: no standing supersession chain (routes 1-2) and no upheld challenge (route 4)."""

        s = self.s
        frontier, seen = list(s.supersessions.get(rid, [])), set()
        while frontier:
            d = frontier.pop()
            if d in seen:
                continue
            seen.add(d)
            if self.stands(d):
                return False
            frontier.extend(s.supersessions.get(d, []))
        return self.upheld(rid) is None

    def upheld(self, rid: str) -> str | None:
        """The standing adjudication upholding a challenge of ``rid`` (route 4: in force, continuous, uncontested), if
        any: the record is revoked by it."""

        s = self.s
        for c in s.targeting.get(rid, []):
            if s.record(c)["kind"] != "CHALLENGE":
                continue
            for a in s.targeting.get(c, []):
                record = s.record(a)
                if record["kind"] == "ADJUDICATION" and record["outcome"] == "UPHELD" and s.in_force(a) \
                        and s.cont(a) and not self.contested(a):
                    return a
        return None

    def contested(self, rid: str) -> bool:
        s = self.s
        return any(s.record(c)["kind"] == "CHALLENGE" and s.record(c)["fields"]["blocking"] and s.open(c)
                   for c in s.targeting.get(rid, []))

    # -- reach (§5.10 (c)) ----------------------------------------------------------------------

    @cached_property
    def adverse_by_kind(self) -> dict[str, list[str]]:
        out: dict[str, list[str]] = {}
        for rid, fact in self.s.records.items():
            if adverse(fact.record):
                out.setdefault(fact.record["kind"], []).append(rid)
        return out

    def same(self, adverse_id: str, rid: str) -> bool:
        a, z = self.s.record(adverse_id), self.s.record(rid)
        kind = a["kind"]
        if kind != z["kind"]:
            return False
        if is_work(a) or is_work(z):
            return self.same_work(adverse_id, rid)
        if kind in ("ACCEPTANCE", "REVIEW", "PRODUCT_SCOPE_ACCEPTANCE", "INTAKE_DISPOSITION"):
            return a["target"] == z["target"]
        if kind == "GATE_DECISION":
            return (a["target"]["gate"], a["target"]["subject"]) == (z["target"]["gate"], z["target"]["subject"])
        if kind == "EQUIVALENCE":
            return self._on_chain(a, rid)
        if kind == "COMPLETENESS":
            return self._needed_in_union(a, rid)
        if kind == "PLAN_ACCEPTANCE":
            return bool(self.plan_reached(a["fields"], z["fields"]))
        return False

    def plan_reached(self, denied: Any, claimed: Any) -> list[dict[str, Any]]:
        """The item revisions of ``claimed`` (a plan acceptance's ``fields`` or a ``PLAN_ACCEPT`` target) that a
        rejection judging ``denied`` reaches (§5.10 (b)'s row, §13.4; gate-lift plan R130; SD-186): those with a
        common tightening of a revision it names, a pairwise test (``PlanFacts.meets``: an equal ``meet_key`` and
        compatible memory bindings), each read under its own side's Objective revision, across items and plans. A
        revision either side cannot resolve reaches by its exact ``(unit, rev)`` only: that narrows the reach, harmless
        only because an unparseable item is never issuable."""

        plans, out = self.s.plans, []
        named = [(d["unit"], d["rev"], plans.meet(d["unit"], d["rev"], denied.get("objective")))
                 for d in denied.get("items") or []]
        for c in claimed.get("items") or []:
            meet = plans.meet(c["unit"], c["rev"], claimed.get("objective"))
            if any(plans.meets(meet, m) if meet is not None and m is not None else (unit, rev) == (c["unit"], c["rev"])
                   for unit, rev, m in named):
                out.append({"unit": c["unit"], "rev": c["rev"]})
        return out

    def reaches_target(self, adverse_id: str, kind: str, target: Any) -> bool:
        """Whether an adverse judgment's reach includes ``target`` asked of a judgment of ``kind`` (§5.10 (c)),
        before any answer to it exists: the reach a brief's carried objections follow (§16.5)."""

        a = self.s.record(adverse_id)
        if a["kind"] != kind or not isinstance(target, dict):
            return False
        if is_work(a) or (kind in ("REVIEW", "CONFORMANCE") and ("transformation" in target or "integrated" in target)):
            judged = self.judged_content(adverse_id)
            if not judged or not is_work(a) or not ("transformation" in target or "integrated" in target):
                return a["target"] == target
            return judged <= self._target_work(json.dumps(target, sort_keys=True))[0]
        if kind in ("ACCEPTANCE", "REVIEW", "PRODUCT_SCOPE_ACCEPTANCE", "INTAKE_DISPOSITION"):
            return a["target"] == target
        if kind == "GATE_DECISION":
            return (a["target"]["gate"], a["target"]["subject"]) == (target.get("gate"), target.get("subject"))
        if kind == "PLAN_ACCEPTANCE":
            return bool(self.plan_reached(a["fields"], target))
        return False

    def same_work(self, adverse_id: str, rid: str) -> bool:
        """``z`` is reached when ``W(z)`` contains a nonempty ``W(j⁻)`` at the same content (§5.10 (c))."""

        a, z = self.s.record(adverse_id), self.s.record(rid)
        if not (is_work(a) and is_work(z)):
            return a["target"] == z["target"]
        judged = self.judged_content(adverse_id)
        if not judged:
            return a["target"] == z["target"]
        return judged <= self.judged_content(rid)

    def _on_chain(self, a: dict[str, Any], rid: str) -> bool:
        """``z`` lies on a chain of asserting equivalences joining ``a``'s two revisions, read either way."""

        unit, cls = a["target"]["unit"], a["target"]["class"]
        edges: dict[str, list[tuple[str, str]]] = {}
        for q in self.s.of_kind("EQUIVALENCE"):
            t = self.s.record(q)["target"]
            if t["unit"] != unit or not passing(self.s.record(q)) or not (covers(t["class"], cls) or t["class"] == cls):
                continue
            if q != rid and not self.asserts(q):
                continue
            edges.setdefault(t["from"], []).append((t["to"], q))
            edges.setdefault(t["to"], []).append((t["from"], q))
        goal = a["target"]["to"]
        stack: list[tuple[str, frozenset[str], bool]] = [(a["target"]["from"], frozenset({a["target"]["from"]}), False)]
        while stack:  # simple paths only: no revision visited twice
            node, visited, used = stack.pop()
            if node == goal:
                if used:
                    return True
                continue
            for nxt, q in edges.get(node, ()):
                if nxt not in visited:
                    stack.append((nxt, visited | {nxt}, used or q == rid))
        return False

    def _member_revisions(self, rid: str) -> dict[str, str]:
        return {e["target"]["unit"]: e["target"]["rev"] for e in self.s.record(rid)["basis"] if e["mode"] == "content"}

    def _needed_in_union(self, a: dict[str, Any], rid: str) -> bool:
        """``z`` is needed in some union of asserting judgments covering ``a``'s scope, at the same member revisions."""

        scope, classes = set(a["target"]["scope"]), a["target"]["classes"]
        adverse_revs = self._member_revisions(a["id"])
        z = self.s.record(rid)["target"]

        def compatible(q: str) -> bool:
            t = self.s.record(q)["target"]
            revs = self._member_revisions(q)
            return t["classes"] == classes and set(t["scope"]) <= scope and \
                all(adverse_revs.get(u, r) == r for u, r in revs.items() if u in scope)

        if not compatible(rid):
            return False
        others = [set(self.s.record(q)["target"]["scope"]) for q in self.s.of_kind("COMPLETENESS")
                  if q != rid and passing(self.s.record(q)) and compatible(q) and self.asserts(q)]
        mine = set(z["scope"])
        for x in mine:
            without_x = set().union(*[o for o in others if x not in o]) if others else set()
            if scope <= mine | without_x:
                return True
        return False

    @lru_cache(maxsize=None)  # noqa: B019
    def vetoed(self, rid: str) -> bool:
        z = self.s.record(rid)
        if not passing(z):
            return False
        for adverse_id in self.adverse_by_kind.get(z["kind"], []):
            if self.same(adverse_id, rid) and self.stands_adverse(adverse_id) and not self.relieved(adverse_id, rid):
                return True
        return False

    def relieved(self, adverse_id: str, rid: str) -> bool:
        """Route 3: the adverse judgment's author's or the owner's passing judgment on ``z``'s exact target: for a
        plan acceptance, the revisions ``z`` judged, its ``fields`` (gate-lift plan R131)."""

        z = self.s.record(rid)
        return self.relieved_on(adverse_id, z["fields"] if z["kind"] == "PLAN_ACCEPTANCE" else z["target"])

    def relieved_on(self, adverse_id: str, target: Any) -> bool:
        """Route 3 on a target: the adverse judgment's author's or the owner's standing passing judgment on exactly
        ``target`` (``relieved``'s one rule, read before any answer to an obligation exists). For a plan acceptance
        the target is the judged Objective revision and set of item revisions (``plan_judged``: a record's ``fields``,
        or a ``PLAN_ACCEPT``'s target; R131, SD-184), and relief counts only from a judgment admitted at a later
        position than the rejection (SD-185): an earlier acceptance, its author's included, never relieves it, and
        one at the rejection's own position is not later."""

        a = self.s.record(adverse_id)
        if not (is_work(a) or a["kind"] == "PLAN_ACCEPTANCE"):
            return False
        plan = a["kind"] == "PLAN_ACCEPTANCE"
        judged = plan_judged(target) if plan else None
        owner = self.owner(a)
        for y in self.s.of_kind(a["kind"]):
            record = self.s.record(y)
            on = (plan_judged(record["fields"]) == judged and self.s.position_of(y) > self.s.position_of(adverse_id)
                  if plan else record["target"] == target)
            if passing(record) and on and record["actor"] in (a["actor"], owner) and self.stands(y):
                return True
        return False

    def standing_rejections(self, o: Any) -> list[str]:
        """The standing, unrelieved rejections a ``PLAN_ACCEPT`` obligation's answer would meet (§5.10 (c), (d)):
        each adverse ``PLAN_ACCEPTANCE`` whose reach includes ``o``'s target (``reaches_target``), standing
        (``stands_adverse``), not relieved on ``o``'s exact target (``relieved_on``). The veto owner's own reading,
        whether or not any answer to ``o`` exists (gate-lift plan R129, R131; Codex K2)."""

        return [r for r in self.adverse_by_kind.get("PLAN_ACCEPTANCE", [])
                if self.reaches_target(r, "PLAN_ACCEPTANCE", o.target) and self.stands_adverse(r)
                and not self.relieved_on(r, o.target)]

    def owner(self, record: dict[str, Any], at: int | None = None) -> str | None:
        """The actor policy names to adjudicate disagreements in the target's domain (§5.10 (e)); none for a delta
        no unit of admitted structure holds (reading GR26). Read in this state (``at`` None: Phase G 4c's reading,
        authorization's ``trial.j.owner`` at the head), or as the ledger knew it at admitted position ``at``: the
        structure and policy in force there (gate-lift plan R141, the upholding's owner at the disposition's own
        admission position)."""

        if at is not None and not (at == self.s.n and self.s.frame is None):
            cache = self.s.h.__dict__.setdefault("_judgments_at", {})  # a function of the prefix to ``at``
            if at not in cache:
                cache[at] = Judgments(State(self.s.h, at))
            return cache[at].owner(record)
        if self.unowned(record):
            return None
        return self.s.policy.get(self.domain_of(record), "owner", None)

    def upholding(self, absorb: str) -> str | None:
        """GR26's upholding of an ``ABSORB`` (gate-lift plan R141 (i); ``test_phase_g_step4``'s
        ``test_upheld_the_owners_adverse_disposition_supersedes_the_absorb``): the first acting ``INTAKE_DISPOSITION``,
        adverse on the same delta, naming ``absorb`` in its ``supersedes``, whose actor was the owner of the delta's
        unit at the disposition's own admission position (``owner(record, at)``, as Admission authorized it), and that
        stands as an adverse judgment stands (``stands_adverse``, §5.10 (d)): by existence, so an open blocking
        challenge does not end it, while an upheld challenge or a standing supersession does. The ``ABSORB`` author's
        own reassessment qualifies only when that author was the owner. None when no such record stands."""

        s = self.s
        if absorb not in s.records:
            return None
        target = s.record(absorb)["target"]
        for rid in sorted(s.of_kind("INTAKE_DISPOSITION"), key=lambda r: (s.position_of(r), r)):
            record = s.record(rid)
            if record["outcome"] == "ABSORB" or record["target"] != target \
                    or absorb not in (record.get("supersedes") or []) or not s.acts(rid):
                continue
            owner = self.owner(record, s.position_of(rid))
            if owner is not None and record["actor"] == owner and self.stands_adverse(rid):
                return rid
        return None

    def unowned(self, record: dict[str, Any]) -> bool:
        """A record on a delta with no domain (the governed key, a unit admitted structure does not hold, or one
        whose kind has no domain): no owner or adjudicators, never a policy's ``[domains.""]`` table (reading GR26,
        SD-117). A foreign change's disposition, S-2's unit-less ``{absorption}`` target, has none either (gate-lift
        plan R161): its owner, routes, upholding and supersession authority all see no owner."""

        if TARGET_TYPES["absorption"](record.get("target")) or TARGET_TYPES["offer"](record.get("target")):
            return True  # R161: SD-117's rule for S-2's target
        return _delta_key(record) is not None and self.domain_of(record) is None

    def domain_of(self, record: dict[str, Any]) -> str | None:
        """The domain whose policy owns the record's disagreements: of what it judged (§5.10 (e))."""

        if record["kind"] == "REVIEW" and is_work(record) and record["id"] in self.s.records \
                and not self.judged_content(record["id"]):
            domain = self._empty_review_domain(record)
            if domain is not None:
                return domain  # SD-248: empty W inherits the obligation's plan domain, never [domains.""]
        structure = self.s.view.structure
        domains = {structure.domain(u) for u in self._policy_units(record) if u in structure.units}
        return domains.pop() if len(domains) == 1 else None

    def _empty_review_domain(self, record: dict[str, Any]) -> str | None:
        """SD-248: resolve the producing obligation, without adding any content to its empty W."""

        from .workflow import Workflow

        target = record["target"]
        item = None
        if "transformation" in target:
            x = self.s.h.rebased(target["transformation"], self.s.n) or target["transformation"]
            results = self._submitting(x)
            if results:
                result = self.s.record(results[0])
                position = _issue_position(self.s, result, None)
                if position is not None:
                    w = Workflow.historical(self.s.h, position)
                    item = w.items.of((result.get("binding") or {}).get("obligation"))
        elif target.get("integrated") == "ITEM":
            position = self._position_of_state(target["at"])
            if position is not None:
                w = Workflow.historical(self.s.h, position)
                item = w.item_of_target(target)
        return w.s.view.structure.domain(item.plan) if item is not None else None

    def _policy_units(self, record: dict[str, Any]) -> list[str]:
        target = record["target"]
        units: list[str] = []
        key = _delta_key(record)
        if key is not None:  # a delta (u, f) judged structure of u (reading GR26)
            units = [] if key == GOVERNED_KEY else [key[0]]
        elif is_work(record):
            units = sorted(u for u, _ in self.judged_content(record["id"])) if record["id"] in self.s.records else []
            if not units and "transformation" in target:
                # Policy's existing no-scope fallback names no units; W selection separately stays unbounded.
                entries = list(self._context(target["transformation"])[0] or ())
                view = self.s.view
                units = sorted(set(entries) | _scope_units(view, view, set(view.structure.units), entries))
            if target.get("integrated") != "ITEM":  # an item-level review's units are its W's only (L9c-R3)
                units = units or list(target.get("scope", []))
        elif record["kind"] == "PLAN_ACCEPTANCE":
            units = [i["unit"] for i in record["fields"]["items"]]
        elif record["kind"] in ("EVIDENCE_ASSESSMENT", "IMMATERIALITY"):
            # every named failure's claim, never the first's only (re-check of 1baf2c77, note)
            assessments = [record["id"]] if record["kind"] == "EVIDENCE_ASSESSMENT" else list(target["records"] or [])
            for assessment in assessments:
                realization = self.s.record(assessment)["target"]["realization"] if assessment in self.s.records \
                    else None
                if realization in self.s.records:
                    units += [c["unit"] for c in self.s.record(realization)["target"]["claim"] if c["unit"] not in units]
        elif isinstance(target, dict):
            subject = target.get("subject")
            if isinstance(subject, dict):
                subject = subject.get("subject")
            units = [u for u in (subject or target.get("unit"),) if u]
        return units

    def judged_units(self, record: dict[str, Any]) -> list[str]:
        """Every unit the record judged, for the chain class: the union over everything it judged (reviews
        799d1ba and c5a6457 B4), never its first piece only. A work judgment's units; a plan acceptance's items;
        a realization's claim; an assessment's realization; every record a record target names, transitively (an
        immateriality's assessments included); a completeness's or integrated result's scope; a report's units;
        or a subject. Empty when none can be determined. One worklist with a visited set: linear in the records
        reached, at any depth (re-checks 00fb3cb and c23f3ce)."""

        units: set[str] = set()
        pending, seen = [record], set()
        while pending:
            current = pending.pop()
            own, referenced = self._own_units(current)
            units |= own
            for r in referenced:
                if isinstance(r, str) and r in self.s.records and r not in seen:
                    seen.add(r)
                    pending.append(self.s.record(r))
        return sorted(units)

    def own_subjects(self, record: dict[str, Any]) -> frozenset[str]:
        """A record's own subjects (reading F22): the subjects of every unit it judges. It never holds a ``validity``
        entry on one (catalogue §4.1, §8.5; ``DEP_OWN_SUBJECT``)."""

        structure = self.s.view.structure
        return frozenset(structure.subj(u) for u in self.judged_units(record) if u in structure.units) - {None}

    def _own_units(self, record: dict[str, Any]) -> tuple[set[str], list[Any]]:
        """The units ``record`` itself names, and the records its target names."""

        target = record["target"]
        units: set[str] = set()
        if is_work(record):
            units |= set(self._policy_units(record))
        elif record["kind"] == "PLAN_ACCEPTANCE":
            units |= {i["unit"] for i in record["fields"]["items"]}
        if not isinstance(target, dict):
            return units, []
        claim = target.get("claim")
        if isinstance(claim, list):
            units |= {c["unit"] for c in claim if isinstance(c, dict) and isinstance(c.get("unit"), str)}
        # an item-level review names no units of its own: its units are its W's (``_policy_units``; L9c-R3)
        listed = None if target.get("integrated") == "ITEM" else target.get("scope", target.get("units"))
        if isinstance(listed, list):
            units |= {u for u in listed if isinstance(u, str)}
        subject = target.get("subject")
        if isinstance(subject, dict):
            subject = subject.get("subject")
        units |= {u for u in (subject, target.get("unit")) if isinstance(u, str) and u}
        return units, [target.get("realization"), target.get("record"), *(target.get("records") or [])]

    # -- independence (§5.10 (f)) ----------------------------------------------------------------

    def judged_authors(self, rid: str, at: int | None = None) -> frozenset[str]:
        """The authors of what the record judged, by its kind (§5.10 (b)). With ``at``, as the ledger knew them
        at that position, with the record's judged content pinned there: the inputs of its classification at
        admission (§5.10 (a); plan review 409c2f7 B1, B4)."""

        s = self.s
        record = s.record(rid)
        target = record["target"]
        kind = record["kind"]
        authors = self._authors_for(record, at)
        if kind in ("ACCEPTANCE", "REVIEW") and "subject" in target and isinstance(target["subject"], str):
            judged = authors(target["subject"], target["rev"])
            if kind == "ACCEPTANCE" and isinstance(record["frame"], dict):
                position = s.position_of(rid) if at is None else at
                if s.h.ruleset(position)["system"] in MODE_INHERITANCE_SYSTEMS:
                    before = State(s.h, position)
                    xid = record["frame"]["transformation"]
                    x = transformation_of(before, xid)
                    if x is not None:
                        frame = frame_at(s.h, position, x, before.enactment(xid))
                        if target["subject"] in frame.mode_assignments:
                            for entry in record["basis"]:
                                if entry["mode"] == "content":
                                    piece = entry["target"]
                                    judged |= authors(piece["unit"], piece["rev"])
            return judged
        if kind == "EQUIVALENCE":
            return authors(target["unit"], target["from"]) | authors(target["unit"], target["to"])
        if kind == "COMPLETENESS":
            view = s.view if at is None else s.h.view(at)
            candidate = {u: r for u, r in self._candidate_pieces(record)} if at is not None else {}
            out: set[str] = set()
            for unit in target["scope"]:
                if unit in candidate:  # a frame completeness judges the candidate's member, not the admitted one
                    out |= authors(unit, candidate[unit])
                elif unit in view.structure.units:
                    out |= authors(unit, view.rev(unit))
            return frozenset(out) or frozenset({UNKNOWN})
        if kind == "ADJUDICATION":
            return self.root_authors(rid, at)
        if is_work(record):
            pieces, _, unowned = self._work(rid)
            # SD-247: clean empty work has no authors. SC-F1's unpieced content is not clean empty work;
            # retain its UNKNOWN fallback as well as its makers (F-S24b, moved-in structure control).
            judged = (self._authors_of(sorted(pieces), authors) if pieces or unowned else frozenset()) | unowned
            if kind == "REVIEW" and "transformation" in target:
                judged |= self.offer_review_authors(target["transformation"], at)
            return judged
        if kind == "PLAN_ACCEPTANCE":
            # the item revisions and, where an item's judged content holds a span of it, the Objective revision it
            # names (§13.4 counts that span as item prose; Codex K3 on the build), at the judgment's pinned revisions
            fields = record["fields"]
            objective = fields.get("objective") or {}
            pieces = [(i["unit"], i["rev"]) for i in fields["items"]]
            if objective.get("unit") and any(self.s.plans.objective_referenced(u, r, objective) for u, r in pieces):
                pieces.append((objective.get("unit"), objective.get("rev")))
            return self._authors_of(pieces, authors)
        if kind == "EVIDENCE_ASSESSMENT" and is_reading(record):
            # a discriminating reading: the claim authors of both observations, and a⁻'s root authors (F108)
            r = read_reading(rid, record)
            out = set()
            for o in (r.passing, r.failing):
                if o in s.records and s.record(o)["kind"] == "REALIZATION":
                    out |= self._authors_of([(c["unit"], c["rev"]) for c in s.record(o)["target"]["claim"]], authors)
            if r.failure in s.records and s.record(r.failure)["kind"] == "EVIDENCE_ASSESSMENT":
                out |= self._claim_authors(r.failure, authors)
            return frozenset(out) or frozenset({UNKNOWN})
        if kind == "EVIDENCE_ASSESSMENT":
            return self._claim_authors(rid, authors)
        if kind == "REALIZATION" and isinstance(target.get("claim"), list):
            # an observation at a chain's root: the authors of the content it ran on (§5.10 (e))
            return self._authors_of([(c["unit"], c["rev"]) for c in target["claim"]], authors)
        if kind == "IMMATERIALITY":
            out = set()
            for covered in target["records"]:
                if covered in s.records:
                    out |= self._claim_authors(covered, authors)
            return frozenset(out) or frozenset({UNKNOWN})
        return frozenset({UNKNOWN})

    def _authors_for(self, record: dict[str, Any], at: int | None):
        """``authors(u, r)`` for judging ``record``: in this state, or, for its classification, as of ``at``. One
        rule for every kind (plan review 8a41539 R-B1): the producers of ``(u, r)`` in every admitted view at or
        before ``at``, and, for a piece a candidate the record is about produces, that transformation's makers
        too (§5.10 (b): "a revert, restore or re-application that re-produced it included"); ``UNKNOWN`` when
        nothing recorded produced it."""

        produced = self._candidate_pieces(record)
        position = self.s.n if at is None else at
        return lambda unit, rev: self.piece_authors(unit, rev, position, produced)

    def piece_authors(self, unit: str, rev: str, position: int,
                      produced: dict[tuple[str, str], frozenset[str]] | None = None) -> frozenset[str]:
        """The one authorship rule every reader applies, classification and routing alike (§5.10 (b):
        "Authorship is a ledger fact, read the same way by every rule"; plan review 6e0fa9e NB-1): whoever
        produced ``(unit, rev)`` in an admitted view at or before ``position``, and, when a candidate produces
        it, that candidate's makers (``produced``); ``UNKNOWN`` when nothing recorded produced it."""

        admitted = _earlier_producers(self.s.h, unit, rev, position)
        made = (produced or {}).get((unit, rev))
        if made is None:
            return admitted or frozenset({UNKNOWN})
        return made | admitted

    def transformation_authors(self, transformation: str) -> frozenset[str]:
        """The authors of what an answer judging a transformation would judge, by the one rule."""

        judged, produced, unowned = self._transformation_work(transformation, None)
        authors = self._authors_of(sorted(judged), lambda u, r: self.piece_authors(u, r, self.s.n, produced)) \
            if judged or unowned else frozenset()  # SD-247: only clean empty work has no authors
        return authors | unowned

    def offer_review_authors(self, transformation: str, at: int | None = None) -> frozenset[str]:
        """Preserve the collected actor when the same obligation carries the snapshot unnamed."""

        from .support import Support
        from .workflow import Workflow

        s = self.s
        position = s.n if at is None else at - 1
        if position < 0 or not s.of_kind("INTAKE_OFFER"):
            return frozenset()
        held = State(s.h, position)
        check = Workflow(Support(held)).offer_review_check(transformation)
        if check is None:
            return frozenset()
        authors = {actor for actors in check.shared.own_authors.values() for actor in actors}
        authors.update(session for sessions in check.shared.own_lineage.values() for session in sessions)
        if check.review_required or check.unreadable:
            authors.add(UNKNOWN)
        return frozenset(authors)

    def independent_of_collected(self, rid: str, actors: frozenset[str]) -> bool:
        return not actors or bool(self._independent(self.s.record(rid), actors))

    def _candidate_pieces(self, record: dict[str, Any]) -> dict[tuple[str, str], frozenset[str]]:
        """The pieces of the candidate a record is about (it declares the candidate's frame, or judges its
        transformation), with their makers."""

        frame, target = record.get("frame"), record.get("target") or {}
        transformation = frame.get("transformation") if isinstance(frame, dict) else None
        if transformation is None and isinstance(target, dict) and isinstance(target.get("transformation"), str):
            transformation = target["transformation"]
        if isinstance(transformation, str):
            return self._transformation_work(transformation, None)[1]
        return {}

    def _authors_of(self, pieces: list[tuple[str, str]], authors=None) -> frozenset[str]:
        authors = authors or self.s.authors
        out: set[str] = set()
        for unit, rev in pieces:
            out |= authors(unit, rev)
        return frozenset(out) or frozenset({UNKNOWN})

    def _claim_authors(self, assessment: str, authors=None) -> frozenset[str]:
        realization = self.s.record(assessment)["target"]["realization"]
        if realization not in self.s.records:
            return frozenset({UNKNOWN})
        return self._authors_of([(c["unit"], c["rev"]) for c in self.s.record(realization)["target"]["claim"]], authors)

    # -- judged content of work (§5.10 (b)) ----------------------------------------------------------

    def _work(self, rid: str) -> tuple[frozenset[tuple[str, str]], dict[tuple[str, str], frozenset[str]],
                                       frozenset[str]]:
        """``W(j)`` for a judgment about work, and the producers of each piece of it."""

        return self._target_work(json.dumps(self.s.record(rid)["target"], sort_keys=True))

    @lru_cache(maxsize=None)  # noqa: B019
    def _target_work(self, target_json: str) -> tuple[frozenset[tuple[str, str]], dict[tuple[str, str], frozenset[str]],
                                                     frozenset[str]]:
        """``W`` of a work target (a transformation or an integrated result), whether or not it is judged yet: its
        pieces, their producers, and the makers of the work's unowned content within the scope."""

        s = self.s
        target = json.loads(target_json)
        if "transformation" in target:
            return self._transformation_work(target["transformation"], None)
        position = self._position_of_state(target["at"])
        if position is None:
            return frozenset(), {}, frozenset({UNKNOWN})
        at = State(s.h, position)
        if target["integrated"] == "ITEM":
            select = lambda k: self._key_of(k) == target["of"]  # noqa: E731
            scope = self._item_scope(target, position)
            if scope is None:
                return frozenset(), {}, frozenset({UNKNOWN})
        else:
            select = lambda k: s.h.integrations[k].transformation in set(target["changes"])  # noqa: E731
            scope = target.get("scope")
        changes = self._work_changes(select, position)
        inside = _scope_units(at.view, at.view, set(changes), scope, self._views(changes))
        judged = frozenset((u, at.cur(u)) for u in inside)
        return judged, {piece: at.authors(*piece) for piece in judged}, self._unpieced_makers(select, position, scope)

    def _item_scope(self, target: Any, position: int) -> list[str] | None:
        """An item-level review's scope (Manual §5.10 (b): "the item revision's write scope"; SD-224: ``W`` is derived
        from the item's own work, never the record's ``scope``; gate-lift L9c-R3): the write scope of the item
        ``target`` names in the state at ``position`` (``Workflow.item_of_target``, never the first same-key item:
        Codex's review of ``fb6961cc``, B1), as the one context owner derives it for the whole item.
        ``None`` where no such item exists there: never for a record step 2 admits, only for one salvaged before
        L9c or a hand-built history. The caller keeps its unknown authorship fail-closed (SD-247); an empty list
        means a resolved item's genuinely empty scope."""

        from .workflow import Workflow

        item = Workflow.historical(self.s.h, position).item_of_target(target)
        return list(item_context(item)[0]) if item is not None else None

    def _transformation_work(self, transformation: str, head: int | None) -> tuple[frozenset[tuple[str, str]], dict,
                                                                                  frozenset[str]]:
        """``W`` of a transformation: fixed by ``id(X)`` at its base, or recomputed over ``M_n(X)`` at ``head``. A
        rebase ``X'`` judges ``X``'s content: its ``W`` and makers are ``X``'s (L4b, check B4; §5.10 (a))."""

        s = self.s
        transformation = s.h.rebased(transformation, s.n) or transformation
        x = transformation_of(s, transformation)
        entries, key = self._context(transformation)
        if x is None:
            return frozenset(), {}, frozenset({UNKNOWN})
        base = head if head is not None else self._base_position(x)
        if base is None:
            return frozenset(), {}, frozenset({UNKNOWN})
        frame = frame_at(s.h, base, x, s.enactment(transformation))
        if frame.merged is None:
            return frozenset(), {}, frozenset({UNKNOWN})
        select = (lambda k: self._key_of(k) == key) if key else (lambda k: False)
        changes = self._work_changes(select, base)
        work = set(frame.changed) | set(changes)
        scope = list(entries) if entries is not None else None
        inside = _scope_units(frame.head_view, frame.view, work, scope, self._views(changes))
        judged = frozenset((u, frame.view.rev(u)) for u in inside)
        before = State(s.h, base)
        makers = frozenset(self._makers(transformation)) or frozenset({UNKNOWN})
        # the transformation's own change to unowned content or a declaration it removes: its makers, whatever the
        # scope (fail closed: SC-F1, and the recheck of 5c9376f6, B2u)
        # (``Δ(X)`` reads the base under the merged structure, so a declaration-only move of unowned content is
        # compared head to merged too: recheck of 304d7537, R3)
        own = UNCLASSIFIED in frame.changed or frame.head_view.rev(UNCLASSIFIED) != frame.view.rev(UNCLASSIFIED) \
            or bool(_undeclared(frame.head_view, frame.view))
        unowned = self._unpieced_makers(select, base, scope) | (makers if own else frozenset()) \
            | self._kept_authors(base, frame.head_view, frame.view, scope, set(changes))
        producers = {}
        for unit, rev in judged:
            producers[(unit, rev)] = makers | _earlier_producers(s.h, unit, rev, base) if unit in frame.changed \
                else before.authors(unit, rev)
        return judged, producers, unowned

    def produced_content(self, rid: str) -> frozenset[tuple[str, str]]:
        """Actual candidate content produced by a submitting result, for S0 discovery.

        A record merely declaring that frame does not thereby target its work.
        """
        record = self.s.record(rid)
        if record['kind'] != 'TASK_RESULT' or not submits(record['target']):
            return frozenset()
        return frozenset(self._candidate_pieces(record))

    def judged_content(self, rid: str) -> frozenset[tuple[str, str]]:
        return self._work(rid)[0]

    def _work_producers(self, rid: str) -> dict[tuple[str, str], frozenset[str]]:
        return self._work(rid)[1]

    def supports_integration(self, rid: str, head: int) -> bool:
        """A judgment of ``X`` supports an integration at ``head`` only for the content it judged (§5.10 (b)).

        On ``ssds-rules/4``, the system in force at ``head``, that is content and containment under one structure
        (SD-268 (a)): ``same_work_content``, the one check Admission's review term and the Dispatcher's
        ``integration_due`` read. ``ssds-rules/1`` to ``/3`` keep the built comparison, frozen (7a-R1, SD-229): the
        ``(unit, rev)`` pairs of ``W`` of ``id(X)`` under its base frame's structure, equal to those recomputed over
        ``M_head(X)`` under the head frame's, so there a head structural change that relabels ``X``'s work without
        moving its bytes leaves no review able to support ``X`` (SC-F-REBASE-REVIEW-1, unchanged on those systems)."""

        target = self.s.record(rid)["target"]
        if "transformation" not in target:
            return False
        if self.s.h.ruleset(head)["system"] == CUTOVER_RULESET:
            return self.same_work_content(target["transformation"], head)
        return self._transformation_work(target["transformation"], head)[0] == self.judged_content(rid)

    def same_work_content(self, transformation: str, position: int) -> bool:
        """Whether the state at ``position`` gives ``X``'s work, in its scope, the content ``W`` of ``id(X)`` judged
        (Manual §5.10 (b): "where the content the integrated state gives the same work in the same scope differs
        from ``W`` ... the judgment does not support that integration"), compared as content and containment under
        one structure (SD-268 (a); Manual §1.5, R14, register RR-2, the integration design I2). ``W`` stays fixed by
        ``id(X)`` (L4b): a rebase ``X'`` is read as ``X``. With ``F`` the structure of ``D_position[X]``:

        1. **content**: every unit of ``W`` recomputed over ``M_position(X)`` has, under ``F``, the same revision in
           ``tree(C)``, the tree its judges saw, as in ``M_position(X)`` (I2's ``rev_F``: its bytes and semantic
           declarations, read under one structure, so a term's spelling or a unit's name is never compared);
        2. **containment**: the bytes ``W`` of ``id(X)`` covers in ``tree(C)`` under its base frame's structure are
           exactly the bytes the recomputed ``W`` covers in ``tree(C)`` under ``F``;
        3. **the guard**: every one of those bytes has an innermost owner of the same kind and domain in ``tree(C)``
           under both structures (a byte is its offset there, one tree) and in ``M_position(X)`` under ``F``, the
           state being integrated, where a byte is its place in the content of the judged term holding it, in the
           unit's term order, as its content identity is (``_term_runs``; Manual §1.5). So a head change moving
           ``X``'s bytes into a unit of another domain or kind counts as changed, never carrying the old review
           across (SD-268 (a)), whether the new owner's terms resolve in ``tree(C)`` or only in the integrated state
           (an anchor the head adds). The reach is every byte of ``W``, a composite's bytes the work did not write
           included (the reading taken; check N1);
        4. content the work **deleted** (a unit of ``W`` with no region in ``tree(C)``) is read where its bytes are,
           ``tree(B)``, under both structures, by the same containment and guard, never by the units' ids; so a
           new label of the same kind over deleted bytes is no change, and a move of them into a unit of another kind
           is one.

        So a byte-preserving refinement, a term-only rescope, or a new unit the head declares over bytes ``X``
        created changes nothing here (I2's bullets), while the integrated state giving the work other bytes (an own
        unit moved, a later enactment of the same work) does. ``False`` where either frame has no merge."""

        cache = self.__dict__.setdefault("_same_work_content_cache", {})
        key = (transformation, position)
        if key not in cache:
            cache[key] = self._same_work_content(transformation, position)
        return cache[key]

    def _same_work_content(self, transformation: str, position: int) -> bool:
        s = self.s
        transformation = s.h.rebased(transformation, s.n) or transformation
        x = transformation_of(s, transformation)
        base = self._base_position(x) if x is not None else None
        if x is None or base is None:
            return False
        enactment = s.enactment(transformation)
        fixed, there = frame_at(s.h, base, x, enactment), frame_at(s.h, position, x, enactment)
        if fixed.merged is None or there.merged is None:
            return False
        judged = {unit for unit, _ in self._transformation_work(transformation, None)[0]}
        pieces = self._transformation_work(transformation, position)[0]
        candidate, integrated = there.candidate_view, there.view  # tree(C) under F; M_position(X) under F
        # 1. content: tree(C) and M_position(X) give every unit of W the same revision under F
        if any(rev != candidate.rev(unit) for unit, rev in pieces):
            return False
        now = {unit for unit, _ in pieces}
        # M_base(X) is tree(C), read under its base frame's structure
        kept_before, gone_before = _split(fixed.view, judged)
        kept_now, gone_now = _split(candidate, now)
        before = _region(fixed.view, kept_before)
        # 2. containment, on the tree the judges saw: the same bytes, whatever units hold them
        if before != _region(candidate, kept_now):
            return False
        # 3. the guard: each judged byte's innermost owner keeps its kind and domain. On tree(C), under its base frame's
        # structure and under F, a byte is its offset (one tree). From tree(C) to the integrated state M_position(X),
        # both under F, a byte is its place in a judged term's content (_term_runs), so an owner whose terms resolve
        # only there is read, and where judged bytes sit in the file is not compared
        if _owner_runs(fixed.view, before) != _owner_runs(candidate, before) \
                or _term_runs(candidate, kept_now) != _term_runs(integrated, kept_now):
            return False
        # content the work deleted (no region in tree(C)): read where its bytes are, tree(B), under each structure,
        # with the same containment and guard; a unit with a region in neither tree is compared by kind and domain
        old_before, never_before = _split(fixed.base_view, gone_before)
        old_now, never_now = _split(there.base_view, gone_now)
        deleted = _region(fixed.base_view, old_before)
        return deleted == _region(there.base_view, old_now) \
            and _owner_runs(fixed.base_view, deleted) == _owner_runs(there.base_view, deleted) \
            and _kinds(fixed.base_view, never_before) == _kinds(there.base_view, never_now)

    def _submitting(self, transformation: str) -> list[str]:
        """The results that submit ``X`` (§7.1, ``submits``), in ledger order: a result naming ``id(X)`` without
        submitting it fixes no binding, scope or base (review dcae3e9)."""

        return [r for r in self.s.of_kind("TASK_RESULT")
                if self.s.record(r)["target"].get("transformation") == transformation
                and submits(self.s.record(r)["target"])]

    def _context(self, transformation: str) -> tuple[tuple[str, ...] | None, Any]:
        """The submitting result's producing context (write scope, work key): derived by its one owner, never read
        from the record's own binding (R41; F-S24c)."""

        found = self._submitting(self.s.h.rebased(transformation, self.s.n) or transformation)
        return derived_context(self.s, self.s.record(found[0])) if found else (None, None)

    def _makers(self, transformation: str) -> list[str]:
        return self.s._makers(transformation)

    def _key_of(self, position: int) -> str | None:
        transformation = self.s.h.integrations[position].transformation
        return self._context(transformation)[1] if transformation else None

    def _work_changes(self, select, through: int) -> dict[str, list[int]]:
        """Each unit an admitted integration selected by ``select`` changed, at or before ``through``, with the
        positions of those integrations."""

        h = self.s.h
        out: dict[str, list[int]] = {}
        for k in sorted(h.integrations):
            if k > through or k == 0 or not select(k):
                continue
            before, after = h.view(k - 1), h.view(k)
            for unit in after.structure.units:
                if unit not in before.structure.units or before.rev(unit) != after.rev(unit):
                    out.setdefault(unit, []).append(k)
        return out

    def _views(self, changes: dict[str, list[int]]) -> dict[str, list[tuple[Any, Any]]]:
        h = self.s.h
        return {u: [(h.view(k - 1), h.view(k)) for k in ks] for u, ks in changes.items()}

    def _unpieced_makers(self, select, through: int, entries: Any | None) -> frozenset[str]:
        """The makers of the work's changes that touch the scope but leave no piece in ``W``: a change to unowned
        content (SC-F1's interim) and a change removing a unit's declaration (B2u). They are authors of the judged
        content, so no maker is independent of content its work wrote within the scope. A change no transformation
        made counts as of unknown authors."""

        h = self.s.h
        out: set[str] = set()
        worked: set[str] = set()  # the units the work changed before ``k``
        for k in sorted(h.integrations):
            if k > through or k == 0 or not select(k):
                continue
            before, after = h.view(k - 1), h.view(k)
            unowned = before.rev(UNCLASSIFIED) != after.rev(UNCLASSIFIED) and _unowned_touches(before, after, entries)
            if unowned or any(_undeclared_touches(before, after, u, entries) for u in _undeclared(before, after)):
                transformation = h.integrations[k].transformation
                out |= set(self._makers(transformation) if transformation else ()) or {UNKNOWN}
            out |= self._kept_authors(k - 1, before, after, entries, worked)
            worked |= {u for u in after.structure.units
                       if u not in before.structure.units or before.rev(u) != after.rev(u)}
        return frozenset(out)

    def _kept_authors(self, position: int, before: Any, after: Any, entries: Any | None,
                      worked: set[str]) -> frozenset[str]:
        """The producers, at ``position``, of each unit the work wrote that a change undeclared while some of its
        state survives within the scope (``_undeclared_kept``)."""

        kept = [u for u in _undeclared(before, after) if u in worked and _undeclared_kept(before, after, u, entries)]
        if not kept:
            return frozenset()
        state = State(self.s.h, position)
        return frozenset().union(*(state.authors(u, before.rev(u)) for u in kept))

    def _base_position(self, x: Transformation) -> int | None:
        submitted = min((self.s.position_of(r) for r in self._submitting(x.id)), default=self.s.n)
        candidates = [k for k in range(min(submitted, self.s.n) + 1) if self.s.h.head(k) == x.base]
        return max(candidates) if candidates else None

    def _position_of_state(self, digest: str) -> int | None:
        for entry in self.s.h.chain.entries[: self.s.n + 1]:
            if entry.digest == digest:
                return entry.position
        return None

    def root_authors(self, rid: str, at: int | None = None) -> frozenset[str]:
        s = self.s
        current, seen = rid, set()
        while current in s.records and current not in seen:
            seen.add(current)
            record = s.record(current)
            if record["kind"] not in ("CHALLENGE", "ADJUDICATION", "WITHDRAWAL", "RISK_OVERRIDE"):
                return self.judged_authors(current, at)
            key = target_key(record["target"])
            if key is None:
                return frozenset({UNKNOWN})
            if key.startswith("triple:"):
                _, subject, _scope, rev = key.split(":", 3)
                return self._authors_for(record, at)(subject, rev)
            current = key
        return frozenset({UNKNOWN})

    def chain_needs_human(self, challenge: str) -> bool:
        """The chain of ``challenge`` has class R3, so only a human adjudicates it (catalogue §3.4 "R2, or R3
        (Serious Challenge, D1/D2 claims)", §5.10 (e), §12.4, §3.5): the challenge is serious; or a support-tier or
        adjudication record on the chain, the root included, is a human's (challenges carry no class); or the root
        is about a D1 or D2 claim. The walk stops at the root, the first record or triple that is not
        challenge-tier (review 8d274c4 B4, N1). The one owner judge selection and Admission both read."""

        s = self.s
        if challenge in s.records and (s.record(challenge).get("fields") or {}).get("serious"):
            return True
        seen: set[str] = set()
        current: Any = challenge
        while isinstance(current, str) and current in s.records and current not in seen:
            seen.add(current)
            record = s.record(current)
            if record["kind"] != "CHALLENGE" and record["actor_class"] == "HUMAN":
                return True
            if record["kind"] not in ("CHALLENGE", "ADJUDICATION", "WITHDRAWAL", "RISK_OVERRIDE"):
                return self._about_d1_d2(self.judged_units(record))  # the root
            key = target_key(record["target"])
            if key is not None and key.startswith("triple:"):
                return self._about_d1_d2([key.split(":", 3)[1]])
            current = key
        return True  # no root reached: fail closed

    def _about_d1_d2(self, units: list[str]) -> bool:
        """Any judged unit lies in D1 or D2; failing closed when the units cannot be determined or a unit is not
        declared (review 799d1ba B4)."""

        structure = self.s.view.structure
        if not units or any(u not in structure.units for u in units):
            return True
        return any(structure.domain(u) in ("D1", "D2") for u in units)

    def requirement(self, record: dict[str, Any]) -> bool:
        """Whether the record carries an independence requirement (catalogue §5.10 (a) "Requirement"): the kinds
        of ``REQUIREMENT`` and every disposition of a failing assessment, never a machinery record."""

        if record["actor_class"] == "MACHINERY":
            return False
        if record["kind"] in ("EQUIVALENCE", "COMPLETENESS", "INTAKE_DISPOSITION") and record["actor_class"] == "ADMISSION":
            return False
        return record["kind"] in REQUIREMENT or self.disposes_failing(record) or is_reading(record)  # F108

    def disposes_failing(self, record: dict[str, Any]) -> bool:
        """A disposition of a failing assessment (§6.7), which carries an independence requirement (§6.8)."""

        return bool(self.disposed_failures(record))

    def disposed_failures(self, record: dict[str, Any]) -> list[str]:
        """Every failing assessment the record disposes of (§6.7): each a reassessment's supersession chain reaches,
        at any depth (plan review 409c2f7 B2; review of e643fa07, B1); an ``IMMATERIALITY`` covering them; an
        ``UPHELD`` adjudication
        of a challenge targeting one or its realization, "the only premises whose revocation discredits the
        observation" (§6.7; SD-48)."""

        s = self.s

        def failing(rid: Any) -> bool:
            return isinstance(rid, str) and rid in s.records and s.record(rid)["kind"] == "EVIDENCE_ASSESSMENT" \
                and s.record(rid)["outcome"] == "FAIL"

        kind, target = record["kind"], record["target"] or {}
        if kind == "EVIDENCE_ASSESSMENT":
            frontier, seen, found = list(record.get("supersedes") or []), set(), []
            while frontier:
                x = frontier.pop()
                if not isinstance(x, str) or x in seen or x not in s.records:
                    continue
                seen.add(x)
                if failing(x):
                    found.append(x)
                if s.record(x)["kind"] == "EVIDENCE_ASSESSMENT":
                    frontier.extend(s.record(x).get("supersedes") or [])
            return sorted(found)
        if kind == "IMMATERIALITY":
            return [x for x in target.get("records", []) if failing(x)]
        if kind == "ADJUDICATION" and record["outcome"] == "UPHELD":
            challenge = target.get("record")
            if challenge in s.records and s.record(challenge)["kind"] == "CHALLENGE":
                under = (s.record(challenge)["target"] or {}).get("record")
                if failing(under):
                    return [under]
                if under in s.records and s.record(under)["kind"] == "REALIZATION":
                    return [a for a in s.of_kind("EVIDENCE_ASSESSMENT")
                            if failing(a) and s.record(a)["target"].get("realization") == under]
        return []

    def _claim_domain(self, assessment: str, at: int) -> str | None:
        """The domain whose policy owns a failing assessment's claim, as of ``at``."""

        realization = self.s.record(assessment)["target"]["realization"]
        if realization not in self.s.records:
            return None
        structure = self.s.h.view(at).structure
        domains = {structure.domain(c["unit"]) for c in self.s.record(realization)["target"]["claim"]
                   if c["unit"] in structure.units}
        return domains.pop() if len(domains) == 1 else None

    def _owner_exception(self, record: dict[str, Any], authors: frozenset[str], at: int) -> bool:
        """SD-48 at admission: the record disposes of failing assessments, and for each its actor is that claim's
        owner with no qualified human outside that claim's authors, under the policy in force at ``at``."""

        failures = self.disposed_failures(record)
        policy = self._policy_at(at)
        authors_at = self._authors_for(record, at)
        # it holds only for every failure disposed of, each in its own claim's domain against that claim's authors
        # (SD-48; plan review b8a1800 B2): an owner's IMMATERIALITY reaches no other domain's failure
        return bool(failures) and all(
            owner_exception(policy, record["actor"], self._claim_authors(f, authors_at), self._claim_domain(f, at))
            for f in failures)

    @lru_cache(maxsize=None)  # noqa: B019
    def _policy_at(self, at: int) -> Any:
        from .state import Policy

        ruleset = self.s.h.ruleset(at)
        return Policy.parse(self.s.h.objects.get(ruleset["policy"]), system=ruleset["system"])

    @lru_cache(maxsize=None)  # noqa: B019
    def _classified(self, rid: str) -> tuple[bool, bool]:
        """``(nonind, common_mode)``, classified once from the facts at the record's admission position (§5.10 (a):
        "fixed at admission"): its binding, its judged content and their authors as the ledger knew them there,
        a candidate's content authored by its transformation's makers, and the policy then in force."""

        s = self.s
        record = s.record(rid)
        if not self.requirement(record):
            return False, False
        at = s.position_of(rid)
        authors = self.judged_authors(rid, at)
        if self._independent(record, authors):
            return False, False
        exception = self._owner_exception(record, authors, at)
        return not exception, exception

    def nonind(self, rid: str) -> bool:
        """The S0 fact that the record had a requirement and was not independent at admission (§5.10 (a))."""

        return self._classified(rid)[0]

    def common_mode(self, rid: str) -> bool:
        """Admitted as independent only under the owner exception: its common-mode dependency on the authors,
        shown in the inspector view (§5.10 (a), SD-48)."""

        return self._classified(rid)[1]

    def independent_of_subject(self, rid: str, target: dict) -> bool:
        """A14's relation to exact T, including its evaluated candidate makers."""
        record = self.s.record(rid)
        at = self.s.position_of(rid)
        authors = self._authors_for(record, at)(target['subject'], target['rev'])
        if record['actor_class'] == 'HUMAN' and self.s.frame is not None:
            # An admitted-frame ANSWER may dispose of a gap at a prospective T.
            # Its candidate's recorded makers cannot disappear behind UNKNOWN
            # admitted authorship and then be bypassed by self-attestation.
            produced = self._transformation_work(self.s.frame.x.id, at)[1]
            authors |= produced.get((target['subject'], target['rev']), frozenset())
        return self.independent_of(rid, authors)

    def independent_of(self, rid: str, authors: frozenset[str]) -> bool:
        """The §5.10 non-authorship relation against an explicit actor closure.

        A14 uses it for both subject authors and the original gap asserter.
        This deliberately has no failing-assessment owner exception. The real
        admitted record and its admission-time attestation remain the inputs.
        """
        record = self.s.record(rid)
        if record['actor_class'] == 'HUMAN':
            # A14 requires a non-author of both T and the original assertion.
            # Attestation closes unknown authorship, never recorded authorship.
            return record['actor'] not in authors and (
                UNKNOWN not in authors or self._non_authorship_attested(rid))
        return self._independent(record, authors) is True

    def _independent(self, record: dict[str, Any], authors: frozenset[str]) -> bool | None:
        """The independence test, or ``None`` when it fails and only the owner exception could hold."""

        if record["actor_class"] == "HUMAN":
            # §5.10 (f): judged content of unknown authorship admits only a human with a non-authorship attestation
            # (re-check 6e0fa9e NB-3)
            if self.s.h.ruleset(self.s.position_of(record["id"]))["system"] == CUTOVER_RULESET:
                # SD-287 (Q37 option A), /4 only: an author of the judged content is never independent; the
                # attestation admits a human only where authorship is unknown. /1-/3 stay frozen (SD-229, SD-267)
                # with the attested-author reach below, disclosed at L10.
                if record["actor"] not in authors and (UNKNOWN not in authors
                                                       or self._non_authorship_attested(record["id"])):
                    return True
                return None
            if (record["actor"] not in authors and UNKNOWN not in authors) or self._non_authorship_attested(record["id"]):
                return True
            return None
        binding = record["binding"] or {}
        if binding.get("lineage_class") not in ("ATTESTED_FRESH", "HUMAN_ATTESTED_FRESH"):
            return None
        lineage = set(binding.get("lineage") or [record["actor"]])
        if UNKNOWN in authors or UNKNOWN in lineage or lineage & authors:  # an open closure is never disjoint
            return None
        return True

    def _non_authorship_attested(self, rid: str) -> bool:
        position = self.s.position_of(rid)
        return any(self.s.record(a)["target"].get("record") == rid and self.s.position_of(a) == position
                   and self.s.record(a)["actor"] == self.s.record(rid)["actor"]
                   for a in self.s.of_kind("NON_AUTHORSHIP_ATTESTATION"))


# -- ending routes, per route and per state (§5.10 (e), (f); A1, SD-51) --------------------------------


@dataclass(frozen=True)
class Routes:
    admissible: frozenset[str]

    @property
    def waiting(self) -> bool:
        """No eligible independent judge for any route here: the objection waits, with human attention."""

        return not self.admissible


#: Kinds whose supersession target (catalogue §5.10 (b), "Supersession target") is conditional: a plan acceptance's
#: is its target only while its step 6 basis holds. Not built at Admission yet: it fails closed (plan §3.1, 4b-i).
CONDITIONAL_SUPERSESSION = frozenset({"PLAN_ACCEPTANCE"})


def supersession_target(record: dict[str, Any]) -> Any:
    """What a record's superseder must judge (catalogue §5.10 (b), "Supersession target"), or ``None`` when that
    target is conditional (``CONDITIONAL_SUPERSESSION``). The column, not the wider "reach" one:
    - an acceptance or a subject review: the same triple, in any frame or tenure;
    - a gate decision: the same gate and triple, in any frame, tenure or run (its evidence core may differ);
    - an assessment: the same realization and obligation under the same reading (§6.7: "an explicit
      reassessment of the realization");
    - a completeness: its target without the analyzer (a machinery record's analyzer is its ``tgt`` condition);
    - every other kind, a transformation review, conformance and equivalence included: its target (§3.4)."""

    kind, target = record["kind"], record["target"] or {}
    if kind in CONDITIONAL_SUPERSESSION:
        return None
    if kind == "COMPLETENESS":
        return ("target", json.dumps({k: v for k, v in target.items() if k != "analyzer"}, sort_keys=True))
    if kind in ("ACCEPTANCE", "REVIEW") and isinstance(target.get("subject"), str):
        return ("triple", target.get("subject"), target.get("scope_id"), target.get("rev"))
    if kind == "GATE_DECISION":
        subject = target.get("subject") or {}
        return ("gate", target.get("gate"), subject.get("subject"), subject.get("scope_id"), subject.get("rev"))
    if kind == "EVIDENCE_ASSESSMENT":
        return ("assessment", target.get("realization"), target.get("obligation"),
                json.dumps((record.get("fields") or {}).get("reading"), sort_keys=True))
    return ("target", json.dumps(target, sort_keys=True))


def _earlier_producers(history: Any, unit: str, rev: str, position: int) -> frozenset[str]:
    """Who produced ``(unit, rev)`` in admitted views at or before ``position``, none when no admitted view did:
    a candidate that restores a revision has its makers and every earlier producer of it as authors (§5.10 (b):
    "a revert, restore or re-application that re-produced it included"; plan review b8a1800 B1)."""

    if not history.produced(unit, rev, position):
        return frozenset()
    return history.authors(unit, rev, position)


def owner_exception(policy: Any, judge: str, authors: frozenset[str], domain: str | None) -> bool:
    """SD-48: the claim's owner may dispose of a failing assessment when no qualified human is outside its authors.
    The one definition both the routes and the admission-time classification read."""

    humans = set(policy.get(domain, "humans", ()))
    outside = {h for h in humans if h not in authors}
    return judge.startswith("human:") and judge == policy.get(domain, "owner", None) and (not outside or UNKNOWN in authors)


def _is_agent(actor: str) -> bool:
    return actor.startswith("agent:")


class RouteEligibility:
    """Which records could end a standing objection that vetoes a passing judgment, in one state."""

    def __init__(self, judgments: Judgments) -> None:
        self.j = judgments
        self.s = judgments.s

    def independent(self, judge: str, authors: frozenset[str], domain: str | None = None) -> bool:
        if _is_agent(judge):
            if judge in self.s.policy.get(domain, "unattested_agents", ()):
                return False  # its route cannot attest a fresh lineage (§12.2)
            return UNKNOWN not in authors and judge not in authors  # a fresh attested lineage, disjoint
        if not judge.startswith("human:"):
            return False
        # a human outside the known authors can answer content of unknown authorship by presenting a
        # NON_AUTHORSHIP_ATTESTATION, which classification then requires (§5.10 (f)): eligible, never stranded
        return judge not in authors

    def owner_exception(self, judge: str, authors: frozenset[str], domain: str | None) -> bool:
        return owner_exception(self.s.policy, judge, authors, domain)

    def acts(self, frame: Any) -> bool:
        """Whether a record declaring ``frame`` would act in this state (§5.2)."""

        if frame == "ADMITTED":
            return True
        task = self.s.enactment(frame["transformation"])
        if task is not None and task in self.s.integrated:
            return True
        return self.s.frame is not None and task is not None and task == self.s.frame.enactment

    def frame_judging(self, record: dict[str, Any]) -> Any:
        """A record about a transformation declares its frame (§7.5); every other route record the admitted one."""

        return record["frame"] if is_work(record) and "transformation" in record["target"] else "ADMITTED"

    def routes(self, adverse_id: str, vetoed_id: str, basis_holds: Any = None) -> Routes:
        s = self.s
        a, z = s.record(adverse_id), s.record(vetoed_id)
        domain = self.j.domain_of(a)
        owner = self.j.owner(a)
        adjudicators = [] if self.j.unowned(a) else list(s.policy.get(domain, "adjudicators", [owner] if owner else []))
        objected = self.j.judged_authors(adverse_id)
        reached = self.j.judged_authors(vetoed_id)
        failing = a["kind"] == "EVIDENCE_ASSESSMENT"
        supersession_acts = self.acts(self.frame_judging(a))
        out: set[str] = set()

        def can(judge: str | None, authors: frozenset[str]) -> bool:
            if judge is None:
                return False
            return self.independent(judge, authors, domain) or (failing and self.owner_exception(judge, authors, domain))

        if a["actor_class"] == "HUMAN" and supersession_acts and can(a["actor"], objected):
            out.add("1:reassessment")
        if supersession_acts and can(owner, objected):
            out.add("2:owner-supersession")
        if is_work(a) or a["kind"] == "PLAN_ACCEPTANCE":
            holds = basis_holds(vetoed_id) if basis_holds else True
            relief_acts = self.acts(self.frame_judging(z))
            if holds and relief_acts:
                if a["actor_class"] == "HUMAN" and self.independent(a["actor"], reached, domain):
                    out.add("3:relief-by-author")
                if owner and self.independent(owner, reached, domain):
                    out.add("3:relief-by-owner")
        if failing and can(owner, objected):
            out.add("immateriality-by-owner")
        if any(can(judge, objected) for judge in adjudicators):
            out.add("4:upheld-challenge")
        return Routes(frozenset(out))


__all__ = ["ADVERSE", "Judgments", "PASSING", "REQUIREMENT", "RouteEligibility", "Routes", "adverse", "is_work",
           "passing"]
