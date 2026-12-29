"""The crash-test harness of Phase H (plan §3.8, readings H4R6 and H4R7): an operation runs in a child process that ends
just before its durable boundary number ``cut``, for every one of them. What a cut must leave is stated by each sweep;
nothing here supplies an expected value. A cut inside a write or inside a Git process, and power loss, are not cuts."""

from __future__ import annotations

import contextlib
import errno
import inspect
import json
import os
import re
import shutil
import sys
import tempfile
import types
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any, NamedTuple

from .fitness import GIT_VALUE_OPTIONS, WRITING_GIT
from .test_phase_h_h1a import Child

#: The writers that many functions share: a boundary is named by the first function outside them.
SHARED = frozenset("""
    ledger.append:_git ledger.append:_product_git ledger.append:_blob ledger.append:_tree ledger.append:_fetch_product
    ledger.append:retain ledger.append:write_checkpoint ledger.append:write_retirement ledger.append:_write_witness
    ledger.append:_write_witness_object ledger.read:_git ledger.read:witness_git ledger.read:_WitnessProcess
    ledger.qualification:exclusive ledger.qualification:publish_private ledger.qualification:write_all
    content.git:_git admission.publish:_git interface.envelope:_git dispatcher.effects:_git
    admission.genesis:AdmissionHome.write_workspace dispatcher.home:DispatcherHome.append_line
    dispatcher.home:DispatcherHome.create_private dispatcher.home:DispatcherHome.create_private_directory
    dispatcher.home:DispatcherHome._directory dispatcher.home:DispatcherHome._open
    dispatcher.journal:Journal._append dispatcher.leases:Leases._append
    """.split())

#: What an audit event is called where the static check finds it.
CALLS = {
    "open": {"open", "open ?", ".open", ".open ?", "os.open", "os.open ?", ".write_bytes", ".write_text", ".touch"},
    "os.mkdir": {"os.mkdir", ".mkdir", "os.makedirs", "tempfile.TemporaryDirectory"},
    "os.link": {"os.link", ".hardlink_to"},
    "os.rename": {"os.rename", "os.replace", ".rename", ".replace"},
    "os.remove": {"os.remove", "os.unlink", ".unlink", "shutil.rmtree", "tempfile.TemporaryDirectory"},
    "os.rmdir": {"os.rmdir", ".rmdir", "shutil.rmtree", "tempfile.TemporaryDirectory"},
    "os.truncate": {"os.truncate", "os.ftruncate", ".truncate"},
    "os.symlink": {"os.symlink", ".symlink_to"},
    "os.chmod": {"os.chmod", "os.fchmod", ".chmod"},
    "shutil.rmtree": {"shutil.rmtree", "tempfile.TemporaryDirectory"},
}


class Site(NamedTuple):
    """A line of ``DURABLE``: the row of the plan's inventory, the function, what it calls and how often, what that
    writes, and what covers it: a class of ``test_phase_h_h4b1`` that reaches it, a class or a test elsewhere, or a part
    that is still to come (``-``: only the static check does)."""

    row: str
    site: str
    calls: Mapping[str, int]
    writes: str
    where: str


class Effect(NamedTuple):
    """One boundary: the function, the shared writers it came through, the kind and the place."""

    site: str
    through: tuple[str, ...]
    kind: str
    place: str


#: What a cut behind the last boundary stands before.
END = Effect("the end", (), "", "")


class Cut(BaseException):
    """The operation ends here by an exception (a cut of the form E)."""


def git_verb(argv: list) -> str | None:
    """The subcommand of a Git command that can write, or None."""

    words = [os.fsdecode(a) for a in argv]
    if not words or Path(words.pop(0)).name != "git":
        return None
    while words and words[0].startswith("-"):
        words = words[2:] if words[0] in GIT_VALUE_OPTIONS else words[1:]
    writes = bool(words) and words[0] in WRITING_GIT and (words[0] != "hash-object" or "-w" in words)
    return words[0] if writes else None


