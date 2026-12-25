"""Phase H part H1d-1 (plan §3.3, readings HR17 to HR21; Manual §23.3, §23.4 and §23.8 as amendments A23 and A24 have
them): a change of witness set leaves one current version when Admission is killed before any durable write, when a
write fails, when witnesses are silent, and when two homes change the set at once. A write is one call that retains a
file, moves the ledger or raises the mark; what a power cut leaves inside one is not tested here. Every claim is tested
at the real owner, on fixture ledgers in each deployment class. Expected values are the Manual's and the readings'."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import json
import shutil
import threading
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from ssds.admission import engine
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid
from ssds.core.api.v1 import canonical_json
from ssds.derivation import consequences
from ssds.ledger import append as ledger_append
from ssds.ledger import qualification
from ssds.ledger.append import HostKey, append_entry, write_retirement
from ssds.ledger.qualification import (SCOPE_FORMAT, Notice, currentness, gate_qualification_receipt, host_keys,
                                       lineage_witnesses, qualify_gate_receipt, qualify_segments)
from ssds.ledger.read import read_chain, with_id

from ._fixtures import entry, init_repo, plant_mark
from .test_phase_h_h1b import QUORUMS, SHAPE, Access, Fixture, Killed, Ledger, each

KINDS = ("redesignation", "loss")  # the two changes of witness set


class Durable:
    """Every durable write from the append on, in order: ``("entry", "")``, ``("notice", witness)``, ``("checkpoint",
    witness)``, ``("mark", "")``. ``fault`` is raised in place of write number ``cut``, and of each later one if
    ``lasting``; ``after`` is called once each write is done."""

    def __init__(self, cut: int | None = None, fault: type[BaseException] = Killed, lasting: bool = False,
                 after=lambda write: None) -> None:
        self.done: list[tuple[str, str]] = []
        self.cut, self.fault, self.lasting, self.after, self.fired = cut, fault, lasting, after, 0

    def _watched(self, real, name):
        def write(*args, **kw):
            at = name(args)
            number = len(self.done)
            self.done.append(at)
            if self.cut is not None and (number == self.cut or self.lasting and number > self.cut):
                self.fired += 1
                raise self.fault("the write fails here")
            out = real(*args, **kw)
            self.after(at)
            return out
        return write

    @contextlib.contextmanager
    def __call__(self):
        kinds = {".notice": "notice", ".json": "checkpoint", "": "statement"}
        held = lambda args: (kinds[Path(args[1]).suffix], args[0].parent.name.split("-", 1)[1])  # noqa: E731
        with mock.patch.object(engine, "append_entry", self._watched(engine.append_entry, lambda a: ("entry", ""))), \
                mock.patch.object(ledger_append, "retain", self._watched(ledger_append.retain, held)), \
                mock.patch.object(qualification, "publish_private", self._watched(
                    qualification.publish_private, lambda a: ("mark", ""))):
            yield self


class Case(Fixture):
    """A change of ``led``'s set ``a`` to a new set ``b``, and the readers of every copy of the ledger."""

    def change(self, cls: str, kind: str, new: str = "b") -> tuple[Ledger, dict]:
        """A ledger its home reads as current, and a change of ``kind`` ready to be admitted; a loss abandons ``x``, which
        the old set admitted and this home lost."""

        led = self.ledger(cls)
        led.read()
        led.x = led.stray() if kind == "loss" else None
        if kind == "loss":
            led.forget_mark()
        model = led.witnesses(cls, new)
        return led, led.loss(witnesses=model) if kind == "loss" else led.redesignation(model)

    def views(self, led: Ledger) -> dict[str, tuple[int, str]]:
        """What each copy's reader takes as current now: this home's, a clone's with no mark, an older copy's that ends
        before the change, and one that ends in ``x``."""

        chain, out = led.chain(), {}
        copies = {"home": chain, "clone": chain, "older": read_chain(led.repository, led.name, chain.entries[0].commit)}
        if getattr(led, "x", None) is not None:
            copies["x"] = read_chain(led.repository, led.name, led.x.commit)
        for name, copied in copies.items():
            reports, statements = Access(led).witness_reports(lineage_witnesses(copied))
            mark = led.home.high_water(led.name).get() if name == "home" else None
            held = currentness(copied, reports, statements, mark)
            if held.current:
                out[name] = (held.head, held.head_digest)
        return out

    def one_version(self, led: Ledger) -> dict[str, tuple[int, str]]:
        """Never two current versions, and never one of them a head the ledger's own reader sees abandoned."""

        views = self.views(led)
        self.assertLessEqual(len(set(views.values())), 1, views)
        return views

    def noted(self, led: Ledger, position: int, prefix: str = "") -> list[str]:
        """The witnesses that hold the entry at ``position`` with its notice."""

        chain = led.chain()
        reading = led.admission().reading(chain, led.folders)
        return sorted(w.id for w in reading.holding(position) if w.id.startswith(prefix))

    def ordered(self, led: Ledger):
        """After each write: one version, and nothing at a new witness while the old set lacks its quorum."""

        def after(write) -> None:
            self.one_version(led)
            if write[1].startswith("b"):
                self.assertGreaterEqual(len(self.noted(led, 1, "a")), SHAPE[led.cls][1], "a new witness was written first")
        return after

    def complete(self, led: Ledger, new: int | None = None) -> None:
        """The change is held, with its notice, by every witness of the old set and by ``new`` of the new one (every one
        by default), and is what every copy reads or refuses."""

        n = SHAPE[led.cls][0]
        self.assertEqual((led.read().state, led.read().head, led.read().provisional), ("QUALIFIED", 1, None))
        self.assertEqual([len(self.noted(led, 1, prefix)) for prefix in "ab"], [n, n if new is None else new])
        views = self.one_version(led)
        self.assertEqual(set(views), {"home", "clone"})

    def start(self, led: Ledger) -> None:
        """An ordinary start: it completes what it may, and appends nothing."""

        length = len(led.chain().entries)
        with contextlib.suppress(AdmissionHalted):
            led.admission().held_head()
        self.assertEqual(len(led.chain().entries), length)

    def killed(self, cls: str, kind: str, cut: int) -> tuple[Ledger, dict]:
        led, rec = self.change(cls, kind)
        fault = Durable(cut, after=self.ordered(led))
        with fault(), self.assertRaises(Killed):
            led.admit(rec)
        self.assertEqual(fault.fired, 1, "the fault fired")
        return led, rec

    def cuts(self, cls: str) -> int:
        return 2 + 4 * SHAPE[cls][0]

    def alter(self, led: Ledger, w: str, position: int, change) -> None:
        """Replace the notice ``w`` keeps for ``position`` by what ``change`` makes of its bytes; None removes it."""

        (path,) = led.at(w).directory(led.name).glob(f"{position:012d}-*.notice")
        data = change(path.read_bytes())
        path.unlink()
        if data is not None:
            path.write_bytes(data)


# -- HR20, HR21: every crash point --------------------------------------------------------------------------------------


