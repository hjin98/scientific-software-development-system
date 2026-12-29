"""Phase H step H1a (plan §3.2, readings HR6 and HR7; C-H1; findings F-H-1 and F-H-7): the high-water mark is a
compare-and-set, one writer at a time writes what can admit something, and the ledger's Git reads no operator
configuration. Every claim is tested at the real owner, on fixture ledgers; expected values are HR6's table's."""

from __future__ import annotations

import fcntl
import os
import select
import shutil
import signal
import subprocess
import time
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission import engine
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid
from ssds.admission.genesis import GenesisRefused, admit_genesis, prepare_genesis
from ssds.cli import Composition, HomeAccess
from ssds.interface.operations import qualified
from ssds.ledger import append, qualification
from ssds.ledger.qualification import FileWitness, HighWaterMark, Home, HomeRefused, StateRefused
from ssds.ledger.read import _Objects, ledger_head, ledger_ref, with_id

from ._fixtures import commit, entry, git, plant_mark, record, sshsig
from .test_admission_genesis import GenesisFixture
from .test_admission_requests import finding
from .test_gate_lift_l7c import WAIT, PublicationWaiting, Publishing
from .test_phase_f_step7c import LossFixture, TeamLedger

OTHER = "sha256:" + "7" * 64


def short_wait(seconds: float = 0.2):
    return mock.patch.object(qualification, "LOCK_WAIT", seconds)


