"""Plan facts: lint and the plan invariants, control tightening and partition lint (catalogue §11.3, §13.2-§13.7).

All of it is S3 and mechanical, a function of the plan unit's content in a
state and of ``Σ`` there; Admission enforces lint at plan-unit admission in
Phase F, and until then a plan failing lint leaves its changed items
non-issuable (Phase E reading E5). Lint establishes form only (§13.2).

Write scopes, affected units and protected surfaces resolve to byte regions of
the state's tree: a unit to its region, ``dir/`` to every governed file under
it, any other path to that whole file (which may not exist yet). Containment
and intersection are by bytes, so naming a unit's whole file is never narrower
than naming the unit.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cached_property, lru_cache
from typing import Any

from ssds.content import (
    ABSENT,
    REVIEW,
    Check,
    Contract,
    EvidenceVerifier,
    Item,
    ItemFailure,
    ItemPart,
    Plan,
    Ref,
    TreeView,
    in_full,
    jcs,
    named_spans,
    parse_term,
    plans,
)

from .library import check_problems
from .state import BUDGET_CAP, Policy

#: Atoms: ("prefix", p), ("file", path) or ("span", path, start, end).
Atom = tuple[Any, ...]
IMPLEMENTER = frozenset({"IMPLEMENT", "REPAIR", "MIGRATE", "AUTHOR", "DOCUMENT"})
NOT_AUTHORITY = frozenset({"IMPLEMENT", "REPAIR", "MIGRATE", "DOCUMENT"})
#: Item layer for dependency direction (Phase E reading E21): an item depends only on its own or higher layers.
_LAYER = {"D1": 1, "D2": 2, "D3": 3}


@dataclass(frozen=True, order=True)
class LintFinding:
    code: str  # PARSE | OBJECTIVE | TOPOLOGY | UNRESOLVED | REF | SCOPE | DOMAIN | GATES | VERIFIER | SLOTS | COVERAGE | BUDGET
    item: str | None  # the item part, or None for a plan-level finding
    detail: str


# -- scopes as byte regions ---------------------------------------------------------------------------


def resolve(view: TreeView, entries: Iterable[str]) -> tuple[list[Atom], list[str]]:
    """Atoms of scope entries in ``view``, and the entries that do not resolve."""

    atoms: list[Atom] = []
    problems: list[str] = []
    for entry in entries:
        if entry in view.structure.units:
            region = view.regions.get(entry)
            if region is ABSENT or region is None:
                problems.append(f"unit {entry} is ABSENT")
                continue
            atoms.extend(("span", s.path, s.start, s.end) for s in region)
            continue
        try:
            term = parse_term({"prefix": entry} if entry.endswith("/") else {"path": entry})
        except Exception:  # noqa: BLE001 - the term grammar's own refusal
            problems.append(f"{entry!r} is neither a unit nor a path")
            continue
        atoms.append(("prefix", term.file) if term.kind == "prefix" else ("file", term.file))
    return atoms, problems


def _length(view: TreeView, path: str) -> int | None:
    entry = view.tree.get(path)
    return entry.size if entry is not None else None


def _within(view: TreeView, inner: Atom, outer: Atom) -> bool:
    kind = outer[0]
    if kind == "prefix":
        return inner[1].startswith(outer[1])
    if inner[0] == "prefix":
        return False
    if kind == "file":
        return inner[1] == outer[1]
    if inner[1] != outer[1]:
        return False
    if inner[0] == "file":
        length = _length(view, inner[1])
        return length is not None and outer[2] == 0 and outer[3] >= length
    return outer[2] <= inner[2] and inner[3] <= outer[3]


def contained(view: TreeView, inner: list[Atom], outer: list[Atom]) -> bool:
    """Every inner atom lies inside one outer atom (spans of one file may also be covered by several)."""

    for atom in inner:
        if any(_within(view, atom, o) for o in outer):
            continue
        if atom[0] == "span":
            spans = sorted((o[2], o[3]) for o in outer if o[0] == "span" and o[1] == atom[1])
            reach = atom[2]
            for start, end in spans:
                if start <= reach < end:
                    reach = end
            if reach >= atom[3]:
                continue
        return False
    return True


def intersects(view: TreeView, atoms: list[Atom], path: str, start: int, end: int) -> bool:
    for atom in atoms:
        if atom[0] == "prefix" and path.startswith(atom[1]):
            return True
        if atom[0] == "file" and atom[1] == path:
            return True
        if atom[0] == "span" and atom[1] == path and atom[2] < end and start < atom[3]:
            return True
        if atom[0] == "span" and atom[1] == path and start == end == atom[2]:
            return True
    return False


def units_in(view: TreeView, atoms: list[Atom]) -> frozenset[str]:
    """Every unit whose region meets the atoms."""

    found = set()
    for uid, region in view.regions.items():
        if region is ABSENT or region is None:
            continue
        if any(intersects(view, atoms, s.path, s.start, s.end) for s in region):
            found.add(uid)
    return frozenset(found)


# -- control tightening (§13.4) ----------------------------------------------------------------------


#: The item fields control tightening holds fixed (§13.4). One list, read by ``tightens`` and by ``meet_key`` through
#: ``fixed_values``, so the order and the plan-acceptance reach cannot drift apart (gate-lift plan R130).
FIXED_FIELDS = ("id", "kind", "authority", "specialist", "objective", "governing", "acceptance_criteria", "affected",
                "gates", "depends_on")


def fixed_values(item: Item) -> dict[str, Any]:
    """Every value ``⊑`` holds fixed (§13.4): the item's ``FIXED_FIELDS``, and whether it has a contract and, if so,
    the contract's obligations (each id with its statement and verifier: adding or removing one is R2), artifacts,
    evidence and memory ``terms`` (S-10 item 7: any ``terms`` change is R2). The memory ``bind`` and the intents are
    tightenable, so they are not here."""

    out: dict[str, Any] = {name: getattr(item, name) for name in FIXED_FIELDS}
    contract = item.contract
    out["contract"] = None if contract is None else (
        tuple(sorted(((o.id, o.statement, o.verifier) for o in contract.obligations), key=lambda o: o[0])),
        contract.artifacts, contract.evidence, contract.memory_terms)
    return out


def tightens(old: Item, old_prose: bytes, new: Item, new_prose: bytes, view: TreeView) -> bool:
    """``old ⊑ new``: byte-identical prose, every ``fixed_values`` entry unchanged, and every other field unchanged or
    moved in its tightening direction."""

    if old_prose != new_prose or fixed_values(old) != fixed_values(new):
        return False
    a, b = old.contract, new.contract
    if a is None or b is None:
        return a is b
    if b.scientific != a.scientific and not (a.scientific == "NOT_APPLIES" and b.scientific == "APPLIES"):
        return False
    if b.budget > a.budget:
        return False
    old_scope, old_problems = resolve(view, a.write_scope)
    new_scope, new_problems = resolve(view, b.write_scope)
    if old_problems or new_problems or not contained(view, new_scope, old_scope):
        return False
    old_deps, new_deps = dict(a.dependencies), dict(b.dependencies)
    if not set(new_deps) <= set(old_deps) or any(not set(v) <= set(old_deps[k]) for k, v in new_deps.items()):
        return False
    if not (set(b.evidence_specs) <= set(a.evidence_specs) and set(b.homes) <= set(a.homes)):
        return False
    if not set(a.frozen) <= set(b.frozen):
        return False
    new_obligations = {o.id: o for o in b.obligations}  # the same ids, statements and verifiers (``fixed_values``)
    if any(c not in new_obligations[ob.id].secondary for ob in a.obligations for c in ob.secondary):
        return False
    if not (set(a.slots) <= set(b.slots) and set(a.triggers) <= set(b.triggers)):
        return False
    return memory_tightens(a.memory_bind, a.memory_terms, a.change_intent, b.memory_bind, b.memory_terms,
                           b.change_intent)


def memory_tightens(old_bind: tuple[str, ...], old_terms: tuple[str, ...], old_intent: tuple[str, ...],
                    new_bind: tuple[str, ...], new_terms: tuple[str, ...], new_intent: tuple[str, ...]) -> bool:
    """Manual §13.4 for the contract's ``memory`` and ``change_intent`` (S-10 item 7; A10 §7 #18; gate-lift L2b,
    replacing L1a's R11): added ``bind`` entries and added intents tighten (more required candidates and triggers);
    any ``terms`` change is R2, since under the cap a new term can displace a candidate the accepted revision
    required (§16.11 (d)); removing an entry or an intent loosens. ``terms`` are compared as written, so a reordering
    is a change (S-10: "any ``terms`` change"); ``bind: [PEM]`` and a list of entries are different sets, so moving
    between them is R2 (the narrower reading)."""

    if tuple(old_terms) != tuple(new_terms):
        return False
    return set(old_bind) <= set(new_bind) and set(old_intent) <= set(new_intent)


def work_key(item: Item, prose: bytes) -> str:
    """The key of an item's work: its prose and fixed fields (§13.4, §10.4; SD-52).

    The fixed fields are those control tightening keeps unchanged: everything but the tightenable fields
    (write scope, dependency allowance, evidence specifications, homes, frozen interface, secondary checks,
    slots, triggers, budget, the ``scientific`` flag)."""

    contract = item.contract
    fixed = {
        "id": item.id, "kind": item.kind, "authority": item.authority, "specialist": item.specialist,
        "objective": item.objective.name, "governing": [list(g) for g in item.governing],
        "acceptance_criteria": [list(c) for c in item.acceptance_criteria], "affected": list(item.affected),
        "gates": list(item.gates), "depends_on": list(item.depends_on),
        "obligations": None if contract is None else [
            [o.id, o.statement.name, repr(o.verifier)] for o in contract.obligations],
        "artifacts": None if contract is None else list(contract.artifacts),
        "evidence": None if contract is None else list(contract.evidence),
    }
    return "sha256:" + hashlib.sha256(prose + b"\x00" + jcs(fixed)).hexdigest()


def _jsonable(value: Any) -> Any:
    """A ``fixed_values`` entry as JSON: a reference by its name, a verifier by its ``repr`` (as ``work_key``)."""

    if isinstance(value, Ref):
        return value.name
    if isinstance(value, (Check, EvidenceVerifier)):
        return repr(value)
    if isinstance(value, (tuple, list)):
        return [_jsonable(v) for v in value]
    return value


#: A reference's stable identity in an item: its ``objective``, or the statement of the obligation with that id. The
#: referenced spans are keyed and ordered by it, as ``fixed_values`` orders the obligations by id, so reordering the
#: obligations changes neither (Codex K2 on the build).
OBJECTIVE_REF = "objective"


def item_refs(item: Item) -> tuple[tuple[str, Ref], ...]:
    """``item``'s references with their identities, in the canonical order (``OBJECTIVE_REF``, then by obligation id)."""

    obligations = () if item.contract is None else tuple(sorted(item.contract.obligations, key=lambda o: o.id))
    return ((OBJECTIVE_REF, item.objective), *((f"obligation:{o.id}", o.statement) for o in obligations))