class Killing(Case):
    """Killed before every durable write, or with that write failing, and started again."""

    def order(self, cls: str) -> list[tuple[str, str]]:
        ids = [f"{p}{i}" for p in "ab" for i in range(SHAPE[cls][0])]
        return [("entry", ""), *((what, w) for w in ids for what in ("notice", "checkpoint")), ("mark", "")]

    def every_cut(self, cls: str) -> None:
        for kind in KINDS:
            led, rec = self.change(cls, kind)
            seen = Durable(after=self.ordered(led))
            with seen():
                self.assertEqual(led.admit(rec), 1)
            self.assertEqual(seen.done, self.order(cls), "the old set first, and at each witness the notice first")
            self.complete(led)
            for cut in range(self.cuts(cls)):
                with self.subTest(kind=kind, cut=cut):
                    led, rec = self.killed(cls, kind, cut)
                    self.one_version(led)
                    new = len(self.noted(led, 1, "b")) if cut else 0
                    if cut == 0:  # nothing happened: the same request is admitted by its identity
                        self.assertEqual(len(led.chain().entries), 1)
                        self.assertEqual(led.admit(rec), 1)
                    else:
                        with Durable(after=self.ordered(led))():
                            self.start(led)
                    # admitted by the kill already: a new witness that missed it is a lost one, and gets nothing later
                    self.complete(led, new if new >= SHAPE[cls][1] else None)

    def test_local_trust(self) -> None:
        self.every_cut("LOCAL_TRUST")

    def test_team(self) -> None:
        self.every_cut("TEAM")

    def test_hardened(self) -> None:
        self.every_cut("HARDENED")

    def every_failure(self, cls: str) -> None:
        """One write that fails, and every write from one on: Admission goes on as far as the rule lets it, and the next
        start does the rest. A new witness that missed its only write is a lost one: it gets nothing later."""

        for kind in KINDS:
            for lasting in (False, True):
                for cut in range(1, self.cuts(cls)):
                    with self.subTest(kind=kind, lasting=lasting, cut=cut):
                        led, rec = self.change(cls, kind)
                        fault = Durable(cut, OSError, lasting, self.ordered(led))
                        with fault(), contextlib.suppress(AdmissionHalted, OSError):
                            led.admit(rec)
                        self.assertGreaterEqual(fault.fired, 1)
                        self.start(led)
                        held = led.read()
                        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", 1, None))
                        self.assertEqual(len(self.noted(led, 1, "a")), SHAPE[cls][0])
                        self.assertGreaterEqual(len(self.noted(led, 1, "b")), SHAPE[cls][1])
                        self.assertEqual(set(self.one_version(led)), {"home", "clone"})

    def test_failures_local_trust(self) -> None:
        self.every_failure("LOCAL_TRUST")

    def test_failures_team(self) -> None:
        self.every_failure("TEAM")

    def test_failures_hardened(self) -> None:
        self.every_failure("HARDENED")


class Silent(Case):
    """Started again with witnesses that do not answer, or with a later head at the old set."""

    def started(self, cls: str) -> None:
        n, q_a, r, _ = SHAPE[cls]
        for kind in KINDS:
            for cut in range(1, self.cuts(cls) - 1):
                for prefix in "ab":
                    for silent in sorted({1, n - r + 1}):
                        with self.subTest(kind=kind, cut=cut, prefix=prefix, silent=silent):
                            led, _ = self.killed(cls, kind, cut)
                            ids = [f"{prefix}{i}" for i in range(silent)]
                            before = self.noted(led, 1)
                            led.silence(*ids)
                            admitted = self.one_version(led).get("clone", (0,))[0] == 1
                            self.start(led)
                            self.one_version(led)
                            if n - silent < r and not admitted:
                                self.assertEqual(set(self.noted(led, 1)), {w for w in before if w not in ids},
                                                 "nothing is written while a set gives too few answers")
                            elif not admitted:
                                self.assertEqual(led.read().head, 1)
                            led.answer(*ids)
                            self.start(led)
                            self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 1))
                            self.assertEqual(len(self.noted(led, 1, "a")), n, "a returning old witness gets the notice")
                            self.one_version(led)

    def test_local_trust(self) -> None:
        self.started("LOCAL_TRUST")

    def test_team(self) -> None:
        self.started("TEAM")

    def test_hardened(self) -> None:
        self.started("HARDENED")

    @each()
    def test_a_head_added_meanwhile_stops_the_completion(self, led: Ledger) -> None:
        cls = led.cls
        for kind in KINDS:
            for cut in range(1, self.cuts(cls) - 1):
                with self.subTest(kind=kind, cut=cut):
                    led, _ = self.killed(cls, kind, cut)
                    admitted = self.views(led).get("clone", (0,))[0] == 1
                    tip = led.rewind()
                    z = led.append()
                    led.hold(z, "a0")
                    led.move(tip)
                    before = self.noted(led, 1)
                    self.start(led)
                    if admitted:
                        self.assertEqual(led.read().head, 1, "it was admitted before the head came")
                    else:
                        self.assertEqual(self.noted(led, 1), before, "nothing is written past a head that stops it")
                        self.assertNotEqual((led.read().state, led.read().head), ("QUALIFIED", 1))


# -- HR17, HR18: the notice and its reading ------------------------------------------------------------------------------