def free(path: Path) -> bool:
    """Whether nobody holds the lock at ``path`` now."""

    with open(path, "a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        return True


class Child:
    """A real second process (a fork) running ``body(say, wait)``; ``hear`` is the parent's end, ``go`` releases it."""

    def __init__(self, case: unittest.TestCase, body) -> None:
        said, says = os.pipe()
        waits, released = os.pipe()
        self.pid = os.fork()
        if self.pid == 0:
            code = 1
            try:
                os.close(released)
                body(lambda text: os.write(says, text.encode() + b"\n"), lambda: os.read(waits, 1))
                code = 0
            except BaseException as exc:  # noqa: BLE001 - reported to the parent, never into its test runner
                os.write(says, f"{type(exc).__name__}: {exc}".replace("\n", " ").encode() + b"\n")
            finally:
                os._exit(code)
        os.close(says), os.close(waits)
        self._said, self._released, self.code = os.fdopen(said, "rb"), released, None
        case.addCleanup(self.end)

    def hear(self, timeout: float = 60) -> str:
        if not select.select([self._said], [], [], timeout)[0]:
            raise AssertionError("the child said nothing")
        return self._said.readline().decode().strip()

    def go(self) -> None:
        os.write(self._released, b"g")

    def kill(self) -> None:
        os.kill(self.pid, signal.SIGKILL)
        self.wait()

    def wait(self) -> int:
        if self.code is None:
            self.code = os.waitstatus_to_exitcode(os.waitpid(self.pid, 0)[1])
        return self.code

    def end(self) -> None:
        if self.code is None:
            self.kill()
        self._said.close(), os.close(self._released)


class DemoLedger(LossFixture):
    """The ``LOCAL_TRUST`` fixture ledger, read as the Interface and ``dispatcher serve`` read it."""

    def access(self) -> HomeAccess:
        return HomeAccess(Home(self.home.root), "demo")

    def read(self):
        return qualified(self.access())[-1]

    def mark(self) -> HighWaterMark | None:
        return self.home.high_water("demo").get()

    def head(self) -> HighWaterMark:
        last = self.entries()[-1]
        return HighWaterMark(last.position, last.digest)

    def finding_request(self, note: str):
        return self.human_request([with_id({**finding(note=note), "actor": self.human()})])

    def writer(self) -> Admission:
        return Admission(self.home, "demo", self.trees, product=self.product)

    def ref(self) -> str | None:
        return ledger_head(self.home.ledger_repository("demo"), "demo")

    def checkpoints(self) -> set[int]:
        return {c.position for c in FileWitness(self.home.witness_root).read("demo")}


class MarkTable(DemoLedger):
    """HR6's table, row by row."""

    def setUp(self) -> None:
        super().setUp()
        self.store = self.home.high_water("demo")

    def unwritten(self, held, state: str) -> None:
        """The reading is ``state`` and the mark file is the very file it was."""

        before = os.stat(self.store.path)
        self.assertEqual(held().state, state)
        after = os.stat(self.store.path)
        self.assertEqual((after.st_ino, after.st_mtime_ns), (before.st_ino, before.st_mtime_ns))

    def test_an_ancestor_moves_to_the_head_and_the_head_is_not_rewritten(self) -> None:
        first = self.entries()[0]
        plant_mark(self.store, 0, first.digest)
        self.assertEqual(self.read().state, "QUALIFIED")
        self.assertEqual(self.mark(), self.head())
        self.unwritten(self.read, "QUALIFIED")

    def test_no_mark_is_written_at_the_head(self) -> None:
        self.store.path.unlink()
        self.read()
        self.assertEqual(self.mark(), self.head())

    def test_a_late_writer_never_lowers_the_mark(self) -> None:
        access = self.access()
        seen, chain = access.high_water(), access.chain()
        held = self.admission.qualification(chain)
        self.admit_finding("one")
        newer = self.mark()
        self.assertFalse(access.settle(chain, seen, held), "the mark and the ref moved: read again")
        self.assertEqual(self.mark(), newer)
        self.assertEqual(self.read().head, newer.position)

    def test_an_unmoved_mark_is_not_enough_when_the_ref_moved(self) -> None:
        self.assertFalse(self.store.advance(self.mark(), HighWaterMark(0, OTHER), lambda: False))
        self.assertFalse(self.store.advance(None, HighWaterMark(0, OTHER), lambda: True))
        looked = []
        plant_mark(self.store, 0, self.entries()[0].digest)
        self.assertTrue(self.store.advance(self.mark(), self.head(),
                                           lambda: looked.append(free(self.store.lock)) or True))
        self.assertEqual(looked, [False], "the ref is looked at under the mark's lock")
        self.assertEqual(self.mark(), self.head())

    def test_a_state_that_is_not_current_stands_only_while_nothing_moved(self) -> None:
        self.admit_finding("one")
        full = self.ref()
        self.rewind()
        access = self.access()
        seen, chain = access.high_water(), access.chain()
        held = self.admission.qualification(chain, seen=seen)
        self.assertEqual((held.state, access.settle(chain, seen, held)), ("ROLLBACK", True))
        git(self.home.ledger_repository("demo"), "update-ref", ledger_ref("demo"), full)
        self.assertFalse(access.settle(chain, seen, held), "the ref moved")
        self.rewind()
        plant_mark(self.store, chain.entries[-1].position, chain.entries[-1].digest)
        self.assertFalse(access.settle(chain, seen, held), "the mark moved")

    def test_another_digest_at_the_marks_position_is_a_fork(self) -> None:
        plant_mark(self.store, self.head().position, OTHER)
        self.unwritten(self.read, "FORK")

    def test_a_mark_beyond_the_chain_is_rollback(self) -> None:
        self.admit_finding("one")
        self.rewind()
        self.unwritten(self.read, "ROLLBACK")
        with self.assertRaisesRegex(AdmissionHalted, "ROLLBACK"):
            self.writer().held_head()

    def test_a_held_loss_lowers_the_mark_for_its_writer_and_for_a_later_reader(self) -> None:
        self.admit_finding("one"), self.admit_finding("two")
        lost = self.mark()
        self.rewind(2)
        position = self.loss()
        self.assertLess(position, lost.position)
        self.assertEqual(self.mark(), self.head())
        plant_mark(self.store, lost.position, lost.entry_digest)  # a home that kept the abandoned head
        self.assertEqual(self.read().state, "QUALIFIED")
        self.assertEqual(self.mark(), self.head())

    def test_a_loss_no_quorum_holds_moves_nothing(self) -> None:
        self.admit_finding("one")
        self.rewind()
        lost = self.mark()
        with mock.patch.object(engine, "write_checkpoint", side_effect=OSError("crash")), \
                self.assertRaises(AdmissionHalted):
            self.loss()
        self.assertEqual(self.entries()[-1].lifecycle["kind"], "LEDGER_LOSS", "appended")
        self.assertEqual(self.mark(), lost)

    def test_unqualified_halted_and_unparsed_write_nothing(self) -> None:
        shutil.move(self.home.witness_root / "demo", self.root / "away")
        self.home.witness_root.chmod(0o000)
        self.addCleanup(self.home.witness_root.chmod, 0o700)
        with mock.patch.object(HomeAccess, "witness_reports", lambda s, ws: ({w: None for w in ws}, {})), \
                mock.patch.object(Home, "check"):
            self.unwritten(self.read, "UNQUALIFIED")
        self.home.witness_root.chmod(0o700)
        shutil.move(self.root / "away", self.home.witness_root / "demo")
        repository, last = self.home.ledger_repository("demo"), self.entries()[-1]
        bad = entry("demo", last.position + 1, last.digest, self.admission.key, kind="ABSORPTION", obs=self.baseline,
                    absorption={"fence": None})
        append.append_entry(repository, {**bad, "unknown": 1}, self.admission.key, last.commit)
        self.unwritten(self.read, "INTEGRITY_HALT")

    def test_a_mark_that_does_not_parse_refuses_and_is_never_no_mark(self) -> None:
        for data in (b"", b"{}", b"[1]", b'{"entry_digest":"x","position":1}', b'{"entry_digest":"%s","position":-1}'
                     % OTHER.encode(), b'{"entry_digest":"%s","position":true}' % OTHER.encode()):
            with self.subTest(data=data):
                self.store.path.write_bytes(data)
                with self.assertRaises(StateRefused):
                    self.read()
                with self.assertRaises(AdmissionHalted):
                    self.admit(self.finding_request("one"))
                self.assertEqual(self.store.path.read_bytes(), data)


class ForkMark(TeamLedger):
    def test_a_held_resolution_only_moves_the_mark_forward(self) -> None:
        stray = self.append(self.genesis, 1, "1")
        self.checkpoint(stray, "w0")
        self.rewind_to_genesis()
        plant_mark(self.home.high_water("team"), 0, self.genesis.digest)
        admission = self.team()
        rec = record("FORK_RESOLUTION", target=None, actor=self.human(),
                     fields={"abandoned": admission.prepare_loss()["abandoned"]})
        position = admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), None)
        self.assertEqual(self.home.high_water("team").get().position, position)


class RetiredMark(DemoLedger):
    def test_a_retired_reading_writes_nothing(self) -> None:
        rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(), fields={
            "successor": {"ledger_id": "demo-2", "genesis_digest": "sha256:" + "2" * 64}})
        with short_wait():  # the retirement, its append and its publication take the lock once between them
            self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)), None)
        store = self.home.high_water("demo")
        plant_mark(store, 0, self.entries()[0].digest)
        self.assertEqual(self.read().state, "RETIRED")
        self.assertEqual(store.get().position, 0)


