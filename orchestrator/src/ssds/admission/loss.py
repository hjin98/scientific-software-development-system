"""A ``LEDGER_LOSS``'s fields, recomputed from what this host reads (catalogue §23.6; Phase F step 7c, readings F54 to
F56).

The human gate signs a loss whose fields Admission can recompute exactly: the retained head, the replica's last
readable entry ``A``; every abandoned head the witnesses and the high-water mark show beyond ``A`` or off its chain,
each with its admission status, counted since Phase H H1b on the chain it lies on (:class:`Reading`); the content
reference of the qualification report gathering those reports, stored with the entry; and the controls in force at
``A``, which a loss re-establishes unchanged until a control fold exists (F46). A loss abandoning only
proved-never-admitted heads is a ``FORK_RESOLUTION`` with no boundary, and one abandoning nothing is a redesignation
(§23.6, §23.8): both are refused here.

:class:`Choice` is the rule that decides between a restore and a record when another chain of the ledger is named
(Phase H HR13): it reads one look and does no I/O.
"""

from __future__ import annotations

import contextlib
import hashlib
import os
from collections.abc import Callable, Iterable, Mapping
from dataclasses import replace
from functools import cached_property
from pathlib import Path
from typing import Any

from ssds.core.api.v1 import canonical_json
from ssds.derivation import History, TreeSource, trust_roots
from ssds.ledger.qualification import (Checkpoint, HighWaterMark, Scope, WitnessModel, WitnessSpec, enclosing_repository,
                                       host_keys, is_recovery, loss_status, named_set, noticed, qualify_segments, retires,
                                       segments)


def _sorted_keys(keys: Mapping[str, str]) -> list[dict[str, str]]:
    return [{"id": k, "public_key": keys[k]} for k in sorted(keys)]


def controls(chain: Any, trees: TreeSource) -> dict[str, Any]:
    """The controls in force at the chain's last readable entry (F56): witness model, trust roots and ruleset. The
    witness model is the last segment's (F59)."""

    entries = chain.entries[: chain.readable_through + 1]
    genesis = chain.genesis["fields"]
    roots = trust_roots(entries)
    # genesis's complete trust-root shape (Manual §25.2; revision 24): the folded dispatcher, runner and human keys,
    # and every other member, human_mechanism and the host keys included, at its genesis value, which no admissible
    # lifecycle path changes yet; runner keys follow the fold since step 9a, present when genesis declares them or a
    # lifecycle record named one, so a ledger that never had one keeps genesis's shape (review of 47612014, B1)
    runners = {"runner_keys": _sorted_keys(roots.runners)} \
        if "runner_keys" in genesis["trust_roots"] or roots.runners or roots.former_runners else {}
    return {
        "witnesses": in_force(chain).to_json(),
        "trust_roots": {**genesis["trust_roots"], "dispatcher_keys": _sorted_keys(roots.issue),
                        "human_keys": _sorted_keys(roots.humans), **runners},
        "ruleset": dict(History(chain, trees).ruleset(len(entries) - 1)),
    }


def in_force(chain: Any) -> WitnessModel:
    """The witness model in force at the chain's end: its last segment's (F59)."""

    found = [m for _, m in segments(chain)]
    if not found or found[-1] is None:
        raise ValueError("no witness model in force")
    return found[-1]


#: From the weakest proof of admission to the strongest: a head read on several chains takes the strongest any shows.
_STATUSES = ("PROVED_NEVER_ADMITTED", "POSSIBLY_ADMITTED", "KNOWN_ADMITTED")
#: What the qualification report says of a retirement (C-RET, case (7); Phase H HR8): the gate refused otherwise.
NO_RETIREMENT_SHOWN = "No response and no chain read shows a retirement of this ledger. This does not exclude one."


def statements_shown(statements: Mapping[WitnessSpec, Any], ledger_id: str, keys: Mapping[str, str]) -> list[dict[str, Any]]:
    """The retirement evidence in what witnesses hold: each authentic statement, with the witness holding it."""

    return [{"witness": {"id": w.id, "kind": w.kind, "location": w.location}, "statement": dict(s.body)}
            for w, s in sorted(statements.items(), key=lambda item: _order(item[0])) if retires(s, ledger_id, keys)]


def entries_shown(chains: Iterable[Any]) -> list[dict[str, Any]]:
    """The retirement evidence in authenticated chains: each ``LINEAGE_RETIREMENT``, past a halt included."""

    entries = {e.digest: e for chain in chains for e in chain.entries
               if (e.lifecycle or {}).get("kind") == "LINEAGE_RETIREMENT"}
    return [{"position": e.position, "digest": e.digest, "commit": e.commit} for e in entries.values()]


