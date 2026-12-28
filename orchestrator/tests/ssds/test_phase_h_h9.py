"""Phase H parts H9a and H9f (plan §4; readings H9R4 and H9R5): what is said, and what is on disk, when the Git that moves
the ledger ref is killed or the ledger cannot be read after it; a disk gate that measures the home each time; and what a
failed import of product commits means. Every claim is tested at the real owner, on fixture ledgers. The Git processes are
real: a wrapper on ``PATH`` kills the one that moves this ledger's ref, and a read that fails, or shows another commit, is
answered below ``ssds.ledger.read``; another wrapper leaves an import no room, or kills it. H9b exercises real
Git append writes, private files, workspaces, and journal writes, and counts ledger and witness reads. Its H9R10
sweeps discover each durable call in a healthy run and cut it on identical fixtures before starting and retrying.
H9d replays the same signed genesis after each interrupted write."""

from __future__ import annotations

import contextlib
import errno
import functools
import io
import itertools
import json
import os
import re
import resource
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission import engine
from ssds.admission.engine import AdmissionHalted, EntryInvalid, Source
from ssds.admission.genesis import GenesisRefused
from ssds.admission.publish import Publisher
from ssds.content.tree import blob_identity
from ssds.dispatcher.home import DispatcherHome
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.runner import MaterializeRefused, Workspaces
from ssds.ledger import append, read, resources
from ssds.ledger.append import AppendRefused, move_ref
from ssds.ledger.qualification import FileWitness, HighWaterMark, HomeRefused, ResourceExhausted, home_size
from ssds.ledger.read import ledger_head, ledger_ref, read_chain, with_id

from ._fixtures import commit, git, record, sshsig, tree as fixture_tree
from . import test_gate_lift_l7c as l7c, test_gate_lift_l7d as l7d, test_gate_lift_l8l_admission as l8l
from . import test_phase_f_step9f_ii_iii as runs, test_phase_g_step13b as step13b
from . import test_phase_h_h4a1 as h4a1, test_phase_h_h7a as h7a
from .test_phase_h_h1b import Ledger
from .test_phase_h_h1c import LOSS, RESOLUTION

REAL_GIT = shutil.which("git")
#: The wrapper: the ledger's own ``update-ref`` leaves ``moved`` for :class:`Reads`, and the cut is made there.
WRAPPER = """#!/bin/bash
d={folder}
if [[ " $* " == *" -C {repository} update-ref {ref} "* ]] && {{ [ ! -e "$d/swaps" ] || [ -e "$d/every" ]; }}; then
  : > "$d/moved"; echo >> "$d/swaps"
  case {cut} in
    K1) kill -9 $$;;
    K2) ulimit -f 0;;
    K3) {git} "$@"; kill -9 $$;;
  esac
fi
exec {git} "$@"
"""
NO_START = BlockingIOError(errno.EAGAIN, "Resource temporarily unavailable", "git")
KILLED = "git ended with status {} and no message"


class Reads:
    """``subprocess`` for ``ssds.ledger.read``. After each move of the ref, its next readings get ``answers``: 128 is Git's
    exit status, an exception is raised in place of a start, a commit is what the ref then names, None the real answer.
    With ``objects``, the first ``cat-file`` after a move cannot be started either."""

    def __init__(self, folder: Path, repository: Path, name: str, answers: tuple | itertools.repeat, objects: bool) -> None:
        self.moved, self.repository, self.ref = folder / "moved", str(repository), f"{ledger_ref(name)}^{{commit}}"
        self.answers, self.objects = answers, objects
        self.left, self.unstarted = iter(()), False

    def __getattr__(self, name: str) -> Any:
        return getattr(subprocess, name)

    def after(self, argv: list[str]) -> bool:
        if self.repository not in argv:
            return False
        if self.moved.exists():
            self.moved.unlink()
            self.left, self.unstarted = iter(self.answers), self.objects
        return True

    def run(self, argv, **kw):
        if self.after(argv) and "rev-parse" in argv and self.ref in argv:
            answer = next(self.left, None)
            if isinstance(answer, OSError):
                raise answer
            if answer is not None:
                return subprocess.CompletedProcess(argv, *((128, b"", b"fatal: injected") if answer == 128 else
                                                           (0, f"{answer}\n".encode(), b"")))
        return subprocess.run(argv, **kw)

    def Popen(self, argv, **kw):  # noqa: N802 - subprocess's name
        if self.after(argv) and "cat-file" in argv and self.unstarted:
            self.unstarted = False
            raise NO_START
        return subprocess.Popen(argv, **kw)


@dataclass
class Operation:
    """One operation on one ledger. ``call`` returns what refused it, or None, and what it answered; ``begun`` is what the
    operation starts from, and ``position`` the entry it appends or restores."""

    led: Ledger
    call: Callable[[], tuple[str | None, Any]]
    halts: bool = False  # a start halts until the operation is done
    restores: bool = False
    queue: Callable[[], int] = lambda: 0
    refused_again: bool = True  # sent again once it is done, it is refused

    def __post_init__(self) -> None:
        self.begun, self.position = self.led.ref, len(self.led.chain().entries)


class Cuts(h7a.Keys):
    def operation(self, name: str) -> Operation:
        return getattr(self, name)()

    def refusing(self, call: Callable[[], Any]) -> Callable[[], tuple[str | None, Any]]:
        def called():
            try:
                return None, call()
            except (AdmissionHalted, AppendRefused, EntryInvalid) as why:
                return str(why), None
        return called

    def request_(self, led: Ledger | None = None) -> Operation:
        led = led or self.ledger("TEAM")
        led.read()
        request, sent = self.request("h9"), []

        def call():
            sent.append(led.admission())
            sent[-1].submit(request)
            (decision,) = sent[-1].process(self.baseline)
            return decision
        return Operation(led, self.refusing(call), queue=lambda: len(sent[-1].queue), refused_again=False)

    def serve(self) -> Operation:
        led = self.ledger("LOCAL_TRUST")
        led.read()
        (self.product / f"{led.name}.py").write_text("n = 1\n")
        commit(self.product, "observed")
        argv = ["serve", "--ledger", led.name, "--repository", str(self.product),
                "--observed-ref", git(self.product, "branch", "--show-current")]

        def call():
            with mock.patch.dict(os.environ, {"SSDS_HOME": str(self.home.root)}):
                result = CliRunner().invoke(cli.admission_app, argv)
            self.assertIsInstance(result.exception, (type(None), SystemExit), f"a traceback: {result.exception!r}")
            said = json.loads(result.output)
            self.assertEqual(result.exit_code, 1 if "refused" in said else 0)
            return said.get("refused"), said
        return Operation(led, call, refused_again=False)

    def lifecycle(self) -> Operation:
        led = self.ledger("TEAM")
        led.read()
        rec, admission = led.register(), led.admission()
        signature = sshsig(self.private, admission.lifecycle_message(rec))
        return Operation(led, self.refusing(lambda: led.admission().admit_lifecycle(rec, signature, self.baseline)))

    def restore(self) -> Operation:
        led = self.ledger("TEAM")
        self.grow(led)
        led.read()
        source = self.clone(led)
        led.rewind()
        return Operation(led, self.refusing(lambda: led.admission().restore(Source(source))["state"]), True, True)

    def loss(self) -> Operation:
        led = self.ledger("TEAM")
        self.grow(led)
        led.read()
        led.rewind()
        prepared = self.prepared(led, LOSS)
        return Operation(led, self.refusing(lambda: self.admitted(led, prepared)), True)

    def side(self) -> Operation:
        led = self.ledger("TEAM")
        _, _, source = self.forked(led, [])
        prepared = self.prepared(led, RESOLUTION, source)
        return Operation(led, self.refusing(lambda: self.admitted(led, prepared)), True)

    # -- one row of a table --------------------------------------------------------------------------------------------

    @contextlib.contextmanager
    def cut(self, o: Operation, cut: str, answers: tuple | itertools.repeat = (), *, every: bool = False,
            objects: bool = False):
        """The next move of the ledger ref (``every``: each one) is cut as ``cut`` says; ``none`` lets it end well."""

        folder = self.root / f"wrapper-{o.led.name}"
        folder.mkdir()
        (folder / "git").write_text(WRAPPER.format(folder=folder, repository=o.led.repository, cut=cut, git=REAL_GIT,
                                                   ref=ledger_ref(o.led.name)))
        (folder / "git").chmod(0o755)
        if every:
            (folder / "every").touch()
        reads = Reads(folder, o.led.repository, o.led.name, answers, objects)
        with mock.patch.dict(os.environ, {"PATH": f"{folder}:{os.environ['PATH']}"}), \
                mock.patch.object(read, "subprocess", reads):
            yield lambda: (folder / "swaps").read_text().count("\n")
        self.assertTrue((folder / "swaps").exists(), "the cut was reached")

    def lock(self, o: Operation) -> Path:
        return o.led.repository / f"{ledger_ref(o.led.name)}.lock"

    def before(self, o: Operation) -> None:
        self.held = self.evidence(o.led)[2]

    def old(self, o: Operation) -> None:
        """The ref where the operation found it, and no witness holds anything new."""

        self.assertEqual((o.led.ref, len(o.led.chain().entries)), (o.begun, o.position))
        self.assertEqual(self.evidence(o.led)[2], self.held)

    def moved(self, o: Operation) -> None:
        """The ref at the operation's one entry, and no witness holds anything new."""

        self.assertEqual(len(o.led.chain().entries), o.position + 1)
        self.assertEqual(self.evidence(o.led)[2], self.held)
        self.assertEqual(o.led.holders(o.position), self.all(o.led) if o.restores else [])

    def done(self, o: Operation) -> None:
        """One entry, held by every witness; a restore wrote nothing to any."""

        self.assertEqual((len(o.led.chain().entries), o.led.holders(o.position)), (o.position + 1, self.all(o.led)))
        if o.restores:
            self.assertEqual(self.evidence(o.led)[2], self.held)
        held = o.led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", o.position, None))

    def start(self, o: Operation, halts: bool = False) -> read.Chain | None:
        if halts:
            with self.assertRaises(AdmissionHalted):
                o.led.admission().held_head()
            return None
        return o.led.admission().held_head()

    def says(self, said: str | None, *parts: str) -> None:
        self.assertIsNotNone(said)
        for part in parts:
            self.assertIn(part, said)

    def then_done_once(self, o: Operation, locked: bool = False) -> None:
        """The ref did not move. A fresh start changes nothing; the operation sent again is done, once, but not before a
        leftover lock is removed, which SSDS never does itself."""

        self.old(o)
        self.assertEqual(self.lock(o).exists(), locked)
        self.start(o, o.halts)
        self.old(o)
        if locked:
            refusal, _ = o.call()
            self.says(refusal, "nothing is", str(o.led.repository), f"{ledger_ref(o.led.name)}.lock")
            self.assertTrue(self.lock(o).exists(), "the lock is not SSDS's to remove")
            self.old(o)
            self.lock(o).unlink()
        refusal, _ = o.call()
        self.assertIsNone(refusal)
        self.done(o)
        self.assertFalse(self.lock(o).exists())

    def then_nothing_more(self, o: Operation) -> None:
        """The operation is done. Neither a fresh start nor the operation sent again changes anything."""

        self.done(o)
        self.assertFalse(self.lock(o).exists())
        self.start(o)
        self.done(o)
        refusal, answer = o.call()
        if o.refused_again:
            self.assertIsNotNone(refusal)
        elif isinstance(answer, dict):
            self.assertEqual((refusal, answer["absorbed"]), (None, False))
        else:
            self.assertEqual((refusal, answer.decision, answer.position, answer.appended),
                             (None, "ACCEPT", o.position, False), "the recorded decision")
        self.done(o)

    def then_completed(self, o: Operation) -> None:
        """The entry is there and not held: a fresh start completes it."""

        self.moved(o)
        self.assertFalse(self.lock(o).exists())
        self.start(o)
        self.then_nothing_more(o)


