"""Phase H part H2b (plan §3.4, readings HR28 to HR30; Manual §5.7, §23.4, §23.6 and §23.8; C-RET case 4): recovery from
a chain with a faulty entry. The ledger goes on from before the first faulty place, or from another copy; what lies from
that place on is evidence, which may refuse and never permits. Finding S-28 too: a head that only the source has. Every
claim is tested at the real owner, on fixture ledgers in each deployment class; expected values are the Manual's and the
readings', by hand."""

from __future__ import annotations

import contextlib
import hashlib
import json
import random
from dataclasses import replace
from unittest import mock

from ssds.admission import engine
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid, RetirementRefused, Source
from ssds.admission.genesis import host_key
from ssds.admission.loss import in_force
from ssds.admission.reach import LOST
from ssds.content import ancestry
from ssds.core.api.v1 import canonical_json
from ssds.ledger.append import append_entry, import_commits, write_checkpoint, write_retirement
from ssds.ledger.qualification import (SCOPE_FORMAT, UNREADABLE, Checkpoint, FileWitness, Notice, Scope,
                                       checkpoint_body, checkpoint_message, lineage_witnesses, scope_of, scope_refs)
from ssds.ledger.read import ledger_ref, read_chain, with_id

from ._fixtures import entry, git, plant_mark, record, sshsig
from . import test_gate_lift_l7c as l7c
from . import test_phase_h_h1b as h1b
from . import test_phase_h_h1c as h1c
from . import test_phase_h_h7c as h7c
from .test_phase_h_h1b import NOWHERE, QUORUMS, SHAPE, SUCCESSOR, Killed, Ledger, each, killed_after
from .test_phase_h_h1c import LOSS, RESOLUTION
from .test_phase_h_h1d1 import Durable
from .test_phase_h_h1d2 import CHANGE
from .test_phase_h_h2a import SOUND
from .test_phase_h_h2k import Keys

REFUSED = (AdmissionHalted, EntryInvalid)
NEVER, POSSIBLY, KNOWN = "PROVED_NEVER_ADMITTED", "POSSIBLY_ADMITTED", "KNOWN_ADMITTED"


class Moves(Durable):
    """The same, with the move to another side as the first write (HR14)."""

    @contextlib.contextmanager
    def __call__(self):
        with mock.patch.object(engine, "append_on_side", self._watched(engine.append_on_side, lambda a: ("entry", ""))), \
                super().__call__():
            yield self


class Halts(Keys):
    """A ledger whose chain a reader halts at: the first faulty place is ``k``."""

    @contextlib.contextmanager
    def watched(self, *homes: Ledger, cut: int | None = None):
        with Moves(cut, after=lambda write: self.current(*homes))() as seen:
            yield seen

    def fault(self, led: Ledger, rec: dict | None = None, *ws: str):
        """The next entry, held with its notice by ``ws``: sound but for its ``obs``, so that what it names can be read."""

        appended = led.append(rec or led.register(), obs=5)
        chain = led.chain()
        self.assertIsNotNone(chain.halt)
        if rec is not None and rec["kind"] in (LOSS, CHANGE, RESOLUTION):
            appended = replace(appended, checkpoint=replace(appended.checkpoint, notice=Notice.of(chain.entries[-1])))
        if ws:
            led.hold(appended, *ws)
        return appended

    def grown(self, led: Ledger):
        """A home at a held entry 1, which is where every case here goes on from."""

        led.read()
        kept = self.grow(led)
        self.assertEqual(led.state(), "QUALIFIED")
        return kept

    def step(self, led: Ledger, kind: str, kept, *others: Ledger, **kw):
        """Stepped back to ``kept`` with a record of ``kind``; every other kind is refused. What is returned was signed."""

        last = led.chain().entries[-1]
        self.assertEqual(led.state(), "INTEGRITY_HALT")
        for other in {LOSS, RESOLUTION} - {kind}:
            with self.unmoved(led, "", REFUSED):
                self.prepared(led, other, head=kept.commit, **{k: v for k, v in kw.items() if k == "lost"})
        prepared = self.prepared(led, kind, head=kept.commit, **kw)
        with self.watched(led, *others):
            position = self.admitted(led, prepared)
        self.assertEqual((position, led.chain().entries[-1].parents), (kept.position + 1, (kept.commit, last.commit)))
        self.goes_on(led, *others)
        return prepared

    def named(self, prepared) -> dict[int, str]:
        return {a["position"]: a["status"] for a in prepared.showing["abandoned"]}

    def damaged(self, led: Ledger, position: int) -> None:
        """This copy of the entry at ``position`` has a file no entry has: the same digest, in another commit."""

        entries = led.chain().entries
        parent = entries[position - 1].commit
        for e in entries[position:]:
            tree = git(led.repository, "rev-parse", f"{e.commit}^{{tree}}")
            if e.position == position:
                blob = git(led.repository, "hash-object", "-w", "--stdin", data=b"x")
                listing = git(led.repository, "ls-tree", tree) + f"\n100644 blob {blob}\tnotes\n"
                tree = git(led.repository, "mktree", data=listing.encode())
            parent = git(led.repository, "commit-tree", tree, "-m", "x", "-p", parent)
        led.move(parent)
        self.assertEqual((led.chain().halt, [e.digest for e in led.chain().entries]), (position, [e.digest for e in entries]))


# -- HR28: the record, and what it names ---------------------------------------------------------------------------------


class Kinds(Halts):
    #: §23.6 by hand: ``h + m + f < q_a`` proves never, ``h >= q_a`` shows admitted; by class, holders and silent ones
    STATUSES = {"LOCAL_TRUST": {(0, 0): NEVER, (1, 0): KNOWN},
                "TEAM": {(0, 0): NEVER, (1, 0): NEVER, (2, 0): KNOWN, (0, 1): NEVER, (1, 1): POSSIBLY},
                "HARDENED": {(0, 0): NEVER, (1, 0): NEVER, (2, 0): POSSIBLY, (3, 0): KNOWN, (0, 1): NEVER,
                             (1, 1): POSSIBLY}}

    @each()
    def test_by_who_holds_the_entry(self, led: Ledger) -> None:
        for (held, silent), status in self.STATUSES[led.cls].items():
            with self.subTest(held=held, silent=silent):
                led = self.ledger(led.cls)
                kept, ws, stale = self.grown(led), self.all(led), self.second(led)
                self.fault(led, None, *ws[:held])
                led.silence(*ws[len(ws) - silent:])
                prepared = self.step(led, RESOLUTION if status == NEVER else LOSS, kept, stale)
                self.assertEqual(self.named(prepared), {2: status})

    @each()
    def test_only_the_mark_is_on_it(self, led: Ledger) -> None:
        kept = self.grown(led)
        faulty = self.fault(led)
        plant_mark(led.home.high_water(led.name), 2, faulty.digest)
        self.assertEqual(self.named(self.step(led, LOSS, kept)), {2: POSSIBLY})

    @each()
    def test_followed_by_more_entries(self, led: Ledger) -> None:
        """What nobody holds is named too. An entry is known admitted under a later one that is, by its own part."""

        cls = led.cls
        for silent in (0, 1) if cls != "LOCAL_TRUST" else (0,):
            with self.subTest(silent=silent):
                led = self.ledger(cls)
                kept, ws, stale = self.grown(led), self.all(led), self.second(led)
                self.fault(led)
                for holders in (ws[: SHAPE[cls][1] - silent], []):
                    later = led.append()
                    if holders:
                        led.hold(later, *holders)
                led.silence(*ws[len(ws) - silent:])
                status = POSSIBLY if silent else KNOWN
                prepared = self.step(led, LOSS, kept, stale)
                self.assertEqual(self.named(prepared), {2: status, 3: status, 4: NEVER})
                self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]},
                                 {e.digest for e in read_chain(led.repository, led.name, later.commit).entries[2:]})

    @each()
    def test_nothing_before_the_fault_is_known_by_it(self, led: Ledger) -> None:
        """Who holds the faulty entry says of the one before it that it may have been admitted, and no more."""

        led.read()
        self.grow(led)
        source = self.clone(led)
        led.rewind()
        led.append()
        self.fault(led, None, *self.all(led))
        led.forget_mark()
        prepared = self.prepared(led, LOSS, source)
        self.assertEqual(self.named(prepared), {1: POSSIBLY, 2: KNOWN})
        self.admitted(led, prepared)
        self.goes_on(led)

    @each()
    def test_a_kind_that_is_no_text(self, led: Ledger) -> None:
        """It may have been a change of the witnesses, so nothing proves that it was never admitted; nor what follows."""

        cls = led.cls
        for kind in (5, None, ["x"]):
            with self.subTest(kind=kind):
                led = self.ledger(cls)
                kept = self.grown(led)
                self.fault(led, with_id({**led.register(), "kind": kind}))
                led.append()
                prepared = self.step(led, LOSS, kept)
                self.assertEqual((self.named(prepared), prepared.showing["unreadable"]), ({2: POSSIBLY, 3: POSSIBLY}, []))

    @each()
    def test_two_faults(self, led: Ledger) -> None:
        kept = self.grown(led)
        self.fault(led)
        led.append()
        self.fault(led)
        prepared = self.step(led, RESOLUTION, kept)
        self.assertEqual(self.named(prepared), dict.fromkeys((2, 3, 4), NEVER))
        self.assertEqual([f["position"] for f in prepared.showing["faults"]], [2])

    @each()
    def test_an_earlier_entry_is_not_kept(self, led: Ledger) -> None:
        self.grown(led)
        genesis, faulty = led.chain().entries[0], self.fault(led)
        for head in (genesis.commit, faulty.commit):
            with self.unmoved(led, "a step back drops|is halted from entry 2 on"):
                self.prepared(led, LOSS, head=head)

    @each()
    def test_what_is_there_since_it_was_shown(self, led: Ledger) -> None:
        """A record is admitted over the chain that its human was shown, and over no other."""

        cls = led.cls
        for what in ("an entry", "a faulty one", "a holder", "a change that says nothing"):
            with self.subTest(what):
                led = self.ledger(cls)
                kept, faulty = self.grown(led), self.fault(led)
                prepared = self.prepared(led, RESOLUTION, head=kept.commit)
                if what == "an entry":
                    led.append()
                elif what == "a faulty one":
                    self.fault(led)
                elif what == "a holder":
                    led.hold(faulty)
                else:
                    rec = led.changing(led.witnesses(cls, "b"))
                    self.fault(led, with_id({**rec, "fields": {**rec["fields"], "witnesses": {}}}))
                with self.unmoved(led, "", REFUSED):
                    self.admitted(led, prepared)

    @each()
    def test_without_a_side_it_names_the_command(self, led: Ledger) -> None:
        kept = self.grown(led)
        self.fault(led, None, *self.all(led))
        with self.unmoved(led, "INTEGRITY_HALT"):
            led.ordinary()
        with self.unmoved(led) as halted:
            self.prepared(led, RESOLUTION)
        self.assertIn(f"ssds admission recover {LOSS} --ledger {led.name} --head {kept.commit}", str(halted.exception))
        self.assertRegex(str(halted.exception), "is halted from entry 2 on")

    @each()
    def test_a_halt_at_genesis(self, led: Ledger) -> None:
        """Nothing is kept there, so every record is refused; a source with that genesis whole restores."""

        self.grown(led)
        source, tip = self.clone(led), led.ref
        genesis = led.chain().entries[0]
        tree = git(led.repository, "rev-parse", f"{genesis.commit}^{{tree}}")
        blob = git(led.repository, "hash-object", "-w", "--stdin", data=b"x")
        listing = git(led.repository, "ls-tree", tree) + f"\n100644 blob {blob}\tnotes\n"
        led.move(git(led.repository, "commit-tree", git(led.repository, "mktree", data=listing.encode()), "-m", "x"))
        self.assertEqual((led.chain().halt, led.chain().entries[0].digest), (0, genesis.digest))
        for kind in (LOSS, RESOLUTION):
            for where in ({}, {"head": led.ref}, {"source": source}):
                with self.subTest(kind, where=list(where)), self.unmoved(led, "", REFUSED):
                    self.prepared(led, kind, **where)
        led.admission().restore(Source(source))
        self.assertEqual((led.ref, led.state()), (tip, "QUALIFIED"))
        self.works(led)

    @each()
    def test_an_entry_of_the_next_schema_before_its_activation(self, led: Ledger) -> None:
        """No newer SSDS wrote it: it is as faulty as any other."""

        kept = self.grown(led)
        appended = self.unread(led, "2")
        led.hold(appended)
        self.assertEqual((led.chain().newer, led.chain().unreadable), (None, 2))
        with self.unmoved(led, "is halted from entry 2 on"):
            self.prepared(led, LOSS)
        prepared = self.prepared(led, LOSS, head=kept.commit)
        self.assertEqual(self.admitted(led, prepared), 2)
        self.goes_on(led)

    def unread(self, led: Ledger, schema):
        last = led.chain().entries[-1]
        body = {**entry(led.name, last.position + 1, last.digest, led.key, kind="ABSORPTION", obs=self.baseline,
                        absorption={"fence": None}), "schema": schema}
        return append_entry(led.repository, body, led.key, last.commit)

    @each()
    def test_a_newer_version_anywhere(self, led: Ledger) -> None:
        """After the fault, in the source, and on a third chain that a witness names: no recovery and no restore."""

        cls = led.cls
        for where in ("replica", "source", "source's own head", "third"):
            with self.subTest(where):
                led = self.ledger(cls)
                kept = self.grown(led)
                source, head = None, kept.commit
                if where.startswith("source"):
                    after = led.append()
                    led.hold(after)
                    self.unread(led, 99)
                    source, head = self.clone(led), after.commit if "own" in where else None
                    led.rewind(2)
                elif where == "third":
                    newer = self.unread(led, 99)
                    led.hold(newer, "a0")
                    led.rewind()
                self.fault(led)
                if where == "replica":
                    self.unread(led, 99)
                for kind in (LOSS, RESOLUTION):
                    with self.unmoved(led, "does not read the schema version of entry"):
                        self.prepared(led, kind, source, head)
                if source is not None:
                    with self.unmoved(led, "does not read the schema version of entry"):
                        led.admission().restore(Source(source, head))


