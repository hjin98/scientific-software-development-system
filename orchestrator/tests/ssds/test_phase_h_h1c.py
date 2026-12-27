"""Phase H step H1c (plan §3.2, readings HR13 to HR16; findings F47, S-9): the ledger continues from another copy of it,
by a restore where that abandons nothing and by a signed record where it does, through three operator commands. Every
claim is tested at the real owner, on fixture ledgers and real clones of them; expected values are the readings'."""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission import engine
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid, RetirementRefused, Source
from ssds.admission.genesis import host_key
from ssds.admission.loss import NO_RETIREMENT_SHOWN, in_force
from ssds.content.git import GitReadError, commit_parents, read_tree
from ssds.ledger import append, qualification
from ssds.ledger.append import append_entry, create_ledger_repository, import_commits, write_checkpoint
from ssds.ledger.qualification import FileWitness, HighWaterMark
from ssds.ledger.read import human_key_id, ledger_ref, read_chain

from ._fixtures import approve, commit, entry, git, human_key, plant_mark, record, sshsig
from . import test_gate_lift_l7c as l7c
from .test_phase_h_h1b import QUORUMS, Fixture as Base, Killed, Ledger, each, killed_after

RESOLUTION, LOSS = "FORK_RESOLUTION", "LEDGER_LOSS"


class Fixture(Base):
    """A ledger, its replica put back or forked, and a source to continue from."""

    def clone(self, led: Ledger, name: str = "copy") -> Path:
        to = self.root / f"{led.name}-{name}.git"
        git(self.root, "clone", "--quiet", "--mirror", str(led.repository), str(to))
        return to

    def grow(self, led: Ledger, *ws: str, rec: dict | None = None):
        """One more entry, held by ``ws`` (every witness in force by default)."""

        appended = led.append(rec)
        led.hold(appended, *ws)
        return appended

    def all(self, led: Ledger) -> list[str]:
        return [w["id"] for w in led.model["witnesses"]]

    def forked(self, led: Ledger, mine: list[str], theirs: list[str] | None = None):
        """The replica's own entry ``x`` after genesis, held by ``mine``; the source's ``y`` at the same position, held by
        ``theirs`` (default a quorum); and the source."""

        led.read()
        y = self.grow(led, *(theirs or self.all(led)[: led.model["q_a"]]))
        source = self.clone(led)
        led.rewind()
        x = led.append()
        if mine:
            led.hold(x, *mine)
        self.assertNotEqual(x.digest, y.digest)
        return x, y, source

    def kinds(self, led: Ledger) -> list[str]:
        return [e.lifecycle["kind"] for e in led.chain().entries]

    def evidence(self, led: Ledger):
        """The ref, the mark and everything the witnesses hold."""

        return led.ref, self.home.high_water(led.name).get(), {
            str(p): p.read_bytes() for folder in led.folders.values() if folder.is_dir()
            for p in sorted(folder.rglob("*")) if p.is_file()}

    @contextlib.contextmanager
    def unmoved(self, led: Ledger, why: str = "", error=AdmissionHalted):
        """What runs here is refused and changes nothing."""

        before = self.evidence(led)
        with self.assertRaisesRegex(error, why) as caught:
            yield caught
        self.assertEqual(self.evidence(led), before)

    def works(self, led: Ledger) -> None:
        """One ordinary request is admitted, and the ledger qualifies at it."""

        position = led.ordinary()
        held = led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", position, None))

    def recover(self, led: Ledger, kind: str, source: Path | None = None, head: str | None = None,
                between=lambda: None, **kw) -> int:
        """Prepared, signed and admitted, each by an Admission of its own; ``between`` runs before the admission."""

        prepared = self.prepared(led, kind, source, head, **kw)
        between()
        return self.admitted(led, prepared)

    def prepared(self, led: Ledger, kind: str, source: Path | None = None, head: str | None = None, **kw):
        """``head`` without a ``source`` is a step back (HR25)."""

        named = None if source is None and head is None else Source(source, head)
        return led.admission().prepare_recovery(kind, self.human(), named, **kw)

    def admitted(self, led: Ledger, prepared) -> int:
        self.last = led.admission()
        return self.last.admit_lifecycle(prepared.record, sshsig(self.private, prepared.message), None,
                                         objects={} if prepared.scope is None else {"scope": prepared.scope},
                                         source=prepared.source)

    def continued(self, led: Ledger, position: int, y, x) -> None:
        """The ledger reads current at the record after ``y``; the abandoned ``x`` is reachable from its only ref."""

        chain, held = led.chain(), led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", position, None))
        self.assertEqual((chain.entries[position - 1].digest, len(chain.entries)), (y.digest, position + 1))
        self.assertEqual(chain.entries[position].parents, (y.commit, x.commit))
        self.assertIn(x.commit, git(led.repository, "rev-list", ledger_ref(led.name)).split())


# -- HR13: a restore ---------------------------------------------------------------------------------------------------


class Restores(Fixture):
    def rewound(self, led: Ledger, where: str) -> tuple[Path, str | None, str]:
        """Two held entries the replica lost, and where they still are."""

        self.grow(led), self.grow(led)
        led.read()
        tip = led.ref
        source = led.repository if where == "own" else self.clone(led)
        if where == "rewound clone":
            git(source, "update-ref", ledger_ref(led.name), f"{tip}~2")
        led.rewind(2)
        self.assertEqual(led.state(), "ROLLBACK")
        return source, None if where == "clone" else tip, tip

    @each()
    def test_a_plain_rewind_from_each_kind_of_source(self, led: Ledger) -> None:
        for n, where in enumerate(("clone", "rewound clone", "own")):
            with self.subTest(source=where):
                led = self.ledger(led.cls)
                source, head, tip = self.rewound(led, where)
                witnesses = self.evidence(led)[2]
                report = led.admission().restore(Source(source, head))
                self.assertEqual((led.ref, report["restored"]["commit"], report["gained"], report["dropped"]),
                                 (tip, tip, 2, []))
                self.assertEqual((report["state"], report["head"], report["provisional"]), ("QUALIFIED", 2, None))
                self.assertEqual(self.evidence(led)[2], witnesses, "a restore writes no checkpoint")
                self.works(led)

    @each()
    def test_a_replica_behind_an_admitted_redesignation(self, led: Ledger) -> None:
        led.read()
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        source = self.clone(led)
        led.rewind()
        self.assertEqual(led.state(), "ROLLBACK")
        self.assertEqual(led.admission().restore(Source(source))["state"], "QUALIFIED")
        self.works(led)

    @each()
    def test_over_an_admitted_change_whose_new_witnesses_are_lost(self, led: Ledger) -> None:
        """Only the mark, beyond the replica's end, still shows that the change was admitted. The restored change reads
        provisional, as it does where nothing was rewound, and the next start brings it to the new witnesses."""

        led.read()
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        led.read()
        source = self.clone(led)
        led.rewind()
        led.empty(*[s.id for s in led.folders if s.id.startswith("b")])
        report = led.admission().restore(Source(source))
        self.assertEqual((report["restored"]["position"], report["head"], report["provisional"]), (1, 0, 1))
        led.admission().held_head()
        self.assertEqual(led.read().head, 1)
        self.works(led)

    @each(*QUORUMS)
    def test_a_suffix_only_some_witnesses_hold(self, led: Ledger) -> None:
        led.read()
        self.grow(led, "a0")
        before, source = led.state(), self.clone(led)
        led.rewind()
        self.assertEqual(led.state(), "ROLLBACK")
        self.assertEqual((led.admission().restore(Source(source))["state"], before), ("UNQUALIFIED", "UNQUALIFIED"))

    def lost(self, led: Ledger):
        """An admitted loss abandoned what a snapshot of the replica still holds; the source has the loss."""

        led.read()
        x = self.grow(led)
        led.read()
        snapshot = led.rewind()
        self.assertEqual(led.admit(led.loss()), 1)
        source = self.clone(led)
        led.move(snapshot)
        return x, source

    @each()
    def test_a_snapshot_from_before_an_admitted_loss(self, led: Ledger) -> None:
        x, source = self.lost(led)
        report = led.admission().restore(Source(source))
        self.assertEqual([d["commit"] for d in report["dropped"]], [x.commit], "what nothing refers to is printed")
        self.assertEqual((report["state"], report["head"]), ("QUALIFIED", 1))
        self.works(led)

    @each()
    def test_silent_witnesses_of_the_sources_record_never_make_a_restore(self, led: Ledger) -> None:
        """Were the record counted as admitted because nothing denies it, the source would drop what it abandons."""

        _, source = self.lost(led)
        led.forget_mark()
        led.silence(*self.all(led))
        with self.unmoved(led, "takes a LEDGER_LOSS"):
            led.admission().restore(Source(source))

    @each()
    def test_over_a_held_retirement(self, led: Ledger) -> None:
        """A restore is no recovery kind: the retirement's publication can then be finished (HR11)."""

        self.grow(led)
        led.read()
        with killed_after(0, "write_retirement"), self.assertRaises(Killed):
            led.admit(led.retirement())
        source = self.clone(led)
        led.rewind()
        self.assertEqual(led.admission().restore(Source(source))["restored"]["position"], 2)
        self.assertEqual(led.statements(), [])
        with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
            led.admission().held_head()
        self.assertEqual((led.statements(), led.state()), (self.all(led), "RETIRED"))

    def test_a_restore_that_would_drop_a_retirement(self) -> None:
        """An admitted loss abandoned it while its bytes were not at hand (C-RET, case (7)); a snapshot has it."""

        led = self.ledger("TEAM")
        led.read()
        lost, real = led.append(led.retirement()), engine.read_chain
        led.hold(lost, "a0")
        snapshot = led.rewind()

        def missing(repository, ledger_id, commit=None, **kw):
            if commit == lost.commit:
                raise engine.ChainRejected("missing")
            return real(repository, ledger_id, commit, **kw) if commit else real(repository, ledger_id, **kw)

        with mock.patch.object(engine, "read_chain", missing):
            led.admit(led.loss())
        source = self.clone(led)
        led.move(snapshot)
        with self.unmoved(led, "drop the retirement at 1"):
            led.admission().restore(Source(source))


