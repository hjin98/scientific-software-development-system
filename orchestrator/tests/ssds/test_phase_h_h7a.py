"""Phase H part H7a (plan §3, reading H7R1): who makes the Admission key, who asks for it, and what is said without it.
Every claim is tested at the real owner, on fixture ledgers; the outcomes and the sentences expected are the reading's.
"Nothing changed" means the ledger ref and what its repository holds, every witness's files, the mark, the pin and
``keys/``."""

from __future__ import annotations

import contextlib
import os
import re
import shutil
import threading
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission import engine, genesis
from ssds.admission.engine import Admission, AdmissionHalted, Source
from ssds.admission.genesis import AdmissionHome, GenesisRefused, KeyUnusable, admit_genesis, prepare_genesis
from ssds.admission.publish import PublicationFailed
from ssds.admission.request import PublicationWaiting, request_id, request_message
from ssds.admission.ruleset import prepare_adoption
from ssds.ledger import qualification
from ssds.ledger.append import HostKey
from ssds.ledger.qualification import FileWitness, HomeRefused
from ssds.ledger.read import ChainRejected, ledger_ref, read_chain, with_id

from ._fixtures import commit, git, record, sshsig
from . import test_gate_lift_l7c as l7c, test_phase_g_step11c as pilot
from .test_admission_genesis import GenesisFixture
from .test_admission_requests import finding
from .test_gate_lift_l9h_adoption import AdoptionFixture
from .test_phase_h_h1b import QUORUMS, SHAPE, Killed
from .test_phase_h_h1c import LOSS, RESOLUTION, Fixture

CHANGE = "WITNESS_SET_REDESIGNATION"
NOTHING = "Nothing was signed or appended."
THERE = "Entry {} is in the ledger, and its checkpoint is not yet at enough witnesses. This start signed nothing and wrote nothing."
RETIRED = "The retirement at {} is admitted. Its statement is not yet at enough witnesses; nothing more was signed."
LOST = "The Admission key of this ledger is not in this home. Put the original file back from your backup."
MISSING = f"{LOST} No other key is accepted. Without it the ledger can be read and restored, but not extended."
AGAIN = f"{LOST} If it is lost, prepare the genesis again and sign the new one."
ANOTHER = ("This file holds key {}, which this ledger does not know. Move it aside, do not delete it, and put the original "
           "back.")
CHANGED = ("This command changed nothing: the prepared files changed while it waited. Ask `ssds status --ledger demo` "
           "whether the ledger exists now, before anyone signs again.")


def files(*roots: Path) -> dict[str, tuple[int, bytes]]:
    """Every file under ``roots``, with its mode; a lock's own file is none."""

    return {str(p): (p.lstat().st_mode, p.read_bytes()) for root in roots for p in sorted(root.rglob("*"))
            if p.is_file() and not p.name.endswith(".lock")}


class Said:
    """What every message about a key must hold, and must not (H7R1 point 7)."""

    def said(self, message: str, path: Path, ledger_id: str, begins: str, case: str, *known: str) -> None:
        self.assertIn(f"{begins} {case}", message)
        self.assertIn(f"(Ledger {ledger_id}, file {path}, " + (f"key {', '.join(sorted(known))})" if known
                                                               else "no id of its key is known here; a genesis prepared "
                                                               f"before names it in {path.parents[2]}/genesis/{ledger_id}"
                                                               "/proposal.json)"), message)
        self.assertNotRegex(message, r"(?i)\b(make|create|generate|register) (a|another|the|new)\b")
        if path.is_file() and path.stat().st_size == 32:
            data = path.read_bytes()
            self.assertNotIn(data.hex(), message)
            self.assertNotIn(repr(data), message)


class Keys(Said, Fixture):
    """One ledger of each class, made when it is first asked for, whose reader has kept the mark and the pin."""

    def setUp(self) -> None:
        super().setUp()
        self.made = {}

    def of(self, cls: str):
        if cls not in self.made:
            self.made[cls] = self.ledger(cls)
            self.made[cls].read()
        return self.made[cls]

    def path(self, led) -> Path:
        return led.home.root / "keys" / "admission" / f"{led.name}.ed25519"

    def state(self, led):
        return led.ref, git(led.repository, "count-objects", "-v"), files(
            *(f for f in led.folders.values() if f.is_dir()), led.home.root / "keys", led.home.root / "state" / led.name)

    @contextlib.contextmanager
    def without(self, led):
        """The key file is not there."""

        path, away = self.path(led), self.root / f"backup-{led.name}"
        path.rename(away)
        try:
            yield
            self.assertFalse(path.exists(), "no key file is made")
        finally:
            away.rename(path)

    @contextlib.contextmanager
    def holding(self, led, data: bytes, mode: int = 0o600):
        """Another file is in the key's place."""

        with self.without(led):
            path = self.path(led)
            path.write_bytes(data)
            path.chmod(mode)
            try:
                yield
                self.assertEqual((path.read_bytes(), path.stat().st_mode & 0o777), (data, mode), "the file is unchanged")
            finally:
                path.unlink()

    def names(self, led) -> tuple[str, str]:
        return led.key.key_id, led.other.key_id

    def refused(self, led, call, case: str = MISSING, begins: str = NOTHING):
        """``call`` is refused for the key and changes nothing; the refusal keeps a queued request."""

        before = self.state(led)
        with self.assertRaises(AdmissionHalted) as caught:
            call()
        self.assertEqual(self.state(led), before)
        self.said(str(caught.exception), self.path(led), led.name, begins, case, *self.names(led))
        if begins != NOTHING:
            self.assertNotIn("appended", str(caught.exception))
        return str(caught.exception)

    def request(self, note: str, signed: bool = True) -> dict:
        self.notes = getattr(self, "notes", 0) + 1
        rec = with_id({**finding(units=("ssds.manifest",), note=f"{note} {self.notes}"), "actor": self.human()})
        req = {"binding": None, "claims": [], "base_position": 0, "base_commit": self.baseline, "candidates": [],
               "adopted_deltas": [], "records": [rec], "objects": {}}
        if signed:
            req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    @contextlib.contextmanager
    def at(self, name: str, number: int, act, owner=engine):
        """``act`` runs just before call ``number`` of ``owner``'s ``name``."""

        real, done = getattr(owner, name), []

        def call(*args, **kwargs):
            done.append(1)
            if len(done) == number + 1:
                act()
            return real(*args, **kwargs)

        with mock.patch.object(owner, name, call):
            yield done
        self.assertGreater(len(done), number, f"{name} was reached")

    def signed_by(self, led, position: int) -> None:
        """The entry and every checkpoint of it are signed with the ledger's key."""

        entry = led.chain().entries[position]
        self.assertEqual(entry.entry["host_key_id"], led.key.key_id)
        found = [c for folder in led.folders.values() for c in FileWitness(folder).read(led.name) or ()
                 if c.position == position]
        self.assertTrue(found)
        for checkpoint in found:
            self.assertEqual(checkpoint.host_key_id, led.key.key_id)
            self.assertTrue(checkpoint.authentic({led.key.key_id: led.key.public_hex}))