# -- the move of the ref is cut ------------------------------------------------------------------------------------------


def single(name: str) -> type:
    """The rows of an operation that does not retry (H9R5: ``serve``, a lifecycle record, a restore, two recoveries)."""

    class Single(Cuts):
        def cut_here(self, cut: str, *parts: str, answers: tuple | itertools.repeat = ()) -> Operation:
            o = self.operation(name)
            self.before(o)
            with self.cut(o, cut, answers) as swaps:
                refusal, _ = o.call()
            self.assertEqual(swaps(), 1, "it does not retry")
            if parts:
                self.says(refusal, *parts)
                self.assertNotIn("nothing is" if "known" in parts[0] else "known", refusal)
            else:
                self.assertIsNone(refusal)
            return o

        def nothing(self, status: int) -> str:
            return f"nothing is {'restored' if name == 'restore' else 'appended'}: {KILLED.format(status)}"

        def test_killed_before_git_ran(self) -> None:
            self.then_done_once(self.cut_here("K1", self.nothing(-9)))

        def test_killed_at_the_lock_file(self) -> None:
            self.then_done_once(self.cut_here("K2", self.nothing(-25)), locked=True)

        def test_killed_after_the_move(self) -> None:
            self.then_nothing_more(self.cut_here("K3"))

        def test_and_the_ref_cannot_be_read(self) -> None:
            """Once, and until the command ends; Git ends with 128, and cannot be started."""

            for cut, answers in (("K1", (128,)), ("K1", itertools.repeat(128)), ("K1", itertools.repeat(NO_START)),
                                 ("K2", (128,)), ("K3", (128,)), ("K3", (NO_START,)), ("K3", itertools.repeat(128)),
                                 ("K3", itertools.repeat(NO_START))):
                with self.subTest(cut=cut, answers=answers):
                    o = self.cut_here(cut, "it is not known whether ledger", "its ref cannot be read", answers=answers)
                    if cut == "K3":
                        self.then_completed(o)
                    else:
                        self.then_done_once(o, locked=cut == "K2")

    Single.__name__ = Single.__qualname__ = f"Cut{name.capitalize()}"
    return Single


CutServe, CutLifecycle, CutRestore, CutLoss, CutSide = map(single, ("serve", "lifecycle", "restore", "loss", "side"))


class CutRequest(Cuts):
    """``Admission.submit`` and ``process``: a lost swap is tried again, and one that is not known to be lost, too."""

    def cut_here(self, cut: str, answers: tuple | itertools.repeat = (), *parts: str, swaps: int = 1, **kw) -> Operation:
        """With ``parts`` it halts and stays queued; else it is accepted."""

        o = self.request_()
        self.before(o)
        with self.cut(o, cut, answers, **kw) as made:
            refusal, decision = o.call()
        self.assertEqual((made(), o.queue()), (swaps, 1 if parts else 0))
        if parts:
            self.says(refusal, *parts)
        else:
            self.assertEqual((refusal, decision.decision, decision.position), (None, "ACCEPT", o.position))
        return o

    def test_killed_before_git_ran(self) -> None:
        self.then_done_once(self.cut_here("K1", (), f"nothing is appended: {KILLED.format(-9)}"))

    def test_killed_at_the_lock_file(self) -> None:
        self.then_done_once(self.cut_here("K2", (), f"nothing is appended: {KILLED.format(-25)}"), locked=True)

    def test_killed_after_the_move(self) -> None:
        self.then_nothing_more(self.cut_here("K3"))

    def test_the_ref_cannot_be_read_once(self) -> None:
        self.then_nothing_more(self.cut_here("K1", (128,)))
        for answer in (128, NO_START):
            with self.subTest(answer=answer):
                self.then_nothing_more(self.cut_here("K3", (answer,)))

    def test_the_retry_meets_the_lock(self) -> None:
        o = self.cut_here("K2", (128,), "nothing is appended", ".lock")
        self.then_done_once(o, locked=True)

    def test_git_cannot_start_when_the_retry_keeps_the_mark(self) -> None:
        """The retry reads the ledger three times, the last time after it gave the entry to the witnesses, and then asks
        for the ref under the mark's lock."""

        o = self.cut_here("K3", (NO_START, None, None, None, NO_START), "the qualified head cannot be kept")
        self.assertEqual((len(o.led.chain().entries), o.led.holders(o.position)), (o.position + 1, self.all(o.led)))
        refusal, decision = o.call()
        self.assertEqual((refusal, decision.decision, decision.position, decision.appended),
                         (None, "ACCEPT", o.position, False))
        self.then_nothing_more(o)

    def test_three_attempts(self) -> None:
        self.then_done_once(self.cut_here("K1", (128,), "no decision after 3 attempts: it is not known whether",
                                          swaps=3, every=True))

    def test_the_ledger_cannot_be_read_again(self) -> None:
        for cut in ("K1", "K3"):
            for answer, said in ((128, "the ledger is UNQUALIFIED at None"), (NO_START, "the ledger cannot be read")):
                with self.subTest(cut=cut, answer=answer):
                    o = self.cut_here(cut, itertools.repeat(answer), said)
                    self.then_completed(o) if cut == "K3" else self.then_done_once(o)


class CutGenesis(Cuts):
    def test_a_genesis_has_no_old_head(self) -> None:
        """Git answers for a ref that it cannot read as for none, and that is what is said, moved or not."""

        neither = f"{KILLED.format(-9)}; ledger .* has no ref, or it cannot be read"
        for cut, answers, error, said in (("K1", (), AppendRefused, neither), ("K3", (), None, None),
                                          ("K1", (128,), AppendRefused, neither),
                                          ("K1", (NO_START,), AppendRefused, "it is not known whether"),
                                          ("K3", (128,), AppendRefused, neither),
                                          ("K3", (NO_START,), AppendRefused, "it is not known whether")):
            with self.subTest(cut=cut, answers=answers):
                led = self.ledger()
                o, tip = Operation(led, lambda: (None, None)), led.ref
                git(led.repository, "update-ref", "-d", ledger_ref(led.name))
                refused = self.assertRaisesRegex(error, said) if error else contextlib.nullcontext()
                with self.cut(o, cut, answers), refused:
                    move_ref(led.repository, led.name, tip, None)
                self.assertEqual(read.ledger_head(led.repository, led.name), tip if cut == "K3" else None)


class HomeGone(h7a.Keys):
    def test_a_home_that_cannot_be_made_keeps_the_request(self) -> None:
        """The home is away or cannot be reached while the writer's lock is asked for, or the lock is a link: a refusal,
        nothing written, and the request waits."""

        led = self.of("LOCAL_TRUST")
        request, before = self.request("later"), self.state(led)
        admission, away, real = led.admission(), self.root / "away", type(led.home).writer
        admission.submit(request)

        def gone(home: Any, ledger_id: str) -> Any:
            home.root.rename(away)
            home.root.write_text("in its place")
            return real(home, ledger_id)

        with mock.patch.object(type(led.home), "writer", gone), \
                self.assertRaisesRegex(AdmissionHalted, "the SSDS home .* cannot be made"):
            admission.process(self.baseline)
        led.home.root.unlink()
        away.rename(led.home.root)
        self.assertEqual((admission.queue, self.state(led)), ([request], before))

        def closed(home: Any, ledger_id: str) -> Any:
            home.root.parent.chmod(0)
            return real(home, ledger_id)

        try:
            with mock.patch.object(type(led.home), "writer", closed), \
                    self.assertRaisesRegex(AdmissionHalted, "no writer's lock: .*Permission denied"):
                admission.process(self.baseline)
        finally:
            led.home.root.parent.chmod(0o700)
        self.assertEqual((admission.queue, self.state(led)), ([request], before))
        lock = led.home.root / "state" / led.name / "writer.lock"  # nothing has written here yet
        lock.symlink_to(self.root / "elsewhere")
        with self.assertRaises(AdmissionHalted):
            admission.process(self.baseline)
        lock.unlink()
        self.assertEqual((admission.queue, self.state(led)), ([request], before))
        self.assertEqual([d.decision for d in admission.process(self.baseline)], ["ACCEPT"])


class CutIntegration(l7d.Integrating):
    def test_killed_after_the_move(self) -> None:
        """One entry, one publication; sent again, the recorded decision."""

        self.review()
        admission, request, n = self.composed(), self.integrating(), len(self.entries())
        published, real = [], Publisher.compare_and_swap

        def counted(this, position, old, new):
            published.append((position, new))
            return real(this, position, old, new)

        led = mock.Mock(repository=self.ledger)
        led.name = "demo"
        led.chain = lambda: read_chain(self.ledger, "demo")
        with l7d.NO_GATE, mock.patch.object(Publisher, "compare_and_swap", counted):
            with Cuts.cut(self, Operation(led, lambda: None), "K3") as swaps:
                decision = admission.admit(request)
            self.assertEqual((decision.decision, decision.position, swaps()), ("ACCEPT", n, 1))
            self.assertEqual((len(self.entries()), published, self.ref()), (n + 1, [(n, self.cand)], self.cand))
            again = self.composed(set_ref=False).admit(request)
        self.assertEqual((again.decision, again.position, again.appended), ("ACCEPT", n, False))
        self.assertEqual((len(self.entries()), len(published)), (n + 1, 1))


# -- the chain read after the move ---------------------------------------------------------------------------------------