class RestoreCrashes(Fixture):
    def setUp(self) -> None:
        super().setUp()
        self.led = self.ledger("TEAM")
        self.grow(self.led)
        self.led.read()
        self.tip, self.source = self.led.ref, self.clone(self.led)
        self.old = self.led.rewind() and self.led.ref

    def restore(self):
        return self.led.admission().restore(Source(self.source))

    def test_killed_before_the_swap(self) -> None:
        with mock.patch.object(engine, "restore_head", side_effect=Killed), self.assertRaises(Killed):
            self.restore()
        self.assertEqual((self.led.ref, self.led.state()), (self.old, "ROLLBACK"))
        self.assertEqual(self.restore()["state"], "QUALIFIED")

    def test_killed_after_the_swap(self) -> None:
        self.led.forget_mark()
        real = engine.restore_head

        def swapped(*args, **kw):
            real(*args, **kw)
            raise Killed

        with mock.patch.object(engine, "restore_head", swapped), self.assertRaises(Killed):
            self.restore()
        self.assertEqual((self.led.ref, self.led.state()), (self.tip, "QUALIFIED"))
        self.works(self.led)

    def moving(self, move):
        """``move`` runs once, just before the first swap."""

        real, done = engine.restore_head, []

        def call(*args, **kw):
            if not done:
                done.append(1)
                move()
            return real(*args, **kw)
        return mock.patch.object(engine, "restore_head", call)

    def test_a_lost_swap(self) -> None:
        other = self.led.append()
        self.led.move(self.old)
        with self.moving(lambda: self.led.move(other.commit)), self.assertRaisesRegex(AdmissionHalted, "moved from"):
            self.restore()
        self.assertEqual(self.led.ref, other.commit)

    def test_a_ledger_that_moved_during_the_import(self) -> None:
        other = self.led.append()
        self.led.move(self.old)
        with mock.patch.object(engine, "import_commits", lambda *a, **kw: self.led.move(other.commit)), \
                self.assertRaisesRegex(AdmissionHalted, "."):
            self.restore()
        self.assertEqual(self.led.ref, other.commit)

    def test_a_ledger_that_moved_along_the_source_during_the_import(self) -> None:
        """The swap is from the head first read, also where the new one would still abandon nothing."""

        genesis = self.led.ref
        self.led.move(self.tip)
        tip = self.grow(self.led)
        source = self.clone(self.led, "longer")
        self.led.move(genesis)
        real = engine.import_commits

        def moved(*args, **kw):
            real(*args, **kw)
            self.led.move(self.tip)

        with mock.patch.object(engine, "import_commits", moved), self.assertRaisesRegex(AdmissionHalted, "moved from"):
            self.led.admission().restore(Source(source))
        self.assertEqual(self.led.ref, self.tip)
        self.assertEqual(self.led.admission().restore(Source(source))["restored"]["commit"], tip.commit)

    def test_a_mark_that_moves_before_the_swap_is_judged_again(self) -> None:
        genesis, tip = self.led.chain().entries[0], read_chain(self.source, self.led.name).entries[-1]
        store = self.home.high_water(self.led.name)
        plant_mark(store, 0, genesis.digest)
        looks, real = [], Admission._compared
        with self.moving(lambda: plant_mark(store, tip.position, tip.digest)), \
                mock.patch.object(Admission, "_compared", lambda *a, **kw: looks.append(1) or real(*a, **kw)):
            self.assertEqual(self.restore()["state"], "QUALIFIED")
        self.assertEqual(len(looks), 3, "in place, once imported, and again")

    def test_the_process_that_moves_the_ref_holds_both_locks(self) -> None:
        held, real = {}, append._git

        def watched(repo, args, *a, locks=(), **kw):
            if args[0] == "update-ref":
                held[len(held)] = len(locks)
            return real(repo, args, *a, locks=locks, **kw)

        with mock.patch.object(append, "_git", watched):
            self.restore()
            x, y, source = self.forked(led := self.ledger("TEAM"), [])
            held.clear()
            self.recover(led, RESOLUTION, source)
        self.assertEqual(held, {0: 2})


class RestoreRefusals(Fixture):
    def regenerated(self, led: Ledger) -> Path:
        """A valid ledger of the same identifier whose genesis was approved apart from this one's."""

        body = {**led.genesis, "recorded_at": "2026-01-02T00:00:00Z", "provenance": None}
        repository = self.root / f"{led.name}-regenerated.git"
        create_ledger_repository(repository)
        import_commits(repository, self.product, [self.baseline])
        first = append_entry(repository, entry(led.name, 0, None, led.key, lifecycle=approve(engine.with_id(body), self.private)),
                             led.key, None, referenced=[self.baseline])
        append_entry(repository, entry(led.name, 1, first.digest, led.key, lifecycle=led.register(), obs=self.baseline),
                     led.key, first.commit)
        self.assertIsNone(read_chain(repository, led.name).halt)
        return repository

    @each()
    def test_a_source_that_is_none(self, led: Ledger) -> None:
        self.grow(led)
        led.read()
        source, tip = self.clone(led), led.rewind()
        other = self.ledger(led.cls)
        self.grow(other)
        empty = self.clone(led, "empty")
        git(empty, "update-ref", "-d", ledger_ref(led.name))
        foreign = self.clone(other, "foreign")
        git(foreign, "update-ref", ledger_ref(led.name), other.ref)
        for name, at, why in (
                ("a relative path", Source(Path("copy.git")), "not an absolute path"),
                ("no repository", Source(self.root / "nowhere"), "cannot be read"),
                ("no ledger ref", Source(empty), "holds no ledger ref"),
                ("another ledger", Source(foreign), "no readable genesis"),
                ("another genesis", Source(regenerated := self.regenerated(led)), "no readable genesis"),
                ("no entry commit", Source(source, self.baseline), "cannot be read"),
                ("no commit identity", Source(source, "HEAD"), "no entry commit"),
                ("the replica itself", Source(led.repository), "no entry this replica lacks"),
                ("an entry both have", Source(source, led.ref), "no entry this replica lacks")):
            with self.subTest(name):
                for call in (lambda a: a.restore(at), lambda a: a.prepare_recovery(LOSS, self.human(), at)):
                    with self.unmoved(led, why):
                        call(led.admission())
        with mock.patch.object(Admission, "_pinned", return_value=None), self.unmoved(led, "begins with another genesis"):
            led.admission().restore(Source(regenerated))  # a home that pinned none compares the two chains
        self.assertEqual(led.admission().restore(Source(empty, tip))["state"], "QUALIFIED", "a named entry needs no ref")

    @each()
    def test_a_replica_with_no_chain(self, led: Ledger) -> None:
        self.grow(led)
        source = self.clone(led)
        git(led.repository, "update-ref", "-d", ledger_ref(led.name))
        for call in (lambda a: a.restore(Source(source)), lambda a: a.prepare_recovery(LOSS, self.human(), Source(source))):
            with self.assertRaisesRegex(AdmissionHalted, "readable genesis"):
                call(led.admission())

    @each()
    def test_a_halted_or_unreadable_entry_on_either_side(self, led: Ledger) -> None:
        led.read()
        genesis = led.ref
        good = self.grow(led)
        for schema in (1, 99):  # a content violation, and a schema version this reader does not know
            last = led.chain().entries[-1]
            body = entry(led.name, last.position + 1, last.digest, led.key, obs=None)
            body["schema"] = schema
            bad = append_entry(led.repository, body, led.key, last.commit)
            chain = led.chain()
            self.assertEqual((chain.halt, chain.unreadable), (2, None) if schema == 1 else (None, 2))
            source = self.clone(led, f"bad{schema}")
            led.move(genesis)
            halted = schema == 1  # it leaves something behind, so it is no restore (Phase H part H2b, HR28)
            for name, at, why in (
                    ("the source's end", Source(source), "is halted from entry 2 on.*--head"),
                    ("beyond the chosen entry", Source(source, good.commit), "abandons 1 head")):
                with self.subTest(name, schema=schema), self.unmoved(led, why if halted else "halted or unreadable from 2"):
                    led.admission().restore(at)
            other = self.grow(led)
            fine = self.clone(led, f"fine{schema}")
            led.move(bad.commit)
            with self.subTest("the replica", schema=schema), \
                    self.unmoved(led, "abandons 2 head" if halted else "halted or unreadable from 2"):
                led.admission().restore(Source(fine))
            led.move(good.commit)
            led.at("a0").directory(led.name).joinpath(f"{1:012d}-{other.digest[7:]}.json").unlink(missing_ok=True)

    @each()
    def test_a_qualified_replica_and_nothing_observed_beyond_it(self, led: Ledger) -> None:
        self.grow(led)
        led.read()
        led.append()
        source = self.clone(led)
        led.rewind()
        with self.unmoved(led, "QUALIFIED: no RESTORE"):
            led.admission().restore(Source(source))

    @each()
    def test_a_replica_that_reads_qualified_takes_no_loss(self, led: Ledger) -> None:
        """The other side's entry was admitted and its witnesses are gone: nothing read says the replica is not current."""

        x, y, source = self.forked(led, self.all(led))
        for w in self.all(led):
            led.at(w).directory(led.name).joinpath(f"{1:012d}-{y.digest[7:]}.json").unlink(missing_ok=True)
        self.assertEqual(led.state(), "QUALIFIED")
        for kind in (LOSS, RESOLUTION):
            with self.unmoved(led, "QUALIFIED: no LEDGER_LOSS"):
                self.prepared(led, kind, source)

    @each()
    def test_a_source_with_an_entry_the_replicas_admitted_record_abandons(self, led: Ledger) -> None:
        """Abandoned entries are never merged (§23.8)."""

        led.read()
        self.grow(led)
        led.read()
        source = self.clone(led)
        led.rewind()
        led.admit(led.loss())
        self.grow(led, self.all(led)[0])  # so that a quorum class does not read QUALIFIED at the loss
        for call in (lambda a: a.restore(Source(source)), lambda a: a.prepare_recovery(LOSS, self.human(), Source(source))):
            with self.unmoved(led, "never merged"):
                call(led.admission())

    @each()
    def test_a_copied_entry_under_another_commit(self, led: Ledger) -> None:
        """The entry's own bytes and signature, on a commit this ledger never had: what it retains is not proved."""

        led.read()
        real = self.grow(led)
        source, tip = self.clone(led), led.rewind()
        commit = git(source, "commit-tree", f"{tip}^{{tree}}", "-p", led.ref, "-p", self.baseline, "-m", "another")
        self.assertNotEqual(commit, real.commit)
        with self.unmoved(led, "under another commit"):
            led.admission().restore(Source(source, commit))


class WitnessChanges(Fixture):
    """HR25: a side may differ by a change of the witness set. Until part H1d-2, HR16 refused each of these."""

    @each()
    def test_an_open_change_in_the_source(self, led: Ledger) -> None:
        """No record follows it, for nothing shows it admitted; a restore brings it back, and the next start completes
        it."""

        led.read()
        change = led.append(led.changing(led.witnesses(led.cls, "b")))
        source = self.clone(led)
        led.rewind()
        led.stray(self.all(led)[0])
        kind = LOSS if led.cls == "LOCAL_TRUST" else RESOLUTION  # one witness of several admits nothing
        with self.unmoved(led, f"takes a {kind}"):
            led.admission().restore(Source(source))
        with self.unmoved(led, "is not shown admitted: no record follows it"):
            self.prepared(led, kind, source)
        led = self.ledger(led.cls)
        led.read()
        change = led.append(led.changing(led.witnesses(led.cls, "b")))
        led.hold(change, self.all(led)[0])
        source = self.clone(led)
        led.rewind()
        self.assertEqual(led.admission().restore(Source(source))["restored"]["digest"], change.digest)
        self.assertNotEqual((led.state(), led.read().head), ("QUALIFIED", 1))
        led.admission().held_head()
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))
        self.works(led)

    @each()
    def test_a_change_only_the_replica_has(self, led: Ledger) -> None:
        """It never took effect; the sets it names must hold the record all the same."""

        led.read()
        y = self.grow(led, *self.all(led)[: led.model["q_a"]])
        source = self.clone(led)
        led.rewind()
        change = led.append(led.changing(led.witnesses(led.cls, "b")))
        with self.unmoved(led, "takes a FORK_RESOLUTION"):
            led.admission().restore(Source(source))
        with self.unmoved(led, "not a LEDGER_LOSS"):
            self.prepared(led, LOSS, source)
        prepared = self.prepared(led, RESOLUTION, source)
        self.assertEqual([s["witnesses"]["witnesses"][0]["id"] for s in prepared.showing["sets"] if s["stage"]],
                         ["b0", "a0"], "it must hold it, and is not only offered it")
        self.continued(led, self.admitted(led, prepared), y, change)
        self.assertEqual(led.holders(2), sorted([*self.all(led), *(f"b{i}" for i in range(led.model["N"]))]))
        self.works(led)

    @each()
    def test_an_open_change_both_have(self, led: Ledger) -> None:
        led.read()
        led.append(led.changing(led.witnesses(led.cls, "b")))
        self.grow(led, self.all(led)[0])
        source = self.clone(led)
        led.rewind()
        led.append()
        with self.unmoved(led, "takes a FORK_RESOLUTION"):
            led.admission().restore(Source(source))
        with self.unmoved(led, "is not shown admitted: no record follows it"):
            self.prepared(led, RESOLUTION, source)

    @each()
    def test_a_record_over_a_change_only_the_source_has(self, led: Ledger) -> None:
        led.read()
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        change, source = led.chain().entries[1], self.clone(led)
        led.rewind()
        x = led.append()
        with self.unmoved(led, "not a LEDGER_LOSS"):
            self.prepared(led, LOSS, source)
        self.continued(led, self.recover(led, RESOLUTION, source), change, x)
        self.works(led)

    @each()
    def test_a_loss_on_another_side_that_changes_the_witness_set(self, led: Ledger) -> None:
        first = self.all(led)[0]
        x, y, source = self.forked(led, [first], self.all(led)[: led.model["q_a"]])
        if led.cls != "LOCAL_TRUST":
            led.silence(self.all(led)[-1])
        new = led.witnesses(led.cls, "b")
        self.continued(led, self.recover(led, LOSS, source, witnesses=new), y, x)
        self.assertEqual(in_force(led.chain()).to_json(), new)
        self.works(led)

    def test_an_entry_one_of_three_witnesses_holds_after_a_replacement_that_kept_two(self) -> None:
        led = self.ledger("TEAM")
        led.read()
        new = led.witnesses("TEAM", "b")
        new["witnesses"] = led.model["witnesses"][1:] + new["witnesses"][:1]
        change = led.append(led.changing(new))  # no gate admits such a set since Phase H HR19: an older chain has it
        led.hold(change), led.hold(change, "b0")
        led.read()
        y = self.grow(led, "a2", "b0")
        source = self.clone(led)
        led.rewind()
        x = led.append()
        led.hold(x, "a1")
        self.continued(led, self.recover(led, RESOLUTION, source), y, x)
        self.works(led)