def _boundary(event: str, args: tuple, inside: Path) -> tuple[str, str] | None:
    """The kind and the place of a boundary, for Git its repository and arguments; None for any other event."""

    if event == "subprocess.Popen":
        verb = git_verb(args[1]) if isinstance(args[1], (list, tuple)) else None
        if verb is None:
            return None
        words = [os.fsdecode(a) for a in args[1]]
        last = words.index(verb)
        repository = [word for option, word in zip(words, words[1:last]) if option in ("-C", "--git-dir")]
        return f"git {verb}", " ".join(_place(word, inside) for word in [*repository, *words[last + 1:]])
    if event not in CALLS:
        return None
    if event == "open" and (isinstance(args[0], int) or os.fsdecode(args[0]) == os.devnull or not args[2] & (
            os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
        return None  # a descriptor, or for reading
    names = [os.fsdecode(a) for a in args[: 2 if event in ("os.rename", "os.link") else 1] if not isinstance(a, int)]
    return event, " > ".join(_place(name, inside) for name in names)


def _place(name: str, inside: Path) -> str:
    return re.sub(r"[0-9a-f]{16,}|(?<=/ssds-source-)\w{8}", "*", name.removeprefix(f"{inside}/"))


class _Watch:
    """The audit hook of one child: it counts the boundaries, and calls ``act`` at number ``cut``, which is then ``at``."""

    def __init__(self, inside: Path, cut: int | None, act: Callable[[], None]) -> None:
        self.inside, self.cut, self.act = inside, cut, act
        self.seen: list[Effect] = []
        self.at: Effect | None = None
        self.count, self.on = 0, True

    def __call__(self, event: str, args: tuple) -> None:
        if not self.on or (event not in CALLS and event != "subprocess.Popen"):
            return
        found = _boundary(event, args, self.inside)
        if found is None:
            return
        frame, names = sys._getframe(1), []
        while frame is not None:
            module = frame.f_globals.get("__name__") or ""
            if module.startswith("ssds.") and not module.startswith("ssds.core"):
                name = frame.f_code.co_qualname.split(".<locals>")[0].removesuffix(".__init__")
                if names[-1:] != [f"{module[5:]}:{name}"]:
                    names.append(f"{module[5:]}:{name}")
            frame = frame.f_back
        if not names:
            return  # the test's own
        at = next((i for i, name in enumerate(names) if name not in SHARED), len(names))
        effect = Effect((names + ["the test"])[at], tuple(reversed(names[:at])), *found)
        self.count += 1
        if self.count - 1 == self.cut:
            self.at = effect
            self.act()
        self.seen.append(effect)

    def end(self) -> None:
        if self.count == self.cut:
            self.at = END
            self.act()
        self.on = False


class Ran(NamedTuple):
    """How a child ended, the boundary that it says it was cut at, those that it passed, and what it said of a refusal."""

    code: int
    at: Effect | None
    done: list[Effect]
    error: str


def _effect(said: list | None) -> Effect | None:
    return None if said is None else Effect(said[0], tuple(said[1]), *said[2:])


#: A change to a module of ``src``: its name, the text and what stands there instead.
Change = tuple[str, str, str]


def changed(change: Change) -> str:
    """The module's source with ``change`` made; its text must stand there once."""

    module, old, new = change
    source = Path(sys.modules[module].__file__).read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise AssertionError(f"{module} holds {old!r} {source.count(old)} times")
    return source.replace(old, new)


def _install(change: Change) -> None:
    """The changed module's code, given to the functions that other modules hold already."""

    live = sys.modules[change[0]]
    fresh: dict[str, Any] = {"__name__": live.__name__, "__package__": live.__package__, "__file__": live.__file__}
    sys.modules[change[0]] = copy = types.ModuleType(live.__name__)  # for the dataclasses it makes
    copy.__dict__.update(fresh)
    exec(compile(changed(change), live.__file__, "exec"), copy.__dict__)  # noqa: S102 - a scratch copy, in a child
    sys.modules[change[0]] = live

    def give(old: Any, new: Any) -> None:
        old, new = (inspect.unwrap(f) if callable(f) else f for f in (old, new))
        if isinstance(old, types.FunctionType) and isinstance(new, types.FunctionType):
            old.__code__ = new.__code__

    for name, new in vars(copy).items():
        if name not in vars(live):
            setattr(live, name, new)
        elif isinstance(new, type) and new.__module__ == live.__name__:
            for attribute, value in vars(new).items():
                give(vars(vars(live)[name]).get(attribute), value)
        elif getattr(new, "__module__", None) == live.__name__:
            give(vars(live)[name], new)


class Sweeps:
    """For a test case whose ``root`` holds the fixture: runs an operation once whole, and once for each cut."""

    root: Path
    lines: frozenset[str] | set[str] = frozenset()  # of ``DURABLE``, that the class's sweeps have reached

    def started(self, run: Callable[[], Any], cut: int | None = None, how: str = "kill",
                change: Change | None = None) -> Child:
        """``run`` in a child process. At boundary ``cut``, or after the last one, it is killed (``kill``, H4R6's K), ends
        by an exception (``raise``, its E), finds the storage full (``refuse``) or says that boundary and waits (``pause``)."""

        def body(say, wait) -> None:
            def told(code: int, error: str = "") -> None:
                watch.on = False
                say(json.dumps([watch.at, watch.seen, error]))
                os._exit(code)

            def act() -> None:
                if how == "kill":
                    told(86)
                elif how == "raise":
                    raise Cut
                elif how == "refuse":
                    raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
                say(json.dumps([watch.at, watch.seen])), wait()

            sys.dont_write_bytecode = True
            if change is not None:
                _install(change)
            watch = _Watch(self.root, cut, act)
            sys.addaudithook(watch)
            try:
                run()
                watch.end()
            except Cut:
                told(86)
            except Exception as why:  # noqa: BLE001 - what the operation says is the sweep's to judge
                told(1, f"{type(why).__name__}: {why}")
            told(0)

        return Child(self, body)

    def told(self, child: Child) -> Ran:
        said = child.hear()
        if not said.startswith("["):
            return Ran(child.wait(), None, [], said)
        at, done, error = json.loads(said)
        return Ran(child.wait(), _effect(at), [*map(_effect, done)], error)

    def paused(self, child: Child) -> tuple[Effect | None, list[Effect]]:
        """The boundary that a child of the form ``pause`` stands before, and those that it passed."""

        at, done = json.loads(child.hear())
        return _effect(at), [*map(_effect, done)]

    # -- the fixture

    def copy(self) -> Path:
        """All that is under ``root`` now but the product repository, elsewhere."""

        kept = Path(tempfile.mkdtemp(dir=self.root.parent))
        self.addCleanup(shutil.rmtree, kept, True)
        for path in self._fixture():
            (shutil.copytree if path.is_dir() else shutil.copy2)(path, kept / path.name)
        return kept

    def _fixture(self) -> list[Path]:
        return [p for p in self.root.iterdir() if p.name != "product"]

    def restore(self, kept: Path | None = None) -> None:
        """What ``copy`` kept, by default what every run starts from."""

        for path in self._fixture():
            shutil.rmtree(path) if path.is_dir() else path.unlink()
        for path in (kept or self.begun).iterdir():
            (shutil.copytree if path.is_dir() else shutil.copy2)(path, self.root / path.name)

    @contextlib.contextmanager
    def on_a_copy(self) -> Iterator[None]:
        """In here the fixture is a copy. After it the same files stand there as before, with the links a cut left."""

        first = Path(tempfile.mkdtemp(dir=self.root.parent))
        self.addCleanup(shutil.rmtree, first, True)
        for path in self._fixture():
            path.rename(first / path.name)
        self.restore(first)
        yield
        for path in self._fixture():
            shutil.rmtree(path) if path.is_dir() else path.unlink()
        for path in first.iterdir():
            path.rename(self.root / path.name)

    # -- the sweep

    def whole(self, run: Callable[[], Any], rows: Mapping[str, int], finished: Callable[[], None],
              change: Change | None = None) -> list[Effect]:
        """H4R7: the run without a cut ends well and reaches the ``rows`` of ``DURABLE``, each by its number of boundaries,
        and nothing that ``DURABLE`` does not list; ``finished`` asserts its outcome."""

        self.begun = self.copy()
        whole = self.told(self.started(run, change=change))
        if whole.code != 0:
            raise AssertionError(f"the operation did not end well: {whole.error}")
        unlisted = [e for e in whole.done if not reached(e)]
        if unlisted:
            raise AssertionError(f"a boundary that DURABLE does not list: {unlisted}")
        found = Counter(reached(e)[0].row for e in whole.done)
        if not found or found != Counter(rows):
            raise AssertionError(f"the rows reached are {dict(found)} and not {dict(rows)}")
        type(self).lines = {*type(self).lines, *(line.site for e in whole.done for line in reached(e))}
        finished()
        return whole.done

    def sweep(self, run: Callable[[], Any], rows: Mapping[str, int], finished: Callable[[], None],
              after: Callable[[list[Effect]], None], how: str = "kill", change: Change | None = None, *,
              select: Callable[[list[Effect]], Iterable[int]] | None = None) -> None:
        """H4R7: ``whole``, and then, from the same start, each cut and one behind the last boundary (none for
        ``refuse``). The child names the boundary it was cut at, which is the whole run's, as are those before it. What it
        passed later, to tidy up or to go on, ``DURABLE`` lists too. ``after`` asserts what they must have left.
        A targeted case can select cut positions from the whole run's effects."""

        whole = [*self.whole(run, rows, finished, change), END]
        points = whole[:-1] if how == "refuse" else whole
        for cut in range(len(points)) if select is None else select(points):
            step = points[cut]
            self.restore()
            ran = self.told(self.started(run, cut, how, change))
            place = f"cut {cut} of {len(whole) - 1}, before {step}"
            if ran.at != step or ran.done[:cut] != whole[:cut]:
                raise AssertionError(f"{place}: the run went another way, to {ran.at}: {ran.done[:cut]} {ran.error}")
            if ran.code not in ((0, 1) if how == "refuse" else (86,)) or not all(map(reached, ran.done)):
                raise AssertionError(f"{place}: the run ended with {ran.code} {ran.error}: {ran.done[cut:]}")
            try:
                after(ran.done)
            except AssertionError as why:
                raise AssertionError(f"{place}: {why}") from why


def reached(effect: Effect) -> list[Site]:
    """The lines of ``DURABLE`` that ``effect`` went through, its own function's first; none where one is missing or does
    not name the call."""

    names, lines = [effect.site, *effect.through], []
    calls = [*(name.rpartition(":")[2].rpartition(".")[2] for name in effect.through), effect.kind]
    for name, call in zip(names, calls, strict=True):
        kinds = CALLS.get(call, {effect.kind, "git ?"} if call.endswith("git") or call == effect.kind else {call})
        line = next((s for s in DURABLE if s.site == name and kinds & set(s.calls)), None)
        if line is None:
            return []
        lines.append(line)
    return lines


def _lines(text: str) -> tuple[Site, ...]:
    """A line gives the row, the function, its calls (once, or ``x`` a number), what they write, and where."""

    out = []
    for line in filter(None, map(str.strip, text.splitlines())):
        row, site, calls, writes, where = (" ".join(part.split()) for part in line.split("|"))
        counted = (re.fullmatch(r"(.+?)(?: x(\d+))?", call.strip()) for call in calls.split(","))
        out.append(Site(row, site, {m[1]: int(m[2] or 1) for m in counted}, writes, where))
    return tuple(out)


#: Every call in ``src/ssds`` outside ``core/``, and in the two scripts of row B7, that can write (H4R7). The row ``-`` is
#: none of the inventory's: what the call does instead of a durable write stands in its place.
DURABLE = _lines("""
    A1 | ledger.qualification:exclusive | .mkdir, os.open | a lock's file and its folder | EntryAlone
    A1 | ledger.qualification:Home.writer | exclusive | writer.lock | EntryAlone
    A1 | ledger.qualification:HighWaterStore.moving | exclusive | high-water.lock | EntryAlone
    A1 | ledger.qualification:HighWaterStore.advance | exclusive | high-water.lock | EntryAlone
    A2 | ledger.append:import_commits | _fetch_product | imported objects | EntryImport, test_phase_h_h4b2.Restore, \
        test_phase_h_h4b2.OnASide
    A2 | ledger.append:_fetch_product | git fetch | a pack or loose objects | EntryImport
    A3 | ledger.append:build_entry | _blob x3, _tree x2, git ? | the entry's objects; the subcommand is commit-tree | \
        EntryAlone
    A3 | ledger.append:_blob | git hash-object | an object | EntryAlone
    A3 | ledger.append:_tree | git mktree | an object | EntryAlone
    A4 | ledger.append:move_ref | git update-ref | the ledger's ref; a Git cut at the move itself is H9's | \
        EntryAlone, test_phase_h_h9.CutRequest, test_phase_h_h9.CutLifecycle, test_phase_h_h9.CutGenesis
    A5 | admission.engine:Admission._noticing | write_checkpoint | a notice that is missing | \
        test_phase_h_h1d1.Rest.test_a_new_witness_that_kept_its_checkpoint_gets_its_notice_back
    A6 | admission.engine:Admission._distribute | write_checkpoint | the entry's checkpoint, and with a recovery \
        record its notice (h1d2) | EntryAlone, test_phase_h_h4b2.GitChange, \
        test_phase_h_h1d2.Older.test_it_is_offered_to_the_other_witnesses_once
    A6 | admission.engine:Admission._offer | write_checkpoint | a recovery record at other witnesses | \
        test_phase_h_h1d2.Older.test_it_is_offered_to_the_other_witnesses_once
    A5 A6 | ledger.append:write_checkpoint | _write_witness, retain x2 | the notice, where there is one (h1d1), then \
        the checkpoint | EntryAlone, test_phase_h_h1d1.Killing, \
        test_phase_h_h1d1.Rest.test_a_new_witness_that_kept_its_checkpoint_gets_its_notice_back
    A7 | ledger.append:retain | os.open, write_all, os.fsync x2, os.link, .unlink | a file that is never replaced | \
        EntryAlone
    A8 | admission.engine:Admission.publish_retirement | write_retirement | the statement | Retirement
    A8 | ledger.append:write_retirement | _write_witness, retain | the statement | Retirement
    A5 A6 A8 | ledger.append:_write_witness | _write_witness_object x3, git update-ref | a local Git witness: \
        its files in one commit | test_phase_h_h4b2.GitEntry, test_phase_h_h4b2.GitChange, \
        test_phase_h_h4b2.GitRetirement, test_phase_h_h4b2.LateMove.test_an_entry
    A5 A6 A8 | ledger.append:_write_witness_object | git hash-object | an object of a local Git witness | \
        test_phase_h_h4b2.GitEntry, test_phase_h_h4b2.GitChange, test_phase_h_h4b2.GitRetirement
    A9 | admission.engine:Admission._note | publish_private | the note of a judged resolution | \
        test_phase_h_h4b2.OnASide, test_phase_h_h1c.Ended, \
        test_phase_h_h1b.Judged.test_a_record_over_an_unheld_entry_completes_at_one_start
    A10 | ledger.restore:source_view | git update-ref | the private view's ref | test_phase_h_h4b2.Restore, \
        test_phase_h_h4b2.OnASide
    A10 | ledger.restore:borrowing | tempfile.TemporaryDirectory, .mkdir, .write_bytes | the private view of a \
        source, or of a damaged folder | Recoveries, test_phase_h_h4b2.Restore, test_phase_h_h4b2.Damaged
    B4 | ledger.restore:_remove | .unlink, shutil.rmtree | a new repository that an earlier request left | \
        test_phase_h_h4b2.Damaged, test_phase_h_h2c.Crashes.test_a_leftover_new_folder
    B4 | ledger.restore:replace_repository | os.rename x3 | the new repository takes the place of the lost one, which \
        is kept | test_phase_h_h4b2.Damaged, test_phase_h_h4b2.Lost, \
        test_phase_h_h2c.Crashes.test_a_restore, test_phase_h_h2c.Crashes.test_a_record
    B4 | ledger.restore:settle_replacement | os.rename, shutil.rmtree | a replacement that was cut, finished or undone | \
        test_phase_h_h4b2.Settled, test_phase_h_h2c.Crashes.test_a_restore, test_phase_h_h2c.Crashes.test_a_record
    B4 | ledger.restore:_sync | os.fsync | the folder after each of them, no boundary (H4R6) | -
    B1 | ledger.qualification:Home.settle | publish_private | genesis.json, the pin | GenesisAdmission
    B1 | ledger.qualification:Home.settle | publish_private, .unlink | first lapse mark and failed publication cleanup | \
        test_phase_h_h5a.Marks.test_failed_first_mark_refuses_and_does_not_rewrite_an_older_mark
    B2 | ledger.qualification:HighWaterStore.advance | publish_private | high-water.json, the mark | EntryAlone
    B3 | ledger.qualification:publish_private | .mkdir, os.open, write_all, os.fsync x2, os.replace, .unlink | \
        operator state, replaced whole | EntryAlone
    B3 | ledger.qualification:write_all | os.write | bytes of a file that is open, no boundary (H4R6) | -
    B4 | ledger.append:create_ledger_repository | .mkdir, git init | the ledger's repository | GenesisAdmission
    B4 | admission.genesis:_append_genesis | .rename | an unfinished repository, moved aside | GenesisRepeats
    B5 | admission.genesis:_append_genesis | write_checkpoint | the first checkpoint, after the ref moves or where \
        it is there already | GenesisAdmission, GenesisRepeats, test_phase_h_h4b2.NamedGenesis
    B6 | admission.genesis:host_key | .mkdir, retain | the Admission key | GenesisPreparation
    B6 | dispatcher.issue:Issuer._load_or_create | create_private | the issue key | Keys
    B6 | dispatcher.realize:RunnerKey | create_private | a runner's key | Keys
    B7 | ledger.qualification:Home.writer | .mkdir | the private home | GenesisPreparation
    B7 | admission.genesis:_make_folder | .mkdir x2, os.fsync | the witness's root and the ledger's folder | \
        GenesisPreparation
    B7 | admission.genesis:prepare_genesis | write_workspace x5 | the genesis workspace; the source of another \
        preparation with the same proposal is allowed, for it names the same commit | GenesisPreparation
    B7 | admission.genesis:AdmissionHome.write_workspace | publish_private | one of its files | GenesisPreparation
    B7 | scripts.shadow_genesis:write_derivation | write_workspace | derivation.json: one whole file by \
        write_workspace, whose cuts GenesisPreparation has | -
    B7 | scripts.retire_shadow:prepare | write_workspace x2 | retirement.json, then retirement-message.txt: each one \
        whole file, as above; a cut between them | test_phase_h_h4c.RetirementWorkspace.test_old_message_signature_does_not_approve_new_record
    B8 | cli:Composition.prepare | create_private x2 | a request's workspace | Workspaces
    B8 | cli:Composition.prepare_recovery | create_private_directory | a recovery's workspace | Workspaces
    B8 | dispatcher.home:DispatcherHome.create_private_directory | _directory x2, create_private, os.rename, \
        os.fsync, shutil.rmtree | a folder that is there whole or not | Workspaces
    B6 B8 D | dispatcher.home:DispatcherHome.create_private | _directory, os.open, write_all, os.fsync x2, os.link, \
        os.unlink | a private file that is never replaced | Keys
    B6 B8 B9 D | dispatcher.home:DispatcherHome._directory | .mkdir, os.mkdir | the folders above a file | Keys
    B9 | cli:Composition.boundary | append_line | boundary.jsonl | Logs
    B9 | cli:Composition._record_ref | append_line | observed-ref.jsonl | Logs
    B9 D1 | dispatcher.home:DispatcherHome.append_line | _directory, _open, os.ftruncate, write_all, os.fsync x2 | \
        one line | Logs
    B9 D1 | dispatcher.home:DispatcherHome._open | os.open ? | the flags are its caller's: a log to append to, or a \
        file to read | Logs
    C1 | admission.publish:Publisher.materialize | git hash-object, git update-ref | a commit and its isolated ref | test_phase_h_h4c.Integration, test_phase_h_h4c.Fence, test_phase_h_h4c.Collection
    C3 C5 | admission.publish:Publisher.compare_and_swap | git update-ref | the integration ref | test_phase_h_h4c.Integration, test_phase_h_h4c.Fence
    D1 | dispatcher.journal:Journal._append | append_line | a journal's line | test_phase_h_h4c.JournalCuts
    D2 | dispatcher.journal:Journal.intent | _append | INTENT | test_phase_h_h4c.Issue
    D2 | dispatcher.journal:Journal.issued | _append | ISSUED | test_phase_h_h4c.Issue
    D2 | dispatcher.journal:Journal.handed | _append | HANDED | test_phase_h_h4c.Issue
    D2 | dispatcher.journal:Journal.recover | _append | ABANDONED | test_phase_h_h4c.Issue
    D3 | dispatcher.journal:Journal.close_reading | _append | READING_CLOSED | test_phase_h_h4c.JournalCuts
    D3 D4 D10 | dispatcher.journal:Journal.finished | _append | FINISHED | test_phase_h_h4c.JournalCuts, test_phase_h_h4c.Collection
    D4 | dispatcher.journal:Journal.suspend | _append | SUSPENDED | test_phase_h_h4c.ServeTransitions
    D4 | dispatcher.journal:Journal.resume | _append | RESUMED | test_phase_h_h4c.ServeTransitions
    D4 | dispatcher.journal:Journal.record_read | _append | READ | test_phase_h_h4c.JournalCuts
    D5 | dispatcher.journal:Journal.submitted | _append | REQUEST | test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D5 | dispatcher.journal:Journal.decided | _append | DECIDED | test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D6 | dispatcher.journal:Journal.attempt | _append | ATTEMPT | test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D6 | dispatcher.journal:Journal.exec_intent | _append | EXEC_INTENT | test_phase_h_h4c.Realization
    D6 D7 | dispatcher.journal:Journal.exec_started | _append | EXEC_STARTED | test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D6 D7 | dispatcher.journal:Journal.exec_ended | _append | EXEC_ENDED | test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D7 | dispatcher.journal:Journal.check_intent | _append | CHECK_INTENT | test_phase_h_h4c.Check
    D6 | dispatcher.realize:Executor._keep | create_private | an artifact | test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D6 | dispatcher.realize:Executor.run | .write | the rerun commit (D12), by its writer | test_gate_lift_l5c.FrameExecution.test_each_branch_records_its_tree_frame_and_terms_and_is_admitted
    D7 | dispatcher.checks:CheckExecutor.run | .write | the rerun commit (D12), by its writer | test_phase_h_h4c.Check.test_check
    D6 D7 D9 | dispatcher.runner:Workspaces.materialize | _directory, os.mkdir x2 | a run's workspace | test_phase_h_h4c.Handoff, test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D6 D7 D9 | dispatcher.runner:_write | os.mkdir x2, os.open, write_all, os.fchmod, os.symlink | what the workspace \
        holds | test_phase_h_h4c.Handoff, test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D6 D7 | dispatcher.runner:Workspaces.remove | _directory, shutil.rmtree | the workspace, removed | test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D6 D7 | dispatcher.runner:_rmtree_collecting | shutil.rmtree x2, value shutil.rmtree | a folder removed; the \
        value is asked for its signature | test_phase_h_h4c.Handoff.test_failed_materialization_removes_its_workspace
    D6 D7 | dispatcher.runner:Workspaces.surviving_outputs | _directory | nothing: the folder is opened | -
    D6 D7 | dispatcher.runner:Workspaces._tree | _directory | nothing: the folder is opened | -
    D6 D7 | dispatcher.runner:Sandbox._out | _directory, os.mkdir | the outputs' folder | test_phase_h_h4c.Realization, test_phase_h_h4c.Check
    D6 D7 | dispatcher.runner:Sandbox.execute | os.open, .write | input.json | test_phase_h_h4c.Check
    D8 | dispatcher.runner:Sandbox | value subprocess.Popen | the sandboxed process, which its caller may replace | test_phase_h_h4c.SandboxDeath.test_live_sandbox_dies_with_dispatcher
    D9 D10 | dispatcher.collection:Collector.handoff | create_private | the binding | test_phase_h_h4c.Handoff
    D10 | dispatcher.collection:Collector.collect | create_private | the completion | test_phase_h_h4c.Collection
    D11 | dispatcher.leases:Leases._append | append_line | a lease's line | test_phase_h_h4c.JournalCuts
    D11 | dispatcher.leases:Leases.acquire | _append | ACQUIRED | test_phase_h_h4c.JournalCuts
    D11 | dispatcher.leases:Leases.release | _append | RELEASED | test_phase_h_h4c.JournalCuts
    D12 | dispatcher.effects:IntegrationCommitWriter.write | git hash-object, git update-ref | a commit and its \
        isolated ref | test_phase_h_h4c.RerunWriter, test_phase_h_h4c.Check
    D12 | interface.envelope:publish | git hash-object, git mktree, git commit-tree, git update-ref | the envelope's \
        commit and ref | test_phase_h_h4c.GitEnvelope
    - | ledger.append:_git | git ? | starts Git: the subcommand is its caller's | EntryAlone
    - | ledger.append:_product_git | git ? | starts Git: its callers only read | -
    - | ledger.read:_git | git ? | starts Git: its callers only read | -
    - | ledger.read:_WitnessProcess | git ? | starts Git: the subcommand is its caller's | test_phase_h_h4b2.GitEntry
    - | ledger.read:witness_git | _WitnessProcess, .write | starts Git, and feeds its pipe | test_phase_h_h4b2.GitEntry
    - | ledger.read:witness_tip | git ? | only reads: show-ref | -
    - | ledger.read:_WitnessProcess._exchange | os.write | a pipe | -
    - | ledger.read:_Objects | _WitnessProcess | only reads: cat-file | -
    - | ledger.read:_Objects.read | .write, .flush | a pipe | -
    - | ledger.read:_Objects._read_bounded | .write | a pipe | -
    - | content.git:_git | git ? | starts Git: its callers only read | -
    - | content.git:TreeReader._read | .write, .flush | a pipe | -
    - | content.git:TreeReader._auxiliaries | process ? x2 | only reads: cat-file | -
    - | content.git:TreeReader._exchange | .write, .flush | a pipe | -
    - | admission.publish:_git | git ? | starts Git: the subcommand is its caller's | test_phase_h_h4c.Integration, test_phase_h_h4c.Fence, test_phase_h_h4c.Collection
    - | dispatcher.effects:_git | git ? | starts Git: the subcommand is its caller's | test_phase_h_h4c.RerunWriter, test_phase_h_h4c.Check
    - | interface.envelope:_git | git ? | starts Git: the subcommand is its caller's | test_phase_h_h4c.GitEnvelope
    - | dispatcher.home:DispatcherHome.read_private | _directory, _open | nothing: a file is read | -
    - | dispatcher.runner:bubblewrap_version | process dpkg-query | only reads | -
    - | interface.mcp:serve | .write, .flush | the caller's output stream | -
    - | interface.mcp:call | .open ? | an obligation is opened, not a file | -
    - | interface.commands:make_commands | .open ? | an obligation is opened, not a file | -
    """)