class Notices(Case):
    def spoiled(self, led: Ledger, position: int):
        """What may lie where a notice should, and does not count as one."""

        stranger = HostKey.generate()
        chain = led.chain()
        last = chain.entries[position]
        other = {**json.loads(last.entry_json), "ledger_id": "another"}
        data = canonical_json(other)
        yield "none", lambda data: None
        yield "cut", lambda data: data[: len(data) // 2]
        yield "empty", lambda data: b"{}"
        yield "another entry's", lambda data: Notice.of(chain.entries[0]).encode()
        yield "another ledger's", lambda _: Notice(data, led.key.sign(qualification.entry_message(data))).encode()
        yield "forged", lambda _: Notice(last.entry_json, stranger.sign(
            qualification.entry_message(last.entry_json))).encode()
        yield "a scope it does not reference", lambda data: canonical_json({**json.loads(data), "scope": "{}"})
        yield "another member", lambda data: canonical_json({**json.loads(data), "note": 1})

    @each()
    def test_a_change_is_held_only_with_its_notice(self, led: Ledger) -> None:
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        mark = led.home.high_water(led.name).path.read_bytes()
        new = [f"b{i}" for i in range(SHAPE[led.cls][0])]
        for name, spoil in self.spoiled(led, 1):
            with self.subTest(notice=name):
                for w in new:
                    self.alter(led, w, 1, spoil)
                self.assertEqual(self.views(led), {}, "neither the change nor the head before it is current")
                reading = led.admission().reading(led.chain())
                self.assertTrue(reading.shown(1), "this host's mark shows it")
                led.forget_mark()
                reading = led.admission().reading(led.chain())
                self.assertFalse(reading.shown(1))
                self.assertEqual(reading._count(reading.replica, 1), "POSSIBLY_ADMITTED",
                                 "a copy without its notice still speaks against 'never'")
                led.home.high_water(led.name).path.write_bytes(mark)
                for w in new:
                    path = next(led.at(w).directory(led.name).glob("*.json")).with_suffix(".notice")
                    path.unlink(missing_ok=True)
                self.start(led)  # the notice alone, beside the checkpoint each holds
                self.complete(led)

    @each()
    def test_a_quorum_without_notices_is_none(self, led: Ledger) -> None:
        """The whole old set holds the change's checkpoint and takes no notice: the new set gets nothing (HR20)."""

        led.read()
        old = [f"a{i}" for i in range(SHAPE[led.cls][0])]
        led.hold(led.append(led.changing(led.witnesses(led.cls, "b"))), *old, noted=False)
        for w in old:
            (path,) = led.at(w).directory(led.name).glob("000000000001-*.json")
            path.with_suffix(".notice").write_bytes(b"{}")
        self.start(led)
        self.assertEqual(led.holders(1), old)

    @each()
    def test_one_that_cannot_be_read_raises(self, led: Ledger) -> None:
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        self.alter(led, "b0", 1, lambda data: None)
        (path,) = led.at("b0").directory(led.name).glob("*.json")
        notice = path.with_suffix(".notice")
        notice.mkdir()
        with self.assertRaises(OSError):
            led.at("b0").read(led.name)
        notice.rmdir()
        self.assertIsNone(led.at("b0").read(led.name)[0].notice, "none is there")
        notice.symlink_to(notice.with_name("nowhere"))
        with self.assertRaises(OSError):
            led.at("b0").read(led.name)

    @each()
    def test_a_ledger_changed_before_there_were_notices(self, led: Ledger) -> None:
        """While the change is its last entry it reads ``UNQUALIFIED`` until a start writes them, with the mark or without
        it; under a later entry nothing depends on them, and they are written all the same."""

        for later in (False, True):
            for marked in (True, False):
                with self.subTest(later=later, marked=marked):
                    led = self.ledger(led.cls)
                    change = led.append(led.changing(led.witnesses(led.cls, "b")))
                    for prefix in "ab":
                        led.hold(change, *(f"{prefix}{i}" for i in range(SHAPE[led.cls][0])), noted=False)
                    if marked:
                        plant_mark(led.home.high_water(led.name), 1, change.digest)
                    if later:
                        led.hold(led.append(), *(f"b{i}" for i in range(SHAPE[led.cls][0])))
                    self.assertEqual(led.state(), "QUALIFIED" if later else "UNQUALIFIED")
                    self.start(led)
                    self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1 + later))
                    self.assertEqual(len(self.noted(led, 1)), 2 * SHAPE[led.cls][0])

    @each()
    def test_a_notice_is_no_part_of_its_checkpoint(self, led: Ledger) -> None:
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        (held,) = led.at("b0").read(led.name)
        self.assertIsNotNone(held.notice)
        bare = qualification.replace(held, notice=None)
        self.assertEqual((held, hash(held), held.to_json()), (bare, hash(bare), bare.to_json()))
        self.assertNotIn("notice", held.to_json())

    @each()
    def test_an_unfinished_change_abandons_nothing(self, led: Ledger) -> None:
        """F-H-4: the old set holds the loss, the new one nothing. Its own reader does not take ``x`` as abandoned, and
        the rule of ``/1`` receipts, kept as it was, does."""

        led, _ = self.killed(led.cls, "loss", 1 + 2 * SHAPE[led.cls][0])
        chain = led.chain()
        reports, _ = Access(led).witness_reports(lineage_witnesses(chain))
        keys = host_keys(chain)
        self.assertEqual(qualify_segments(chain, reports, keys).state, "FORK")
        old = qualification._by_segments(chain, reports, keys, None, v1=True)
        self.assertEqual((old.state, old.head, old.provisional), ("QUALIFIED", 0, 1))

    def test_receipts_made_before_and_after_a_change_replay_alike(self) -> None:
        """A receipt keeps no notice: one made at a change qualifies it by the rule it was made under."""

        led = self.ledger("TEAM")
        chain, first = led.chain(), []
        for _ in range(2):
            chain, held = led.chain(), led.read()
            reports, statements = Access(led).witness_reports(lineage_witnesses(chain))
            receipt = json.loads(json.dumps(gate_qualification_receipt(reports, statements, None)))
            first.append((chain, receipt, held))
            if held.head == 0:
                led.admit(led.redesignation(led.witnesses("TEAM", "b")))
        for chain, receipt, held in first:
            with self.subTest(head=held.head):
                again = qualify_gate_receipt(led.chain() if held.head else chain, receipt, held.head, held.head_digest)
                self.assertEqual((again.state, again.head, again.provisional), ("QUALIFIED", held.head, None))


# -- HR19: a new set is entirely new -------------------------------------------------------------------------------------


