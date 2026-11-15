"""§4.5 dependency context for judgments on explicitly carried offers."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from ssds.content import Entry, TreeView, UNCOVERED
from ssds.ledger.read import L8KN_RULESET, submits

from .frames import frame_at, transformation_of
from .offers import admitted_dispatcher_collection, admitted_human_offer_base, admitted_offer_position
from .state import F, State, T
from .vocabulary import VOCABULARY

DEPENDENCY_CLASSES = frozenset(spec.completeness for spec in VOCABULARY.values() if spec.completeness)


@dataclass(frozen=True)
class OfferBasis:
    base: TreeView
    outputs: dict[str, Entry | None]
    units: frozenset[str]
    certificates: frozenset[str]
    whole_tree: bool
    structure: Any

    def holds(self, view: TreeView) -> bool:
        """Compare the offer's own retained outputs and its historical dependency context."""

        expected = self.base.tree.replace(self.outputs)
        if self.whole_tree:
            return view.tree == expected and view.structure.decl == self.structure.decl
        projected = TreeView(expected, self.structure, self.base.manifest_path)
        return all(unit in view.structure.units and projected.rev(unit) == view.rev(unit) for unit in self.units) \
            and all(view.tree.get(path) == entry for path, entry in self.outputs.items())

    def context(self, view: TreeView) -> TreeView:
        """Evaluate the bounding certificate with the offer's own outputs taken out."""

        reverted = view.tree.replace({path: self.base.tree.get(path) for path in self.outputs})
        structure = self.base.structure if self.base.manifest_path in self.outputs else view.structure
        return TreeView(reverted, structure, view.manifest_path)


def _source(support: Any, offer: str, position: int) -> tuple[TreeView, Any] | None:
    from .support import Support

    state = support.s
    record = state.record(offer)
    if record["actor_class"] == "HUMAN":
        base = admitted_human_offer_base(support, offer, position)
        if base is None:
            return None
        historical = Support(State(state.h, base))
        return historical.s.view, historical
    before = State(state.h, position - 1)
    task = admitted_dispatcher_collection(state, record, position)
    if task is None:
        return None
    if task.transformation is None:
        historical = Support(State(state.h, task.issued_at))
        return historical.s.view, historical
    candidate = transformation_of(before, task.transformation)
    if candidate is None or not 0 <= task.issued_at < position:
        return None
    frame = frame_at(state.h, task.result_position - 1, candidate, before.enactment(task.transformation))
    if not frame.exists:
        return None
    return TreeView(frame.candidate_tree, frame.structure, state.h.manifest_path), None