class Abandoned(Fixture):
    """What an admitted record names is abandoned with the entries before it on its side (HR13)."""

    def over(self, led: Ledger, *ws: str):
        """``e1``, held by nobody, and ``e2`` over it, whose checkpoint settles both; a snapshot; the replica put back
        and a loss that names ``e2`` alone."""

        led.read()
        e1, e2 = led.append(), self.grow(led, *ws)
        led.read()
        snapshot = led.rewind(2)
        loss = led.loss()
        self.assertEqual([a["digest"] for a in loss["fields"]["abandoned"]], [e2.digest])
        led.admit(loss)
        return e1, e2, snapshot

    @each()
    def test_a_snapshot_from_before_a_loss_that_named_only_its_last_entry(self, led: Ledger) -> None:
        _, _, snapshot = self.over(led)
        source = self.clone(led)
        led.move(snapshot)
        for kind in (RESOLUTION, LOSS):
            with self.unmoved(led, "abandons nothing"):
                self.prepared(led, kind, source)
        report = led.admission().restore(Source(source))
        self.assertEqual((len(report["dropped"]), report["state"], report["head"]), (2, "QUALIFIED", 1))
        self.works(led)

    @each()
    def test_the_same_when_the_loss_knew_it_from_the_mark_alone(self, led: Ledger) -> None:
        """An admitted entry whose checkpoints are lost must not be called never admitted."""

        led.read()
        self.grow(led), self.grow(led)
        led.read()
        snapshot = led.rewind(2)
        led.empty(*self.all(led))
        led.admit(led.loss())
        source = self.clone(led)
        led.move(snapshot)
        with self.unmoved(led, "abandons nothing"):
            self.prepared(led, RESOLUTION, source)
        self.assertEqual(led.admission().restore(Source(source))["state"], "QUALIFIED")

    @each(*QUORUMS)
    def test_an_earlier_entry_a_witness_shows_after_all(self, led: Ledger) -> None:
        """It was not named, and the ledger is no longer current while a witness holds it: it stays in evidence."""

        led.read()
        e1 = self.grow(led, "a0")
        self.grow(led, *self.all(led)[1:])
        led.read()
        snapshot = led.rewind(2)
        led.silence("a0")
        led.admit(led.loss())
        source = self.clone(led)
        led.move(snapshot)
        led.answer("a0")
        with self.unmoved(led, "abandons 1 head.* LEDGER_LOSS"):
            led.admission().restore(Source(source))
        self.assertEqual([a["digest"] for a in self.prepared(led, LOSS, source).record["fields"]["abandoned"]], [e1.digest])

    @each(*QUORUMS)
    def test_a_snapshot_from_before_an_admitted_resolution(self, led: Ledger) -> None:
        led.read()
        led.append()
        led.hold(led.append(), "a0")
        snapshot = led.rewind(2)
        led.admit(led.resolution())
        source = self.clone(led)
        led.move(snapshot)
        led.silence("a1", "a2")
        with self.unmoved(led):  # what was not named is not proved never admitted while witnesses are silent
            led.admission().restore(Source(source))
        led.answer("a1", "a2")
        self.assertEqual(led.admission().restore(Source(source))["state"], "QUALIFIED")

    def trimmed(self, led: Ledger):
        """The snapshot ends at ``e1``, and nothing at hand holds ``e2``'s bytes any more."""

        led.read()
        e1 = led.append()
        early = self.clone(led, "early")
        self.grow(led)
        led.read()
        led.rewind(2)
        led.admit(led.loss())
        git(led.repository, "prune", "--expire=now")
        return e1, early

    @each()
    def test_an_entry_the_abandoned_head_may_lie_over(self, led: Ledger) -> None:
        """Nothing proves that it was never admitted: the head's own bytes are gone (HR13 *Statuses*)."""

        e1, early = self.trimmed(led)
        source = self.clone(led)
        git(led.repository, "fetch", "--quiet", str(early), e1.commit)
        led.move(e1.commit)
        with self.unmoved(led, "takes a LEDGER_LOSS, not a FORK_RESOLUTION"):
            self.prepared(led, RESOLUTION, source)
        self.assertEqual(self.prepared(led, LOSS, source).record["fields"]["abandoned"],
                         [{"position": 1, "digest": e1.digest, "status": "POSSIBLY_ADMITTED"}])

    @each(*QUORUMS)
    def test_a_stray_after_that_record_is_judged_as_any_other(self, led: Ledger) -> None:
        """The abandoned head lies beyond it, and cannot lie over it."""

        led.read()
        led.append(), led.append(), self.grow(led)
        led.read()
        led.rewind(3)
        led.admit(led.loss())
        git(led.repository, "prune", "--expire=now")
        led.stray("a0")
        self.assertEqual([a["status"] for a in led.resolution()["fields"]["abandoned"]], ["PROVED_NEVER_ADMITTED"])

    @each(*QUORUMS)
    def test_a_head_the_loss_called_possibly_admitted_still_covers_what_lies_under_it(self, led: Ledger) -> None:
        """One witness returns with both entries: more evidence does not make the earlier one proved never admitted."""

        led.read()
        e1 = self.grow(led)
        self.grow(led)
        led.read()
        snapshot = led.rewind(2)
        led.silence("a0")
        led.empty(*self.all(led)[1:])
        led.admit(led.loss())
        led.answer("a0")
        expected = [{"position": 1, "digest": e1.digest, "status": "POSSIBLY_ADMITTED"}]
        with self.unmoved(led, "", EntryInvalid):
            self.prepared(led, RESOLUTION)
        self.assertEqual(self.prepared(led, LOSS).record["fields"]["abandoned"], expected)
        source = self.clone(led)
        led.move(snapshot)
        with self.unmoved(led, "takes a LEDGER_LOSS, not a FORK_RESOLUTION"):
            self.prepared(led, RESOLUTION, source)
        self.assertEqual(self.recover(led, LOSS, source), 2)
        self.works(led)

    @each(*QUORUMS)
    def test_a_loss_on_another_chain_at_hand_still_speaks_of_what_it_names(self, led: Ledger) -> None:
        """The replica goes back to before that loss, and a second loss abandons the first. Then a witness returns with
        the entries the first one called possibly admitted."""

        led.read()
        start = led.ref
        e1, e2 = self.grow(led), self.grow(led)
        led.read()
        led.rewind(2)
        led.silence("a0")
        led.empty(*self.all(led)[1:])
        led.admit(led.loss())
        led.read()
        led.move(start)
        led.answer("a0")  # already back before the second loss is made, it labels them the same
        labels = {a["digest"]: a["status"] for a in self.prepared(led, LOSS).record["fields"]["abandoned"]}
        self.assertEqual([labels[e.digest] for e in (e1, e2)], ["POSSIBLY_ADMITTED"] * 2)
        led.silence("a0")
        self.recover(led, LOSS)
        led.answer("a0")
        with self.unmoved(led, "", EntryInvalid):
            self.prepared(led, RESOLUTION)
        self.assertEqual(self.prepared(led, LOSS).record["fields"]["abandoned"], [
            {"position": e.position, "digest": e.digest, "status": "POSSIBLY_ADMITTED"} for e in (e1, e2)])
        self.recover(led, LOSS)
        self.works(led)

    @each(*QUORUMS)
    def test_also_where_the_second_loss_chose_a_source(self, led: Ledger) -> None:
        led.read()
        start = led.ref
        e = self.grow(led)
        led.read()
        led.rewind()
        led.silence("a0")
        led.empty(*self.all(led)[1:])
        led.admit(led.loss())
        led.read()
        first = led.ref
        led.move(start)
        led.hold(led.append(), *self.all(led)[1:])
        source = self.clone(led)
        led.move(first)
        self.recover(led, LOSS, source)
        led.answer("a0")
        with self.unmoved(led, "", EntryInvalid):
            self.prepared(led, RESOLUTION)
        self.assertEqual(self.prepared(led, LOSS).record["fields"]["abandoned"],
                         [{"position": 1, "digest": e.digest, "status": "POSSIBLY_ADMITTED"}])

    def test_an_unadmitted_loss_on_another_chain_says_nothing(self) -> None:
        led = self.ledger("TEAM")
        led.read()
        e = led.append()
        held = led.rewind()
        led.append(record(LOSS, target=None, actor=self.human(), fields={
            "abandoned": [{"position": 1, "digest": e.digest, "status": "POSSIBLY_ADMITTED"}],
            "retained": {"position": 0, "digest": led.chain().entries[0].digest}, "report": e.digest,
            "controls": {"witnesses": led.model, "trust_roots": {}, "ruleset": {}}}))
        beside = [read_chain(led.repository, led.name, at) for at in (held, led.rewind())]
        self.assertEqual(led.admission().reading(led.chain(), beside=beside).status(1, e.digest), "PROVED_NEVER_ADMITTED")

    @each(*QUORUMS)
    def test_a_snapshot_with_a_record_the_sources_loss_abandoned(self, led: Ledger) -> None:
        """That record abandons an entry of the source. The source's own admitted loss abandons the record, which makes no
        difference, whoever answers (§23.8, *Limits*): a record known admitted counts as possibly admitted while one of
        its holders is silent, and one the loss called possibly admitted stays so. Either way out works."""

        for known in (False, True):
            with self.subTest(known=known):
                led = self.ledger(led.cls)
                led.read()
                start = led.ref
                x = led.append()
                led.hold(x, "a0")
                led.move(start)
                resolution = led.append(led.resolving(x))
                led.hold(resolution, *(self.all(led)[: led.model["q_a"]] if known else ["a1"]))
                snapshot = led.ref
                led.move(x.commit)
                if not known:
                    led.silence("a2")
                self.recover(led, LOSS)
                if not known:
                    led.answer("a2")
                led.read()
                newer, source = led.ref, self.clone(led)
                led.move(snapshot)
                for silent in (None, "a1"):
                    with self.subTest(silent=silent):
                        if silent:
                            led.silence(silent)
                        with self.unmoved(led, "never merged"):
                            led.admission().restore(Source(source))
                        with self.unmoved(led, "never merged"):
                            self.prepared(led, LOSS, source)
                led.answer("a1")
                led.move(newer)  # the newer copy put back by hand
                self.assertEqual(led.read().state, "QUALIFIED")
                led.move(snapshot)
                if known:
                    self.recover(led, LOSS)  # or a loss that abandons it
                    self.works(led)
                else:
                    with self.unmoved(led, "nothing follows an unfinished recovery record"):
                        self.recover(led, LOSS)

    @each(*QUORUMS)
    def test_how_long_the_sources_loss_keeps_the_record_possibly_admitted(self, led: Ledger) -> None:
        """While the source shows that loss admitted, and no longer (*Limits*). Here a home older than it holds no mark at
        it, and a holder both share is silent: the answers prove the record never admitted. A source that ends in the loss
        is refused, for its last entry is not shown admitted; one trimmed before it is recorded over, naming both."""

        led.read()
        start, mark = led.ref, self.home.high_water(led.name).get()
        x = led.append()
        led.hold(x, *(w for w in self.all(led) if w != "a1"))
        led.move(start)
        resolution = led.append(led.resolving(x))
        led.hold(resolution, "a1")
        snapshot = led.ref
        led.move(x.commit)
        led.silence("a2")
        self.recover(led, LOSS)
        led.answer("a2")
        loss = led.chain().entries[-1]
        self.assertEqual([(a["digest"], a["status"]) for a in loss.lifecycle["fields"]["abandoned"]],
                         [(resolution.digest, "POSSIBLY_ADMITTED")])
        source = self.clone(led)
        led.move(snapshot)
        led.forget_mark()
        plant_mark(self.home.high_water(led.name), mark.position, mark.entry_digest)
        for head in (None, x.commit):
            with self.subTest(head=head), self.unmoved(led, "never merged"):
                self.prepared(led, LOSS, source, head)
        led.silence("a1")
        with self.unmoved(led, "last entry"):
            self.prepared(led, RESOLUTION, source)
        prepared = self.prepared(led, LOSS, source, x.commit)
        self.assertEqual([(a["digest"], a["status"]) for a in prepared.record["fields"]["abandoned"]],
                         [(resolution.digest, "PROVED_NEVER_ADMITTED"), (loss.digest, "POSSIBLY_ADMITTED")])
        self.assertEqual(self.admitted(led, prepared), 2)
        led.answer("a1")
        self.works(led)

    @each()
    def test_an_entry_an_unjudged_resolution_names_stays_in_evidence(self, led: Ledger) -> None:
        """A redesignation after that resolution would settle it (HR11, revision 34), so none follows it (HR21)."""

        e1, _, _ = self.over(led)
        led.read()
        led.append(led.resolving(e1))
        self.assertEqual([n["digest"] for n in led.admission().reading(led.chain()).named], [e1.digest])
        with self.unmoved(led, "nothing follows an unfinished recovery record"):
            led.redesignation(led.witnesses(led.cls, "c"))

    def test_a_loss_not_shown_admitted_hides_only_what_it_names(self) -> None:
        """On a chain with an open change it hides nothing: a record counts only once shown admitted (HR11)."""

        led = self.ledger("TEAM")
        led.read()
        e1 = led.append()
        e2 = led.append()
        led.hold(e2, "a0")
        snapshot = led.rewind(2)
        led.append(led.changing(led.witnesses("TEAM", "b")))
        loss = record(LOSS, target=None, actor=self.human(), fields={
            "abandoned": [{"position": 2, "digest": e2.digest, "status": "POSSIBLY_ADMITTED"}],
            "retained": {"position": 1, "digest": led.chain().entries[1].digest}, "report": e2.digest,
            "controls": {"witnesses": led.witnesses("TEAM", "b"), "trust_roots": {}, "ruleset": {}}})
        led.append(loss)
        side = read_chain(led.repository, led.name, snapshot)
        named = led.admission().reading(led.chain(), beside=(side,)).named
        self.assertEqual([n["digest"] for n in named], [e1.digest, e2.digest])

    @each(*QUORUMS)
    def test_a_stray_under_a_head_nothing_at_hand_holds(self, led: Ledger) -> None:
        """A witness shows a later head whose bytes are gone: it may lie over the stray."""

        led.read()
        led.append()
        led.hold(w := led.append(), "a0")
        led.rewind(2)
        git(led.repository, "prune", "--expire=now")
        x = led.stray("a1")
        self.assertEqual(led.loss()["fields"]["abandoned"], [
            {"position": 1, "digest": x.digest, "status": "POSSIBLY_ADMITTED"},
            {"position": 2, "digest": w.digest, "status": "POSSIBLY_ADMITTED"}])

    @each()
    def test_an_earlier_entry_the_mark_is_at(self, led: Ledger) -> None:
        """Qualification still reads the mark, so a restore must not call it abandoned."""

        e1, _, snapshot = self.over(led)
        source = self.clone(led)
        led.move(snapshot)
        plant_mark(self.home.high_water(led.name), 1, e1.digest)
        with self.unmoved(led, "takes a LEDGER_LOSS"):
            led.admission().restore(Source(source))

    @each()
    def test_a_named_head_no_later_than_the_first_gained_entry(self, led: Ledger) -> None:
        """Its bytes are gone, but it cannot lie over anything the source adds: the other side stays open."""

        led.read()
        lost = self.grow(led)
        led.read()
        led.rewind()
        led.admit(led.loss())
        git(led.repository, "prune", "--expire=now")
        loss = led.chain().entries[-1]
        led.rewind()
        self.grow(led, *self.all(led)[: led.model["q_a"]])
        source = self.clone(led)
        led.move(loss.commit)
        self.assertEqual({a["digest"] for a in self.prepared(led, LOSS, source).record["fields"]["abandoned"]},
                         {lost.digest, loss.digest})

    @each()
    def test_the_abandoned_side_is_not_merged_one_entry_earlier(self, led: Ledger) -> None:
        e1, _, snapshot = self.over(led)
        loss = led.ref
        led.move(snapshot)
        source = self.clone(led)
        led.move(loss)
        led.stray(*self.all(led)[: led.model["q_a"]])
        for head in (None, e1.commit):
            with self.unmoved(led, "never merged"):
                self.prepared(led, LOSS, source, head)
        git(source, "update-ref", ledger_ref(led.name), e1.commit)  # only a checkpoint's commit leads to the head now
        with self.unmoved(led, "never merged"):
            self.prepared(led, LOSS, source)

    @each()
    def test_nor_where_the_abandoned_head_cannot_be_read(self, led: Ledger) -> None:
        _, early = self.trimmed(led)
        led.stray(*self.all(led)[: led.model["q_a"]])
        with self.unmoved(led, "cannot be told"):
            self.prepared(led, LOSS, early)

    @each()
    def test_a_change_a_loss_already_abandoned_is_not_named_again(self, led: Ledger) -> None:
        led.read()
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        led.read()
        led.rewind()
        led.admit(led.loss())
        led.read()
        led.stray(*(w.id for w in in_force(led.chain()).witnesses))  # the loss found the change, and its set in force
        prepared = self.prepared(led, LOSS)
        self.assertEqual((prepared.showing["changes"], prepared.scope), ([], None))