class _Side:
    """One authenticated chain that is read, with the witness sets it declares."""

    def __init__(self, chain: Any) -> None:
        self.chain = chain
        self.through = chain.readable_through
        self.found = segments(chain)
        self.noticed = noticed(chain)

    def holds(self, position: int, digest: str) -> bool:
        return 0 <= position < len(self.chain.entries) and self.chain.entries[position].digest == digest


class Reading:
    """What one look at the replica's ``chain``, the witnesses and this host's ``mark`` shows (Phase H HR9 to HR13):
    each entry's admission status, the heads that continuing from ``chain`` would abandon, the chains they lie on, and
    an open witness-set change. ``reports`` and ``statements`` are keyed by ``WitnessSpec``, a report
    None where the witness does not respond; ``side`` reads the chain of this ledger that ends at a commit, or None;
    ``judged`` says whether this host's gate noted that it judged a ``FORK_RESOLUTION`` entry (HR11). ``beside`` are the
    other chains of this ledger that were read whole (HR13, HR14): each of their entries off ``chain`` is a head it would
    abandon, and an entry they share with it is shown admitted where any of them shows it.

    Silence never loosens: whatever relaxes a check needs *shown admitted* or *proved never admitted*, and everything
    between them keeps the stricter side."""

    def __init__(self, chain: Any, reports: Mapping[WitnessSpec, Any], statements: Mapping[WitnessSpec, Any],
                 mark: HighWaterMark | None, side: Callable[[str], Any],
                 judged: Callable[[Any], bool] = lambda entry: False, beside: Iterable[Any] = ()) -> None:
        self.chain, self.reports, self.statements, self.mark, self._read = chain, reports, statements, mark, side
        self._judged = judged
        self.keys = host_keys(chain)
        self.entries = chain.entries[: chain.readable_through + 1]
        self.held = {w: sorted((c for c in cps if c.ledger_id == chain.ledger_id and c.authentic(self.keys)),
                               key=lambda c: (c.position, c.entry_digest))
                     for w, cps in reports.items() if cps is not None}
        self._has = {w: {(c.position, c.entry_digest) for c in cps} for w, cps in self.held.items()}
        self._noted = {w: {(c.position, c.entry_digest) for c in cps if c.noted(self.keys)} for w, cps in self.held.items()}
        self.replica = _Side(chain)
        self.beside = tuple(_Side(c) for c in beside)

    def before_last(self, beside: Iterable[Any] = ()) -> Reading:
        """The same look on the chain before its last entry, that entry's own checkpoints left out: what the gate that
        admitted it was shown, and what has come into evidence since (HR11). ``beside`` is the side that entry
        abandoned, where HR14 appended it."""

        last = self.chain.entries[-1]
        reports = {w: None if cps is None else [c for c in cps
                                                if (c.position, c.entry_digest) != (last.position, last.digest)]
                   for w, cps in self.reports.items()}
        return Reading(replace(self.chain, entries=self.chain.entries[:-1]), reports, self.statements, self.mark,
                       self._read, self._judged, beside)

    # -- counting (§23.6; HR9; HR13 *Statuses*) -------------------------------------------------------------------

    def _count(self, side: _Side, position: int) -> str:
        """One entry of a chain that is read, by §23.6's bound over the set in force at its position, the newest one
        declared at or before it, and over no other."""

        model = next((m for start, m in reversed(side.found) if start <= position), None)
        try:
            if model is None:
                raise ValueError("no witness set")
            model.validate()
        except ValueError:
            return "POSSIBLY_ADMITTED"  # nothing can be counted over a set that is no sound one
        head = (position, side.chain.entries[position].digest)
        status = loss_status(sum(1 for w in model.witnesses if head in self._has.get(w, ())),
                             sum(1 for w in model.witnesses if w not in self._has), model.f, model.q_a)
        # a copy without its notice does not hold a record that has one, but it does speak against "never" (HR18)
        held = status != "KNOWN_ADMITTED" or len(self.holding(position, side) & set(model.witnesses)) >= model.q_a
        return status if held else "POSSIBLY_ADMITTED"

    def holding(self, position: int, side: _Side | None = None) -> set[WitnessSpec]:
        """The witnesses that hold the chain's entry at ``position``, with its notice where it has one (HR18)."""

        side = side or self.replica
        head = (position, side.chain.entries[position].digest)
        return {w for w, heads in (self._noted if position in side.noticed else self._has).items() if head in heads}

    def shown(self, position: int) -> bool:
        """The chain's entry at ``position`` is *shown admitted*: on a chain read whole that holds it, it or a later one
        is known admitted, or this host's mark is at it or after it."""

        return any(self._admitted(side, position) for side in (self.replica, *self.beside)
                   if side is self.replica or side.holds(position, self.chain.entries[position].digest))

    def _admitted(self, side: _Side, position: int) -> bool:
        if self.mark is not None and self.mark.position >= position \
                and side.holds(self.mark.position, self.mark.entry_digest):
            return True
        return any(self._count(side, p) == "KNOWN_ADMITTED" for p in range(side.through, position - 1, -1))

    def finished(self, position: int) -> bool:
        """Whether the chain's recovery record at ``position`` is not *unfinished* (plan §3.3): it is shown admitted, or
        an entry that is no recovery record follows it, which was only appended after it was admitted (A24 E6). It says
        what may follow a record and what a head left behind may stop, and loosens nothing else."""

        return any(not is_recovery(e) for e in self.entries[position + 1:]) or self.shown(position)

    @property
    def unfinished(self) -> Any:
        """The chain's last entry, where it is an unfinished recovery record: nothing is appended after it (HR21)."""

        last = self.entries[-1]
        return last if is_recovery(last) and not self.finished(last.position) else None

    @cached_property
    def open_change(self) -> int | None:
        """The first witness-set change not shown admitted (HR16), by position."""

        return next((start for start, _ in self.replica.found[1:] if not self.shown(start)), None)

    # -- the heads in evidence -------------------------------------------------------------------------------------

    @cached_property
    def heads(self) -> dict[tuple[int, str], set[str]]:
        """Every head off the replica's chain that a response, the mark or a chain read whole shows, with the commits
        that name it."""

        out: dict[tuple[int, str], set[str]] = {}
        for side in self.beside:
            for e in side.chain.entries[: side.through + 1]:
                if self._off_chain(e.position, e.digest):
                    out.setdefault((e.position, e.digest), set()).add(e.commit)
        for cps in self.held.values():
            for c in cps:
                if self._off_chain(c.position, c.entry_digest):
                    out.setdefault((c.position, c.entry_digest), set()).add(c.entry_commit)
        if self.mark is not None and self._off_chain(self.mark.position, self.mark.entry_digest):
            out.setdefault((self.mark.position, self.mark.entry_digest), set())
        return out

    def _off_chain(self, position: int, digest: str) -> bool:
        return position >= len(self.entries) or self.entries[position].digest != digest

    @cached_property
    def sides(self) -> tuple[_Side, ...]:
        """The chains those heads lie on: the ones read whole, and each a checkpoint's commit leads to, where a
        repository at hand holds it and it reads as this ledger's. The highest head first, so that a head another's
        chain contains costs no second read."""

        out: list[_Side] = list(self.beside)
        for (position, digest), commits in sorted(self.heads.items(), reverse=True):
            if any(side.holds(position, digest) for side in out):
                continue
            for commit in sorted(commits):
                chain = self._read(commit)
                if chain is not None and _Side(chain).holds(position, digest):
                    out.append(_Side(chain))
                    break
        return tuple(out)

    def status(self, position: int, digest: str) -> str:
        """The admission status of a head off the replica's chain (HR13 *Statuses*). On the chain it lies on it is
        *known* admitted when it or a later entry is, and *proved never* only when all of them are; the mark at it or
        after it leaves it at least *possibly* admitted. With no such chain at hand, its own may have declared the very
        set that admitted it, so no count proves that it never was."""

        ranks = [1 if self._under_a_possible_head(position, digest) else 0]
        chains = [side for side in self.sides if side.holds(position, digest) and position <= side.through]
        for side in chains:
            ranks += [_STATUSES.index(self._count(side, p)) for p in range(position, side.through + 1)]
            if side.through < len(side.chain.entries) - 1 or self.mark is not None and self.mark.position >= position \
                    and side.holds(self.mark.position, self.mark.entry_digest):
                ranks.append(1)
        if not chains:
            known = any(sum(1 for w in m.witnesses if (position, digest) in self._has.get(w, ())) >= m.q_a
                        for start, m in self.replica.found if m is not None and start <= position)
            ranks.append(2 if known else 1)
        return _STATUSES[max(ranks)]

    @cached_property
    def _records(self) -> list[tuple[Any, Mapping[str, Any]]]:
        """Each head a recovery record of the chain already abandons, with the record's entry. A record counts only once
        shown admitted (HR11). On a chain with an open change a loss counts as before H1b, until H1d-2 (HR16)."""

        return [(e, a) for e, a in _abandonments(self.entries) if self.shown(e.position)
                or self.open_change is not None and e.lifecycle["kind"] == "LEDGER_LOSS"]

    @cached_property
    def _records_at_hand(self) -> list[tuple[Any, Mapping[str, Any]]]:
        """Those, and the same of every other chain at hand, where that chain shows the record admitted: what a record
        says of a head's admission holds whichever chain is continued (HR13 *Statuses*)."""

        return self._records + [(e, a) for side in self.sides for e, a in _abandonments(
            side.chain.entries[: side.through + 1]) if self._admitted(side, e.position)]

    def beneath(self, position: int, digest: str) -> list[Any] | None:
        """The entries up to the one at ``position`` on the chain at hand that holds it; None where none does."""

        return next((list(side.chain.entries[: position + 1]) for side in self.sides if side.holds(position, digest)), None)

    @cached_property
    def _gone(self) -> set[Any]:
        """What those records abandon: the heads they name, which qualification no longer reads, and with each head of a
        record shown admitted the entries before it on its side (HR13). Such an entry stays in evidence while a response
        or the mark shows it, for qualification still reads it; while a resolution nobody judged names it (HR11); and
        before a head proved never admitted unless that is proved of it too."""

        gone = {a.get("digest") for _, a in self._records}
        kept = {(c.position, c.entry_digest) for cps in self.held.values() for c in cps} | self._claimed
        if self.mark is not None:
            kept.add((self.mark.position, self.mark.entry_digest))
        for record, a in self._records:
            if self.shown(record.position):
                gone |= {e.digest for e in self.beneath(a["position"], a["digest"]) or ()
                         if (e.position, e.digest) not in kept and self._off_chain(e.position, e.digest)
                         and (a["status"] != "PROVED_NEVER_ADMITTED"
                              or self.status(e.position, e.digest) == "PROVED_NEVER_ADMITTED")}
        return gone

    def _under_a_possible_head(self, position: int, digest: str) -> bool:
        """A head that may have been admitted lies over the entry, or may, so that nothing proves the entry never was
        (HR13 *Statuses*): one a record names with that status, on the chain at hand that holds both, or a later one
        whose own chain is not at hand. A head a record abandons does not lie over what follows that record. What a
        chain at hand shows over the entry is counted there."""

        named = {a["digest"] for _, a in self._records}
        if any(p > position and d not in named and self.beneath(p, d) is None for p, d in self.heads):
            return True
        for record, a in self._records_at_hand:
            if a["status"] != "PROVED_NEVER_ADMITTED" and a["position"] >= position:
                under = self.beneath(a["position"], a["digest"])
                if digest in {e.digest for e in under} if under is not None else a["position"] > position and not any(
                        s.holds(position, digest) and s.holds(record.position, record.digest) for s in self.sides):
                    return True
        return False

    @cached_property
    def _claimed(self) -> set[tuple[int, str]]:
        """The heads a ``FORK_RESOLUTION`` of the chain names that is neither shown admitted nor noted as judged here.
        Its word for them is unproved, and any record admitted after it would settle it: so they stay in evidence also
        when nothing answers with them (*silence never loosens*; HR11, R27-B1)."""

        return {(a["position"], a["digest"]) for e in self.entries
                if (e.lifecycle or {}).get("kind") == "FORK_RESOLUTION" and not self.shown(e.position)
                and not self._judged(e)
                for a in e.lifecycle["fields"]["abandoned"] if self._off_chain(a["position"], a["digest"])}

    @cached_property
    def named(self) -> list[dict[str, Any]]:
        """The named set: every head that continuing from the replica's chain would abandon, with its status (HR13)."""

        return [{"position": p, "digest": d, "status": self.status(p, d)}
                for p, d in sorted(self._claimed.union(self.heads)) if d not in self._gone]

    # -- what stops a record from being written (HR20) ---------------------------------------------------------------

    @cached_property
    def _settled(self) -> set[Any]:
        """The heads that a finished record of the chain names."""

        return {a.get("digest") for e, a in _abandonments(self.entries) if self.finished(e.position)}

    def heads_at(self, witnesses: Iterable[WitnessSpec]) -> list[tuple[int, str]]:
        """Every head off the chain that one of ``witnesses`` holds: each conflicts with its entries or lies beyond."""

        return sorted({at for w in witnesses for at in self._has.get(w, ()) if self._off_chain(*at)})

    def stopping(self, entry: Any, heads: Iterable[tuple[int, str]]) -> list[tuple[int, str]]:
        """Which of ``heads``, all off the chain, stop ``entry`` (HR20; A24 E6): any but one that a finished record of
        the chain abandons, and one that ``entry`` abandons itself, which must still be proved never admitted unless
        ``entry`` is a ``LEDGER_LOSS``."""

        own = {a["digest"] for _, a in _abandonments([entry])}
        loss = (entry.lifecycle or {}).get("kind") == "LEDGER_LOSS"
        return [(p, d) for p, d in heads if d not in self._settled
                and not (d in own and (loss or self.status(p, d) == "PROVED_NEVER_ADMITTED"))]

    @cached_property
    def _notices(self) -> list[tuple[Checkpoint, list[WitnessModel]]]:
        """Each checkpoint read with a notice that counts, and the sets that notice names."""

        out = []
        for c in (c for cps in self.held.values() for c in cps if c.notice is not None):
            record = c.notice.record(c, self.keys)
            if record is not None:
                scope = Scope.decode(c.notice.scope) if c.notice.scope is not None else None
                named = [named_set(record), *(scope.sets if scope is not None else ())]
                out.append((c, [model for model in named if model is not None]))
        return out

    @cached_property
    def declared(self) -> list[WitnessSpec]:
        """Every witness of a set that the chain declares or that a notice in this look names (HR19)."""

        models = [m for _, m in self.replica.found if m is not None] + [m for _, named in self._notices for m in named]
        return list(dict.fromkeys(w for model in models for w in model.witnesses))

    def unscoped(self, scope: Scope) -> bool:
        """Whether a notice of an entry off the chain, which no finished record of it abandons, names a set that neither
        ``scope`` nor the chain does: one that the gate which built the scope was not shown (HR21)."""

        known = [*scope.sets, *(m for _, m in self.replica.found)]
        return any(model not in known for c, named in self._notices for model in named
                   if self._off_chain(c.position, c.entry_digest) and c.entry_digest not in self._settled)

    def returned(self, scope: Scope | None) -> bool:
        """Whether a set that ``scope`` states lost gives its read quorum after all (HR21)."""

        return scope is not None and any(sum(w in self.held for w in m.witnesses) >= m.r for m in scope.lost)

    # -- what an interrupted record still rests on (HR11) ----------------------------------------------------------

    def resolution_stands(self, abandoned: Iterable[Mapping[str, Any]], judged: bool) -> bool:
        """Whether an interrupted ``FORK_RESOLUTION`` may still be completed over the heads it names: each one still
        shown must be proved never admitted, and one nothing shows any more is let pass only for a resolution this
        gate judged, whose count was HR13's."""

        return all(self.status(*head) == "PROVED_NEVER_ADMITTED" if head in self.heads else judged
                   for head in ((a["position"], a["digest"]) for a in abandoned))

    def record_stands(self, record: Mapping[str, Any], judged: bool) -> bool:
        """Whether today's evidence, read before an interrupted ``LEDGER_LOSS`` or ``FORK_RESOLUTION``, still allows it:
        it names every head in evidence, and a resolution's are all still proved never admitted."""

        abandoned = record["fields"]["abandoned"]
        names = {(a["position"], a["digest"]) for a in abandoned}
        if any((n["position"], n["digest"]) not in names for n in self.named):
            return False
        return record["kind"] == "LEDGER_LOSS" or self.resolution_stands(abandoned, judged) \
            and all(n["status"] == "PROVED_NEVER_ADMITTED" for n in self.named)

    # -- a loss's fields (F54 to F56) ------------------------------------------------------------------------------

    @cached_property
    def lost_changes(self) -> list[Any]:
        """The witness-set changes on the chains at hand that continuing from this one leaves behind (finding F-H-8):
        such a change may have been admitted, and a copy that holds it can then read as current too."""

        found = {(start, side.chain.entries[start].digest): side.chain.entries[start]
                 for side in self.sides for start in _changes(side.chain)}
        return [found[at] for at in sorted(found) if self._off_chain(*at) and at[1] not in self._gone]

    @property
    def silent(self) -> list[WitnessSpec]:
        return [w for w in sorted(self.reports, key=_order) if w not in self.held]

    def fields(self, trees: TreeSource, replica: Any = None) -> tuple[dict[str, Any], bytes]:
        """A ``LEDGER_LOSS``'s fields and its report object. The report names each witness whole, and those that did
        not respond, and says what that leaves open (HR8). With ``replica``, the chain this one is chosen over (HR14),
        the report names both heads."""

        last, mark = self.entries[-1], self.mark
        witnesses = sorted(self.reports, key=_order)
        own = last if replica is None else replica.entries[-1]
        report = canonical_json({
            "ledger_id": self.chain.ledger_id,
            "replica_head": {"position": own.position, "digest": own.digest},
            **({} if replica is None else {"chosen_head": {"position": last.position, "digest": last.digest}}),
            "high_water": {"position": mark.position, "entry_digest": mark.entry_digest} if mark is not None else None,
            "witnesses": [{"id": w.id, "kind": w.kind, "location": w.location,
                           "checkpoints": [c.to_json() for c in self.held[w]] if w in self.held else None}
                          for w in witnesses],
            "not_responding": sorted({w.id for w in self.silent}),
            "retirement": NO_RETIREMENT_SHOWN,
        })
        return {"retained": {"position": last.position, "digest": last.digest}, "abandoned": self.named,
                "report": "sha256:" + hashlib.sha256(report).hexdigest(),
                "controls": controls(self.chain, trees)}, report