class ReadAfterTheMove(Cuts):
    """``update-ref`` ends well, and the next read of the ledger, once, does not give what it left."""

    def other(self, o: Operation) -> str:
        """Another entry's commit at the operation's position: nobody holds it, and the ledger never kept it."""

        found = o.led.append()
        o.led.rewind()
        return found.commit

    def rows(self, o: Operation):
        yield "no ref", dict(answers=(128,))
        yield "a chain that ends before", dict(answers=(o.begun,))
        yield "a rejected object", dict(answers=(self.baseline,))
        yield "no rev-parse", dict(answers=(NO_START,))
        yield "no cat-file", dict(objects=True)

    def test_an_append(self) -> None:
        for name in ("request_", "serve"):
            forms = [form for form, _ in self.rows(self.operation(name))] + ["another commit"]
            for form in forms:
                with self.subTest(operation=name, form=form):
                    o = self.operation(name)
                    how = {**dict(self.rows(o)), "another commit": dict(answers=(self.other(o),))}[form]
                    self.before(o)
                    with self.cut(o, "none", **how):
                        refusal, _ = o.call()
                    self.says(refusal, f"entry {o.position} is appended to the ledger, but ")
                    if name == "request_":
                        self.assertEqual(o.queue(), 1)
                    self.then_completed(o)

    def test_a_restore(self) -> None:
        """It writes to no witness: where the reading can repeat itself, it does, and the restore succeeds."""

        for form in [form for form, _ in self.rows(self.restore())]:
            with self.subTest(form=form):
                o = self.restore()
                how = dict(self.rows(o))[form]
                self.before(o)
                with self.cut(o, "none", **how):
                    refusal, state = o.call()
                if form in ("no ref", "a chain that ends before"):
                    self.assertEqual((refusal, state), (None, "QUALIFIED"))
                else:
                    self.says(refusal, f"the ledger is restored to {o.led.ref}, but ")
                self.then_completed(o)

    def test_no_witness_can_be_written(self) -> None:
        """The control: the chain is good."""

        for name in ("request_", "serve"):
            with self.subTest(operation=name):
                o = self.operation(name)
                self.before(o)
                folders = [o.led.at(w).directory(o.led.name) for w in self.all(o.led)]
                for folder in folders:
                    folder.chmod(0o500)
                try:
                    with self.cut(o, "none"):
                        refusal, _ = o.call()
                finally:
                    for folder in folders:
                        folder.chmod(0o700)
                self.says(refusal, f"entry {o.position} is appended but not yet held by a witness quorum")
                self.then_completed(o)


# -- every gate measures the home (H9R4) ---------------------------------------------------------------------------------


def another_command_writes(root: Path, leaving: int) -> None:
    """Another process ends a write that leaves ``leaving`` bytes under the cap in force."""

    size = resources.settings(root).disk_cap - home_size(root) - leaving
    subprocess.run([sys.executable, "-c", "import sys; open(sys.argv[1], 'wb').truncate(int(sys.argv[2]))",
                    str(root / "another-command.bin"), str(size)], check=True)


def after(owner: Any, name: str, act: Callable[[], None]):
    """``act`` runs right after each call of ``owner``'s ``name``."""

    real = getattr(owner, name)

    @functools.wraps(real)
    def call(*args, **kwargs):
        result = real(*args, **kwargs)
        act()
        return result
    return mock.patch.object(owner, name, call)


class GateFixture:
    def setUp(self) -> None:
        super().setUp()
        resources.reset()
        self.addCleanup(resources.reset)


class Gate(GateFixture, h7a.Keys):
    def test_another_command_wrote_between_two_private_files(self) -> None:
        led = self.ledger()
        led.read()
        home, root, before = DispatcherHome(self.home.root), self.home.root, led.ref
        with step13b.limits(cap=home_size(root) + (1 << 20)):
            self.assertTrue(home.create_private(("state", led.name, "first"), b"x" * 1000))
            another_command_writes(root, 500)
            with self.assertRaisesRegex(ResourceExhausted, "cap"):
                home.create_private(("state", led.name, "second"), b"x" * 1000)
        self.assertFalse((root / "state" / led.name / "second").exists())
        self.assertEqual(led.ref, before)

    def test_another_command_wrote_after_an_import(self) -> None:
        """After the import's own check, and before the gate of the append it is for."""

        led = self.ledger()
        led.read()
        (self.product / "n.py").write_text("n = 1\n")
        observed, before = commit(self.product, "observed"), self.evidence(led)
        admission = led.admission(product=self.product)
        with step13b.limits(cap=home_size(self.home.root) + (1 << 20)), \
                after(engine, "import_commits", lambda: another_command_writes(self.home.root, 1000)), \
                self.assertRaisesRegex(ResourceExhausted, "appending entry 1 .*cap"):
            admission.absorb(list(led.chain().entries), observed)
        self.assertEqual(self.evidence(led), before)
        git(led.repository, "cat-file", "-e", observed)  # it was imported

    def test_the_floor(self) -> None:
        home, root, floor = DispatcherHome(self.home.root), self.home.root, 1 << 30
        data, parts = b"x" * 1000, ("state", "demo", "private")
        with step13b.limits(floor=floor, free=floor + 999), self.assertRaisesRegex(ResourceExhausted, "floor"):
            home.create_private(parts, data)
        self.assertFalse(root.joinpath(*parts).exists())
        with step13b.limits(floor=floor, free=floor + 1000):
            self.assertTrue(home.create_private(parts, data))

    def test_a_home_over_its_cap(self) -> None:
        led, other = self.ledger(), self.ledger()
        led.read(), other.read()
        before = self.evidence(led), self.evidence(other)
        with step13b.limits(cap=home_size(self.home.root) - 1):
            for one in (led, other):
                with self.assertRaisesRegex(ResourceExhausted, "cap"):
                    one.ordinary()
                self.assertEqual(one.state(), "QUALIFIED")
        self.assertEqual((self.evidence(led), self.evidence(other)), before)
        with step13b.limits(cap=home_size(self.home.root) + (1 << 20)):
            self.assertEqual(led.ordinary(), 1)


class GateAfterARun(GateFixture, runs.Fixture):
    def test_another_command_wrote_after_the_runs_cleanup(self) -> None:
        """After the run's workspace is removed, and before the gate of the append of its record."""

        ex = self.executor(runs.GOOD)
        item = next(r for r in ex.runs(self.derive()) if r.obligation.kind == "REALIZE")
        n = len(self.entries())
        with step13b.limits(cap=home_size(self.home.root) + (1 << 20)), \
                after(ex, "_complete", lambda: another_command_writes(self.home.root, 1000)), \
                self.assertRaisesRegex(ResourceExhausted, f"appending entry {n} .*cap"):
            ex.run(self.derive(), item)
        self.assertEqual(len(self.entries()), n)
        self.assertEqual(len(ex.journal.undecided()), 1, "the request waits for room")


# -- a failed import of product commits (H9R5) ---------------------------------------------------------------------------

#: The import's estimate in the product, its fetch into the ledger, and the walk of the product that tells what its failure means, are cut here.
IMPORT = """#!/bin/bash
case " $* " in
  *" -C {ledger} "*" fetch "*) cut={fetch};;
  *" -C {product} rev-list --objects --ignore-missing "*) cut={estimate};;
  *" -C {product} rev-list --quiet --objects "*) cut={walk};;
esac
[ -n "$cut" ] && echo "$cut" >> {folder}/cuts
case "$cut" in
  full) trap '' XFSZ; ulimit -f 0;;
  limit) ulimit -f 0;;
  killed) kill -9 $$;;
esac
exec {git} "$@"
"""


class FailedImport:
    """Requests that name a product commit the ledger lacks. ``through`` makes such a commit on a commit between, which has a
    file of its own; ``naming`` is a request that is valid if it names that one; ``refusal`` is what refused a request."""

    @contextlib.contextmanager
    def cut(self, fetch: str = "''", walk: str = "''", estimate: str = "''"):
        """An import with no room (``full``: Git sees the failed write; ``limit``: it is ended by the signal) or ``killed``,
        and the walk of the product ``killed`` or, with ``no start``, never started; or the estimate ``killed``."""

        folder = self.root / "import-cuts"
        folder.mkdir(exist_ok=True)
        (folder / "git").write_text(IMPORT.format(ledger=self.ledger, product=self.product, folder=folder, git=REAL_GIT,
                                                  fetch=fetch, estimate=estimate, walk="''" if walk == "no start" else walk))
        (folder / "git").chmod(0o755)
        (folder / "cuts").write_text("")
        made, real = [], subprocess.run

        def run(argv, *args, **kwargs):
            if walk == "no start" and str(self.product) in argv and "--quiet" in argv and "rev-list" in argv:
                made.append(walk)
                raise NO_START
            return real(argv, *args, **kwargs)

        with mock.patch.dict(os.environ, {"PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"}), \
                mock.patch.object(append.subprocess, "run", run):
            yield
        self.assertEqual({*(folder / "cuts").read_text().split("\n"), *made} - {""}, {fetch, walk, estimate} - {"''"},
                         "control: each cut was made")

    def halted(self, admission: Any, *parts: str) -> None:
        """Admission halts and says so; no entry is appended, and the queue is as it was."""

        queue, before = list(admission.queue), [e.commit for e in self.entries()]
        with self.assertRaises(AdmissionHalted) as why:
            self.process(admission)
        for part in ("could not be fetched from the product repository: ", *parts):
            self.assertIn(part, str(why.exception))
        self.assertEqual(admission.queue, queue)
        self.assertEqual([e.commit for e in self.entries()], before)

    def decided(self, admission: Any) -> list[Any]:
        """Every queued request gets its decision, in one entry each, and the ledger holds all that its entries name."""

        before, queued = len(self.entries()), len(admission.queue)
        decisions = self.process(admission)
        self.assertEqual((admission.queue, len(self.entries())), ([], before + queued))
        tip = git(self.ledger, "rev-parse", ledger_ref("demo"))
        git(self.ledger, "rev-list", "--quiet", "--objects", tip)
        for e in self.entries():
            section = e.entry["admission"] or {}
            named = [e.entry["obs"], section.get("base_commit"), section.get("admitted_commit")]
            named += [r["target"][key] for r in e.entry["records"] if r["kind"] == "INTAKE_OFFER" for key in ("base", "commit")]
            for one in filter(None, named):
                git(self.ledger, "merge-base", "--is-ancestor", one, tip)
        return decisions

    def queued(self, *requests: dict) -> Any:
        admission = self.importing()
        for request in requests:
            admission.submit(request)
        return admission

    def accepted(self, admission: Any) -> None:
        for decision in self.decided(admission):
            self.assertEqual((decision.decision, decision.reasons, decision.refused), ("ACCEPT", (), ()))

    def refused(self, request: dict) -> None:
        (decision,) = self.decided(self.queued(request))
        self.assertEqual((decision.decision, self.refusal(decision, request)), ("REJECT", ("REF_BASE",)))

    def file(self, name: str) -> Path:
        oid = git(self.product, "rev-parse", name)
        return self.product / ".git" / "objects" / oid[:2] / oid[2:]

    def test_no_room(self) -> None:
        admission = self.queued(self.naming(self.through("between")[1]))
        for fetch, said in (("full", "File too large"), ("limit", ""), ("killed", KILLED.format(-9))):
            with self.subTest(fetch=fetch), self.cut(fetch):
                self.halted(admission, said)
        with self.cut(estimate="killed"):
            self.halted(admission, KILLED.format(-9))
        self.accepted(admission)

    def test_the_walk_gives_no_answer(self) -> None:
        admission = self.queued(self.naming(self.through("between")[1]))
        for walk in ("killed", "no start"):
            with self.subTest(walk=walk), self.cut("full", walk):
                self.halted(admission)
        self.accepted(admission)

    def test_a_commit_the_product_lacks(self) -> None:
        self.refused(self.naming("f" * 40))

    def test_a_broken_history(self) -> None:
        """The commit named is there; the commit under it, its tree or its file is not. No request stops Admission so."""

        made = {lost: self.through(lost) for lost in ("commit", "tree", "blob")}
        requests = {lost: self.naming(named) for lost, (_, named) in made.items()}
        for lost, (between, named) in made.items():
            with self.subTest(lost=lost):
                self.file({"commit": between, "tree": f"{between}^{{tree}}", "blob": f"{between}:{lost}.md"}[lost]).unlink()
                git(self.product, "cat-file", "-e", f"{named}^{{commit}}")
                self.refused(requests[lost])

    def test_an_unreadable_object(self) -> None:
        """The limit, as it is: an unreadable file halts, and an unreadable tree has a valid request refused for good."""

        (between, named), (other, second) = self.through("blob"), self.through("tree")
        admission, falsely = self.queued(self.naming(named)), self.naming(second)
        blob, tree = self.file(f"{between}:blob.md"), self.file(f"{other}^{{tree}}")
        blob.chmod(0)
        self.halted(admission)
        blob.chmod(0o444)
        self.accepted(admission)
        tree.chmod(0)
        self.refused(falsely)
        tree.chmod(0o444)
        self.refused_for_good(falsely)

    def refused_for_good(self, request: dict) -> None:
        before = len(self.entries())
        (decision,) = self.process(self.queued(request))
        self.assertEqual((decision.decision, decision.appended, len(self.entries())), ("REJECT", False, before))