class Foreign(Fixture):
    """The source is another's repository: nothing it says runs, and its bytes may have any shape."""

    def command(self, led: Ledger, *command: str) -> str:
        with mock.patch.object(cli, "ssds_home", lambda: led.home.root):
            result = CliRunner().invoke(cli.app, ["admission", *map(str, command), "--ledger", led.name])
        self.assertIsInstance(result.exception, (SystemExit, type(None)), repr(result.exception))
        return result.output

    def test_its_configuration_runs_no_program(self) -> None:
        """A promisor remote answers for a missing object, and ``upload-pack`` has its own hook. The last case loses the
        object once the import has been sized, so that the fetch itself meets the gap. Git is told to fetch missing objects
        from ``upload-pack`` too, as versions without the repair of CVE-2024-32004 do unasked."""

        plain = append.git_environment
        self.enterContext(mock.patch.object(append, "git_environment", lambda extra=None: {
            **plain(extra), "GIT_NO_LAZY_FETCH": "0"}))

        led = self.ledger()
        led.read()
        (self.product / "guide.md").write_text("# Guide\n\nretained by one entry\n")
        content, last = commit(self.product, "retained"), led.chain().entries[-1]
        import_commits(led.repository, self.product, [content])
        led.hold(append_entry(led.repository, entry(led.name, 1, last.digest, led.key, lifecycle=led.register(), obs=content),
                              led.key, last.commit, referenced=[content]))
        whole = self.clone(led)
        led.rewind()
        git(led.repository, "prune", "--expire=now")
        for how in ("ext", "uploadpack"):
            for missing in ("the named entry", "retained content", "content lost later"):
                with self.subTest(how=how, missing=missing):
                    name = f"{how}{len(missing)}"
                    source, ran, script = self.root / f"{name}.git", self.root / f"{name}.ran", self.root / f"{name}.sh"
                    git(self.root, "clone", "--quiet", "--mirror", "--no-hardlinks", str(whole), str(source))
                    script.write_text(f"#!/bin/sh\ntouch {ran}\nexit 1\n")
                    script.chmod(0o755)
                    for key, value in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "evil"),
                                       ("remote.evil.promisor", "true"), ("remote.evil.uploadpack", str(script)),
                                       ("remote.evil.url", f"ext::{script}" if how == "ext" else str(whole)),
                                       ("protocol.ext.allow", "always"), ("protocol.file.allow", "always"),
                                       ("uploadpack.packObjectsHook", str(script)), ("core.fsmonitor", str(script)),
                                       ("core.hooksPath", str(self.root))):
                        git(source, "config", key, value)
                    command = ["restore", "--from", source]
                    if missing == "the named entry":
                        command += ["--head", "1" * 40]
                    gap, real = git(source, "rev-parse", f"{content}:guide.md"), append.import_estimate

                    def sized(*args, **kw):
                        size = real(*args, **kw)
                        if missing == "content lost later":
                            self.lose(source, gap)
                        return size

                    if missing == "retained content":  # no chain read touches it: only the import misses it
                        self.lose(source, gap)
                    with mock.patch.object(append, "import_estimate", sized):
                        self.assertIn("missing" if missing == "the named entry" else "could not be imported",
                                      self.command(led, *command))
                    with contextlib.suppress(ValueError):
                        read_chain(source, led.name, "1" * 40)  # the Ledger Store's own runner, on the source itself
                    with contextlib.suppress(GitReadError):
                        read_tree(source, "1" * 40)  # and the content readers'
                    commit_parents(source)("1" * 40)
                    self.assertFalse(ran.exists())
                    with contextlib.suppress(Exception):
                        git(source, "cat-file", "-e", "1" * 40)
                    self.assertTrue(ran.exists(), "the control: read in place, it does run")

    def lose(self, repository: Path, oid: str) -> None:
        """Every pack of ``repository`` unpacked, and one object removed."""

        packs = list((repository / "objects" / "pack").glob("*.pack"))
        moved = [p.rename(self.root / p.name) for p in packs]
        for p in (repository / "objects" / "pack").glob("*"):
            p.unlink()
        for p in moved:
            git(repository, "unpack-objects", "-q", data=p.read_bytes())
            p.unlink()
        (repository / "objects" / oid[:2] / oid[2:]).unlink()

    def test_a_genesis_of_any_shape(self) -> None:
        led = self.ledger()
        self.grow(led)
        led.read()
        led.rewind()
        source = self.clone(led)
        for body in ({"position": 0, "lifecycle": {"fields": {"trust_roots": []}}}, [], {"position": 0},
                     {"position": 0, "host_key_id": "k", "lifecycle": {"fields": {"trust_roots": {
                         "admission_keys": [{"id": "k", "public_key": 5}]}}}}):
            blob = git(source, "hash-object", "-w", "--stdin", data=json.dumps(body).encode())
            tree = git(source, "mktree", data=f"100644 blob {blob}\tentry.json\n100644 blob {blob}\tentry.sig\n".encode())
            git(source, "update-ref", ledger_ref(led.name), git(source, "commit-tree", tree, "-m", "x"))
            for command in (("restore",), ("recover", LOSS, "--actor", self.human())):
                with self.subTest(body=body, command=command[0]):
                    self.assertIn("refused", self.command(led, *command, "--from", source))

    def test_a_clone_of_either_commit_an_entry_is_known_under(self) -> None:
        """The witnesses name one commit and the replica holds the entry on another: the genuine clone is not refused."""

        led = self.ledger()
        led.read()
        real = self.grow(led)
        self.grow(led)
        source, tip = self.clone(led), led.rewind()
        other = git(led.repository, "commit-tree", f"{real.commit}^{{tree}}", "-p", f"{real.commit}~1", "-m", "other")
        led.move(other)
        self.assertEqual(led.admission().restore(Source(source))["restored"]["commit"], tip)


