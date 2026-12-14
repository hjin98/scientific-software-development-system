"""Witnessed output coverage for passing /4 reviews (I2, SD-329 and SD-330)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import cache

from ssds.content import Region, Term, TreeView, UNCLASSIFIED, normalized
from ssds.ledger.read import CUTOVER_RULESET

from .frames import Frame, frame_at, transformation_of
from .judgment import Judgments, _owner_runs
from .state import State

Piece = tuple[str, str]


@dataclass(frozen=True)
class Work:
    position: int
    view: TreeView
    pieces: frozenset[Piece]
    key: str | None
    frame: Frame | None = None


def _measured(view: TreeView, unit: str, extent: Region) -> tuple | None:
    """Where the extent falls in the covering revision's normalized term bytes."""

    if unit == UNCLASSIFIED or not extent or not view.regions.get(unit):
        return None
    # Each span may straddle adjacent or overlapping terms. Retain coordinates
    # in the actual terms that measure it, including a path for a zero-size file.
    measured = []
    for span in extent:
        intervals, positions = [], []
        for index, region in enumerate(view.term_resolutions[unit]):
            for outer in region or ():
                if outer.path != span.path:
                    continue
                start, end = max(span.start, outer.start), min(span.end, outer.end)
                if start > end or (start == end and span.start != span.end):
                    continue
                data = view.tree[span.path].data
                intervals.append((start, end))
                positions.append((index, span.path, len(normalized(span.path, data, outer.start, start)),
                                  len(normalized(span.path, data, outer.start, end))))
        reached = span.start
        for start, end in sorted(intervals):
            if start > reached:
                break
            reached = max(reached, end)
        if not positions or reached < span.end:
            return None
        measured.append(tuple(positions))
    return tuple(measured), _owner_runs(view, extent)


def _covers_lookup(view: TreeView, cover: str, term: Term) -> bool:
    """A resolved whole-file entry, or a governed prefix's measured file inventory."""

    if not view.structure.governed(term.file) or view.regions.get(cover) is None:
        return False
    for scope, region in zip(view.structure.units[cover].scope, view.term_resolutions[cover]):
        if region is not None and (
            (scope.kind in ("file", "path") and scope.file == term.file)
            or (scope.kind == "prefix" and term.file.startswith(scope.file))
        ):
            return True
    return False