def meet_key(item: Item, prose: bytes, referenced: tuple[tuple[str, tuple[bytes, ...]], ...]) -> str:
    """The content part of the meet of an item revision (catalogue §5.10 (b)'s ``PLAN_ACCEPTANCE`` row, §13.4; SD-184,
    SD-186; gate-lift plan R130): two item revisions, in any item or plan, have a common tightening exactly when their
    keys are equal and their memory bindings are compatible (``bindings_meet``), the one test that is pairwise.

    The key is the item's prose with the bytes of every Objective span its references name (``referenced``: each
    reference's identity with its spans, in ``item_refs`` order, read at the judgment's or target's Objective revision;
    §13.4 counts that span as item prose), and every value ``⊑`` holds fixed (``fixed_values``) but the ``item`` key,
    which names the item rather than what was judged. It is not ``work_key``, which holds ``id`` and omits the memory
    ``terms``. The tightenable fields have a common tightening whatever their values (the meet need not be lint-valid:
    a disjoint ``write_scope`` still meets), so they are not in it; the memory binding has one only between compatible
    forms, which no equality key realizes (compatibility is not transitive), so it is not in it either."""

    fixed = {name: _jsonable(value) for name, value in fixed_values(item).items() if name != "id"}
    spans = [[identity, [hashlib.sha256(span).hexdigest() for span in found]] for identity, found in referenced]
    return "sha256:" + hashlib.sha256(prose + b"\x00" + jcs({"fixed": fixed, "referenced": spans})).hexdigest()


