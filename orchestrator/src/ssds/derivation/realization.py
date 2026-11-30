"""A realization's facts, read by one owner (catalogue §6.3, §17.2, §17.5; Phase F step 9c-ii-i, readings F78, F88).

``fields.execution`` is schema 1's open object; its members are §17.2's, read here under a closed inner shape: the
recorded basis (``tree``, ``context``, ``units``, ``reads``, ``widened``, ``pins``, ``unpinnable``, ``attributes``,
``bounded_by``), the runner (``{class, key}``, the key equal to the actor's ``@<key id>``), its class's recorded
``class_attributes`` and ``observes_outside_reads`` (recorded by value at realization, §6.3), the ``start`` and
``end`` positions (``start ≤ end``), and ``incomplete``, one of §17.2's reasons, present exactly when the outcome is
``INCOMPLETE``, as ``evaluated`` is exactly when it is ``COMPLETE``. The basis members are typed, ``tree``,
``context``, ``units`` and ``bounded_by`` required (F96), so no consumer indexes an unchecked value. A shape outside
this is not well formed: it serves no permissive use, and its adverse uses are unchanged (F88).
``configuration``, when present, is exactly ``{spec, fixed: [[name, value], ...]}`` with non-empty strings
(gate-lift plan §4.7, R60); stored payloads use this same reader.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ssds.content import UNCLASSIFIED, parse_term, recorded_identity
from ssds.ledger.read import CUTOVER_RULESET, L8I_RULESET, L8KN_RULESET, SUPPORTED_SYSTEMS, SYSTEM_RULESET, is_commit

INCOMPLETE_REASONS = frozenset({"FAILED_TO_START", "CRASHED", "TIME_BOUND", "MALFORMED_OUTPUT", "CANCELLED"})
_BASIS = frozenset({"tree", "context", "units", "reads", "widened", "pins", "unpinnable", "attributes", "bounded_by"})
_EXECUTION = _BASIS | {"runner", "class_attributes", "observes_outside_reads", "start", "end", "incomplete"}


@dataclass(frozen=True)
class Realization:
    rid: str
    spec: str
    spec_rev: str
    claims: tuple[tuple[str, str], ...]
    outcome: str
    runner_class: str | None
    runner_key: str | None
    class_attributes: tuple[str, ...]
    observes_outside_reads: bool
    attributes: dict[str, Any]
    unpinnable: bool
    incomplete: str | None
    problems: tuple[str, ...]

    @property
    def well_formed(self) -> bool:
        return not self.problems


def _position(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _strings(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def _term(value: Any) -> bool:
    """A recorded term ``on_minus`` can re-resolve: one of the tree grammar's, or the record-only whole-tree
    fallback. Anything else (a pin among them) is outside the basis's type, so Admission refuses the record
    ``SCHEMA_RECORD`` rather than raising while reading it (Manual §25.4; Phase G step 8b's check, Q4)."""

    if value == {"tracked": "*"}:
        return True
    try:
        parse_term(value)
    except ValueError:
        return False
    return True


def _identified(value: Any) -> bool:
    """A list of ``[term, identity]`` pairs."""

    return isinstance(value, list) and all(isinstance(p, list) and len(p) == 2 and isinstance(p[0], dict)
                                           and _term(p[0]) and isinstance(p[1], str) for p in value)


def basis_problems(execution: Any) -> list[str]:
    """Every way an execution basis's members fall outside their types (F96). Empty for a well-typed basis, which
    ``on_minus`` and ``execution_current`` may then index."""

    if not isinstance(execution, dict):
        return ["the execution is an object"]
    problems = []
    if not is_commit(execution.get("tree")):
        problems.append("tree is a commit")
    context = execution.get("context")
    if not (isinstance(context, dict) and set(context) == {"system", "ignore", "analyzers"}
            and isinstance(context["system"], str) and _strings(context["ignore"]) and _strings(context["analyzers"])):
        problems.append("context is {system, ignore, analyzers}")
    units = execution.get("units")
    if not (isinstance(units, list) and all(isinstance(u, dict) and set(u) == {"unit", "rev", "terms"}
                                            and isinstance(u["unit"], str) and isinstance(u["rev"], str)
                                            and _identified(u["terms"]) for u in units)):
        problems.append("units are {unit, rev, terms}")
    bounded = execution.get("bounded_by")
    if not (bounded == "UNBOUNDED" or _strings(bounded)):
        problems.append('bounded_by is "UNBOUNDED" or record ids')
    for key in ("reads", "widened"):
        if key in execution and not _identified(execution[key]):
            problems.append(f"{key} are [term, identity] pairs")
    if "pins" in execution and not (isinstance(execution["pins"], list) and all(
            isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) for x in p) for p in execution["pins"])):
        problems.append("pins are [name, value] pairs")
    if "unpinnable" in execution and not isinstance(execution["unpinnable"], bool):
        problems.append("unpinnable is a boolean")
    pairs = execution.get("attributes", [])
    if not (isinstance(pairs, list) and all(isinstance(p, list) and len(p) == 2 and isinstance(p[0], str)
                                            for p in pairs)):
        problems.append("attributes are [name, value] pairs")
    return problems