class ImportForABase(FailedImport, l7c.Publishing):
    """A request on an equivalent publication of a pending effect's commit (R100)."""

    def setUp(self) -> None:
        super().setUp()
        self.n, self.base, self.cand = self.effect()

    def importing(self) -> Any:
        return engine.Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)

    def process(self, admission: Any) -> list[Any]:
        return admission.process(self.cand)

    def through(self, name: str) -> tuple[str, str]:
        between = self.child(self.base, f"{name}\n", f"{name}.md")
        return between, self.same_tree(self.cand, between, f"an equivalent request base through {name}")

    def naming(self, commit_id: str) -> dict:
        return self.human_request(commit_id, self.n)

    def refusal(self, decision: Any, request: dict) -> tuple[str, ...]:
        return decision.reasons

    def test_an_old_position_first_in_the_queue(self) -> None:
        self.accepted(self.queued(self.human_request()))  # the head moves on, and the publication at n has settled
        self.assertEqual(self.classes()[self.n], l7c.PUBLISHED)
        old, healthy = self.naming(self.through("between")[1]), self.human_request()
        admission = self.queued(old, healthy)
        for _ in range(2):
            with self.cut("full"):
                self.halted(admission, "File too large")
            self.assertEqual(admission.queue, [old, healthy])
        self.accepted(admission)

    def test_an_observed_commit(self) -> None:
        observed, before = self.child(self.cand, "observed\n"), len(self.entries())
        for fetch, one, said in (("full", observed, "File too large"), ("killed", observed, KILLED.format(-9)),
                                 ("''", "f" * 40, "f" * 40)):
            with self.subTest(fetch=fetch, observed=one), self.cut(fetch), self.assertRaises(AdmissionHalted) as why:
                self.importing().absorb(self.entries(), one)
            head, _, text = str(why.exception).partition(" could not be imported from the product repository: ")
            self.assertEqual(head, one)
            self.assertIn(said, text)
            self.assertNotIn("is not a commit", str(why.exception))
        self.assertEqual(len(self.entries()), before)
        self.importing().absorb(self.entries(), observed)
        self.assertEqual((len(self.entries()), self.entries()[-1].entry["obs"]), (before + 1, observed))


class ImportForAnOffer(FailedImport, l8l.SignedOffer):
    """A human's signed offer of a product commit (the fixture route)."""

    def importing(self) -> Any:
        return self.composed()

    def process(self, admission: Any) -> list[Any]:
        return admission.process()

    def through(self, name: str) -> tuple[str, str]:
        between = self.candidate_on(self.head(), {f"{name}.md": f"{name}\n"})
        return between, self.candidate_on(between, {"offered.md": f"offered through {name}\n"})

    def naming(self, commit_id: str) -> dict:
        offer = record("INTAKE_OFFER", target={"commit": commit_id, "base": self.head()}, actor=self.human())
        return self.human_request([with_id({**offer, "provenance": {"locator": "fixture:isolated-human-offer"}})])

    def refusal(self, decision: Any, request: dict) -> tuple[str, ...]:
        return dict(decision.refused)[request["records"][0]["id"]]


for _name in set(dir(l8l.SignedOffer)) - set(dir(FailedImport)):
    if _name.startswith("test"):
        setattr(ImportForAnOffer, _name, None)  # run only this part's cases, not L8l's again


# -- Exhaustion at durable calls (H9b) ---------------------------------------------------------------------------

@contextlib.contextmanager
def file_limit(size: int):
    """Give a single write only as many bytes as its file may still hold."""

    limits = resource.getrlimit(resource.RLIMIT_FSIZE)
    signal_handler = signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    try:
        resource.setrlimit(resource.RLIMIT_FSIZE, (size, limits[1]))
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, limits)
        signal.signal(signal.SIGXFSZ, signal_handler)


class FullDisk:
    """Discover writes in a successful run, then fail the selected calls below the real writers.

    A Git site is one writing command (a fetch can write several files itself). Python sites are filesystem calls
    under the fixture roots. Reads, existing-file opens and cleanup are allowed.
    """

    git_reads = {"cat-file", "for-each-ref", "rev-list", "rev-parse", "verify-pack"}
    git_writes = {"init", "fetch", "hash-object", "mktree", "commit-tree", "update-ref"}
    syscalls = ("open", "mkdir", "link", "replace", "rename", "fsync", "write", "ftruncate", "symlink")

    def __init__(self, roots: tuple[Path, ...], wrapper: Path, cut: int | None = None, *,
                 persistent: bool = False, killed: bool = False) -> None:
        self.roots, self.wrapper, self.cut = roots, wrapper, cut
        self.persistent, self.killed = persistent, killed
        self.sites: list[tuple[str, str]] = []
        self.faults: list[tuple[str, str]] = []
        self.git_results: list[subprocess.CompletedProcess] = []

    def owns(self, path: Path) -> bool:
        return any(path.is_relative_to(root) for root in self.roots)

    @staticmethod
    def path(value, directory=None) -> Path:
        if isinstance(value, int):
            return Path(os.readlink(f"/proc/self/fd/{value}"))
        value = Path(os.fsdecode(value))
        return FullDisk.path(directory) / value if directory is not None else value.absolute()

    def fails(self, kind: str, name: str) -> bool:
        number = len(self.sites)
        site = kind, name
        self.sites.append(site)
        if number == self.cut or self.persistent and self.cut is not None and number > self.cut:
            self.faults.append(site)
            return True
        return False

    def syscall(self, kind, real):
        def call(value, *args, **kwargs):
            if kind == "open" and not args[0] & os.O_CREAT:
                return real(value, *args, **kwargs)
            target = args[0] if kind == "symlink" else value
            path = self.path(target, kwargs.get("dir_fd", kwargs.get("src_dir_fd")))
            if self.owns(path) and (kind not in ("mkdir", "open") or not path.exists()):
                name = re.sub(r"(?<=^ssds-source-).*|[a-f0-9]{16,}", "<id>", path.name)
                if self.fails(kind, name):
                    if kind == "write":
                        with file_limit(os.fstat(value).st_size):
                            return real(value, *args, **kwargs)
                    raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC), str(path))
            return real(value, *args, **kwargs)
        return call

    def binary_open(self, real):
        """Count buffered Python opens and writes such as the source view's alternates file."""

        @contextlib.contextmanager
        def limited_file(handle):
            with handle, file_limit(0):
                yield handle

        def opened(path, mode="r", *args, **kwargs):
            if mode == "wb" and not isinstance(path, int) and self.owns(self.path(path)):
                target = self.path(path)
                if not target.exists() and self.fails("open", target.name):
                    raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC), str(target))
                if self.fails("write", target.name):
                    return limited_file(real(path, mode, buffering=0))
            return real(path, mode, *args, **kwargs)
        return opened

    def git(self, real):
        def run(argv, *args, **kwargs):
            if isinstance(argv, (list, tuple)) and argv and argv[0] == "git" and "-C" in argv:
                directory = argv.index("-C") + 1
                repo = Path(argv[directory])
                command_at = directory + 1
                while command_at < len(argv) and argv[command_at] == "-c":
                    command_at += 2
                if command_at >= len(argv):
                    return real(argv, *args, **kwargs)
                command = argv[command_at]
                if not self.owns(repo) or command in self.git_reads:
                    return real(argv, *args, **kwargs)
                if command not in self.git_writes:
                    raise AssertionError(f"classify the new Git call {command!r} in the write sweep")
                if command == "hash-object" and self.already_stored(real, repo, argv[:command_at], kwargs):
                    return real(argv, *args, **kwargs)
                if self.fails("git", command):
                    # bash installs the limit, then execs the real Git. In the killed form Git itself gets SIGXFSZ.
                    env = dict(kwargs.get("env", os.environ))
                    env["PATH"] = f"{self.wrapper}:{env['PATH']}"
                    env["SSDS_TEST_GIT_DISK_MODE"] = "kill" if self.killed else "error"
                    result = real(argv, *args, **{**kwargs, "env": env})
                    self.git_results.append(result)
                    return result
            return real(argv, *args, **kwargs)
        return run

    @staticmethod
    def already_stored(run, repo, git_prefix, options) -> bool:
        """Git writes no bytes when reusing a blob. Skip the Git probe for an absent object in a loose fixture."""

        oid = blob_identity(options["input"])
        objects = repo / "objects"
        if (objects.is_dir() and not (objects / oid[:2] / oid[2:]).exists()
                and not (objects / "info" / "alternates").exists() and not any((objects / "pack").glob("*.idx"))):
            return False
        present = run([*git_prefix, "cat-file", "-e", oid], env=options.get("env"), capture_output=True)
        return present.returncode == 0

    @contextlib.contextmanager
    def installed(self):
        with contextlib.ExitStack() as patches:
            for name in self.syscalls:
                patches.enter_context(mock.patch.object(os, name, self.syscall(name, getattr(os, name))))
            patches.enter_context(mock.patch.object(io, "open", self.binary_open(io.open)))
            patches.enter_context(mock.patch.object(subprocess, "run", self.git(subprocess.run)))
            yield