def binding_form(item: Item) -> str | None:
    """The form of an item's memory binding (S-10 item 7; ``content.plan``'s grammar): ``"PEM"`` (the whole memory),
    ``"ENTRIES"`` (PEM entry ids) or None (no binding)."""

    bind = item.contract.memory_bind if item.contract is not None else ()
    return None if not bind else "PEM" if tuple(bind) == ("PEM",) else "ENTRIES"


def bindings_meet(a: str | None, b: str | None) -> bool:
    """SD-186: two memory bindings have a common tightening (``memory_tightens`` adds entries; a mixed binding is
    outside the grammar) exactly when they have the same form or either is empty."""

    return a is None or b is None or a == b


# -- partition lint (§13.7) --------------------------------------------------------------------------


def partition_violations(obligations: set[str], write_scope: list[Atom], parts: list[tuple[set[str], list[Atom]]],
                         order: set[tuple[int, int]], view: TreeView, undischarged: set[str] | None = None) -> list[str]:
    """Parts' obligation sets partition the item's (undischarged ones for a re-partition) exactly; their
    write scopes are pairwise disjoint subsets of the item's; their order is acyclic."""

    problems = []
    wanted = obligations if undischarged is None else undischarged
    shares = [set(p[0]) for p in parts]
    if set().union(*shares) != wanted or sum(len(s) for s in shares) != len(wanted):
        problems.append("the parts' obligation sets do not partition the item's obligations")
    for index, (_, scope) in enumerate(parts):
        if not contained(view, scope, write_scope):
            problems.append(f"part {index}'s write scope is not within the item's")
        for other in range(index + 1, len(parts)):
            if any(a[0] == "span" and intersects(view, parts[other][1], a[1], a[2], a[3]) for a in scope) or any(
                    a[0] != "span" and any(_within(view, b, a) or _within(view, a, b) for b in parts[other][1])
                    for a in scope):
                problems.append(f"parts {index} and {other} share write scope")
    graph = {i: {b for a, b in order if a == i} for i in range(len(parts))}
    if any(not (0 <= a < len(parts) and 0 <= b < len(parts)) for a, b in order) or _cyclic(graph):
        problems.append("the parts' order is not acyclic")
    return problems