class Choice:
    """The rule that decides between a restore and a record when the operator names another chain of the ledger (Phase H
    HR13; readings F47, F50): ``reading`` is one look at that chain, ``S``, with the ``replica``'s chain ``L`` and the
    source's ``own`` chain read whole beside it. The heads continuing from ``S`` would abandon, its named set, decide:
    none is a restore, all proved never admitted a ``FORK_RESOLUTION``, and anything else a ``LEDGER_LOSS``. None of the
    chains is halted or unreadable, and all begin with one genesis; the caller has seen to that."""

    def __init__(self, reading: Reading, replica: Any, own: Any = None) -> None:
        self.reading, self.chosen, self.replica = reading, reading.chain, replica
        pairs = zip(self.chosen.entries, replica.entries, strict=False)
        self.shared = next((a.position for a, b in pairs if a.digest != b.digest),
                           min(len(self.chosen.entries), len(replica.entries))) - 1
        self.gained = self.chosen.entries[self.shared + 1:]
        self.dropped = replica.entries[self.shared + 1:]
        #: what the source holds beyond ``S``, or beside it: named in the record, kept only in the source
        self.left_out = () if own is None else tuple(
            e for e in own.entries if e.position >= len(self.chosen.entries)
            or self.chosen.entries[e.position].digest != e.digest)

    @cached_property
    def state(self) -> str:
        """``L``'s verdict beneath any retirement (HR9), from this look."""

        return qualify_segments(self.replica, self.reading.reports, self.reading.keys, self.reading.mark).state

    @cached_property
    def route(self) -> str:
        statuses = {n["status"] for n in self.reading.named}
        return "RESTORE" if not statuses else \
            "FORK_RESOLUTION" if statuses == {"PROVED_NEVER_ADMITTED"} else "LEDGER_LOSS"

    @cached_property
    def _observed(self) -> bool:
        """Something observed, a checkpoint or the mark, lies on an entry only ``S`` has."""

        gained = {(e.position, e.digest) for e in self.gained}
        mark = self.reading.mark
        return mark is not None and (mark.position, mark.entry_digest) in gained \
            or any((c.position, c.entry_digest) in gained for cps in self.reading.held.values() for c in cps)

    def refused(self) -> list[str]:
        """Why no route is open at all, whatever the named set is."""

        if not self.gained:
            return ["the source holds no entry this replica lacks"]
        problems = []
        if self.reading.open_change is not None:
            problems.append(f"the witness-set change at {self.reading.open_change} is not shown admitted: Phase H step "
                            "H1d-2 (HR16)")
        problems += [f"the replica changed its witness set at {start}, after the last entry both sides share: Phase H "
                     "step H1d-2 (HR16)" for start in _changes(self.replica) if start > self.shared]
        gained = {e.digest for e in self.gained}
        for e in self.dropped:
            if (e.lifecycle or {}).get("kind") not in ("FORK_RESOLUTION", "LEDGER_LOSS") \
                    or self.reading.status(e.position, e.digest) == "PROVED_NEVER_ADMITTED":
                continue
            abandoned = [a for a in e.lifecycle["fields"]["abandoned"] if isinstance(a, Mapping)]
            sides = [self.reading.beneath(a["position"], a["digest"]) for a in abandoned]
            if gained & ({a["digest"] for a in abandoned} | {x.digest for side in sides for x in side or ()}):
                problems.append(f"the {e.lifecycle['kind']} at {e.position} abandons an entry of the source and is not "
                                "proved never admitted: abandoned entries are never merged (§23.8)")
            elif any(side is None and a["position"] > self.shared + 1 for a, side in zip(abandoned, sides, strict=True)):
                problems.append(f"the {e.lifecycle['kind']} at {e.position} abandons a head whose own chain is not at "
                                "hand: whether the source's entries lie before it cannot be told (§23.8)")
        commits: dict[tuple[int, str], set[str]] = {}
        for at, commit in [((c.position, c.entry_digest), c.entry_commit) for cps in self.reading.held.values()
                           for c in cps] + [((e.position, e.digest), e.commit) for e in self.replica.entries]:
            commits.setdefault(at, set()).add(commit)
        problems += [f"the source holds entry {e.position} under another commit than the one this ledger knows"
                     for e in self.chosen.entries if e.commit not in commits.get((e.position, e.digest), {e.commit})]
        if self.route == "LEDGER_LOSS" and self.state == "QUALIFIED" \
                or self.route != "LEDGER_LOSS" and self.state == "QUALIFIED" and not self._observed:
            problems.append(f"the replica is QUALIFIED: no {self.route} is admitted over it"
                            + ("" if self.route == "LEDGER_LOSS" else ", and nothing observed lies on the source's side"))
        return problems

    def unrestorable(self) -> list[str]:
        """Why this is no restore."""

        if self.route != "RESTORE":
            return [f"continuing from the source abandons {len(self.reading.named)} head(s): that takes a "
                    f"{self.route}, signed by a human (ssds admission recover {self.route})"]
        return [f"a restore would drop the retirement at {e.position} (§24.2)" for e in self.dropped
                if (e.lifecycle or {}).get("kind") == "LINEAGE_RETIREMENT"]

    def unrecordable(self, kind: str) -> list[str]:
        """Why no record of ``kind`` is appended after ``S``'s last entry; that entry's own admission aside."""

        if self.route == "RESTORE":
            return ["continuing from the source abandons nothing: that is a restore, with no record (ssds admission "
                    "restore)"]
        problems = [] if self.route == kind else [f"continuing from the source takes a {self.route}, not a {kind}"]
        return problems + [f"the source changed its witness set at {start}, after the last entry both sides share: "
                           "Phase H step H1d-2 (HR16)" for start in _changes(self.chosen) if start > self.shared]

    @cached_property
    def last_shown(self) -> int | None:
        """``S``'s last entry that is shown admitted: a record follows no other (§22.4)."""

        return next((e.position for e in reversed(self.chosen.entries) if self.reading.shown(e.position)), None)


