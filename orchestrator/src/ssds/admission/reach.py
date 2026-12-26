"""Which witness sets a recovery record must be held by, which of them is in force, and what the record says of them
(Phase H HR22 and HR24; Manual §23.8 as amendments A23 and A24 have it).

:class:`Reach` reads one :class:`~.loss.Reading` and does no I/O: the engine asks the witnesses of every set in
``reached`` that it has not asked yet, and builds it again, until there is none. :class:`Wanted` is the one form a
recovery record may have over that look; preparation shows it to the human, and the gate compares the signed one with it.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path
from typing import Any

from ssds.core.api.v1 import canonical_json
from ssds.derivation import TreeSource, trust_roots
from ssds.ledger.qualification import (SCOPE_FORMAT, SCOPE_FORMAT_UNREADABLE, UNREADABLE, WitnessModel, is_recovery,
                                       named_set, scope_of, scope_refs)
from ssds.ledger.read import lifecycle_message, verify_sshsig

from .loss import (Reading, abandoned_by, in_force, loss_problems, names_read, redesignation_problems, report_ref,
                   resolution_problems)

#: What the human who signs a record states of the sets it calls lost (Manual §23.8; HR24).
LOST = ("I state that these witness sets are lost for good, and that no copy of the ledger continues after them except the "
        "chain this record goes on from and the changes listed here.")
#: What a redesignation that calls a set lost adds: its own set's silence is in its report, and is no statement.
LOST_AND_LEFT = LOST + " The same holds for copies that continue after the set this record leaves."

#: How a change that was found is judged (Manual §23.8's rules, in their order).
NOT_IN_EFFECT, PASSED_OVER, STATED_LOST, REMAINS, LAST = (
    "DID_NOT_TAKE_EFFECT", "PASSED_OVER", "ITS_SET_IS_STATED_LOST", "REMAINS", "LAST")
#: One at or after the first faulty place of its chain: its set must hold the record, and is never the one in force (HR29).
FAULTY = "FROM_A_FAULTY_ENTRY_ON"


@dataclass(frozen=True)
class Left:
    """A recovery record off the retained chain: from another chain at hand, or known from its notice alone."""

    position: int
    digest: str
    prev: str
    record: Mapping[str, Any]
    named: tuple[Mapping[str, Any], ...]  # the heads it abandons, as far as that can be read
    model: WitnessModel | None  # the set it names
    sets: tuple[WitnessModel, ...]  # those its scope names, in its order, and that one
    home: WitnessModel | None  # the set it is in force at, over which it is counted; none where that cannot be read
    change: bool  # whether it puts a set in force that its chain did not; of a notice alone, whether it may
    side: Any = None  # the chain at hand it lies on
    leaves: WitnessModel | None = None  # the set that chain has in force before it
    unread: bool = False  # its scope or its set, or a head it leaves behind, is not there or cannot be read
    past: bool = False  # it lies at the first faulty place of that chain or after it
    listed: tuple[tuple[int, str], ...] = ()  # the entries that its scope lists as unreadable

    @property
    def at(self) -> tuple[int, str]:
        return self.position, self.digest


class Reach:
    """HR22's following and judging, over ``reading`` of the chain that is retained. ``lost`` are the sets a human states
    lost, and ``stated`` the entries after which that human states that no copy continues (HR29); ``given`` are sets a
    record already names, which are looked at too (at its trial and after a crash)."""

    def __init__(self, reading: Reading, lost: Iterable[WitnessModel] = (), given: Iterable[WitnessModel] = (),
                 stated: Iterable[tuple[int, str]] = ()) -> None:
        self.reading, self.lost, self.stated = reading, tuple(lost), tuple(stated)
        self.own = in_force(reading.chain)
        self.reached: list[WitnessModel] = []
        self.found: list[Left] = []
        self._follow(given)

    # -- following ---------------------------------------------------------------------------------------------------

    @cached_property
    def _chain_sets(self) -> dict[WitnessModel, tuple[int, str]]:
        """Each set that an entry of the retained chain names in its scope or puts in force, in chain order, with the
        first such entry."""

        starts, out = dict(self.reading.replica.found), {}
        for e in self.reading.entries:
            scope = scope_of(e) if is_recovery(e) else None
            for model in (*(scope.sets if scope is not None else ()), starts.get(e.position)):
                if model is not None:
                    out.setdefault(model, (e.position, e.digest))
        return out

    @cached_property
    def _left(self) -> list[Left]:
        """Every recovery record off the retained chain that is at hand or whose notice was read, by position and digest."""

        reading, out, copies = self.reading, {}, {}
        for side in reading.sides:
            for e in side.entries:
                if is_recovery(e) and reading.off_chain(e.position, e.digest):
                    copies.setdefault((e.position, e.digest), []).append((side, e))
        for at, found in copies.items():  # read where it is whole, with the objects that any copy has
            side, e = min(found, key=lambda copy: copy[1].position > copy[0].through)
            e = replace(e, objects={digest: data for _, copy in found for digest, data in copy.objects.items()})
            before = {start: model for (_, model), (start, _) in zip(side.found, side.found[1:], strict=False)}
            scope, change, past = scope_of(e), e.position in side.changes, e.digest in reading.past
            model = dict(side.found)[e.position] if change else named_set(e.lifecycle)
            out[at] = Left(
                e.position, e.digest, e.entry["prev"], e.lifecycle, abandoned_by(e), model,
                _sets(scope, model if change else None), model, change and model is not None, side,
                before.get(e.position), change and model is None or scope is None and bool(scope_refs(e.lifecycle))
                or past and not (isinstance(e.lifecycle.get("refs"), list) and names_read(e)), past,
                scope.unreadable if scope is not None else ())
        for n in reading.notices:
            if n.at not in out and reading.off_chain(*n.at):
                # a new set is entirely new (HR19), so no entry off the chain can have put the chain's own set in force
                out[n.at] = Left(*n.at, n.prev, n.record, abandoned_by(n), n.model, _sets(n.scope, n.model),
                                 n.model or (n.scope.stages[-1] if n.scope is not None else None),
                                 n.model not in (None, self.own),
                                 unread=n.scope is None and bool(scope_refs(n.record))
                                 or n.model is None and n.record["kind"] != "FORK_RESOLUTION",
                                 listed=n.scope.unreadable if n.scope is not None else ())
        return [out[at] for at in sorted(out)]

    @cached_property
    def _dropped(self) -> set[str]:
        return {e.digest for e in self.reading.dropped
                if e.digest not in self.reading.past or not self.reading.settles(e.digest)}

    def _settled(self, left: Left) -> bool:
        """Whether a record of the retained chain, itself finished, abandons it. What a step back drops never is, unless
        it lies from a fault on and the chain has recovered from that."""

        return self.reading.settles(left.digest) and left.digest not in self._dropped

    def _follow(self, given: Iterable[WitnessModel]) -> None:
        reading = self.reading
        self.starts = [self.own]
        if reading.answers(self.own) < self.own.r:
            self.starts += [m for m in self._chain_sets if m != self.own]
        self.reached = list(dict.fromkeys([*self.starts, *given]))
        waiting = [left for left in self._left if (left.change or left.sets or left.unread) and not self._settled(left)]
        while True:
            asked = {w for m in self.reached for w in m.witnesses}
            new = [left for left in waiting if left.digest in self._dropped or reading.having(left.at, True) & asked
                   or left.side is not None and (not left.change or left.leaves in (None, *self.reached))]
            if not new:
                break
            self.found += new
            waiting = [left for left in waiting if left not in new]
            self.reached = list(dict.fromkeys([*self.reached, *(m for left in new for m in left.sets)]))
        self.found.sort(key=lambda left: left.at)

    # -- judging -----------------------------------------------------------------------------------------------------

    def _admitted(self, left: Left) -> bool:
        """Whether it is shown admitted: on its chain, or by the witnesses of its set that hold it with its notice. One
        from a fault on permits nothing (HR29)."""

        if left.past:
            return False
        if left.side is not None:
            return any(self.reading.admitted_on(side, left.position) for side in self.reading.sides
                       if left.position <= side.through and side.holds(*left.at))
        return left.home is not None \
            and len(self.reading.having(left.at, True) & set(left.home.witnesses)) >= left.home.q_a

    def _abandons(self, by: Left, digest: str) -> bool:
        """Whether ``by`` names the entry, or a head over it that may have been admitted (HR13)."""

        return any(a["digest"] == digest or a["status"] != "PROVED_NEVER_ADMITTED" and digest in {
            e.digest for e in self.reading.beneath(a["position"], a["digest"]) or ()} for a in by.named)

    @cached_property
    def _counting(self) -> list[Left]:
        """The records shown admitted that no other such record, itself counting, abandons."""

        shown = [left for left in self._left if not self._settled(left) and self._admitted(left)]

        def counts(left: Left, asked: frozenset[str] = frozenset()) -> bool:
            asked |= {left.digest}
            return not any(self._abandons(other, left.digest) and counts(other, asked) for other in shown
                           if other.digest not in asked)

        return [left for left in shown if counts(left)]

    @cached_property
    def judged(self) -> dict[str, str]:
        """How each change that was found is judged (§23.8), by its digest."""

        changes, out = [left for left in self.found if left.change], {}
        for left in changes:
            if self.reading.status(*left.at) == "PROVED_NEVER_ADMITTED":
                out[left.digest] = NOT_IN_EFFECT
            elif any(other.digest != left.digest and self._abandons(other, left.digest) for other in self._counting):
                out[left.digest] = PASSED_OVER
            else:
                out[left.digest] = STATED_LOST if left.model in self.lost else FAULTY if left.past else REMAINS
        remaining = [left for left in changes if out[left.digest] == REMAINS]
        for left in remaining:
            if not any(other.model != left.model and self.reading.having(other.at) & set(left.model.witnesses)
                       for other in remaining):
                out[left.digest] = LAST
        return out

    @cached_property
    def _last(self) -> list[WitnessModel | None]:
        """The sets that the last changes name: the retained chain's own where no change remains, and none where that one
        is stated lost."""

        if not {REMAINS, LAST} & set(self.judged.values()):
            return [None if self.own in self.lost else self.own]
        return list(dict.fromkeys(left.model for left in self.found if self.judged.get(left.digest) == LAST))

    @property
    def force(self) -> WitnessModel | None:
        """The set in force before the record. None where there is none, or it cannot be told (:meth:`problems`)."""

        return self._last[0] if len(self._last) == 1 else None

    @cached_property
    def bound(self) -> dict[WitnessModel, str]:
        """The sets that must hold the record, each with the entry that put it in force or led to it; those stated lost
        included. Any other set that was read gave evidence only (HR22)."""

        def named(at: tuple[int, str]) -> str:
            return f"{at[1]} at {at[0]}"

        out = {self.own: named(self._chain_sets[self.own])}
        for model in self.starts:
            if model != self.own and self.reading.answers(model) >= model.r:
                out[model] = named(self._chain_sets[model])
        declared = {model for _, model in self.reading.replica.found}
        for left in self.found:
            passed = self.judged.get(left.digest) == PASSED_OVER and left.digest not in self._dropped
            for model in left.sets:
                if not passed or model in declared:
                    out.setdefault(model, named(left.at))
        return out

    def set_named(self, digest: str) -> WitnessModel | None:
        """The set that the entry ``digest``, of a chain at hand or known from its notice, puts in force; or the set that
        was reached and has that digest itself, for a scope can name one whose own entry nothing shows any more (HR24)."""

        for side in (self.reading.replica, *self.reading.sides):
            for start, model in side.found:
                if side.chain.entries[start].digest == digest:
                    return model
        return next((left.model for left in self._left if left.digest == digest),
                    next((model for model in self.reached if _digest(model) == digest), None))

    @cached_property
    def unreadable(self) -> list[tuple[int, str]]:
        """The entries that may lead to another copy of the ledger and do not say where, by place and digest (HR29): a
        recovery record that was found and whose sets or heads cannot be read, or from a fault on what it was appended
        over; and those that the scope of such a record lists."""

        found = {left.at for left in self.found if left.unread}
        found |= {(e.position, e.digest) for e in self.reading.unread
                  if e.digest in self.reading.past and e.digest in self._dropped}
        return sorted(found | {at for left in self.found for at in left.listed if self.reading.off_chain(*at)})

    def beyond(self, named: Iterable[WitnessModel]) -> list[str]:
        """The sets that must hold a record and that it does not name, and the unreadable entries that it does not list:
        what was read since it was made shows them."""

        named = list(named)
        return [f"the set {_ids(model)}, which {why} put in force or led to, must hold it too and is not named by it"
                for model, why in self.bound.items() if model not in named] \
            + [f"entry {position} ({digest}) names what cannot be read, and it does not list that entry"
               for position, digest in self.unreadable if (position, digest) not in self.stated]

    def problems(self, kind: str) -> list[str]:
        """Why no record of ``kind`` can be judged over what was read."""

        reading, named = self.reading, _ids
        kinds = {left.at: left.record["kind"] for left in self.found}
        out = [f"the sets that the {kinds.get((p, d), 'record')} at {p} names are not there or cannot be read, or what it "
               "leaves behind cannot. The way on is a copy of the ledger that holds the later entries (--from); where no "
               f"copy of the ledger continues after that entry, state that (--lost {d})"
               for p, d in self.unreadable if (p, d) not in self.stated]
        out += [f"what the {e.lifecycle['kind']} at {e.position} was appended over cannot be read" for e in reading.unread
                if e.digest not in reading.past]
        out += [f"what entry {p} ({d}) names can be read: nothing is stated about it"
                for p, d in self.stated if (p, d) not in self.unreadable]
        if len(self._last) != 1:
            out.append("the changes of witness set that were found do not say which one set is in force: " + "; ".join(
                f"{left.digest} at {left.position} names {named(left.model)}" for left in self.found
                if self.judged.get(left.digest) in (REMAINS, LAST)) + f". {_WAYS_ON}")
        elif kind == "FORK_RESOLUTION" and self.force != self.own:
            out.append("a FORK_RESOLUTION changes no witness set, and the chain's own is not in force")
        elif kind == "WITNESS_SET_REDESIGNATION" and self.force not in (None, self.own):  # None: refused below
            out.append("a change of witness set that was found may have taken effect: " + ", ".join(
                f"{left.digest} at {left.position}" for left in self.found if self.judged.get(left.digest) == LAST)
                + ". Restore the copy that holds it, or prepare a LEDGER_LOSS where none is left")
        for model in self.lost:
            if model not in self.bound:
                out.append(f"the set {named(model)} need not hold the record: nothing is stated about it")
            elif model == self.own and kind == "WITNESS_SET_REDESIGNATION":
                out.append("a redesignation's report says already that its own set did not answer: nothing is stated "
                           "about it (HR24)")
            elif reading.answers(model) >= model.r:
                out.append(f"the set {named(model)} is stated lost and gives {reading.answers(model)} answers, which "
                           f"are the {model.r} it needs")
        for model, why in self.bound.items():
            excused = model in self.lost or model == self.own and kind == "WITNESS_SET_REDESIGNATION"
            if not excused and reading.answers(model) < model.r:
                out.append(f"the set {named(model)} ({_digest(model)}), which {why} put in force or led to, gives "
                           f"{reading.answers(model)} of the {model.r} answers it needs. {_WAYS_ON}; where "
                           f"it is lost for good, state that (--lost {_digest(model)})")
        return out

    # -- what the record says of it (HR24) ---------------------------------------------------------------------------

    def stages(self, new: WitnessModel | None) -> list[WitnessModel]:
        """The sets that must hold the record, in the one order they are written in (A24): the retained chain's in chain
        order, then the others by the first found entry that names each and by their order there; the one in force after
        all of these, and a ``new`` one last. Where none is in force the chain's own, stated lost, has its place."""

        held = [m for m in self.bound if m == self.own or m not in self.lost]
        order = list(dict.fromkeys([*self._chain_sets, *(m for left in self.found for m in left.sets)]))
        force = self.force or self.own
        return [m for m in order if m in held and m != force] + [force] + ([new] if new is not None else [])

    def scope(self, kind: str, new: WitnessModel | None) -> bytes | None:
        """The scope object, where those are not the sets the chain alone gives, or one is stated lost, or an entry is
        unreadable; else None."""

        stages, target = self.stages(new), new or self.force
        if not self.lost and not self.unreadable and stages == list(dict.fromkeys([self.own, target])):
            return None
        stated = [LOST_AND_LEFT if kind == "WITNESS_SET_REDESIGNATION" else LOST] if self.lost else []
        stated += [UNREADABLE] if self.unreadable else []
        return canonical_json({
            "format": SCOPE_FORMAT_UNREADABLE if self.unreadable else SCOPE_FORMAT, "stages": [m.to_json() for m in stages],
            "lost": [m.to_json() for m in self.bound if m in self.lost],
            "changes": [{"position": left.position, "digest": left.digest, "witnesses": left.model.to_json()}
                        for left in self.found if left.change],
            **({"unreadable": [{"position": p, "digest": d} for p, d in self.unreadable]} if self.unreadable else {}),
            "statement": " ".join(stated) or None})

    @cached_property
    def changes(self) -> list[dict[str, Any]]:
        """Every change that was found, as the report lists it: whose approval the chain that was read cannot verify is
        followed all the same, and the report says so (§23.3)."""

        reading, humans = self.reading, trust_roots(self.reading.entries).humans
        return [{"position": left.position, "digest": left.digest, "witnesses": left.model.to_json(),
                 "holders": sorted(w.id for w in reading.having(left.at)), "judged": self.judged[left.digest],
                 "approval_verified": _approved(reading.chain.ledger_id, left, humans)}
                for left in self.found if left.change]