def in_each(*classes: str):
    def wrap(test):
        def run(self):
            for cls in classes or SHAPE:
                with self.subTest(cls=cls):
                    test(self, self.of(cls))
        run.__name__, run.__doc__ = test.__name__, test.__doc__
        return run
    return wrap


class Asked(Keys):
    """Who asks for the key, and who does not."""

    @in_each()
    def test_a_start_and_the_readers_need_no_key(self, led) -> None:
        commands = [("status",), ("ask", "status", "guide")]
        with_key = [self.command(led, *c).output for c in commands], led.state()
        before = self.state(led)
        with self.without(led):
            led.admission()
            self.assertEqual(([self.command(led, *c).output for c in commands], led.state()), with_key)
        self.assertEqual(with_key[1], "QUALIFIED")
        self.assertEqual(self.state(led), before)

    @in_each()
    def test_no_request_is_decided_without_the_key(self, led) -> None:
        """An ordinary request, one that is rejected, an absorption, and a lifecycle record. The key is the only reason:
        with it, each is appended."""

        git(self.product, "checkout", "--quiet", "--detach", self.baseline)
        (self.product / "guide.md").write_text(f"# Guide\n\n{led.name}\n")
        moved = commit(self.product, f"moved for {led.name}")
        good, bad, later = self.request("good"), self.request("bad", signed=False), self.request("later")
        absorbing = lambda: led.admission(product=self.product)  # noqa: E731
        calls = {"ordinary": lambda: led.admission().admit(good, self.baseline).decision,
                 "rejected": lambda: led.admission().admit(bad, self.baseline).decision,
                 "KEY_LIFECYCLE": lambda: led.ordinary(), "absorption": lambda: absorbing().admit(later, moved).decision}
        with self.without(led):
            for name, call in calls.items():
                with self.subTest(request=name):
                    self.refused(led, call)
            queued = absorbing()
            queued.submit(later)
            self.refused(led, lambda: queued.process(moved))
            self.assertEqual(queued.queue, [later], "a queued request stays queued")
        first = len(led.chain().entries)
        self.assertEqual([call() for call in calls.values()], ["ACCEPT", "REJECT", first + 2, "ACCEPT"])
        self.assertEqual([e.entry["entry_kind"] for e in led.chain().entries[first:]],
                         ["ADMISSION", "ADMISSION", "LIFECYCLE", "ABSORPTION", "ADMISSION"])
        with self.without(led):
            again = led.admission(product=self.product).admit(later, moved)
            self.assertEqual((again.decision, again.appended), ("ACCEPT", False), "a recorded decision needs no key")

    def recoveries(self, cls: str):
        """Each kind of recovery record on a ledger that takes it: the ledger, the kind, and what it is prepared with."""

        led = self.ledger(cls)
        led.stray()
        yield led, LOSS, {}
        led = self.ledger(cls)
        led.read()
        yield led, CHANGE, {"witnesses": led.witnesses(cls, "b")}
        if cls in QUORUMS:
            led = self.ledger(cls)
            led.stray("a0")
            yield led, RESOLUTION, {}
        led = self.ledger(cls)
        _, _, source = self.forked(led, self.all(led)[:1])
        yield led, RESOLUTION if cls in QUORUMS else LOSS, {"source": source}

    def test_no_recovery_is_prepared_or_admitted_without_the_key(self) -> None:
        for cls in SHAPE:
            for led, kind, how in self.recoveries(cls):
                with self.subTest(cls=cls, kind=kind, source="source" in how):
                    led.state()
                    with self.without(led):
                        self.refused(led, lambda: self.prepared(led, kind, **how))
                    prepared = self.prepared(led, kind, **how)
                    with self.without(led), mock.patch.object(Admission, "_tried", side_effect=AssertionError("a trial")):
                        self.refused(led, lambda: self.admitted(led, prepared))
                    position = self.admitted(led, prepared)
                    self.assertEqual(led.chain().entries[position].lifecycle["kind"], kind)
            led = self.ledger(cls)
            led.read()
            with self.subTest(cls=cls, kind="LINEAGE_RETIREMENT"), self.without(led), \
                    mock.patch.object(Admission, "_tried", side_effect=AssertionError("a trial")):
                self.refused(led, lambda: led.admit(led.retirement()))

    @in_each()
    def test_a_restore_needs_no_key(self, led) -> None:
        led.ordinary()
        source = self.clone(led)
        led.rewind()
        self.assertEqual(led.state(), "ROLLBACK")
        with self.without(led):
            self.assertEqual(led.admission().restore(Source(source))["state"], "QUALIFIED")
            self.assertEqual(led.state(), "QUALIFIED")

    @in_each()
    def test_a_ledgers_own_state_is_said_first(self, led) -> None:
        """Retired; the ref gone; a chain the reader rejects: the same refusal as with the key."""

        request = self.request("late")

        def say(call) -> str:
            with self.assertRaises((AdmissionHalted, ChainRejected)) as why:
                call()
            return str(why.exception)

        ask = lambda: led.admission().admit(request, self.baseline)  # noqa: E731
        tip = led.ref
        git(led.repository, "update-ref", "-d", ledger_ref(led.name))
        requests = [ask, *(lambda r=r: led.admission().admit_lifecycle(r, "", None) for _, r in self.requests(led))]
        said = [say(call) for call in requests]
        with self.without(led):
            self.assertEqual([say(call) for call in requests], said)
        self.assertTrue(all("no readable genesis" in s for s in said[1:]), said)
        led.move(tip)
        with mock.patch.object(engine, "read_chain", side_effect=ChainRejected("rejected")):
            said = say(ask)
            with self.without(led):
                self.assertEqual(say(ask), said)
        led.admit(led.retirement())
        with self.without(led):
            self.assertIn("the ledger is RETIRED (retired at 1, ", say(ask))
            self.assertNotIn("Admission key", say(ask))
            for kind, rec in self.requests(led):
                self.assertIn("the ledger is retired: ", say(lambda: led.admit(rec)), kind)


