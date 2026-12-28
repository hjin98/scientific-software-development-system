"""Phase H part H7c (H7's plan, reading H7R3 and §4's rows; findings F-H-9 and F-H7-3): a file at a witness that cannot
be read whole. A checkpoint or a notice makes its witness silent, a retirement statement makes the ledger ``UNQUALIFIED``,
and each refuses every recovery kind; none hangs or raises. Every claim is tested at the real owner, on fixture ledgers in
each deployment class; the expected values are the reading's."""

from __future__ import annotations

import contextlib
import errno
import json
import os
import signal
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission import engine
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid, RetirementRefused, Source
from ssds.core.api.v1 import canonical_json
from ssds.dispatcher.schedule import observe
from ssds.interface.operations import present, qualified
from ssds.ledger.append import HostKey, write_retirement
from ssds.ledger.qualification import (NOTICE_BOUND, RETIREMENT_FILE, WITNESS_FILE_BOUND, FileWitness,
                                       RetirementStatement, Unjudged, read_whole, retires)
from ssds.ledger.read import ledger_ref

from ._fixtures import git
from .test_phase_h_h1b import QUORUMS, Access, Ledger, each
from .test_phase_h_h1c import LOSS, RESOLUTION, Commands

CHANGE, RETIREMENT = "WITNESS_SET_REDESIGNATION", "LINEAGE_RETIREMENT"
MIB = 1_048_576
DENIED, LARGE, IRREGULAR = "Permission denied", f"larger than {MIB} bytes", "not a regular file"
WAY_ON = ("Make the file readable, put a verified copy of it from another witness in its place, or take that witness away, "
          "which is a deliberate act: it is then silent")


@contextlib.contextmanager
def limited(seconds: int = 20):
    """What runs here ends: a wait for a pipe's other end is broken off, and fails."""

    def late(*_):
        raise AssertionError(f"still waiting after {seconds} seconds")

    before = signal.signal(signal.SIGALRM, late)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, before)


def under(frames: int, call):
    return call() if frames == 0 else under(frames - 1, call)


def pipe(path: Path) -> None:
    path.unlink(missing_ok=True)
    os.mkfifo(path)


@unittest.skipIf(os.geteuid() == 0, "root reads every file")
class Fixture(Commands):
    def folder(self, led: Ledger, w: str = "a0") -> Path:
        return led.at(w).directory(led.name)

    def genesis(self, led: Ledger, w: str = "a0") -> Path:
        return sorted(self.folder(led, w).glob("*.json"))[0]

    def closed(self, path: Path, mode: int = 0) -> Path:
        """``path`` with ``mode``, until the test ends or :meth:`mended`."""

        before = stat.S_IMODE(path.stat().st_mode)
        path.chmod(mode)
        self.addCleanup(lambda: path.exists() and path.chmod(before))
        return path

    def mended(self, path: Path) -> None:
        path.chmod(0o700 if path.is_dir() else 0o600)

    def settled(self, cls: str) -> Ledger:
        led = self.ledger(cls)
        led.ordinary(), led.read()
        return led

    def padded(self, led: Ledger, spaces: int, w: str = "a0") -> Path:
        path = self.folder(led, w) / RETIREMENT_FILE
        path.write_bytes(b" " * spaces + canonical_json(self.signed(led).to_json()))
        return path

    def unsearched(self, led: Ledger, w: str = "a0") -> Path:
        """A statement, or what may be one, that nobody can read."""

        path = self.folder(led, w) / RETIREMENT_FILE
        path.write_bytes(canonical_json(self.signed(led).to_json()))
        return self.closed(path)

    def everything(self, led: Ledger):
        """The ref, the mark, and each file and folder of the witnesses and of ``keys/``, by what ``lstat`` says."""

        found = {}
        for top in (*led.folders.values(), led.home.root / "keys"):
            for here, folders, files in os.walk(top):
                for path in (here, *(os.path.join(here, name) for name in (*folders, *files))):
                    with contextlib.suppress(PermissionError):
                        info = os.lstat(path)
                        found[path] = info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns
        return led.ref, self.home.high_water(led.name).get(), found

    @contextlib.contextmanager
    def refusing(self, led: Ledger, why: str = "", error=(AdmissionHalted, EntryInvalid)):
        before = self.everything(led)
        with limited(), self.assertRaisesRegex(error, why) as caught:
            yield caught
        self.assertEqual(self.everything(led), before)

    def lost_word(self, led: Ledger, path: Path, cause: str, w: str = "a0") -> str:
        return f"witness {w!r}: {path} cannot be read: {cause}"

    def statements(self, led: Ledger) -> list[str]:
        return sorted(spec.id for spec, folder in led.folders.items()
                      if isinstance(FileWitness(folder).statement(led.name), RetirementStatement))