def _abandonments(entries: Iterable[Any]) -> list[tuple[Any, Mapping[str, Any]]]:
    """Each head a recovery record among ``entries`` names, with the record's entry."""

    return [(e, a) for e in entries if (e.lifecycle or {}).get("kind") in ("FORK_RESOLUTION", "LEDGER_LOSS")
            for a in e.lifecycle["fields"]["abandoned"] if isinstance(a, Mapping)]


def _changes(chain: Any) -> list[int]:
    return [start for start, _ in segments(chain)[1:]]


def _order(witness: WitnessSpec) -> tuple[str, str, str]:
    return witness.id, witness.kind, witness.location


def loss_problems(fields: Any, expected: Mapping[str, Any], known: Iterable[WitnessSpec], home: Path) -> list[str]:
    """Why a loss's ``fields`` cannot be admitted against their recomputation ``expected``; none if they can."""

    if not isinstance(fields, Mapping) or set(fields) != {"retained", "abandoned", "report", "controls"}:
        return ["a loss carries exactly retained, abandoned, report and controls"]
    problems = [f"{name} is not the recomputed {name} (§23.6; readings F54-F56)"
                for name in ("retained", "abandoned", "report") if fields[name] != expected[name]]
    problems += controls_problems(fields["controls"], expected["controls"], known, home)
    statuses = [a["status"] for a in expected["abandoned"]]
    if not statuses:
        problems.append("nothing is abandoned: an intact head is a redesignation (§23.8)")
    elif all(s == "PROVED_NEVER_ADMITTED" for s in statuses):
        problems.append("every abandoned head is proved never admitted: a FORK_RESOLUTION with no boundary (§23.6)")
    return problems