class DiskFixture:
    def setUp(self) -> None:
        super().setUp()
        self.wrapper = self.root.parent / f"{self.root.name}-full-git"
        self.wrapper.mkdir()
        self.addCleanup(shutil.rmtree, self.wrapper)
        git_wrapper = self.wrapper / "git"
        git_wrapper.write_text(f"""#!/bin/bash
if [ "$SSDS_TEST_GIT_DISK_MODE" = error ]; then trap '' XFSZ; fi
export PATH=${{PATH#*:}}
unset SSDS_TEST_GIT_DISK_MODE
ulimit -f 0
exec {REAL_GIT} "$@"
""")
        git_wrapper.chmod(0o700)

    def snapshot(self, *paths: Path):
        """Save the fixture trees the operation can write, including the witnesses and Git objects."""

        snapshot = self.root.with_name(self.root.name + "-before")
        snapshot.mkdir()
        self.addCleanup(shutil.rmtree, snapshot)
        saved = [(path, snapshot / str(index)) for index, path in enumerate(paths or (self.root,))]
        for path, copy in saved:
            shutil.copytree(path, copy)

        def reset():
            for path, copy in saved:
                shutil.rmtree(path)
                shutil.copytree(copy, path)
        return reset

    def signed_recovery(self, led, kind, **kw):
        prepared = self.prepared(led, kind, **kw)
        signature = sshsig(self.private, prepared.message)

        def call():
            return led.admission().admit_lifecycle(
                prepared.record, signature, None, source=prepared.source,
                objects={} if prepared.scope is None else {"scope": prepared.scope})
        return self.refusing(call)

    def prune_source_entry(self, led, commit):
        """Keep the entry in the source only, so the operation actually needs to import it."""
        git(led.repository, "prune", "--expire=now")
        found = subprocess.run([REAL_GIT, "-C", str(led.repository), "cat-file", "-e", commit], capture_output=True)
        self.assertNotEqual(found.returncode, 0)


class ExhaustedGit(DiskFixture, Cuts):
    def test_git_is_killed_at_each_append_write(self):
        operation = self.request_(self.ledger("LOCAL_TRUST"))
        self.before(operation)
        roots = (self.home.root,)
        reset = self.snapshot()
        discovery = FullDisk(roots, self.wrapper)
        with discovery.installed():
            said, _ = operation.call()
        self.assertIsNone(said)
        git_writes = [number for number, (kind, _) in enumerate(discovery.sites) if kind == "git"]
        self.assertTrue(git_writes)
        for number in git_writes:
            site = discovery.sites[number]
            with self.subTest(step=number, site=site):
                reset()
                cut = FullDisk(roots, self.wrapper, number, killed=True)
                with cut.installed():
                    said, _ = operation.call()
                self.assertEqual(cut.faults, [site])
                self.assertEqual([result.returncode for result in cut.git_results], [-signal.SIGXFSZ])
                self.says(said, "nothing is appended", KILLED.format(-signal.SIGXFSZ))
                self.assertEqual(operation.queue(), 1)
                if site[1] != "update-ref":
                    self.assertEqual(len(list((operation.led.repository / "objects").rglob("tmp_obj_*"))), 1)
                self.then_done_once(operation, locked=site == ("git", "update-ref"))


class ExhaustionSweep(DiskFixture, Cuts):
    """H9R1/F26: read the ref, witnesses and mark before a new start can change them."""

    def sweep(self, operation, *, retirement=False, another_set=None, defer_partial=False, views=False):
        led = operation.led
        before = self.evidence(led)
        # The fixture writes a loose ref. Read it directly, then verify the chain at that exact commit.
        ref_file = led.repository / ledger_ref(led.name)
        self.assertEqual(ref_file.read_text().strip(), before[0])
        store = self.home.high_water(led.name)
        old_set = set(self.all(led))
        quorum = led.model["q_a"]
        roots = (self.root,) if views else (self.home.root, *led.folders.values())
        reset = self.snapshot(*roots)
        discovery = FullDisk(roots, self.wrapper)
        with mock.patch.object(tempfile, "tempdir", str(self.root)), discovery.installed():
            said, _ = operation.call()
        self.assertIsNone(said)
        clean = led.chain().entries
        clean_prefix = [e.digest for e in clean[:-1]]
        clean_body = {k: v for k, v in clean[-1].entry.items() if k != "incarnation_id"}
        git_sites = sum(kind == "git" for kind, _ in discovery.sites)
        self.assertGreater(git_sites, 0)
        self.assertGreater(len(discovery.sites), git_sites, "the sweep also reaches Python writes")

        deferred = 0
        for number, site in enumerate(discovery.sites):
            modes = ("once", "persistent", "killed") if site[0] == "git" else ("once", "persistent")
            for mode in modes:
                with self.subTest(site=number, call=site, exhaustion=mode):
                    reset()
                    cut = FullDisk(roots, self.wrapper, number, persistent=mode == "persistent",
                                   killed=mode == "killed")
                    with mock.patch.object(tempfile, "tempdir", str(self.root)), cut.installed():
                        said, _ = operation.call()
                    self.assertTrue(cut.faults, "the discovered write was reached again")
                    self.assertEqual(cut.faults[0], site)
                    if site[0] == "git":
                        self.assertNotEqual(cut.git_results[0].returncode, 0)

                    ref = ref_file.read_text().strip()
                    stored = ref != before[0]
                    lock = self.lock(operation)
                    if lock.exists():
                        self.assertEqual((mode, site, stored), ("killed", ("git", "update-ref"), False))
                        lock.unlink()  # A killed Git's ref lock is removed by the operator, never by SSDS.
                    if stored:
                        mark = store.get()
                        chain = read_chain(led.repository, led.name, ref)
                        self.assertEqual(len(chain.entries), len(clean))
                        appended = chain.entries[-1]
                        new_mark = HighWaterMark(appended.position, appended.digest)
                        self.assertIn(mark, (before[1], new_mark), "the mark is old or names the stored entry")
                        self.assertEqual({k: v for k, v in appended.entry.items() if k != "incarnation_id"}, clean_body)
                        holders = {w.id for w, folder in led.folders.items()
                                   if any(c.entry_digest == appended.digest for c in FileWitness(folder).read(led.name)
                                          or ())}
                        h = len(holders & old_set)
                        new_h = len(holders & another_set) if another_set is not None else None
                        statements = len(led.statements()) if retirement else 0
                        if defer_partial and 0 < h < quorum:
                            # H9R10 defers ordinary partial quorum in TEAM and HARDENED to H9g (Q-H4-1).
                            deferred += 1
                            continue
                        if said is None:
                            self.assertGreaterEqual(h, quorum, "an append alone does not admit the entry")
                            if new_h is not None:
                                self.assertGreaterEqual(new_h, quorum)
                            self.assertEqual(mark, new_mark)
                            if retirement:
                                self.assertGreaterEqual(statements, quorum)
                        else:
                            self.assertNotIn("nothing is", said)
                    else:
                        self.assertEqual(self.evidence(led), before,
                                         "a refused move changes neither the mark nor witnesses")
                        self.assertIsNotNone(said, "successful exit with no entry stored")
                        self.assertNotIn("is appended to", said)
                        self.assertLessEqual(said.count("nothing is restored"), 1)

                    if stored and retirement:
                        with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
                            led.admission().held_head()
                        self.assertGreaterEqual(len(led.statements()), quorum)
                        started_at = ref_file.read_text().strip()
                    else:
                        started = self.start(operation, not stored and operation.halts)
                        started_at = ref_file.read_text().strip() if started is None else started.entries[-1].commit
                    self.assertEqual(started_at, ref, "a fresh start completes a stored entry without a ref move")
                    if stored:
                        self.assertEqual(store.get(), new_mark)

                    retried, answer = operation.call()
                    if stored and operation.refused_again:
                        self.assertIsNotNone(retried)
                    else:
                        self.assertIsNone(retried)
                        if stored and isinstance(answer, dict):
                            self.assertEqual((answer["absorbed"], answer["position"]), (False, appended.position))
                        elif stored:
                            self.assertEqual((answer.decision, answer.position, answer.appended),
                                             ("ACCEPT", appended.position, False))
                    chain = read_chain(led.repository, led.name, ref_file.read_text().strip())
                    mark = store.get()
                    held = led.admission().qualification(chain, seen=mark)
                    entries = chain.entries
                    self.assertEqual(len(entries), len(clean), "the same command leaves at most one effect")
                    self.assertEqual([e.digest for e in entries[:-1]], clean_prefix)
                    self.assertEqual({k: v for k, v in entries[-1].entry.items() if k != "incarnation_id"}, clean_body)
                    if stored:
                        self.assertEqual(entries[-1].digest, appended.digest, "restart preserves the stored entry")
                    self.assertEqual(mark, HighWaterMark(entries[-1].position, entries[-1].digest))
                    if retirement:
                        self.assertGreaterEqual(len(led.statements()), quorum)
                        self.assertEqual(held.state, "RETIRED")
                    else:
                        self.assertEqual((held.state, held.head, held.provisional),
                                         ("QUALIFIED", entries[-1].position, None))

        if defer_partial:
            self.assertGreater(deferred, 0, "H9g's 0 < h < q_a is reached by the ordinary TEAM sweep")


class ExhaustedLocalRequest(ExhaustionSweep):
    def test_each_write(self):
        self.sweep(self.request_(self.ledger("LOCAL_TRUST")))


class ExhaustedTeamRequest(ExhaustionSweep):
    def test_each_write(self):
        self.sweep(self.request_(), defer_partial=True)


class ExhaustedAbsorption(ExhaustionSweep):
    def test_each_write(self):
        self.sweep(self.serve())


class ExhaustedLifecycle(ExhaustionSweep):
    def test_each_write(self):
        self.sweep(self.lifecycle(), defer_partial=True)


class ExhaustedRetirement(ExhaustionSweep):
    def test_each_write(self):
        led = self.ledger("TEAM")
        led.read()
        record = led.retirement()
        signature = sshsig(self.private, led.admission().lifecycle_message(record))
        call = self.refusing(lambda: led.admission().admit_lifecycle(record, signature, None))
        self.sweep(Operation(led, call), retirement=True)


class ExhaustedLoss(ExhaustionSweep):
    def test_each_write(self):
        self.sweep(self.loss())


class ExhaustedResolution(ExhaustionSweep):
    def test_each_write(self):
        led = self.ledger("TEAM")
        _, chosen, source = self.forked(led, [])
        call = self.signed_recovery(led, RESOLUTION, source=source)
        self.prune_source_entry(led, chosen.commit)
        self.sweep(Operation(led, call, halts=True), views=True)


class ExhaustedRedesignation(ExhaustionSweep):
    def test_each_write(self):
        led = self.ledger("TEAM")
        led.read()
        model = led.witnesses("TEAM", "b")
        call = self.signed_recovery(led, "WITNESS_SET_REDESIGNATION", witnesses=model)
        self.sweep(Operation(led, call), another_set={w["id"] for w in model["witnesses"]})