# -- the reader of one file ------------------------------------------------------------------------------------------------


class OneFile(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "file"

    def test_the_bounds(self) -> None:
        self.assertEqual((WITNESS_FILE_BOUND, NOTICE_BOUND), (MIB, 16 * MIB), "H7's plan, §1's table")
        for size in (0, 1, 65_536, 65_537, 100_000):
            self.path.write_bytes(os.urandom(size))
            self.assertEqual(read_whole(self.path, 100_000), self.path.read_bytes())
        self.path.write_bytes(b"x" * 100_001)
        with self.assertRaisesRegex(OSError, "larger than 100000 bytes"):
            read_whole(self.path, 100_000)

    def test_only_a_regular_file(self) -> None:
        other = self.path.with_name("other")
        other.write_bytes(b"{}")
        for name, make in {"a folder": self.path.mkdir, "a pipe": lambda: os.mkfifo(self.path),
                           "a link": lambda: self.path.symlink_to(other), "nothing": lambda: None}.items():
            with self.subTest(file=name):
                make()
                before = len(os.listdir("/proc/self/fd"))
                with limited(), self.assertRaises(OSError):
                    read_whole(self.path, MIB)
                self.assertEqual(len(os.listdir("/proc/self/fd")), before, "none is left open")
                if self.path.is_dir():
                    self.path.rmdir()
                else:
                    self.path.unlink(missing_ok=True)

    def test_a_folder_that_is_listed_once(self) -> None:
        """What a second look says, once the folder has changed, is no answer for the first."""

        folder = self.path.with_name("l")
        folder.mkdir()
        for second in (lambda path: [], mock.Mock(side_effect=FileNotFoundError(errno.ENOENT, "gone"))):
            with self.subTest(second=second):
                looks = iter((mock.Mock(side_effect=PermissionError(errno.EACCES, DENIED)), second, second))
                witness = FileWitness(folder.parent)
                with mock.patch.object(os, "listdir", lambda path: next(looks)(path)):  # noqa: B023
                    self.assertIsNone(witness.read("l"))
                self.assertEqual(witness.unread, (Unjudged(folder, DENIED),))

    def test_a_file_that_nobody_could_sign_is_no_statement_at_any_depth(self) -> None:
        key, folder = HostKey.generate(), self.path.parent / "l"
        folder.mkdir()
        for depth in (10, 160, 400, 900, 5_000, 200_000):
            body = json.dumps({"ledger_id": "l", "kind": "RETIREMENT", "last_position": 1, "last_entry_digest": "x",
                               "successor_genesis_digest": "y",
                               "signatures": [{"key_id": key.key_id, "signature": "00"}]})[:-1]
            (folder / RETIREMENT_FILE).write_text(f'{body}, "successor_ledger_id": {"[" * depth}{"]" * depth}}}')
            found = FileWitness(folder.parent).statement("l")
            for frames in (0, 600, 850):  # who judges it may stand deeper than who read it
                with self.subTest(depth=depth, frames=frames):
                    self.assertIs(under(frames, lambda: retires(found, "l", {key.key_id: key.public_hex})),  # noqa: B023
                                  False)


# -- a checkpoint, or the notice beside it --------------------------------------------------------------------------------


class SilentWitness(Fixture):
    @contextlib.contextmanager
    def vanishing(self, led: Ledger, name: str, *ws: str):
        """``name`` is listed at ``ws`` and gone when it is opened."""

        real, roots = FileWitness.listing, {led.at(w).root for w in ws}

        def listing(witness, ledger_id):
            found, why = real(witness, ledger_id)
            return (sorted({*found, name}) if witness.root in roots and found is not None else found), why

        with mock.patch.object(FileWitness, "listing", listing):
            yield

    @contextlib.contextmanager
    def bad(self, led: Ledger, fault: str, *ws: str):
        with contextlib.ExitStack() as held:
            for w in ws:
                path = self.genesis(led, w)
                if fault == "mode 0":
                    self.closed(path)
                elif fault == "a pipe":
                    pipe(path)
                elif fault == "too large":
                    path.write_bytes(b" " * MIB + path.read_bytes())
                elif fault == "a folder zzz.json":
                    (path.parent / "zzz.json").mkdir()
                elif fault == "a folder as its notice":
                    path.with_suffix(".notice").mkdir()
                elif fault == "a link":
                    path.rename(path.with_name("kept"))
                    path.symlink_to("kept")
                else:
                    name = path.name if fault == "gone" else path.with_suffix(".notice").name
                    path.unlink() if fault == "gone" else None
                    held.enter_context(self.vanishing(led, name, w))
            yield

    FAULTS = ("mode 0", "a pipe", "too large", "a folder zzz.json", "a folder as its notice", "a link", "gone",
              "its notice gone")

    @each()
    def test_one_witness(self, led: Ledger) -> None:
        for fault in self.FAULTS:
            with self.subTest(fault=fault):
                led = self.settled(led.cls)
                with self.bad(led, fault, "a0"), limited():
                    self.assertIsNone(led.at("a0").read(led.name))
                    held = led.read()
                    if led.cls == "LOCAL_TRUST":
                        self.assertEqual((held.state, held.missing), ("UNQUALIFIED", ()))
                        with self.refusing(led, "the ledger is UNQUALIFIED"):
                            led.ordinary()
                        for command in (("status",), ("dispatcher", "serve")):
                            done = self.command(led, *command)
                            self.assertIsInstance(done.exception, (SystemExit, type(None)), done.exception)
                            self.assertEqual(json.loads(done.stdout)["qualification"], "UNQUALIFIED")
                    else:
                        self.assertEqual((held.state, held.head), ("QUALIFIED", 1))
                        self.assertEqual(led.ordinary(), 2)
                        self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 2))
                        self.assertNotIn("a0", led.holders(2), "it does not answer, so it is not written")

    @each(*QUORUMS)
    def test_two_witnesses(self, led: Ledger) -> None:
        for fault in self.FAULTS:
            with self.subTest(fault=fault):
                led = self.settled(led.cls)
                with self.bad(led, fault, "a0", "a1"), limited():
                    self.assertEqual(led.state(), "UNQUALIFIED")
                    with self.refusing(led, "the ledger is UNQUALIFIED"):
                        led.ordinary()

    @each()
    def test_what_it_hides_is_not_denied(self, led: Ledger) -> None:
        """Its highest checkpoint conflicts and cannot be read. To pass over that file would leave one that is at the
        replica's head, and with it the answers of a read quorum."""

        led.read()
        stray = led.stray("a0")
        led.forget_mark()
        self.closed(next(self.folder(led).glob(f"*{stray.digest.removeprefix('sha256:')}.json")))
        if led.cls != "LOCAL_TRUST":
            led.silence(led.model["witnesses"][-1]["id"])
        self.assertEqual(led.state(), "UNQUALIFIED")
        with self.refusing(led, "the ledger is UNQUALIFIED"):
            led.ordinary()

    @each()
    def test_a_file_at_its_bound_is_read(self, led: Ledger) -> None:
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        path = self.genesis(led, "b0")
        notice = path.with_suffix(".notice")
        for file, bound in ((path, MIB), (notice, 16 * MIB)):
            data = file.read_bytes()
            file.write_bytes(b" " * (bound - len(data)) + data)
            (found,) = led.at("b0").read(led.name)
            self.assertTrue(found.noted({led.key.key_id: led.key.public_hex}))
            file.write_bytes(b" " * (bound - len(data) + 1) + data)
            self.assertIsNone(led.at("b0").read(led.name))
            file.write_bytes(data)