class Unusable(Keys):
    @in_each()
    def test_what_is_no_usable_key(self, led) -> None:
        raw, stranger = self.path(led).read_bytes(), HostKey.generate()
        path = self.path(led)
        for name, data, mode, case in (
                ("another key", stranger.private_bytes(), 0o600, ANOTHER.format(stranger.key_id)),
                ("group", raw, 0o640, f"The file of the Admission key is open to others (0o640): chmod 600 {path}. If this "
                                      "file system keeps no modes, move the home to one that does."),
                ("others", raw, 0o604, f"The file of the Admission key is open to others (0o604): chmod 600 {path}. If this "
                                       "file system keeps no modes, move the home to one that does."),
                ("empty", b"", 0o600, "The file of the Admission key holds no Ed25519 key."),
                ("too long", raw + b"\n", 0o600, "The file of the Admission key holds no Ed25519 key.")):
            with self.subTest(file=name), self.holding(led, data, mode):
                self.refused(led, led.ordinary, case)
                self.refused(led, lambda: self.prepared(led, CHANGE, witnesses=led.witnesses(led.cls, "b")), case)
                self.assertEqual(led.state(), "QUALIFIED")
        with self.without(led):
            path.mkdir()
            self.refused(led, led.ordinary, "The Admission key is not a regular file.")
            path.rmdir()

    @in_each()
    def test_a_link_or_a_fifo_stops_every_command(self, led) -> None:
        path, elsewhere = self.path(led), self.root / f"backup-{led.name}"
        for name, plant in (("link", lambda: path.symlink_to(elsewhere)), ("fifo", lambda: os.mkfifo(path, 0o600))):
            with self.subTest(file=name), self.without(led):
                before = led.ref, files(*led.folders.values(), led.home.root / "state" / led.name)
                plant()
                try:
                    with self.assertRaises(HomeRefused) as why:
                        led.admission()
                    self.assertIn(f"{path} is ", str(why.exception))
                    shown = self.command(led, "status")
                    self.assertNotEqual(shown.exit_code, 0)
                    self.assertIn(str(path), " ".join((shown.output, str(shown.exception))).replace("\n", ""))
                finally:
                    path.unlink()
                self.assertEqual((led.ref, files(*led.folders.values(), led.home.root / "state" / led.name)), before)

    @in_each()
    def test_a_key_put_there_after_the_start(self, led) -> None:
        """After ``Admission`` is made; between a record's trial and the append; and another key of this very genesis,
        which cannot seal an entry that names the first one."""

        path, raw, stranger = self.path(led), self.path(led).read_bytes(), HostKey.generate()
        put = lambda key: path.write_bytes(key.private_bytes())  # noqa: E731
        case = ANOTHER.format(stranger.key_id)
        for name, call, act in (
                ("start", lambda a: led.ordinary(a), None),
                ("trial", lambda a: led.admit(led.retirement(), a), (Admission, "_tried")),
                ("decision", lambda a: a.admit(self.request("swap"), self.baseline), (Admission, "_still_held"))):
            for key in (stranger, led.other):
                if act is None and key is led.other:
                    continue  # then that host's entry is an ordinary one
                with self.subTest(after=name, known=key is led.other):
                    admission = led.admission()
                    before = led.ref, files(*led.folders.values())
                    hook = contextlib.nullcontext()
                    if act is None:
                        put(key)
                    else:
                        real = getattr(*act)

                        def then(*args, real=real, key=key, **kwargs):
                            found = real(*args, **kwargs)
                            put(key)
                            return found

                        hook = mock.patch.object(*act, then)
                    with hook, self.assertRaises(KeyUnusable) as why:
                        call(admission)
                    self.assertEqual((led.ref, files(*led.folders.values())), before, "nothing is appended")
                    self.assertIn(NOTHING, str(why.exception))
                    self.assertIn(case if key is stranger else
                                  f"The entry was made for key {led.key.key_id}, and the file of the Admission key of "
                                  f"{led.name}, {path}, now holds {led.other.key_id}. Ask again.", str(why.exception))
                    path.write_bytes(raw)
        self.assertEqual(led.ordinary(), 1)


