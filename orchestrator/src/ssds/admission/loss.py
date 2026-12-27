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
import json
import os
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path
from typing import Any

from ssds.core.api.v1 import canonical_json
from ssds.derivation import Finding, History, Obligation, TreeSource, abandoned_surfaced, trust_roots
from ssds.ledger.qualification import (ABANDONED, Checkpoint, HighWaterMark, Scope, Unjudged, WitnessModel, WitnessSpec,
                                       abandonments, enclosing_repository, host_keys, is_recovery, loss_status,
                                       named_set, noticed, qualify_segments, retires, scope_of, segments)
from ssds.ledger.read import Chain, Remnant, is_digest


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


def _sound(model: WitnessModel | None) -> bool:
    """Whether a set that was read is one: no other can be asked, or counted over (HR29)."""

    try:
        return model is not None and model.validate() is None
    except ValueError:
        return False


@dataclass(frozen=True)
class Checked(Chain):
    """A chain whose retained content R116's check was made of, cut at the first faulty place that was found (Phase H HR28);
    ``decided`` False where that check could not decide. A chain that is none of these was not checked yet: one that only
    a source has, until it is imported."""

    decided: bool = True


@dataclass(frozen=True)
class Lost(Chain):
    """A replica that is lost or damaged (Phase H HR31): none of its entries is taken as read. ``ref`` is what stands for
    its ledger ref, ``last`` the entry of it that was read last, and ``broken`` how many of its objects could not be."""

    entries: tuple[Any, ...] = ()
    ref: str | None = None
    last: Remnant | None = None
    broken: int = 0


class _Side:
    """One authenticated chain that is read, with the witness sets it declares. The entries from its first faulty place on
    are evidence (Phase H HR28, HR29): what they name is read as far as it can be, whatever led to the chain."""

    def __init__(self, chain: Any) -> None:
        self.chain = chain
        #: whether R116's check decided, or None where it was not made yet (HR34)
        self.checked = chain.decided if isinstance(chain, Checked) else None
        self.through = chain.readable_through
        self.last = len(chain.entries) - 1
        self.entries = chain.entries
        self.past = self.entries[self.through + 1:]
        chain = replace(chain, halt=None, unreadable=None)
        #: None where an entry may have put another set in force and does not say which, readably
        self.found = [(start, model if start <= self.through or _sound(model) else None) for start, model in segments(chain)]
        self.changes = frozenset(start for start, _ in self.found[1:])
        self.noticed = noticed(chain)
        unsaid = {start for start, model in self.found if model is None}
        #: from here on nothing proves that an entry was never admitted (HR28, *Counting*)
        self.unsaid = next((e.position for e in self.past if e.position in unsaid or e.lifecycle is not None
                            and not isinstance(e.lifecycle.get("kind"), str)), len(chain.entries))

    def holds(self, position: int, digest: str) -> bool:
        return 0 <= position < len(self.chain.entries) and self.chain.entries[position].digest == digest

    def end(self, position: int) -> int:
        """The last entry that can show the one at ``position`` admitted or finished: nothing from the first faulty place
        on does that for what lies before it (HR29)."""

        return self.through if position <= self.through else self.last


@dataclass(frozen=True)
class Noted:
    """A checkpoint read with a notice that counts: the recovery record, the entry beneath it and what it names."""

    checkpoint: Checkpoint
    record: Mapping[str, Any]
    prev: str
    scope: Scope | None

    @property
    def at(self) -> tuple[int, str]:
        return self.checkpoint.position, self.checkpoint.entry_digest

    @property
    def lifecycle(self) -> Mapping[str, Any]:
        """With ``objects``, what ``abandonments`` reads of an entry. A notice keeps no report: the heads a
        redesignation leaves behind are not known from it."""

        return self.record

    @property
    def objects(self) -> Mapping[str, bytes]:
        return {}

    @property
    def model(self) -> WitnessModel | None:
        """The set it names, if it is a change or may be one: a loss's notice alone does not say whether it is (HR17).
        None where that is no sound one."""

        model = named_set(self.record)
        return model if _sound(model) else None

    @property
    def sets(self) -> list[WitnessModel]:
        return [m for m in (self.model, *(self.scope.sets if self.scope is not None else ())) if m is not None]