def _cyclic(graph: dict[Any, set[Any]]) -> bool:
    state: dict[Any, int] = {}

    def visit(node: Any) -> bool:
        if state.get(node) == 1:
            return True
        if state.get(node) == 2:
            return False
        state[node] = 1
        if any(visit(n) for n in graph.get(node, ())):
            return True
        state[node] = 2
        return False

    return any(visit(node) for node in list(graph))


# -- slots and coverage (§13.3, §13.5) ---------------------------------------------------------------


def required_slots(item: Item) -> frozenset[str]:
    """Slots an item's kind, authority domain, specialist and ``scientific`` flag trigger (§13.5; reading E22)."""

    contract = item.contract
    scientific = contract is not None and contract.scientific == "APPLIES"
    slots = {"claims", "unverified_assumptions"}
    if item.kind in IMPLEMENTER:
        slots.add("deviations")
    if scientific or item.kind == "INVESTIGATE":
        slots.add("findings")
    if scientific:
        slots |= {"null_envelope", "variant_search", "tension_search", "choices", "retention", "delegate_returns"}
    if item.kind == "AUTHOR":
        slots.add("o1_content")  # §13.3: every AUTHOR item; NONE with a reason where it is not scientific software
    if item.kind == "AUTHOR" and item.authority in ("D1", "D2"):
        slots.add("revision_assessments")
    if item.kind == "INVESTIGATE" and item.specialist == "MAINTENANCE_AUDIT":
        slots.add("audit_conclusion")
    return frozenset(slots)


# -- memory occasions and the memory slots owed (Manual §16.11 (b), (c), (h); S-10 items 2, 7, 10; L2b) -----------

#: S-10 item 2's occasion keys, one per row of §16.11 (b)'s table. ``binding`` activates; every other is an
#: assessment occasion, answered in ``pem_activation`` (L1a's R8; ``ssds.ledger.schema.OCCASIONS``).
BINDING, MIGRATION, MATURE_CHANGE, REVERT_RESTORATION, RECURRENCE = (
    "binding", "migration", "mature_change", "revert_restoration", "recurrence")
TAG_MATCH = "policy:tag_match"  # C1: ``[pem] triggers = ["tag_match"]``, a non-empty tag-match candidate set
ACTIVATED, ASSESSMENT = "ACTIVATED", "ASSESSMENT"
#: §16.11 (b)'s mature row: "rework of mature semantics or concretization; replacement or consolidation of mature
#: machinery; optimization or scaling".
MATURE_INTENTS = frozenset({"rework", "replacement", "consolidation", "optimization", "scaling"})
REVERT_INTENTS = frozenset({"revert", "restoration"})
#: §16.11 (h) / S-10 item 10: the intents whose items' results owe ``closeout_learning``; ``migration`` is not one.
CLOSEOUT_INTENTS = MATURE_INTENTS | REVERT_INTENTS
PEM_ACTIVATION, HISTORICAL_APPLICABILITY, CLOSEOUT_LEARNING = (
    "pem_activation", "historical_applicability", "closeout_learning")


def occasions(item: Item | None, written: Iterable[str] = (), mature: Iterable[str] = (), *, detected: bool = False,
              recurrence: bool = False, tag_match: bool = False) -> dict[str, str]:
    """Occasion key -> effect (``ACTIVATED`` or ``ASSESSMENT``), one per row of Manual §16.11 (b)'s table, however
    many of its sources fire (S-10 item 2: "a row fired by several sources … is one occasion, owing one answer").

    ``item`` is the item revision the work is bound to (None for work no item names); ``written`` the units its
    write scope holds; ``mature`` the units ``[pem] mature`` tags (C1); ``detected`` the revert predicate or a
    restoration on the candidate (§16.11 (b); ``Frame.reverted``, ``Frame.restored``); ``recurrence`` a decision
    recurrence detection creates or holds (§15.7, SD-133); ``tag_match`` a non-empty tag-match candidate set under
    ``[pem] triggers`` (C1). Occasions never depend on the reader: the owner text they inject is E3 even with no
    PEM root (§16.11 (a)); only the slots owed do (``memory_slots``)."""

    contract = item.contract if item is not None else None
    intent = set(contract.change_intent) if contract is not None else set()
    out: dict[str, str] = {}
    if contract is not None and contract.memory_bind:
        out[BINDING] = ACTIVATED
    if (item is not None and item.kind == "MIGRATE") or "migration" in intent:
        out[MIGRATION] = ASSESSMENT
    if intent & MATURE_INTENTS or set(written) & set(mature):
        out[MATURE_CHANGE] = ASSESSMENT
    if intent & REVERT_INTENTS or detected:
        out[REVERT_RESTORATION] = ASSESSMENT
    if recurrence:
        out[RECURRENCE] = ASSESSMENT
    if tag_match:
        out[TAG_MATCH] = ASSESSMENT
    return out