class Locks(DemoLedger):
    def test_a_lock_is_exclusive_bounded_and_a_regular_file(self) -> None:
        path = self.root / "locks" / "one.lock"
        with qualification.exclusive(path):
            self.assertFalse(free(path))
            with short_wait(), self.assertRaisesRegex(StateRefused, "another process holds"):
                with qualification.exclusive(path):
                    self.fail("taken twice")
        self.assertTrue(free(path))
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        for make in (os.mkfifo, os.mkdir, lambda p: os.symlink(path, p)):
            odd = self.root / "locks" / "odd"
            make(odd)
            with self.assertRaises(StateRefused):
                with qualification.exclusive(odd):
                    self.fail("not a lock file")
            odd.rmdir() if odd.is_dir() else odd.unlink()

    def test_every_write_that_can_admit_holds_the_locks_it_needs(self) -> None:
        """Genesis, a request, a key, a completion, a loss and a retirement: each ref move under both locks, each
        checkpoint and statement under the writer's, and the writer's taken first. A genesis's checkpoint is under both
        (H4R2)."""

        home = type(self.home)(self.root / "second-home")
        writer, marks = (home.root / "state" / "demo" / n for n in ("writer.lock", "high-water.lock"))
        seen: list[str] = []
        real = {"_git": append._git, "write_checkpoint": engine.write_checkpoint,
                "write_retirement": engine.write_retirement}

        def git_call(repo, args, *rest, **kw):
            if args[0] == "update-ref":
                self.assertEqual((free(writer), free(marks)), (False, False))
                self.assertEqual([os.fstat(fd).st_ino for fd in kw["locks"]],
                                 [lock.stat().st_ino for lock in (writer, marks)], "Git holds both itself")
                seen.append("ref")
            return real["_git"](repo, args, *rest, **kw)

        def under(name, marks_free=True):
            def call(*args):
                self.assertEqual((free(writer), free(marks)), (False, marks_free))
                seen.append(name)
                return real[name](*args)
            return call

        self.home, checkpoint = home, under("write_checkpoint")
        with mock.patch.object(append, "_git", git_call), mock.patch.object(engine, "write_checkpoint", checkpoint), \
                mock.patch("ssds.admission.genesis.write_checkpoint", under("write_checkpoint", marks_free=False)), \
                mock.patch.object(engine, "write_retirement", under("write_retirement")):
            prepared = prepare_genesis(self.spec(), home, self.trees)
            admit_genesis(home, "demo", sshsig(self.private, prepared.message))
            self.admission = self.writer()
            self.register_issue_key()
            self.admit_finding("one")
            with mock.patch.object(engine, "write_checkpoint", side_effect=OSError("crash")), \
                    self.assertRaises(AdmissionHalted):
                self.admit(self.finding_request("two"))
            seen.append("completed next")
            self.writer().held_head()
            self.rewind()
            self.loss()
            rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(), fields={
                "successor": {"ledger_id": "demo-2", "genesis_digest": "sha256:" + "2" * 64}})
            self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)), None)
        step = ["ref", "write_checkpoint"]
        self.assertEqual(seen, step * 3 + ["ref", "completed next", "write_checkpoint"] + step * 2
                         + ["write_retirement"])

    def test_a_recovery_holds_the_writers_lock_from_its_evidence_on(self) -> None:
        self.admit_finding("one")
        self.rewind()
        rec = record("LEDGER_LOSS", target=None, actor=self.human(), fields=self.admission.prepare_loss())
        signature = sshsig(self.private, self.admission.lifecycle_message(rec))
        lock, seen = self.home.root / "state" / "demo" / "writer.lock", []

        def under(name, real):
            def call(*args, **kw):
                seen.append((name, free(lock)))
                return real(*args, **kw)
            return call

        with mock.patch.object(engine, "Reading", under("evidence", engine.Reading)), \
                mock.patch.object(engine, "currentness", under("state", engine.currentness)), \
                mock.patch.object(engine, "append_entry", under("append", engine.append_entry)), \
                mock.patch.object(engine, "write_checkpoint", under("checkpoint", engine.write_checkpoint)):
            self.admission.admit_lifecycle(rec, signature, None)
        self.assertEqual({name for name, _ in seen}, {"evidence", "state", "append", "checkpoint"})
        self.assertEqual([name for name, was_free in seen if was_free], [])

    def test_a_wait_that_ends_after_the_append_says_the_entry_is_in_the_ledger(self) -> None:
        real, request = engine.write_checkpoint, self.finding_request("one")
        taken = qualification.exclusive(self.home.high_water("demo").lock)

        def then_lose_the_lock(*args):
            real(*args)
            taken.__enter__()

        with mock.patch.object(engine, "write_checkpoint", then_lose_the_lock), short_wait(), \
                self.assertRaisesRegex(AdmissionHalted, r"entry \d+ is appended to the ledger, but .*another process"):
            self.admit(request)
        taken.__exit__(None, None, None)
        again = self.writer().admit(request, self.baseline)
        self.assertEqual((again.appended, again.position, self.mark()), (False, self.head().position, self.head()))

    def test_a_genesis_whose_mark_is_not_kept_says_it_is_admitted(self) -> None:
        self.home = type(self.home)(self.root / "second-home")
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        real, taken = qualification.currentness, qualification.exclusive(self.home.high_water("demo").lock)

        def lose_the_lock(*args):  # which the command gives back after its checkpoint (H4R2)
            taken.__enter__()
            return real(*args)

        with mock.patch("ssds.admission.genesis.currentness", lose_the_lock), short_wait(), \
                self.assertRaisesRegex(GenesisRefused, "is admitted, but its high-water mark is not kept yet"):
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        taken.__exit__(None, None, None)
        self.assertIsNone(self.mark())
        self.assertEqual((self.read().state, self.mark()), ("QUALIFIED", self.head()))

    def test_a_genesis_that_cannot_take_a_lock_leaves_nothing_and_is_admitted_later(self) -> None:
        self.home = type(self.home)(self.root / "second-home")
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        signature = sshsig(self.private, prepared.message)
        for lock in (self.home.high_water("demo").lock, self.home.high_water("demo").lock.with_name("writer.lock")):
            with self.subTest(lock=lock.name), qualification.exclusive(lock), short_wait(), \
                    self.assertRaisesRegex(GenesisRefused, "another process holds"):
                admit_genesis(self.home, "demo", signature)
            self.assertFalse(self.home.ledger_repository("demo").exists())
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")  # the same proposal

    def test_a_writer_that_cannot_take_the_lock_appends_nothing(self) -> None:
        before = self.ref()
        with self.home.writer("demo"), short_wait(), self.assertRaisesRegex(AdmissionHalted, "writer's lock"):
            self.admit(self.finding_request("one"))
        with qualification.exclusive(self.home.high_water("demo").lock), short_wait(), \
                self.assertRaisesRegex(AdmissionHalted, "nothing is appended"):
            self.admit(self.finding_request("one"))
        self.assertEqual(self.ref(), before)
        self.assertTrue(self.admit(self.finding_request("one")).appended, "and the lock was given back")