@lru_cache(maxsize=256)
def bases_at(history, position: int, original: str) -> tuple[OfferBasis, ...] | None:
    """Freeze inputs from the submitting result and each earlier offer. None means an unresolved basis."""

    from .support import Support

    state = State(history, position)
    if history.ruleset(position)["system"] != L8KN_RULESET:
        return ()
    result = next((state.record(rid) for rid in state.of_kind("TASK_RESULT")
                   if state.record(rid)["target"].get("transformation") == original
                   and submits(state.record(rid)["target"])), None)
    if result is None or not result["fields"].get("offers"):
        return ()
    support = Support(state)
    carrier = result["target"]
    bases = []
    try:
        before, after = history.trees(carrier["base"]), history.trees(carrier["candidate"])
        from .history import manifest_decl

        for offer in result["fields"]["offers"]:
            at = admitted_offer_position(support, offer)
            source = _source(support, offer, at) if at is not None else None
            if source is None:
                return None
            base, historical = source
            offered = history.trees(state.record(offer)["target"]["commit"])
            outputs = {path: offered.get(path) for path in base.tree.keys() | offered.keys()
                       if base.tree.get(path) != offered.get(path)
                       and before.get(path) != after.get(path) and after.get(path) == offered.get(path)}
            if not outputs:
                return None
            structure = base.structure
            if history.manifest_path in outputs:
                from ssds.content import Structure

                offered_view = TreeView(offered, structure, history.manifest_path)
                base_decl, offered_decl = manifest_decl(base), manifest_decl(offered_view)
                if base_decl is None or offered_decl is None:
                    return None
                declarations = dict(structure.decl)
                for key in base_decl.keys() | offered_decl.keys():
                    if base_decl.get(key) == offered_decl.get(key):
                        continue
                    if key not in offered_decl:
                        declarations.pop(key, None)
                    else:
                        declarations[key] = offered_decl[key]
                structure = Structure(declarations)
            starts = {unit for unit, regions in base.regions.items()
                      if regions and any(span.path in outputs for span in regions)}
            # An uncovered seed, or a candidate-based source, needs the full historical tree.
            if historical is None or not starts or any(
                not base.ownership.get(path) or any(seg.owner == UNCOVERED for seg in base.ownership[path])
                for path in outputs
            ):
                bases.append(OfferBasis(base, outputs, frozenset(), frozenset(), True, structure))
                continue
            found: dict[tuple[frozenset[str], str], str | None] = {}

            def certificate_for(scope: frozenset[str], cls: str, found=found, historical=historical,
                                base=base) -> str | None:
                if (scope, cls) not in found:
                    found[(scope, cls)] = next((
                        rid for rid in historical.s.of_kind("COMPLETENESS")
                        if historical.s.record(rid)["outcome"] == "COMPLETE"
                        and frozenset(historical.s.record(rid)["target"]["scope"]) == scope
                        and cls in historical.s.record(rid)["target"]["classes"]
                        and historical.a.bounds_on(rid, base, historical.base,
                                                   lambda node: historical.current(node[1]))
                    ), None)
                return found[(scope, cls)]

            def complete(scope: frozenset[str], cls: str) -> bool:
                return certificate_for(scope, cls) is not None

            s0 = historical.s.s0
            units, unbounded = s0.closure(starts, DEPENDENCY_CLASSES, complete)
            certificates: set[str] = set()
            if not unbounded:
                # §4.6: only the smallest scope bounding a reached unit for every class in R is a premise. Select it
                # after the closure, so neither an unused partial-class judgment nor class iteration order matters.
                for unit in sorted(units):
                    scope = next(scope for scope in s0.chain(unit)
                                 if all(complete(scope, cls) for cls in DEPENDENCY_CLASSES))
                    certificates.update(certificate_for(scope, cls) for cls in sorted(DEPENDENCY_CLASSES))
            bases.append(OfferBasis(base, outputs, units, frozenset(certificates), unbounded, structure))
    except (LookupError, RuntimeError, OSError, ValueError):
        return None
    return tuple(bases)


def judgment_bases(state: State, record: dict) -> tuple[OfferBasis, ...] | None:
    """The implicit context for passing frame judgments. Reports and results are outside this rule."""

    if record["kind"] not in {"REVIEW", "CONFORMANCE", "ACCEPTANCE", "GATE_DECISION", "LEGACY_ACCEPTANCE"} \
            or state.h.ruleset(state.n)["system"] != L8KN_RULESET:
        return ()
    declared = record["frame"]
    if not isinstance(declared, dict):
        return ()
    x = declared.get("rebases") or declared["transformation"]
    original = state.h.rebased(x, state.n) or x
    bases = bases_at(state.h, state.n, original)
    if not bases or record["kind"] in {"REVIEW", "CONFORMANCE"}:
        return bases
    target = record["target"]["subject"]
    subject = target["subject"] if isinstance(target, dict) else target
    frame = state.frame
    if frame is None:
        from .frames import frame_of

        transformation = transformation_of(state, original)
        frame = frame_of(state, transformation) if transformation is not None else None
    if frame is None:
        return bases
    paths = {span.path for span in frame.view.regions.get(subject) or ()}
    return tuple(basis for basis in bases if paths.intersection(basis.outputs))


def basis_value(support: Any, bases: tuple[OfferBasis, ...] | None, view: TreeView,
                current: Callable[[tuple[str, str]], int]) -> int:
    if bases is None or any(not basis.holds(view) for basis in bases):
        return F
    for basis in bases:
        if basis.certificates:
            context = basis.context(view)
            if not all(support.a.bounds_on(rid, context, support.base, current) for rid in basis.certificates):
                return F
    return T


def carrier_basis_current(support: Any, original: str, view: TreeView) -> bool:
    state = support.s
    return basis_value(support, bases_at(state.h, state.n, original), view,
                       lambda node: support.current(node[1])) == T