class Reading:
    """What one look at the replica's ``chain``, the witnesses and this host's ``mark`` shows (Phase H HR9 to HR13):
    each entry's admission status, the heads that continuing from ``chain`` would abandon, and the chains they lie on.
    ``reports`` and ``statements`` are keyed by ``WitnessSpec``, a report
    None where the witness does not respond; ``side`` reads the chain of this ledger that ends at a commit, or None;
    ``judged`` says whether this host's gate noted that it judged a ``FORK_RESOLUTION`` entry (HR11). ``beside`` are the
    other chains of this ledger that were read whole (HR13, HR14): each of their entries off ``chain`` is a head it would
    abandon, and an entry they share with it is shown admitted where any of them shows it. ``sides`` are these and the
    chains that the heads in evidence lie on. The unfinished recovery records at the end of one read whole, before its
    first faulty place, and those of every side from that place on are ``dropped``: whatever is continued from ``chain``
    replaces them, and all they had left behind stays in evidence (HR25, HR29). The argument ``unread`` holds the
    files for which a witness gave no report (H7R3); the attribute of that name, the dropped records that could not be
    followed. ``kept`` is given where a new repository takes the replica's place: it reads as ``side`` does, but only a
    chain that the new one will hold, and it alone decides which heads count, and with what status (HR31).

    Silence never loosens: whatever relaxes a check needs *shown admitted* or *proved never admitted*, and everything
    between them keeps the stricter side."""

    def __init__(self, chain: Any, reports: Mapping[WitnessSpec, Any], statements: Mapping[WitnessSpec, Any],
                 mark: HighWaterMark | None, side: Callable[[str], Any],
                 judged: Callable[[Any], bool] = lambda entry: False, beside: Iterable[Any] = (),
                 unread: Mapping[WitnessSpec, Iterable[Unjudged]] | None = None,
                 kept: Callable[[str], Any] | None = None) -> None:
        self.chain, self.reports, self.statements, self.mark, self._read = chain, reports, statements, mark, side
        self._judged, self._unread, self._kept = judged, unread or {}, kept
        self.keys = host_keys(chain)
        self.entries = chain.entries[: chain.readable_through + 1]
        self.held = {w: sorted((c for c in cps if c.ledger_id == chain.ledger_id and c.authentic(self.keys)),
                               key=lambda c: (c.position, c.entry_digest))
                     for w, cps in reports.items() if cps is not None}
        self._has = {w: {(c.position, c.entry_digest) for c in cps} for w, cps in self.held.items()}
        self._noted = {w: {(c.position, c.entry_digest) for c in cps if c.noted(self.keys)} for w, cps in self.held.items()}
        self.replica = _Side(chain)
        self.dropped: list[Any] = []
        #: the entries that lie from the first faulty place on of each chain that has them, and not on this one: they may
        #: refuse, and never permit (HR29)
        self.past: set[str] = set()
        #: a dropped record under another: it was admitted once, for otherwise nothing would have followed it (HR21)
        self._followed: set[str] = set()
        #: a dropped record whose second parent cannot be read: what it left behind is not known
        self.unread: list[Any] = []
        self.beside = [_Side(c) for c in beside]
        self.sides = self._at_hand()
        self._statuses: dict[tuple[int, str], str] = {}

    def _at_hand(self) -> tuple[_Side, ...]:
        """The chains read whole, and each that a checkpoint's commit leads to, where a repository at hand holds it and it
        reads as this ledger's; with the chain of each dropped record's second parent (HR14), which is read whole too, and
        so on until nothing leads to another. Every commit is read that no chain read before it contains, the highest head
        first: two commits of one entry are two copies of its chain, and one may be damaged. What the chains say together
        is taken from all of them each time, so that it does not depend on which was read first."""

        led: list[_Side] = []
        known = {e.commit for side in self.beside for e in side.entries}
        for (position, digest), commits in sorted(self._shown().items(), reverse=True):
            for commit in sorted(commits - known):
                chain = self._read(commit)
                if chain is not None and (side := _Side(chain)).holds(position, digest):
                    led.append(side)
                    known |= {e.commit for e in side.entries}
        while True:
            sides = *self.beside, *led
            whole = {e.digest for side in sides for e in side.entries[: side.through + 1]}
            self.past = {e.digest for side in (self.replica, *sides) for e in side.past
                         if self.off_chain(e.position, e.digest)} - whole
            ends, parents, unread = {side.entries[-1].commit for side in self.beside}, {}, {}
            self.dropped, self._followed = [], set()
            for side in sides:
                for e in self._dropped_of(side, side in self.beside):
                    self.dropped.append(e)
                    if e.position < side.end(e.position) and is_recovery(side.entries[e.position + 1]):
                        self._followed.add(e.digest)
                    if len(e.parents) > 1 and e.parents[1] not in ends:
                        parents[e.parents[1]] = chain = self._read(e.parents[1])
                        if chain is None:
                            unread[e.digest] = e
            self.unread = list(unread.values())
            more = [_Side(chain) for chain in parents.values() if chain is not None]
            if not more:
                return sides
            self.beside += more

    def _dropped_of(self, side: _Side, whole: bool) -> list[Any]:
        """The records of ``side`` that are dropped. One that lies from its fault on, and that another chain at hand has
        whole, is judged on that one."""

        behind = [e for e in side.past if is_recovery(e) and e.digest in self.past]
        for e in reversed(side.entries[1: side.through + 1] if whole else ()):
            if not is_recovery(e) or not self.off_chain(e.position, e.digest) or self.admitted_on(side, e.position):
                break
            behind.append(e)
        return behind

    def before_last(self, beside: Iterable[Any] = ()) -> Reading:
        """The same look on the chain before its last entry, that entry's own checkpoints left out: what the gate that
        admitted it was shown, and what has come into evidence since (HR11). ``beside`` is the side that entry
        abandoned, where HR14 appended it."""

        last = self.chain.entries[-1]
        reports = {w: None if cps is None else [c for c in cps
                                                if (c.position, c.entry_digest) != (last.position, last.digest)]
                   for w, cps in self.reports.items()}
        return Reading(replace(self.chain, entries=self.chain.entries[:-1]), reports, self.statements, self.mark,
                       self._read, self._judged, beside, self._unread, self._kept)

    @cached_property
    def _apart(self) -> Reading:
        """The same look, with no chain at hand but those that the ledger's new repository will hold: what a start counts
        after a crash (HR31). The heads in evidence are this one's."""

        found = Reading(self.chain, self.reports, self.statements, self.mark, self._kept, self._judged, (), self._unread)
        found.heads = self.heads
        return found

    @property
    def aside(self) -> bool:
        """Whether the chain may itself be a side that the ledger abandoned: a head off it that may have been admitted
        stands at or before its last entry, and the new repository will not hold that head's chain (HR31)."""

        return any(n["status"] != "PROVED_NEVER_ADMITTED" and n["position"] <= self.entries[-1].position
                   and self._apart.beneath(n["position"], n["digest"]) is None for n in self.named)

    @property
    def unjudged(self) -> list[str]:
        """Each file at a witness of this look that could not be read whole, a retirement statement that could not be
        judged included, with its witness (Phase H H7R3): what it says may forbid any recovery record."""

        return [f.at(w) for w in sorted(self.reports, key=_order)
                for f in (*self._unread.get(w, ()), self.statements.get(w)) if isinstance(f, Unjudged)]

    # -- counting (§23.6; HR9; HR13 *Statuses*) -------------------------------------------------------------------

    def _count(self, side: _Side, position: int) -> str:
        """One entry of a chain that is read, by §23.6's bound over the set in force at its position, the newest one
        declared at or before it, and over no other. Where an entry from the chain's first faulty place up to it may have
        put another one in force without saying which, it is at least possibly admitted (HR28)."""

        model = next((m for start, m in reversed(side.found) if start <= position), None)
        having, holding = self.having((position, side.chain.entries[position].digest)), self.holding(position, side)
        # who holds a change also holds the entry it was appended to (§23.6; HR23), whether its chain is at hand or not;
        # a change at the first faulty place speaks against "never" alone (HR29)
        if position + 1 in side.changes:
            having |= self.having((position + 1, side.chain.entries[position + 1].digest))
            holding |= self.holding(position + 1, side) if position < side.end(position) else set()
        for change in self.notices:
            if change.model is not None and (change.at[0] - 1, change.prev) == (position, side.chain.entries[position].digest):
                having |= self.having(change.at)
                if position > side.through or change.at[1] not in self.past:
                    holding |= self.having(change.at, True)
        status = self._over(model, having, holding)
        return max(status, "POSSIBLY_ADMITTED", key=_STATUSES.index) if position >= side.unsaid else status

    def _over(self, model: WitnessModel | None, having: set[WitnessSpec], holding: set[WitnessSpec]) -> str:
        """§23.6's bound over ``model``. A copy without its notice does not hold a record that has one, but it does speak
        against "never" (HR18): the first are ``holding``, both are ``having``."""

        try:
            if model is None:
                raise ValueError("no witness set")
            model.validate()
        except ValueError:
            return "POSSIBLY_ADMITTED"  # nothing can be counted over a set that is no sound one
        members = set(model.witnesses)
        status = loss_status(len(having & members), sum(w not in self._has for w in members), model.f, model.q_a)
        return status if status != "KNOWN_ADMITTED" or len(holding & members) >= model.q_a else "POSSIBLY_ADMITTED"

    def having(self, head: tuple[int, str], noted: bool = False) -> set[WitnessSpec]:
        return {w for w, heads in (self._noted if noted else self._has).items() if head in heads}

    def answers(self, model: WitnessModel) -> int:
        return sum(w in self.held for w in model.witnesses)

    def holding(self, position: int, side: _Side | None = None) -> set[WitnessSpec]:
        """The witnesses that hold the chain's entry at ``position``, with its notice where it has one (HR18)."""

        side = side or self.replica
        return self.having((position, side.chain.entries[position].digest), position in side.noticed)

    def shown(self, position: int) -> bool:
        """The chain's entry at ``position`` is *shown admitted*: on a chain read whole that holds it, it or a later one
        is known admitted, or this host's mark is at it or after it."""

        return any(self.admitted_on(side, position) for side in (self.replica, *self.beside) if side is self.replica
                   or position <= side.through and side.holds(position, self.chain.entries[position].digest))

    def admitted_on(self, side: _Side, position: int) -> bool:
        end = side.end(position)
        if self.mark is not None and position <= self.mark.position <= end \
                and side.holds(self.mark.position, self.mark.entry_digest):
            return True
        return any(self._count(side, p) == "KNOWN_ADMITTED" for p in range(end, position - 1, -1))

    def finished(self, position: int) -> bool:
        """Whether the chain's recovery record at ``position`` is not *unfinished* (plan §3.3): it is shown admitted, or
        an entry that is no recovery record follows it, which was only appended after it was admitted (A24 E6). It says
        what may follow a record and what a head left behind may stop, and loosens nothing else."""

        return any(not is_recovery(e) for e in self.entries[position + 1:]) or self.shown(position)

    @property
    def unfinished(self) -> Any:
        """The chain's last entry, where it is an unfinished recovery record: nothing is appended after it (HR21)."""

        return self.entries[-1] if self.kept is not self.entries[-1] else None

    @cached_property
    def kept(self) -> Any:
        """The chain's last entry beneath the unfinished recovery records at its end: a step back goes on from it, and
        drops those (HR25)."""

        return next(e for e in reversed(self.entries) if not is_recovery(e) or self.finished(e.position))

    @property
    def takes(self) -> str:
        """The kind of record that continues this chain over the heads it would abandon (§23.6, §23.8): a loss where any
        may have been admitted; else a resolution, or a redesignation where the chain's own set does not answer."""

        if any(n["status"] != "PROVED_NEVER_ADMITTED" for n in self.named):
            return "LEDGER_LOSS"
        own = in_force(self.chain)
        return "FORK_RESOLUTION" if self.answers(own) >= own.r else "WITNESS_SET_REDESIGNATION"

    # -- the heads in evidence -------------------------------------------------------------------------------------

    @cached_property
    def heads(self) -> dict[tuple[int, str], set[str]]:
        """Every head off the replica's chain that is in evidence, with the commits that name it: what is shown, and the
        entry beneath each change a witness holds, which it holds too (§23.6; HR23)."""

        beneath = [(n.at[0] - 1, n.prev) for n in self.notices if n.model is not None and self.off_chain(*n.at)]
        beneath += [(start - 1, side.chain.entries[start - 1].digest) for side in self.sides for start in side.changes
                    if self.having((start, side.chain.entries[start].digest))]
        return {**{at: set() for at in beneath if self.off_chain(*at)}, **self._shown()}

    def _shown(self) -> dict[tuple[int, str], set[str]]:
        """Every head off the replica's chain that a response, the mark or a chain read whole shows, or that a dropped
        record names, with the commits that name it."""

        out: dict[tuple[int, str], set[str]] = {}
        for side in self.beside:
            for e in side.entries:
                if self.off_chain(e.position, e.digest):
                    out.setdefault((e.position, e.digest), set()).add(e.commit)
        for cps in self.held.values():
            for c in cps:
                if self.off_chain(c.position, c.entry_digest):
                    out.setdefault((c.position, c.entry_digest), set()).add(c.entry_commit)
        for at in [(a["position"], a["digest"]) for _, a in _abandonments(self.dropped)] \
                + ([(self.mark.position, self.mark.entry_digest)] if self.mark is not None else []):
            if self.off_chain(*at):
                out.setdefault(at, set())
        return out

    def off_chain(self, position: int, digest: str) -> bool:
        return position >= len(self.entries) or self.entries[position].digest != digest

    def status(self, position: int, digest: str) -> str:
        """The admission status of a head off the replica's chain, or of an entry on it (HR13 *Statuses*). On the chain
        it lies on it is *known* admitted when it or a later entry is, and *proved never* only when all of them are; the
        mark at it or after it leaves it at least *possibly* admitted, and so does an entry from that chain's first
        faulty place on that may have been (HR29). With no such chain at hand, its own may have declared the very set
        that admitted it, so no count proves that it never was, except for a change whose notice is at hand and the entry
        beneath it (HR23)."""

        at = (position, digest)
        if at not in self._statuses:
            self._statuses[at] = self._status(position, digest)
        return self._statuses[at]

    def _status(self, position: int, digest: str) -> str:
        if self._kept is not None:
            return self._apart.status(position, digest)
        ranks = [1 if self._under_a_possible_head(position, digest) else 0]
        chains = [side for side in self._asked(position, digest) if side.holds(position, digest)]
        for side in chains:
            counted = [_STATUSES.index(self._count(side, p)) for p in range(position, side.last + 1)]
            own = side.end(position) + 1 - position
            ranks += [*counted[:own], *(min(rank, 1) for rank in counted[own:])]
            if self.mark is not None and self.mark.position >= position \
                    and side.holds(self.mark.position, self.mark.entry_digest):
                ranks.append(1)
        if not chains:
            ranks.append(_STATUSES.index(self._alone(position, digest)))
        if digest in self._followed:
            ranks.append(1)
        return _STATUSES[max(ranks)]

    def _asked(self, position: int, digest: str) -> tuple[_Side, ...]:
        """The chains at hand that may hold the entry: the replica's among them only for an entry of its own."""

        return self.sides if self.off_chain(position, digest) else (self.replica, *self.sides)

    def _alone(self, position: int, digest: str) -> str:
        """The status of a head whose chain is not at hand, from its own checkpoints and notices (HR23)."""

        at = (position, digest)
        change = self._change(at)
        if change is not None:
            alone = self._over(change.model, self.having(at), self.having(at, True))
            return "POSSIBLY_ADMITTED" if alone == "PROVED_NEVER_ADMITTED" and self._marked(at) else alone
        for change in (n for n in self.notices if n.model is not None and (n.at[0] - 1, n.prev) == at):
            old = self._left_by(change)
            if old:  # the change's old set is known, so it is the one this entry was written to
                having = self.having(at) | self.having(change.at)
                holding = self.having(at) | self.having(change.at, True)
                return max((self._over(m, having, holding) for m in old), key=_STATUSES.index)
        known = any(len(self.having(at) & set(m.witnesses)) >= m.q_a
                    for start, m in self.replica.found if m is not None and start <= position)
        return "KNOWN_ADMITTED" if known else "POSSIBLY_ADMITTED"

    def _change(self, at: tuple[int, str]) -> Noted | None:
        """The notice of the head ``at``, where it names a set."""

        return next((n for n in self.notices if n.at == at and n.model is not None), None)

    def _marked(self, at: tuple[int, str]) -> bool:
        return self.mark is not None and at == (self.mark.position, self.mark.entry_digest)

    def _left_by(self, change: Noted) -> list[WitnessModel]:
        """The set that ``change`` leaves, where a witness of it shows its notice and that can be told: only of a
        redesignation, and with a scope only of the set written before the new one (HR22's order)."""

        if change.record["kind"] != "WITNESS_SET_REDESIGNATION":
            return []
        showing = self.having(change.at, True)
        if change.scope is not None:
            sets = [m for m in change.scope.stages if m != change.model][-1:]
        else:
            sets = [m for m in self.models if m != change.model]
        return [m for m in sets if showing & set(m.witnesses)]

    @cached_property
    def _records(self) -> list[tuple[Any, Mapping[str, Any]]]:
        """Each head a recovery record of the chain already abandons, with the record's entry. A record counts only once
        shown admitted (HR11)."""

        return [(e, a) for e, a in _abandonments(self.entries) if self.shown(e.position)]

    @cached_property
    def _records_at_hand(self) -> list[tuple[Any, Mapping[str, Any]]]:
        """Those, and the same of every other chain at hand, where that chain shows the record admitted: what a record
        says of a head's admission holds whichever chain is continued (HR13 *Statuses*)."""

        return self._records + [(e, a) for side in self.sides for e, a in _abandonments(side.entries)
                                if self.admitted_on(side, e.position)]

    def beneath(self, position: int, digest: str, sides: Iterable[_Side] | None = None) -> list[Any] | None:
        """The entries up to the one at ``position`` on the chain at hand that holds it; None where none does. ``sides``
        are the chains looked in, by default all but the replica's."""

        return next((list(side.chain.entries[: position + 1]) for side in (self.sides if sides is None else sides)
                     if side.holds(position, digest)), None)

    @cached_property
    def _gone(self) -> set[Any]:
        """What those records abandon: the heads they name, which qualification no longer reads, and with each head of a
        record shown admitted the entries before it on its side (HR13). Such an entry stays in evidence while a response
        or the mark shows it, for qualification still reads it; while a resolution nobody judged names it (HR11); and
        before a head proved never admitted unless that is proved of it too."""

        if self._kept is not None:
            return self._apart._gone
        gone = {a.get("digest") for _, a in self._records}
        kept = {(c.position, c.entry_digest) for cps in self.held.values() for c in cps} | self._claimed
        if self.mark is not None:
            kept.add((self.mark.position, self.mark.entry_digest))
        for _, a in self._records:
            under = [(e.position, e.digest) for e in self.beneath(a["position"], a["digest"]) or ()] \
                + [(n.at[0] - 1, n.prev) for n in self.notices if n.at[1] == a["digest"] and n.model is not None]
            gone |= {at[1] for at in under if at not in kept and self.off_chain(*at)
                     and (a["status"] != "PROVED_NEVER_ADMITTED" or self.status(*at) == "PROVED_NEVER_ADMITTED")}
        return gone

    def _under_a_possible_head(self, position: int, digest: str) -> bool:
        """A head that may have been admitted lies over the entry, or may, so that nothing proves the entry never was
        (HR13 *Statuses*): one a record names with that status, on the chain at hand that holds both, or a later one
        whose own chain is not at hand. A head a record abandons does not lie over what follows that record. What a
        chain at hand shows over the entry is counted there. A change whose notice, or whose entry itself (§23.3), is at
        hand is counted over the set it names, so nothing over it is asked, and one proved never admitted says nothing of
        what lies under it (HR23)."""

        sides = self._asked(position, digest)
        change = self._change((position, digest)) is not None or any(
            position in side.changes and side.holds(position, digest) for side in sides)
        named = {a["digest"] for _, a in self._records}
        if any(p > position and d not in named and self.beneath(p, d) is None
               and (self._marked((p, d)) or not change and not (
                   self._change((p, d)) is not None and self.status(p, d) == "PROVED_NEVER_ADMITTED"))
               for p, d in self.heads):
            return True
        for record, a in self._records_at_hand:
            if a["status"] != "PROVED_NEVER_ADMITTED" and a["position"] >= position:
                under = self.beneath(a["position"], a["digest"], sides)
                if a["digest"] == digest or (digest in {e.digest for e in under} if under is not None else
                                             a["position"] > position and not change and not any(
                        s.holds(position, digest) and s.holds(record.position, record.digest) for s in sides)):
                    return True
        return False

    def abandoned(self, remnants: Mapping[str, Remnant]) -> set[str]:
        """The digests of those ``remnants`` of a damaged repository, by commit, that a record of the chain which is shown
        admitted abandons: a head it names and what lies beneath that one; beneath a head it names as proved never
        admitted, only what is proved so too (HR13, HR31). An entry lies beneath another where that one's ``prev`` says
        so."""

        out = set()
        for _, a in self._records:
            for at in [r for r in remnants.values() if r.digest == a["digest"]]:
                while at is not None:
                    if at.digest == a["digest"] or a["status"] != "PROVED_NEVER_ADMITTED" or type(at.position) is int \
                            and self.status(at.position, at.digest) == "PROVED_NEVER_ADMITTED":
                        out.add(at.digest)
                    under = remnants.get(at.parents[0]) if at.parents else None
                    at = under if under is not None and at.entry.get("prev") == under.digest else None
        return out

    def abandons(self, entry: Any) -> bool:
        """Whether a record of the chain that is shown admitted names ``entry``, which a chain at hand holds, or a head at
        hand that lies over it (§23.8)."""

        return any(entry.digest in {e.digest for e in self.beneath(a["position"], a["digest"]) or ()}
                   for _, a in self._records)

    def surfaced(self, record: Any, among: set[str]) -> list[Any]:
        """The chain's own entries of the digests ``among`` that the recovery entry ``record`` abandons, in chain order:
        each head it names, and what lies beneath one on the chain at hand that holds it; beneath a head it names as
        proved never admitted, only what is proved so too (§23.8; Phase H HR33)."""

        out = {}
        for a in abandoned_by(record):
            for e in self.beneath(a["position"], a["digest"], (self.replica, *self.sides)) or ():
                if e.digest in among and not self.off_chain(e.position, e.digest) and (
                        e.digest == a["digest"] or a["status"] != "PROVED_NEVER_ADMITTED"
                        or self.status(e.position, e.digest) == "PROVED_NEVER_ADMITTED"):
                    out[e.position] = e
        return [out[position] for position in sorted(out)]

    @cached_property
    def _claimed(self) -> set[tuple[int, str]]:
        """The heads a ``FORK_RESOLUTION`` of the chain names that is neither shown admitted nor noted as judged here.
        Its word for them is unproved, and any record admitted after it would settle it: so they stay in evidence also
        when nothing answers with them (*silence never loosens*; HR11, R27-B1)."""

        return {(a["position"], a["digest"]) for e in self.entries
                if (e.lifecycle or {}).get("kind") == "FORK_RESOLUTION" and not self.shown(e.position)
                and not self._judged(e)
                for a in e.lifecycle["fields"]["abandoned"] if self.off_chain(a["position"], a["digest"])}

    @cached_property
    def named(self) -> list[dict[str, Any]]:
        """The named set: every head that continuing from the replica's chain would abandon, with its status (HR13)."""

        if self._kept is not None:
            return self._apart.named
        return [{"position": p, "digest": d, "status": self.status(p, d)}
                for p, d in sorted(self._claimed.union(self.heads)) if d not in self._gone]

    @cached_property
    def left_behind(self) -> list[Any]:
        """The entries at hand that continuing from the chain would leave behind: the heads of the named set and the
        entries beneath them on their side, except those the chain has too and those a record of the chain already
        abandons."""

        return list({e.digest: e for n in self.named for e in self.beneath(n["position"], n["digest"]) or ()
                     if self.off_chain(e.position, e.digest) and e.digest not in self._gone}.values())

    def revoked(self, actor: str) -> list[str]:
        """Why ``actor`` approves no record that continues this chain: an entry it would leave behind revokes that key
        (HR29, *Keys*)."""

        return [f"{actor!r} may not approve this: the KEY_LIFECYCLE at {e.position} ({e.digest}), which it would leave "
                "behind, retires or replaces that key or calls it compromised (HR29)"
                for e in self.left_behind if _revocation(e, actor) is not None]

    def excused(self, actor: Any, choice: Choice | None = None, imported: bool = True) -> list[dict[str, Any]]:
        """The entries that retired or replaced the key of ``actor`` and do not stop it from approving a record that
        continues this chain, by place, then digest: where no human key may approve one by HR14 and :meth:`revoked`, a key
        in force at this chain's end may, if either HR34's case of a fault or its case without one holds for all of them.
        None where another key may, or where that rule lets this one approve nothing either. ``choice`` is the one that
        this look was made for, if any. Until its source is ``imported``, a chain that only the source has is not checked;
        the case without a fault then goes on without that check, and the look after the import must have it."""

        kept = trust_roots(self.entries).humans
        both = kept if choice is None else trust_roots(choice.approving).humans
        if not isinstance(actor, str) or actor not in kept or any(k in both and not self.revoked(k) for k in kept) \
                or any(_revocation(e, actor) == "COMPROMISED" for side in self._every for e in side.entries):
            return []
        entries = {(e.position, e.digest): e for e in (*self.left_behind, *(() if choice is None else choice.dropped))
                   if _revocation(e, actor) is not None}
        if not self._past_a_fault(actor, entries) and not self._never_in_force(entries, imported):
            return []
        return [{"position": position, "digest": digest} for position, digest in sorted(entries)]

    @cached_property
    def _every(self) -> list[_Side]:
        """Every chain at hand: the kept one, the sides, and what the recovery records of any of them had left behind."""

        found, read = [self.replica, *self.sides], set()
        for side in found:  # it grows while it is walked
            for commit in (e.parents[1] for e in side.entries if is_recovery(e) and len(e.parents) > 1):
                if commit not in read and (chain := self._read(commit)) is not None:
                    found.append(_Side(chain))
                read.add(commit)
        return found

    def _past_a_fault(self, actor: str, entries: Iterable[tuple[int, str]]) -> bool:
        """HR34, *The fault*: on every chain that has one of ``entries`` a check found the first faulty place at or before
        it, the key was in force until there, and no chain at hand has the very entry at that place whole. One whose check
        did not decide, or was not made yet, counts as whole."""

        def faulty(position: int, digest: str) -> list[_Side] | None:
            having = [side for side in self._every if side.holds(position, digest)]
            return having if all(side.checked and side.through < position for side in having) else None

        found = [faulty(*at) for at in entries]
        return None not in found and all(
            actor in trust_roots(side.entries[: side.through + 1]).humans
            and faulty(side.past[0].position, side.past[0].digest) for sides in found for side in sides)

    def _never_in_force(self, entries: Iterable[tuple[int, str]], imported: bool) -> bool:
        """HR34, *No fault*: each of ``entries`` is proved never admitted, and every chain that has it was checked and has
        no fault up to it."""

        return all(self.status(*at) == "PROVED_NEVER_ADMITTED" and all(
            side.through >= at[0] and (side.checked or side.checked is None and not imported)
            for side in self._every if side.holds(*at)) for at in entries)

    @cached_property
    def newer(self) -> int | None:
        """The first place at which this chain, or another at hand that no record of it abandons, has an entry of a newer
        schema version: only the SSDS that wrote it can judge that chain (HR28)."""

        found = [(side.chain.newer, side) for side in (self.replica, *self.sides) if side.chain.newer is not None]
        return min((p for p, side in found if side.chain.entries[p].digest not in self._gone), default=None)

    def settles(self, digest: str) -> bool:
        """Whether a finished record of the chain abandons the entry, or a head that lies over it (HR22)."""

        return digest in self._settled or digest in self._gone

    # -- what stops a record from being written (HR20) ---------------------------------------------------------------

    @cached_property
    def _settled(self) -> set[Any]:
        """The heads that a finished record of the chain names."""

        return {a.get("digest") for e, a in _abandonments(self.entries) if self.finished(e.position)}

    def heads_at(self, witnesses: Iterable[WitnessSpec]) -> list[tuple[int, str]]:
        """Every head off the chain that one of ``witnesses`` holds: each conflicts with its entries or lies beyond."""

        return sorted({at for w in witnesses for at in self._has.get(w, ()) if self.off_chain(*at)})

    def stopping(self, entry: Any, heads: Iterable[tuple[int, str]]) -> list[tuple[int, str]]:
        """Which of ``heads``, all off the chain, stop ``entry`` (HR20; A24 E6): any but one that a finished record of
        the chain abandons, and one that ``entry`` abandons itself, which must still be proved never admitted unless
        ``entry`` is a ``LEDGER_LOSS``."""

        own = {a["digest"] for _, a in _abandonments([entry])}
        loss = (entry.lifecycle or {}).get("kind") == "LEDGER_LOSS"
        return [(p, d) for p, d in heads if d not in self._settled
                and not (d in own and (loss or self.status(p, d) == "PROVED_NEVER_ADMITTED"))]

    @cached_property
    def notices(self) -> list[Noted]:
        """One notice that counts of each head that a witness holds with one, by position and digest."""

        out: dict[tuple[int, str], Noted] = {}
        for c in (c for cps in self.held.values() for c in cps if c.notice is not None):
            record = c.notice.record(c, self.keys) if (c.position, c.entry_digest) not in out else None
            prev = json.loads(c.notice.entry_json).get("prev") if record is not None else None
            if is_digest(prev):  # its chain was not verified: an entry that follows none is no change of one
                scope = Scope.decode(c.notice.scope) if c.notice.scope is not None else None
                out[c.position, c.entry_digest] = Noted(c, record, prev, scope)
        return [out[at] for at in sorted(out)]

    @cached_property
    def models(self) -> list[WitnessModel]:
        """Every set that the chain or another at hand declares, or that a notice in this look or a scope names, whether
        it is a sound one or not."""

        sides = (self.replica, *self.sides)
        records = [e for side in sides for e in side.entries if is_recovery(e)]
        found = [m for side in sides for _, m in side.found] + [named_set(e.lifecycle) for e in records] \
            + [m for e in records if (scope := scope_of(e)) is not None for m in scope.sets] \
            + [m for n in self.notices for m in (named_set(n.record), *n.sets)]
        return list(dict.fromkeys(m for m in found if m is not None))

    @cached_property
    def declared(self) -> list[WitnessSpec]:
        """Every witness of one of them: a new set shares none (HR19)."""

        return list(dict.fromkeys(w for model in self.models for w in model.witnesses))

    def returned(self, scope: Scope | None) -> bool:
        """Whether a set that ``scope`` states lost gives its read quorum after all (HR21)."""

        return scope is not None and any(self.answers(m) >= m.r for m in scope.lost)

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

    @property
    def unqualified(self) -> bool:
        """Whether the chain alone reads ``UNQUALIFIED``: a redesignation's continuity then rests on its report (F60)."""

        return qualify_segments(self.chain, self.reports, self.keys, self.mark).state == "UNQUALIFIED"

    @property
    def silent(self) -> list[WitnessSpec]:
        return [w for w in sorted(self.reports, key=_order) if w not in self.held]

    def fields(self, trees: TreeSource, replica: Any = None, **found: Any) -> tuple[dict[str, Any], bytes]:
        """A ``LEDGER_LOSS``'s fields and its report object. The report names each witness whole, and those that did
        not respond, and says what that leaves open (HR8). With ``replica``, the chain this one is chosen over (HR14),
        the report names both heads; that of a lost or damaged one is the last entry of it that was read, or null (HR31).
        ``found`` is what else it says, where there is something: the changes that were found (HR24), and the heads a
        redesignation leaves behind (HR22)."""

        last, mark = self.entries[-1], self.mark
        witnesses = sorted(self.reports, key=_order)
        own = last if replica is None else replica.last if isinstance(replica, Lost) else replica.entries[-1]
        report = canonical_json({
            "ledger_id": self.chain.ledger_id,
            "replica_head": None if own is None else {"position": own.position, "digest": own.digest},
            **({} if replica is None else {"chosen_head": {"position": last.position, "digest": last.digest}}),
            "high_water": {"position": mark.position, "entry_digest": mark.entry_digest} if mark is not None else None,
            "witnesses": [{"id": w.id, "kind": w.kind, "location": w.location,
                           "checkpoints": [c.to_json() for c in self.held[w]] if w in self.held else None}
                          for w in witnesses],
            "not_responding": sorted({w.id for w in self.silent}),
            "retirement": NO_RETIREMENT_SHOWN,
            **{name: value for name, value in found.items() if value},
        })
        return {"retained": {"position": last.position, "digest": last.digest}, "abandoned": self.named,
                "report": "sha256:" + hashlib.sha256(report).hexdigest(),
                "controls": controls(self.chain, trees)}, report


