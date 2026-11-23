"""§4.5 dependency context for judgments on explicitly carried offers (§18.1; SD-206).

The offer's base fixes what its unrecorded author changed, and so which units widen; it never pins their revisions.
A judgment of named-offer content takes the widened units at the revisions it judged: its frame just before its
admission, or the admitted state once its transformation integrated. Only completeness judgments standing there
bound it. Later movement makes it non-current by ordinary currency, and a lost
context takes the ordinary lost-review route, a pending challenge on a bound waiting (SD-207).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from ssds.content import Entry, Tree, TreeView, UNCOVERED
from ssds.ledger.read import JOINT_FIXTURE_SYSTEMS, submits

from .frames import frame_at, integrating_position, transformation_of
from .offers import admitted_dispatcher_collection, admitted_human_offer_base, admitted_offer_position
from .state import F, State, T
from .vocabulary import VOCABULARY

DEPENDENCY_CLASSES = frozenset(spec.completeness for spec in VOCABULARY.values() if spec.completeness)
CONTEXT_KINDS = frozenset({"REVIEW", "CONFORMANCE", "ACCEPTANCE", "GATE_DECISION", "LEGACY_ACCEPTANCE"})


@dataclass(frozen=True)
class OfferBasis:
    """One named offer's widened context as one judgment judged it."""

    offer: str
    base: TreeView  # the offer's validated base, which fixes only what the author changed
    offered: Tree  # the offered commit's tree
    judged: TreeView  # the frame the judgment judged
    outputs: dict[str, Entry | None]  # the offer-changed paths the carrier also changed, at the carrier's content
    untaken: tuple[str, ...]  # the offer's changed paths the carrier left as they were
    edited: tuple[str, ...]  # the carried paths whose content differs from the offer's
    units: frozenset[str]
    certificates: frozenset[str]
    whole_tree: bool

    def unchanged(self, view: TreeView) -> bool:
        return view.tree == self.judged.tree and view.structure.decl == self.judged.structure.decl

    def holds(self, view: TreeView, bounds: Callable[[str, TreeView], bool]) -> bool:
        """An unbounded context holds while nothing moved; a bounded one only through its bounds, which must still
        stand (SD-207: a pending challenge on a bound is a wait even when nothing moved; Codex review of dab2246c, B2)."""

        if self.whole_tree:
            return self.unchanged(view)
        premises = self.premises(view)
        return premises is not None \
            and all(unit in view.structure.units and view.rev(unit) == self.judged.rev(unit) for unit in self.units) \
            and all(bounds(rid, premises) for rid in self.certificates)

    def lost(self, view: TreeView, bounds: Callable[[str, TreeView], bool], pending: Callable[[str], bool]) -> bool:
        """The context no longer holds for good (SD-207): a widened unit moved or a bound fell for a reason other than
        a pending challenge on its completeness judgment, which waits as a pending challenge on the judgment does."""

        if self.holds(view, bounds):
            return False
        premises = self.premises(view)
        if self.whole_tree or premises is None \
                or not all(unit in view.structure.units and view.rev(unit) == self.judged.rev(unit) for unit in self.units):
            return True
        return not all(bounds(rid, premises) or pending(rid) for rid in self.certificates)

    def premises(self, view: TreeView) -> TreeView | None:
        """What a bounding completeness judgment is read on: ``view`` with the offer's taken outputs reverted to its
        base, since the author wrote them rather than read them. A manifest change bounds nothing."""

        if view.manifest_path in self.outputs:
            return None
        return TreeView(view.tree.replace({path: self.base.tree.get(path) for path in self.outputs}),
                        view.structure, view.manifest_path)

    @property
    def paths(self) -> frozenset[str]:
        """The tracked paths the context covers, for disclosure."""

        if self.whole_tree:
            return frozenset(self.judged.tree.keys() | self.offered.keys() | self.base.tree.keys())
        covered = {span.path for unit in self.units for span in self.judged.regions.get(unit) or ()}
        return frozenset(covered | self.outputs.keys())

    def moved(self) -> list[str]:
        """The context's paths whose judged content differs from the offer base with the carried paths applied."""

        expected = self.base.tree.replace(self.outputs)
        return sorted(path for path in self.paths if expected.get(path) != self.judged.tree.get(path))