class NewSet(Case):
    def refused(self, led: Ledger, model: dict, why: str) -> None:
        """At the preparation and at the admission of a redesignation, and of a loss."""

        before = led.ref
        with self.assertRaisesRegex(EntryInvalid, why):
            led.admission().prepare_redesignation(model)
        with self.assertRaisesRegex((EntryInvalid, AdmissionHalted), why):
            led.admit(led.changing(model))
        self.assertEqual(led.ref, before)
        x = led.stray()
        led.forget_mark()
        before = led.ref
        with self.assertRaisesRegex(EntryInvalid, why):
            led.admission().prepare_loss(model)
        with self.assertRaisesRegex((EntryInvalid, AdmissionHalted), why):
            led.admit(led.naming(model))
        self.assertEqual(led.ref, before)
        for w in led.model["witnesses"]:  # as it was
            for path in led.at(w["id"]).directory(led.name).glob(f"{x.position:012d}-*"):
                path.unlink()

    def member(self, model: dict, **changes) -> dict:
        return {**model, "witnesses": [{**model["witnesses"][0], **changes}, *model["witnesses"][1:]]}

    @each()
    def test_it_shares_nothing_with_a_set_of_the_ledger(self, led: Ledger) -> None:
        new, old = led.witnesses(led.cls, "b"), led.model["witnesses"][0]
        again = "identifier or the location of another witness"
        self.refused(led, self.member(new, id=old["id"]), again)
        self.refused(led, self.member(new, location=old["location"]), again)
        if led.cls != "LOCAL_TRUST":
            self.refused(led, self.member(new, **old), again)  # a witness kept
            self.refused(led, self.member(new, location=new["witnesses"][1]["location"]), again)
        led.admit(led.redesignation(new))
        with self.assertRaisesRegex(EntryInvalid, again):  # nor with a set replaced earlier
            led.admission().prepare_redesignation(self.member(led.witnesses(led.cls, "c"), location=old["location"]))

    @each()
    def test_nor_with_one_that_a_notice_names(self, led: Ledger) -> None:
        """An older copy: its old set shows the notice of a change its chain lacks."""

        led, rec = self.change(led.cls, "redesignation")
        led.admit(rec)
        led.rewind(), led.forget_mark()
        taken = led.witnesses(led.cls, "c")
        led.empty("b0")
        # where its set shows that it never took effect a redesignation is judged, and a loss otherwise (HR22)
        prepare = led.admission().prepare_redesignation if led.cls == "LOCAL_TRUST" else led.admission().prepare_loss
        with self.assertRaisesRegex(EntryInvalid, "identifier or the location of another witness"):
            prepare(self.member(taken, id="b0"))

    @each()
    def test_each_of_its_witnesses_answers_and_holds_nothing(self, led: Ledger) -> None:
        new = led.witnesses(led.cls, "b")
        folder = led.at("b0").directory(led.name)
        for name in (f"{0:012d}-{'0' * 64}.json", f"{0:012d}-{'0' * 64}.notice", "RETIREMENT"):
            with self.subTest(holds=name):
                (folder / name).write_bytes(b"{}")  # not readable as one: it is something all the same
                self.refused(led, new, "already holds something")
                (folder / name).unlink()
        folder.rmdir()
        elsewhere = self.home.root / f"{led.name}-elsewhere"
        elsewhere.mkdir()
        folder.symlink_to(elsewhere)  # its own folder is there, and what it would keep lies in the SSDS home
        self.refused(led, new, "behind a link")
        folder.unlink()
        led.silence("b0")
        self.refused(led, new, "does not answer|of an existing folder")

    @each()
    def test_it_is_asked_again_after_the_last_wait(self, led: Ledger) -> None:
        for kind in KINDS:
            for what in ("silent", "shut", "written", "linked", "moved"):
                if what == "moved" and led.cls != "LOCAL_TRUST":
                    continue  # only a FILE witness names a place on this host
                with self.subTest(kind=kind, what=what):
                    led, rec = self.change(led.cls, kind)
                    elsewhere = self.home.root / f"{led.name}-elsewhere"
                    elsewhere.mkdir()
                    real, before = type(led.home.high_water(led.name)).moving, led.ref

                    @contextlib.contextmanager
                    def moving(store, writing, led=led, what=what):
                        with real(store, writing) as locks:  # the wait for the mark's lock is over
                            if what == "silent":
                                led.silence("b0")
                            elif what == "shut":  # there, and nothing in it can be read
                                led.at("b0").root.chmod(0)
                                self.addCleanup(led.at("b0").root.chmod, 0o700)
                            elif what == "written":
                                led.hold(led.held, "b0")
                            elif what == "linked":
                                led.at("b0").directory(led.name).rmdir()
                                led.at("b0").directory(led.name).symlink_to(elsewhere)
                            else:
                                shutil.rmtree(led.at("b0").root)
                                led.at("b0").root.symlink_to(elsewhere)
                            yield locks

                    led.held = append_entry(
                        led.repository, entry(led.name, 1, led.chain().entries[-1].digest, led.key,
                                              lifecycle=led.register(), obs=self.baseline), led.key, before)
                    led.move(before)
                    with mock.patch.object(type(led.home.high_water(led.name)), "moving", moving), \
                            self.assertRaisesRegex(AdmissionHalted, "nothing is appended"):
                        led.admit(rec)
                    self.assertEqual(led.ref, before)
                    self.assertEqual(self.views(led).get("home", (0,))[0], 0)
                    self.assertEqual(list(elsewhere.iterdir()), [])

    def test_where_a_folder_may_lie(self) -> None:
        led = self.ledger()
        new = led.witnesses("LOCAL_TRUST", "b")
        base, inside = self.root / "places", self.home.root / "elsewhere"
        repository = init_repo(self.root / "a-repository")
        for folder in (base / "plain" / led.name, inside, repository / "folder", Path(led.model["witnesses"][0]["location"]) / "in"):
            folder.mkdir(parents=True)
        (base / "link").symlink_to(base / "plain")
        named = "absolute, resolved path"
        for location, why in ((str(base / "link"), named), (f"{base}/./plain", named), (f"{base}/plain/", named),
                              ("places/plain", named), (str(base / "missing"), named),
                              (str(inside), "lies in the SSDS home"), (str(repository / "folder"), "lies in the repository"),
                              (str(repository), "lies in the repository"),
                              (str(Path(led.model["witnesses"][0]["location"]) / "in"), "contains, or lies in, witness"),
                              (str(self.root), "contains, or lies in, witness")):
            with self.subTest(location=location):
                self.refused(led, self.member(new, location=location), why)
        self.assertEqual(led.admit(led.redesignation(self.member(new, location=str(base / "plain")))), 1)

    @each()
    def test_a_loss_may_name_the_set_in_force_and_a_redesignation_not(self, led: Ledger) -> None:
        with self.assertRaisesRegex(EntryInvalid, "the one in force"):
            led.admission().prepare_redesignation(led.model)
        with self.assertRaisesRegex(EntryInvalid, "the one in force"):
            led.admit(led.changing(led.model))
        led.stray()
        led.forget_mark()
        self.assertEqual(led.admit(led.loss(witnesses=led.model)), 1)
        self.assertEqual(self.noted(led, 1), sorted(w["id"] for w in led.model["witnesses"]))
        self.assertEqual(list(led.at("a0").directory(led.name).glob("*.notice")), [], "it changed nothing: no notice")

    @each(*QUORUMS)
    def test_a_set_has_no_order(self, led: Ledger) -> None:
        """The set in force under another order of its witnesses is that set: a loss may name it so, with its bytes kept,
        and a redesignation may not (HR19)."""

        turned = {**led.model, "witnesses": led.model["witnesses"][::-1]}
        with self.assertRaisesRegex(EntryInvalid, "the one in force"):
            led.admission().prepare_redesignation(turned)
        with self.assertRaisesRegex(EntryInvalid, "the one in force"):
            led.admit(led.changing(turned))
        led.stray()
        led.forget_mark()
        for other in ([1], "a set", {}, {**turned, "witnesses": None}):  # what is no set at all is refused as one
            for prepare in (led.admission().prepare_loss, led.admission().prepare_redesignation):
                with self.assertRaisesRegex(EntryInvalid, "is not sound"):
                    prepare(other)
        for other in ({**turned, "N": str(turned["N"])}, {**turned, "more": 1}):  # nothing but the order may differ
            with self.assertRaises(EntryInvalid):
                led.admit(led.naming(other))
        self.assertEqual(led.admit(led.loss(witnesses=turned)), 1)
        self.assertEqual(led.chain().entries[1].lifecycle["fields"]["controls"]["witnesses"], turned)
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))
        self.assertEqual(list(led.at("a0").directory(led.name).glob("*.notice")), [], "it changed nothing: no notice")
        self.assertEqual(len(qualification.segments(led.chain())), 1)
        chain = led.chain()
        reports, statements = Access(led).witness_reports(lineage_witnesses(chain))
        receipt = gate_qualification_receipt(reports, statements, led.home.high_water(led.name).get())
        self.assertEqual(qualify_gate_receipt(chain, receipt, 1, chain.entries[1].digest).state, "QUALIFIED")
        self.assertEqual(led.ordinary(), 2)
        self.assertEqual(led.admit(led.redesignation(led.witnesses(led.cls, "b"))), 3)
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 3))


# -- HR20, HR21: what lies under a change, and a set that does not answer ---------------------------------------------------