class OneCommit(Keys):
    """How long one loaded key is used."""

    def replaced(self, led, how: str) -> str:
        """The key file is lost, or another key put in its place; the case that is said from then on."""

        self.path(led).unlink()
        if how == "removed":
            return MISSING
        stranger = HostKey.generate()
        self.path(led).write_bytes(stranger.private_bytes())
        self.path(led).chmod(0o600)
        return ANOTHER.format(stranger.key_id)

    def back(self, led) -> None:
        self.path(led).write_bytes(led.key.private_bytes())
        self.path(led).chmod(0o600)

    @in_each()
    def test_one_commit_signs_with_the_key_it_loaded(self, led) -> None:
        """The file goes, or is another, after the locked load: before the append, before the first checkpoint, and
        between two sets."""

        for name, number, how in (("append_entry", 0, "removed"), ("append_entry", 0, "replaced"),
                                  ("write_checkpoint", 0, "removed"), ("write_checkpoint", 0, "replaced")):
            with self.subTest(before=name, how=how):
                case = []
                with self.at(name, number, lambda: case.append(self.replaced(led, how))):  # noqa: B023
                    position = led.ordinary()
                self.signed_by(led, position)
                self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", position))
                self.refused(led, led.ordinary, case[0])
                self.back(led)
        for prefix, how in (("b", "removed"), ("c", "replaced")):
            with self.subTest(between="two sets", how=how):
                change, case = self.prepared(led, CHANGE, witnesses=led.witnesses(led.cls, prefix)), []
                with self.at("write_checkpoint", SHAPE[led.cls][0], lambda: case.append(self.replaced(led, how))):  # noqa: B023
                    position = self.admitted(led, change)
                self.signed_by(led, position)
                self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", position))
                self.refused(led, led.ordinary, case[0])
                self.back(led)
        led.ordinary()

    @in_each()
    def test_no_key_is_kept_in_the_object(self, led) -> None:
        """Its ``commit`` stops after the ref with an error, not a kill; the same object is asked again."""

        def stop():
            raise RuntimeError("stopped")

        admission = led.admission()
        with self.at("write_checkpoint", 0, stop), self.assertRaisesRegex(RuntimeError, "stopped"):
            led.ordinary(admission)
        with self.without(led):
            self.refused(led, lambda: admission.admit(self.request("again"), self.baseline), begins=THERE.format(1))
        self.assertEqual(admission.admit(self.request("again"), self.baseline).position, 2)

    def test_a_stopped_append_is_completed_only_with_the_key(self) -> None:
        """Killed after the ref moved, before the first checkpoint and between two sets."""

        for cls in SHAPE:
            for kind in ("ordinary", CHANGE):
                led = self.ledger(cls)
                led.read()
                if kind == CHANGE:
                    change = self.prepared(led, CHANGE, witnesses=led.witnesses(cls, "b"))
                for writes in (0,) if kind == "ordinary" else (0, SHAPE[cls][0]):
                    with self.subTest(cls=cls, kind=kind, writes=writes):
                        if kind == CHANGE and writes:
                            led = self.ledger(cls)
                            led.read()
                            change = self.prepared(led, CHANGE, witnesses=led.witnesses(cls, "b"))
                        self.kill(lambda: led.ordinary() if kind == "ordinary" else self.admitted(led, change), writes)  # noqa: B023
                        with self.without(led):
                            for call in (lambda: led.admission().held_head(), led.ordinary):  # noqa: B023
                                self.refused(led, call, begins=THERE.format(1))
                            if kind == CHANGE:  # no record follows it: that refusal adds the same
                                self.refused(led, lambda: led.admit(led.changing(led.witnesses(cls, "c"))),  # noqa: B023
                                             begins=THERE.format(1))
                        led.admission().held_head()
                        self.signed_by(led, 1)
                        self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 1))

    @in_each()
    def test_a_retirements_statement_loads_the_key_anew(self, led) -> None:
        real = Admission.publish_retirement

        def later(admission, chain):
            self.path(led).unlink()
            return real(admission, chain)

        with mock.patch.object(Admission, "publish_retirement", later), self.assertRaises(AdmissionHalted) as why:
            led.admit(led.retirement())
        message = str(why.exception)
        self.assertTrue(message.startswith(RETIRED.format(1)), message)
        self.said(message, self.path(led), led.name, RETIRED.format(1), MISSING, *self.names(led))
        self.assertNotIn("appended", message)
        self.assertEqual(led.statements(), [])
        self.refused(led, led.admission().held_head, begins=RETIRED.format(1))
        self.assertEqual(led.statements(), [])
        self.back(led)
        with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
            led.admission().held_head()
        self.assertEqual(led.statements(), self.all(led))

    def test_a_reader_and_a_restore_answer_as_with_the_key(self) -> None:
        """The entry this host appended last lacks its checkpoint."""

        for cls in SHAPE:
            with self.subTest(cls=cls):
                reports = []
                for lost in (False, True):
                    led = self.ledger(cls)
                    held = led.ordinary()
                    self.kill(led.ordinary, 0)
                    source = self.clone(led)
                    with self.without(led) if lost else contextlib.nullcontext():
                        shown = [(led.read().state, led.read().head, led.read().provisional)]
                        led.rewind(1 + held)
                        before = files(*led.folders.values())
                        report = led.admission().restore(Source(source))
                        reports.append((shown, report["state"], report["head"], report["provisional"]))
                        self.assertEqual(files(*led.folders.values()), before, "a restore completes nothing")
                self.assertEqual(reports, [([("QUALIFIED", 1, 2)], "QUALIFIED", 1, 2)] * 2)

    @in_each()
    def test_a_notice_that_cannot_be_signed_waits_and_stops_nothing(self, led) -> None:
        self.recover(led, CHANGE, witnesses=led.witnesses(led.cls, "b"))
        folder = led.at("a0").directory(led.name)
        for path in folder.glob(f"{1:012d}-*"):
            path.unlink()
        before = self.state(led)
        with self.without(led):
            self.assertEqual(len(led.admission().held_head().entries), 2)
        self.assertEqual(self.state(led), before)
        led.admission().held_head()
        self.assertIn("a0", led.holders(1))