def new_model(raw: Any, current: Mapping[str, Any], known: Iterable[WitnessSpec],
              home: Path) -> tuple[WitnessModel | None, list[str]]:
    """A re-established witness model: well formed, ``quorum_sound`` and class-sound (``WitnessModel.validate``, the
    "deployment_classes_sound at redesignation"), different from the model in force (readings F60, F62), and entirely new
    (§23.8; Phase H HR19): no witness of it has the identifier or the location of one that is ``known``, a set the chain
    declares or a notice names, or of another of its own. So a set never answers for what an earlier one held, and an
    identifier, all that a ``/1`` gate receipt names a witness by, stays one witness's for the ledger's life (HR8).
    Whether they answer and hold nothing is asked of them, not here."""

    try:
        model = WitnessModel.from_json(raw)
        model.validate()
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        return None, [f"the new witness model is not sound: {exc}"]
    if model == WitnessModel.from_json(current):
        return None, ["the new witness model is the one in force"]
    if any(not isinstance(value, str) for w in model.witnesses for value in (w.id, w.location)):
        return None, ["the new witness model is not sound: an identifier and a location are text"]
    known = list(known)
    problems = []
    for i, w in enumerate(model.witnesses):
        others = [*known, *model.witnesses[:i]]
        if any(w.id == o.id or w.location == o.location for o in others):
            problems.append(f"witness {w.id!r} has the identifier or the location of another witness of this ledger: a "
                            "new set is entirely new (§23.8)")
        elif w.kind == "FILE":
            problems += [f"witness {w.id!r} at {w.location} {why}" for why in misplaced(w, others, home)]
    return model, problems