def closeout_owed(item: Item | None, detected: bool = False) -> bool:
    """§16.11 (h), S-10 item 10: a ``REPAIR`` item, a ``change_intent`` meeting the closeout intents, or a candidate
    carrying a detected revert or restoration owes ``closeout_learning``; ``migration`` alone does not."""

    contract = item.contract if item is not None else None
    intent = set(contract.change_intent) if contract is not None else set()
    return item is not None and (item.kind == "REPAIR" or bool(intent & CLOSEOUT_INTENTS) or detected)


def memory_slots(fired: dict[str, str], *, owed: bool, activates: bool = False, closeout: bool = False) -> frozenset[str]:
    """The memory slots a result owes (§16.11 (c), (h); S-10 item 7): ``pem_activation`` when an assessment
    occasion fires; ``historical_applicability`` when the binding occasion fires or an answer activates (A10 §7 #2);
    ``closeout_learning`` for the owed classes. None at all unless ``owed``: the reader is pinned and a PEM root is
    named (C3; S-10 §O-9, §16.11 (a)'s E3). The reader's state does not change what is owed: while it is
    ``UNREADABLE`` an owed slot may be ``NONE`` with ``PEM_UNAVAILABLE`` (§16.11 (g); SD-145)."""

    if not owed:
        return frozenset()
    out = set()
    if any(effect == ASSESSMENT for effect in fired.values()):
        out.add(PEM_ACTIVATION)
    if BINDING in fired or activates:
        out.add(HISTORICAL_APPLICABILITY)
    if closeout:
        out.add(CLOSEOUT_LEARNING)
    return frozenset(out)


def activates(value: Any) -> bool:
    """A ``pem_activation`` answer that activates memory: any typed entry with ``activates: true`` (§16.11 (c))."""

    return isinstance(value, list) and any(isinstance(e, dict) and e.get("activates") is True for e in value)


def _evidence_obligation(verifier: Any) -> bool:
    return isinstance(verifier, EvidenceVerifier) or (
        isinstance(verifier, Check) and verifier.template == "OBLIGATION.required_evidence")


def required_evidence_specs(contract: Contract) -> frozenset[str]:
    """The contract's required specifications, from all three sources (gate-lift §4.7 R58, R72-R73)."""

    specs = set(contract.evidence)
    for ob in contract.obligations:
        if isinstance(ob.verifier, EvidenceVerifier):
            specs.add(ob.verifier.spec)
        for check in (ob.verifier, *ob.secondary):
            if isinstance(check, Check) and check.template == "OBLIGATION.required_evidence":
                spec = dict(check.params).get("spec")
                if isinstance(spec, str):
                    specs.add(spec)
    return frozenset(specs)


def protected_surfaces(view: TreeView, policy: Policy, policy_path: str | None) -> list[Atom]:
    """The one owner of the protected surfaces in a tree (§25.3, reading F14): the policy unit ``ssds.policy``,
    the policy file and the entries the policy lists, resolved in ``view``. Every other surface §25.3 names lives
    outside any product tree and is reached only by records."""

    entries = list(policy.flow("protected_surfaces"))
    if "ssds.policy" in view.structure.units:
        entries.append("ssds.policy")
    atoms, _ = resolve(view, entries)
    if policy_path:
        atoms.append(("file", policy_path))
    return atoms

