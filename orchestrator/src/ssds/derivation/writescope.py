"""The one write-scope owner of a frame (Manual §1.2, §1.8, §8.3 step 3, §14.3; Phase F plan §3.1, 4c-i).

``Conformance``'s write-scope template and Admission's ``AUTH_WRITE_SCOPE`` (4c-iii) both read it, over the
frame's one write set: ``T_n`` under ``Σ_n`` against ``M_n(X)`` under ``Σ_n ⊕ Δ_Σ(X)``.

- **Both sides.** A write-set unit lies within the write scope on both sides, each side's regions resolved in its
  own tree: a byte that leaves a unit is written as surely as one that enters it (a deletion; review 2aadf33 B1).
  A unit with a region on neither side lies within it only when the scope names it: its declarations are what
  changed, and they are written by naming it.
- **A unit only one side declares.** A scope entry naming a unit the other side lacks (one the request creates,
  or a rename's new name) resolves on that side to the whole files the unit covers where it is declared (re-check
  ad8daeb RB2), as §1.8's "names that content in its write scope" asks.
- **The outermost owner.** ``ssds.unclassified`` holds every byte no other unit owns, so it is judged file by file:
  in each file whose unclassified content changes, all of its pieces in that file lie within the scope, on each
  side that holds any. A write elsewhere in the repository never needs a scope over all of its bytes (re-check
  ad8daeb). The rule is file-granular, not piece-granular: classifying one span of a file as a new unit needs the
  file's other unowned bytes in the scope too, which fails closed (re-check c550803 N1).
"""

from __future__ import annotations

from typing import Any

from ssds.content import UNCLASSIFIED, TreeView

from .plans import contained, intersects, protected_surfaces, resolve

Atom = tuple[Any, ...]


def scope_on(view: TreeView, other: TreeView | None, entries: Any) -> list[Atom]:
    """The write scope resolved in ``view``; an entry naming a unit only ``other`` declares resolves to the whole
    files that unit covers there."""

    atoms: list[Atom] = []
    for entry in entries:
        if other is not None and entry not in view.structure.units and entry in other.structure.units:
            region = other.regions.get(entry) or ()
            atoms += [("file", path) for path in sorted({span.path for span in region}) if path in view.tree]
        else:
            found, _ = resolve(view, [entry])
            atoms += found
    return atoms


def _unclassified_pieces(view: TreeView) -> dict[str, list[Atom]]:
    out: dict[str, list[Atom]] = {}
    for path, segments in view.ownership.items():
        pieces = [("span", path, seg.start, seg.end) for seg in segments if seg.owner == UNCLASSIFIED]
        if pieces:
            out[path] = pieces
    return out


def _within(head: TreeView, merged: TreeView, unit: str, entries: Any) -> bool:
    if unit == UNCLASSIFIED:
        before, after = head.unclassified_owned, merged.unclassified_owned  # its one representation (§1.5)
        changed = {p for p in set(before) | set(after) if before.get(p) != after.get(p)}
        sides = ((head, merged, _unclassified_pieces(head)), (merged, head, _unclassified_pieces(merged)))
        for view, other, pieces in sides:
            scope = scope_on(view, other, entries)
            for path in sorted(changed & set(pieces)):
                if not contained(view, pieces[path], scope):
                    return False
        if changed:
            return True
        # no byte moved: a change of its declarations alone, judged as any unit's below
    sides_held = 0
    for view, other in ((head, merged), (merged, head)):
        if unit not in view.structure.units:
            continue
        region = view.regions.get(unit)
        if not region:
            continue
        sides_held += 1
        if not contained(view, [("span", s.path, s.start, s.end) for s in region], scope_on(view, other, entries)):
            return False
    return sides_held > 0 or unit in entries  # with no region, its declarations are written by naming it


#: The manifest's write-set unit (``content.writeset``): in the write set whenever the manifest's bytes change.
MANIFEST_UNIT = "ssds.manifest"