class Adoption(AdoptionFixture):
    def test_an_adoption_is_not_shown_without_the_key(self) -> None:
        data, key = self.policy(["human:unknown"]), self.home.admission_key("demo")
        prepared, raw = prepare_adoption(self.admission, self.human(), data), key.read_bytes()
        key.unlink()
        before = len(self.entries())
        with mock.patch.object(Admission, "trial", side_effect=AssertionError("a trial")):
            for call in (lambda: prepare_adoption(self.admission, self.human(), data),
                         lambda: self.submit_adoption(prepared.record, prepared.objects, prepared.showing)):
                with self.assertRaises(KeyUnusable) as why:
                    call()
                self.assertIn(f"{NOTHING} {MISSING}", str(why.exception))
        self.assertEqual((len(self.entries()), key.exists()), (before, False))
        key.write_bytes(raw)
        key.chmod(0o600)
        self.submit_adoption(prepared.record, prepared.objects, prepared.showing)
        self.assertEqual(len(self.entries()), before + 1)


class Published(l7c.Publishing):
    def test_a_fence_is_not_written_without_the_key(self) -> None:
        """A recorded decision asks for no key; the fence that its publication then needs does, before it is written."""

        request = self.human_request()
        n, base, _ = self.effect(request=request_id(request))
        admission, key = self.composed(), self.home.admission_key("demo")
        raw = key.read_bytes()
        key.unlink()
        with self.assertRaises(PublicationWaiting):
            admission.admit(request)
        self.now = l7c.WAIT
        look = lambda: (git(self.product, "for-each-ref"), git(self.product, "count-objects", "-v"),  # noqa: E731
                        git(self.ledger, "count-objects", "-v"), len(self.entries()))
        before = look()
        with self.assertRaises(KeyUnusable) as why:
            admission.admit(request)
        self.assertIn(f"{NOTHING} {MISSING}", str(why.exception))
        self.assertEqual((look(), key.exists()), (before, False))
        key.write_bytes(raw)
        key.chmod(0o600)
        self.assertFalse(admission.admit(request).appended)
        self.assert_fence(n + 1, n, base)


    def test_nothing_is_imported_without_the_key(self) -> None:
        """The observed head is an equivalent publication, which both routes import before they validate."""

        _, base, candidate = self.effect()
        equivalent = self.same_tree(candidate, base, "an equivalent publication")
        admission = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)
        change = record("KEY_LIFECYCLE", target=None, actor=self.human(),
                        fields={"action": "REGISTER", "key": self.issuer_at("second").trust_root()})
        signature = sshsig(self.private, admission.lifecycle_message(change))
        key = self.home.admission_key("demo")
        raw = key.read_bytes()
        key.unlink()
        before = git(self.ledger, "count-objects", "-v"), len(self.entries())
        routes = {"a request": lambda: admission.admit(self.human_request(), equivalent),
                  "a lifecycle record": lambda: admission.admit_lifecycle(change, signature, equivalent)}
        for name, route in routes.items():
            with self.subTest(route=name), self.assertRaisesRegex(KeyUnusable, re.escape(f"{NOTHING} {MISSING}")):
                route()
            self.assertEqual((git(self.ledger, "count-objects", "-v"), len(self.entries())), before, name)
        key.write_bytes(raw)
        key.chmod(0o600)
        self.assertEqual(admission.admit(self.human_request(), equivalent).decision, "ACCEPT")
        self.assertNotEqual(git(self.ledger, "count-objects", "-v"), before[0])


class Genesis(Said, GenesisFixture):
    """The genesis: preparation makes the key, admission does not."""

    def setUp(self) -> None:
        super().setUp()
        self.path = self.home.root / "keys" / "admission" / "demo.ed25519"
        self.folder = self.home.root / "genesis" / "demo"

    def prepared(self, **changes):
        return prepare_genesis(self.spec(**changes), self.home, self.trees)

    def ready(self, **changes) -> str:
        """A valid preparation's signature."""

        prepared = self.prepared(**changes)
        self.assertTrue(prepared.valid, prepared.problems)
        return sshsig(self.private, prepared.message)

    def fresh(self) -> None:
        shutil.rmtree(self.home.root, ignore_errors=True)

    def named(self) -> str:
        return genesis.json.loads((self.folder / "proposal.json").read_bytes())["actor"].removeprefix("admission:")

    def not_admitted(self, signature: str) -> str:
        """The admission is refused and changes nothing in the home, whatever else it holds."""

        before = files(self.home.root)
        with self.assertRaises(GenesisRefused) as why:
            admit_genesis(self.home, "demo", signature)
        self.assertEqual(files(self.home.root), before)
        return "; ".join(why.exception.problems)

    def cut(self, signature: str) -> None:
        """An admission that ended after its ref moved, before its checkpoint."""

        with mock.patch.object(genesis, "write_checkpoint", side_effect=Killed), self.assertRaises(Killed):
            admit_genesis(self.home, "demo", signature)
        self.assertEqual(len(read_chain(self.home.ledger_repository("demo"), "demo").entries), 1)