def _source(support: Any, offer: str, position: int) -> TreeView | None:
    """The offer's validated base: the admitted human base, or the collected task's issue or candidate tree."""

    state = support.s
    record = state.record(offer)
    if record["actor_class"] == "HUMAN":
        base = admitted_human_offer_base(support, offer, position)
        return None if base is None else State(state.h, base).view
    before = State(state.h, position - 1)
    task = admitted_dispatcher_collection(state, record, position)
    if task is None:
        return None
    if task.transformation is None:
        return State(state.h, task.issued_at).view
    candidate = transformation_of(before, task.transformation)
    if candidate is None or not 0 <= task.issued_at < position:
        return None
    frame = frame_at(state.h, task.result_position - 1, candidate, before.enactment(task.transformation))
    if not frame.exists:
        return None
    return TreeView(frame.candidate_tree, frame.structure, state.h.manifest_path)


def _judged_support(history: Any, position: int, frame: Any) -> Any:
    """The support of the judged frame at a judgment's anchor, strictly before its admission: completeness current
    there, in that frame, bounds its context (SD-206 (b); Codex review of dab2246c, B3). ``frame`` is None for the
    admitted state. Positions strictly decrease along any nesting, so building it never re-enters that judgment."""

    from .support import Support

    supports = history.__dict__.setdefault("_offer_context_supports", {})
    key = (position, id(frame))
    if key not in supports:
        supports[key] = (frame, Support(State(history, position) if frame is None else State(history, position, frame)))
    return supports[key][1]


def submitting_offers(state: State, original: str) -> tuple[dict, tuple[str, ...]] | None:
    result = next((state.record(rid) for rid in state.of_kind("TASK_RESULT")
                   if state.record(rid)["target"].get("transformation") == original
                   and submits(state.record(rid)["target"])), None)
    if result is None or not result["fields"].get("offers"):
        return None
    return result, tuple(result["fields"]["offers"])


def _seeds(judged: TreeView, base: TreeView, outputs: dict[str, Entry | None]) -> set[str] | None:
    """The units of the taken offered change; ``None`` when one is uncovered, so the whole tree widens. A deletion
    has no region in the judged frame, so it is matched through its region in the base (SD-206 (e))."""

    starts: set[str] = set()
    for path, entry in outputs.items():
        view = judged if entry is not None else base
        owners = view.ownership.get(path)
        if not owners or any(seg.owner == UNCOVERED for seg in owners):
            return None
        units = {unit for unit, regions in view.regions.items() if regions and any(s.path == path for s in regions)}
        if not units or any(unit not in judged.structure.units for unit in units):
            return None
        starts |= units
    return starts


def _bases(history: Any, n: int, original: str, x: Any, anchor: int) -> tuple[OfferBasis, ...] | None:
    """Each named offer's context for a judgment of transformation ``x``'s frame as it stood at ``anchor``, bounded by
    the completeness current there. ``x`` comes from the caller's state, so a rebase the judgment's own request
    declares resolves (Codex review of dab2246c, B1). Memoized per History; ``None`` means an unresolved context."""

    memo = history.__dict__.setdefault("_offer_bases", {})
    key = (n, original, x.id, x.base, x.candidate, x.rebases, anchor)
    if key not in memo:
        memo[key] = _compute(history, n, original, x, anchor)
    return memo[key]