class Beneath(Halts):
    """An unfinished recovery record directly beneath the fault: the fault does not finish it."""

    def lossy(self, led: Ledger, new: str | None = None):
        """A loss at 2 over a head that this home lost, as a crash before its first checkpoint leaves it."""

        kept = self.grown(led)
        self.x = led.stray()
        led.forget_mark()
        return kept, led.append(led.loss(**({"witnesses": led.witnesses(led.cls, new)} if new else {})))

    @each()
    def test_a_loss(self, led: Ledger) -> None:
        """Held by nobody, or by one witness where that is no quorum; or beneath a faulty entry that all of them hold."""

        cls = led.cls
        for held in ("nobody", "one", "the faulty entry") if cls != "LOCAL_TRUST" else ("nobody", "the faulty entry"):
            with self.subTest(held=held):
                led = self.ledger(cls)
                kept, loss = self.lossy(led)
                if held == "one":
                    led.hold(loss, "a0")
                faulty = self.fault(led, None, *(self.all(led) if held == "the faulty entry" else ()))
                self.start(led)
                self.assertEqual(led.state(), "INTEGRITY_HALT")
                with self.unmoved(led, f"[Ss]tep back.*--head {kept.commit}"):
                    self.prepared(led, LOSS, head=loss.commit)
                with self.unmoved(led) as halted:
                    self.prepared(led, LOSS)
                self.assertIn(f"--head {kept.commit}", str(halted.exception))
                prepared = self.step(led, LOSS, kept)
                self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]},
                                 {self.x.digest, loss.digest, faulty.digest})

    @each(*QUORUMS)
    def test_an_admitted_one_that_is_damaged_in_another_copy(self, led: Ledger) -> None:
        """That copy's fault says nothing of the record here: it stays."""

        kept, loss = self.lossy(led)
        led.hold(loss)
        there = self.second(led)
        self.damaged(there, 2)
        there.hold(there.append(), "a0")
        self.at_hand(led, there)
        led.forget_mark()
        self.fault(led)
        with self.unmoved(led, "a step back drops"):
            self.prepared(led, LOSS, head=kept.commit)
        self.assertEqual(self.prepared(led, RESOLUTION, head=loss.commit).showing["follows"]["digest"], loss.digest)

    @each()
    def test_with_an_ordinary_entry_between(self, led: Ledger) -> None:
        """Another entry finishes the record, so it stays. Nobody holds either, so what it abandoned is named again."""

        self.lossy(led)
        between = led.append()
        faulty = self.fault(led)
        with self.unmoved(led, "a step back drops"):
            self.prepared(led, LOSS, head=led.chain().entries[1].commit)
        prepared = self.step(led, LOSS, between)
        self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]}, {self.x.digest, faulty.digest})

    @each()
    def test_an_entry_nobody_holds_while_its_set_is_silent(self, led: Ledger) -> None:
        """It stays, provisional; only a new set can hold the record."""

        led.read()
        kept = led.append()
        self.fault(led)
        led.silence(*self.all(led))
        new, genesis = led.witnesses(led.cls, "b"), led.chain().entries[0]
        for kind in (LOSS, RESOLUTION, CHANGE):  # a set that is silent proves of no entry that it was never admitted
            with self.unmoved(led, "", REFUSED):
                self.prepared(led, kind, head=kept.commit, **({"witnesses": new} if kind == CHANGE else {}))
        prepared = self.prepared(led, LOSS, head=kept.commit, witnesses=new, lost=[genesis.digest])
        self.assertEqual(self.admitted(led, prepared), 2)
        self.goes_on(led)


# -- every crash point ---------------------------------------------------------------------------------------------------


class Killing(Halts):
    def case(self, cls: str, shape: str):
        led = self.ledger(cls)
        kept, stale = self.grown(led), self.second(led)
        kw = {}
        if shape == "held":
            self.fault(led, None, *self.all(led))
            led.append()
        elif shape == "change":
            self.fault(led, led.changing(led.witnesses(cls, "b")))
        elif shape == "unread":
            bad = self.fault(led, self.without_a_set(led))
            kw = {"lost": [bad.digest]}
        return led, kept, stale, self.second(led), self.prepared(led, LOSS if shape != "change" else RESOLUTION,
                                                                 head=kept.commit, **kw)

    def without_a_set(self, led: Ledger, model=None) -> dict:
        rec = led.changing(led.witnesses(led.cls, "b"))
        return with_id({**rec, "fields": {**rec["fields"], "witnesses": {} if model is None else model}})

    @each()
    def test_before_every_durable_write(self, led: Ledger) -> None:
        """Killed there: the home, its other copy and an older one never read two versions, nor the chain that is left.
        Then, with every witness answering, a start completes the record, or nothing had changed."""

        for shape in ("held", "change", "unread"):
            cut, more = 0, True
            while more:
                led_, kept, stale, copy, prepared = self.case(led.cls, shape)
                before, left = led_.ref, {a["digest"] for a in prepared.showing["abandoned"]}
                with self.subTest(shape, cut=cut), self.watched(led_, stale, copy, cut=cut) as seen:
                    try:
                        self.admitted(led_, prepared)
                    except Killed:
                        pass
                    more = seen.fired > 0
                if not more:
                    break
                with self.subTest(shape, cut=cut, after=True):
                    self.assertFalse({d for _, d in self.current(led_, stale, copy)} & left)
                    self.start(led_)
                    found = self.current(led_, stale, copy)
                    self.assertFalse({d for _, d in found} & left)
                    if led_.ref == before:
                        self.assertEqual((cut, led_.state()), (0, "INTEGRITY_HALT"))
                        self.step(led_, prepared.record["kind"], kept, stale,
                                  lost=[u[1] for u in prepared.showing["unreadable"]])
                    else:
                        self.assertEqual((led_.state(), led_.read().head), ("QUALIFIED", 2))
                        if shape == "change":
                            self.assertEqual(len(self.holds(led_, "b")), SHAPE[led.cls][0], "no stage is left out")
                        self.goes_on(led_, stale, copy)
                cut += 1
            self.assertGreater(cut, 2)

    @each()
    def test_the_other_copies_start(self, led: Ledger) -> None:
        """An older copy and the halted one, each started once the first has recovered: neither becomes current."""

        led_, kept, stale, copy, prepared = self.case(led.cls, "held")
        self.admitted(led_, prepared)
        for home in (stale, copy):
            self.start(home)
        self.goes_on(led_, stale, copy)


# -- another copy --------------------------------------------------------------------------------------------------------


class Copies(Halts):
    @each()
    def test_a_second_copy_restores_and_one_with_more_takes_a_loss(self, led: Ledger) -> None:
        cls = led.cls
        for more in (False, True):
            with self.subTest(more=more):
                led = self.ledger(cls)
                kept = self.grown(led)
                self.fault(led, None, *self.all(led))
                copy = self.second(led)
                later = copy.append() if more else None
                self.step(led, LOSS, kept)
                source = self.clone(led)
                if not more:
                    with self.unmoved(copy, "restore"):
                        self.prepared(copy, LOSS, source)
                    copy.admission().restore(Source(source))
                    self.assertEqual(copy.ref, led.ref)
                    self.works(copy)
                    continue
                with self.unmoved(copy, "nothing is restored"):
                    copy.admission().restore(Source(source))
                kind = RESOLUTION
                prepared = self.prepared(copy, kind, source)
                self.assertEqual([a["digest"] for a in prepared.showing["abandoned"]], [later.digest])
                self.admitted(copy, prepared)
                self.goes_on(copy, led)

    @each()
    def test_the_same_entry_damaged_in_one_copy(self, led: Ledger) -> None:
        """The copy is at fault, not the entry: nothing is left behind, so the route is a restore."""

        self.grown(led)
        self.grow(led)
        self.grow(led)
        led.read()
        source, tip = self.clone(led), led.ref
        self.damaged(led, 2)
        for kind in (LOSS, RESOLUTION):
            with self.unmoved(led, "restore"):
                self.prepared(led, kind, source)
        led.admission().restore(Source(source))
        self.assertEqual((led.ref, led.state()), (tip, "QUALIFIED"))
        self.works(led)

    @each()
    def test_a_source_with_a_fault(self, led: Ledger) -> None:
        """Refused without ``--head``, with the command; with it, what follows is named, and a retirement refuses."""

        cls = led.cls
        for retired in (False, True):
            with self.subTest(retired=retired):
                led = self.ledger(cls)
                led.read()
                y = self.grow(led)
                faulty = self.fault(led)
                later = led.append(led.retirement()) if retired else led.append()
                source = self.clone(led)
                led.rewind(3)
                x = led.append()
                led.forget_mark()
                if retired:
                    for head in (None, y.commit):
                        with self.unmoved(led, "", RetirementRefused):
                            self.prepared(led, RESOLUTION, source, head)
                    continue
                with self.unmoved(led) as halted:
                    self.prepared(led, RESOLUTION, source)
                self.assertRegex(str(halted.exception), f"is halted from entry 2 on.*--head {y.commit}")
                for head in (faulty.commit, later.commit):
                    with self.unmoved(led, "is halted from entry 2 on"):
                        self.prepared(led, RESOLUTION, source, head)
                prepared = self.prepared(led, RESOLUTION, source, y.commit)
                self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]},
                                 {x.digest, faulty.digest, later.digest})
                self.admitted(led, prepared)
                self.goes_on(led)

    @each()
    def test_a_source_that_the_faulty_record_abandons(self, led: Ledger) -> None:
        """A loss over the source's side is the faulty entry. Unless it is proved never admitted the source is refused,
        and so where the heads it names cannot be read; the step back stays open."""

        cls = led.cls
        for held, readable in ((False, True), (True, True), (True, False)):
            with self.subTest(held=held, readable=readable):
                led = self.ledger(cls)
                led.read()
                y = self.grow(led)
                source = self.clone(led)
                led.rewind()
                led.forget_mark()
                rec = led.loss()
                if not readable:
                    rec = with_id({**rec, "fields": {**rec["fields"], "abandoned": "x"}})
                loss = self.fault(led, rec, *(self.all(led) if held else ()))
                genesis = led.chain().entries[0]
                if not held:
                    prepared = self.prepared(led, RESOLUTION, source)
                    self.admitted(led, prepared)
                    self.goes_on(led)
                    continue
                with self.unmoved(led, "the source is refused"):
                    self.prepared(led, LOSS, source)
                prepared = self.prepared(led, LOSS, head=genesis.commit, lost=[] if readable else [loss.digest])
                self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]}, {y.digest, loss.digest})
                self.admitted(led, prepared)
                self.goes_on(led)


    @each()
    def test_a_source_that_has_recovered_from_a_loss_it_cannot_read(self, led: Ledger) -> None:
        """The loss may abandon any side, the source's too. The source's own record abandons it: once that is admitted
        this is a copy that has recovered, and before that it is not."""

        led.read()
        genesis = led.chain().entries[0]
        led.stray()
        led.forget_mark()
        rec = led.loss()
        bad = self.fault(led, with_id({**rec, "fields": {**rec["fields"], "abandoned": "x"}}), *self.all(led))
        copy, more = self.second(led), self.second(led)
        later = more.append()
        prepared = self.prepared(led, LOSS, head=genesis.commit, lost=[bad.digest])
        with Moves(1)(), self.assertRaises(Killed):
            self.admitted(led, prepared)
        with self.unmoved(copy, "the heads it names cannot be read"):
            copy.admission().restore(Source(self.clone(led, "unfinished")))
        self.start(led)
        source = self.clone(led)
        copy.admission().restore(Source(source))
        self.assertEqual((copy.ref, copy.state()), (led.ref, "QUALIFIED"))
        prepared = self.prepared(more, RESOLUTION, source)
        self.assertEqual([a["digest"] for a in prepared.showing["abandoned"]], [later.digest])
        self.admitted(more, prepared)
        self.goes_on(more, led, copy)

    @each()
    def test_what_is_held_from_the_fault_on_admits_no_entry_of_the_source(self, led: Ledger) -> None:
        """The source ends at an entry nobody holds. This copy of it is damaged and has one more, which all hold; or the
        source's own next entry is a faulty change, which all hold with its notice. No record follows that entry."""

        cls = led.cls
        for what, kind in (("damaged here", LOSS), ("a faulty change after it", RESOLUTION)):
            with self.subTest(what):
                led = self.ledger(cls)
                led.read()
                last = led.append()
                if what == "damaged here":
                    source = self.clone(led)
                    later = led.append()
                    self.damaged(led, 1)
                else:
                    later = self.fault(led, led.changing(led.witnesses(cls, "b")))
                    source = self.clone(led)
                    led.rewind(2)
                    led.append()
                led.hold(later)
                led.forget_mark()
                with self.unmoved(led, "the source's last entry, 1, is not shown admitted"):
                    self.prepared(led, kind, source, last.commit)