def basis_records(execution: Any) -> frozenset[str]:
    """Explicit record dependencies of a recognized execution basis (S0 discovery).

    Shape recognition establishes no currency, availability or evidential force.
    """
    if basis_problems(execution):
        return frozenset()
    bounded = execution.get('bounded_by')
    return frozenset(bounded) if isinstance(bounded, list) else frozenset()


def context_system_available(recorded: str, evaluated: str | None, *, new_observation: bool = False) -> bool:
    """Recorded context tags the selected reader can interpret, including historical behavior on /1."""

    if evaluated is None:
        return recorded in SUPPORTED_SYSTEMS
    if evaluated == CUTOVER_RULESET:
        # New observations pin /4. Historical /1 and /3 contexts keep their inherited readers;
        # /2 was not reusable on /3 and does not acquire a new equivalence here (7a-R1).
        return recorded == CUTOVER_RULESET if new_observation else recorded in (
            SYSTEM_RULESET, L8KN_RULESET, CUTOVER_RULESET)
    if new_observation:
        if evaluated == L8KN_RULESET:
            return recorded in (SYSTEM_RULESET, L8I_RULESET, L8KN_RULESET)
        if evaluated == SYSTEM_RULESET:
            return recorded == SYSTEM_RULESET
    return recorded in (SYSTEM_RULESET, L8KN_RULESET if evaluated == L8KN_RULESET else L8I_RULESET)


def context_available(execution: dict[str, Any], analyzers: Any, evaluated: str | None = None) -> bool:
    """The host has the recorded context: its ruleset system and every analyzer (§6.3)."""

    context = execution.get("context", {})
    return (context_system_available(context.get("system", SYSTEM_RULESET), evaluated)
            and set(context.get("analyzers", ())) <= set(analyzers))


def on_minus(execution: dict[str, Any], tree: Any, analyzers: Any, evaluated: str | None = None) -> bool | None:
    """``on⁻(o, K)`` for a well-typed basis (F97): every recorded tree-resident term re-resolves, under the record's
    own context, to its identity in ``tree``. ``None`` when the host lacks the recorded context, which makes no
    current assertion (§6.3). The one owner Admission and ``Assessments`` both read."""

    if not context_available(execution, analyzers, evaluated):
        return None
    ignore = tuple(execution["context"]["ignore"])
    terms = [t for entry in execution["units"] for t in entry["terms"]]
    terms += list(execution.get("reads", [])) + list(execution.get("widened", []))
    return all(recorded_identity(tree, term, ignore) == cid for term, cid in terms)


def read(rid: str, record: dict[str, Any]) -> Realization:
    """The facts of ``REALIZATION`` record ``rid``, with every way its execution falls outside the closed shape."""

    fields = record.get("fields") or {}
    execution = fields.get("execution") if isinstance(fields.get("execution"), dict) else {}
    target = record.get("target") or {}
    spec = target.get("spec") or {}
    problems: list[str] = basis_problems(execution)
    if set(execution) - _EXECUTION:
        problems.append(f"unknown execution members {sorted(set(execution) - _EXECUTION)}")
    if "configuration" in fields:
        configuration = fields["configuration"]
        if not (isinstance(configuration, dict) and set(configuration) == {"spec", "fixed"}
                and isinstance(configuration["spec"], str) and configuration["spec"]
                and isinstance(configuration["fixed"], list)
                and all(isinstance(pair, list) and len(pair) == 2
                        and all(isinstance(value, str) and value for value in pair)
                        for pair in configuration["fixed"])):
            problems.append("configuration is {spec, fixed: [[non-empty name, non-empty value], ...]}")
    runner = execution.get("runner")
    if not (isinstance(runner, dict) and set(runner) == {"class", "key"}
            and all(isinstance(runner[k], str) and runner[k] for k in ("class", "key"))):
        problems.append("the runner is {class, key}")
        runner = {}
    actor = record.get("actor")
    if runner and not (isinstance(actor, str) and actor.startswith("machinery:") and actor.endswith("@" + runner["key"])):
        problems.append("the runner's key is the actor's")
    attributes_named = execution.get("class_attributes")
    if not (isinstance(attributes_named, list) and all(isinstance(a, str) for a in attributes_named)):
        problems.append("class_attributes lists the attributes the runner class records")
        attributes_named = []
    observes = execution.get("observes_outside_reads")
    if not isinstance(observes, bool):
        problems.append("observes_outside_reads is recorded")
        observes = False
    for key in ("start", "end"):
        if not _position(execution.get(key)):
            problems.append(f"{key} is a position")
    if _position(execution.get("start")) and _position(execution.get("end")) and execution["start"] > execution["end"]:
        problems.append("start ≤ end")
    outcome = record.get("outcome")
    incomplete = execution.get("incomplete")
    if (outcome == "INCOMPLETE") != (incomplete is not None) or \
            (incomplete is not None and incomplete not in INCOMPLETE_REASONS):
        problems.append("an INCOMPLETE realization records one of §17.2's reasons, a complete one none")
    if (outcome == "COMPLETE") != (fields.get("evaluated") is not None):
        problems.append("a COMPLETE realization, and only one, names its evaluated outcome")
    pairs = execution.get("attributes") or []
    attributes = {}
    if isinstance(pairs, list) and all(isinstance(p, list) and len(p) == 2 and isinstance(p[0], str) for p in pairs):
        attributes = {k: v for k, v in pairs}
    claims = tuple((c.get("unit"), c.get("rev")) for c in target.get("claim") or [] if isinstance(c, dict))
    return Realization(rid, spec.get("unit"), spec.get("rev"), claims, outcome, runner.get("class"), runner.get("key"),
                       tuple(attributes_named), observes, attributes, execution.get("unpinnable", True) is not False,
                       incomplete, tuple(problems))