def plan_declarations(frame: Any, plan: str) -> bool:
    """Gate-lift plan R118's manifest reading: "the plan's units" includes the manifest declarations of the plan's own
    parts, so a principal's change may add, remove or rename an item (catalogue §11.4). True iff every declaration key
    of ``Σ`` the change makes or changes, between ``T_n``'s structure and ``M_n(X)``'s, belongs to a unit whose
    ``part_of`` is ``plan`` before or after the change: a key-level check, so any other declaration (another unit's,
    the governed boundary's) leaves the manifest outside the plan's units."""

    a, b = frame.head_view.structure.decl, frame.view.structure.decl
    changed = {k for k in set(a) | set(b) if a.get(k) != b.get(k)}
    return all(isinstance(k, tuple) and len(k) == 2 and plan in (a.get((k[0], "part_of")), b.get((k[0], "part_of")))
               for k in changed)


def outside_scope(frame: Any, entries: Any, plan: str | None = None) -> list[str]:
    """Units in the frame's write set whose bytes lie outside the write scope ``entries``. With ``plan``, the
    write scope is a principal's system contract, the plan's units (catalogue §13.6; gate-lift plan R118): the
    manifest lies within it when every declaration key the change makes or changes is one of the plan's parts'
    (``plan_declarations``)."""

    if frame is None or frame.merged is None:
        return []
    out = [u for u in sorted(frame.write_set) if not _within(frame.head_view, frame.view, u, entries)]
    if plan is not None and MANIFEST_UNIT in out and plan_declarations(frame, plan):
        out.remove(MANIFEST_UNIT)
    return out


def owners(frame: Any, path: str) -> tuple[str, ...]:
    """The units whose region lies in ``path``, in the merged tree or else the head; ``<path>`` when none."""

    found: set[str] = set()
    if frame is not None:
        for view in (frame.view, frame.head_view):
            for uid, region in view.regions.items():
                if region and any(span.path == path for span in region):
                    found.add(uid)
    return tuple(sorted(found)) or (f"<{path}>",)


def uncovered_outside(frame: Any, entries: Any, manifest_path: str) -> list[str]:
    """Changed files no unit owns, outside the write scope: a write the effect-keyed write set cannot see when a
    ledger declares no ``ssds.unclassified`` (§1.8). §12.3 limits a write to the write scope, so this fails closed
    (step 4 review SC-1)."""

    if frame is None or frame.merged is None:
        return []
    scope = scope_on(frame.view, frame.head_view, entries)
    out = []
    for path in frame.changed_files:
        if owners(frame, path) != (f"<{path}>",) or path == manifest_path:
            continue
        if not contained(frame.view, [("file", path)], scope):
            out.append(path)
    return out


def _region_atoms(frame: Any, unit: str) -> list[Atom]:
    for view in (frame.view, frame.head_view):
        if unit in view.structure.units:
            region = view.regions.get(unit)
            if region:
                return [("span", s.path, s.start, s.end) for s in region]
    return []


def protected_touched(frame: Any, policy: Any, policy_path: str | None) -> list[tuple[str, tuple[str, ...]]]:
    """Every touch of a protected surface in the tree (§25.3, reading F14), by write-set unit and by changed path:
    the one owner conformance's template and Admission's ``AUTH_PROTECTED`` read (Phase F 4c-iii)."""

    if frame is None or frame.merged is None:
        return []
    view = frame.view
    protected = protected_surfaces(view, policy, policy_path)
    found: list[tuple[str, tuple[str, ...]]] = [
        (f"{u} contains a protected surface", (u,)) for u in sorted(frame.write_set)
        if any(intersects(view, protected, a[1], a[2], a[3]) for a in _region_atoms(frame, u))]
    for path, (before, after) in frame.changed_files.items():
        length = max(len(before or b""), len(after or b""))
        if any(intersects(view, [atom], path, 0, max(length, 1)) for atom in protected if atom[0] in ("prefix", "file")):
            found.append((f"{path} is a protected surface", owners(frame, path)))
    return found


__all__ = ["MANIFEST_UNIT", "outside_scope", "owners", "plan_declarations", "protected_touched", "scope_on",
           "uncovered_outside"]
