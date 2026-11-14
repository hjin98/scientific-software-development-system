"""Initial governance modes for ssds-rules/2 on one effect tree (L8i, SD-191)."""

from __future__ import annotations

from collections.abc import Mapping, Set
from dataclasses import dataclass
from typing import Any

from ssds.content import ABSENT, UNCLASSIFIED, UNCOVERED, ModeKey, Structure, TreeView

DEFAULT = {"mode": "UNGOVERNED"}


def admitted_mode(modes: Mapping[str, Mapping[str, Any]], subject: str) -> Mapping[str, Any]:
    return modes.get(subject) or modes.get("*", DEFAULT)


def mode_key(mode: Mapping[str, Any]) -> ModeKey:
    return mode.get("mode", ""), mode.get("protocol"), mode.get("ruleset")


def tenure_starts(before: Structure, after: Structure, former: Set[str]) -> tuple[str, ...]:
    """The existing §7.6 classification, including a part or former subject in rename lineage."""

    return tuple(uid for uid, unit in sorted(after.units.items())
                 if unit.subject and not (uid in before.units and before.units[uid].subject)
                 and any((src in before.units and not before.units[src].subject)
                         or (src not in before.units and src in former)
                         for src in {uid, *unit.renamed_from}))


@dataclass(frozen=True)
class InitialMode:
    value: Mapping[str, Any] | None
    source: str | None = None
    mixed: bool = False
    legacy_carveout: bool = False


def initial_modes(before: TreeView, after: TreeView, modes: Mapping[str, Mapping[str, Any]],
                  former: Set[str]) -> dict[str, InitialMode]:
    """Modes of new/returning effective subjects, without a prospective or release proof."""

    old, new = before.structure, after.structure
    starts = set(tenure_starts(old, new, former))
    default = admitted_mode(modes, "*")
    out = {}
    for uid, unit in sorted(new.units.items()):
        if not unit.subject or (uid in old.units and old.units[uid].subject):
            continue
        if uid in old.units:
            source = old.subj(uid)
            out[uid] = InitialMode(admitted_mode(modes, source), source) if source else InitialMode(None)
            continue
        coverage = _coverage(before, after, uid)
        if uid in starts:
            # A returned unit has one effective covering source, or no prospective proof is possible.
            sources = sorted(s for s in coverage if s is not None)
            if len(coverage) != 1 or not sources or ABSENT in after.term_resolutions[uid]:
                out[uid] = InitialMode(None)
            else:
                source = sources[0]
                out[uid] = InitialMode(admitted_mode(modes, source), source)
            continue
        # Pins and scopes without resolved bytes have no prior byte owner. A new ordinary subject
        # takes the default there, as on previously ungoverned bytes.
        inherited = [admitted_mode(modes, s) if s is not None else DEFAULT for s in coverage] or [DEFAULT]
        values = [default if mode["mode"] == "UNGOVERNED" else mode for mode in inherited]
        distinct = {mode_key(mode): mode for mode in values}
        mixed = len(distinct) > 1
        out[uid] = InitialMode(None if mixed else next(iter(distinct.values())), mixed=mixed,
                               legacy_carveout=any(m["mode"] == "LEGACY" for m in inherited))
    return out


def _coverage(before: TreeView, after: TreeView, uid: str) -> set[str | None]:
    """Prior governing subjects of the resolved pieces, with None for unowned bytes."""

    owners = set()
    for span in after.regions.get(uid) or ():
        segments = before.ownership.get(span.path)
        if not segments:
            owners.add(None)
            continue
        end = span.start
        for part in segments:
            if (span.start < part.end and part.start < span.end) or span.start == span.end == part.start == part.end:
                if part.start > end:
                    owners.add(None)
                end = max(end, part.end)
                owners.add(None if part.owner in (UNCOVERED, UNCLASSIFIED) else before.structure.subj(part.owner))
        if end < span.end:
            owners.add(None)
    return owners


def write_modes(structure: Structure, modes: Mapping[str, Mapping[str, Any]], *, complete: bool,
                initial: Mapping[str, InitialMode] | None = None) -> dict[str, ModeKey | str]:
    """Per-unit mode comparison for the write-set owner, with the historical label-only comparison in rules/1."""

    def mode(subject: str) -> ModeKey | str:
        if initial is not None and subject in initial:
            value = initial[subject].value or {}
        else:
            value = admitted_mode(modes, subject)
        return mode_key(value) if complete else value["mode"]

    return {u: mode(structure.subj(u) or u) for u in structure.units}