class Following(Case):
    """Changes on ledgers with a history: an old loss, un-held entries, sets that are gone."""

    def model(self, led: Ledger, prefix: str = "b") -> dict:
        return led.witnesses(led.cls, prefix)

    def all(self, led: Ledger, prefix: str = "a") -> list[str]:
        return [f"{prefix}{i}" for i in range(SHAPE[led.cls][0])]

    def lossy(self, cls: str) -> tuple[Ledger, Any]:
        """A ledger that took a loss at its first set; every witness still holds what it abandoned."""

        led = self.ledger(cls)
        led.read()
        x = led.stray()
        led.forget_mark()
        self.assertEqual(led.admit(led.loss()), 1)
        return led, x

    @each()
    def test_a_change_after_an_old_loss(self, led: Ledger) -> None:
        """A24 E6: the head that loss abandoned stays at every old witness, and stops nothing."""

        for cut in (None, *range(1, self.cuts(led.cls))):
            with self.subTest(cut=cut):
                led, x = self.lossy(led.cls)
                rec = led.redesignation(self.model(led))
                if cut is None:
                    self.assertEqual(led.admit(rec), 2)
                else:
                    with Durable(cut)(), self.assertRaises(Killed):
                        led.admit(rec)
                    self.start(led)
                self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 2))
                self.assertEqual(self.noted(led, 2, "a"), self.all(led))
                self.assertGreaterEqual(len(self.noted(led, 2, "b")), SHAPE[led.cls][1])
                self.assertTrue(all(any(c.entry_digest == x.digest for c in led.at(w).read(led.name))
                                    for w in self.all(led)))

    @each()
    def test_an_old_loss_whose_witnesses_are_destroyed(self, led: Ledger) -> None:
        """The loss is finished, for ordinary entries follow it: with the mark, without it, and with the mark on a suffix
        this copy lost, which only a loss may leave behind."""

        for gone in ("emptied", "silent"):
            for mark in ("here", "none", "lost suffix"):
                with self.subTest(gone=gone, mark=mark):
                    led, _ = self.lossy(led.cls)
                    self.assertEqual((led.ordinary(), led.ordinary(), led.ordinary()), (2, 3, 4))
                    led.read()
                    (led.empty if gone == "emptied" else led.silence)(*self.all(led))
                    if mark == "none":
                        led.forget_mark()
                    if mark != "lost suffix":
                        self.assertEqual(led.admit(led.redesignation(self.model(led))), 5)
                        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 5))
                        continue
                    led.rewind()
                    if gone == "emptied":
                        rec = led.loss(witnesses=self.model(led))
                        self.assertEqual([a["position"] for a in rec["fields"]["abandoned"]], [4])
                        self.assertEqual(led.admit(rec), 4)
                        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 4))
                    else:  # it has to state the old set lost (HR24)
                        with self.assertRaisesRegex(AdmissionHalted, "gives 0 of the"):
                            led.loss(witnesses=self.model(led))

    @each()
    def test_an_old_witness_comes_back_with_what_that_loss_abandoned(self, led: Ledger) -> None:
        """Nothing shows the old loss admitted any more, but the entries after it say it was (A24 E6): the head it named
        does not stop the interrupted change."""

        led, x = self.lossy(led.cls)
        self.assertEqual(led.ordinary(), 2)
        led.empty(*self.all(led))
        led.forget_mark()
        with Durable(1)(), self.assertRaises(Killed):
            led.admit(led.redesignation(self.model(led)))
        led.forget_mark()
        led.hold(x, "a0")
        self.assertFalse(led.admission().reading(led.chain()).shown(1))
        self.start(led)
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 3))

    @each()
    def test_the_old_set_answers_again(self, led: Ledger) -> None:
        """A redesignation made while it was silent, killed: the excuse ends with the silence."""

        n, q_a, r, _ = SHAPE[led.cls]
        for later in (False, True):
            for cut in range(1, 2 + 2 * n):
                with self.subTest(later=later, cut=cut):
                    led = self.ledger(led.cls)
                    led.read()
                    led.silence(*self.all(led))
                    rec = led.redesignation(self.model(led))
                    self.assertTrue(rec["refs"])
                    with Durable(cut)(), self.assertRaises(Killed):
                        led.admit(rec)
                    admitted = len(self.noted(led, 1, "b")) >= q_a
                    led.answer(*self.all(led))
                    if later:
                        tip = led.rewind()
                        led.hold(led.append())
                        led.move(tip)
                    before = self.noted(led, 1)
                    self.start(led)
                    if admitted or not later:
                        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))
                        self.assertEqual(self.noted(led, 1, "a"), self.all(led))
                    else:
                        self.assertEqual(self.noted(led, 1), before)
                        self.assertNotEqual((led.state(), led.read().head), ("QUALIFIED", 1))

    @each()
    def test_an_old_set_that_is_gone_or_nearly(self, led: Ledger) -> None:
        n, _, r, _ = SHAPE[led.cls]
        for answering in range(r):  # below its read quorum, each number of them
            for cut in (None, *range(1, 2 + 2 * (answering + n))):
                with self.subTest(answering=answering, cut=cut):
                    led = self.ledger(led.cls)
                    led.read()
                    led.silence(*self.all(led)[answering:])
                    rec = led.redesignation(self.model(led))
                    if cut is None:
                        self.assertEqual(led.admit(rec), 1)
                    else:
                        with Durable(cut)(), self.assertRaises(Killed):
                            led.admit(rec)
                        self.start(led)
                    self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))
                    self.assertEqual(self.noted(led, 1, "a"), self.all(led)[:answering])
                    self.assertGreaterEqual(len(self.noted(led, 1, "b")), SHAPE[led.cls][1])

    @each(*QUORUMS)
    def test_a_witness_of_a_set_that_is_gone_answers_and_cannot_be_written(self, led: Ledger) -> None:
        led.read()
        led.silence(*self.all(led)[1:])
        rec = led.redesignation(self.model(led))
        with mock.patch.object(engine, "_writable", lambda file, ledger: not file.root.name.endswith("a0")), \
                self.assertRaisesRegex(AdmissionHalted, "a witness that answers cannot be written"):
            led.admit(rec)
        self.assertEqual(len(led.chain().entries), 1)

    @each(*QUORUMS)
    def test_its_last_witness_that_answers_must_hold_the_change(self, led: Ledger) -> None:
        """The old set is excused, and the write to the one witness of it that answers fails: the new set waits (HR20)."""

        for cut in (1, 2):
            with self.subTest(cut=cut):
                led = self.ledger(led.cls)
                led.read()
                led.silence(*self.all(led)[1:])
                rec = led.redesignation(self.model(led))
                fault = Durable(cut, OSError)
                with fault(), contextlib.suppress(AdmissionHalted):
                    led.admit(rec)
                self.assertEqual((fault.fired, self.noted(led, 1)), (1, []))
                self.start(led)
                self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))

    @each()
    def test_a_change_over_an_unfinished_one(self, led: Ledger) -> None:
        """A chain no command makes: neither change is held. Nothing is written for the second one (HR21), and the first
        is no ordinary entry that the second may leave un-held (HR18)."""

        led.read()
        for prefix in "bc":
            led.append(led.changing(led.witnesses(led.cls, prefix)))
        self.assertTrue(led.read().critical)
        self.start(led)
        self.assertEqual([led.holders(p) for p in (1, 2)], [[], []])

    @each()
    def test_over_an_entry_that_is_not_held(self, led: Ledger) -> None:
        """Every pairing of the three records with what lies beside that entry (A24 E3), whoever signed it."""

        lawful = {"admitted": "loss", "never admitted": "resolution", "none": "redesignation"}
        for mine in (True, False):
            for sibling, allowed in lawful.items():
                if led.cls == "LOCAL_TRUST" and sibling == "never admitted":
                    continue  # one witness: what it shows is admitted
                for kind in lawful.values():
                    with self.subTest(mine=mine, sibling=sibling, kind=kind):
                        led = self.ledger(led.cls)
                        led.read()
                        x = None if sibling == "none" else led.stray(*(["a0"] if sibling == "never admitted" else []))
                        y = led.append(key=led.key if mine else led.other)
                        before = led.ref
                        make = lambda: led.redesignation(self.model(led)) if kind == "redesignation" \
                            else getattr(led, kind)()  # noqa: E731, B023
                        if kind != allowed:
                            with self.assertRaises((AdmissionHalted, EntryInvalid)):
                                led.admit(make())
                            if mine and sibling == "none":
                                continue  # the start that came before completed the entry itself
                            self.assertEqual(led.ref, before)
                            continue
                        if mine and kind == "redesignation":
                            rec = led.changing(self.model(led))  # any start would first complete it
                            with mock.patch.object(Admission, "_completable", return_value=None):
                                self.assertEqual(led.admit(rec), 2)
                        else:
                            self.assertEqual(led.admit(make()), 2)
                        chain, held = led.chain(), led.read()
                        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", 2, None))
                        self.assertEqual((chain.entries[1].digest, chain.entries[2].entry["prev"]), (y.digest, y.digest))
                        fields = chain.entries[2].lifecycle["fields"]
                        self.assertEqual([a["digest"] for a in fields.get("abandoned", [])], [x.digest] if x else [])
                        flags = consequences(chain, self.trees).findings
                        self.assertEqual([f for f in flags if f.attention == "CRITICAL"], [])

    @each()
    def test_a_change_over_another_hosts_entry_killed(self, led: Ledger) -> None:
        for cut in range(1, self.cuts(led.cls)):
            with self.subTest(cut=cut):
                led = self.ledger(led.cls)
                led.read()
                led.append(key=led.other)
                rec = led.redesignation(self.model(led))
                with Durable(cut)(), self.assertRaises(Killed):
                    led.admit(rec)
                self.start(led)
                self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 2))
                self.assertEqual(led.holders(1), [], "only the last entry is written")

    @each()
    def test_nothing_follows_an_unfinished_recovery_record(self, led: Ledger) -> None:
        for kind in ("loss", "resolution", "redesignation", "changing loss"):
            if led.cls == "LOCAL_TRUST" and kind == "resolution":
                continue
            with self.subTest(kind=kind):
                led = self.ledger(led.cls)
                led.read()
                if kind != "redesignation":
                    led.stray(*(["a0"] if kind == "resolution" else []))
                    if kind != "resolution":
                        led.forget_mark()
                rec = led.redesignation(self.model(led)) if kind == "redesignation" else led.resolution() \
                    if kind == "resolution" else led.loss(**({"witnesses": self.model(led)} if "changing" in kind else {}))
                with Durable(1)(), self.assertRaises(Killed):
                    led.admit(rec)
                before = led.ref
                with mock.patch.object(Admission, "_completable", return_value=None):
                    for make in (led.loss, led.resolution, lambda: led.redesignation(self.model(led, "c"))):
                        with self.assertRaisesRegex(AdmissionHalted, "nothing follows an unfinished recovery record"):
                            make()
                    for _, ready in self.requests(led):  # and at the gate itself
                        with self.assertRaises(AdmissionHalted):
                            led.admit(ready)
                    with self.assertRaises(AdmissionHalted):
                        led.ordinary()
                self.assertEqual(led.ref, before)
                self.start(led)
                self.assertEqual(led.ordinary(), 2, "a start completes it, and work goes on")

    @each(*QUORUMS)
    def test_a_named_head_admitted_after_the_append(self, led: Ledger) -> None:
        """S-21: a resolution's head is counted again before the writes, and no longer proved never admitted."""

        led.read()
        x, before = led.stray("a0"), []

        def after(write) -> None:
            if write[0] == "entry":
                led.hold(x)
                before.append(led.ref)

        with Durable(after=after)(), self.assertRaises(AdmissionHalted):
            led.admit(led.resolution())
        self.assertEqual((led.holders(1), led.ref), ([], before[0]))
        self.start(led)
        self.assertEqual(led.holders(1), [])

    @each()
    def test_a_retirement_shown_between_the_two_sets(self, led: Ledger) -> None:
        """HR12: asked after the last look before a write, the one between the sets included."""

        led.read()
        rec, statement = led.redesignation(self.model(led)), self.signed(led)

        def after(write) -> None:
            if write == ("checkpoint", self.all(led)[-1]):
                write_retirement(led.at("a0"), statement)

        with Durable(after=after)(), self.assertRaises(AdmissionHalted):
            led.admit(rec)
        self.assertEqual((self.noted(led, 1), led.state()), (self.all(led), "RETIRED"))
        self.start(led)
        self.assertEqual(self.noted(led, 1, "b"), [])