class ReviewCoverage:
    """An output guard over trees and earlier work facts, consumed by S2 and Admission."""

    def __init__(self, judgments: Judgments):
        self.j = judgments
        self.s = judgments.s
        # Memoize within one Support. A class-level cache would retain every
        # evaluated prefix and frame for the life of a Dispatcher process.
        self.item = cache(self.item)
        self._transformation = cache(self._transformation)
        self.missing = cache(self.missing)
        self._before_deletion = cache(self._before_deletion)
        self._successor_edges = cache(self._successor_edges)

    def applies(self, rid: str) -> bool:
        record = self.s.record(rid)
        return record["kind"] == "REVIEW" and record["outcome"] == "PASS" and (
            "transformation" in record["target"] or record["target"].get("integrated") == "ITEM"
        ) and self.s.h.ruleset(self.s.position_of(rid))["system"] == CUTOVER_RULESET

    def item(self, target_json: str) -> Work | None:
        target = json.loads(target_json)
        position = self.j._position_of_state(target["at"])
        if position is None:
            return None
        return Work(position, self.s.h.view(position), self.j._target_work(target_json)[0], target["of"])

    def _transformation(self, transformation: str, position: int) -> Work | None:
        at = State(self.s.h, position)
        transformation = at.h.rebased(transformation, position) or transformation
        x = transformation_of(at, transformation)
        if x is None:
            return None
        j = Judgments(at)
        if not j.same_work_content(transformation, position):
            return None
        frame = frame_at(at.h, position, x, at.enactment(transformation))
        return Work(position, frame.view, j._transformation_work(transformation, position)[0],
                    j._context(transformation)[1], frame)

    def missing(self, rid: str, evaluated: TreeView | None = None) -> frozenset[Piece]:
        """Missing output coverage. Passing an explicit view allows Admission's trial frame."""

        if not self.applies(rid):
            return frozenset()
        record = self.s.record(rid)
        entries = {(e["target"]["unit"], e["target"]["rev"]) for e in record["basis"] if e["mode"] == "content"}
        fixed = self.j.judged_content(rid)
        if fixed <= entries:
            return frozenset()
        target = record["target"]
        admitted = self.s.position_of(rid)
        integrated = target.get("integrated") == "ITEM"
        if integrated:
            work = self.item(json.dumps(target, sort_keys=True))
        else:
            work = self._transformation(target["transformation"], admitted)
        if work is None:
            return fixed - entries
        evaluated = self.s.view if evaluated is None else evaluated
        current = self.alternatives(work, entries, evaluated)
        if integrated:
            admitted_view = self.s.h.view(admitted)
            if admitted != self.s.n or admitted_view is not evaluated:
                at_admission = self.alternatives(work, entries, admitted_view, admitted)
                for piece, viable in current.items():
                    viable.intersection_update(at_admission[piece])
        return frozenset(piece for piece, viable in current.items() if not viable)

    def alternatives(self, work: Work, entries: set[Piece], evaluated: TreeView,
                     through: int | None = None) -> dict[Piece, set[Piece]]:
        covered = {piece: {piece} if piece in entries else set() for piece in work.pieces}
        candidates = [(u, r) for u, r in entries if u in work.view.structure.units
                      and work.view.rev(u) == r and evaluated.regions.get(u) is not None
                      and evaluated.structure.units[u].scope == work.view.structure.units[u].scope]
        through = self.s.n if through is None else through
        for piece, witnesses in covered.items():
            for candidate in candidates:
                if candidate != piece and self._witness(work, piece[0], candidate[0], evaluated, through):
                    witnesses.add(candidate)
        return covered

    def _witness(self, work: Work, member: str, cover: str, evaluated: TreeView, through: int) -> bool:
        fixed = work.view
        if member == UNCLASSIFIED or cover == UNCLASSIFIED or member == cover or fixed.regions.get(cover) is None:
            return False
        for term in fixed.structure.units[member].scope:
            original = fixed.resolution(term)
            if original.region is None:
                if not original.missing or not self._deletion(work, member, cover, term, evaluated, through):
                    return False
                continue
            if not fixed.regions.get(member) or term.is_pin:
                return False
            here = evaluated.resolution(term)
            if here.region is None:
                return False
            current_member = evaluated.structure.units.get(member)
            if current_member is not None and current_member.scope == fixed.structure.units[member].scope \
                    and not evaluated.regions.get(member):
                return False
            measured = _measured(fixed, cover, original.region)
            if measured is None or measured != _measured(evaluated, cover, here.region):
                return False
        return bool(fixed.structure.units[member].scope)

    def _deletion(self, work: Work, member: str, cover: str, term: Term,
                  evaluated: TreeView, through: int) -> bool:
        if term.kind == "prefix" or not _covers_lookup(work.view, cover, term) \
                or not _covers_lookup(evaluated, cover, term) or not evaluated.resolution(term).missing:
            return False
        scope = work.view.structure.units[member].scope
        if self._restored(member, scope, work.view, work.position) \
                or self._restored(member, scope, evaluated, through):
            return False
        old = self._before_deletion(work, member, term)
        if old is None or cover not in old.structure.units \
                or old.structure.units[cover].scope != work.view.structure.units[cover].scope:
            return False
        extent = old.resolution(term).region
        return extent is not None and _measured(old, cover, extent) is not None

    def _before_deletion(self, work: Work, member: str, term: Term) -> TreeView | None:
        frame = work.frame
        if frame is not None and member in frame.changed and frame.base_view.regions.get(member) \
                and frame.base_view.resolution(term).region and frame.candidate_view.resolution(term).missing \
                and frame.head_view_f.regions.get(member) and frame.head_view_f.resolution(term).region:
            return frame.head_view_f
        if work.key is None:
            return None
        h = self.s.h
        scope = work.view.structure.units[member].scope
        checked = None
        for k in range(work.position, 0, -1):
            before, after = h.view(k - 1), h.view(k)
            # A records-only step leaves both the view and structural lineage
            # unchanged. At every changed view check the whole known member,
            # including returns through a different selector or successor.
            if after is not checked:
                if not after.resolution(term).missing or self._restored(member, scope, after, k):
                    return None
                checked = after
            if before.resolution(term).missing:
                continue
            if k in h.integrations and self.j._key_of(k) == work.key and before.regions.get(member) \
                    and term in before.structure.units[member].scope \
                    and member in after.structure.units and term in after.structure.units[member].scope:
                return before
            return None
        return None

    def _restored(self, member: str, scope: tuple[Term, ...], evaluated: TreeView, through: int) -> bool:
        """Find a changed selector on the same unit or on its admitted successor."""

        units = evaluated.structure.units
        current = units.get(member)
        if current is not None and any(
            term not in scope and not evaluated.resolution(term).missing for term in current.scope
        ):
            return True
        successors = self._successor_edges(evaluated, through)
        seen, pending = {member}, [member]
        while pending:
            for unit in successors.get(pending.pop(), ()):
                if unit in seen:
                    continue
                if unit in units and any(not evaluated.resolution(term).missing for term in units[unit].scope):
                    return True
                seen.add(unit)
                pending.append(unit)
        return False

    def _successor_edges(self, evaluated: TreeView, through: int) -> dict[str, set[str]]:
        from .queries import lineage_edges

        successors: dict[str, set[str]] = {}
        state = self.s if self.s.frame is None and through == self.s.n else State(self.s.h, through)
        for name, parents in lineage_edges(state).items():
            for former in parents:
                successors.setdefault(former, set()).add(name)
        for name, decl in evaluated.structure.units.items():
            for former in decl.renamed_from:
                successors.setdefault(former, set()).add(name)
        return successors