#: What an operator can do where the sets do not say what to go on from (HR22).
_WAYS_ON = ("The way on is a copy of the ledger that holds the later entries (--from), or to wait until its witnesses "
            "answer")


def _ids(model: WitnessModel) -> str:
    return str([w.id for w in model.witnesses])


def _digest(model: WitnessModel) -> str:
    """The set's own digest: what names it where no entry that was read puts it in force."""

    return "sha256:" + hashlib.sha256(canonical_json(model.to_json())).hexdigest()


def _sets(scope: Any, model: WitnessModel | None) -> tuple[WitnessModel, ...]:
    return tuple(dict.fromkeys(m for m in (*(scope.sets if scope is not None else ()), model) if m is not None))


def _approved(ledger_id: str, left: Left, humans: Mapping[str, str]) -> bool:
    try:
        approval = left.record["provenance"]["approval"]
        return verify_sshsig(humans[approval["actor"]], lifecycle_message(ledger_id, left.position, left.prev, left.record),
                             approval["signature"])
    except (AttributeError, KeyError, TypeError, ValueError):
        return False


class Wanted:
    """What a recovery record of ``kind`` over one look must be, exactly: its ``fields``, its ``refs`` and the objects
    stored with it. ``witnesses`` is the set it names, as JSON; None is the set in force, for a loss. ``replica`` is the
    chain another side is chosen over, or a step back is made on (HR14, HR25)."""

    def __init__(self, kind: str, reach: Reach, trees: TreeSource, witnesses: Any = None, replica: Any = None) -> None:
        self.kind, self.reach, reading = kind, reach, reach.reading
        heads = reading.named if kind == "WITNESS_SET_REDESIGNATION" else ()
        self.evidence, self.report = reading.fields(trees, replica, changes=reach.changes, abandoned=heads)
        if reach.force not in (None, reach.own):
            self.evidence["controls"]["witnesses"] = reach.force.to_json()
        controls, named = self.evidence["controls"], _model(witnesses)
        self.new = named if named != reach.force else None  # the new set the record puts in force
        if kind == "LEDGER_LOSS":
            self.fields = {**self.evidence, "controls": {
                **controls, "witnesses": controls["witnesses"] if witnesses is None else witnesses}}
        elif kind == "FORK_RESOLUTION":
            self.fields = {"abandoned": self.evidence["abandoned"]}
        else:
            self.fields = {"witnesses": witnesses, "continues_from": reading.entries[-1].digest}
        #: whether another set than the chain's own is in force after it
        self.replaces = (self.new or reach.force or reach.own) != reach.own
        self.scope = reach.scope(kind, self.new)
        self.unqualified = kind == "WITNESS_SET_REDESIGNATION" and reading.unqualified
        self.objects = {self.evidence["report"]: self.report} if kind == "LEDGER_LOSS" or self.unqualified else {}
        self.refs = [report_ref(self.evidence["report"])] if self.unqualified else []
        if self.scope is not None:
            digest = "sha256:" + hashlib.sha256(self.scope).hexdigest()
            self.refs.append(report_ref(digest))
            self.objects[digest] = self.scope

    @property
    def sets(self) -> list[dict[str, Any]]:
        """The sets the human is shown: those that must hold the record, in the order they are written, each with the
        entry that put it in force, and then the others stated lost (HR26)."""

        reach, stages = self.reach, self.reach.stages(self.new)
        return [{"witnesses": model.to_json(), "entry": reach.bound.get(model), "stage": model in stages,
                 "answers": None if model == self.new else reach.reading.answers(model), "lost": model in reach.lost}
                for model in dict.fromkeys([*stages, *reach.lost])]

    def problems(self, record: Mapping[str, Any], home: Path) -> list[str]:
        """Why ``record`` is not it; none if it is, whatever new set it names being sound (HR19)."""

        reach, reading, fields = self.reach, self.reach.reading, record.get("fields")
        known = reading.declared
        if self.kind == "LEDGER_LOSS":
            out = loss_problems(fields, self.evidence, known, home)
            if not out and reach.force is None and self.new in (None, reach.own):
                out.append("the chain's own set is stated lost and none is in force: the loss names a new one (HR22)")
        elif self.kind == "FORK_RESOLUTION":
            out = resolution_problems(fields, self.evidence)
        else:
            out = redesignation_problems(fields, reading.entries[-1], self.evidence, known, home,
                                         reading.answers(reach.own) < reach.own.r)
        if record.get("refs") != self.refs:
            out.append("refs is not what the gate computes: under UNQUALIFIED a redesignation names the report its "
                       "continuity rests on (§23.8; F60), and a record that other sets must hold, or that states a set "
                       "lost, names its scope (HR24); otherwise there is none")
        return out


def _model(raw: Any) -> WitnessModel | None:
    try:
        return WitnessModel.from_json(raw)
    except (AttributeError, KeyError, TypeError, ValueError):
        return None


__all__ = ["FAULTY", "LAST", "LOST", "LOST_AND_LEFT", "NOT_IN_EFFECT", "PASSED_OVER", "REMAINS", "Reach", "STATED_LOST",
           "Wanted"]