class PlanFacts:
    """Plans, items, lint and amendment classes in one state."""

    def __init__(self, state: Any) -> None:
        self.s = state
        self.view: TreeView = state.view

    @cached_property
    def policy(self) -> Policy:
        return self.s.policy

    @cached_property
    def plans(self) -> dict[str, Plan]:
        return plans(self.view)

    @cached_property
    def items(self) -> dict[str, tuple[str, ItemPart]]:
        """Item part unit -> (plan subject, part)."""

        return {unit: (subject, part) for subject, plan in self.plans.items() for unit, part in plan.items.items()}

    def prose(self, part: ItemPart, view: TreeView | None = None) -> bytes:
        return part.prose((view or self.view).tree[part.path].data)

    # -- lint -----------------------------------------------------------------------------------

    @cached_property
    def lint(self) -> dict[str, tuple[LintFinding, ...]]:
        """Plan subject -> every lint and plan-invariant finding of its current content."""

        return {subject: tuple(sorted(self._lint_plan(subject, plan))) for subject, plan in self.plans.items()}

    def item_lint(self, unit: str) -> tuple[LintFinding, ...]:
        subject, _ = self.items[unit]
        return tuple(f for f in self.lint[subject] if f.item in (unit, None))

    def _lint_plan(self, subject: str, plan: Plan) -> list[LintFinding]:
        out: list[LintFinding] = []
        if plan.objective is None:
            out.append(LintFinding("OBJECTIVE", None, "the plan has no single part headed Objective"))
        parsed = {unit: part.parsed for unit, part in plan.items.items()}
        ids: dict[str, str] = {}
        for unit, item in parsed.items():
            if isinstance(item, ItemFailure):
                out.append(LintFinding("PARSE", unit, f"{item.reason}: {item.detail}"))
                continue
            if item.id in ids:
                out.append(LintFinding("TOPOLOGY", unit, f"item id {item.id} repeats {ids[item.id]}"))
            ids.setdefault(item.id, unit)
        by_id = {item.id: (unit, item) for unit, item in parsed.items() if isinstance(item, Item)}
        graph = {item.id: set(item.depends_on) for _, item in by_id.values()}
        for unit, item in by_id.values():
            for dep in item.depends_on:
                if dep not in by_id:
                    out.append(LintFinding("TOPOLOGY", unit, f"depends on unknown item {dep}"))
                elif "INVESTIGATE" not in (item.kind, by_id[dep][1].kind) and _layer(by_id[dep][1]) > _layer(item):
                    out.append(LintFinding("TOPOLOGY", unit, f"depends on {dep}, a lower layer"))
        if _cyclic(graph):
            out.append(LintFinding("TOPOLOGY", None, "item dependencies are cyclic"))
        for unit, item in by_id.values():
            out.extend(self._lint_item(plan, unit, item))
        return out

    def _lint_item(self, plan: Plan, unit: str, item: Item) -> list[LintFinding]:
        out: list[LintFinding] = []

        def err(code: str, detail: str) -> None:
            out.append(LintFinding(code, unit, detail))

        structure = self.view.structure
        for ref in item.refs:
            found = len(plan.resolve_ref(unit, ref))
            if found != 1:
                err("REF", f"#{ref.name} resolves to {found} spans in the item and the Objective, not one")
        for governing, _ in item.governing:
            if governing not in structure.units:
                err("UNRESOLVED", f"governing unit {governing} is not in Σ")
        affected, problems = resolve(self.view, item.affected)
        for problem in problems:
            err("UNRESOLVED", f"affected: {problem}")
        specs = {u for u in structure.units if structure.kind(u) == "EVIDENCE_SPEC"}
        for criterion, evidence in item.acceptance_criteria:
            if evidence != REVIEW and evidence not in specs:
                err("UNRESOLVED", f"acceptance criterion {criterion} names no evidence specification ({evidence})")
        contract = item.contract
        if contract is None:
            return out  # an item without a contract owes CONTRACT (§10.2); there is nothing more to lint
        scope, problems = resolve(self.view, contract.write_scope)
        for problem in problems:
            err("UNRESOLVED", f"write scope: {problem}")
        if not contained(self.view, scope, affected):
            err("SCOPE", "the write scope is not within the item's affected units")
        touched = units_in(self.view, scope)
        protected = self.protected()
        if any(intersects(self.view, protected, a[1], a[2], a[3]) if a[0] == "span" else
               any(_within(self.view, p, a) or _within(self.view, a, p) for p in protected) for a in scope):
            err("SCOPE", "the write scope holds a protected surface")
        kinds = {u: structure.kind(u) for u in touched}
        if any(k == "PLAN" for k in kinds.values()):
            err("SCOPE", "the write scope holds a plan unit")
        for spec in sorted(u for u, k in kinds.items() if k == "EVIDENCE_SPEC" and u not in contract.evidence_specs):
            err("SCOPE", f"the write scope holds evidence specification {spec}, not named in evidence_specs")
        for spec in contract.evidence_specs:
            if spec not in specs:
                err("UNRESOLVED", f"evidence_specs names {spec}, not an evidence specification")
        # The domain rule (§13.2): D1-D3 content changes only through an AUTHOR item of that one domain.
        if item.kind in NOT_AUTHORITY:
            for u in sorted(u for u, k in kinds.items() if k in ("D1", "D2", "D3")):
                err("DOMAIN", f"an {item.kind} write scope holds {kinds[u]} unit {u}")
        elif item.kind == "AUTHOR":
            allowed = {item.authority, "MANIFEST", "EVIDENCE_RECORD"}
            for u in sorted(touched):
                if kinds[u] not in allowed and u not in contract.evidence_specs:
                    err("DOMAIN", f"an AUTHOR {item.authority} write scope holds {kinds[u]} unit {u}")
        domains = {item.authority} if item.kind == "AUTHOR" else {k for k in kinds.values() if k in ("D1", "D2", "D3", "D4")}
        for domain in sorted(d for d in domains if d):
            for gate in self.policy.get(domain, "gates"):
                if gate not in item.gates:
                    err("GATES", f"policy requires gate {gate} for {domain}")
        for ob in contract.obligations:
            verifier = ob.verifier
            if isinstance(verifier, Check):
                for problem in check_problems(verifier.template, dict(verifier.params)):
                    err("VERIFIER", f"obligation {ob.id}: {problem}")
                spec = dict(verifier.params).get("spec")
                if verifier.template == "OBLIGATION.required_evidence" and spec is not None and not (
                        isinstance(spec, str) and spec in specs):
                    err("VERIFIER", f"obligation {ob.id} names {in_full(str, spec)}, not an evidence specification")
            elif isinstance(verifier, EvidenceVerifier):
                if verifier.spec not in specs:
                    err("VERIFIER", f"obligation {ob.id} names {verifier.spec}, not an evidence specification")
                if verifier.runner not in self.policy.runners:  # Phase E reading E20; Phase F step 9a
                    err("VERIFIER", f"obligation {ob.id} names runner class {verifier.runner}, not designated in policy")
            for check in ob.secondary:
                for problem in check_problems(check.template, dict(check.params)):
                    err("VERIFIER", f"obligation {ob.id} secondary: {problem}")
        for spec in contract.evidence:
            if spec not in specs:
                err("UNRESOLVED", f"expectations.evidence names {spec}, not an evidence specification")
        required = required_evidence_specs(contract)
        evidences = {s for s, relation, _, _ in self.view.authored_relations() if relation == "EVIDENCES"}
        for spec in sorted(required & (specs - evidences)):
            err("VERIFIER", f"its evidence specification {spec} evidences no claim (R72)")
        checks = [c for ob in contract.obligations for c in (ob.verifier, *ob.secondary) if isinstance(c, Check)]
        if not required and any(c.template == "OBLIGATION.evidence_basis_fields" for c in checks):
            err("VERIFIER", "OBLIGATION.evidence_basis_fields with no required evidence (R73)")
        missing = required_slots(item) - set(contract.slots)
        if missing:
            err("SLOTS", f"required slots missing: {sorted(missing)}")
        out.extend(LintFinding("COVERAGE", unit, d) for d in self._coverage(item, kinds))
        if contract.budget > BUDGET_CAP:
            err("BUDGET", f"budget {in_full(str, contract.budget)} exceeds the system cap {BUDGET_CAP}")
        return out

    def protected(self) -> list[Atom]:
        return protected_surfaces(self.view, self.policy, getattr(self.s.h, "policy_path", None))

    def _coverage(self, item: Item, kinds: dict[str, str | None]) -> list[str]:
        """Minimum verifier coverage per item kind (§13.3); the ACCEPT obligation of an AUTHOR item is
        derived for its subject (§10.2), not a contract obligation (reading E22)."""

        contract = item.contract
        assert contract is not None
        out = []
        verifiers = [o.verifier for o in contract.obligations]
        reviews = sum(1 for v in verifiers if v == REVIEW)
        evidence = sum(1 for v in verifiers if _evidence_obligation(v))
        if item.kind in ("IMPLEMENT", "REPAIR") and "D4" in kinds.values():
            if not evidence:
                out.append(f"an {item.kind} item changing D4 units needs an EVIDENCE obligation")
            if not reviews:
                out.append(f"an {item.kind} item changing D4 units needs a REVIEW obligation")
        if {"D4", "EVIDENCE_SPEC"} & set(kinds.values()):
            for ob in contract.obligations:
                families = {c.template.split(".")[0] for c in ob.secondary}
                if not {"TEST_INTEGRITY", "BOUNDARY"} <= families:
                    out.append(f"obligation {ob.id} needs TEST_INTEGRITY and BOUNDARY secondary checks")
        if item.kind == "REPAIR" and not (evidence or reviews):
            out.append("a REPAIR item needs a regression EVIDENCE obligation or a REVIEW stating why none exists")
        if item.kind in ("MIGRATE", "AUTHOR", "INVESTIGATE", "DOCUMENT") and not reviews:
            out.append(f"an {item.kind} item needs a REVIEW obligation")
        return out

    # -- control tightening against an accepted revision -------------------------------------------

    def item_at(self, unit: str, rev: str) -> tuple[TreeView, ItemPart] | None:
        """The item part at revision ``rev``, from the latest admitted view that has it."""

        for k in range(self.s.n, -1, -1):
            view = self.s.h.view(k)
            if unit in view.structure.units and view.rev(unit) == rev:
                for plan in plans(view).values():
                    if unit in plan.items:
                        return view, plan.items[unit]
                return None
        return None

    def _span_at(self, unit: str, rev: str) -> tuple[TreeView, Any] | None:
        """The latest admitted view holding ``unit`` at ``rev``, with the unit's one span there, or None."""

        for k in range(self.s.n, -1, -1):
            view = self.s.h.view(k)
            if unit in view.structure.units and view.rev(unit) == rev:
                region = view.regions.get(unit)
                return (view, region[0]) if region is not ABSENT and region is not None and len(region) == 1 else None
        return None

    def referenced(self, view: TreeView, part: ItemPart,
                   objective: Any) -> tuple[tuple[str, tuple[bytes, ...]], ...] | None:
        """The bytes of every span each reference of item ``part`` (read in ``view``) names in the Objective part at
        revision ``objective`` (``{unit, rev}``), with the reference's identity, in ``item_refs`` order (§13.4 counts
        them as item prose; gate-lift plan R130). A reference that names a span in the item's own part reads no
        Objective (that span is in its prose already, and lint allows one span only), so an item whose references all
        resolve there needs none and gets ``()`` (same-family N5). None only when a reference needs the Objective and
        that revision cannot be read as one span."""

        assert isinstance(part.parsed, Item)
        data = view.tree[part.path].data
        needed = [(identity, ref) for identity, ref in item_refs(part.parsed)
                  if not named_spans(part.path, data, part.span, ref.name)]
        if not needed:
            return ()
        found = self._span_at(objective.get("unit"), objective.get("rev")) if isinstance(objective, dict) else None
        if found is None:
            return None
        there, span = found
        text = there.tree[span.path].data
        return tuple((identity, tuple(text[s.start : s.end] for s in named_spans(span.path, text, span, ref.name)))
                     for identity, ref in needed)

    @lru_cache(maxsize=None)  # noqa: B019 -- one PlanFacts per state
    def _meet(self, unit: str, rev: str, objective_unit: Any, objective_rev: Any) -> tuple[str, str | None] | None:
        found = self.item_at(unit, rev)
        if found is None or not isinstance(found[1].parsed, Item):
            return None
        view, part = found
        referenced = self.referenced(view, part, {"unit": objective_unit, "rev": objective_rev})
        if referenced is None:
            return None
        return meet_key(part.parsed, self.prose(part, view), referenced), binding_form(part.parsed)

    def meet(self, unit: str, rev: str, objective: Any) -> tuple[str, str | None] | None:
        """``(meet_key, binding_form)`` of item revision ``(unit, rev)`` read under Objective revision ``objective``
        (``{unit, rev}``), or None when either cannot be resolved (an unparseable item, which is never issuable).
        Cached per ``(unit, rev, objective revision)``: the referenced spans read the Objective (gate-lift plan R130)."""

        objective = objective if isinstance(objective, dict) else {}
        return self._meet(unit, rev, objective.get("unit"), objective.get("rev"))

    def meet_key(self, unit: str, rev: str, objective: Any) -> str | None:
        found = self.meet(unit, rev, objective)
        return None if found is None else found[0]

    def meets(self, a: tuple[str, str | None] | None, b: tuple[str, str | None] | None) -> bool:
        """Two resolved revisions (``meet``'s values) have a common tightening (SD-186): equal keys and compatible
        memory bindings, a pairwise test."""

        return a is not None and b is not None and a[0] == b[0] and bindings_meet(a[1], b[1])

    def objective_referenced(self, unit: str, rev: str, objective: Any) -> bool:
        """Whether item revision ``(unit, rev)``'s judged content holds an Objective span at ``objective`` (a reference
        resolves there), or cannot be read, failing closed: whose authors a plan acceptance's independence counts
        (§5.10 (a) "what was judged"; Codex K3 on the build)."""

        found = self.item_at(unit, rev)
        if found is None or not isinstance(found[1].parsed, Item):
            return True
        referenced = self.referenced(found[0], found[1], objective)
        return referenced is None or any(spans for _, spans in referenced)

    def tightens_to_current(self, unit: str, accepted_rev: str) -> bool:
        """``accepted_rev ⊑ cur``: the plan acceptance's conclusion still applies to the current revision."""

        if unit not in self.items:
            return False
        if self.view.rev(unit) == accepted_rev:
            return True
        found = self.item_at(unit, accepted_rev)
        if found is None:
            return False
        old_view, old_part = found
        _, new_part = self.items[unit]
        if not isinstance(old_part.parsed, Item) or not isinstance(new_part.parsed, Item):
            return False
        return tightens(old_part.parsed, self.prose(old_part, old_view), new_part.parsed, self.prose(new_part), self.view)

    def amendment_class(self, unit: str, accepted_rev: str) -> str:
        """``R1`` (control tightening) or ``R2`` against the accepted revision (§11.4, §13.4)."""

        return "R1" if self.tightens_to_current(unit, accepted_rev) else "R2"


def _layer(item: Item) -> int:
    if item.kind == "AUTHOR":
        return _LAYER.get(item.authority or "", 4)
    return 4  # IMPLEMENT, REPAIR, MIGRATE, DOCUMENT; INVESTIGATE is layer-free and never compared