# -- HR29: what lies from the fault on -------------------------------------------------------------------------------------


class Evidence(Halts):
    def changes(self, led: Ledger, kind: str, prefix: str = "b") -> dict:
        model = led.witnesses(led.cls, prefix)
        if kind == CHANGE:
            return led.changing(model)
        rec = record(LOSS, target=None, actor=self.human(), fields=led.admission().prepare_loss())
        return with_id({**rec, "fields": {**rec["fields"], "controls": {**rec["fields"]["controls"], "witnesses": model}}})

    def broken(self, rec: dict, value) -> dict:
        fields = rec["fields"]
        fields = {**fields, "witnesses": value} if rec["kind"] == CHANGE else {
            **fields, "controls": {**fields["controls"], "witnesses": value}}
        return with_id({**rec, "fields": fields})

    @each()
    def test_a_change_whose_set_can_be_read(self, led: Ledger) -> None:
        """At the fault, or after it: its set must hold the record or be stated lost, and is never the one in force."""

        cls = led.cls
        for kind in (CHANGE, LOSS):
            for after in (False, True):
                with self.subTest(kind, after=after):
                    led = self.ledger(cls)
                    kept, stale = self.grown(led), self.second(led)
                    rec = self.changes(led, kind)
                    if after:
                        self.fault(led)
                    change = self.fault(led, rec)
                    led.silence(*self.ids(led, "b"))  # it is counted over them, so nothing proves "never" now
                    with self.unmoved(led, "the set .*b0"):
                        self.prepared(led, LOSS, head=kept.commit)
                    stated = self.prepared(led, LOSS, head=kept.commit, lost=[change.digest])
                    self.assertEqual((self.stages(stated), Scope.decode(stated.scope).unreadable), ("a", ()))
                    led.answer(*self.ids(led, "b"))
                    prepared = self.step(led, RESOLUTION, kept, stale)
                    self.assertEqual(self.stages(prepared), "ba")
                    self.assertEqual(self.judged(prepared), {"b": "DID_NOT_TAKE_EFFECT"})
                    self.assertEqual(self.holds_at(led, 2, "b"), self.ids(led, "b"))
                    self.assertEqual({w.id[0] for w in lineage_witnesses(led.chain())}, {"a"})

    @each()
    def test_a_change_that_its_set_holds(self, led: Ledger) -> None:
        """It was admitted, and still is not in force: nothing from the fault on permits."""

        for kind in (CHANGE, LOSS):
            with self.subTest(kind):
                led = self.ledger(led.cls)
                kept, stale = self.grown(led), self.second(led)
                self.fault(led, self.changes(led, kind), *self.ids(led, "a"), *self.ids(led, "b"))
                led.append()
                prepared = self.step(led, LOSS, kept, stale)
                self.assertEqual(self.named(prepared), {2: KNOWN, 3: NEVER})
                self.assertEqual((self.judged(prepared), self.stages(prepared)), ({"b": "FROM_A_FAULTY_ENTRY_ON"}, "ba"))
                self.assertEqual({w.id[0] for w in lineage_witnesses(led.chain())}, {"a"})

    def holds_at(self, led: Ledger, position: int, prefix: str) -> list[str]:
        return [w for w in led.holders(position) if w.startswith(prefix)]

    @each()
    def test_its_set_is_asked_for_a_retirement(self, led: Ledger) -> None:
        kept = self.grown(led)
        self.fault(led, self.changes(led, CHANGE))
        write_retirement(led.at("b0"), self.signed(led))
        with self.unmoved(led, "", RetirementRefused):
            self.prepared(led, LOSS, head=kept.commit)

    def unsound(self, led: Ledger) -> dict[str, dict]:
        model = led.witnesses(led.cls, "b")
        out = {"no set": {}, "a member of another type": {**model, "witnesses": "x"}}
        if led.cls != "LOCAL_TRUST":
            twice = [model["witnesses"][0], {**model["witnesses"][1], "id": "b0"}, *model["witnesses"][2:]]
            out |= {"too small a quorum": {**model, "q_a": 1}, "one identifier twice": {**model, "witnesses": twice}}
        return out

    @each()
    def test_a_change_whose_set_cannot_be_read(self, led: Ledger) -> None:
        """Refused until the human states that no copy goes on after it; then a loss, whose scope lists the entry."""

        cls = led.cls
        for kind in (CHANGE, LOSS):
            for name, value in self.unsound(led).items():
                with self.subTest(kind, name=name):
                    led = self.ledger(cls)
                    kept, stale = self.grown(led), self.second(led)
                    bad = self.fault(led, self.broken(self.changes(led, kind), value))
                    for wanted, why in ((LOSS, f"--lost {bad.digest}"), (RESOLUTION, "takes a LEDGER_LOSS")):
                        with self.unmoved(led, why):
                            self.prepared(led, wanted, head=kept.commit)
                    prepared = self.prepared(led, LOSS, head=kept.commit, lost=[bad.digest])
                    self.assertEqual(self.named(prepared), {2: POSSIBLY})
                    self.assertEqual(prepared.showing["changes"], [])
                    scope = json.loads(prepared.scope)
                    self.assertEqual((scope["format"], scope["unreadable"], scope["statement"], scope["lost"]), (
                        "ssds.recovery-scope/2", [{"position": 2, "digest": bad.digest}], UNREADABLE, []))
                    self.assertEqual(scope["stages"], [led.model])
                    bare = replace(prepared, scope=None)
                    with self.unmoved(led, "", REFUSED):
                        self.admitted(led, bare)
                    self.step(led, LOSS, kept, stale, lost=[bad.digest])
                    self.assertEqual(scope_of(led.chain().entries[2]).unreadable, ((2, bad.digest),))

    @each(*QUORUMS)
    def test_a_loss_whose_heads_cannot_be_read(self, led: Ledger) -> None:
        """Its set can: that one is still a change, is asked, and holds the record."""

        kept = self.grown(led)
        rec = self.changes(led, LOSS)
        bad = self.fault(led, with_id({**rec, "fields": {**rec["fields"], "abandoned": "x"}}))
        with self.unmoved(led, f"--lost {bad.digest}"):
            self.prepared(led, RESOLUTION, head=kept.commit)
        led.silence(*self.ids(led, "b"))
        with self.unmoved(led, "the set .*b0"):
            self.prepared(led, LOSS, head=kept.commit, lost=[bad.digest])
        led.answer(*self.ids(led, "b"))
        prepared = self.prepared(led, RESOLUTION, head=kept.commit, lost=[bad.digest])
        self.assertEqual(set(self.stages(prepared)), {"a", "b"})
        with Moves(1)(), self.assertRaises(Killed):
            self.admitted(led, prepared)
        self.start(led)
        self.assertEqual((led.state(), self.holds(led, "b")), ("QUALIFIED", self.ids(led, "b")))
        self.goes_on(led)

    @each()
    def test_a_set_that_is_lost_and_an_entry_that_cannot_be_read(self, led: Ledger) -> None:
        """Both sentences, in one scope, after one space."""

        kept = self.grown(led)
        change = self.fault(led, self.changes(led, CHANGE))
        bad = self.fault(led, self.broken(self.changes_of(led, "c"), {}))
        led.silence(*self.ids(led, "b"))
        prepared = self.prepared(led, LOSS, head=kept.commit, lost=[change.digest, bad.digest])
        self.assertEqual(json.loads(prepared.scope)["statement"], f"{LOST} {UNREADABLE}")
        self.admitted(led, prepared)
        self.goes_on(led)

    def changes_of(self, led: Ledger, prefix: str) -> dict:
        return record(CHANGE, target=None, actor=self.human(), fields={
            "witnesses": led.witnesses(led.cls, prefix), "continues_from": led.chain().entries[-1].digest})

    @each("LOCAL_TRUST", "TEAM")
    def test_a_scope_whose_list_or_sentence_is_not_there(self, led: Ledger) -> None:
        """It does not parse: the gate refuses it, and a start completes nothing under it."""

        kept = self.grown(led)
        bad = self.fault(led, self.broken(self.changes(led, CHANGE), {}))
        prepared = self.prepared(led, LOSS, head=kept.commit, lost=[bad.digest])
        sound = json.loads(prepared.scope)
        for change in ({"unreadable": []}, {"unreadable": None}, {"unreadable": [{"position": "2", "digest": bad.digest}]},
                       {"unreadable": [{"position": 2, "digest": "x"}]}, {"unreadable": [{"position": 2}]},
                       {"statement": None}, {"statement": LOST}, {"format": SCOPE_FORMAT}):
            with self.subTest(change):
                data = canonical_json({**sound, **change})
                self.assertIsNone(Scope.decode(data))
                with self.unmoved(led, "", REFUSED):
                    self.admitted(led, replace(prepared, scope=data))
        self.assertIsNone(Scope.decode(canonical_json({k: v for k, v in sound.items() if k != "unreadable"})))
        self.assertEqual(Scope.decode(prepared.scope).unreadable, ((2, bad.digest),))
        with Moves(1)(), self.assertRaises(Killed):
            self.admitted(led, prepared)
        with mock.patch.object(Scope, "decode", return_value=None):
            self.start(led)
        self.assertEqual(led.holders(2), [])
        self.start(led)
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 2))

    @each()
    def test_a_second_copy_takes_such_a_recovery(self, led: Ledger) -> None:
        kept = self.grown(led)
        bad = self.fault(led, self.broken(self.changes(led, CHANGE), {}), *self.all(led))
        copy = self.second(led)
        self.step(led, LOSS, kept, lost=[bad.digest])
        copy.admission().restore(Source(self.clone(led)))
        self.assertEqual(copy.ref, led.ref)
        self.goes_on(copy, led)

    @each()
    def test_a_later_record_states_the_same_entries_again(self, led: Ledger) -> None:
        """The loss that listed the entry is itself left unfinished, and another head is at its witnesses since."""

        kept = self.grown(led)
        other = self.second(led)
        bad = self.fault(led, self.broken(self.changes(led, CHANGE), {}))
        loss = self.prepared(led, LOSS, head=kept.commit, lost=[bad.digest])
        with Moves(1)(), self.assertRaises(Killed):
            self.admitted(led, loss)
        other.hold(other.append())
        with self.unmoved(led, f"--lost {bad.digest}"):
            self.prepared(led, LOSS, head=kept.commit)
        prepared = self.prepared(led, LOSS, head=kept.commit, lost=[bad.digest])
        self.assertEqual(Scope.decode(prepared.scope).unreadable, ((2, bad.digest),))
        self.admitted(led, prepared)
        self.goes_on(led, other)

    @each()
    def test_a_silent_own_set_and_a_change_nobody_holds(self, led: Ledger) -> None:
        """Every head is proved never admitted and the kept chain's set is gone: only a redesignation fits (S-23)."""

        kept = self.grown(led)
        self.fault(led, self.changes(led, CHANGE))
        led.silence(*self.all(led)[: SHAPE[led.cls][0] - SHAPE[led.cls][2] + 1])
        new = led.witnesses(led.cls, "n")
        takes = {}
        for kind, kw in ((CHANGE, {"witnesses": new}), (RESOLUTION, {}), (LOSS, {}),
                         (LOSS, {"witnesses": new})):
            try:
                takes[kind, bool(kw)] = self.prepared(led, kind, head=kept.commit, **kw)
            except REFUSED:
                pass
        self.assertEqual(set(takes), {(CHANGE, True)})
        self.admitted(led, takes[CHANGE, True])
        self.goes_on(led)

    @each()
    def test_a_loss_over_another_side(self, led: Ledger) -> None:
        """The faulty loss left a side that had changed its set: the heads it names and that set stay in evidence."""

        led.read()
        genesis = led.chain().entries[0]
        change = led.append(led.changing(led.witnesses(led.cls, "b")))
        led.hold(change, *self.ids(led, "a"), *self.ids(led, "b"))
        led.rewind()
        led.forget_mark()
        rec = record(LOSS, target=None, actor=self.human(), fields={
            "retained": {"position": 0, "digest": genesis.digest}, "report": NOWHERE, "controls": "x",
            "abandoned": [{"position": 1, "digest": change.digest, "status": KNOWN}]})
        loss = self.fault(led, rec)
        tree = git(led.repository, "rev-parse", f"{loss.commit}^{{tree}}")  # as HR14 writes it, with the side it left
        led.move(git(led.repository, "commit-tree", tree, "-m", "x", "-p", genesis.commit, "-p", change.commit))
        led.empty(*self.ids(led, "a"))
        with self.unmoved(led, f"--lost {loss.digest}"):
            self.prepared(led, LOSS, head=genesis.commit)
        prepared = self.prepared(led, LOSS, head=genesis.commit, lost=[loss.digest])
        self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]}, {change.digest, loss.digest})
        self.assertIn("b", self.stages(prepared))
        self.admitted(led, prepared)
        self.goes_on(led)

    @each()
    def test_a_loss_over_a_side_that_is_not_there(self, led: Ledger) -> None:
        """Its set and its heads can be read, and the side it left cannot: what else lay there is not known."""

        kept = self.grown(led)
        loss = self.fault(led, self.changes(led, LOSS))
        data = git(led.repository, "cat-file", "commit", loss.commit).replace("\n\n", "\n", 1) \
            .replace(f"parent {kept.commit}\n", f"parent {kept.commit}\nparent {'1' * 40}\n")
        head, _, text = data.partition("\ncommitter ")
        line, _, text = text.partition("\n")
        led.move(git(led.repository, "hash-object", "-t", "commit", "-w", "--stdin",
                     data=f"{head}\ncommitter {line}\n\n{text}\n".encode()))
        self.assertEqual(led.chain().entries[-1].parents, (kept.commit, "1" * 40))
        with self.unmoved(led, f"--lost {loss.digest}"):
            self.prepared(led, RESOLUTION, head=kept.commit)
        prepared = self.prepared(led, RESOLUTION, head=kept.commit, lost=[loss.digest])
        self.assertEqual(Scope.decode(prepared.scope).unreadable, ((2, loss.digest),))

    @each()
    def test_a_retirement(self, led: Ledger) -> None:
        """C-RET case 4: at the fault, sound or not, or after it, whoever holds it. No recovery, and no restore over it."""

        cls = led.cls
        for after in (False, True):
            for successor in (SUCCESSOR, {}):
                with self.subTest(after=after, successor=successor):
                    led = self.ledger(cls)
                    kept = self.grown(led)
                    self.grow(led)
                    source = self.clone(led)
                    led.rewind()
                    if after:
                        self.fault(led)
                    self.fault(led, record("LINEAGE_RETIREMENT", target=None, actor=self.human(),
                                           fields={"successor": successor}))
                    led.forget_mark()
                    for kind, where in ((LOSS, {"head": kept.commit}), (RESOLUTION, {"head": kept.commit}), (LOSS, {}),
                                        (LOSS, {"source": source})):
                        with self.unmoved(led, "", RetirementRefused):
                            self.prepared(led, kind, **where)
                    with self.unmoved(led, "", (AdmissionHalted, RetirementRefused)):
                        led.admission().restore(Source(source))

    @each()
    def test_a_ruleset_or_a_schema_change(self, led: Ledger) -> None:
        """It is undone: the kept chain's controls are the ones the record carries, whether it can be read or not."""

        cls = led.cls
        for kind in ("RULESET_ADOPTION", "SCHEMA_MIGRATION"):
            for after, fields in ((a, f) for a in (False, True) for f in (SOUND[kind][2], {})):
                with self.subTest(kind, after=after, fields=fields):
                    led = self.ledger(cls)
                    kept = self.grown(led)
                    before = led.admission().prepare_loss()["controls"]
                    if after:
                        self.fault(led)
                    self.fault(led, record(kind, target=None, actor=self.human(), fields=fields), *self.all(led))
                    prepared = self.step(led, LOSS, kept)
                    self.assertEqual(prepared.record["fields"]["controls"], before)
                    self.assertIn(kind, [e["kind"] for e in prepared.showing["lifecycle"]])


    @each("LOCAL_TRUST", "TEAM")
    def test_no_value_raises(self, led: Ledger) -> None:
        """Whatever the faulty entry has in place of a member: a record is prepared, or the request is refused."""

        kept = self.grown(led)
        new = led.witnesses(led.cls, "b")
        head = {"position": 9, "digest": NOWHERE, "status": NEVER}
        fields = {CHANGE: {"witnesses": new, "continues_from": kept.digest}, RESOLUTION: {"abandoned": [head]},
                  LOSS: {"retained": {"position": 1, "digest": kept.digest}, "abandoned": [head], "report": NOWHERE,
                         "controls": {"witnesses": new, "trust_roots": {}, "ruleset": {}}},
                  "KEY_LIFECYCLE": SOUND["KEY_LIFECYCLE"][2], "LINEAGE_RETIREMENT": {"successor": SUCCESSOR}}
        prepared = refused = 0
        for kind, sound in fields.items():
            rec = record(kind, target=None, actor=self.human(), fields=sound)
            rec = {**rec, "refs": [{"kind": "OBJECT", "digest": NOWHERE}]}
            for path in (("refs",), ("refs", 0), ("refs", 0, "digest"), ("fields",), ("kind",), (),
                         *(("fields", k) for k in sound), ("fields", "abandoned", 0), ("fields", "abandoned", 0, "digest"),
                         ("fields", "controls", "witnesses"), ("fields", "witnesses", "witnesses"),
                         ("fields", "witnesses", "witnesses", 0), ("fields", "witnesses", "q_a"), ("fields", "key", "id")):
                for value in (None, 5, "x", [], {}, [[]], {"x": []}):
                    try:
                        faulty = put(rec, path, value)
                    except (KeyError, IndexError):
                        continue
                    with self.subTest(kind, path=path, value=value):
                        appended = led.append(obs=5, lifecycle=faulty) if faulty else led.append(obs=5, kind="LIFECYCLE")
                        self.assertEqual(led.chain().halt, 2)
                        for wanted in (LOSS, RESOLUTION):
                            for lost in ([], [appended.digest]):
                                try:
                                    self.prepared(led, wanted, head=kept.commit, lost=lost)
                                    prepared += 1
                                except (*REFUSED, RetirementRefused):
                                    refused += 1
                        led.rewind()
        self.assertGreater(min(prepared, refused), 50)