class Prepare(Genesis):
    def test_prepared_twice_it_is_the_same_key(self) -> None:
        self.ready()
        first = files(self.home.root / "keys")
        self.assertEqual([mode & 0o777 for mode, _ in first.values()], [0o600])
        self.ready(recorded_at="2026-10-20T00:00:00Z")
        self.assertEqual(files(self.home.root / "keys"), first)

    def test_a_home_that_shows_the_ledger_takes_no_new_genesis(self) -> None:
        """Its repository, a leftover folder in its place, a pin or a mark, each alone, with the key gone."""

        state = self.home.root / "state" / "demo"
        for shown, why in (("repository", "already exists"), ("folder", "already exists"),
                           ("genesis.json", "already pins a genesis"), ("high-water.json", "already keeps a high-water mark"),
                           ("unreadable mark", "cannot be read")):
            with self.subTest(shown=shown):
                self.fresh()
                admit_genesis(self.home, "demo", self.ready())
                self.path.unlink()
                if shown != "repository":
                    shutil.rmtree(self.home.ledger_repository("demo"))
                shutil.rmtree(self.home.witness_root / "demo")
                for name in {"genesis.json", "high-water.json"} - {shown}:
                    (state / name).unlink()
                if shown == "folder":
                    self.home.ledger_repository("demo").mkdir()
                if shown == "unreadable mark":
                    (state / "high-water.json").write_bytes(b"{")
                before = files(self.home.root)
                prepared = self.prepared()
                self.assertEqual((prepared.valid, prepared.report, len(prepared.problems)), (False, None, 1))
                self.assertIn(why, prepared.problems[0])
                self.assertNotIn("again", prepared.problems[0])
                self.assertEqual(files(self.home.root), before, "no key is made and no report is written")

    def test_a_key_file_that_cannot_be_used(self) -> None:
        """Before any proposal no id of the key is known."""

        for data, mode, case in ((b"", 0o600, "The file of the Admission key holds no Ed25519 key."),
                                 (HostKey.generate().private_bytes(), 0o644,
                                  f"The file of the Admission key is open to others (0o644): chmod 600 {self.path}. If this "
                                  "file system keeps no modes, move the home to one that does.")):
            with self.subTest(mode=oct(mode)):
                self.fresh()
                self.path.parent.mkdir(parents=True)
                self.home.witness_directory("demo").mkdir(parents=True)  # with a key and no folder that is said (H3R8)
                self.path.write_bytes(data)
                self.path.chmod(mode)
                before = files(self.home.root / "keys")
                prepared = self.prepared()
                self.assertEqual((prepared.valid, len(prepared.problems)), (False, 1))
                self.said(prepared.problems[0], self.path, "demo", NOTHING, case)
                self.assertEqual(files(self.home.root / "keys"), before)
                self.assertFalse((self.folder / "proposal.json").exists())

    def test_a_record_that_is_refused_makes_no_key(self) -> None:
        for change in ({"recorded_at": "bad"}, {"project": ""}, {"protocol": ""}):
            with self.subTest(change=change):
                self.fresh()
                prepared = self.prepared(**change)
                self.assertFalse(prepared.valid)
                self.assertTrue(all(p.startswith("record: ") for p in prepared.problems), prepared.problems)
                self.assertEqual(files(self.home.root / "keys"), {})

    def test_an_earlier_proposal_is_pointed_to_and_not_read(self) -> None:
        """Whatever stands in it: only the signed one, at its admission, is evidence of an id."""

        self.ready()
        self.path.write_bytes(b"")
        (self.folder / "proposal.json").write_bytes(
            b'{"fields": {"trust_roots": {"admission_keys": [{"id": "ed25519:x\\nanother line"}]}}}')
        prepared = self.prepared()
        self.assertFalse(prepared.valid)
        self.said(prepared.problems[0], self.path, "demo", NOTHING, "The file of the Admission key holds no Ed25519 key.")
        self.assertNotIn("another line", prepared.problems[0])

    def test_a_pipe_that_appears_stops_nothing(self) -> None:
        """It is never waited for, so the lock is given back and the next preparation, without it, goes through."""

        real = HostKey.generate

        def appears():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            os.mkfifo(self.path, 0o600)
            return real()

        done: list = []
        with mock.patch.object(HostKey, "generate", appears):
            waiting = threading.Thread(target=lambda: done.append(self.prepared()), daemon=True)
            waiting.start()
            waiting.join(20)
        self.assertFalse(waiting.is_alive(), "it waits at the pipe")
        self.assertFalse(done[0].valid)
        self.assertRegex(done[0].problems[0], "cannot be opened|not a regular file")
        self.path.unlink()
        self.ready()

    def test_a_key_that_appears_is_not_replaced(self) -> None:
        """By hand, after the look and before the key is made."""

        for mode in (0o600, 0o644):
            with self.subTest(mode=oct(mode)):
                self.fresh()
                theirs, real = HostKey.generate(), HostKey.generate

                def appears(theirs=theirs, mode=mode):
                    self.path.parent.mkdir(parents=True, exist_ok=True)
                    self.path.write_bytes(theirs.private_bytes())
                    self.path.chmod(mode)
                    return real()

                with mock.patch.object(HostKey, "generate", appears):
                    prepared = self.prepared()
                self.assertEqual(files(self.home.root / "keys"), {str(self.path): (0o100000 | mode, theirs.private_bytes())})
                self.assertEqual(prepared.valid, mode == 0o600)
                if prepared.valid:
                    self.assertEqual(self.named(), theirs.key_id)
                else:
                    self.assertIn("chmod 600", prepared.problems[0])

    def test_the_files_of_a_signed_attempt_stay(self) -> None:
        """Its admission was cut after its ref. A preparation is refused because the ledger exists; so is one with another
        problem too; and one whose wait for the lock ends. None writes a byte in the genesis folder."""

        signature = self.ready()
        self.cut(signature)
        before = files(self.folder)
        for changes, more in (({}, 0), ({"baseline_commit": "0" * 40}, 1)):
            prepared = self.prepared(**changes)
            self.assertEqual((prepared.valid, prepared.report, len(prepared.problems)), (False, None, 1 + more))
            self.assertIn("already exists", prepared.problems[-1])
            self.assertEqual(files(self.folder), before)
        with mock.patch.object(qualification, "LOCK_WAIT", 0.1), self.home.writer("demo"):
            prepared = self.prepared()
        self.assertEqual((prepared.valid, prepared.report, len(prepared.problems)), (False, None, 1))
        self.assertRegex(prepared.problems[0], "another process holds .*writer.lock")
        self.assertEqual(files(self.folder), before)

    def test_another_problem_still_writes_its_report(self) -> None:
        prepared = self.prepared(baseline_commit="0" * 40)
        self.assertFalse(prepared.valid)
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["report.json"])
        self.assertFalse(self.path.exists(), "no key for a preparation with a problem")