def misplaced(witness: WitnessSpec, others: Iterable[WitnessSpec], home: Path) -> list[str]:
    """Why a new ``FILE`` witness may not lie where it does (HR19)."""

    path = Path(witness.location)
    try:
        if not path.is_absolute() or os.path.realpath(path) != witness.location or not path.is_dir():
            return ["is not named by the absolute, resolved path of an existing folder"]
        if path.is_relative_to(home.resolve()):
            return ["lies in the SSDS home"]
        repository = enclosing_repository(path)
    except (OSError, ValueError) as why:
        return [f"cannot be examined: {why}"]
    if repository is not None:
        return [f"lies in the repository at {repository}"]
    for other in others:
        with contextlib.suppress(OSError, TypeError, ValueError):
            place = Path(os.path.realpath(other.location)) if other.kind == "FILE" else None
            if place is not None and (path.is_relative_to(place) or place.is_relative_to(path)):
                return [f"contains, or lies in, witness {other.id!r}"]
    return []


def _reordered(raw: Any, current: Mapping[str, Any]) -> bool:
    """Whether ``raw`` is ``current``, at most with its witnesses in another order: a set has none (HR19)."""

    try:
        one, other = ((canonical_json({**model, "witnesses": []}), sorted(map(canonical_json, model["witnesses"])))
                      for model in (raw, current))
        return one == other
    except (KeyError, TypeError, ValueError):
        return False