# -- HR14: a record on the chosen side -----------------------------------------------------------------------------------


class Recorded(Fixture):
    @each()
    def test_an_entry_nobody_admitted_is_resolved(self, led: Ledger) -> None:
        x, y, source = self.forked(led, [])
        with self.unmoved(led, "takes a FORK_RESOLUTION"):
            led.admission().restore(Source(source))
        with self.unmoved(led, "takes a FORK_RESOLUTION, not a LEDGER_LOSS"):
            self.prepared(led, LOSS, source)
        prepared = self.prepared(led, RESOLUTION, source)
        self.assertEqual(prepared.record["fields"], {"abandoned": [
            {"position": 1, "digest": x.digest, "status": "PROVED_NEVER_ADMITTED"}]})
        self.continued(led, self.admitted(led, prepared), y, x)
        self.assertEqual(self.kinds(led)[-1], RESOLUTION)
        self.works(led)

    def torn(self, led: Ledger):
        """Both sides may have been admitted: ``x`` at one witness, ``y`` at a quorum, one witness silent."""

        x, y, source = self.forked(led, self.all(led)[:1])
        if led.cls != "LOCAL_TRUST":
            led.silence(self.all(led)[-1])
        return x, y, source

    @each()
    def test_an_entry_that_may_have_been_admitted_is_a_loss(self, led: Ledger) -> None:
        x, y, source = self.torn(led)
        with self.unmoved(led, "takes a LEDGER_LOSS, not a FORK_RESOLUTION"):
            self.prepared(led, RESOLUTION, source)
        prepared = self.prepared(led, LOSS, source)
        fields = prepared.record["fields"]
        status = "KNOWN_ADMITTED" if led.cls == "LOCAL_TRUST" else "POSSIBLY_ADMITTED"
        self.assertEqual(fields["abandoned"], [{"position": 1, "digest": x.digest, "status": status}])
        self.assertEqual(fields["retained"], {"position": 1, "digest": y.digest})
        report = json.loads(prepared.report)
        self.assertEqual((report["replica_head"]["digest"], report["chosen_head"]["digest"]), (x.digest, y.digest))
        self.continued(led, self.admitted(led, prepared), y, x)
        self.assertEqual(led.chain().entries[-1].objects, {fields["report"]: prepared.report})
        self.assertEqual(self.home.high_water(led.name).get().position, 2)
        self.works(led)

    @each()
    def test_an_interrupted_loss_whose_lost_suffix_is_found(self, led: Ledger) -> None:
        """The loss is proved never admitted, so the entry it abandons may still be continued from."""

        led.read()
        y = self.grow(led)
        led.read()
        source = self.clone(led)
        led.rewind()
        self.kill(lambda: led.admit(led.loss()), 0)
        x = led.chain().entries[-1]
        self.continued(led, self.recover(led, RESOLUTION, source), y, x)
        self.works(led)

    @each()
    def test_a_source_that_lacks_part_of_what_is_witnessed(self, led: Ledger) -> None:
        """It is never restored silently: the record names what is missing."""

        led.read()
        y, z = self.grow(led), self.grow(led)
        source = self.clone(led)
        git(source, "update-ref", ledger_ref(led.name), y.commit)
        led.rewind(2)
        with self.unmoved(led, "takes a LEDGER_LOSS"):
            led.admission().restore(Source(source))
        prepared = self.prepared(led, LOSS, source)
        self.assertEqual([(a["position"], a["digest"]) for a in prepared.record["fields"]["abandoned"]],
                         [(2, z.digest)])
        self.assertEqual(self.admitted(led, prepared), 2)
        self.assertEqual((led.state(), led.chain().entries[1].digest), ("QUALIFIED", y.digest))
        self.works(led)

    @each()
    def test_a_source_trimmed_to_an_earlier_entry(self, led: Ledger) -> None:
        """Its later entries are named in the record, and stay only in the source."""

        x, y, source = self.forked(led, [])
        led.move(y.commit)
        z = led.append()
        git(source, "fetch", "--quiet", str(led.repository), ledger_ref(led.name))
        git(source, "update-ref", ledger_ref(led.name), z.commit)
        led.move(x.commit)
        with self.unmoved(led, f"entry, 2, is not shown admitted.*--head {y.commit}"):
            self.prepared(led, RESOLUTION, source)
        prepared = self.prepared(led, RESOLUTION, source, y.commit)
        self.assertEqual({(a["position"], a["digest"]) for a in prepared.record["fields"]["abandoned"]},
                         {(1, x.digest), (2, z.digest)})
        self.assertEqual([e["commit"] for e in prepared.showing["left_out"]], [z.commit])
        self.continued(led, self.admitted(led, prepared), y, x)
        self.works(led)

    @each(*QUORUMS)
    def test_a_change_the_source_holds_beyond_the_chosen_entry(self, led: Ledger) -> None:
        """Its new witnesses are asked too: they answer that they hold nothing, which proves it was never admitted."""

        x, y, source = self.forked(led, [])
        led.move(y.commit)
        z = led.append(led.changing(led.witnesses(led.cls, "b")))
        git(source, "fetch", "--quiet", str(led.repository), ledger_ref(led.name))
        git(source, "update-ref", ledger_ref(led.name), z.commit)
        led.move(x.commit)
        prepared = self.prepared(led, RESOLUTION, source, y.commit)
        self.assertEqual({(a["digest"], a["status"]) for a in prepared.record["fields"]["abandoned"]},
                         {(x.digest, "PROVED_NEVER_ADMITTED"), (z.digest, "PROVED_NEVER_ADMITTED")})
        self.continued(led, self.admitted(led, prepared), y, x)

    @each(*QUORUMS)
    def test_a_source_whose_last_entry_is_not_shown_admitted(self, led: Ledger) -> None:
        """Held by no witness, or by one: no record follows it, and with nothing abandoned it is restored."""

        for holders in ([], ["a0"]):
            with self.subTest(holders=holders):
                led = self.ledger(led.cls)
                led.read()
                y = led.append()
                for w in holders:
                    led.hold(y, w)
                source = self.clone(led)
                led.rewind()
                x = led.append()
                led.hold(x, "a1")
                with self.unmoved(led, "is not shown admitted.*offers nothing to keep. In place, the replica takes "
                                       + ("a FORK_RESOLUTION" if holders else "no recovery record")):
                    self.prepared(led, RESOLUTION, source)
                led.move(led.chain().entries[0].commit)
                led.empty("a1")
                with self.unmoved(led, "abandons nothing: that is a restore"
                                  if holders else "QUALIFIED"):
                    self.prepared(led, LOSS, source)
                if holders:  # observed beyond the replica's end, and nothing is abandoned
                    led.admission().restore(Source(source))
                    self.assertEqual(led.ref, y.commit)

    @each(*QUORUMS)
    def test_a_head_only_the_source_still_holds(self, led: Ledger) -> None:
        """The commit a checkpoint names is looked up in the source too, and proves the head was never admitted."""

        led.read()
        led.hold(z := led.append(), "a0")
        git(led.repository, "update-ref", "refs/kept/z", z.commit)
        led.rewind()
        y = self.grow(led, *self.all(led)[1:])
        source = self.clone(led)
        git(led.repository, "update-ref", "-d", "refs/kept/z")
        led.rewind()
        git(led.repository, "prune", "--expire=now")
        self.assertEqual([(a["digest"], a["status"]) for a in
                          self.prepared(led, RESOLUTION, source).record["fields"]["abandoned"]],
                         [(z.digest, "PROVED_NEVER_ADMITTED")])
        self.assertIsNotNone(y)

    @each(*QUORUMS)
    def test_a_silent_witness_makes_the_last_entry_unshown(self, led: Ledger) -> None:
        """The trial would hold it and the record together: it is no proof (§22.4)."""

        x, y, source = self.forked(led, [])
        led.silence("a0")
        with self.unmoved(led, "is not shown admitted"):
            self.prepared(led, RESOLUTION, source)

    @each()
    def test_bytes_that_are_gone_are_a_loss_and_never_a_resolution(self, led: Ledger) -> None:
        """A replica that lost an ordinary suffix, and one older than a change: the evidence is the same, so both take
        the record that is right for either."""

        for change in (False, True):
            with self.subTest(change=change):
                led = self.ledger(led.cls)
                led.read()
                if change:
                    led.append(led.changing(led.witnesses(led.cls, "b")))
                    led.hold(led.append(), "a0")
                    led.rewind(2)
                else:
                    led.stray("a0")
                git(led.repository, "prune", "--expire=now")
                with self.unmoved(led, "FORK_RESOLUTION", EntryInvalid):
                    self.prepared(led, RESOLUTION)
                self.assertEqual(self.recover(led, LOSS), 1)
                self.assertNotEqual(led.chain().entries[-1].lifecycle["fields"]["abandoned"][0]["status"],
                                    "PROVED_NEVER_ADMITTED")
                self.works(led)