class Admit(Genesis):
    def test_an_admission_makes_no_key(self) -> None:
        signature = self.ready()
        known, raw = self.named(), self.path.read_bytes()
        self.path.unlink()
        self.said(self.not_admitted(signature), self.path, "demo", NOTHING, AGAIN, known)
        self.assertFalse(self.path.exists())
        stranger = HostKey.generate()
        self.path.write_bytes(stranger.private_bytes())
        self.path.chmod(0o600)
        self.said(self.not_admitted(signature), self.path, "demo", NOTHING, ANOTHER.format(stranger.key_id), known)
        self.path.unlink()
        (self.home.root / "state" / "demo" / "high-water.json").write_bytes(
            b'{"entry_digest":"sha256:' + b"a" * 64 + b'","position":0}')
        self.said(self.not_admitted(signature), self.path, "demo", NOTHING, MISSING, known)  # not to be given up here
        (self.home.root / "state" / "demo" / "high-water.json").unlink()
        self.path.write_bytes(raw)
        self.path.chmod(0o600)
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")


class Two(Genesis):
    """Two genesis commands at once. ``A`` and ``B`` are threads, each held at a named point until it is let go."""

    def start(self, name: str, call) -> dict:
        found: dict = {}

        def run() -> None:
            try:
                found["value"] = call()
            except BaseException as why:  # noqa: BLE001 - what the command ended with
                found["value"] = why

        found["thread"] = threading.Thread(target=run, name=name, daemon=True)
        found["thread"].start()
        return found

    def ended(self, found: dict):
        found["thread"].join(60)
        self.assertFalse(found["thread"].is_alive())
        return found["value"]

    @contextlib.contextmanager
    def held(self, name: str, owner, where: str):
        """The command ``name`` waits just before ``owner``'s ``where``: ``reached`` tells that it is there, ``go`` lets it
        go on."""

        real, reached, go = getattr(owner, where), threading.Event(), threading.Event()

        def call(*args, **kwargs):
            if threading.current_thread().name == name and not reached.is_set():
                reached.set()
                go.wait(60)
            return real(*args, **kwargs)

        with mock.patch.object(owner, where, call):
            try:
                yield reached, go
            finally:
                go.set()

    def admitting(self, signature: str):
        return lambda: admit_genesis(self.home, "demo", signature)

    def refusal(self, found: dict) -> str:
        value = self.ended(found)
        self.assertIsInstance(value, GenesisRefused)
        self.assertEqual(len(value.problems), 1)
        return value.problems[0]

    def test_a_preparation_that_waited_looks_again(self) -> None:
        """B is held before it takes the lock; A is prepared, signed and admitted meanwhile."""

        for gone in (False, True):
            with self.subTest(key_gone=gone):
                self.fresh()
                with self.held("B", AdmissionHome, "writer") as (reached, go):
                    b = self.start("B", lambda: self.prepared(recorded_at="2026-10-20T00:00:00Z"))
                    self.assertTrue(reached.wait(60))
                    admit_genesis(self.home, "demo", self.ready())
                    if gone:
                        self.path.unlink()
                    before = files(self.home.root)
                    go.set()
                    prepared = self.ended(b)
                self.assertEqual((prepared.valid, prepared.report, len(prepared.problems)), (False, None, 1))
                self.assertIn("already exists", prepared.problems[0])
                self.assertEqual(files(self.home.root), before, "no key is made or changed, and A's proposal is kept")

    def test_an_admission_waits_for_a_preparation(self) -> None:
        """B is held inside the lock, before its first file; A has verified its files and asks for the lock."""

        for name, at in (("another proposal", "2026-10-20T00:00:00Z"), ("the same files", "2026-10-19T00:00:00Z"),
                         ("B does not end", None)):
            with self.subTest(b=name):
                self.fresh()
                signature = self.ready()
                before = files(self.home.root)
                with self.held("B", AdmissionHome, "write_workspace") as (inside, go), \
                        self.held("A", AdmissionHome, "writer") as (asks, on), \
                        mock.patch.object(qualification, "LOCK_WAIT", 0.2 if at is None else 30.0):
                    b = self.start("B", lambda: self.prepared(recorded_at=at or "2026-10-20T00:00:00Z"))  # noqa: B023
                    self.assertTrue(inside.wait(60))
                    a = self.start("A", self.admitting(signature))
                    self.assertTrue(asks.wait(60))
                    on.set()
                    a["thread"].join(0.3)
                    if at is None:
                        self.assertRegex(self.refusal(a), "another process holds .*writer.lock")
                        self.assertEqual(files(self.home.root), before)
                        go.set()
                        self.ended(b)
                        continue
                    self.assertTrue(a["thread"].is_alive(), "A waits")
                    go.set()
                    self.assertTrue(self.ended(b).valid)
                    if name == "the same files":
                        self.assertEqual(self.ended(a).qualification, "QUALIFIED")
                    else:
                        self.assertEqual(self.refusal(a), CHANGED)
                        self.assertFalse(self.home.ledger_repository("demo").exists())
                        self.assertEqual(FileWitness(self.home.witness_root).read("demo"), [])
                        self.assertEqual(admit_genesis(self.home, "demo", self.ready(recorded_at=at)).qualification,
                                         "QUALIFIED")

    def test_an_admission_that_waited_reads_its_key_and_files_again(self) -> None:
        """A is held just before it takes the lock. The key is moved away and the genesis prepared again."""

        signature = self.ready()
        first = self.path.read_bytes()
        with self.held("A", AdmissionHome, "writer") as (reached, go):
            a = self.start("A", self.admitting(signature))
            self.assertTrue(reached.wait(60))
            self.path.unlink()
            second = self.ready()
            before = files(self.home.root)
            go.set()
            self.assertEqual(self.refusal(a), CHANGED)
        self.assertEqual(files(self.home.root), before)
        self.assertNotEqual(self.path.read_bytes(), first)
        self.assertEqual(admit_genesis(self.home, "demo", second).qualification, "QUALIFIED")
        admission, key = engine.Admission(self.home, "demo", self.trees), HostKey.generate()
        rec = record("KEY_LIFECYCLE", target=None, actor=genesis.human_key_id(self.public), fields={
            "action": "REGISTER", "key": {"role": "ISSUE", "id": key.key_id, "public_key": key.public_hex}})
        admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), self.baseline)
        entry = read_chain(self.home.ledger_repository("demo"), "demo").entries[1]
        self.assertEqual(entry.entry["host_key_id"], HostKey.from_private_bytes(self.path.read_bytes()).key_id)

    def test_only_the_key_changed_while_an_admission_waited(self) -> None:
        stranger = HostKey.generate()
        for name, case in (("gone", AGAIN), ("another", ANOTHER.format(stranger.key_id))):
            with self.subTest(key=name):
                self.fresh()
                signature = self.ready()
                known = self.named()
                with self.held("A", AdmissionHome, "writer") as (reached, go):
                    a = self.start("A", self.admitting(signature))
                    self.assertTrue(reached.wait(60))
                    self.path.unlink()
                    if name == "another":
                        self.path.write_bytes(stranger.private_bytes())
                        self.path.chmod(0o600)
                    before = files(self.home.root)
                    go.set()
                    self.said(self.refusal(a), self.path, "demo", NOTHING, case, known)
                self.assertEqual(files(self.home.root), before)

    def test_an_admission_that_waited_for_another_genesis(self) -> None:
        """With the key there, another proposal is prepared; its admission is cut after its ref; it is admitted. What A
        says stays true each time."""

        for name in ("prepared", "cut", "admitted"):
            with self.subTest(meanwhile=name):
                self.fresh()
                signature = self.ready()
                with self.held("A", AdmissionHome, "writer") as (reached, go):
                    a = self.start("A", self.admitting(signature))
                    self.assertTrue(reached.wait(60))
                    second = self.ready(recorded_at="2026-10-20T00:00:00Z")
                    if name == "cut":
                        self.cut(second)
                    elif name == "admitted":
                        admit_genesis(self.home, "demo", second)
                    before = files(self.home.root)
                    go.set()
                    said = self.refusal(a)
                self.assertEqual(said, CHANGED)
                self.assertNotRegex(said, "(?i)nothing was admitted|sign it|signed or appended")
                self.assertEqual(files(self.home.root), before)

    def test_an_admission_that_reads_old_and_new_files(self) -> None:
        """A preparation ends after each of its files; and one that changes only where the product is."""

        real = AdmissionHome.write_workspace
        for written in range(1, 5):
            with self.subTest(written=written):
                self.fresh()
                signature, done = self.ready(), []

                def write(home, ledger_id, name, data, done=done, written=written):
                    if len(done) == written:
                        raise Killed
                    done.append(name)
                    return real(home, ledger_id, name, data)

                with mock.patch.object(AdmissionHome, "write_workspace", write), self.assertRaises(Killed):
                    self.prepared(recorded_at="2026-10-20T00:00:00Z")
                self.not_admitted(signature)
        self.fresh()
        signature, moved = self.ready(), self.root / "moved"
        shutil.copytree(self.product, moved)
        with self.held("A", AdmissionHome, "writer") as (reached, go):
            a = self.start("A", self.admitting(signature))
            self.assertTrue(reached.wait(60))
            self.ready(product_repository=moved)
            before = files(self.home.root)
            go.set()
            self.assertEqual(self.refusal(a), CHANGED)
        self.assertEqual(files(self.home.root), before)