def controls_problems(controls: Any, expected: Mapping[str, Any], known: Iterable[WitnessSpec], home: Path) -> list[str]:
    """A loss re-establishes the controls in force (F46): equal, except that its witness member may name a new sound
    set, the redesignation it carries (F62)."""

    if not isinstance(controls, Mapping) or set(controls) != set(expected):
        return ["controls is not the recomputed controls (§23.6; readings F54-F56)"]
    problems = [f"controls' {name} is not the one in force (F46)" for name in expected
                if name != "witnesses" and controls[name] != expected[name]]
    if not _reordered(controls["witnesses"], expected["witnesses"]):
        problems += new_model(controls["witnesses"], expected["witnesses"], known, home)[1]
    return problems


def redesignation_problems(fields: Any, head: Any, expected: Mapping[str, Any], unqualified: bool,
                           refs: Any, known: Iterable[WitnessSpec], home: Path) -> list[str]:
    """Why a ``WITNESS_SET_REDESIGNATION``'s ``fields`` cannot be admitted after ``head`` (reading F60): exactly a
    sound new model and ``continues_from`` the intact head, with no evidence of a later head (any is a loss's, F62);
    under ``UNQUALIFIED`` the record's ``refs`` names the stored report its continuity rests on, and otherwise none."""

    if not isinstance(fields, Mapping) or set(fields) != {"witnesses", "continues_from"}:
        return ["a redesignation carries exactly its witnesses and continues_from"]
    problems = new_model(fields["witnesses"], expected["controls"]["witnesses"], known, home)[1]
    if fields["continues_from"] != head.digest:
        problems.append("continues_from is not the intact head it is appended after (§23.8)")
    if expected["abandoned"]:
        problems.append("a later head is in evidence: a LEDGER_LOSS re-establishing the witness set carries it (F62)")
    wanted = [report_ref(expected["report"])] if unqualified else []
    if refs != wanted:
        problems.append("under UNQUALIFIED the record names the report its continuity rests on, and otherwise none "
                        "(§23.8; F60)")
    return problems