class Processes(DemoLedger):
    """Real processes beside one another."""

    def test_concurrent_writers_all_land_and_the_mark_is_the_last(self) -> None:
        writers = [(self.writer(), self.finding_request(f"n{i}")) for i in range(4)]
        before = len(self.entries())

        def body(admission, request, pause):
            def run(say, wait):
                wait()
                real = engine.write_checkpoint
                with mock.patch.object(engine, "_CAS_ATTEMPTS", 50), mock.patch.object(
                        engine, "write_checkpoint", lambda *a: (time.sleep(pause), real(*a))):
                    say(str(admission.admit(request, self.baseline).position))
            return run

        children = [Child(self, body(a, r, 0.05 * (3 - i))) for i, (a, r) in enumerate(writers)]
        for child in children:
            child.go()
        said = [child.hear() for child in children]
        self.assertEqual([c.wait() for c in children], [0] * 4, said)
        self.assertEqual(sorted(map(int, said)), list(range(before, before + 4)))
        self.assertEqual((len(self.entries()), self.mark()), (before + 4, self.head()))
        self.assertEqual(self.read().state, "QUALIFIED")

    def test_a_reader_beside_a_writer_reports_only_heads_that_were_current(self) -> None:
        admission, requests = self.writer(), [self.finding_request(f"n{i}") for i in range(4)]
        access = self.access()

        def body(say, wait):
            for request in requests:
                admission.admit(request, self.baseline)
            say("done")

        child, heads = Child(self, body), []
        with mock.patch.object(Home, "check"):  # it may refuse beside a writer: a temporary file vanished (plan §3.2)
            while not select.select([child._said], [], [], 0)[0]:
                held = qualified(access)[-1]
                self.assertEqual(held.state, "QUALIFIED", "never a ROLLBACK read across an append")
                heads.append(held.head)
        self.assertEqual(child.hear(), "done")
        self.assertEqual(heads, sorted(heads))
        self.assertGreater(len(set(heads)), 1, "it did run beside the writer")
        self.assertEqual(self.mark(), self.head())

    def paused(self, admission=None) -> Child:
        """A writer that appended and stopped before its first checkpoint."""

        admission, request = admission or self.writer(), self.finding_request("paused")

        def body(say, wait):
            def stop(*args):
                say("appended")
                wait()
                real(*args)
            real = engine.write_checkpoint
            with mock.patch.object(engine, "write_checkpoint", stop):
                say(str(admission.admit(request, self.baseline).position))

        child = Child(self, body)
        self.assertEqual(child.hear(), "appended")
        return child

    def test_a_paused_writer_keeps_everyone_else_out_until_it_goes_on(self) -> None:
        self.admit_finding("one")
        child = self.paused()
        ref, held = self.ref(), self.checkpoints()
        with short_wait():
            for name, act in (("a second writer, and its completion", lambda: self.admit(self.finding_request("two"))),
                              ("a completion", self.writer().held_head), ("a recovery", self.loss)):
                with self.subTest(name), self.assertRaisesRegex(AdmissionHalted, "writer's lock"):
                    act()
        self.assertEqual((self.ref(), self.checkpoints()), (ref, held), "nobody wrote")
        child.go()
        self.assertEqual(child.hear(), str(self.head().position))
        self.assertEqual((child.wait(), self.mark()), (0, self.head()))

    def test_a_killed_writer_releases_the_lock_and_the_next_start_completes_its_entry(self) -> None:
        child = self.paused()
        position = self.head().position
        child.kill()
        self.assertNotIn(position, self.checkpoints())
        with short_wait():
            self.writer().held_head()
        self.assertIn(position, self.checkpoints())
        self.assertEqual(self.mark(), self.head())

    def test_a_ref_move_that_outlives_its_killed_writer_keeps_both_locks(self) -> None:
        """The Git process that moves the ref is delayed and its writer killed: until that process ends nobody else
        takes a lock, so the ref never moves inside another holder's turn."""

        started, go_on = self.root / "started", self.root / "go-on"
        slow = self.root / "slow-git"
        slow.write_text(f'#!/bin/sh\ntouch {started}\nn=0\nwhile [ ! -e {go_on} ] && [ $n -lt 1500 ]; do\n'
                        '  sleep 0.02; n=$((n+1))\ndone\nexec "$@"\n')
        slow.chmod(0o755)
        admission, request, real = self.writer(), self.finding_request("one"), subprocess.run

        def body(say, wait):
            def run(argv, *args, **kw):
                return real([str(slow), *argv] if "update-ref" in argv else argv, *args, **kw)
            with mock.patch.object(append.subprocess, "run", run):
                admission.admit(request, self.baseline)

        def until(done) -> None:
            deadline = time.monotonic() + 30
            while not done():
                self.assertLess(time.monotonic(), deadline)
                time.sleep(0.02)

        child, before, store = Child(self, body), self.ref(), self.home.high_water("demo")
        until(started.exists)
        child.kill()
        locks = (store.path.with_name("writer.lock"), store.lock)
        self.assertEqual([free(lock) for lock in locks], [False, False], "the writer is dead, its ref move is not")
        with short_wait(), self.assertRaisesRegex(AdmissionHalted, "writer's lock"):
            self.admit(self.finding_request("two"))
        self.assertEqual(self.ref(), before)
        go_on.touch()
        until(lambda: all(free(lock) for lock in locks))
        self.assertNotEqual(self.ref(), before, "the move landed before anyone could take a lock")
        self.assertNotIn(self.head().position, self.checkpoints())
        self.writer().held_head()
        self.assertEqual((self.read().state, self.mark()), ("QUALIFIED", self.head()))

    def test_no_entry_is_appended_between_a_readers_check_and_its_mark(self) -> None:
        store, access, admission = self.home.high_water("demo"), self.access(), self.writer()
        request = self.finding_request("one")
        store.path.unlink()

        def body(say, wait):
            real = qualification.publish_private

            def stop(*args):
                say("checked")
                wait()
                real(*args)
            with mock.patch.object(qualification, "publish_private", stop):
                say(str(qualified(access)[-1].head))

        child, before = Child(self, body), self.ref()
        self.assertEqual(child.hear(), "checked")
        with short_wait(), self.assertRaises(AdmissionHalted):
            admission.admit(request, self.baseline)
        self.assertEqual(self.ref(), before)
        old = self.head()
        child.go()
        self.assertEqual((child.hear(), child.wait(), self.mark()), (str(old.position), 0, old))
        admission.admit(request, self.baseline)
        self.assertEqual(self.mark(), self.head())