class Scoped(Case):
    """A loss that must be held at a set between: its scope is written here, for the gate builds one from H1d-2 on."""

    def scoped(self, cls: str, lost: bool = False, changed: bool = False) -> Ledger:
        """``changed``: what the loss abandons is itself a change, whose notice no witness has yet."""

        led = self.ledger(cls)
        led.read()
        if changed:
            x = led.append(led.changing(led.witnesses(cls, "d")))
            led.hold(x, noted=False)
            led.rewind()
        else:
            x = led.stray()
        led.forget_mark()
        rec = led.loss(witnesses=led.witnesses(cls, "b"))
        between = led.witnesses(cls, "c")
        scope = canonical_json({"format": SCOPE_FORMAT, "stages": [between, led.model, rec["fields"]["controls"]["witnesses"]],
                                "lost": [between] if lost else [], "changes": [], "statement": "lost" if lost else None})
        digest = "sha256:" + hashlib.sha256(scope).hexdigest()
        rec = with_id({**rec, "refs": [{"store": "LEDGER", "digest": digest, "media_type": "application/json"}]})
        report = led.admission().reading(led.chain()).fields(self.trees)[1]
        chain = led.chain()
        objects = {rec["fields"]["report"]: report, digest: scope}
        led.x, led.record = x, append_entry(led.repository, entry(
            led.name, 1, chain.entries[-1].digest, led.key, lifecycle=rec), led.key, chain.entries[-1].commit, objects)
        return led

    @each()
    def test_the_set_between_is_written_first(self, led: Ledger) -> None:
        cls, order = led.cls, [f"{p}{i}" for p in "cab" for i in range(SHAPE[led.cls][0])]
        led = self.scoped(cls)
        with Durable()() as seen:
            self.start(led)
        self.assertEqual([w for what, w in seen.done if what == "checkpoint"], order)
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))
        for cut in range(2 * len(order)):
            with self.subTest(cut=cut):
                led = self.scoped(cls)
                with Durable(cut)(), self.assertRaises(Killed):
                    led.admission().held_head()
                for later, earlier in (("a", "c"), ("b", "a")):
                    if self.noted(led, 1, later):
                        self.assertGreaterEqual(len(self.noted(led, 1, earlier)), SHAPE[cls][1])
                self.start(led)
                self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))

    @each()
    def test_a_silent_set_between_stops_it(self, led: Ledger) -> None:
        led = self.scoped(led.cls)
        ids = [f"c{i}" for i in range(SHAPE[led.cls][0])]
        led.silence(*ids)
        self.start(led)
        self.assertEqual(self.noted(led, 1), [])
        led.answer(*ids)
        self.start(led)
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))

    @each()
    def test_a_set_stated_lost_that_answers_stops_it(self, led: Ledger) -> None:
        for silent in (False, True):
            with self.subTest(silent=silent):
                led = self.scoped(led.cls, lost=True)
                if silent:
                    led.silence(*(f"c{i}" for i in range(SHAPE[led.cls][0])))
                self.start(led)
                self.assertEqual((led.state(), led.read().head) == ("QUALIFIED", 1), silent)

    @each()
    def test_a_set_stated_lost_that_answers_again_while_it_is_written(self, led: Ledger) -> None:
        """Before the first write, and after the first set's: nothing more is written (HR21)."""

        ids = [f"c{i}" for i in range(SHAPE[led.cls][0])]
        for late in (False, True):
            with self.subTest(late=late):
                led, real = self.scoped(led.cls, lost=True), Admission._distribute
                led.silence(*ids)

                def distribute(admission, appended, chain, led=led, late=late):
                    if not late:
                        led.answer(*ids)
                    return real(admission, appended, chain)

                writes = Durable(after=lambda write, led=led, late=late: led.answer(*ids) if late and
                                 write == ("checkpoint", f"a{SHAPE[led.cls][0] - 1}") else None)
                with mock.patch.object(Admission, "_distribute", distribute), writes():
                    self.start(led)
                self.assertEqual(self.noted(led, 1), [f"a{i}" for i in range(SHAPE[led.cls][0])] if late else [])
                self.assertNotEqual((led.state(), led.read().head), ("QUALIFIED", 1))

    @each()
    def test_a_scope_that_does_not_parse_completes_nothing(self, led: Ledger) -> None:
        with mock.patch.object(qualification.Scope, "decode", return_value=None):
            led = self.scoped(led.cls)
            self.start(led)
        self.assertEqual(self.noted(led, 1), [])

    @each()
    def test_a_notice_whose_scope_is_missing_or_anothers(self, led: Ledger) -> None:
        cls = led.cls
        for change in (lambda raw: raw.pop("scope"), lambda raw: raw.update(scope=raw["scope"] + " ")):
            led = self.scoped(cls)
            self.start(led)
            self.assertEqual(led.state(), "QUALIFIED")

            def spoil(data: bytes, change=change) -> bytes:
                raw = json.loads(data)
                change(raw)
                return canonical_json(raw)

            for i in range(SHAPE[cls][0]):
                self.alter(led, f"b{i}", 1, spoil)
            self.assertEqual((led.state(), self.noted(led, 1, "b")), ("UNQUALIFIED", []))

    @each()
    def test_a_notice_of_a_set_the_scope_does_not_name_stops_it(self, led: Ledger) -> None:
        """Another home changed the set meanwhile: its notice at the old set names one that nobody judged."""

        cls = led.cls
        led = self.scoped(cls)
        tip = led.rewind()
        led.hold(led.append(led.changing(led.witnesses(cls, "d"))), "a0")
        led.move(tip)
        self.start(led)
        self.assertEqual(self.noted(led, 1), [])
        for shown in (False, True):  # and so does a head the loss names, whose set its scope does not: by its notice, or
            with self.subTest(shown=shown):  # by its chain, which this home still has
                led = self.scoped(cls, changed=True)
                if shown:
                    led.hold(led.x, "a0")
                self.start(led)
                self.assertNotEqual((led.state(), led.read().head), ("QUALIFIED", 1))

    @each()
    def test_the_gate_takes_no_scope_that_it_does_not_compute(self, led: Ledger) -> None:
        led.read()
        led.stray()
        led.forget_mark()
        rec = led.loss()
        rec = with_id({**rec, "refs": [{"store": "LEDGER", "digest": rec["fields"]["report"],
                                       "media_type": "application/json"}]})
        with self.assertRaisesRegex(EntryInvalid, "refs is not what the gate computes"):
            led.admit(rec)
        self.assertEqual(len(led.chain().entries), 1)