class Choice:
    """The rule that decides between a restore and a record when the operator names another chain of the ledger (Phase H
    HR13; readings F47, F50): ``reading`` is one look at that chain, ``S``, with the ``replica``'s chain ``L`` and the
    source's ``own`` chain read whole beside it. The heads continuing from ``S`` would abandon, its named set, decide:
    none is a restore, all proved never admitted a ``FORK_RESOLUTION``, and anything else a ``LEDGER_LOSS``. ``S`` has no
    fault and all begin with one genesis; the caller has seen to that. ``L`` and ``own`` may be halted, at a fault that
    any check finds, and are cut there (HR28). In a step ``back`` ``S`` is ``L`` without what lies from its fault on and
    the unfinished recovery records beneath, and any of the three records may be made (HR25). A ``Lost`` ``L`` has no
    entry, and the caller has seen to it that ``S`` lacks none that ``L`` still shows (HR31)."""

    def __init__(self, reading: Reading, replica: Any, own: Any = None, back: bool = False) -> None:
        self.reading, self.chosen, self.replica, self.back, self.own = reading, reading.chain, replica, back, own
        whole = replica.entries[: replica.readable_through + 1]
        pairs = zip(self.chosen.entries, whole, strict=False)
        self.shared = next((a.position for a, b in pairs if a.digest != b.digest),
                           min(len(self.chosen.entries), len(whole))) - 1
        #: an entry that ``L`` has only from its fault on, and ``S`` whole, is gained and is not dropped (HR28)
        self.gained = self.chosen.entries[self.shared + 1:]
        self.dropped = tuple(e for e in replica.entries[self.shared + 1:] if reading.off_chain(e.position, e.digest))
        #: what the source holds beyond ``S``, or beside it: named in the record that leaves it behind
        self.left_out = () if own is None else tuple(
            e for e in own.entries if e.position >= len(self.chosen.entries)
            or self.chosen.entries[e.position].digest != e.digest)

    @property
    def approving(self) -> tuple[Any, ...]:
        """``L`` as an approver's key is looked up in it (HR29, *Keys*): what it shares with ``S`` as ``S`` has it, and the
        rest to its end or its fault. Where ``L`` is lost it is ``S`` (HR31)."""

        if isinstance(self.replica, Lost):
            return self.chosen.entries
        common = sum(1 for a, b in zip(self.chosen.entries, self.replica.entries, strict=False) if a.digest == b.digest)
        return (*self.chosen.entries[:common], *self.replica.entries[common: self.replica.readable_through + 1])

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

        if self.back and not isinstance(self.replica, Lost):
            through, own = self.replica.readable_through, self.reading.beside[0]
            return [] if self.dropped and not self.gained and all(
                e.position > through or is_recovery(e) and not self.reading.admitted_on(own, e.position)
                for e in self.dropped) else [
                "a step back drops the unfinished recovery records at the replica's end, or beneath its first faulty entry, "
                "with that one and what follows it, and nothing else: --head names the entry before them (HR25, HR28)"]
        if not self.gained:
            return ["the source holds no entry this replica lacks"]
        problems = []
        gained, first = {e.digest for e in self.gained}, self.gained[0]
        # a source that goes on with a record shown admitted has recovered: what that one abandons, from this replica's
        # fault on, says nothing against it (HR29)
        recovered = {a["digest"] for a in abandoned_by(first)} if self.reading.shown(first.position) else set()
        for e in self.dropped:
            past, abandoned = e.position > self.replica.readable_through, abandoned_by(e)
            if not (abandoned or past and is_recovery(e)) or past and e.digest in recovered \
                    or self.reading.status(e.position, e.digest) == "PROVED_NEVER_ADMITTED":
                continue
            if past and not names_read(e):
                problems.append(f"the {e.lifecycle['kind']} at {e.position}, from the replica's first faulty place on, may "
                                "abandon the source: the heads it names cannot be read, and it is not proved never "
                                "admitted (§23.8; HR29)")
                continue
            sides = [self.reading.beneath(a["position"], a["digest"]) for a in abandoned]
            if gained & ({a["digest"] for a in abandoned} | {x.digest for side in sides for x in side or ()}):
                problems.append(f"the {e.lifecycle['kind']} at {e.position} abandons an entry of the source and is not "
                                "proved never admitted: abandoned entries are never merged (§23.8)")
            elif any(side is None and a["position"] > self.shared + 1 for a, side in zip(abandoned, sides, strict=True)):
                problems.append(f"the {e.lifecycle['kind']} at {e.position} abandons a head whose own chain is not at "
                                "hand: whether the source's entries lie before it cannot be told (§23.8)")
        commits: dict[tuple[int, str], set[str]] = {}
        for at, commit in [((c.position, c.entry_digest), c.entry_commit) for cps in self.reading.held.values()
                           for c in cps] + [((e.position, e.digest), e.commit)
                                          for e in self.replica.entries[: self.replica.readable_through + 1]]:
            commits.setdefault(at, set()).add(commit)
        problems += [f"the source holds entry {e.position} under another commit than the one this ledger knows"
                     for e in self.chosen.entries if e.commit not in commits.get((e.position, e.digest), {e.commit})]
        if self.route == "LEDGER_LOSS" and self.state == "QUALIFIED" \
                or self.route != "LEDGER_LOSS" and self.state == "QUALIFIED" and not self._observed:
            problems.append(f"the replica is QUALIFIED: no {self.route} is admitted over it"
                            + ("" if self.route == "LEDGER_LOSS" else ", and nothing observed lies on the source's side"))
        return problems

    def surfaced(self) -> tuple[tuple[Finding, Obligation], ...]:
        """§23.8's finding and obligation for each recovery record of ``L`` that is shown admitted there and abandons an
        entry only ``S`` has, by position (HR33). ``refused`` refuses each of them; one that a record of ``S`` shown
        admitted abandons in its turn says nothing here."""

        if not self.dropped:
            return ()
        side, gained, found = self.reading.beside[0], {e.digest for e in self.gained}, []
        for e in self.dropped:
            if is_recovery(e) and e.position <= side.through and self.reading.admitted_on(side, e.position) \
                    and not self.reading.abandons(e):
                if entries := self.reading.surfaced(e, gained):
                    found.append(abandoned_surfaced(e, entries))
        return tuple(found)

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
        if self.route == kind or self.back and self.route == "FORK_RESOLUTION" and kind == "WITNESS_SET_REDESIGNATION":
            return []
        return [f"continuing from the source takes a {self.route}, not a {kind}"]

    @cached_property
    def last_shown(self) -> int | None:
        """``S``'s last entry that is shown admitted: a record follows no other (§22.4)."""

        return next((e.position for e in reversed(self.chosen.entries) if self.reading.shown(e.position)), None)