class Races(DemoLedger):
    """A second actor at an exact point, in one process."""

    def moved_back(self) -> tuple[str | None, str]:
        """Another writer's entry admitted, and the ref moved back by hand, between a decision and its append: the ref
        that was there, and what the halt says."""

        real, other, before, calls = Admission.commit, self.writer(), self.ref(), []

        def commit_later(admission, *args, **kw):
            if not calls and admission is self.admission:
                calls.append(1)
                other.admit(self.finding_request("theirs"), self.baseline)
                git(self.home.ledger_repository("demo"), "update-ref", ledger_ref("demo"), before)
            return real(admission, *args, **kw)

        request = self.finding_request("ours")
        with mock.patch.object(Admission, "commit", commit_later), self.assertRaises(AdmissionHalted) as halted:
            self.admit(request)
        return before, str(halted.exception)

    def test_a_ref_that_moved_and_was_moved_back_appends_nothing(self) -> None:
        before, why = self.moved_back()
        self.assertIn("nothing is appended", why)
        self.assertEqual(self.ref(), before)

    def test_the_compare_and_swap_alone_would_append_there(self) -> None:
        """R24-B3's control."""

        with mock.patch.object(Admission, "_still_held", return_value=(None, None)):
            before, why = self.moved_back()
        self.assertIn("is appended but", why)
        self.assertNotEqual(self.ref(), before)

    def test_a_writer_overtaken_before_its_append_decides_again(self) -> None:
        real, other, calls = Admission.commit, self.writer(), []

        def commit_later(admission, *args, **kw):
            if admission is self.admission and not calls:
                calls.append(1)
                other.admit(self.finding_request("theirs"), self.baseline)
            return real(admission, *args, **kw)

        with mock.patch.object(Admission, "commit", commit_later):
            decision = self.admit(self.finding_request("ours"))
        self.assertEqual((decision.position, self.mark()), (self.head().position, self.head()))

    def test_a_reader_between_an_append_and_its_checkpoints_keeps_the_older_head(self) -> None:
        store, access, got = self.home.high_water("demo"), self.access(), []
        old, real = self.head(), engine.write_checkpoint

        def between(*args):
            store.path.unlink()  # a reader whose home keeps no mark yet
            seen, chain = access.high_water(), access.chain()
            held = self.admission.qualification(chain, seen=seen)
            real(*args)
            got.append((held.head, held.provisional, access.settle(chain, seen, held), store.get()))

        with mock.patch.object(engine, "write_checkpoint", between):
            decision = self.admit(self.finding_request("one"))
        self.assertEqual(got, [(old.position, decision.position, True, old)])
        self.assertEqual(self.mark(), self.head(), "the entry's own writer raised it")

    def test_a_held_entry_of_another_branch_is_not_this_writers(self) -> None:
        repository, base = self.home.ledger_repository("demo"), self.entries()[-1]
        witness = FileWitness(self.home.witness_root)

        def elsewhere(admission, appended, chain, completing):
            git(repository, "update-ref", ledger_ref("demo"), base.commit)
            prev = base
            for i in range(1, 3):
                body = entry("demo", base.position + i, prev.digest, admission.key, kind="ABSORPTION",
                             obs=self.baseline, absorption={"fence": None})
                prev = append.append_entry(repository, body, admission.key, prev.commit)
                append.write_checkpoint(witness, prev.checkpoint)

        with mock.patch.object(Admission, "_distribute", elsewhere), \
                self.assertRaisesRegex(AdmissionHalted, "not yet held"):
            self.admit(self.finding_request("one"))
        self.assertEqual(self.read().head, base.position + 2, "a higher head is held")

    def rolled_back_after_the_first_reading(self, reading: str = "_settled", nth: int = 1):
        """The mark moves beyond the chain just after the ``nth`` such reading: what follows must read again."""

        real, calls = getattr(Admission, reading), []

        def settled(admission, *args):
            result = real(admission, *args)
            calls.append(1)
            if len(calls) == nth:
                plant_mark(self.home.high_water("demo"), len(self.entries()) + 3, OTHER)
            return result
        return mock.patch.object(Admission, reading, settled)

    def test_a_completion_judges_the_ledger_again_under_the_lock(self) -> None:
        with mock.patch.object(engine, "write_checkpoint", side_effect=OSError("crash")), \
                self.assertRaises(AdmissionHalted):
            self.admit(self.finding_request("one"))
        held = self.checkpoints()
        with self.rolled_back_after_the_first_reading(), self.assertRaisesRegex(AdmissionHalted, "ROLLBACK"):
            self.writer().held_head()
        self.assertEqual(self.checkpoints(), held)

    def test_a_publication_judges_the_ledger_again_under_the_lock(self) -> None:
        rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(), fields={
            "successor": {"ledger_id": "demo-2", "genesis_digest": "sha256:" + "2" * 64}})
        with mock.patch.object(engine, "write_retirement", side_effect=OSError("crash")), \
                self.assertRaises(AdmissionHalted):
            self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)), None)
        # the completion asks first whether the retirement is held, then the held head does, then the publication
        with self.rolled_back_after_the_first_reading("_ends_retired", 2), \
                self.assertRaisesRegex(AdmissionHalted, "ROLLBACK"):
            self.writer().held_head()
        self.assertIsNone(FileWitness(self.home.witness_root).statement("demo"))

    def test_nothing_is_appended_after_a_provisional_entry(self) -> None:
        with mock.patch.object(engine, "write_checkpoint", side_effect=OSError("crash")), \
                self.assertRaises(AdmissionHalted):
            self.admit(self.finding_request("one"))
        last, before = self.entries()[-1], self.ref()
        body = entry("demo", last.position + 1, last.digest, self.admission.key, kind="ABSORPTION", obs=self.baseline,
                     absorption={"fence": None})
        held = self.entries()[-2]
        for head in (last, held):
            with self.subTest(head=head.position), self.assertRaises((AdmissionHalted, append.AppendRefused)):
                self.admission.commit(body, head)
        self.assertEqual(self.ref(), before)

    def test_a_checkpoint_is_written_only_for_an_entry_of_the_ledger(self) -> None:
        self.admit_finding("one")
        gone, held = self.entries()[-1], self.checkpoints()
        self.rewind()
        with self.assertRaisesRegex(AdmissionHalted, "no longer in the ledger"):
            self.admission.distribute(gone)
        self.assertEqual(self.checkpoints(), held)