def put(value, path: tuple, new):
    """``value`` with ``new`` at ``path``."""

    if not path:
        return new
    changed = dict(value) if isinstance(value, dict) else list(value)
    changed[path[0]] = put(value[path[0]], path[1:], new)
    return changed


class Elsewhere(Halts):
    """The faulty chain is another copy's, and only a checkpoint leads to it: it is judged as from that copy itself."""

    def alike(self, led: Ledger, there: Ledger, kept, prepared, **kw) -> None:
        """``there``, stepping back, would be given the same answer."""

        own = self.prepared(there, prepared.record["kind"], head=kept.commit, **kw)
        for name in ("abandoned", "changes", "unreadable", "lifecycle"):
            self.assertEqual(prepared.showing[name], own.showing[name], name)
        self.assertEqual((self.stages(prepared), prepared.scope), (self.stages(own), own.scope))
        self.assertEqual({f["digest"]: f for f in prepared.showing["faults"]},
                         {f["digest"]: {**f, "of": "another copy"} for f in own.showing["faults"]})

    def killed_and_started(self, led: Ledger, prepared, *homes: Ledger) -> None:
        """Admitted as far as the append; the next start completes it over the same evidence."""

        with self.watched(*homes, cut=1), self.assertRaises(Killed):
            self.admitted(led, prepared)
        with self.watched(*homes):
            self.start(led)
        self.assertEqual((led.state(), led.read().provisional), ("QUALIFIED", None))

    @each()
    def test_a_change_that_its_set_holds(self, led: Ledger) -> None:
        cls = led.cls
        for where in ("in this repository", "only in the source"):
            with self.subTest(where):
                led = self.ledger(cls)
                kept, there = self.grown(led), self.second(led)
                change = self.fault(there, there.changing(there.witnesses(cls, "b")), *self.all(led), *self.ids(led, "b"))
                source = None
                if where == "in this repository":
                    self.at_hand(led, there)
                else:
                    source = self.clone(led)
                    import_commits(source, there.repository, [change.commit])
                    led.rewind()
                    led.append()
                led.forget_mark()
                prepared = self.prepared(led, LOSS, source)
                self.assertEqual(self.named(prepared)[2], KNOWN)
                self.assertEqual((self.judged(prepared), self.stages(prepared)), ({"b": "FROM_A_FAULTY_ENTRY_ON"}, "ba"))
                self.assertEqual([(f["of"], f["position"], f["digest"], f["status"]) for f in prepared.showing["faults"]],
                                 [("another copy", 2, change.digest, KNOWN)])
                if source is None:
                    self.alike(led, there, kept, prepared)
                self.killed_and_started(led, prepared, led, there)
                self.assertEqual({w.id[0] for w in lineage_witnesses(led.chain())}, {"a"})
                self.goes_on(led, there)

    @each()
    def test_a_change_whose_set_cannot_be_read(self, led: Ledger) -> None:
        kept, there = self.grown(led), self.second(led)
        rec = there.changing(there.witnesses(led.cls, "b"))
        bad = self.fault(there, with_id({**rec, "fields": {**rec["fields"], "witnesses": {}}}), "a0")
        self.at_hand(led, there)
        led.forget_mark()
        for kind, why in ((LOSS, f"--lost {bad.digest}"), (RESOLUTION, "")):
            with self.unmoved(led, why, REFUSED):
                self.prepared(led, kind)
        prepared = self.prepared(led, LOSS, lost=[bad.digest])
        self.assertEqual(Scope.decode(prepared.scope).unreadable, ((2, bad.digest),))
        self.alike(led, there, kept, prepared, lost=[bad.digest])
        self.admitted(led, prepared)
        self.goes_on(led, there)

    def faulty_over(self, home: Ledger, kept, left):
        """``home`` ends in a faulty loss after ``kept`` whose set cannot be read, over ``left``, the last entry of another
        side."""

        loss = self.fault(home, record(LOSS, target=None, actor=self.human(), fields={
            "retained": {"position": kept.position, "digest": kept.digest}, "report": NOWHERE, "controls": "x",
            "abandoned": [{"position": left.position, "digest": left.digest, "status": KNOWN}]}))
        tree = git(home.repository, "rev-parse", f"{loss.commit}^{{tree}}")  # as HR14 writes it, with the side it left
        home.move(git(home.repository, "commit-tree", tree, "-m", "x", "-p", kept.commit, "-p", left.commit))
        return home.chain().entries[-1]

    @each(*QUORUMS)
    def test_a_loss_over_a_side_that_is_current(self, led: Ledger) -> None:
        """One copy changed the set to b and is current. A faulty loss over it, or over another such loss over it, is all
        that is left at the old set, whose other witnesses are gone. The human states each, for their sets cannot be read,
        and the change is found beneath them."""

        cls = led.cls
        for home, deep in (("another", 1), ("another", 2), ("its own", 1)):
            with self.subTest(home, deep=deep):
                led = self.ledger(cls)
                kept, genesis = self.grown(led), led.chain().entries[0]
                led.forget_mark()
                changed, there = self.second(led), self.second(led)
                changed.admit(changed.redesignation(changed.witnesses(cls, "b")))
                changed.read()
                change = last = changed.chain().entries[-1]
                self.at_hand(there, changed)
                losses = []
                for _ in range(deep):
                    there.move(kept.commit)
                    last = self.faulty_over(there, kept, last)
                    losses.append(last)
                led.empty("a0")
                led.hold(kept, "a0")
                body = checkpoint_body(led.name, last.position, last.digest, last.commit, led.key.key_id)
                write_checkpoint(led.at("a0"), Checkpoint(**body, signature=led.key.sign(checkpoint_message(body)).hex(),
                                                          notice=Notice.of(last)))
                led.silence(*self.all(led)[1:])
                self.at_hand(led, there)
                here, where = (led, {}) if home == "another" else (there, {"head": kept.commit})
                self.assertEqual(self.current(led, changed), {(2, change.digest)})
                new, stated = led.witnesses(cls, "n"), [genesis.digest]
                for loss in losses:
                    with self.unmoved(here, f"--lost {loss.digest}"):
                        self.prepared(here, LOSS, witnesses=new, lost=stated, **where)
                    stated.append(loss.digest)
                prepared = self.prepared(here, LOSS, witnesses=new, lost=stated, **where)
                self.assertEqual((self.judged(prepared), self.stages(prepared)), ({"b": "LAST"}, "abn"))
                self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]},
                                 {change.digest, *(loss.digest for loss in losses)})
                if here is led:
                    self.alike(led, there, kept, prepared, witnesses=new, lost=stated)
                self.killed_and_started(here, prepared, led, changed, there)
                self.goes_on(here, *(copy for copy in (led, changed, there) if copy is not here))