def _abandonments(entries: Iterable[Any]) -> list[tuple[Any, Mapping[str, Any]]]:
    """Each head a recovery record among ``entries`` names, with the record's entry."""

    return [(e, a) for e in entries for a in abandoned_by(e)]


def abandoned_by(record: Any) -> tuple[Mapping[str, Any], ...]:
    """The heads that a recovery entry, or a notice of one, names, as far as they can be read."""

    return tuple(a for a in abandonments(record) if ABANDONED(a))


def names_read(entry: Any) -> bool:
    """Whether every head that a recovery ``entry`` leaves behind can be read. One from the first faulty place of its
    chain on may have any shape (HR29)."""

    record = entry.lifecycle
    refs, named = record.get("refs"), record.get("fields")
    if record["kind"] == "WITNESS_SET_REDESIGNATION":
        if refs == []:
            return True
        try:
            named = json.loads(entry.objects[refs[0]["digest"]])
        except (KeyError, TypeError, ValueError, RecursionError):
            return False
        named = {"abandoned": [], **named} if isinstance(named, dict) else None
    named = named.get("abandoned") if isinstance(named, dict) else None
    return isinstance(named, list) and all(map(ABANDONED, named))


def witnesses_named(chain: Any) -> list[WitnessSpec]:
    """Every witness of a set that an entry of ``chain`` puts in force, from its first faulty place on included."""

    return list(dict.fromkeys(w for _, model in _Side(chain).found if model is not None for w in model.witnesses))