class Approvals(Fixture):
    def second(self) -> tuple[Path, str, dict]:
        private, public = human_key(self.root, f"second{len(list(self.root.glob('second*')))}")
        return private, public, record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
            "action": "REGISTER", "key": {"role": "HUMAN", "id": human_key_id(public), "public_key": public}})

    @each()
    def test_the_approver_is_in_force_on_both_sides(self, led: Ledger) -> None:
        """A key revoked on the replica cannot approve the side that lacks its revocation, nor one only the source has."""

        private, public, register = self.second()
        actor = human_key_id(public)
        led.read()
        led.admit(register, obs=self.baseline)
        y = self.grow(led, *self.all(led)[: led.model["q_a"]])
        source = self.clone(led)
        led.rewind()
        x = led.append(record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
            "action": "RETIRE", "key": {"role": "HUMAN", "id": actor, "public_key": public}}), obs=self.baseline)
        with self.unmoved(led, "not a human key in force on both sides", EntryInvalid):
            led.admission().prepare_recovery(RESOLUTION, actor, Source(source))
        prepared = self.prepared(led, RESOLUTION, source)
        rec = engine.with_id({**prepared.record, "actor": actor})
        message = engine.lifecycle_message(led.name, 3, y.digest, rec)
        with self.unmoved(led, "in force on both sides", EntryInvalid):
            led.admission().admit_lifecycle(rec, sshsig(private, message), None, source=prepared.source)
        with self.unmoved(led, "verifying approval", EntryInvalid):
            led.admission().admit_lifecycle(prepared.record, sshsig(private, prepared.message), None,
                                            source=prepared.source)
        self.continued(led, self.admitted(led, prepared), y, x)

    @each()
    def test_an_approver_revoked_on_the_losing_side_since(self, led: Ledger) -> None:
        """No other human key is in force, so HR34 is asked: it goes by no entry that the human was not shown."""

        x, y, source = self.forked(led, [])
        prepared = self.prepared(led, RESOLUTION, source)
        led.append(record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
            "action": "RETIRE", "key": {"role": "HUMAN", "id": self.human(), "public_key": self.public}}), obs=self.baseline)
        with self.unmoved(led, "retired or replaced by entries that the preparation did not show", EntryInvalid):
            self.admitted(led, prepared)

    @each(*QUORUMS)
    def test_a_resolution_stays_approved_while_its_heads_do(self, led: Ledger) -> None:
        """A witness was silent, and answers with nothing new: allowed, and both showings are known."""

        x, y, source = self.forked(led, [], self.all(led)[1:])
        led.silence("a0")
        prepared = self.prepared(led, RESOLUTION, source)
        self.assertEqual([w["id"] for w in prepared.showing["silent"]], ["a0"])
        led.answer("a0")
        self.continued(led, self.admitted(led, prepared), y, x)
        self.assertEqual(json.loads(self.last.judged_report)["not_responding"], [])
        self.assertEqual(json.loads(prepared.report)["not_responding"], ["a0"])

    @each(*QUORUMS)
    def test_a_resolution_whose_evidence_changed(self, led: Ledger) -> None:
        for change in ("a new head", "a changed status", "another source"):
            with self.subTest(change):
                led = self.ledger(led.cls)
                x, y, source = self.forked(led, [], self.all(led)[1:])
                prepared = self.prepared(led, RESOLUTION, source)
                if change == "a new head":
                    led.move(y.commit)
                    led.stray("a0")
                    led.move(x.commit)
                elif change == "a changed status":
                    led.hold(x, *self.all(led)[: led.model["q_a"]])
                else:
                    led.move(y.commit)
                    self.grow(led)
                    prepared = replace(prepared, source=Source(self.clone(led, "other"), None))
                    led.move(x.commit)
                with self.unmoved(led, error=(AdmissionHalted, EntryInvalid)):
                    self.admitted(led, prepared)

    @each()
    def test_another_copy_of_the_same_chain_is_the_same_source(self, led: Ledger) -> None:
        x, y, source = self.forked(led, [])
        prepared = self.prepared(led, RESOLUTION, source)
        shutil.copytree(source, self.root / f"{led.name}-again.git")
        prepared = replace(prepared, source=Source(self.root / f"{led.name}-again.git", prepared.source.head))
        self.continued(led, self.admitted(led, prepared), y, x)

    @each()
    def test_a_loss_is_approved_for_exactly_its_report(self, led: Ledger) -> None:
        changes = {"the mark": lambda led, y: plant_mark(self.home.high_water(led.name), 1, y.digest),
                   "a checkpoint": lambda led, y: led.hold(y, "a1") if led.cls != "LOCAL_TRUST" else
                   (led.move(y.commit), led.stray("a0"), led.move(self.x.commit)),
                   "a witness that fell silent": lambda led, y: led.silence("a0")}
        for name, change in changes.items():
            with self.subTest(name):
                led = self.ledger(led.cls)
                q_a = led.model["q_a"]
                self.x, y, source = self.forked(led, ["a0"], [w for w in self.all(led) if w != "a1"][:q_a] or ["a0"])
                if led.cls == "TEAM":
                    led.hold(self.x, "a1")  # two of three hold each side's entry
                elif led.cls == "HARDENED":
                    led.hold(self.x, "a1")
                prepared = self.prepared(led, LOSS, source)
                change(led, y)
                with self.unmoved(led, error=(AdmissionHalted, EntryInvalid)):
                    self.admitted(led, prepared)

    @each()
    def test_only_a_record_that_chooses_a_side_names_a_source(self, led: Ledger) -> None:
        x, y, source = self.forked(led, [])
        for kind, rec in self.requests(led):
            if kind not in (LOSS, RESOLUTION):
                why = "takes no source but a step back" if kind == "WITNESS_SET_REDESIGNATION" else "after a named entry"
                with self.subTest(kind), self.unmoved(led, why, EntryInvalid):
                    led.admission().admit_lifecycle(rec, "", None, source=Source(source))
        prepared = self.prepared(led, RESOLUTION, source)
        with self.unmoved(led, "obs = null", EntryInvalid):
            led.admission().admit_lifecycle(prepared.record, "", self.baseline, source=prepared.source)


class Retired(Fixture):
    @each()
    def test_a_retirement_on_either_side(self, led: Ledger) -> None:
        for side in ("the replica", "the source", "a witness"):
            with self.subTest(side):
                led = self.ledger(led.cls)
                led.read()
                y = self.grow(led)
                source = self.clone(led)
                led.rewind()
                x = led.append()
                prepared = self.prepared(led, RESOLUTION, source)
                if side == "the replica":
                    led.append(led.retirement())
                elif side == "the source":
                    led.move(y.commit)
                    led.append(led.retirement())
                    git(source, "fetch", "--quiet", str(led.repository), ledger_ref(led.name))
                    git(source, "update-ref", ledger_ref(led.name), led.ref)
                    led.move(x.commit)
                else:
                    engine.write_retirement(led.at("a0"), self.signed(led))
                before = led.ref
                for call in (lambda: self.prepared(led, RESOLUTION, source), lambda: self.prepared(led, LOSS, source),
                             lambda: self.admitted(led, prepared)):
                    with self.assertRaises(RetirementRefused) as why:
                        call()
                    self.assertTrue(why.exception.evidence)
                self.assertEqual(led.ref, before)

    @each()
    def test_one_published_after_the_trial(self, led: Ledger) -> None:
        """The question is asked once more after the trial, and the refusal shows the trial (HR12)."""

        x, y, source = self.forked(led, [])
        prepared, real, trials = self.prepared(led, RESOLUTION, source), Admission.trial_qualification, []

        def trial(*args, **kw):
            trials.append(real(*args, **kw))
            if len(trials) == 2:
                engine.write_retirement(led.at("a0"), self.signed(led))
            return trials[-1]

        with mock.patch.object(Admission, "trial_qualification", trial), self.assertRaises(RetirementRefused) as why:
            self.admitted(led, prepared)
        self.assertEqual((led.ref, why.exception.trial), (x.commit, trials[1][0]))

    @each()
    def test_one_read_beside_a_side_that_cannot_be_used(self, led: Ledger) -> None:
        """It is kept as it is read, past a halt included, and is then what refuses (HR12)."""

        self.grow(led)
        led.read()
        kept = led.ref
        led.append(led.retirement())
        last = led.chain().entries[-1]
        body = entry(led.name, last.position + 1, last.digest, led.key, obs=None)
        append_entry(led.repository, {**body, "schema": 1}, led.key, last.commit)
        source = self.clone(led)
        led.move(kept)
        led.append()
        with self.assertRaises(RetirementRefused):
            self.prepared(led, RESOLUTION, source)
        led.move(last.commit)
        with self.assertRaises(RetirementRefused):
            self.prepared(led, RESOLUTION, self.root / "nowhere")
        self.assertEqual(led.statements(), self.all(led), "the replica's own is completed first")

    @each()
    def test_an_interrupted_retirement_is_completed_before_the_refusal(self, led: Ledger) -> None:
        """C-RET *Completion*: also where a source is named."""

        self.grow(led)
        led.read()
        source = self.clone(led)
        self.kill(lambda: led.admit(led.retirement()), 0)
        led.move(led.ref)
        grown = read_chain(source, led.name).entries[-1]
        body = entry(led.name, grown.position + 1, grown.digest, led.key, lifecycle=led.register(), obs=self.baseline)
        append_entry(source, body, led.key, grown.commit)
        with self.assertRaises(RetirementRefused):
            self.prepared(led, RESOLUTION, source)
        self.assertEqual((led.statements(), led.state()), (self.all(led), "RETIRED"))


# -- crashes (HR11, HR14) ------------------------------------------------------------------------------------------------


class Restart(Fixture):
    def start(self, led: Ledger, position: int) -> None:
        """The next ordinary start completes the record; nothing is appended."""

        length = len(led.chain().entries)
        led.admission().held_head()
        held = led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", position, None))
        self.assertEqual(len(led.chain().entries), length)

    def held_back(self, led: Ledger, position: int) -> None:
        holders, before = led.holders(position), led.ref
        with self.assertRaises(AdmissionHalted):
            led.admission().held_head()
        self.assertEqual((led.holders(position), led.ref), (holders, before))

    def sides(self, led: Ledger, kind: str):
        if kind == RESOLUTION:
            return self.forked(led, [self.all(led)[0]] if led.cls != "LOCAL_TRUST" else [])
        x, y, source = self.forked(led, self.all(led)[:1])
        if led.cls != "LOCAL_TRUST":
            led.silence(self.all(led)[-1])
        return x, y, source


class Interrupted(Restart):
    @each()
    def test_killed_before_the_swap(self, led: Ledger) -> None:
        """At each write before it, the import included."""

        for kind in (RESOLUTION, LOSS):
            for name in ("import_commits", "append_on_side"):
                with self.subTest(kind=kind, before=name):
                    led = self.ledger(led.cls)
                    x, y, source = self.sides(led, kind)
                    prepared, before = self.prepared(led, kind, source), self.evidence(led)
                    with mock.patch.object(engine, name, side_effect=Killed), self.assertRaises(Killed):
                        self.admitted(led, prepared)
                    self.assertEqual(self.evidence(led), before)
                    self.continued(led, self.admitted(led, prepared), y, x)

    @each()
    def test_killed_after_the_swap(self, led: Ledger) -> None:
        """No moment shows the chosen side without its record, and the next start completes it."""

        for kind in (RESOLUTION, LOSS):
            for writes in range(1 if led.cls == "LOCAL_TRUST" else 2):
                with self.subTest(kind=kind, writes=writes):
                    led = self.ledger(led.cls)
                    x, y, source = self.sides(led, kind)
                    prepared = self.prepared(led, kind, source)
                    self.kill(lambda: self.admitted(led, prepared), writes)
                    chain = led.chain()
                    self.assertEqual((chain.entries[-1].lifecycle["kind"], len(chain.entries)), (kind, 3))
                    held = led.read()
                    self.assertFalse(held.state == "QUALIFIED" and held.head != 1 and writes == 0)
                    shutil.rmtree(source)  # the restart needs only the ledger's own repository
                    self.start(led, 2)
                    self.continued(led, 2, y, x)
                    self.works(led)

    @each(*QUORUMS)
    def test_killed_with_nothing_of_the_abandoned_side_held(self, led: Ledger) -> None:
        """HR11's case 1: the ledger reads QUALIFIED with the record provisional."""

        x, y, source = self.forked(led, [])
        prepared = self.prepared(led, RESOLUTION, source)
        self.kill(lambda: self.admitted(led, prepared), 0)
        held = led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", 1, 2))
        self.start(led, 2)

    @each()
    def test_an_abandoned_side_that_cannot_be_read_again(self, led: Ledger) -> None:
        """The second parent is missing, or another ledger's, or no ledger's at all: the record is not completed."""

        for kind in (RESOLUTION, LOSS):
            for parent in ("missing", "another ledger's", "no chain"):
                with self.subTest(kind=kind, parent=parent):
                    led = self.ledger(led.cls)
                    x, y, source = self.sides(led, kind)
                    prepared = self.prepared(led, kind, source)
                    self.kill(lambda: self.admitted(led, prepared), 0)
                    if parent == "missing":
                        oid = Path(led.repository, "objects", x.commit[:2], x.commit[2:])
                        oid.chmod(0o600)
                        oid.unlink()
                    else:
                        other = self.baseline
                        if parent == "another ledger's":
                            foreign = self.ledger(led.cls)
                            self.grow(foreign)
                            other = foreign.ref
                            git(led.repository, "fetch", "--quiet", str(foreign.repository), other)
                        tree, message = led.ref + "^{tree}", "ssds ledger"
                        led.move(git(led.repository, "commit-tree", tree, "-p", y.commit, "-p", other, "-m", message))
                    self.held_back(led, 2)