class SeveralCopies(Halts):
    """Checkpoints lead to several copies of one chain: what an entry says is read from a copy that has it whole, and the
    fault is the other copy's. Which copy is read first says nothing."""

    def named_by(self, led: Ledger, there: Ledger, *ws: str) -> None:
        """``ws`` hold the last entry of ``there``, by the commit that it has there, which is at hand."""

        chain = there.chain()
        e = chain.entries[-1]
        body = checkpoint_body(led.name, e.position, e.digest, e.commit, led.key.key_id)
        for w in ws:
            write_checkpoint(led.at(w), Checkpoint(**body, signature=led.key.sign(checkpoint_message(body)).hex()))
        self.at_hand(led, there)

    def changed(self, led: Ledger) -> Ledger:
        """Another home, which has changed the set to b at 2 since, and gone on."""

        there = self.second(led)
        there.admit(there.redesignation(there.witnesses(led.cls, "b")))
        there.read()
        there.ordinary()
        there.read()
        led.forget_mark()
        self.at_hand(led, there)
        return there

    def told(self, prepared) -> tuple:
        return (self.judged(prepared), self.stages(prepared), prepared.showing["unreadable"],
                [(f["of"], f["position"], f["status"]) for f in prepared.showing["faults"]])

    def ordered(self, home: Ledger, first: bool, tree: str, *parents: str) -> None:
        """``home``'s last entry in a further commit, of ``tree`` and over ``parents``, whose name comes ``first`` or not."""

        last, names = home.ref, [word for parent in parents for word in ("-p", parent)]
        made = (git(home.repository, "commit-tree", tree, "-m", str(n), *names) for n in range(1000))
        home.move(next(commit for commit in made if (commit < last) == first))

    def takes_b(self, led: Ledger, prepared, *others: Ledger) -> None:
        self.admitted(led, prepared)
        self.assertEqual(in_force(led.chain()).witnesses[0].id, "b0")
        self.goes_on(led, *others)

    @each()
    def test_a_longer_copy_that_is_damaged(self, led: Ledger) -> None:
        """At the change itself, or at an entry that this chain has whole, too. The change is in force all the same."""

        cls = led.cls
        for damage, status in ((1, None), (2, KNOWN)):
            with self.subTest(damage=damage):
                led = self.ledger(cls)
                self.grown(led)
                there = self.changed(led)
                bad = self.second(there)
                self.damaged(bad, damage)
                led.hold(bad.append(), "b0")
                self.at_hand(led, bad)
                prepared = self.prepared(led, LOSS)
                self.assertEqual(self.told(prepared), ({"b": "LAST"}, "ab", [], [("another copy", damage, status)]))
                self.takes_b(led, prepared, there)

    @each(*QUORUMS)
    def test_one_head_by_two_commits(self, led: Ledger) -> None:
        """Whichever of them comes first by its name."""

        cls = led.cls
        for first in ("whole", "damaged"):
            with self.subTest(first=first):
                led = self.ledger(cls)
                self.grown(led)
                there = self.changed(led)
                bad = self.second(there)
                self.damaged(bad, 2)
                parent = bad.chain().entries[-2].commit
                bad.move(there.ref)
                self.ordered(bad, first == "damaged", there.ref + "^{tree}", parent)
                led.empty("b1")
                self.named_by(led, bad, "b1")
                prepared = self.prepared(led, LOSS)
                self.assertEqual(self.told(prepared), ({"b": "LAST"}, "ab", [], [("another copy", 2, KNOWN)]))
                self.takes_b(led, prepared, there)

    @each()
    def test_two_copies_that_each_have_a_fault(self, led: Ledger) -> None:
        """The change is whole in the one whose fault lies after it, whether that one is the longer or not."""

        cls = led.cls
        for longer in ("damaged before it", "faulty after it"):
            with self.subTest(longer):
                led = self.ledger(cls)
                kept = self.grown(led)
                there = self.changed(led)
                bad = self.second(there)
                self.damaged(bad, 2)
                there.rewind()  # what follows the change here is faulty, and nothing at hand has it whole
                self.fault(there)
                (bad if longer == "damaged before it" else there).append()
                led.empty(*self.ids(led, "a"), *self.ids(led, "b"))
                led.hold(kept)
                for home in (bad, there):
                    self.named_by(led, home, "a0", *self.ids(led, "b"))
                prepared = self.prepared(led, LOSS)
                told = self.told(prepared)
                self.assertEqual((told[:3], sorted(f[:2] for f in told[3])),
                                 (({"b": "LAST"}, "ab", []), [("another copy", 2), ("another copy", 3)]))
                self.takes_b(led, prepared)

    @each(*QUORUMS)
    def test_the_side_that_only_one_copy_names(self, led: Ledger) -> None:
        """A faulty loss is there in two commits, and only one has the side it left as its second parent (HR14). That side
        changed the set to b."""

        cls = led.cls
        for first in (True, False):
            with self.subTest(first=first):
                led = self.ledger(cls)
                kept = self.grown(led)
                there = self.changed(led)
                left, bad = there.chain().entries[-1], self.second(led)
                self.at_hand(bad, there)
                led.empty(*self.ids(led, "a"))
                led.hold(kept)
                loss = self.fault(bad, record(LOSS, target=None, actor=self.human(), fields={
                    "retained": {"position": 1, "digest": kept.digest}, "report": NOWHERE, "controls": "x",
                    "abandoned": [{"position": left.position, "digest": left.digest, "status": KNOWN}]}))
                self.named_by(led, bad, "a0")
                self.ordered(bad, first, loss.commit + "^{tree}", kept.commit, left.commit)
                self.named_by(led, bad, "a1")
                prepared = self.prepared(led, LOSS, lost=[loss.digest])
                self.assertEqual(self.told(prepared), ({"b": "LAST"}, "ab", [(2, loss.digest)],
                                                       [("another copy", 2, POSSIBLY)]))
                self.takes_b(led, prepared, there)

    def passed_over(self, led: Ledger):
        """A home whose loss passes over the change to b, for a new set n; and the home that made that change."""

        self.grown(led)
        there, older = self.changed(led), self.second(led)
        self.admitted(older, self.prepared(older, LOSS, witnesses=older.witnesses(led.cls, "n")))
        led.forget_mark()
        self.at_hand(led, older)
        return older, there

    @each(*QUORUMS)
    def test_an_object_that_one_copy_lacks(self, led: Ledger) -> None:
        """The scope of a loss is there in one copy: so it can be read, and nothing is stated about it."""

        cls = led.cls
        for first in (True, False):
            with self.subTest(first=first):
                led = self.ledger(cls)
                older, there = self.passed_over(led)
                loss, bare = older.chain().entries[-1], self.second(older)
                objects = git(bare.repository, "rev-parse", f"{loss.commit}:objects")
                left = [line for line in git(bare.repository, "ls-tree", objects).splitlines()
                        if scope_refs(loss.lifecycle)[0][7:] not in line]
                less = git(bare.repository, "mktree", data="\n".join(left).encode())
                files = git(bare.repository, "ls-tree", loss.commit).replace(objects, less)
                self.ordered(bare, first, git(bare.repository, "mktree", data=files.encode()), *loss.parents)
                self.assertEqual((bare.chain().halt, scope_of(bare.chain().entries[-1])), (None, None))
                led.empty("n1")
                self.named_by(led, bare, "n1")
                prepared = self.prepared(led, LOSS)
                self.assertEqual(self.told(prepared), ({"b": "PASSED_OVER", "n": "LAST"}, "abn", [], []))
                self.admitted(led, prepared)
                self.goes_on(led, there, older)

    @each(*QUORUMS)
    def test_a_change_to_an_unsound_set(self, led: Ledger) -> None:
        """No reader halts at it. A longer copy that is damaged there changes nothing of how it is judged."""

        cls, told = led.cls, []
        for damaged in (False, True):
            led = self.ledger(cls)
            self.grown(led)
            there = self.second(led)
            change = there.append(there.changing({**there.witnesses(cls, "b"), "q_a": 1}))
            self.assertIsNone(there.chain().halt)
            there.hold(change, *self.all(led))
            self.at_hand(led, there)
            led.forget_mark()
            if damaged:
                bad = self.second(there)
                self.damaged(bad, 2)
                bad.append()
                self.named_by(led, bad, "a0")
            told.append(self.told(self.prepared(led, LOSS)))
        self.assertEqual(told[0][:3], told[1][:3])

    @each(*QUORUMS)
    def test_a_record_that_was_abandoned_since(self, led: Ledger) -> None:
        """An unfinished loss is there whole, and damaged beneath a longer copy. Once this ledger has a record over both, the
        set that the loss named is asked no more."""

        self.grown(led)
        there = self.second(led)
        there.stray("a0", "a1")
        there.forget_mark()
        prepared = self.prepared(there, LOSS, witnesses=there.witnesses(led.cls, "n"))
        with Moves(1)(), self.assertRaises(Killed):
            self.admitted(there, prepared)
        bad = self.second(there)
        self.damaged(bad, 2)
        bad.append()
        led.forget_mark()
        led.empty("a0", "a1")
        self.named_by(led, led, "a0", "a1")
        self.named_by(led, there, "a0")
        self.named_by(led, bad, "a0")
        self.admitted(led, self.prepared(led, RESOLUTION))
        led.read()
        led.silence(*self.ids(led, "n"))
        led.stray("a0")
        prepared = self.prepared(led, RESOLUTION)
        self.assertEqual(self.told(prepared), ({}, "a", [], []))
        self.admitted(led, prepared)
        self.goes_on(led)

    @each(*QUORUMS)
    def test_two_branches_over_one_record(self, led: Ledger) -> None:
        """No fault at all. What follows the loss on one of them shows it admitted, whichever is the longer."""

        cls = led.cls
        for longer in ("the other", "that one"):
            with self.subTest(longer):
                led = self.ledger(cls)
                older, there = self.passed_over(led)
                other, that = self.second(older), self.second(older)
                for home in (other, that, other if longer == "the other" else that):
                    home.append()
                led.empty(*(w for prefix in "abn" for w in self.ids(led, prefix)))
                self.named_by(led, led, *self.ids(led, "a"))
                self.named_by(led, there, *self.ids(led, "b"))
                self.named_by(led, that, *self.ids(led, "n"), "a0")
                self.named_by(led, other, "n0")
                self.assertEqual(self.told(self.prepared(led, LOSS))[:2], ({"b": "PASSED_OVER", "n": "LAST"}, "abn"))

    @each()
    def test_a_fault_at_an_entry_that_is_whole_here(self, led: Ledger) -> None:
        self.grown(led)
        there = self.second(led)
        self.damaged(there, 1)
        led.hold(there.append(), "a0")
        self.at_hand(led, there)
        led.forget_mark()
        prepared = self.prepared(led, LOSS if led.cls == "LOCAL_TRUST" else RESOLUTION)
        (fault,) = prepared.showing["faults"]
        self.assertEqual((fault["of"], fault["position"], fault["digest"], fault["status"]),
                         ("another copy", 1, led.chain().entries[1].digest, None))
        self.assertEqual(fault["reasons"], ["the entry tree holds files outside its layout",
                                            *there.chain().halt_reasons[1:]])
        self.admitted(led, prepared)
        self.goes_on(led, there)