def _revocation(entry: Any, key: str) -> str | None:
    """The action by which ``entry`` retires the ``key``, replaces it by another or calls it compromised (§25.2), if it
    does. It may lie past a halt, so a member it lacks, or has with another type, says nothing."""

    record = entry.lifecycle or {}
    fields = record.get("fields")
    named = fields.get("key") if record.get("kind") == "KEY_LIFECYCLE" and isinstance(fields, Mapping) else None
    if not isinstance(named, Mapping):
        return None
    action = fields.get("action")
    return action if action in ("RETIRE", "COMPROMISED") and named.get("id") == key \
        or action == "ROTATE" and named.get("retires") == key else None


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
        problems.append("every abandoned head is proved never admitted: a FORK_RESOLUTION with no boundary "
                        "(§23.6), or a WITNESS_SET_REDESIGNATION where the chain's own set does not answer (§23.8)")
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
    if canonical_json(raw) != canonical_json(model.to_json()):
        return None, ["the new witness model is not sound: it says something besides its class, its quorums and its "
                      "witnesses"]
    known = list(known)
    problems = []
    for i, w in enumerate(model.witnesses):
        others = [*known, *model.witnesses[:i]]
        if any(w.id == o.id or w.location == o.location for o in others):
            problems.append(f"witness {w.id!r} has the identifier or the location of another witness of this ledger: a "
                            "new set is entirely new (§23.8)")
        elif w.kind != "LOG":
            problems += [f"witness {w.id!r} at {w.location} {why}" for why in misplaced(w, others, home)]
    return model, problems