class ExhaustedLedgerRestore(ExhaustionSweep):
    def test_each_write(self):
        led = self.ledger("TEAM")
        target = self.grow(led)
        led.read()
        source = self.clone(led)
        led.rewind()
        self.prune_source_entry(led, target.commit)
        call = self.refusing(lambda: led.admission().restore(Source(source))["state"])
        self.sweep(Operation(led, call, halts=True, restores=True), views=True)


class ExhaustedFiles(DiskFixture, Cuts):
    def test_a_private_file(self):
        home = DispatcherHome(self.home.root)
        parts = ("keys", "dispatcher", "test-private")
        data = b"fixture private material"
        target = home.path(parts)
        reset = self.snapshot()
        discovery = FullDisk((home.root,), self.wrapper)
        with discovery.installed():
            self.assertTrue(home.create_private(parts, data))
        self.assertEqual(target.read_bytes(), data)
        print(f"create_private: {len(discovery.sites)} writes", file=sys.stderr)
        for number, site in enumerate(discovery.sites):
            for persistent in (False, True):
                with self.subTest(site=site, step=number, persistent=persistent):
                    reset()
                    cut = FullDisk((home.root,), self.wrapper, number, persistent=persistent)
                    with cut.installed(), self.assertRaises(OSError):
                        home.create_private(parts, data)
                    self.assertEqual(cut.faults[0], site)
                    # The failed sync of the directory occurs after the link. In every earlier cut the name is absent.
                    linked = site == ("fsync", target.parent.name)
                    self.assertEqual(home.read_private(parts), data if linked else None)
                    self.assertFalse(list(target.parent.glob(".*.tmp")))
                    self.assertEqual(home.create_private(parts, data), not linked)
                    self.assertEqual(home.read_private(parts), data)

    def test_a_workspace(self):
        home = DispatcherHome(self.home.root)
        workspaces = Workspaces(home)
        contents = fixture_tree({"src/demo.py": b"fixture data\n"})
        reset = self.snapshot()
        discovery = FullDisk((home.root,), self.wrapper)
        with discovery.installed():
            workspace = workspaces.materialize("demo", contents)
        workspaces.verify(workspace, contents)
        print(f"workspace: {len(discovery.sites)} writes", file=sys.stderr)
        for number, site in enumerate(discovery.sites):
            for persistent in (False, True):
                with self.subTest(site=site, step=number, persistent=persistent):
                    reset()
                    cut = FullDisk((home.root,), self.wrapper, number, persistent=persistent)
                    with cut.installed(), self.assertRaises((OSError, MaterializeRefused)):
                        workspaces.materialize("demo", contents)
                    self.assertEqual(cut.faults[0], site)
                    self.assertFalse(list((workspace.root.parent.parent).glob("*")))
                    workspaces.verify(workspaces.materialize("demo", contents), contents)

    def test_a_journal_line(self):
        journal = Journal(self.home, "demo")
        journal.finished("older")
        original = journal.path.read_bytes()
        room = 80
        with file_limit(len(original) + room), self.assertRaises(OSError) as caught:
            journal.finished("cut" * 64)
        self.assertEqual(caught.exception.errno, errno.EFBIG)
        torn = journal.path.read_bytes()
        self.assertEqual(len(torn), len(original) + room)
        self.assertEqual(torn[:len(original)], original)
        self.assertFalse(torn.endswith(b"\n"))
        self.assertEqual(journal.entries(), [{"kind": "FINISHED", "task_id": "older"}])
        journal.finished("next")
        self.assertTrue(journal.path.read_bytes().endswith(b"\n"))
        self.assertEqual(journal.entries(), [{"kind": "FINISHED", "task_id": "older"},
                                            {"kind": "FINISHED", "task_id": "next"}])


    def test_journal_durable_calls(self):
        journal = Journal(self.home, "demo")
        reset = self.snapshot()
        discovery = FullDisk((self.home.root,), self.wrapper)
        with discovery.installed():
            journal.finished("first")
        self.assertEqual(journal.entries(), [{"kind": "FINISHED", "task_id": "first"}])
        print(f"new journal line: {len(discovery.sites)} writes", file=sys.stderr)
        for number, site in enumerate(discovery.sites):
            for persistent in (False, True):
                with self.subTest(site=site, step=number, persistent=persistent):
                    reset()
                    cut = FullDisk((self.home.root,), self.wrapper, number, persistent=persistent)
                    with cut.installed(), self.assertRaises((OSError, HomeRefused)):
                        journal.finished("first")
                    self.assertEqual(cut.faults[0], site)
                    visible = [{"kind": "FINISHED", "task_id": "first"}] if site[0] == "fsync" else []
                    self.assertEqual(journal.entries(), visible)
                    journal.finished("second")
                    self.assertEqual(journal.entries(), [*visible, {"kind": "FINISHED", "task_id": "second"}])


@contextlib.contextmanager
def fail_mark_directory_sync(path: Path):
    """Fail the directory sync after a real rename of this high-water mark."""

    replace, fsync = os.replace, os.fsync
    renamed = False

    def replacing(source, target, **kwargs):
        nonlocal renamed
        result = replace(source, target, **kwargs)
        if FullDisk.path(target, kwargs.get("dst_dir_fd")) == path:
            renamed = True
        return result

    def syncing(fd):
        nonlocal renamed
        if renamed and FullDisk.path(fd) == path.parent:
            renamed = False
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        return fsync(fd)

    with mock.patch.object(os, "replace", replacing), mock.patch.object(os, "fsync", syncing):
        yield


class ExhaustedMark(Cuts):
    def test_a_failed_directory_sync_replays_from_each_stored_mark(self):
        for visible in ("absent", "old", "admitted"):
            with self.subTest(visible=visible):
                led = self.ledger("LOCAL_TRUST")
                led.read()
                operation = self.request_(led)
                store = self.home.high_water(led.name)
                previous = store.path.read_bytes()
                old_mark = store.get()
                with fail_mark_directory_sync(store.path):
                    said, decision = operation.call()
                self.says(said, f"entry {operation.position} is appended", "the qualified head cannot be kept",
                          os.strerror(errno.ENOSPC))
                self.assertIsNone(decision)
                entry = led.chain().entries[-1]
                admitted = HighWaterMark(entry.position, entry.digest)
                self.assertEqual(led.holders(entry.position), self.all(led))
                self.assertIn(store.get(), (None, old_mark, admitted))
                # Model what survived the failed sync, without changing the ledger or its witnesses.
                if visible == "absent":
                    store.path.unlink(missing_ok=True)
                elif visible == "old":
                    store.path.write_bytes(previous)
                else:
                    self.assertEqual(store.get(), admitted)
                self.assertEqual(store.get(), {"absent": None, "old": old_mark, "admitted": admitted}[visible])
                self.start(operation)
                said, decision = operation.call()
                self.assertIsNone(said)
                self.assertEqual((decision.decision, decision.position, decision.appended),
                                 ("ACCEPT", entry.position, False))
                self.assertEqual(decision.admitted, tuple(r["id"] for r in entry.entry["records"]))
                self.assertEqual(store.get(), admitted)
                self.assertEqual(led.ref, entry.commit)
                self.done(operation)


class ExhaustedObservedRef(DiskFixture, Cuts):
    @contextlib.contextmanager
    def fail_log_write(self, led):
        path = self.home.root / "state" / led.name / "observed-ref.jsonl"
        write = os.write

        def writing(fd, data):
            if FullDisk.path(fd) == path:
                with file_limit(os.fstat(fd).st_size):
                    return write(fd, data)
            return write(fd, data)

        with mock.patch.object(os, "write", writing):
            yield
        self.assertEqual(path.read_bytes(), b"")

    def command(self, led, *argv):
        with mock.patch.dict(os.environ, {"SSDS_HOME": str(self.home.root)}):
            result = CliRunner().invoke(cli.app, [*argv, "--ledger", led.name, "--repository", str(self.product),
                                                 "--observed-ref", git(self.product, "branch", "--show-current")])
        self.assertIsInstance(result.exception, (type(None), SystemExit), f"a traceback: {result.exception!r}")
        report = json.loads(result.output)
        self.assertEqual(result.exit_code, 1 if isinstance(report.get("refused"), str) else 0)
        return report

    def log_failure(self, report, *parts):
        self.says(report.get("refused"), "observed-ref.jsonl", os.strerror(errno.EFBIG), *parts)

    def logged(self, led):
        path = self.home.root / "state" / led.name / "observed-ref.jsonl"
        self.assertEqual([json.loads(line)["ref"] for line in path.read_bytes().splitlines()],
                         [git(self.product, "branch", "--show-current")])

    def test_an_observed_branch_with_or_without_an_absorption(self):
        led = self.ledger("LOCAL_TRUST")
        led.read()
        original = led.ref
        with self.fail_log_write(led):
            report = self.command(led, "admission", "serve")
        self.log_failure(report, "nothing is appended")
        self.assertEqual((report["absorbed"], report["position"]), (False, 0))
        self.assertEqual(led.ref, original)

        (self.product / "observed.py").write_text("n = 1\n")
        obs = commit(self.product, "observed")
        with self.fail_log_write(led):
            report = self.command(led, "admission", "serve")
        self.log_failure(report, "entry 1 was admitted")
        self.assertEqual((report["absorbed"], report["position"], report["obs"]), (True, 1, obs))
        self.assertEqual(led.chain().entries[-1].entry["obs"], obs)
        self.assertEqual(led.holders(1), self.all(led))

        report = self.command(led, "admission", "serve")
        self.assertEqual((report.get("refused"), report["absorbed"], report["position"]), (None, False, 1))
        self.assertEqual(len(led.chain().entries), 2)
        self.logged(led)

    def signed_report(self, signed, signature=None):
        directory = self.root / "signed"
        directory.mkdir()
        (directory / "request.json").write_text(json.dumps({**signed, "binding": None}))
        (directory / "request-message.txt.sig").write_text(signature or signed["binding"]["human"]["signature"])
        return "report", "--admit", str(directory)

    def test_the_log_failure_preserves_a_signed_requests_result(self):
        led = self.ledger("LOCAL_TRUST")
        led.read()
        signed = self.request("observed branch log")
        argv = self.signed_report(signed)
        with self.fail_log_write(led):
            report = self.command(led, *argv)
        self.log_failure(report, "entry 1 was admitted")
        report = report["result"]
        self.assertEqual((report["decision"], report["position"], report["appended"]), ("ACCEPT", 1, True))
        self.assertEqual(report["admitted"], [signed["records"][0]["id"]])
        self.assertEqual(led.holders(1), self.all(led))

        retried = self.command(led, *argv)
        self.assertEqual(retried, {**report, "appended": False})
        self.assertEqual(len(led.chain().entries), 2)
        self.logged(led)

    def test_the_log_failure_names_a_recorded_reject(self):
        led = self.ledger("LOCAL_TRUST")
        led.read()
        other = self.request("different signed report")
        argv = self.signed_report(self.request("a rejected report"), other["binding"]["human"]["signature"])
        with self.fail_log_write(led):
            report = self.command(led, *argv)
        self.log_failure(report, "entry 1 was admitted and records a REJECT")
        self.assertEqual(report["result"]["decision"], "REJECT")
        self.assertEqual(led.chain().entries[1].entry["admission"]["decision"], "REJECT")

    def test_a_failed_report_names_the_absorption_it_left_in_the_ledger(self):
        led = self.ledger("LOCAL_TRUST")
        led.read()
        argv = self.signed_report(self.request("after an absorption"))
        (self.product / "observed.py").write_text("n = 1\n")
        obs = commit(self.product, "observed")
        reset = self.snapshot()
        roots = (led.repository,)
        discovery = FullDisk(roots, self.wrapper)
        with discovery.installed():
            self.assertEqual(self.command(led, *argv)["position"], 2)
        _, decision_move = [i for i, site in enumerate(discovery.sites) if site == ("git", "update-ref")]

        reset()
        cut = FullDisk(roots, self.wrapper, decision_move, persistent=True)
        with cut.installed(), self.fail_log_write(led):
            report = self.command(led, *argv)
        self.assertEqual(cut.faults[0], ("git", "update-ref"))
        entries = led.chain().entries
        self.assertEqual(len(entries), 2)
        self.assertEqual((entries[1].entry["entry_kind"], entries[1].entry["obs"]), ("ABSORPTION", obs))
        self.assertTrue(report["refused"].startswith(f"the ledger holds the absorption of {obs} at entry 1"), report)
        self.assertNotIn("nothing is appended", report["refused"])
        self.log_failure(report, cut.git_results[0].stderr.decode().strip())
        self.assertEqual(self.command(led, *argv)["position"], 2)

    def test_the_log_failure_preserves_an_earlier_append_error(self):
        operation = self.serve()
        led = operation.led
        with self.fail_log_write(led), fail_mark_directory_sync(self.home.high_water(led.name).path):
            _, report = operation.call()
        self.log_failure(report, "entry 1 is appended", "the qualified head cannot be kept", os.strerror(errno.ENOSPC))
        self.done(operation)

        refusal, report = operation.call()
        self.assertIsNone(refusal)
        self.assertEqual((report["position"], report["absorbed"]), (1, False))
        self.logged(led)