# -- a retirement statement --------------------------------------------------------------------------------------------------


class Statement(Fixture):
    def unqualified(self, led: Ledger, path: Path, cause: str, w: str = "a0") -> None:
        """Every reader says so and names the witness, the file and the cause, and an ordinary request is refused."""

        with limited():
            why = self.lost_word(led, path, cause, w)
            held = led.read()
            self.assertEqual((held.state, held.missing), ("UNQUALIFIED", (why,)))
            shown = present(Access(led), self.trees)
            self.assertEqual((shown.state, shown.current, shown.gate_receipt), ("UNQUALIFIED", False, None))
            self.assertIn(why, shown.withheld)
            report = observe(led.chain(), self.trees, qualified(Access(led))[-1])
            self.assertEqual((report["qualification"], report["would_issue"], report["missing"]), ("UNQUALIFIED", [], [why]))
            with self.refusing(led) as caught:
                led.ordinary()
            self.assertIn(why, str(caught.exception))
            if led.cls == "LOCAL_TRUST":
                done = self.command(led, "status")
                self.assertIsInstance(done.exception, (SystemExit, type(None)), done.exception)
                self.assertIn(why, json.loads(done.stdout)["assertion_withheld"])

    @each()
    def test_a_signed_one_at_one_witness(self, led: Ledger) -> None:
        for older in (False, True):
            for spaces in (0, 1_000_000, MIB):
                with self.subTest(older_set=older, spaces=spaces):
                    led = self.settled(led.cls)
                    if older:
                        led.admit(led.redesignation(led.witnesses(led.cls, "b"))), led.read()
                    path = self.padded(led, spaces)
                    if spaces < MIB:
                        self.assertEqual(led.state(), "RETIRED")
                        with self.refusing(led):
                            led.ordinary()
                    else:
                        self.unqualified(led, path, LARGE)

    @each()
    def test_one_that_cannot_be_reached(self, led: Ledger) -> None:
        for name in ("mode 0", "folder of mode 0", "folder of mode 0400"):
            with self.subTest(file=name):
                led = self.settled(led.cls)
                folder = self.folder(led)
                path = self.unsearched(led) if name == "mode 0" else folder / RETIREMENT_FILE
                if name != "mode 0":  # nobody knows what may be there
                    self.closed(folder, 0o400 if "0400" in name else 0)
                self.unqualified(led, path, DENIED)

    @each()
    def test_one_that_changes_between_the_look_and_the_opening(self, led: Ledger) -> None:
        for name, cause in (("gone", "No such file or directory"), ("a pipe", IRREGULAR)):
            with self.subTest(now=name):
                led = self.settled(led.cls)
                path, kept = self.padded(led, 0), self.folder(led) / "kept"
                real = os.lstat

                def looked(at, *args, **kw):
                    if at != path:  # noqa: B023
                        return real(at, *args, **kw)
                    if kept.exists():  # noqa: B023
                        kept.replace(path)  # noqa: B023
                    found = real(path)  # noqa: B023
                    path.rename(kept)  # noqa: B023
                    if name == "a pipe":  # noqa: B023
                        os.mkfifo(path)  # noqa: B023
                    return found

                with limited(), mock.patch.object(os, "lstat", looked):
                    self.assertEqual(led.at("a0").statement(led.name), Unjudged(path, cause))
                    self.assertEqual(led.read().missing, (self.lost_word(led, path, cause),))
                    ref = led.ref
                    with self.assertRaisesRegex(AdmissionHalted, "the ledger is UNQUALIFIED"):
                        led.ordinary()
                    self.assertEqual(led.ref, ref)

    @each()
    def test_what_is_no_statement_is_still_none(self, led: Ledger) -> None:
        for name in ("a folder", "a pipe", "a link", "empty", "a marker"):
            with self.subTest(file=name), limited():
                led = self.settled(led.cls)
                path = self.folder(led) / RETIREMENT_FILE
                {"a folder": path.mkdir, "a pipe": lambda: os.mkfifo(path),  # noqa: B023
                 "a link": lambda: path.symlink_to("nowhere"), "empty": path.touch,  # noqa: B023
                 "a marker": lambda: path.write_bytes(b"{}")}[name]()  # noqa: B023
                self.assertIsNone(led.at("a0").statement(led.name))
                self.assertEqual((led.state(), led.ordinary()), ("QUALIFIED", 2))

    @each(*QUORUMS)
    def test_a_readable_one_beside_one_that_is_not(self, led: Ledger) -> None:
        for bad, good in (("a0", "a1"), ("a1", "a0")):
            with self.subTest(bad=bad):
                led = self.settled(led.cls)
                self.padded(led, MIB, bad)
                write_retirement(led.at(good), self.signed(led))
                self.assertEqual(led.state(), "RETIRED")
                with self.refusing(led, "RETIRED|retired", RetirementRefused):
                    led.admit(led.retirement())

    @each()
    def test_a_readable_one_beside_an_unreadable_checkpoint(self, led: Ledger) -> None:
        led = self.settled(led.cls)
        self.padded(led, 0)
        self.closed(self.genesis(led))
        self.assertEqual(led.state(), "RETIRED")
        with self.refusing(led, "retired", RetirementRefused):
            led.admission().prepare_loss()

    @each()
    def test_with_no_chain_to_read(self, led: Ledger) -> None:
        """The pinned genesis's witnesses are asked, and what is missing is named beside what cannot be judged."""

        led.read()
        path = self.unsearched(led)
        git(led.repository, "update-ref", "-d", ledger_ref(led.name))
        held = led.read()
        self.assertEqual((held.state, held.missing),
                         ("UNQUALIFIED", ("no readable genesis", self.lost_word(led, path, DENIED))))