def overlap(one: Path, other: Path) -> bool:
    """Whether two resolved folders are one, or one lies in the other, by their paths or as the same directory under two
    names (Phase H H3R9)."""

    if one.is_relative_to(other) or other.is_relative_to(one):
        return True
    for inner, outer in ((one, other), (other, one)):
        for folder in (inner, *inner.parents):
            with contextlib.suppress(OSError):  # one that is gone may lie in a folder that is there
                if os.path.samefile(folder, outer):
                    return True
    return False


def misplaced(witness: WitnessSpec, others: Iterable[WitnessSpec], home: Path) -> list[str]:
    """Why a new ``FILE`` or ``GIT`` witness may not lie where it does (HR19; Phase H H3R9)."""

    path = Path(witness.location)
    try:
        if not path.is_absolute() or os.path.realpath(path) != witness.location or not path.is_dir():
            return ["is not named by the absolute, resolved path of an existing folder"]
        if path.is_relative_to(home.resolve()):
            return ["lies in the SSDS home"]
        repository = enclosing_repository(path if witness.kind == "FILE" else path.parent)
    except (OSError, ValueError) as why:
        return [f"cannot be examined: {why}"]
    if repository is not None:
        return [f"lies in the repository at {repository}"]
    for other in others:
        with contextlib.suppress(OSError, TypeError, ValueError):
            if other.kind != "LOG" and overlap(path, Path(os.path.realpath(other.location))):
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