class Program(Ledger):
    """Its Admission reads the graph and the trees of the ledger's own repository, as the program's does."""

    def admission(self, **kw) -> Admission:
        return super().admission(ancestry=ancestry(self.repository), retained_trees=l7c.ledger_trees(self.repository), **kw)


class Unchecked(Halts):
    """R116's check of a chain at hand cannot decide, for a tree it needs is gone. That chain is evidence from its first
    own entry on; it stops no healthy ledger."""

    def ledger(self, cls: str = "LOCAL_TRUST", name: str | None = None) -> Ledger:
        led = super().ledger(cls, name)
        led.__class__ = Program
        return led

    def observing(self, led: Ledger, there: Ledger):
        """Two more entries of ``there``, whose readers find no fault: an accepted effect that names no transformation, so
        R116's check finds it corrupt, and one that observes another commit of the same tree, so that the check needs that
        tree. Both repositories have the commits. Returned are the last entry and the tree."""

        blob = git(there.repository, "hash-object", "-w", "--stdin", data=b"new")
        listing = git(there.repository, "ls-tree", self.baseline) + f"\n100644 blob {blob}\tzz\n"
        tree = git(there.repository, "mktree", data=listing.encode())
        admitted, observed = (git(there.repository, "commit-tree", tree, "-p", self.baseline, "-m", said)
                              for said in ("admitted", "observed"))
        there.append(kind="ADMISSION", obs=self.baseline, admission={
            "request_id": NOWHERE, "decision": "ACCEPT", "reasons": [], "base_commit": self.baseline,
            "admitted_commit": admitted, "adopted_deltas": [], "integrates": None, "refused": []})
        last = there.append(there.register(), obs=observed)
        self.assertIsNone(there.chain().halt)
        git(led.repository, "fetch", "--quiet", str(there.repository), admitted, observed)
        return last, tree

    def lose(self, tree: str, *homes: Ledger) -> None:
        for home in homes:
            (home.repository / "objects" / tree[:2] / tree[2:]).unlink()

    @each()
    def test_a_ledger_whose_record_abandoned_it(self, led: Ledger) -> None:
        """An interrupted record is completed, an ordinary request admitted, and a retirement."""

        cls = led.cls
        for cut in (None, 1):
            with self.subTest(cut=cut):
                led = self.ledger(cls)
                self.grown(led)
                led.admit(led.redesignation(led.witnesses(cls, "b")))
                led.read()
                there = self.second(led)
                last, tree = self.observing(led, there)
                led.hold(last, "b0")
                self.at_hand(led, there)
                led.forget_mark()
                prepared = self.prepared(led, LOSS if cls == "LOCAL_TRUST" else RESOLUTION)
                self.assertEqual([f["reasons"] for f in prepared.showing["faults"]], [["a corrupt entry (R116)"]],
                                 "the check decides while the tree is there")
                if cut is None:
                    self.admitted(led, prepared)
                else:
                    with Moves(cut)(), self.assertRaises(Killed):
                        self.admitted(led, prepared)
                self.lose(tree, led, there)
                with self.assertRaisesRegex(AdmissionHalted, "cannot be checked"):
                    self.prepared(there, LOSS)
                self.start(led)
                self.assertEqual((led.state(), led.read().provisional), ("QUALIFIED", None))
                self.works(led)
                led.admit(led.retirement())
                self.assertEqual(led.state(), "RETIRED")

    @each()
    def test_a_change_on_it(self, led: Ledger) -> None:
        """All hold it. It is judged as one from a fault on, and the signer is shown where that lies and why."""

        kept, there = self.grown(led), self.second(led)
        _, tree = self.observing(led, there)
        change = there.append(there.changing(there.witnesses(led.cls, "b")))
        there.hold(change, *self.all(led), *self.ids(led, "b"))
        self.at_hand(led, there)
        self.lose(tree, led, there)
        led.forget_mark()
        prepared = self.prepared(led, LOSS)
        self.assertEqual((self.judged(prepared), self.stages(prepared)), ({"b": "FROM_A_FAULTY_ENTRY_ON"}, "ba"))
        (fault,) = prepared.showing["faults"]
        self.assertEqual((fault["of"], fault["position"], fault["digest"]),
                         ("another copy", kept.position + 1, there.chain().entries[kept.position + 1].digest))
        self.assertRegex(" ".join(fault["reasons"]), "cannot be checked")
        self.admitted(led, prepared)
        self.assertEqual(in_force(led.chain()).witnesses[0].id, "a0")
        self.goes_on(led)

    @each()
    def test_two_reasons_at_one_entry(self, led: Ledger) -> None:
        """One copy cannot be checked and another is damaged at the same entry: the signer is shown both."""

        self.grown(led)
        there = self.second(led)
        last, tree = self.observing(led, there)
        bad = self.second(there)
        self.damaged(bad, 2)
        led.hold(last, "a0")
        led.hold(bad.append(), "a0")
        for home in (there, bad):
            self.at_hand(led, home)
        self.lose(tree, led)
        led.forget_mark()
        faults = self.prepared(led, LOSS if led.cls == "LOCAL_TRUST" else RESOLUTION).showing["faults"]
        self.assertEqual([(f["of"], f["position"]) for f in faults], [("another copy", 2)] * 2)
        self.assertRegex(" ".join(sorted(f["reasons"][0] for f in faults)), "outside its layout.*cannot be checked")

    @each()
    def test_the_side_a_record_left(self, led: Ledger) -> None:
        """An interrupted record that chose the source's side: only its second parent leads to the replica's old one."""

        led.read()
        y = self.grow(led)
        source = self.clone(led)
        led.rewind()
        _, tree = self.observing(led, led)
        led.forget_mark()
        prepared = self.prepared(led, RESOLUTION, source)
        with Moves(1)(), self.assertRaises(Killed):
            self.admitted(led, prepared)
        self.lose(tree, led)
        self.start(led)
        self.assertEqual((led.read().head, led.read().provisional), (y.position + 1, None))
        self.goes_on(led)

    def only_the_source(self, cls: str, own: bool):
        """The replica lost y, which the source has. A chain with a change of the set, which all hold, is only in the source:
        it is the source's own after y, or a witness alone leads to it."""

        led = self.ledger(cls)
        led.read()
        y, there = self.grow(led), self.second(led)
        if not own:
            there.rewind()
        _, tree = self.observing(led, there)
        change = there.append(there.changing(there.witnesses(cls, "b")))
        there.hold(change, *self.all(led), *self.ids(led, "b"))
        source = self.clone(there if own else led)
        if not own:
            import_commits(source, there.repository, [change.commit])
        led.rewind()
        led.append()
        led.forget_mark()
        return led, y, source, tree

    @each()
    def test_a_chain_that_only_the_source_has(self, led: Ledger) -> None:
        """Its content is checked once it is imported. What that shows was not shown to the human who signed: they are told
        to prepare the record again, and that one is right. The ledger is not stopped."""

        cls = led.cls
        for own, lost in ((False, True), (False, False), (True, False)):
            with self.subTest(own=own, lost=lost):
                led, y, source, tree = self.only_the_source(cls, own)
                if lost:
                    self.lose(tree, led)
                prepared = self.prepared(led, LOSS, source, y.commit)
                self.assertEqual(prepared.showing["faults"], [])
                with self.unmoved(led, "could be checked only (then|now).*[Pp]repare the record again"):
                    self.admitted(led, prepared)
                prepared = self.prepared(led, LOSS, source, y.commit)
                self.assertEqual(self.judged(prepared), {"b": "FROM_A_FAULTY_ENTRY_ON"})
                self.assertEqual([f["of"] for f in prepared.showing["faults"]], ["the source" if own else "another copy"])
                self.admitted(led, prepared)
                self.assertEqual(in_force(led.chain()).witnesses[0].id, "a0")
                self.goes_on(led)

    @contextlib.contextmanager
    def naming(self):
        """An entry has the commits it names as parents, as the program appends it, so an import asks for their objects."""

        def appended(repo, body, key, last, **kw):
            effect = body.get("admission") or {}
            named = [c for c in (body.get("obs"), effect.get("admitted_commit")) if c]
            return append_entry(repo, body, key, last, **{"referenced": named, **kw})

        with mock.patch.object(h1b, "append_entry", appended):
            yield

    @each()
    def test_another_chain_here_that_the_source_does_not_have(self, led: Ledger) -> None:
        """It lacks an object, and the source never had it. Nothing of it is asked of the source."""

        cls = led.cls
        for lost in ("tree", "blob"):
            with self.subTest(lost=lost), self.naming():
                led = self.ledger(cls)
                led.read()
                y, there = self.grow(led), self.second(led)
                source = self.clone(led)
                there.rewind()
                last, tree = self.observing(led, there)
                led.hold(last, "a0")
                self.at_hand(led, there)
                led.rewind()
                led.append()
                led.forget_mark()
                self.lose(tree if lost == "tree" else git(led.repository, "rev-parse", f"{tree}:zz"), led)
                prepared = self.prepared(led, LOSS if cls == "LOCAL_TRUST" else RESOLUTION, source, y.commit)
                self.assertEqual([f["of"] for f in prepared.showing["faults"]], ["another copy"])
                self.admitted(led, prepared)
                self.assertIn(y.digest, [e.digest for e in led.chain().entries])
                self.goes_on(led)