class LiveObservation(Publishing):
    """R93's second read of the live integration ref (§22.1: "immediately before appending it") comes after the last
    wait. Here the ref moves while the writer waits for the mark's lock; the ledger's own ref stands still."""

    def moved_while_waiting(self, to: str):
        """The integration ref moves to ``to`` as the first ref move is about to take the mark's lock. Every entry
        appended must record the live ref."""

        real, calls = qualification.HighWaterStore.moving, []

        def moving(store, writer):
            if not calls:
                calls.append(len(self.entries()))
                self.set_ref(to)
            return real(store, writer)

        return mock.patch.object(qualification.HighWaterStore, "moving", moving), calls

    def test_a_request_starts_again_and_records_the_new_head(self) -> None:
        pub = self.publisher()
        admission, new = self.composed(pub), self.child(self.baseline, "# Guide\n\nforeign\n")
        waiting, calls = self.moved_while_waiting(new)
        with waiting:
            decision = admission.admit(self.human_request())
        appended = self.bodies()[calls[0]:]
        self.assertEqual([(b["entry_kind"], b["obs"]) for b in appended], [("ABSORPTION", new), ("ADMISSION", new)])
        self.assertEqual(decision.position, self.entries()[-1].position)

    def test_an_absorption_starts_again(self) -> None:
        pub = self.publisher()
        admission, first = self.composed(pub), self.child(self.baseline, "# Guide\n\nfirst\n")
        second = self.child(first, "# Guide\n\nsecond\n")
        self.set_ref(first)
        waiting, calls = self.moved_while_waiting(second)
        with waiting:
            admission.admit(self.human_request())
        self.assertEqual([(b["entry_kind"], b["obs"]) for b in self.bodies()[calls[0]:]],
                         [("ABSORPTION", second), ("ADMISSION", second)])

    def test_a_fence_is_not_appended_once_the_effect_was_published(self) -> None:
        pub = self.publisher()
        admission = self.composed(pub)
        n, _, candidate = self.effect()
        with self.assertRaises(PublicationWaiting):
            admission.admit(self.human_request())
        self.now = WAIT
        waiting, _ = self.moved_while_waiting(candidate)
        with waiting:
            admission.admit(self.human_request())
        self.assertEqual([(b["entry_kind"], b["obs"]) for b in self.bodies()[n + 1:]], [("ADMISSION", candidate)])

    def test_a_signed_lifecycle_record_is_refused(self) -> None:
        pub = self.publisher()
        admission = self.composed(pub)
        rec = record("KEY_LIFECYCLE", target=None, actor=self.human(),
                     fields={"action": "REGISTER", "key": self.issuer_at("second").trust_root()})
        signature, before = sshsig(self.private, admission.lifecycle_message(rec)), len(self.entries())
        waiting, _ = self.moved_while_waiting(self.child(self.baseline, "# Guide\n\nforeign\n"))
        with waiting, self.assertRaisesRegex(AdmissionHalted, "R93"):
            admission.admit_lifecycle(rec, signature, self.baseline)
        self.assertEqual(len(self.entries()), before)

    def test_every_observing_append_passes_its_observation(self) -> None:
        """The seven calls of the one commit point, the refused adoption's, H1c's and H2c's included; the last two record none."""

        import ast
        import inspect

        calls = [node for node in ast.walk(ast.parse(inspect.getsource(engine))) if isinstance(node, ast.Call)
                 and ast.unparse(node.func) == "self.commit"]
        self.assertEqual(len(calls), 7)
        for call in calls:
            self.assertIn("observed", [k.arg for k in call.keywords], ast.unparse(call))