class PilotScript(pilot.Pilot):
    def test_a_refused_preparation_leaves_the_signed_attempts_report(self) -> None:
        """The pilot's own command: the first signature is not refused for its report, before or after the ledger."""

        self.assertEqual(self.prepare(), 0, self.err)
        signature, home = self.sign(), AdmissionHome(self.pilot_home)
        with mock.patch.object(genesis, "write_checkpoint", side_effect=Killed), self.assertRaises(Killed):
            self.admit(signature=signature)
        folder = self.pilot_home / "genesis" / pilot.LEDGER
        before = files(folder)
        spec = genesis.GenesisSpec(project="demo-pilot", ledger_id=pilot.LEDGER, product_repository=self.pilot,
                                   baseline_commit="0" * 40, human_keys=(self.pilot_public,), protocol=pilot.ACCEPTED,
                                   modes=pilot.UNGOVERNED)
        self.assertEqual(len(prepare_genesis(spec, home, lambda commit_id: {}[commit_id]).problems), 2)
        self.assertEqual(files(folder), before)
        self.assertEqual(self.admit(signature=signature), 0, self.err + self.out)  # H4a-1 finishes it
        self.assertEqual(self.admit(signature=signature), 1)
        self.assertEqual(self.out.splitlines()[0], "genesis refused:")
        self.assertIn("already keeps a high-water mark", self.out)
        self.assertNotIn("report", self.out + self.err)


if __name__ == "__main__":
    unittest.main()