class Approvers(Halts):
    @each()
    def test_revoked_from_the_fault_on(self, led: Ledger) -> None:
        for action in ("RETIRE", "ROTATE", "COMPROMISED"):
            for after in (False, True):
                with self.subTest(action, after=after):
                    led = self.ledger(led.cls)
                    second = self.registered(led)
                    kept = led.chain().entries[-1]
                    if after:
                        self.fault(led)
                    revoked = self.fault(led, self.revoking(action))
                    self.only_the_second(led, RESOLUTION, second, revoked, head=kept.commit)

    @each()
    def test_a_key_that_the_source_alone_knows(self, led: Ledger) -> None:
        """The replica is whole up to its fault, and does not have the entry that registers it."""

        led.read()
        stolen = self.pair()
        self.grow(led, rec=None)
        y = led.append(self.key("REGISTER", stolen[1]), obs=self.baseline)
        led.hold(y)
        source = self.clone(led)
        led.rewind()
        led.forget_mark()
        self.fault(led)
        with self.signing(stolen), self.unmoved(led, "not a human key in force on both sides", EntryInvalid):
            self.prepared(led, RESOLUTION, source)
        prepared = self.prepared(led, RESOLUTION, source)
        with self.signing(stolen):
            rec = with_id({**prepared.record, "actor": self.human()})
        message = engine.lifecycle_message(led.name, y.position + 1, y.digest, rec)
        with self.unmoved(led, "", REFUSED):
            led.admission().admit_lifecycle(rec, sshsig(stolen[0], message), None, source=prepared.source)
        self.admitted(led, prepared)
        self.goes_on(led)

    @each()
    def test_a_key_registered_in_an_entry_that_is_damaged_here(self, led: Ledger) -> None:
        """What both sides have is read from the kept one, so a key it registers counts."""

        second = self.registered(led)
        y = self.grow(led)
        led.read()
        source = self.clone(led)
        led.rewind()
        led.forget_mark()
        x = led.append()
        self.damaged(led, 1)
        with self.signing(second):
            prepared = self.prepared(led, RESOLUTION, source)
            self.assertEqual([a["digest"] for a in prepared.showing["abandoned"]], [x.digest])
            self.admitted(led, prepared)
        self.assertEqual(led.chain().entries[-1].parents[0], y.commit)
        self.goes_on(led)


# -- S-28, and a notice that says too little -----------------------------------------------------------------------------


class OnlyInTheSource(Halts):
    @each(*QUORUMS)
    def test_a_head_whose_chain_only_the_source_has(self, led: Ledger) -> None:
        """A witness names it, and proves it never admitted once its chain is read. The trial reads it in the source, and
        every look after the import in the ledger's own repository."""

        for cut in (None, 0, 1, 2):
            with self.subTest(cut=cut):
                led = self.ledger(led.cls)
                led.read()
                y = self.grow(led)
                other = self.second(led)
                source = self.clone(led)
                beneath, z = other.append(), other.append()
                import_commits(source, other.repository, [z.commit])
                other.hold(z, "a0")
                led.rewind()
                led.forget_mark()
                x = led.append()
                self.assertIn("missing", git(led.repository, "cat-file", "--batch-check", data=z.commit.encode()))
                prepared = self.prepared(led, RESOLUTION, source)
                self.assertEqual({a["digest"] for a in prepared.showing["abandoned"]}, {x.digest, z.digest})
                if cut is None:
                    self.admitted(led, prepared)
                else:
                    with Moves(1 + cut)(), self.assertRaises(Killed):
                        self.admitted(led, prepared)
                    source.rename(source.with_name(f"{source.name}-gone"))
                    self.start(led)
                self.assertEqual((led.state(), led.read().head), ("QUALIFIED", y.position + 1))
                self.assertEqual(read_chain(led.repository, led.name, z.commit).entries[-2].digest, beneath.digest)
                self.assertEqual(git(led.repository, "for-each-ref", "--contains", z.commit), "", "no ref names it")
                self.goes_on(led)


class Unsaid(Halts):
    @each(*QUORUMS)
    def test_a_notice_whose_scope_cannot_be_read(self, led: Ledger) -> None:
        """No halt at all: one witness has the notice of a change whose scope is not there. Its digest states it."""

        kept, stale, other = self.grown(led), self.second(led), self.second(led)
        rec = led.changing(led.witnesses(led.cls, "b"))
        digest = "sha256:" + hashlib.sha256(b"{}").hexdigest()
        appended = self.fault(other, with_id({**rec, "refs": [{"kind": "OBJECT", "digest": digest}] * 2}))
        noted = replace(appended.checkpoint, notice=replace(appended.checkpoint.notice, scope=b"{}"))
        other.hold(replace(appended, checkpoint=noted), "a0")
        with self.unmoved(led, f"--lost {appended.digest}"):
            self.prepared(led, LOSS)
        prepared = self.prepared(led, RESOLUTION, lost=[appended.digest])
        self.assertEqual(Scope.decode(prepared.scope).unreadable, ((2, appended.digest),))
        self.admitted(led, prepared)
        self.assertEqual(led.chain().entries[-1].parents, (kept.commit,))
        self.goes_on(led, stale)


# -- HR30, and each command ------------------------------------------------------------------------------------------------


class Told(Halts, h1c.Commands):
    UNDONE = "What these entries changed is undone. A key they revoked is in force again until it is revoked anew."
    FAULTY = ("The faulty entry was or may have been admitted. A release of SSDS that accepts it still reads the chain you "
              "abandon.")

    def recovered(self, led: Ledger, kind: str, *options) -> str:
        """``recover`` and ``recover --admit``, once each: what the first one said."""

        output = self.run_command(led, "recover", kind, "--actor", self.human(), *options)
        self.run_command(led, "recover", "--admit", self.signed_in(output))
        self.assertEqual(led.state(), "QUALIFIED")
        return output

    def test_each_sentence(self) -> None:
        for held in (False, True):
            for what in ("an entry", "a revocation", "no set"):
                with self.subTest(what, held=held):
                    led = self.ledger()
                    second = self.registered(led)
                    kept = led.chain().entries[-1]
                    rec = {"an entry": None, "a revocation": self.revoking("RETIRE"),
                           "no set": Evidence.broken(self, led.changing(led.witnesses(led.cls, "b")), {})}[what]
                    bad = self.fault(led, rec, *(self.all(led) if held else ()))
                    kind = LOSS if held or what == "no set" else RESOLUTION
                    with self.signing(second):
                        refused = self.run_command(led, "recover", kind, "--actor", self.human(), code=1)
                        self.assertIn(f"--head {kept.commit}", refused.replace("\n", " "))
                        said = self.recovered(led, kind, "--head", kept.commit,
                                              *(["--lost", bad.digest] if what == "no set" else []))
                    self.assertIn(f"the replica has a faulty entry: 2 {bad.digest}", said)
                    self.assertIn("obs", said.split(f"faulty entry: 2 {bad.digest}")[1].splitlines()[0])
                    self.assertEqual(self.FAULTY in said, held or what == "no set")
                    self.assertEqual(self.UNDONE in said, True)
                    self.assertIn('"KEY_LIFECYCLE"' if what != "no set" else f'"{CHANGE}"', said)
                    self.assertEqual(f"Entry 2 {bad.digest} names witnesses or heads that cannot be read. A copy of this "
                                     "ledger may still be current there. You state that none continues it, except for the "
                                     "entries this record abandons." in said, what == "no set")
                    self.assertEqual(UNREADABLE in said, what == "no set")

    def test_a_fault_in_another_copy(self) -> None:
        """In place, and only a checkpoint leads to that copy: the fault and its sentences are shown all the same."""

        led = self.ledger()
        self.grown(led)
        there = self.second(led)
        change = self.fault(there, there.changing(there.witnesses(led.cls, "b")), *self.all(led), *self.ids(led, "b"))
        self.at_hand(led, there)
        led.forget_mark()
        said = self.recovered(led, LOSS)
        self.assertRegex(said, f"another copy has a faulty entry: 2 {change.digest}, .*obs")
        for sentence in (self.FAULTY, self.UNDONE):
            self.assertIn(sentence, said)
        self.assertNotIn("stays in force", said)

    def test_a_change_whose_set_stays_in_force(self) -> None:
        """An older copy goes on over an admitted change: the set it named is the one in force after the record. Only
        where another entry's effect is undone is the sentence said, and then what stays is said too."""

        for more in (False, True):
            with self.subTest(more=more):
                led = self.ledger()
                led.read()
                older = self.second(led)
                if more:
                    self.registered(led)
                position = led.admit(led.redesignation(led.witnesses(led.cls, "b")))
                led.read()
                change = led.chain().entries[position]
                self.at_hand(older, led)
                said = self.recovered(older, LOSS)
                self.assertEqual({w.id[0] for w in lineage_witnesses(older.chain())},
                                 {"a", "b"})
                self.assertEqual(self.UNDONE in said, more)
                self.assertEqual(f"The witness set of entry {position} {change.digest} stays in force." in said, more)

    def test_what_is_stated_of_which(self) -> None:
        """Each statement beside what it is made of: the sets that are marked, and the entries that cannot be read."""

        led = self.ledger()
        kept = self.grown(led)
        change = self.fault(led, led.changing(led.witnesses(led.cls, "b")))
        bad = self.fault(led, Evidence.broken(self, led.changing(led.witnesses(led.cls, "c")), {}))
        led.silence(*self.ids(led, "b"))
        said = self.recovered(led, LOSS, "--head", kept.commit, "--lost", change.digest, "--lost", bad.digest)
        self.assertIn(f"\nYou state, of every set marked STATED LOST: {LOST}\n", said)
        self.assertIn(f"\nYou state: {UNREADABLE}\n", said)

    def test_a_kind_that_is_no_text(self) -> None:
        for kind in (5, ["x"]):
            with self.subTest(kind=kind):
                led = self.ledger()
                kept = self.grown(led)
                bad = self.fault(led, with_id({**led.register(), "kind": kind}))
                said = self.recovered(led, LOSS, "--head", kept.commit)
                self.assertIn(f"  2 {bad.digest} {json.dumps(kind)}: this is no kind. The entry may have changed the "
                              "witness set, so it and every later one there count as possibly admitted.\n", said)

    def test_nothing_of_it_without_a_fault(self) -> None:
        led = self.ledger()
        _, _, source = self.forked(led, [])
        led.forget_mark()
        said = self.recovered(led, RESOLUTION, "--from", source)
        for sentence in (self.FAULTY, "faulty entry", "cannot be read"):
            self.assertNotIn(sentence, said)

    def test_a_restore_over_a_damaged_copy(self) -> None:
        led = self.ledger()
        self.grown(led)
        source, tip = self.clone(led), led.ref
        self.damaged(led, 1)
        self.run_command(led, "restore", "--from", source)
        self.assertEqual((led.ref, led.state()), (tip, "QUALIFIED"))


# -- beside a witness's file that cannot be read whole (Phase H H7R3) ---------------------------------------------------