class Rest(Case):
    """HR21, the notice for the rest, and HR20, no write makes a witness answer."""

    @each(*QUORUMS)
    def test_who_gets_a_change_later(self, led: Ledger) -> None:
        """A returning old witness, whoever signed the change; never a new one that lost its checkpoint."""

        for mine in (True, False):
            with self.subTest(mine=mine):
                led = self.ledger(led.cls)
                led.read()
                led.silence("a0")
                if mine:
                    led.admit(led.redesignation(led.witnesses(led.cls, "b")))
                else:
                    change = led.append(led.changing(led.witnesses(led.cls, "b")), key=led.other)
                    for prefix in "ab":
                        led.hold(change, *(f"{prefix}{i}" for i in range(prefix == "a", SHAPE[led.cls][0])))
                led.answer("a0")
                led.empty("b0")
                self.assertEqual(led.ordinary(), 2)
                self.assertIn("a0", self.noted(led, 1))
                self.assertNotIn("b0", self.noted(led, 1))
                before = {p: p.stat().st_mtime_ns for folder in led.folders.values() for p in folder.rglob("*")}
                self.start(led)
                self.assertEqual({p: p.stat().st_mtime_ns for folder in led.folders.values() for p in folder.rglob("*")},
                                 before, "the next start has nothing left to write")

    @each(*QUORUMS)
    def test_a_new_witness_that_kept_its_checkpoint_gets_its_notice_back(self, led: Ledger) -> None:
        led.read()
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        self.alter(led, "b0", 1, lambda data: None)
        self.assertNotIn("b0", self.noted(led, 1))
        self.start(led)
        self.assertIn("b0", self.noted(led, 1))

    @each(*QUORUMS)
    def test_nobody_while_the_ledger_is_retired_or_its_content_corrupt(self, led: Ledger) -> None:
        for why in ("retired", "corrupt"):
            with self.subTest(why=why):
                led = self.ledger(led.cls)
                led.read()
                led.silence("a0")
                led.admit(led.redesignation(led.witnesses(led.cls, "b")))
                led.answer("a0")
                if why == "retired":
                    write_retirement(led.at("a1"), self.signed(led))
                with mock.patch.object(Admission, "_corrupt", lambda *_: why == "corrupt"):
                    self.start(led)
                self.assertNotIn("a0", self.noted(led, 1))
                self.start(led)
                self.assertEqual("a0" in self.noted(led, 1), why == "corrupt", "and it comes once nothing stands against it")

    @each(*QUORUMS)
    def test_none_of_a_change_that_is_not_shown_admitted(self, led: Ledger) -> None:
        """Another host's, held by the old set and by one of the new: nothing is copied for it."""

        change = led.append(led.changing(led.witnesses(led.cls, "b")), key=led.other)
        led.hold(change, "a0", "a1"), led.hold(change, "b0")
        self.start(led)
        self.assertEqual(self.noted(led, 1), ["a0", "a1", "b0"])

    @each(*QUORUMS)
    def test_a_root_that_is_gone_stays_gone(self, led: Ledger) -> None:
        """After every kind of write; and what it once held is never counted as never admitted."""

        for kind in ("ordinary", "loss", "resolution", "redesignation", "retirement"):
            with self.subTest(kind=kind):
                led = self.ledger(led.cls)
                led.read()
                last, q_a = f"a{SHAPE[led.cls][0] - 1}", SHAPE[led.cls][1]
                x = led.stray(*[f"a{i}" for i in range(q_a - 2)], last) if kind != "ordinary" else None
                shutil.rmtree(led.at(last).root)
                if x is not None:
                    reading = led.admission().reading(led.chain())
                    self.assertNotEqual(reading.status(1, x.digest), "PROVED_NEVER_ADMITTED")
                with contextlib.suppress(AdmissionHalted, EntryInvalid):
                    if kind == "ordinary":
                        led.ordinary()
                    else:
                        led.admit(led.redesignation(led.witnesses(led.cls, "b")) if kind == "redesignation"
                                  else getattr(led, kind)())
                self.start(led)
                self.assertFalse(led.at(last).root.exists())
                if x is not None and led.chain().entries[-1].position == 0:
                    reading = led.admission().reading(led.chain())
                    self.assertNotEqual(reading.status(1, x.digest), "PROVED_NEVER_ADMITTED")

    @each(*QUORUMS)
    def test_a_root_that_is_there_gets_its_first_checkpoint(self, led: Ledger) -> None:
        led.empty("a0")
        self.assertEqual(led.ordinary(), 1)
        self.assertIn("a0", led.holders(1))

    def test_the_estimate_counts_the_notices_in_the_home(self) -> None:
        """Only an old set may lie there: genesis put it there, and no new one may."""

        led = self.ledger()
        inside = self.home.root / "kept"
        inside.mkdir()
        spec = next(iter(led.folders))
        chain = led.chain()
        old = {**led.model, "witnesses": [{"id": spec.id, "kind": spec.kind, "location": str(inside)}]}
        genesis = {**chain.genesis, "fields": {**chain.genesis["fields"], "witnesses": old}}
        first = qualification.replace(chain.entries[0], entry={**chain.entries[0].entry, "lifecycle": genesis})
        change = led.append(led.changing(led.witnesses("LOCAL_TRUST", "b")))
        last = led.chain().entries[change.position]
        admission = led.admission()
        for entries, times in (((chain.entries[0], last), 0), ((first, last), 1)):
            with self.subTest(times=times):
                self.assertEqual(admission._notice_bytes(qualification.replace(chain, entries=entries)),
                                 times * len(Notice.of(last).encode()))
        led.rewind()
        seen, real = [], engine.resources.check_disk
        with mock.patch.object(engine.resources, "check_disk", lambda root, n, what: seen.append(n) or real(root, n, what)), \
                mock.patch.object(Admission, "_notice_bytes", side_effect=[0, 5000]):
            for prefix in "cd":
                rec = led.redesignation(led.witnesses("LOCAL_TRUST", prefix))
                with mock.patch.object(engine, "append_entry", side_effect=Killed), self.assertRaises(Killed):
                    led.admit(rec)
        self.assertEqual(seen[-1] - seen[-2], 5000)