def _compute(history: Any, n: int, original: str, x: Any, anchor: int) -> tuple[OfferBasis, ...] | None:
    from .history import manifest_decl
    from .s0 import StructureFacts
    from .support import Support

    state = State(history, n)
    named = submitting_offers(state, original)
    if named is None:
        return ()
    result, offers = named
    support = Support(state)
    carrier = result["target"]
    try:
        k = integrating_position(state, x.id)
        if k is not None and k <= anchor:
            # Integrated by then: a frame record of X is current in the admitted state (§7.3), so it judged that head.
            frame = None
            judged = State(history, anchor).view
        else:
            frame = frame_at(history, anchor, x, state.enactment(x.rebases or x.id))
            if not frame.exists:
                return None
            judged = frame.view
        s0 = StructureFacts(judged, manifest_decl(judged))
        historical = _judged_support(history, anchor, frame)
        carrier_before, carrier_after = history.trees(carrier["base"]), history.trees(carrier["candidate"])
        bases = []
        for offer in offers:
            at = admitted_offer_position(support, offer)
            base = _source(support, offer, at) if at is not None else None
            if base is None:
                return None
            offered = history.trees(state.record(offer)["target"]["commit"])
            changed = {path for path in base.tree.keys() | offered.keys() if base.tree.get(path) != offered.get(path)}
            # Every offer-changed path the carrier also changed seeds the context, whatever its final content: an
            # edited take still builds on the author's change (same-family re-check of dab2246c, B-R1).
            outputs = {path: carrier_after.get(path) for path in changed
                       if carrier_before.get(path) != carrier_after.get(path)}
            untaken = tuple(sorted(changed - outputs.keys()))
            edited = tuple(sorted(path for path, entry in outputs.items() if entry != offered.get(path)))
            if not outputs:
                # Nothing carried: an empty seed widens nothing (SD-206 (a)); the brief still names every untaken change.
                bases.append(OfferBasis(offer, base, offered, judged, outputs, untaken, edited, frozenset(), frozenset(),
                                        False))
                continue
            starts = _seeds(judged, base, outputs)
            basis = OfferBasis(offer, base, offered, judged, outputs, untaken, edited, frozenset(), frozenset(), True)
            premises = basis.premises(judged)
            if starts is None or premises is None:
                bases.append(basis)
                continue
            found: dict[tuple[frozenset[str], str], str | None] = {}

            def certificate_for(scope: frozenset[str], cls: str, found=found, premises=premises) -> str | None:
                if (scope, cls) not in found:
                    found[(scope, cls)] = next((
                        rid for rid in historical.s.of_kind("COMPLETENESS")
                        if historical.s.record(rid)["outcome"] == "COMPLETE"
                        and frozenset(historical.s.record(rid)["target"]["scope"]) == scope
                        and cls in historical.s.record(rid)["target"]["classes"]
                        and historical.a.bounds_on(rid, premises, historical.base,
                                                   lambda node: historical.current(node[1]))
                    ), None)
                return found[(scope, cls)]

            def complete(scope: frozenset[str], cls: str) -> bool:
                return certificate_for(scope, cls) is not None

            units, unbounded = s0.closure(starts, DEPENDENCY_CLASSES, complete)
            certificates: set[str] = set()
            if not unbounded:
                # §4.6: only the smallest scope bounding a reached unit for every class in R is a premise. Select it
                # after the closure, so neither an unused partial-class judgment nor class iteration order matters.
                for unit in sorted(units):
                    scope = next(scope for scope in s0.chain(unit)
                                 if all(complete(scope, cls) for cls in DEPENDENCY_CLASSES))
                    certificates.update(certificate_for(scope, cls) for cls in sorted(DEPENDENCY_CLASSES))
            bases.append(OfferBasis(offer, base, offered, judged, outputs, untaken, edited,
                                    units if not unbounded else frozenset(), frozenset(certificates), unbounded))
    except RecursionError:
        raise  # never an unresolved context: that would depend on how warm the memos were
    except (LookupError, RuntimeError, OSError, ValueError):
        return None
    return tuple(bases)