def report_ref(digest: str) -> dict[str, str]:
    return {"store": "LEDGER", "digest": digest, "media_type": "application/json"}


def resolution_problems(fields: Any, expected: Mapping[str, Any]) -> list[str]:
    """Why a ``FORK_RESOLUTION``'s ``fields`` cannot be admitted against the loss evidence ``expected``; none if they
    can (§23.6; reading F58). It abandons exactly the heads a loss would name, every one proved never admitted, so it
    sets no boundary: any other abandonment is a ``LEDGER_LOSS``. The replica keeps its own side; choosing the side it
    does not hold needs a ref restore (F47)."""

    if not isinstance(fields, Mapping) or set(fields) != {"abandoned"}:
        return ["a fork resolution carries exactly its abandoned heads"]
    problems = [] if fields["abandoned"] == expected["abandoned"] else \
        ["abandoned is not the recomputed abandoned (§23.6; readings F54, F58)"]
    statuses = [a["status"] for a in expected["abandoned"]]
    if not statuses:
        problems.append("nothing is abandoned: there is no fork to resolve")
    elif any(s != "PROVED_NEVER_ADMITTED" for s in statuses):
        problems.append("a head not proved never admitted is abandoned only by a LEDGER_LOSS (§23.6)")
    return problems


__all__ = ["Choice", "NO_RETIREMENT_SHOWN", "Reading", "controls", "controls_problems", "entries_shown", "in_force",
           "loss_problems", "new_model", "redesignation_problems", "report_ref", "resolution_problems"]