class RecoveryEvidence(TeamLedger):
    """R26-3: the mark moves between a recovery's evidence and its append."""

    def setUp(self) -> None:
        super().setUp()
        stray = self.append(self.genesis, 1, "1")
        self.checkpoint(stray, "w0")
        self.rewind_to_genesis()
        self.store, self.calls = self.home.high_water("team"), []

    def moved(self, times: int):
        """``append_entry`` whose first ``times`` calls find the mark moved by a reader."""

        real, marks = append.append_entry, [(0, self.genesis.digest), None]

        def call(*args, **kw):
            if len(self.calls) < times:
                target = marks[len(self.calls) % 2]
                plant_mark(self.store, *target) if target else self.store.path.unlink()
            self.calls.append(1)
            return real(*args, **kw)
        return mock.patch.object(engine, "append_entry", call)

    def resolve(self) -> int:
        admission = self.team()
        rec = record("FORK_RESOLUTION", target=None, actor=self.human(),
                     fields={"abandoned": admission.prepare_loss()["abandoned"]})
        return admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), None)

    def test_unchanged_evidence_is_computed_again_and_admitted(self) -> None:
        with self.moved(1), short_wait():
            self.assertEqual(self.resolve(), 1)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.store.get().position, 1)

    def test_a_mark_that_keeps_moving_halts(self) -> None:
        with self.moved(99), self.assertRaisesRegex(AdmissionHalted, "kept moving under this recovery"):
            self.resolve()
        self.assertEqual(ledger_head(self.repository, "team"), self.genesis.commit)

    def test_changed_evidence_needs_a_new_approval(self) -> None:
        self.checkpoint(self.append(self.genesis, 1, "2"), "w1", "w2")  # held by a quorum: a loss, whose report names
        self.rewind_to_genesis()                                       # the mark
        with self.moved(1), self.assertRaises(EntryInvalid):
            self.loss(self.team())
        self.assertEqual(ledger_head(self.repository, "team"), self.genesis.commit)


class Serve(DemoLedger):
    """``dispatcher serve`` keeps the head it reports (§23.4)."""

    def setUp(self) -> None:
        super().setUp()
        patch = mock.patch.dict(os.environ, {"SSDS_HOME": str(self.home.root)})
        patch.start()
        self.addCleanup(patch.stop)
        self.store = self.home.high_water("demo")

    def serve(self) -> dict:
        composition = Composition("demo", self.product)
        self.addCleanup(composition.close)
        return composition.observe()

    def test_it_keeps_its_head_from_no_mark_and_after_a_loss(self) -> None:
        self.store.path.unlink()
        self.assertEqual(self.serve()["head"], self.mark().position)
        self.assertEqual(self.mark(), self.head())
        self.admit_finding("one"), self.admit_finding("two")
        lost = self.mark()
        self.rewind(2)
        self.loss()
        plant_mark(self.store, lost.position, lost.entry_digest)
        self.assertEqual(self.serve()["qualification"], "QUALIFIED")
        self.assertEqual(self.mark(), self.head())

    def test_a_race_is_read_again(self) -> None:
        real, calls = HomeAccess.settle, []

        def settle(access, *args):
            if not calls:
                calls.append(1)
                self.admit_finding("one")
                self.store.path.unlink()
            return real(access, *args)

        with mock.patch.object(HomeAccess, "settle", settle):
            report = self.serve()
        self.assertEqual((report["head"], self.mark()), (self.head().position, self.head()))

    def test_a_ledger_that_keeps_moving_refuses(self) -> None:
        with mock.patch.object(HomeAccess, "settle", return_value=False), self.assertRaises(HomeRefused):
            self.serve()

    def test_a_home_it_cannot_write_presents_nothing_as_current(self) -> None:
        self.store.path.unlink()
        folder = self.store.path.parent
        folder.chmod(0o500)
        self.addCleanup(folder.chmod, 0o700)
        if os.access(folder, os.W_OK):
            self.skipTest("the permission bits do not bind this user")
        with self.assertRaisesRegex(StateRefused, "cannot be"):
            self.serve()
        folder.chmod(0o700)
        plant_mark(self.store, self.head().position, self.head().entry_digest)
        folder.chmod(0o500)
        self.assertEqual(self.serve()["qualification"], "QUALIFIED", "a mark already at the head needs no write")