def judgment_bases(state: State, record: dict) -> tuple[OfferBasis, ...] | None:
    """The implicit context of a frame judgment whose carrier names offers. Reports and results are outside it."""

    if record["kind"] not in CONTEXT_KINDS or state.h.ruleset(state.n)["system"] not in JOINT_FIXTURE_SYSTEMS:
        return ()
    declared = record["frame"]
    if not isinstance(declared, dict):
        return ()
    x = declared.get("rebases") or declared["transformation"]
    original = state.h.rebased(x, state.n) or x
    if submitting_offers(state, original) is None:
        return ()
    rid = record.get("id")
    position = state.position_of(rid) if rid in state.records else state.n + 1
    judged_id = declared["transformation"]
    judged = state.frame.x if state.frame is not None and state.frame.x.id == judged_id \
        else transformation_of(state, judged_id)
    if judged is None:
        return None
    # The anchor is the head just before admission, which Admission and replay both read (the ledger holds no
    # issue-time view a trial frame can see). Movement between a reviewer's brief and its admission is judged.
    bases = _bases(state.h, state.n, original, judged, position - 1)
    if not bases or record["kind"] in {"REVIEW", "CONFORMANCE"}:
        return bases
    target = record["target"]["subject"]
    return subject_bases(bases, target["subject"] if isinstance(target, dict) else target)


def subject_bases(bases: tuple[OfferBasis, ...], subject: str) -> tuple[OfferBasis, ...]:
    """A subject judgment takes the contexts of offers whose carried paths lie in its subject; a deletion has no
    region in the judged frame, so it is matched through the subject's region in the offer's base (SD-206 (e))."""

    return tuple(basis for basis in bases if {span.path for view in (basis.judged, basis.base)
                                              for span in view.regions.get(subject) or ()} & basis.outputs.keys())


def basis_value(support: Any, bases: tuple[OfferBasis, ...] | None, view: TreeView,
                current: Callable[[tuple[str, str]], int]) -> int:
    if bases is None:
        return F
    bounds = lambda rid, premises: support.a.bounds_on(rid, premises, support.base, current)  # noqa: E731
    return T if all(basis.holds(view, bounds) for basis in bases) else F


def context_lost(support: Any, record: dict) -> bool:
    """Whether ``record``'s named-offer context is lost for good in ``support``'s state: the ordinary lost-review
    route then applies (SD-207). An unresolved context waits on the offer content instead (``offer content
    unavailable``)."""

    bases = judgment_bases(support.s, record)
    if not bases:
        return False
    current = lambda node: support.values.get(node, F)  # noqa: E731
    bounds = lambda rid, premises: support.a.bounds_on(rid, premises, support.base, current)  # noqa: E731
    pending = lambda rid: support.s.status1(rid) in ("BLOCKED", "PROVISIONAL")  # noqa: E731
    return any(basis.lost(support.s.view, bounds, pending) for basis in bases)


def offer_disclosure(state: State, transformation: str) -> list[dict[str, Any]] | None:
    """§16.5's named-offer context for a judgment of ``transformation`` admitted now (SD-206 (c)): per offer, what
    moved since its base, what the carrier left untaken, and where two named offers' contexts disagree."""

    if state.h.ruleset(state.n)["system"] not in JOINT_FIXTURE_SYSTEMS:
        return None
    original = state.h.rebased(transformation, state.n) or transformation
    if submitting_offers(state, original) is None:
        return None
    x = transformation_of(state, transformation)
    bases = None if x is None else _bases(state.h, state.n, original, x, state.n)  # as a task issued now judges it
    if bases is None:
        return [{"unresolved": "the named offers' dependency context cannot be resolved here"}]
    out = []
    for basis in bases:
        disagreements = {}
        for other in bases:
            if other.offer == basis.offer:
                continue
            shared = sorted(path for path in basis.paths & other.paths
                            if basis.offered.get(path) != other.offered.get(path))
            if shared:
                disagreements[other.offer] = shared
        out.append({
            "offer": basis.offer,
            "context": "whole tree (unbounded)" if basis.whole_tree else sorted(basis.units),
            "moved_since_offer_base": basis.moved(),
            "offered_changes_not_taken": list(basis.untaken),
            "offered_changes_edited_by_carrier": list(basis.edited),
            "disagrees_with": disagreements,
        })
    return out