def redesignation_problems(fields: Any, head: Any, expected: Mapping[str, Any], known: Iterable[WitnessSpec], home: Path,
                           silent: bool) -> list[str]:
    """Why a ``WITNESS_SET_REDESIGNATION``'s ``fields`` cannot be admitted after ``head`` (reading F60): exactly a
    sound new model and ``continues_from`` the intact head, with no evidence of a later head (any is a loss's, F62).
    Where the set in force is ``silent``, giving fewer than its read quorum, each later head may instead be proved never
    admitted (§23.8; Phase H HR22)."""

    if not isinstance(fields, Mapping) or set(fields) != {"witnesses", "continues_from"}:
        return ["a redesignation carries exactly its witnesses and continues_from"]
    problems = new_model(fields["witnesses"], expected["controls"]["witnesses"], known, home)[1]
    if fields["continues_from"] != head.digest:
        problems.append("continues_from is not the intact head it is appended after (§23.8)")
    if any(not silent or a["status"] != "PROVED_NEVER_ADMITTED" for a in expected["abandoned"]):
        problems.append("a later head is in evidence: a LEDGER_LOSS re-establishing the witness set carries it (F62)"
                        + (", for it is not proved never admitted" if silent else ""))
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


__all__ = ["Checked", "Choice", "Lost", "NO_RETIREMENT_SHOWN", "Reading", "abandoned_by", "controls", "controls_problems",
           "entries_shown", "in_force", "loss_problems", "misplaced", "names_read", "new_model", "overlap",
           "redesignation_problems", "report_ref", "resolution_problems", "witnesses_named"]