# -- two homes ------------------------------------------------------------------------------------------------------------


class TwoHomes(Case):
    """Two homes change the set at once. Each is paused before every write and every reading around one."""

    def second(self, led: Ledger) -> Ledger:
        other = copy.copy(led)
        root = led.home.root.with_name(f"second-{led.name}")
        shutil.copytree(led.home.root, root)
        other.home = type(led.home)(root)
        other.repository = other.home.ledger_repository(led.name)
        return other

    def race(self, cls: str, kinds: tuple[str, str], first: int, then: int) -> tuple[int, int, Ledger, Ledger]:
        """The first home runs to its step ``first``, the other to its step ``then``, the first to its end, and the other
        to its end. A step is a write to a witness or a reading around one. Returns how many steps each had."""

        led = self.ledger(cls)
        led.read()
        led.x = led.stray() if "loss" in kinds else None
        if led.x is not None:
            led.forget_mark()
        homes = [led, self.second(led)]
        records = []
        for home, kind, new in zip(homes, kinds, "bc", strict=True):
            model = home.witnesses(cls, new)
            records.append(home.loss(witnesses=model) if kind == "loss" else home.redesignation(model))
        steps, pauses = [0, 0], (first, then)
        turn, resume = [threading.Event(), threading.Event()], [threading.Event(), threading.Event()]
        failures: list[BaseException] = []

        def step() -> None:
            me = getattr(threading.current_thread(), "home_number", None)
            if me is None:
                return
            if steps[me] == pauses[me]:
                turn[me].set()
                resume[me].wait(60)
            steps[me] += 1

        def run(me: int) -> None:
            try:
                with contextlib.suppress(AdmissionHalted, EntryInvalid):
                    homes[me].admit(records[me])
            except BaseException as why:  # noqa: BLE001  # shown by the test's own thread
                failures.append(why)
            turn[me].set()

        look, retain = Admission._look, ledger_append.retain

        def looking(*args, **kw):
            step()
            return look(*args, **kw)

        def retaining(*args, **kw):
            step()
            return retain(*args, **kw)

        with mock.patch.object(Admission, "_look", looking), mock.patch.object(ledger_append, "retain", retaining):
            threads = []
            for me in (0, 1):
                thread = threading.Thread(target=run, args=(me,), daemon=True)
                thread.home_number = me
                threads.append(thread)
                thread.start()
                self.assertTrue(turn[me].wait(60))
            self.current(homes)  # with both of them paused
            for me in (0, 1):
                resume[me].set()
                threads[me].join(60)
                self.assertFalse(threads[me].is_alive())
                self.current(homes)
        self.assertEqual(failures, [])
        return steps[0], steps[1], *homes

    def current(self, homes) -> set:
        """What any copy of either home reads as current: one version at most."""

        found = set()
        for led in homes:
            found |= set(self.views(led).values())
        self.assertLessEqual(len(found), 1)
        return found

    def races(self, cls: str, kinds: tuple[str, str]) -> None:
        """Every pair of steps; in HARDENED only up to the first write to the new set, after which the old set holds the
        winner by its quorum."""

        most = self.race(cls, kinds, 10**6, 10**6)[0]
        if cls == "HARDENED":  # the first look, the old set's writes, the look after them, the first new write
            most = min(most, 3 + 2 * SHAPE[cls][0])
        wins = 0
        for first in range(most):
            for then in range(most):
                with self.subTest(kinds=kinds, first=first, then=then):
                    *_, led, other = self.race(cls, kinds, first, then)
                    for home in (led, other, led):  # and started again, each
                        self.start(home)
                        found = self.current((led, other))
                    wins += any(head == 1 for head, _ in found)
        self.assertGreater(wins, 0, "one of them can win")

    def test_local_trust(self) -> None:
        for kind in KINDS:  # not one of each: the head a loss abandons refuses the redesignation from the start
            self.races("LOCAL_TRUST", (kind, kind))

    def test_team_redesignations(self) -> None:
        self.races("TEAM", ("redesignation",) * 2)

    def test_team_losses(self) -> None:
        self.races("TEAM", ("loss",) * 2)

    def test_hardened_redesignations(self) -> None:
        self.races("HARDENED", ("redesignation",) * 2)

    def test_hardened_losses(self) -> None:
        self.races("HARDENED", ("loss",) * 2)


if __name__ == "__main__":
    unittest.main()