class Ended(Restart):
    """A process that really ends, so that nothing it would have tidied up is tidied (HR1), before each durable write of a
    recovery: the import, the judged note, the entry with its ref, every checkpoint and the mark (HR11, HR13, HR14)."""

    WRITES = ((engine, "import_commits"), (engine, "restore_head"), (engine, "append_on_side"),
              (engine, "write_checkpoint"), (engine, "publish_private"), (qualification, "publish_private"))

    def setUp(self) -> None:
        super().setUp()
        folder = self.root / "tmp"  # an ended process leaves its private view of the source behind
        folder.mkdir()
        patch = mock.patch.object(tempfile, "tempdir", str(folder))
        patch.start()
        self.addCleanup(patch.stop)

    @contextlib.contextmanager
    def writing(self, cut: int | None = None):
        """The names of the durable writes made here; the process ends before number ``cut``."""

        done: list[str] = []

        def watched(real, name):
            def write(*args, **kw):
                if len(done) == cut:
                    os._exit(86)
                done.append(Path(args[0]).parent.name + "/" + Path(args[0]).name if name == "publish_private" else name)
                return real(*args, **kw)
            return write

        with contextlib.ExitStack() as patches:
            for owner, name in self.WRITES:
                patches.enter_context(mock.patch.object(owner, name, watched(getattr(owner, name), name)))
            yield done

    def ended(self, call, cut: int) -> None:
        child = os.fork()
        if child == 0:
            try:
                with self.writing(cut):
                    call()
            finally:
                os._exit(1)  # it finished, or failed, without reaching the write
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(child, 0)[1]), 86)

    def answering(self, led: Ledger) -> int:
        """Only a witness that answers is written (Phase H HR20)."""

        return sum(led.at(w).root.is_dir() for w in self.all(led))

    def recorded(self, led: Ledger, kind: str) -> None:
        cls = led.cls
        x, y, source = self.sides(led, kind)
        prepared = self.prepared(led, kind, source)
        with self.writing() as done:
            self.admitted(led, prepared)
        note = ["judged/" + self.home.judged(led.name, led.chain().entries[-1].lifecycle["id"]).name]
        self.assertEqual(done, ["import_commits", *(note if kind == RESOLUTION else []), "append_on_side",
                                *["write_checkpoint"] * self.answering(led), f"{led.name}/high-water.json"])
        swap = done.index("append_on_side")
        for cut in range(len(done)):
            with self.subTest(kind=kind, cut=cut, before=done[cut]):
                led = self.ledger(cls)
                x, y, source = self.sides(led, kind)
                prepared, before = self.prepared(led, kind, source), self.evidence(led)
                self.ended(lambda: self.admitted(led, prepared), cut)
                if cut <= swap:
                    self.assertEqual(self.evidence(led), before)
                    self.continued(led, self.admitted(led, prepared), y, x)
                    continue
                self.assertEqual(self.home.high_water(led.name).get(), before[1])
                self.assertEqual(led.chain().entries[-1].parents, (y.commit, x.commit))
                shutil.rmtree(source)
                self.start(led, 2)
                self.continued(led, 2, y, x)
                self.assertEqual(self.home.high_water(led.name).get().position, 2)
                self.works(led)

    @each()
    def test_a_resolution(self, led: Ledger) -> None:
        self.recorded(led, RESOLUTION)

    @each()
    def test_a_loss(self, led: Ledger) -> None:
        self.recorded(led, LOSS)

    @each()
    def test_a_restore(self, led: Ledger) -> None:
        def case():
            fresh = self.ledger(led.cls)
            tip = self.grow(fresh)
            fresh.read()
            source = self.clone(fresh)
            fresh.rewind()
            fresh.forget_mark()
            return fresh, source, tip.commit, fresh.ref

        fresh, source, tip, _ = case()
        with self.writing() as done:
            fresh.admission().restore(Source(source))
        self.assertEqual(done, ["import_commits", "restore_head", f"{fresh.name}/high-water.json"])
        for cut in range(len(done)):
            with self.subTest(before=done[cut]):
                fresh, source, tip, old = case()
                self.ended(lambda: fresh.admission().restore(Source(source)), cut)
                self.assertEqual(fresh.ref, tip if done[cut].endswith(".json") else old)
                if fresh.ref == old:
                    fresh.admission().restore(Source(source))
                self.start(fresh, 1)
                self.assertEqual((fresh.ref, self.home.high_water(fresh.name).get().position), (tip, 1))
                self.works(fresh)


class InterruptedSides(Restart):
    """What the abandoned side shows is judged again, and what moves before the append."""

    @each()
    def test_a_replica_entry_the_record_does_not_name(self, led: Ledger) -> None:
        """What a loss says of the abandoned side is judged again on that side, not only on the witnesses."""

        x, y, source = self.sides(led, LOSS)
        extra = led.append()  # the replica's second entry, held by nobody: only the second parent shows it
        prepared = self.prepared(led, LOSS, source)
        self.assertEqual(len(prepared.record["fields"]["abandoned"]), 2)
        self.kill(lambda: self.admitted(led, prepared), 0)
        self.start(led, 2)
        led = self.ledger(led.cls)
        x, y, source = self.sides(led, LOSS)
        prepared = self.prepared(led, LOSS, source)
        self.kill(lambda: self.admitted(led, prepared), 0)
        tip = led.ref
        led.move(x.commit)
        extra = led.append()
        led.move(git(led.repository, "commit-tree", tip + "^{tree}", "-p", y.commit, "-p", extra.commit, "-m", "x"))
        self.held_back(led, 2)

    @each(*QUORUMS)
    def test_a_source_that_extends_the_replica(self, led: Ledger) -> None:
        """A third head at one witness is resolved; the replica's head lies on the record's own chain (R26-1)."""

        led.read()
        genesis = led.ref
        third = led.stray("a0")
        y = self.grow(led, *self.all(led)[1:])
        source = self.clone(led)
        led.rewind()
        prepared = self.prepared(led, RESOLUTION, source)
        self.assertEqual([a["digest"] for a in prepared.record["fields"]["abandoned"]], [third.digest])
        self.kill(lambda: self.admitted(led, prepared), 0)
        self.assertEqual(led.chain().entries[-1].parents, (y.commit, genesis))
        self.start(led, 2)
        self.works(led)

    @each()
    def test_a_change_only_the_abandoned_side_shows_admitted(self, led: Ledger) -> None:
        """Both sides hold the change; the new witnesses are emptied after the crash, and only the mark on the abandoned
        side still shows it."""

        led.read()
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        new = [s.id for s in led.folders if s.id.startswith("b")]
        y = self.grow(led, *new[: led.model["q_a"]])
        source = self.clone(led)
        led.rewind()
        x = self.grow(led, *new[-led.model["q_a"]:])
        plant_mark(self.home.high_water(led.name), 2, x.digest)
        prepared = self.prepared(led, LOSS, source)
        self.kill(lambda: self.admitted(led, prepared), 0)
        led.empty(*new)
        self.start(led, 3)
        self.assertEqual(led.chain().entries[2].digest, y.digest)

    @each()
    def test_a_mark_that_moves_before_the_append_is_judged_again(self, led: Ledger) -> None:
        x, y, source = self.forked(led, [])
        prepared, real, done = self.prepared(led, RESOLUTION, source), engine.append_on_side, []
        store = self.home.high_water(led.name)

        def call(*args, **kw):
            if not done:
                done.append(1)
                plant_mark(store, 1, y.digest)
            return real(*args, **kw)

        with mock.patch.object(engine, "append_on_side", call):
            self.continued(led, self.admitted(led, prepared), y, x)
        self.assertEqual(store.get().position, 2)

    @each()
    def test_a_mark_that_proves_the_abandoned_entry_admitted_before_the_append(self, led: Ledger) -> None:
        """Another process qualified it between the judgement and the append: the resolution is false, and refused."""

        x, y, source = self.forked(led, [])
        prepared, real = self.prepared(led, RESOLUTION, source), engine.append_on_side
        store = self.home.high_water(led.name)

        def call(*args, **kw):
            plant_mark(store, 1, x.digest)
            return real(*args, **kw)

        with mock.patch.object(engine, "append_on_side", call), self.assertRaisesRegex(AdmissionHalted, "."):
            self.admitted(led, prepared)
        self.assertEqual((led.ref, store.get().entry_digest), (x.commit, x.digest))

    @each()
    def test_a_lost_swap(self, led: Ledger) -> None:
        x, y, source = self.forked(led, [])
        prepared, real = self.prepared(led, RESOLUTION, source), engine.append_on_side
        genesis = led.chain().entries[0].commit

        def call(*args, **kw):
            led.move(genesis)
            return real(*args, **kw)

        with mock.patch.object(engine, "append_on_side", call), self.assertRaisesRegex(AdmissionHalted, "moved from"):
            self.admitted(led, prepared)
        self.assertEqual(led.ref, genesis)


# -- a corrupt entry (R116) ----------------------------------------------------------------------------------------------


class CorruptSource(l7c.Corrupt):
    """R116's fixture: a verified, witnessed entry whose content is corrupt, in the suffix the source offers."""

    def test_nothing_is_continued_from_it_or_over_it(self) -> None:
        ref = ledger_ref("demo")
        tip = git(self.ledger, "rev-parse", ref)
        source = self.root / "corrupt.git"
        git(self.root, "clone", "--quiet", "--mirror", str(self.ledger), str(source))
        held = [FileWitness(self.home.witness_root).read("demo"), self.home.high_water("demo").get()]
        git(self.ledger, "update-ref", ref, f"{tip}~1")
        plain = lambda: Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)  # noqa: E731
        with self.assertRaisesRegex(AdmissionHalted, "the source holds a corrupt entry"):
            plain().restore(Source(source))
        with mock.patch.object(Admission, "_corrupt", return_value=False):
            choice = plain()._compared(Source(source, tip), imported=True)
            self.assertEqual((choice.route, choice.refused()), ("RESTORE", []), "the only reason")
        self.assertEqual(git(self.ledger, "rev-parse", ref), git(self.ledger, "rev-parse", f"{tip}~1"))
        git(self.ledger, "update-ref", ref, tip)
        last = self.entries()[-1]
        body = entry("demo", last.position + 1, last.digest, host_key(self.home, "demo"), obs=None, lifecycle=record(
            RESOLUTION, target=None, actor=self.human(), fields={"abandoned": []}))
        more = append_entry(source, body, host_key(self.home, "demo"), tip)
        write_checkpoint(FileWitness(self.home.witness_root), more.checkpoint)
        with self.assertRaisesRegex(AdmissionHalted, "the source holds a corrupt entry"):  # it has that entry too
            plain().restore(Source(source))
        self.assertEqual(git(self.ledger, "rev-parse", ref), tip)
        self.assertEqual(self.home.high_water("demo").get(), held[1])


    def test_no_record_follows_it(self) -> None:
        """A preparation imports nothing and cannot tell; the admission checks what it imported before it appends."""

        ref, source = ledger_ref("demo"), self.root / "corrupt.git"
        tip = git(self.ledger, "rev-parse", ref)
        git(self.root, "clone", "--quiet", "--mirror", str(self.ledger), str(source))
        git(self.ledger, "update-ref", ref, f"{tip}~1")
        last = self.entries()[-1]
        own = append_entry(self.ledger, entry(
            "demo", last.position + 1, last.digest, host_key(self.home, "demo"), obs=self.base,
            lifecycle=record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
                "action": "REGISTER", "key": self.issuer_at("second").trust_root()})), host_key(self.home, "demo"), last.commit)
        plain = lambda: Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)  # noqa: E731
        prepared = plain().prepare_recovery(RESOLUTION, self.human(), Source(source))
        with self.assertRaisesRegex(AdmissionHalted, "the source holds a corrupt entry"):
            plain().admit_lifecycle(prepared.record, sshsig(self.private, prepared.message), None, source=prepared.source)
        self.assertEqual(git(self.ledger, "rev-parse", ref), own.commit)