class Unjudged(Halts, h7c.Fixture):
    """What lies from the fault on names the set ``b``, so ``b`` is asked (HR29); and while a witness that is asked has a
    file that cannot be read whole, no recovery kind is prepared, admitted or completed, whatever the human states, and no
    step back is named: only the file and the way on (H7R3). Once it is readable, each goes on as without it."""

    #: each kind of file, at the set in force and at the one that only a faulty entry names
    FILES = tuple((name, w) for name in ("checkpoint", "statement") for w in ("a0", "b0"))

    def bad(self, led: Ledger, name: str, w: str) -> str:
        """``w`` has a ``name`` that cannot be read whole: what every refusal says of it."""

        if name == "statement":
            self.path, cause = self.padded(led, h7c.MIB, w), h7c.LARGE
        else:
            self.path, cause = self.folder(led, w) / ("9" * 12 + "-x.json"), h7c.DENIED
            self.path.write_bytes(b"{}")
            self.path.chmod(0)
        return self.lost_word(led, self.path, cause, w)

    @contextlib.contextmanager
    def refused_for(self, led: Ledger, said: str, why: str = ""):
        with self.refusing(led, why, AdmissionHalted) as caught:
            yield
        for part in (said, h7c.WAY_ON):
            self.assertIn(part, str(caught.exception))
        self.assertNotIn("ssds admission recover", str(caught.exception))

    @each()
    def test_the_way_back(self, led: Ledger) -> None:
        for name, w in self.FILES:
            with self.subTest(file=name, at=w):
                led = self.ledger(led.cls)
                kept = self.grown(led)
                self.fault(led)
                change = self.fault(led, led.changing(led.witnesses(led.cls, "b")))  # after the fault, not at it
                prepared = self.prepared(led, RESOLUTION, head=kept.commit)
                said = self.bad(led, name, w)
                self.assertEqual(led.state(), "INTEGRITY_HALT", "a halt comes before a statement that is not judged")
                with self.refusing(led, "INTEGRITY_HALT"):
                    led.ordinary()
                with self.refused_for(led, said, "is halted from entry 2 on" if w == "b0" else ""):
                    self.prepared(led, RESOLUTION)
                for kind, lost in ((RESOLUTION, []), (LOSS, []), (LOSS, [change.digest])):
                    with self.refused_for(led, said):
                        self.prepared(led, kind, head=kept.commit, lost=lost)
                with self.refused_for(led, said):
                    self.admitted(led, prepared)
                self.path.unlink()
                with self.unmoved(led, f"is halted from entry 2 on.*recover {RESOLUTION} .*--head {kept.commit}"):
                    self.prepared(led, RESOLUTION)
                self.assertEqual(self.admitted(led, prepared), 2)
                self.goes_on(led)

    @each()
    def test_the_completion_after_a_kill(self, led: Ledger) -> None:
        """Killed once the ref has moved: a start writes nothing, and the next one with the file away completes it. A
        resolution over a change nobody holds, and a loss over one that both sets hold."""

        for held in (False, True):
            for name, w in self.FILES:
                with self.subTest(held=held, file=name, at=w):
                    led = self.ledger(led.cls)
                    kept, stale = self.grown(led), self.second(led)
                    both = self.ids(led, "a") + self.ids(led, "b")
                    self.fault(led, led.changing(led.witnesses(led.cls, "b")), *(both if held else ()))
                    prepared = self.prepared(led, LOSS if held else RESOLUTION, head=kept.commit)
                    self.assertEqual(self.stages(prepared), "ba")
                    with Moves(1)(), self.assertRaises(Killed):
                        self.admitted(led, prepared)
                    self.assertEqual((led.chain().entries[-1].position, led.holders(2)), (2, []))
                    said = self.bad(led, name, w)
                    with self.refused_for(led, said):
                        led.admission().held_head()
                    self.assertEqual(led.holders(2), [])
                    self.path.unlink()
                    led.admission().held_head()
                    self.assertEqual((led.read().state, led.read().head, self.holds(led, "b")),
                                     ("QUALIFIED", 2, self.ids(led, "b")))
                    self.goes_on(led, stale)

    @each()
    def test_from_a_source(self, led: Ledger) -> None:
        """The faulty entry that names ``b`` is the replica's, or the source's own beyond the entry that is chosen."""

        for theirs in (False, True):
            for name, w in self.FILES:
                with self.subTest(theirs=theirs, file=name, at=w):
                    led = self.ledger(led.cls)
                    kept = self.grown(led)
                    y = self.grow(led)
                    if theirs:
                        self.fault(led, led.changing(led.witnesses(led.cls, "b")))
                    source = self.clone(led)
                    led.move(kept.commit)
                    if theirs:
                        led.append()
                    else:
                        self.fault(led, led.changing(led.witnesses(led.cls, "b")))
                    prepared = self.prepared(led, RESOLUTION, source, y.commit)
                    self.assertEqual(self.stages(prepared), "ba")
                    said = self.bad(led, name, w)
                    for kind in (RESOLUTION, LOSS):
                        with self.refused_for(led, said):
                            self.prepared(led, kind, source, y.commit)
                    with self.refused_for(led, said):
                        self.admitted(led, prepared)
                    self.path.unlink()
                    with Moves(1)(), self.assertRaises(Killed):
                        self.admitted(led, prepared)
                    self.assertEqual((led.read().head, led.read().provisional), (2, 3))
                    said = self.bad(led, name, w)
                    with self.refused_for(led, said):
                        led.admission().held_head()
                    self.path.unlink()
                    led.admission().held_head()
                    self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 3))
                    self.goes_on(led)


for _name in [n for n in dir(h1c.Commands) if n.startswith("test_")]:
    setattr(Told, _name, None)  # part H1c's own tests run in their module
    setattr(Unjudged, _name, None)


# -- R116 ------------------------------------------------------------------------------------------------------------------


class CorruptEntry(l7c.Corrupt):
    """A sound entry whose retained content is corrupt: no reader halts there, and a recovery is halted all the same."""

    def plain(self) -> Admission:
        return Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)

    def test_a_step_back(self) -> None:
        for more in (False, True):  # its fault alone, then before one that a reader halts at
            with self.subTest(more=more):
                entries = self.entries()
                last, kept = entries[-1], entries[self.m - 1]
                if more:
                    key = host_key(self.home, "demo")
                    append_entry(self.ledger, entry("demo", last.position + 1, last.digest, key, obs=5, lifecycle=record(
                        "KEY_LIFECYCLE", target=None, actor=self.human(), fields={
                            "action": "REGISTER", "key": self.issuer_at("second").trust_root()})), key, last.commit)
                with self.assertRaisesRegex(AdmissionHalted, "INTEGRITY_HALT|is halted from"):
                    self.plain().prepare_recovery(LOSS, self.human())
                prepared = self.plain().prepare_recovery(LOSS, self.human(), Source(None, kept.commit))
                self.assertEqual([a["position"] for a in prepared.showing["abandoned"]],
                                 [e.position for e in read_chain(self.ledger, "demo").entries[self.m:]])
                self.assertEqual(prepared.showing["faults"][0]["position"], self.m)
        with killed_after(0), self.assertRaises(Killed):
            self.plain().admit_lifecycle(prepared.record, sshsig(self.private, prepared.message), None,
                                         source=prepared.source)
        self.assertEqual(len(self.entries()), self.m + 1)
        self.plain().held_head()  # the start reads the side it left again, and that fault with it
        self.assertEqual(self.home.high_water("demo").get().position, self.m)
        self.assertEqual(self.entries()[-1].lifecycle["kind"], LOSS)

    def test_in_another_copy(self) -> None:
        """Only a checkpoint leads to the chain with the corrupt entry, on which a change of the witnesses follows: the
        answer is the one that chain itself is given."""

        entries, key = self.entries(), host_key(self.home, "demo")
        last, kept = entries[-1], entries[self.m - 1]
        (self.root / "w2" / "demo").mkdir(parents=True)
        model = {**entries[0].lifecycle["fields"]["witnesses"], "witnesses": [
            {"id": "w2", "kind": "FILE", "location": str(self.root / "w2")}]}
        change = append_entry(self.ledger, entry("demo", last.position + 1, last.digest, key, lifecycle=record(
            CHANGE, target=None, actor=self.human(), fields={"witnesses": model, "continues_from": last.digest})), key,
            last.commit)
        checkpoint = replace(change.checkpoint, notice=Notice.of(self.entries()[-1]))
        for root in (self.home.witness_root, self.root / "w2"):
            write_checkpoint(FileWitness(root), checkpoint)
        own = self.plain().prepare_recovery(LOSS, self.human(), Source(None, kept.commit)).showing
        git(self.ledger, "update-ref", ledger_ref("demo"), kept.commit)
        self.home.high_water("demo").path.unlink(missing_ok=True)
        prepared = self.plain().prepare_recovery(LOSS, self.human())
        for name in ("abandoned", "changes", "sets"):
            self.assertEqual(prepared.showing[name], own[name], name)
        self.assertEqual([c["judged"] for c in own["changes"]], ["FROM_A_FAULTY_ENTRY_ON"])
        self.assertEqual([(f["of"], f["position"], f["reasons"]) for f in prepared.showing["faults"]],
                         [("another copy", self.m, ["a corrupt entry (R116)"])])


for _name in [n for n in dir(l7c.Corrupt) if n.startswith("test_")]:
    setattr(CorruptEntry, _name, None)  # step L7c's own tests run in their module


# -- random histories ------------------------------------------------------------------------------------------------------


class Walks(Halts):
    MOVES = ("grow", "grow", "bare", "fault", "fault", "change", "copy", "kill", "start", "recover", "recover", "restore")

    def walk(self, cls: str, seed: int) -> int:
        """Two homes, and moves at random, faulty entries among them: at most one current version after every one, and
        none that a record of it, or of another home's current chain, abandons."""

        pick, led = random.Random(seed), self.ledger(cls)
        led.read()
        homes, sets, done = [led, self.second(led)], iter("bcdefghij"), 0
        for _ in range(14):
            home, move = pick.choice(homes), pick.choice(self.MOVES)
            before = home.ref
            chain = home.chain()
            with contextlib.suppress(AdmissionHalted, EntryInvalid, Killed, StopIteration):
                if move == "grow":
                    home.ordinary()
                elif move in ("bare", "fault") and len(chain.entries) < 9:
                    home.append() if move == "bare" else self.fault(home, None, *pick.sample(
                        self.all(home), pick.randrange(len(self.all(home)) + 1)))
                elif move == "change":
                    home.admit(home.redesignation(home.witnesses(cls, next(sets))))
                elif move == "copy":
                    homes[homes.index(home)] = home = self.second(pick.choice(homes))
                elif move == "start":
                    self.start(home)
                elif move == "restore":
                    home.admission().restore(Source(self.clone(pick.choice(homes), f"copy-{pick.random()}")))
                elif move in ("recover", "kill"):
                    head = chain.entries[pick.randrange(len(chain.entries))].commit if pick.random() < .3 else None
                    if head is None and chain.halt is not None:
                        head = chain.entries[chain.halt - 1].commit
                    for kind in (LOSS, RESOLUTION):
                        with contextlib.suppress(AdmissionHalted, EntryInvalid):
                            prepared = self.prepared(home, kind, head=head)
                            with Moves(pick.randrange(5) if move == "kill" else None)():
                                self.admitted(home, prepared)
                            done += 1
                            break
            found = self.current(*homes)
            named = {a["digest"] for h in homes for e in h.chain().entries[: h.chain().readable_through + 1]
                     if (h.chain().entries[-1].position, h.chain().entries[-1].digest) in found and e.lifecycle
                     for a in (e.lifecycle["fields"].get("abandoned") or [])}
            self.assertFalse(named & {d for _, d in found}, (seed, move, before))
        return done

    def test_random_walks(self) -> None:
        done = 0
        for seed in range(24):
            for cls in ("LOCAL_TRUST", "TEAM"):
                with self.subTest(cls, seed=seed):
                    done += self.walk(cls, seed)
        self.assertGreater(done, 10, "recoveries were admitted on the way")