__all__ = ["reads_units", "INCOMPLETE_REASONS", "Realization", "basis_problems", "context_available", "on_minus", "read"]

def _term_path(term: Any) -> tuple[str, bool] | None:
    """``(path, is_prefix)`` a recorded term names, or ``None`` for one that reads every tracked path (``tracked``)
    or is malformed (read as everything: fails closed)."""

    if not isinstance(term, dict):
        return None
    if isinstance(term.get("path"), str):
        return term["path"], False
    if isinstance(term.get("prefix"), str):
        return term["prefix"], True
    if isinstance(term.get("file"), str):
        return term["file"], False
    return None


def _overlap(a: tuple[str, bool], b: tuple[str, bool]) -> bool:
    (pa, ra), (pb, rb) = a, b
    if not ra and not rb:
        return pa == pb
    if ra and not rb:
        return pb.startswith(pa)
    if rb and not ra:
        return pa.startswith(pb)
    return pa.startswith(pb) or pb.startswith(pa)


def reads_units(state: Any, rid: str, units: Any) -> bool:
    """Whether realization ``rid`` reads a unit of ``units`` at ``state``'s head (catalogue §8.3 step 8: "its
    realizations' execution bases or readings read a unit"; gate-lift plan §4.7, R65, R66): a recorded unit entry
    named there, a recorded term (a unit's, or a read or widened one) sharing a path with the unit's scope there,
    a whole-tree widening, or an assessment of it whose ``reading`` is that unit. The one reader of a realization's
    reads, for step 8 and F42. A basis outside its closed form reads every unit (fails closed)."""

    wanted = set(units)
    if not wanted:
        return False
    record = state.record(rid)
    execution = (record.get("fields") or {}).get("execution")
    if basis_problems(execution):
        return True  # R66: a basis outside its closed form (F96), a missing member included, reads every unit (K3)
    named: set[str] = set()
    paths: list[tuple[str, bool]] = []
    try:
        for entry in execution.get("units") or []:
            named.add(entry["unit"])
            for term, _ in entry["terms"]:
                found = _term_path(term)
                if found is None:
                    return True
                paths.append(found)
        for term, _ in list(execution.get("reads") or []) + list(execution.get("widened") or []):
            found = _term_path(term)
            if found is None:
                return True  # {"tracked": "*"}: the whole tree
            paths.append(found)
    except (KeyError, TypeError, ValueError):
        return True
    if named & wanted:
        return True
    structure = state.view.structure
    for unit in wanted:
        if unit not in structure.units:
            continue
        # The outermost unit owns only its residual region, not its declared
        # whole-tree prefix (§1.8). Otherwise any read intersects every adoption
        # that transfers bytes between it and an explicitly scoped unit (R66).
        if unit == UNCLASSIFIED:
            region = state.view.regions.get(unit)
            if region is None:
                return True  # no residual region to compare: fails closed
            scope = [(span.path, False) for span in region]
        else:
            scope = []
            for term in structure.units[unit].scope:
                if term.is_pin:
                    continue
                found = _term_path(term.to_json())
                if found is None:
                    return True  # a scope term no path names: fails closed (same-family check N2)
                scope.append(found)
        if any(_overlap(a, b) for a in paths for b in scope):
            return True
    for a in state.of_kind("EVIDENCE_ASSESSMENT"):
        target, fields = state.record(a).get("target") or {}, state.record(a).get("fields") or {}
        if target.get("realization") == rid and (fields.get("reading") or {}).get("unit") in wanted:
            return True
    return False