for _name in [n for n in dir(l7c.Corrupt) if n.startswith("test_")]:
    setattr(CorruptSource, _name, None)  # step L7c's own tests run in their module


class Published(l7c.Publishing):
    """A ledger whose entries name product commits, continued with the product host gone (§22.1, §22.4)."""

    def test_the_command_reads_only_the_ledgers_repository(self) -> None:
        self.effect()
        self.effect()
        ref = ledger_ref("demo")
        tip, source = git(self.ledger, "rev-parse", ref), self.root / "published.git"
        git(self.root, "clone", "--quiet", "--mirror", str(self.ledger), str(source))
        git(self.ledger, "update-ref", ref, f"{tip}~2")
        shutil.move(self.product, self.root / "offline")
        with mock.patch.object(cli, "ssds_home", lambda: self.home.root):
            result = CliRunner().invoke(cli.app, ["admission", "restore", "--ledger", "demo", "--from", str(source)])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual((json.loads(result.output)["state"], git(self.ledger, "rev-parse", ref)), ("QUALIFIED", tip))


for _name in [n for n in dir(l7c.Publishing) if n.startswith("test_")]:
    setattr(Published, _name, None)


# -- HR15: the commands --------------------------------------------------------------------------------------------------


class Commands(Fixture):
    def run_command(self, led: Ledger, *command: str, code: int = 0) -> str:
        with mock.patch.object(cli, "ssds_home", lambda: led.home.root):
            result = CliRunner().invoke(cli.app, ["admission", *map(str, command), "--ledger", led.name])
        self.assertEqual(result.exit_code, code, result.output + repr(result.exception))
        return result.output

    def signed_in(self, output: str) -> Path:
        directory = Path(output.split("prepared in ")[1].splitlines()[0])
        (directory / "request-message.txt.sig").write_text(
            sshsig(self.private, (directory / "request-message.txt").read_bytes()))
        return directory

    def test_a_restore(self) -> None:
        led = self.ledger()
        self.grow(led)
        led.read()
        source, tip = self.clone(led), led.rewind()
        shutil.move(self.product, self.root / "offline")  # recovery needs only the replica and the witnesses (§22.4)
        report = json.loads(self.run_command(led, "restore", "--from", source))
        self.assertEqual((report["restored"]["commit"], report["state"], led.ref), (tip, "QUALIFIED", tip))
        self.assertIn("no entry this replica lacks", self.run_command(led, "restore", "--from", source, code=1))

    def shown(self, led: Ledger, output: str, kind: str) -> dict:
        """What the approving human is shown: the report itself, with what it says of a retirement (C-RET, case (7))."""

        directory = Path(output.split("prepared in ")[1].splitlines()[0])
        self.assertEqual(directory.parent, led.home.root / "state" / led.name / "recovery")
        self.assertEqual(directory.stat().st_mode & 0o777, 0o700)
        report = json.loads((directory / "report.json").read_bytes())
        self.assertEqual(report["retirement"], NO_RETIREMENT_SHOWN)
        self.assertGreaterEqual(output.count(NO_RETIREMENT_SHOWN), 2, "as a sentence, and in the report")
        self.assertIn(json.dumps(report, indent=2, sort_keys=True), output)
        self.assertIn(kind, output)
        rec = json.loads((directory / "record.json").read_bytes())
        for a in rec["fields"]["abandoned"]:
            self.assertIn(f"  {a['position']} {a['digest']} {a['status']}\n", output)
        return rec

    def test_each_record_on_each_preparation_path(self) -> None:
        """A resolution in place needs a ledger of several witnesses: the next test has it."""

        for kind, named in ((RESOLUTION, True), (LOSS, True), (LOSS, False)):
            with self.subTest(kind=kind, source=named):
                led = self.ledger()
                if named:
                    x, y, source = self.forked(led, ["a0"] if kind == LOSS else [])
                else:
                    led.read()
                    x, source = led.stray("a0"), None
                before = led.ref
                out = self.run_command(led, "recover", kind, "--actor", self.human(),
                                       *(["--from", source] if named else []))
                self.assertEqual(led.ref, before)
                rec = self.shown(led, out, kind)
                self.assertEqual([a["digest"] for a in rec["fields"]["abandoned"]], [x.digest])
                self.assertEqual(str(source) in out, named)
                directory = Path(out.split("prepared in ")[1].splitlines()[0])
                self.assertIn("cannot read", self.run_command(led, "recover", "--admit", directory, code=1))
                report = json.loads(self.run_command(led, "recover", "--admit", self.signed_in(out)))
                self.assertEqual((report["admitted"], report["position"]), (kind, 2 if named else 1))
                self.assertNotIn("showing_changed", report)
                self.assertEqual(led.state(), "QUALIFIED")
                self.works(led)

    def team(self, led: Ledger):
        """The commands over a ledger whose witnesses only a fixture reaches."""

        return mock.patch.object(cli.Composition, "admission", lambda composition: led.admission())

    def test_both_showings_when_a_witness_answers_since(self) -> None:
        for named in (True, False):
            with self.subTest(source=named):
                led = self.ledger("TEAM")
                if named:
                    _, _, source = self.forked(led, [], ["a1", "a2"])
                else:
                    led.read()
                    led.stray("a1")
                    source = None
                with self.team(led):
                    led.silence("a0") if named else None
                    out = self.run_command(led, "recover", RESOLUTION, "--actor", self.human(),
                                           *(["--from", source] if named else []))
                    self.shown(led, out, RESOLUTION)
                    directory = self.signed_in(out)
                    if named:
                        self.assertIn("witnesses that did not answer:\n  a0 GIT", out)
                        led.answer("a0")
                    report = json.loads(self.run_command(led, "recover", "--admit", directory))
                self.assertEqual("showing_changed" in report, named)
                if named:
                    self.assertEqual((report["prepared_on"]["not_responding"], report["judged_on"]["not_responding"]),
                                     (["a0"], []))
                self.works(led)

    def test_a_loss_says_what_the_replica_cannot_show(self) -> None:
        """Finding F-H-8: a change of witnesses that the kept chain lacks cannot be ruled out, and one that a lost head's
        own chain shows is named, with the way back: a copy that holds it."""

        for change in (False, True):
            with self.subTest(change=change):
                led = self.ledger("TEAM")
                led.read()
                if change:
                    led.admit(led.redesignation(led.witnesses("TEAM", "b")))
                    led.read()
                    lost = led.chain().entries[1]
                else:
                    lost = self.grow(led)
                source = self.clone(led)
                led.rewind()
                with self.team(led):
                    out = self.run_command(led, "recover", LOSS, "--actor", self.human())
                    self.assertIn(cli.CHANGE_NOT_RULED_OUT, out)
                    self.assertEqual("name it with --from" in out, change)
                    self.assertEqual(out.count(f"  1 {lost.digest} to b0, b1, b2: LAST\n"), int(change))
                    if change:
                        report = json.loads(self.run_command(led, "restore", "--from", source))
                        self.assertEqual((report["restored"]["digest"], report["state"]), (lost.digest, "QUALIFIED"))
        led = self.ledger()
        x, y, source = self.forked(led, [])
        self.assertNotIn(cli.CHANGE_NOT_RULED_OUT, self.run_command(
            led, "recover", RESOLUTION, "--actor", self.human(), "--from", source), "a resolution rests on a proof")

    def test_a_prepared_record_that_was_edited(self) -> None:
        led = self.ledger()
        x, y, source = self.forked(led, [])
        directory = self.signed_in(self.run_command(led, "recover", RESOLUTION, "--actor", self.human(), "--from", source))
        before = led.ref
        for name, edit in (("record.json", lambda r: {**r, "recorded_at": "2026-01-01T00:00:00Z"}),
                           ("source.json", lambda s: {**s, "commit": led.chain().entries[0].commit}),
                           ("record.json", lambda r: {**r, "kind": "LINEAGE_RETIREMENT"})):
            path = directory / name
            kept = path.read_bytes()
            path.write_text(json.dumps(edit(json.loads(kept))))
            with self.subTest(name):
                self.assertIn("refused", self.run_command(led, "recover", "--admit", directory, code=1))
            path.write_bytes(kept)
        kept = (directory / "source.json").read_bytes()
        (directory / "source.json").unlink()
        self.assertIn("refused", self.run_command(led, "recover", "--admit", directory, code=1))
        (directory / "source.json").write_bytes(kept)
        self.assertEqual(led.ref, before)
        self.assertEqual(json.loads(self.run_command(led, "recover", "--admit", directory))["position"], 2)

    def test_what_the_commands_refuse(self) -> None:
        led = self.ledger()
        x, y, source = self.forked(led, [])
        actor = ("--actor", self.human())
        for command, why in (
                (("restore", "--from", source), "takes a FORK_RESOLUTION"),
                (("restore", "--from", "copy.git"), "not an absolute path"),
                (("recover", LOSS, *actor, "--from", source), "not a LEDGER_LOSS"),
                (("recover", RESOLUTION, "--from", source), "needs --actor"),
                (("recover", RESOLUTION, "--actor", "human:SHA256:nobody", "--from", source), "not a human key in force"),
                (("recover", RESOLUTION, *actor), "only by a LEDGER_LOSS"),
                (("recover", RESOLUTION, *actor, "--head", y.commit), "drops the unfinished recovery records"),
                (("recover", "WITNESS_SET_REDESIGNATION", *actor), "a new witness set is named by"),
                (("recover", "LINEAGE_RETIREMENT", *actor), "only LEDGER_LOSS or FORK_RESOLUTION or WITNESS"),
                (("recover",), "exactly one of"),
                (("recover", RESOLUTION, "--admit", self.root), "exactly one of"),
                (("recover", "--admit", self.root), "cannot read"),
                (("recover", "--admit", self.root, "--from", source), "from the prepared record")):
            with self.subTest(command=command[:2], why=why):
                before = self.evidence(led)
                self.assertIn(why, self.run_command(led, *command, code=1))
                self.assertEqual(self.evidence(led), before)

    def test_an_interrupted_record_is_not_replaced(self) -> None:
        """Preparing in place says that the next start completes it."""

        led = self.ledger()
        led.read()
        led.stray("a0")
        self.kill(lambda: led.admit(led.loss()), 0)
        self.assertIn("the next ordinary start completes it",
                      self.run_command(led, "recover", LOSS, "--actor", self.human(), code=1))


if __name__ == "__main__":
    unittest.main()