class ExhaustedRestore(DiskFixture, Cuts):
    def test_a_source_requiring_a_signed_recovery_reports_nothing_restored_once(self):
        led = self.ledger("TEAM")
        _, _, source = self.forked(led, self.all(led))
        with self.unmoved(led, "takes a LEDGER_LOSS") as caught:
            led.admission().restore(Source(source))
        self.assertEqual(str(caught.exception).count("nothing is restored"), 1)

    def test_a_full_source_view_or_import_leaves_nothing_restored(self):
        led = self.ledger("TEAM")
        target = self.grow(led)
        led.read()
        source = self.clone(led)
        led.rewind()
        self.assertNotEqual(led.ref, target.commit)
        self.prune_source_entry(led, target.commit)
        operation = Operation(led, self.refusing(lambda: led.admission().restore(Source(source))["state"]), True, True)
        self.before(operation)
        reset = self.snapshot()
        # Restore's view is a private Git repository under tempfile's root. Include both repositories in discovery.
        with mock.patch.object(tempfile, "tempdir", str(self.root)):
            discovery = FullDisk((self.root,), self.wrapper)
            with discovery.installed():
                self.assertEqual(operation.call(), (None, "QUALIFIED"))
            for kind, cause in (("init", "cannot be read"), ("fetch", "could not be imported")):
                with self.subTest(write=kind):
                    reset()
                    site = ("git", kind)
                    cut = FullDisk((self.root,), self.wrapper, discovery.sites.index(site))
                    with cut.installed():
                        said, report = operation.call()
                    self.assertEqual(cut.faults, [site])
                    self.assertIsNone(report)
                    self.assertEqual(len(cut.git_results), 1)
                    failed = cut.git_results[0]
                    self.assertNotEqual(failed.returncode, 0)
                    self.assertTrue(failed.stderr.strip())
                    self.says(said, "nothing is restored", cause, failed.stderr.decode().strip())
                    self.then_done_once(operation)
                    self.assertEqual(led.ref, target.commit)


class ExhaustionReadCounts(Cuts):
    def counts(self, operation):
        original = FileWitness.read
        witnesses = Counter()

        def counted(witness, ledger_id):
            witnesses[witness.root] += 1
            return original(witness, ledger_id)

        with mock.patch.object(engine, "read_chain", wraps=engine.read_chain) as chain, \
                mock.patch.object(FileWitness, "read", counted):
            said, _ = operation.call()
        self.assertIsNone(said)
        return chain.call_count, dict(witnesses)

    def test_ordinary_at_two_lengths(self):
        for length in (1, 16):
            with self.subTest(length=length):
                led = self.ledger("LOCAL_TRUST")
                for _ in range(length - 1):
                    self.grow(led)
                count, witnesses = self.counts(self.request_(led))
                self.assertEqual((count, witnesses), (3, dict.fromkeys(led.folders.values(), 4)))

    def test_a_loss_at_two_depths(self):
        counts = []
        for depth in (1, 16):
            led = self.ledger("TEAM")
            for _ in range(depth):
                self.grow(led)
            led.read()
            led.rewind(depth)
            prepared = self.prepared(led, LOSS)
            count, witnesses = self.counts(Operation(
                led, self.refusing(functools.partial(self.admitted, led, prepared)), halts=True))
            counts.append((count, sorted(witnesses.values())))
        self.assertEqual(counts[0], counts[1])


class ExhaustedGenesis(DiskFixture, h4a1.Genesis):
    def test_a_signed_genesis_at_each_write(self):
        signature = self.ready()
        reset = self.snapshot()
        discovery = FullDisk((self.home.root,), self.wrapper)
        with discovery.installed():
            self.assertEqual(self.admit(signature).qualification, "QUALIFIED")
        self.finished()
        print(f"genesis admission: {len(discovery.sites)} writes", file=sys.stderr)
        for number, site in enumerate(discovery.sites):
            for persistent in (False, True):
                with self.subTest(step=number, site=site, persistent=persistent):
                    reset()
                    cut = FullDisk((self.home.root,), self.wrapper, number, persistent=persistent)
                    with cut.installed(), self.assertRaises(GenesisRefused) as caught:
                        self.admit(signature)
                    self.assertEqual(cut.faults[0], site)
                    if site[0] == "git":
                        (result,) = cut.git_results
                        cause = result.stderr.decode("utf-8", "replace").strip() or KILLED.format(result.returncode)
                    else:
                        cause = os.strerror(errno.EFBIG if site[0] == "write" else errno.ENOSPC)
                    self.assertIn(cause, str(caught.exception))
                    head = ledger_head(self.ledger, "demo")
                    if self.kept():
                        # The retry refuses an already-pinned admission (H4R2); its reader finishes the mark.
                        with self.assertRaisesRegex(GenesisRefused, "may be admitted already"):
                            self.admit(signature)
                    else:
                        repeated = self.admit(signature)
                        self.assertEqual(repeated.qualification, "QUALIFIED")
                    self.finished()
                    current = ledger_head(self.ledger, "demo")
                    if head is not None:
                        self.assertEqual(current, head)
                    self.assertEqual(self.entry_commits(), [current])

    def test_an_incomplete_preparation(self):
        signature = self.ready()
        # H4 B7 concerns the files in a workspace. The existing key and its empty witness are kept.
        shutil.rmtree(self.folder)
        reset = self.snapshot()
        discovery = FullDisk((self.home.root,), self.wrapper)
        with discovery.installed():
            self.assertTrue(self.prepared().valid)
        print(f"genesis workspace: {len(discovery.sites)} writes", file=sys.stderr)
        for number, site in enumerate(discovery.sites):
            for persistent in (False, True):
                with self.subTest(step=number, site=site, persistent=persistent):
                    reset()
                    cut = FullDisk((self.home.root,), self.wrapper, number, persistent=persistent)
                    with cut.installed(), self.assertRaisesRegex(GenesisRefused, "No space left|File too large"):
                        self.prepared()
                    self.assertEqual(cut.faults[0], site)
                    self.assertIsNone(ledger_head(self.ledger, "demo"))
                    self.assertTrue(self.prepared().valid)
                    self.assertEqual(self.admit(signature).qualification, "QUALIFIED")
                    self.finished()