# -- what goes on beside such a file -----------------------------------------------------------------------------------------


class Beside(Fixture):
    def test_a_restore(self) -> None:
        for name in ("checkpoint", "statement"):
            with self.subTest(file=name):
                led = self.ledger("TEAM")
                self.grow(led), self.grow(led), led.read()
                tip, source = led.ref, self.clone(led)
                led.rewind(2)
                path = self.closed(self.genesis(led)) if name == "checkpoint" else self.padded(led, MIB)
                report = led.admission().restore(Source(source))
                self.assertEqual((led.ref, report["state"]),
                                 (tip, "QUALIFIED" if name == "checkpoint" else "UNQUALIFIED"))
                self.mended(path) if name == "checkpoint" else path.write_bytes(b"{}")
                self.works(led)

    @each(*QUORUMS)
    def test_a_retirement_is_published_to_the_others(self, led: Ledger) -> None:
        """Also where as many statements cannot be judged as a quorum has: none of them counts as published."""

        for bad in (["a0"], ["a0", "a1", "a2"][: led.model["q_a"]]):
            with self.subTest(bad=bad):
                led = self.settled(led.cls)
                self.kill(lambda: led.admit(led.retirement()), 0, "write_retirement")  # noqa: B023
                for w in bad:
                    (self.folder(led, w) / RETIREMENT_FILE).write_bytes(b"{}")
                    self.closed(self.folder(led, w) / RETIREMENT_FILE)
                self.assertEqual(led.state(), "UNQUALIFIED")
                with self.assertRaisesRegex(AdmissionHalted, "RETIRED" if len(bad) == 1 else "not yet held by q_a"):
                    led.admission().held_head()
                self.assertEqual(self.statements(led), [w for w in self.all(led) if w not in bad])
                self.assertEqual(led.state(), "RETIRED")