class HostileHome(GenesisFixture):
    """HR7 (F-H-1): no user configuration reaches a Git process of the ledger. The control runs the same Git commands
    with only today's former environment, ``HOME`` kept, and each trap fires."""

    def setUp(self) -> None:
        super().setUp()
        self.fired = self.root / "fired"
        self.fired.mkdir()
        hostile, hooks, template = (self.root / n for n in ("hostile", "hooks", "template"))
        for folder in (hostile, hooks, template / "hooks"):
            folder.mkdir(parents=True)
        for path, name, body in ((hooks / "reference-transaction", "hook", "exit 0"),
                                 (template / "hooks" / "reference-transaction", "template", "exit 0"),
                                 (self.root / "pack", "pack", 'exec "$@"')):
            path.write_text(f"#!/bin/sh\ntouch {self.fired}/{name}\n{body}\n")
            path.chmod(0o755)
        self.config = hostile / ".gitconfig"
        self.hooks, self.template, self.hostile = hooks, template, hostile

    def configure(self, *lines: str) -> None:
        self.config.write_text("[uploadpack]\n\tpackObjectsHook = %s\n[init]\n\ttemplateDir = %s\n%s"
                               % (self.root / "pack", self.template, "".join(lines)))

    def traps(self) -> set[str]:
        return {p.name for p in self.fired.iterdir()}

    def test_the_control_fires_every_trap(self) -> None:
        env = {"PATH": os.environ["PATH"], "HOME": str(self.hostile), "GIT_CONFIG_NOSYSTEM": "1", "LC_ALL": "C"}

        def run(*args: str) -> None:
            subprocess.run(["git", *args], check=True, capture_output=True, env=env)

        ledger = str(self.root / "control.git")
        self.configure()
        run("init", "--quiet", "--bare", ledger)
        run("-C", ledger, "fetch", "--quiet", "--no-tags", "--", str(self.product), self.baseline)
        run("-C", ledger, "update-ref", "refs/x", self.baseline)
        self.assertEqual(self.traps(), {"pack", "template"})
        self.configure(f"[core]\n\thooksPath = {self.hooks}\n")
        run("-C", ledger, "update-ref", "refs/y", self.baseline)
        self.assertEqual(self.traps(), {"pack", "template", "hook"})

    def test_no_ledger_command_fires_one(self) -> None:
        self.configure(f"[core]\n\thooksPath = {self.hooks}\n")
        with mock.patch.dict(os.environ, {"HOME": str(self.hostile), "XDG_CONFIG_HOME": str(self.hostile)}):
            prepared = prepare_genesis(self.spec(), self.home, self.trees)
            admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
            self.assertFalse((admitted.repository / "hooks").exists(), "no template")
            (self.product / "guide.md").write_text("moved\n")
            moved = commit(self.product, "moved")
            admission = Admission(self.home, "demo", self.trees, product=self.product)
            entries = list(admission.chain().entries)
            admission.absorb(entries, moved)  # an import from the product, an append and its checkpoint
            self.assertEqual(qualified(HomeAccess(Home(self.home.root), "demo"))[-1].head, 1)
        self.assertEqual(self.traps(), set())

    def test_a_hook_in_the_ledger_repository_itself_does_not_run(self) -> None:
        repository = append.create_ledger_repository(self.root / "own.git")
        (repository / "hooks").mkdir()
        shutil.copy(self.hooks / "reference-transaction", repository / "hooks")
        append.import_commits(repository, self.product, [self.baseline])
        append._git(repository, ["update-ref", "refs/x", self.baseline])
        self.assertEqual(self.traps(), set())

    def test_every_ledger_process_has_the_one_environment(self) -> None:
        real_run, real_popen, seen = subprocess.run, subprocess.Popen, []

        def spy(real):
            def call(argv, *args, **kw):
                if argv[0] == "git" and "env" in kw:
                    seen.append((argv, kw["env"]))
                return real(argv, *args, **kw)
            return call

        with mock.patch.object(append.subprocess, "run", spy(real_run)), \
                mock.patch("ssds.ledger.read.subprocess.Popen", spy(real_popen)):
            repository = append.create_ledger_repository(self.root / "seen.git")
            append.import_estimate(repository, self.product, [self.baseline])
            append.import_commits(repository, self.product, [self.baseline])
            ledger_head(repository, "demo")
            objects = _Objects(repository)
            self.addCleanup(objects.close)
            objects.read(self.baseline, "commit")
        commands = {name for argv, _ in seen for name in argv if name in (
            "init", "rev-list", "cat-file", "rev-parse", "fetch")}
        self.assertEqual(commands, {"init", "rev-list", "cat-file", "rev-parse", "fetch"})
        for argv, env in seen:
            self.assertNotIn("HOME", env)
            self.assertEqual((env["GIT_CONFIG_GLOBAL"], env["GIT_NO_REPLACE_OBJECTS"]), (os.devnull, "1"))
            self.assertIn("core.hooksPath=" + os.devnull, argv)
            self.assertIn("protocol.allow=never", argv)
            self.assertEqual("protocol.file.allow=always" in argv, "fetch" in argv, "only the import has a transport")
            if "fetch" in argv:
                self.assertEqual([o for o in append._DURABLE if o not in argv], [], "the import's writes are durable")

    def test_no_ledger_command_but_the_import_can_use_a_transport(self) -> None:
        repository = append.create_ledger_repository(self.root / "closed.git")
        for command in (["ls-remote", str(self.product)], ["fetch", "--quiet", str(self.product), self.baseline]):
            refused = append._git(repository, command, check=False)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn(b"not allowed", refused.stderr)
        append.import_commits(repository, self.product, [self.baseline])


if __name__ == "__main__":
    unittest.main()