class ResourceHarness(unittest.TestCase):
    """H9c's interval, serial control and underestimate calibration, through the real resource owners."""

    def setUp(self) -> None:
        from tempfile import TemporaryDirectory

        from . import resource_harness

        self.harness = resource_harness
        directory = self.enterContext(TemporaryDirectory())
        self.scratch = self.harness.new_scratch(Path(directory))
        self.enterContext(self.harness.isolated(self.scratch))

    def test_four_walks_end_before_any_import(self) -> None:
        report = self.harness.import_trial(self.scratch / "staggered", 4, 1_000_000, schedule="staggered")
        workers = report["workers"]
        self.assertEqual(len({worker["pid"] for worker in workers}), 4)
        self.assertEqual(report["commits_present"], [True] * 4)
        self.assertEqual([worker["result"] for worker in workers], ["passed"] + ["ResourceExhausted"] * 3)
        self.assertEqual([worker["gate_checks"][-1]["stage"] for worker in workers], ["after"] * 4)
        self.assertEqual([worker["gate_checks"][-1]["passed"] for worker in workers], [True, False, False, False])
        writes = [worker["writes"][0] for worker in workers]
        estimates = report["estimates_bytes"]
        self.assertEqual([write["estimate"] for write in writes], estimates)
        self.assertTrue(all(write["start"] <= write["walked"] < write["passed"] < write["end"] for write in writes))
        self.assertLess(max(write["walked"] for write in writes), writes[0]["passed"])
        self.assertTrue(all(left["end"] < right["passed"] for left, right in zip(writes, writes[1:])))
        self.assertEqual(report["in_flight_estimate_bytes"], sum(estimates))
        self.assertEqual(self.harness.in_flight(writes, start="passed"), max(estimates))
        self.assertLess(max(estimates), report["cap_overshoot_sampled_bytes"])
        self.assertLess(report["cap_overshoot_sampled_bytes"], sum(estimates))

    def test_four_complete_import_commands_one_after_another(self) -> None:
        report = self.harness.import_trial(self.scratch / "serial", 4, 1_000_000, schedule="serial")
        workers = report["workers"]
        self.assertEqual(len({worker["pid"] for worker in workers}), 4)
        self.assertEqual(report["commits_present"], [True, False, False, False])
        self.assertEqual([worker["result"] for worker in workers], ["passed"] + ["ResourceExhausted"] * 3)
        self.assertEqual([worker["writes"][0]["passed"] is not None for worker in workers],
                         [True, False, False, False])
        self.assertEqual([[(row["stage"], row["passed"]) for row in worker["gate_checks"]] for worker in workers],
                         [[("after", True)], [], [], []])
        self.assertEqual(report["in_flight_estimate_bytes"], report["estimates_bytes"][0])
        self.assertEqual(report["cap_overshoot_sampled_bytes"], 0)

    def test_one_byte_private_write_reports_the_growth_beyond_its_estimate(self) -> None:
        path = self.scratch / "private"
        report = self.harness.private_trial(path)
        folder = path / "home" / "new"
        data = folder / "payload"
        self.assertEqual(data.read_bytes(), b"x")
        self.assertEqual(report["result"], "passed")
        self.assertEqual(report["estimate_bytes"], 1)
        self.assertEqual(report["cap_bytes"], 1)
        self.assertEqual(report["writes"][0]["estimate"], 1)
        self.assertEqual(report["home_growth_bytes"], folder.stat().st_size + data.stat().st_size)
        self.assertEqual(report["above_estimate_bytes"], folder.stat().st_size)
        self.assertGreater(report["above_estimate_bytes"], 0)

    def test_lock_wait_records_a_contended_writer_lock(self) -> None:
        h = self.harness
        with h.fixture(h.ledgers.Fixture, self.scratch / "lock") as case, contextlib.ExitStack() as holder:
            ledger = case.ledger()
            ledger.read()
            holder.enter_context(ledger.home.writer(ledger.name))
            flock = h.qualification.fcntl.flock
            now = 1

            def release_after_contention(*args):
                nonlocal now
                try:
                    flock(*args)
                except BlockingIOError:
                    now += 2_000_000_000
                    holder.close()
                    raise

            with mock.patch.object(h.qualification.fcntl, "flock", release_after_contention), \
                    mock.patch.object(h, "time", SimpleNamespace(monotonic_ns=lambda: now)):
                report = h.writer(case.home.root, ledger.ordinary)
            self.assertEqual(report["result"], "passed")
            self.assertEqual(report["lock_waits"], [{"ledger": ledger.name, "seconds": 2.0, "acquired": True}])

    def test_lowest_free_space_uses_samples_and_worker_readings(self) -> None:
        h = self.harness
        root = self.scratch / "space"
        root.mkdir()
        with h.limits(root, cap=1, floor=100):
            samples = h.Samples(root)
            with mock.patch.object(resources, "free_space", side_effect=[800, 300, 700, 250, 500]):
                samples.begin()
                samples.sample()
                report = h.writer(root, lambda: resources.check_disk(root, 1, "fixture"))
                samples.finish()
            self.assertEqual(report["result"], "passed")
            self.assertEqual(samples.low, 300)
            self.assertEqual(report["after_free_bytes"], 250)
            summary = h.writer_values(samples, 1, 100, [report])
            self.assertEqual(summary["free_min_sampled_bytes"], 250)

    def test_length_repeats_sample_the_worker_and_restore_the_seed(self) -> None:
        h = self.harness
        path = self.scratch / "length"
        with mock.patch.object(h, "process_anon", return_value=17) as memory:
            results = list(h.length_trials(path, "LOCAL_TRUST", 2, 2))
        pids = {result["workers"][0]["pid"] for result in results}
        self.assertEqual(len(pids), 2)
        self.assertNotIn(os.getpid(), pids)
        self.assertEqual({call.args[0] for call in memory.call_args_list}, pids)
        self.assertEqual([result["anonymous_peak_sampled_bytes"] for result in results], [17, 17])
        self.assertEqual([result["entries_before"] for result in results], [2, 2])
        self.assertEqual(results[0]["home_start_bytes"], results[1]["home_start_bytes"])
        ref = ledger_ref("l1")

        def at(folder, suffix=""):
            repo = path / folder / "ssds-home" / "ledgers" / "l1.git"
            return git(repo, "rev-parse", f"{ref}{suffix}")

        expected = at("seed")
        self.assertEqual([at("repeat-1", "^"), at("repeat-2", "^")], [expected, expected])

    def test_git_length_trial_counts_growth_at_every_witness(self) -> None:
        path = self.scratch / "git"
        report, = self.harness.length_trials(path, "TEAM", 2, 1, witnesses="GIT")
        self.assertEqual(report["witnesses"], "GIT")
        self.assertEqual(report["calibration"]["result"], "passed")
        stores = report["witness_stores"]
        self.assertEqual(set(stores), {"l1-a0", "l1-a1", "l1-a2"})
        for name, observations in stores.items():
            for stage, folder, entries in (("before", "seed", 2), ("after", "repeat-1", 3)):
                repo = path / folder / name
                counts = dict(line.split(": ") for line in git(repo, "count-objects", "-v").splitlines())
                self.assertEqual(int(git(repo, "rev-list", "--count", "--all")), entries)
                self.assertEqual(observations[stage]["loose_objects"], int(counts["count"]))
                self.assertEqual(observations[stage]["bytes"], sum(p.lstat().st_size for p in repo.rglob("*")))
            self.assertEqual(observations["after"]["loose_objects"] - observations["before"]["loose_objects"], 3)
            self.assertGreater(observations["after"]["bytes"], observations["before"]["bytes"])

    def test_sampled_peak_counts_exec_children_without_counting_forks_twice(self) -> None:
        h = self.harness
        worker = """
import os, subprocess, sys

heap = bytearray(b'x') * (48 * 1024**2)
print("worker", flush=True)
os.read(0, 1)
child = "import sys; heap = bytearray(b'x') * (24 * 1024**2); print('child', flush=True); sys.stdin.read()"
with subprocess.Popen([sys.executable, "-c", child], stdin=subprocess.PIPE):
    os.read(0, 1)

git = ["git", "--version"]
for _ in range(4):
    subprocess.run(git, check=True, stdout=subprocess.DEVNULL)

def before_exec():
    os.write(1, b"fork\\n")
    os.read(0, 1)

subprocess.run(git, check=True, preexec_fn=before_exec)
"""
        with subprocess.Popen([sys.executable, "-c", worker], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as process:
            def ready(stage: bytes) -> None:
                readable, _, _ = select.select([process.stdout], [], [], 5)
                self.assertTrue(readable, f"worker did not reach {stage!r}")
                self.assertEqual(process.stdout.readline().strip(), stage)

            mib = 1024**2
            samples = h.Samples(self.scratch, memory=lambda: h.process_anon(process.pid))
            try:
                ready(b"worker")
                samples.begin()
                baseline = samples.peak
                self.assertIsNotNone(baseline)
                self.assertLessEqual(47 * mib, baseline)
                self.assertLessEqual(baseline, 64 * mib)
                process.stdin.write(b"x")
                process.stdin.flush()

                ready(b"child")
                samples.sample()
                peak = samples.peak
                self.assertLessEqual(23 * mib, peak - baseline)
                self.assertLessEqual(peak - baseline, 36 * mib)
                process.stdin.write(b"x")
                process.stdin.flush()

                ready(b"fork")
                samples.finish()
                self.assertEqual(samples.values(0, 0)["anonymous_peak_sampled_bytes"], peak)
                process.stdin.close()
                self.assertEqual(process.wait(timeout=5), 0)
            finally:
                if process.poll() is None:
                    process.kill()

    def test_sigterm_ends_and_reaps_the_perf_child(self) -> None:
        self.check_perf_interruption(signal.SIGTERM)

    def test_sighup_ends_and_reaps_the_perf_child(self) -> None:
        self.check_perf_interruption(signal.SIGHUP)

    def check_perf_interruption(self, signum: signal.Signals) -> None:
        # Hold the launched script at a predictable point while the real M2 launcher waits for it.
        scripts = self.scratch / "orchestrator" / "scripts"
        scripts.mkdir(parents=True)
        (scripts / "perf_harness.py").write_text(
            "import os, signal, sys\n"
            "from pathlib import Path\n"
            "ready = Path(sys.argv[sys.argv.index('--exclude-key') + 1])\n"
            "temp = ready.with_suffix('.tmp')\n"
            "temp.write_text(str(os.getpid()))\n"
            "temp.rename(ready)\n"
            "signal.pause()\n"
        )
        ready = self.scratch / "perf.pid"
        launcher = (
            "import sys; from pathlib import Path; from tests.ssds import resource_harness as h; "
            "checkout, ready, scratch = map(Path, sys.argv[1:]); "
            "h.workload = lambda _, where, rev: h.perf_trial(checkout, where / 'perf', ready); "
            "sys.exit(h.main(['M2', str(scratch)]))"
        )
        with subprocess.Popen([sys.executable, "-c", launcher, str(self.scratch), str(ready),
                               str(self.scratch / "run")], stdout=subprocess.PIPE, stderr=subprocess.PIPE) as parent:
            try:
                deadline = time.monotonic() + 5
                while not ready.exists() and parent.poll() is None and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertTrue(ready.exists(), "perf child did not announce its PID")
                pid = int(ready.read_text())
                proc = Path(f"/proc/{pid}")
                try:
                    parent.send_signal(signum)
                    try:
                        _, stderr = parent.communicate(timeout=3)
                    except subprocess.TimeoutExpired:
                        self.fail(f"harness still waiting for the perf child after {signum.name}")
                    self.assertFalse(proc.exists(), "perf child was not reaped")
                    self.assertEqual(parent.returncode, 1, stderr)
                    self.assertIn(f"received {signum.name}".encode(), stderr)
                finally:
                    with contextlib.suppress(FileNotFoundError, ProcessLookupError):
                        if os.fsencode(scripts / "perf_harness.py") in (proc / "cmdline").read_bytes().split(b"\0"):
                            os.kill(pid, signal.SIGKILL)
            finally:
                if parent.poll() is None:
                    try:
                        parent.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        parent.kill()

    def test_refuses_nonempty_scratch_and_ignores_an_ambient_home(self) -> None:
        probe = self.scratch / "probe"
        probe.mkdir()
        sentinel = probe / "keep"
        sentinel.write_bytes(b"keep")
        with self.assertRaisesRegex(ValueError, "empty"):
            self.harness.new_scratch(probe)
        self.assertEqual(list(probe.iterdir()), [sentinel])
        alias = self.scratch / "alias"
        alias.symlink_to(probe, target_is_directory=True)
        with mock.patch.dict(os.environ, {"SSDS_HOME": str(alias)}):
            with self.assertRaisesRegex(ValueError, "configured SSDS home"):
                self.harness.new_scratch(probe / "new")
            nested = self.harness.new_scratch(self.scratch / "empty")
            with self.harness.isolated(nested):
                home = Path(os.environ["SSDS_HOME"])
                self.assertEqual(home.parent, nested)
                self.assertEqual(list(home.iterdir()), [])
        user = self.scratch / "fake-user"
        user.mkdir()
        (user / ".ssds").symlink_to(probe, target_is_directory=True)
        with mock.patch.dict(os.environ, {"HOME": str(user)}):
            with self.assertRaisesRegex(ValueError, "default SSDS home"):
                self.harness.new_scratch(probe / "new")
        self.assertEqual(sentinel.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