# -- the recovery kinds ---------------------------------------------------------------------------------------------------------


class Recovery(Fixture):
    def bad(self, led: Ledger, name: str, w: str = "a0") -> tuple[Path, str]:
        if name == "checkpoint":
            return self.closed(self.genesis(led, w)), DENIED
        return self.padded(led, MIB, w), LARGE

    def preparations(self, led: Ledger, new: dict):
        for kind in (CHANGE, LOSS, RESOLUTION):
            yield f"prepare {kind}", lambda kind=kind: self.prepared(led, kind,
                                                                     **({"witnesses": new} if kind == CHANGE else {}))
        yield "prepare_loss", lambda: led.admission().prepare_loss()
        yield "prepare_redesignation", lambda: led.admission().prepare_redesignation(new)

    @each()
    def test_a_healthy_ledger(self, led: Ledger) -> None:
        for name in ("checkpoint", "statement"):
            with self.subTest(file=name):
                led = self.settled(led.cls)
                new = led.witnesses(led.cls, "n")
                asked = {**dict(self.requests(led)), CHANGE: led.redesignation(new), RETIREMENT: led.retirement()}
                del asked["REPLICA_REDESIGNATION"]  # it has no admissible state (F50)
                path, cause = self.bad(led, name)
                said = self.lost_word(led, path, cause)
                for what, run in (*((k, lambda r=r: led.admit(r)) for k, r in asked.items()),  # noqa: B023
                                  *self.preparations(led, new)):
                    with self.subTest(request=what), self.refusing(led, error=AdmissionHalted) as caught:
                        run()
                    self.assertIn(said, str(caught.exception))
                    self.assertIn(WAY_ON, str(caught.exception))
                led.silence("a0")
                for what, run in ((LOSS, led.loss), (RESOLUTION, led.resolution)):  # noqa: B023
                    with self.subTest(silent=what), self.refusing(led) as caught:
                        led.admit(run())
                    self.assertNotIn(said, str(caught.exception))
                if led.cls == "LOCAL_TRUST":
                    with self.refusing(led):
                        led.admit(led.retirement())
                    self.assertEqual(led.admit(led.redesignation(new)), 2)
                    self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 2))
                    continue
                self.assertEqual(led.admit(asked[CHANGE] if led.read().current else led.redesignation(new)), 2)
                self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 2))
                led = self.settled(led.cls)
                led.silence("a0")
                self.assertEqual((led.admit(led.retirement()), led.state()), (2, "RETIRED"))

    @each()
    def test_every_file_is_named(self, led: Ledger) -> None:
        led = self.settled(led.cls)
        files = sorted(self.folder(led).glob("*.json"))
        self.assertEqual(len(files), 2)
        for path in files:
            self.closed(path)
        statement = self.padded(led, MIB, self.all(led)[-1])
        with self.refusing(led, error=AdmissionHalted) as caught:
            led.admission().prepare_loss()
        for said in (*(self.lost_word(led, path, DENIED) for path in files),
                     self.lost_word(led, statement, LARGE, self.all(led)[-1])):
            self.assertIn(said, str(caught.exception))

    @each()
    def test_an_older_copy_beside_a_change_it_could_see(self, led: Ledger) -> None:
        """One old witness is left, and it holds an admitted change of set with its notice (B1). Taken as silent, the copy
        would name a set of its own over that change, and two copies would read ``QUALIFIED``."""

        for name in ("checkpoint", "statement", "folder that cannot be listed"):
            with self.subTest(file=name):
                led = self.settled(led.cls)
                led.admit(led.redesignation(led.witnesses(led.cls, "b"))), led.read()
                led.rewind(), led.forget_mark()
                led.silence(*[w for w in self.all(led) if w != "a0"])
                new = led.witnesses(led.cls, "n")
                led.silence("a0")
                change = led.redesignation(new)
                led.answer("a0")
                path, cause = (self.closed(self.folder(led), 0o300), DENIED) if "folder" in name else self.bad(led, name)
                said = self.lost_word(led, path, cause)
                asked = {**dict(self.requests(led)), CHANGE: change}
                del asked["REPLICA_REDESIGNATION"]
                for what, run in (*((k, lambda r=r: led.admit(r)) for k, r in asked.items()),  # noqa: B023
                                  *self.preparations(led, new)):
                    with self.subTest(request=what), self.refusing(led, error=AdmissionHalted) as caught:
                        run()
                    self.assertIn(said, str(caught.exception))
                led.silence("a0")
                for what, run, why in ((LOSS, led.loss, "gives 0 of the"),  # noqa: B023
                                       (RESOLUTION, led.resolution, ""), (RETIREMENT, led.retirement, "")):  # noqa: B023
                    with self.subTest(silent=what), self.refusing(led, why):
                        led.admit(run())
                self.assertEqual(led.admit(change), 2)
                self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 2))

    @each()
    def test_from_another_side(self, led: Ledger) -> None:
        for name in ("checkpoint", "statement"):
            with self.subTest(file=name):
                led = self.ledger(led.cls)
                _, _, source = self.forked(led, [])
                prepared = self.prepared(led, RESOLUTION, source)
                path, cause = self.bad(led, name)
                for what, run in (("prepared", lambda: self.prepared(led, RESOLUTION, source)),  # noqa: B023
                                  ("admitted", lambda: self.admitted(led, prepared))):  # noqa: B023
                    with self.subTest(request=what), self.refusing(led, error=AdmissionHalted) as caught:
                        run()
                    self.assertIn(self.lost_word(led, path, cause), str(caught.exception))
                self.mended(path) if name == "checkpoint" else path.unlink()
                self.assertEqual(self.admitted(led, prepared), 2)

    @each()
    def test_an_interrupted_record(self, led: Ledger) -> None:
        for kind in ("redesignation", "loss", "resolution"):
            for name in ("checkpoint", "statement"):
                for writes in (0, 1):
                    if kind == "resolution" and led.cls == "LOCAL_TRUST" or writes and led.cls == "LOCAL_TRUST":
                        continue
                    with self.subTest(kind=kind, file=name, writes=writes):
                        led = self.ledger(led.cls)
                        led.read()
                        if kind == "redesignation":
                            rec = led.redesignation(led.witnesses(led.cls, "b"))
                        else:
                            led.stray(*(["a0"] if kind == "resolution" else []))
                            rec = getattr(led, kind)()
                        self.kill(lambda: led.admit(rec), writes)  # noqa: B023
                        path, cause = self.bad(led, name)
                        with self.refusing(led) as caught:
                            led.admission().held_head()
                        self.assertIn(self.lost_word(led, path, cause), str(caught.exception))
                        self.assertNotIn("step back", str(caught.exception))
                        self.mended(path) if name == "checkpoint" else path.unlink()
                        led.admission().held_head()
                        self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 1))

    @each()
    def test_an_interrupted_retirement(self, led: Ledger) -> None:
        """A statement that cannot be judged may name another one (HR11)."""

        led.read()
        self.kill(lambda: led.admit(led.retirement()), 0)
        path = self.padded(led, MIB)
        with self.refusing(led):
            led.admission().held_head()
        path.unlink()
        with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
            led.admission().held_head()
        self.assertEqual(led.state(), "RETIRED")

    @each()
    def test_one_that_breaks_after_the_append(self, led: Ledger) -> None:
        """The record stays unfinished as after a crash: no later set gets it before the file is mended."""

        led = self.settled(led.cls)
        change, real = led.redesignation(led.witnesses(led.cls, "b")), engine.append_entry

        def appended(*args, **kw):
            entry = real(*args, **kw)
            self.closed(self.genesis(led))
            return entry

        with mock.patch.object(engine, "append_entry", appended), \
                self.assertRaisesRegex(AdmissionHalted, "is appended but not yet held"):
            led.admit(change)
        self.mended(self.genesis(led))
        self.assertEqual(led.holders(2), [])
        led.admission().held_head()
        self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 2))

    @each()
    def test_evidence_of_a_retirement_comes_first(self, led: Ledger) -> None:
        """Read in the first look, and its file unreadable from the next one on."""

        led = self.settled(led.cls)
        change, path, real = led.redesignation(led.witnesses(led.cls, "b")), self.padded(led, 0), Admission._ask

        def asked(*args):
            found = real(*args)
            self.closed(path)
            return found

        with mock.patch.object(Admission, "_ask", asked), self.assertRaises(RetirementRefused) as caught:
            led.admit(change)
        self.assertEqual([e["witness"]["id"] for e in caught.exception.evidence], ["a0"])

    @each()
    def test_a_notice_that_nobody_would_read(self, led: Ledger) -> None:
        led.admission().held_head()  # the host's mark
        change = led.redesignation(led.witnesses(led.cls, "b"))
        with mock.patch.object(engine, "NOTICE_BOUND", 1_000), \
                self.refusing(led, "the notice of this WITNESS_SET_REDESIGNATION would be larger than the 1000 bytes",
                              EntryInvalid):
            led.admit(change)
        self.assertEqual(led.admit(change), 1)

    def test_the_commands(self) -> None:
        led = self.settled("LOCAL_TRUST")
        path = self.genesis(led)
        pipe(path)
        with limited():
            for kind in (LOSS, RESOLUTION):
                said = self.run_command(led, "recover", kind, "--actor", self.human(), code=1)
                self.assertIn(self.lost_word(led, path, IRREGULAR), said.replace("\n", " ").replace("  ", " "))


if __name__ == "__main__":
    unittest.main()
