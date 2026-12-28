"""Phase H step H6, parts H6a to H6c (plan §3.5): the harness of the hostile environment. Every Git process SSDS starts
outside Core has one environment and one option list, and a scratch writer's repository keeps every write out of the
governed product repository (H6R1 to H6R3). ``CLAIMS`` maps each row of H6R8 to its tests; a test whose name says
``no_defence`` records what happens today, so that a change is noticed.

The vectors run at the real owners, on throwaway repositories and ledgers. Where a runner's environment changed, the
test first shows, under the former one kept literally here, the effect the runner had; a case without such an effect
says so.
"""

from __future__ import annotations

import contextlib
import errno
import hashlib
import importlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zlib
from functools import partial
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

import ssds
from ssds import cli
from ssds.admission import publish
from ssds.admission.engine import Admission, AdmissionHalted, Source
from ssds.admission.genesis import AdmissionHome, GenesisRefused, admit_genesis, prepare_genesis
from ssds.admission.request import request_id
from ssds.cli import HomeAccess
from ssds.content import Entry, GitReadError, Tree, TreeReader, UnrepresentablePath, ignored, read_tree
from ssds.content import git as content_git
from ssds.core import git as core_git
from ssds.core.api.v1 import canonical_json
from ssds.derivation import IntegrationCommit, Undecidable
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.publication import OVERTAKEN, PENDING, PUBLISHED
from ssds.dispatcher import effects
from ssds.dispatcher.home import DispatcherHome
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.runner import MaterializeRefused
from ssds.interface import envelope
from ssds.interface.operations import qualified
from ssds.ledger import append, qualification
from ssds.ledger.qualification import FileWitness, Home, HomeRefused
from ssds.ledger.read import HARDENED, git_environment, read_chain

from . import test_admission_genesis as genesis_fixture
from . import test_gate_lift_l7c as l7c
from . import test_gate_lift_l8l_admission as l8l
from . import test_phase_f_step9f_i as workspaces
from . import test_phase_h_h1b as h1b
from . import test_phase_h_h1c as h1c
from ._fixtures import commit, git, init_repo, record, sshsig
from .test_admission_genesis import GenesisFixture

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
with mock.patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    clone_boundary, pilot_replay, shadow_boundary, shadow_genesis = map(
        importlib.import_module, ("clone_boundary", "pilot_replay", "shadow_boundary", "shadow_genesis"))

MISSING = "3" * 40
TASK = "t"
RUN = envelope.RUN_REF + TASK
BINDING = {"envelope": {"task_id": TASK}, "signature": "s"}


def loose(kind: str, body: bytes) -> tuple[str, bytes]:
    data = f"{kind} {len(body)}".encode() + b"\0" + body
    return hashlib.sha1(data).hexdigest(), data


def merge_spec() -> IntegrationCommit:
    blob, blob_data = loose("blob", b"new\n")
    tree, tree_data = loose("tree", b"100644 f\0" + bytes.fromhex(blob))
    made, made_data = loose("commit", f"tree {tree}\nauthor a <a> 0 +0000\ncommitter a <a> 0 +0000\n\nm\n".encode())
    return IntegrationCommit(branch="merge", commit=made, parents=(), tree=tree, message="",
                             objects={blob: blob_data, tree: tree_data, made: made_data})


SPEC = merge_spec()
SPEC_BLOB = next(iter(SPEC.objects))


def send(scratch: Path, product: Path) -> str:
    return envelope.publish(scratch, product, BINDING, b"brief")


def materialize(scratch: Path, product: Path) -> str | None:
    return publish.Publisher(scratch, "refs/heads/main", governed_product=product).materialize(
        SPEC, "integration/" + "b" * 64)


def move(ref: str, scratch: Path, product: Path) -> bool:
    """The publisher's other write, of ``ref``, from the product's commit to the scratch's own."""

    old, new = (git(repo, "rev-parse", "HEAD") for repo in (product, scratch))
    git(scratch, "fetch", "--quiet", str(product), old)
    return publish.Publisher(scratch, ref, governed_product=product).compare_and_swap(1, old, new)


def rerun(scratch: Path, product: Path) -> str | None:
    return effects.IntegrationCommitWriter(scratch, governed_product=product).write(SPEC, "sha256:" + "a" * 64)


#: The three scratch writers: the module, one write, and its own refusal.
WRITERS = {"envelope": (envelope, send, envelope.TransportRefused),
           "publisher": (publish, materialize, publish.PublishRefused),
           "rerun": (effects, rerun, effects.CommitWriteRefused)}

# -- the runners' former environments and options, literally ----------------------------------------------------------


def former_envelope_environment(extra=None) -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | dict(extra or {})


def former_writer_environment(extra=None) -> dict[str, str]:
    return {**{k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT")}, "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}


HOOKS_ONLY = ["-c", "core.hooksPath=/dev/null"]
FORMER = {envelope: (HOOKS_ONLY, former_envelope_environment),
          publish: ([*HOOKS_ONLY, "-c", "core.useReplaceRefs=false"], former_writer_environment),
          effects: ([*HOOKS_ONLY, "-c", "core.useReplaceRefs=false"], former_writer_environment)}


@contextlib.contextmanager
def formerly(module):
    options, environment = FORMER[module]
    with mock.patch.object(module, "HARDENED", options), mock.patch.object(module, "git_environment", environment):
        yield


class Repositories(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.product = init_repo(self.root / "product")
        (self.product / "a.txt").write_text("a\n")
        self.head = commit(self.product, "product")
        self.made = 0

    def scratch(self) -> Path:
        self.made += 1
        repo = init_repo(self.root / f"scratch{self.made}")
        (repo / "s.txt").write_text("s\n")
        commit(repo, "scratch")
        return repo

    def program(self, name: str, tail: str = "") -> Path:
        """A program that leaves ``ran-<name>`` when it runs."""

        path = self.root / f"{name}.sh"
        path.write_text(f"#!/bin/sh\ntouch '{self.root}/ran-{name}'\n{tail}")
        path.chmod(0o755)
        return path

    def left(self) -> list[str]:
        """What the vectors wrote since the last call."""

        found = [p for p in self.root.iterdir() if p.name.startswith(("ran-", "trace"))]
        for path in found:
            path.unlink()
        return sorted(p.name for p in found)

    @contextlib.contextmanager
    def home(self, configuration: str = "", **variables: str):
        """The operator's environment, with this ``~/.gitconfig`` and no other Git variable than ``variables``."""

        folder = Path(tempfile.mkdtemp(dir=self.root))
        (folder / ".gitconfig").write_text(configuration)
        plain = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "XDG_"))}
        with mock.patch.dict(os.environ, {**plain, "HOME": str(folder), **variables}, clear=True):
            yield


class HostileConfiguration(Repositories):
    """H6R1, Q-H1: the operator's own Git configuration and variables reach no runner."""

    def hostile(self):
        hooks = self.root / "hooks"
        hooks.mkdir(exist_ok=True)
        shutil.copy(self.program("hook"), hooks / "reference-transaction")
        return self.home(f"[core]\n\thooksPath = {hooks}\n[i18n]\n\tcommitEncoding = latin1\n"
                         f"[trace2]\n\teventTarget = {self.root}/trace2\n", GIT_TRACE=str(self.root / "trace"))

    def test_the_envelope_writes_the_same_commit_and_nothing_else(self) -> None:
        with self.home():
            honest = send(self.scratch(), self.product)
        with self.hostile(), formerly(envelope):
            self.assertNotEqual(send(self.scratch(), self.product), honest, "control: the commit's bytes change")
        self.assertEqual(self.left(), ["trace2"], "control: a file appears; the hook stayed silent")
        scratch = self.scratch()
        with self.hostile():
            self.assertEqual(send(scratch, self.product), honest)
            self.assertIsNone(envelope.fetch(scratch, self.product, TASK), "no result yet")
        self.assertEqual(self.left(), [])

    def test_a_run_ref_is_named_without_a_trace(self) -> None:
        with self.hostile(), mock.patch.object(envelope, "HARDENED", []), \
                mock.patch.object(envelope, "git_environment", lambda: dict(os.environ)):
            envelope.run_ref(TASK)
        self.assertEqual(self.left(), ["trace", "trace2"], "control")
        with self.hostile():
            self.assertEqual(envelope.run_ref(TASK), RUN)
        self.assertEqual(self.left(), [])

    def test_the_publisher_and_the_rerun_writer(self) -> None:
        """A functional case: they never had such an effect."""

        for name in ("publisher", "rerun"):
            with self.subTest(writer=name), self.hostile():
                self.assertEqual(WRITERS[name][1](self.scratch(), self.product), SPEC.commit)
        self.assertEqual(self.left(), [])

    def test_the_ledgers_import_asks_no_program_for_an_alternates_refs(self) -> None:
        ledger, real = self.root / "ledger.git", append._git
        git(self.root, "clone", "--quiet", "--bare", "--shared", str(self.scratch()), str(ledger))
        git(ledger, "config", "core.alternateRefsCommand", str(self.program("alternate")))

        def without(repo, args, *more, **options):
            return real(repo, ["gc.auto=0" if a == "core.alternateRefsCommand=:" else a for a in args], *more, **options)

        append._fetch_product(ledger, self.product, [self.head])
        self.assertEqual((git(ledger, "cat-file", "-t", self.head), self.left()), ("commit", []))
        with mock.patch.object(append, "_git", without):
            append._fetch_product(ledger, self.product, [self.head])
        self.assertEqual(self.left(), ["ran-alternate"], "control")


class PartialClone(Repositories):
    """H6R1: a repository configured as a partial clone names a program that Git would run for a missing object."""

    def partial(self, repo: Path, *, allowed: bool = False) -> Path:
        run = self.program("promisor", 'exec "$@"\n')
        for key, value in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"),
                           ("remote.origin.promisor", "true"), ("remote.origin.url", f"file://{self.product}"),
                           ("remote.origin.uploadpack", f"{run} git-upload-pack"),
                           *((("protocol.file.allow", "always"),) if allowed else ())):
            git(repo, "config", key, value)
        return repo

    def test_the_writers_write_and_run_nothing(self) -> None:
        for name in ("publisher", "rerun"):
            module, write, _ = WRITERS[name]
            with self.subTest(writer=name), formerly(module):
                self.assertEqual(write(self.partial(self.scratch()), self.product), SPEC.commit)
            self.assertEqual(self.left(), ["ran-promisor"], "control")
        for allowed in (False, True):
            for name, (_, write, _) in WRITERS.items():  # the envelope's never ran it
                with self.subTest(writer=name, allowed=allowed):
                    scratch = self.partial(self.scratch(), allowed=allowed)
                    written = write(scratch, self.product)
                    self.assertEqual(git(scratch, "cat-file", "-t", written + "^{tree}"), "tree")
                    self.assertEqual(self.left(), [])

    def test_a_result_whose_tree_is_absent_is_none(self) -> None:
        def answered(allowed: bool) -> Path:
            scratch = self.scratch()
            body = f"tree {MISSING}\nauthor a <a> 0 +0000\ncommitter a <a> 0 +0000\n\nm\n".encode()
            git(scratch, "update-ref", RUN,
                git(scratch, "hash-object", "-w", "-t", "commit", "--stdin", "--literally", data=body))
            return self.partial(scratch, allowed=allowed)

        with formerly(envelope):
            self.assertIsNone(envelope.fetch(answered(False), self.product, TASK))
        self.assertEqual(self.left(), ["ran-promisor"], "control")
        for allowed in (False, True):
            with self.subTest(allowed=allowed):
                self.assertIsNone(envelope.fetch(answered(allowed), self.product, TASK))
                self.assertEqual(self.left(), [])

    def test_the_pilots_scripts(self) -> None:
        for script in (clone_boundary, pilot_replay):
            for allowed in (False, True):
                with self.subTest(script=script.__name__, allowed=allowed):
                    repo = self.partial(self.scratch(), allowed=allowed)
                    former = {k: v for k, v in script.ENV.items() if k != "GIT_ALLOW_PROTOCOL"}
                    with mock.patch.object(script, "ENV", former), self.assertRaises(script.Refused):
                        script.git(repo, "cat-file", "-e", MISSING)
                    self.assertEqual(self.left(), ["ran-promisor"] if allowed else [], "control")
                    with self.assertRaises(script.Refused):
                        script.git(repo, "cat-file", "-e", MISSING)
                    self.assertEqual(self.left(), [])

    def test_the_replays_own_fetch_still_works(self) -> None:
        scratch = self.scratch()
        pilot_replay.git(scratch, "fetch", "--quiet", "--no-tags", "--", str(self.product), f"{self.head}:refs/x",
                         local_fetch=True)
        self.assertEqual(git(scratch, "rev-parse", "refs/x"), self.head)
        with self.assertRaises(pilot_replay.Refused):
            pilot_replay.git(scratch, "fetch", "--quiet", "--", str(self.product), f"{self.head}:refs/y")

    def test_the_shadow_scripts(self) -> None:
        for script, ask, refusal in (
                (shadow_boundary, lambda repo: shadow_boundary.git(repo, "cat-file", "-e", MISSING),
                 subprocess.CalledProcessError),
                (shadow_genesis, lambda repo: shadow_genesis.resolve_commit(repo, MISSING), SystemExit)):
            with self.subTest(script=script.__name__):
                with self.home(), mock.patch.object(script, "HARDENED", []), \
                        mock.patch.object(script, "ENV", dict(os.environ)), self.assertRaises(refusal):
                    ask(self.partial(self.scratch()))
                self.assertEqual(self.left(), ["ran-promisor"], "control")
                for allowed in (False, True):
                    with self.assertRaises(refusal):
                        ask(self.partial(self.scratch(), allowed=allowed))
                    self.assertEqual(self.left(), [])


class ReplaceRefs(Repositories):
    """§8.7: the envelope is evidence at the commit it names, whatever else the agent pushed."""

    def test_a_replace_ref_for_the_result_or_its_commit_changes_no_answer(self) -> None:
        for what in ("result", "commit"):
            with self.subTest(replaced=what):
                scratch = self.scratch()
                send(scratch, self.product)
                agent = init_repo(self.root / f"agent-{what}")
                git(agent, "fetch", "--quiet", str(scratch), f"{RUN}:{RUN}")
                git(agent, "checkout", "--quiet", RUN.removeprefix("refs/heads/"))
                found = {}
                for outcome in ("B", "A"):
                    (agent / "result.json").write_text(json.dumps({"outcome": outcome}))
                    made = commit(agent, outcome)
                    found[outcome] = (made, git(agent, "rev-parse", "HEAD:result.json"))
                index = 0 if what == "commit" else 1
                git(agent, "update-ref", "refs/replace/" + found["A"][index], found["B"][index])
                git(agent, "push", "--quiet", str(scratch), f"{found['A'][0]}:{RUN}", "refs/replace/*:refs/replace/*")
                with formerly(envelope):
                    self.assertEqual(envelope.fetch(scratch, self.product, TASK),
                                     {"commit": found["A"][0], "result": {"outcome": "B"}}, "control")
                self.assertEqual(envelope.fetch(scratch, self.product, TASK),
                                 {"commit": found["A"][0], "result": {"outcome": "A"}})


# -- H6R3: the scratch writers' containment ---------------------------------------------------------------------------


def asked(repo: Path, *args: str) -> Path:
    return Path(git(repo, "rev-parse", "--path-format=absolute", *args)).resolve()


def former_envelope_guard(scratch: Path, product: Path) -> str | None:
    common = asked(scratch, "--git-common-dir")
    return "refused" if common == asked(product, "--git-common-dir") \
        or common.is_relative_to(asked(product, "--show-toplevel")) else None


def former_writer_guard(ref: str, scratch: Path, product: Path) -> str | None:
    roots = asked(product, "--git-common-dir"), asked(product, "--show-toplevel")
    paths = [asked(scratch, "--git-common-dir"),
             *(asked(scratch, "--git-path", name) for name in ("objects", ref, "logs/" + ref))]
    return "refused" if any(path.is_relative_to(root) for path in paths for root in roots) else None


FORMER_GUARDS = {"envelope": former_envelope_guard,
                 "publisher": partial(former_writer_guard, "refs/ssds/integration/" + "b" * 64),
                 "rerun": partial(former_writer_guard, "refs/ssds/integration/" + "a" * 64)}


def state(root: Path) -> dict[str, object]:
    """Every entry below ``root``: a file's bytes, a link's target, a folder."""

    found: dict[str, object] = {}
    for folder, folders, files in os.walk(root):
        for path in (Path(folder, name) for name in (*folders, *files)):
            found[str(path)] = os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None
    return found


class Containment(Repositories):
    """F70, R64, SD-59 (1): nothing a scratch writer writes reaches the product, and a link never decides it."""

    def link(self, at: Path, to: Path) -> None:
        to.mkdir(parents=True, exist_ok=True)
        at.parent.mkdir(parents=True, exist_ok=True)
        if at.exists():
            at.rename(tempfile.mkdtemp(dir=self.root) + "/aside")
        at.symlink_to(to)

    def linked(self, name: str):
        """The scratch's Git folder ``name`` is a link to the product's."""

        def make(scratch: Path) -> Path:
            self.link(scratch / ".git" / name, self.product / ".git" / name)
            return scratch
        return make

    def one_store(self, scratch: Path) -> Path:
        store = self.root / "store"
        (self.product / ".git/objects").rename(store)
        self.link(self.product / ".git/objects", store)
        self.link(scratch / ".git/objects", store)
        return scratch

    def store_in_the_scratch(self, scratch: Path) -> Path:
        shutil.copytree(self.product / ".git/objects", scratch / ".git/objects", dirs_exist_ok=True)
        self.link(self.product / ".git/objects", scratch / ".git/objects")
        return scratch

    def worktree_log(self, scratch: Path) -> Path:
        git(scratch, "worktree", "add", "--quiet", "--detach", str(self.root / "linked"))
        own = scratch / ".git/worktrees/linked"
        (own / "HEAD").write_text(f"ref: {RUN}\n")
        self.link(own / "logs", self.product / "log")
        (self.product / "log/HEAD").write_text("")
        return self.root / "linked"

    def other_common_directory(self, scratch: Path) -> Path:
        git(scratch, "config", "core.bare", "true")
        git(scratch, "config", "core.logAllRefUpdates", "always")
        odd = self.product / "odd"
        (odd / "logs").mkdir(parents=True)
        (odd / "commondir").write_text(str(scratch / ".git"))
        (odd / "HEAD").write_text(f"ref: {RUN}\n")
        (odd / "logs/HEAD").write_text("")
        return odd

    def nested(self, scratch: Path) -> Path:
        repo = init_repo(self.product / "nested")
        commit(repo, "nested")
        return repo

    def products_worktree(self, scratch: Path) -> Path:
        git(self.product, "worktree", "add", "--quiet", "--detach", str(self.root / "product-worktree"))
        return self.root / "product-worktree"

    def unlistable(self, scratch: Path) -> Path:
        folder = scratch / ".git/objects/aa"
        folder.mkdir(exist_ok=True)
        folder.chmod(0o300)
        self.addCleanup(folder.chmod, 0o700)
        if os.access(folder, os.R_OK):
            self.skipTest("this account lists every folder")
        return scratch

    def harmful(self) -> dict:
        return {"objects": self.linked("objects"), "one fan-out directory": self.linked("objects/" + SPEC_BLOB[:2]),
                "refs": self.linked("refs"), "the run ref's folder": self.linked("refs/heads/ssds"),
                "the isolated refs' folder": self.linked("refs/ssds"), "logs": self.linked("logs"),
                "the run ref's log": self.linked("logs/refs/heads/ssds"), "a worktree's logs": self.worktree_log,
                "the whole Git directory": self.linked(""), "one outside store": self.one_store,
                "the product's store in the scratch": self.store_in_the_scratch,
                "another common directory": self.other_common_directory, "nested in the product": self.nested,
                "a worktree of the product": self.products_worktree, "a folder that cannot be listed": self.unlistable}

    def each(self, cases: dict):
        """Each case on a product and a scratch of its own."""

        for name, make in cases.items():
            with self.subTest(case=name):
                Repositories.setUp(self)
                yield name, make(self.scratch())

    def test_what_could_reach_the_product_is_refused_before_any_write(self) -> None:
        for _, scratch in self.each(self.harmful()):
            before = state(self.root)
            for name, (_, write, refusal) in WRITERS.items():
                with self.subTest(writer=name):
                    with self.assertRaisesRegex(refusal, "governed product repository"):
                        write(scratch, self.product)
                    self.assertEqual(state(self.root), before, "nothing is written anywhere")

    def test_the_former_guards_let_these_writes_through(self) -> None:
        """The control: the product, or the store it shares, changes."""

        cases = self.harmful()
        inside = ("one outside store", "one fan-out directory")
        reached = {"envelope": ("objects", "the run ref's folder", "the run ref's log", "a worktree's logs",
                                "the product's store in the scratch", "another common directory", "one outside store"),
                   "publisher": inside, "rerun": inside}
        for name, names in reached.items():
            module, write, _ = WRITERS[name]
            for case, scratch in self.each({n: cases[n] for n in names}):
                def held() -> dict:
                    return {str(p): state(p) for p in (self.product, asked(self.product, "--git-path", "objects"))}
                before = held()
                with mock.patch.object(module, "scratch_refusal", FORMER_GUARDS[name]):
                    write(scratch, self.product)
                self.assertNotEqual(held(), before, f"{name}: {case}")

    def test_a_worktrees_own_refs_are_places_too(self) -> None:
        """``refs/bisect`` and ``refs/worktree`` lie in the worktree's own Git directory."""

        for own in ("refs/bisect", "refs/worktree"):
            with self.subTest(refs=own):
                Repositories.setUp(self)
                scratch = self.scratch()
                writer = self.anothers_worktree(scratch)
                self.link(scratch / ".git/worktrees/linked" / own, self.product / ".git/refs/heads")
                before = state(self.product)
                with self.assertRaisesRegex(publish.PublishRefused, f"{own} is a symbolic link"):
                    move(own + "/main", writer, self.product)
                self.assertEqual(state(self.product), before)
                with mock.patch.object(publish, "scratch_refusal", lambda *_: None):
                    self.assertTrue(move(own + "/main", writer, self.product), "control")
                self.assertNotEqual(state(self.product), before, "control: the product's own branch moved")

    def test_no_ref_is_written_outside_refs(self) -> None:
        """Git would make ``foo/main`` beside ``refs``, through a link there or in another worktree's folder."""

        scratch = self.scratch()
        self.link(scratch / ".git/foo", self.product / ".git/refs/heads")
        before = state(self.product)
        for ref in ("foo/main", "worktrees/linked/refs/bisect/main", "ORIG_HEAD"):
            with self.subTest(ref=ref), self.assertRaisesRegex(publish.PublishRefused, "lies under refs/"):
                move(ref, scratch, self.product)
        self.assertEqual(state(self.product), before)

    def test_a_run_ref_is_never_followed(self) -> None:
        """A symbolic ref is a regular file, so the walk lets it pass."""

        scratch = self.scratch()
        self.link(scratch / ".git/foo", self.product / ".git/refs/heads")
        (scratch / ".git" / RUN).parent.mkdir(parents=True)
        (scratch / ".git" / RUN).write_text("ref: foo/new\n")
        before = state(self.product)
        made = send(scratch, self.product)
        self.assertEqual((git(scratch, "rev-parse", RUN), state(self.product)), (made, before))
        with self.assertRaisesRegex(envelope.TransportRefused, "already exists"):
            send(scratch, self.product)

    def test_a_repository_that_is_none_is_refused(self) -> None:
        plain = self.root / "plain"
        plain.mkdir()
        for name, (_, write, refusal) in WRITERS.items():
            with self.subTest(writer=name):
                with self.assertRaisesRegex(refusal, f"{plain}: no Git repository"):
                    write(plain, self.product)
                with self.assertRaisesRegex(refusal, f"{plain}: no Git repository"):
                    write(self.scratch(), plain)

    def test_a_question_git_does_not_answer_halts_the_publisher(self) -> None:
        """R101, §22.4: a Git process that does not complete is an operational failure, never a refusal."""

        scratch = self.scratch()
        for failure in (subprocess.TimeoutExpired("git", 60), FileNotFoundError("git")):
            with self.subTest(failure=type(failure).__name__), \
                    mock.patch("ssds.ledger.qualification.subprocess.run", side_effect=failure), \
                    self.assertRaises(publish.PublicationFailed):
                materialize(scratch, self.product)

    def test_a_folder_that_ends_while_it_is_looked_at_refuses_nothing(self) -> None:
        """An agent's push makes and removes its own folder under ``objects``; the walk may meet it between the two."""

        scratch, scan, met = self.scratch(), os.scandir, []
        passing = scratch / ".git/objects/incoming-1"
        passing.mkdir()

        def scandir(folder):
            if Path(folder) == passing:
                passing.rmdir()
                met.append(folder)
            return scan(folder)

        with mock.patch("ssds.ledger.qualification.os.scandir", scandir):
            self.assertIsNone(qualification.scratch_refusal(scratch, self.product))
        self.assertEqual(met, [passing])

    # -- what stays allowed ------------------------------------------------------------------------------------------

    def cloned(self, how: str):
        def make(scratch: Path) -> Path:
            git(self.root, "clone", "--quiet", how, str(self.product), str(self.root / "clone"))
            return self.root / "clone"
        return make

    def linked_file(self, name: str):
        def make(scratch: Path) -> Path:
            outside, at = self.root / "outside", scratch / ".git" / name
            outside.write_text("#!/bin/sh\n")
            at.parent.mkdir(parents=True, exist_ok=True)
            at.unlink(missing_ok=True)
            at.symlink_to(outside)
            return scratch
        return make

    def linked_head(self, scratch: Path) -> Path:
        git(scratch, "config", "core.preferSymlinkRefs", "true")
        git(scratch, "checkout", "--quiet", "-b", "x")
        self.assertTrue((scratch / ".git/HEAD").is_symlink())
        return scratch

    def anothers_worktree(self, scratch: Path) -> Path:
        git(scratch, "worktree", "add", "--quiet", "--detach", str(self.root / "linked"))
        return self.root / "linked"

    def test_ordinary_layouts_are_accepted_and_the_product_keeps_its_bytes(self) -> None:
        """Bytes, not times: Git refreshes the time of an object it already has."""

        for _, scratch in self.each({
                "a local clone": self.cloned("--local"), "a shared clone": self.cloned("--shared"),
                "a linked hook": self.linked_file("hooks/pre-commit"),
                "a submodule's linked hook": self.linked_file("modules/m/hooks/pre-commit"),
                "a linked exclude file": self.linked_file("info/exclude"), "a linked HEAD": self.linked_head,
                "another repository's worktree": self.anothers_worktree}):
            before = state(self.product)
            for name, (_, write, _) in WRITERS.items():
                with self.subTest(writer=name):
                    self.assertEqual(git(scratch, "cat-file", "-t", write(scratch, self.product)), "commit")
            self.assertEqual(state(self.product), before)


# -- C-H6: the inventory ----------------------------------------------------------------------------------------------


SOURCE = Path(ssds.__file__).resolve().parent
#: Every function outside Core that starts a Git process.
RUNNERS = {("ledger.read", "_git"), ("ledger.read", "__init__"), ("ledger.append", "_git"),
           ("ledger.append", "_product_git"), ("ledger.qualification", "git_place"), ("content.git", "_git"),
           ("content.git", "is_ancestor"), ("content.git", "branch_head"), ("content.git", "parents"),
           ("content.git", "_start"), ("content.git", "_auxiliaries"), ("admission.publish", "_git"),
           ("dispatcher.effects", "_git"), ("interface.envelope", "_git"), ("interface.envelope", "run_ref")}


def pairs(options: list[str]) -> list[tuple[str, str]]:
    return sorted(zip(options[::2], options[1::2], strict=True))


def parsed(argv: list[str]) -> tuple[list[tuple[str, str]], str]:
    """The ``-c`` options of a Git command, and its subcommand."""

    options, rest = [], list(argv[1:])
    while rest[0] in ("-c", "-C"):
        options += [(rest[0], rest[1])] if rest[0] == "-c" else []
        del rest[:2]
    return sorted(options), rest[0]


def extras(runner: tuple[str, str], subcommand: str, argv: list[str]) -> tuple[list[str], dict[str, str]]:
    """The named extras of ``runner``: options and variables."""

    if runner == ("ledger.append", "_git"):
        if subcommand == "fetch":
            return ([*append._DURABLE, "-c", "protocol.file.allow=always", "-c", "gc.auto=0", "-c",
                     "maintenance.auto=false", "-c", "core.alternateRefsCommand=:"], {"GIT_ALLOW_PROTOCOL": "file"})
        return append._DURABLE, append._FIXED_IDENTITY if subcommand == "commit-tree" else {}
    if runner in {("content.git", "_start"), ("content.git", "_auxiliaries")} or \
            runner == ("content.git", "_git") and "-l" in argv:  # the persistent reader's own listing
        return content_git._PINNED, {}
    return [], envelope._IDENTITY if runner == ("interface.envelope", "_git") else {}


class Inventory(GenesisFixture):
    @contextlib.contextmanager
    def starts(self):
        """Every Git process the program starts, seen where any start must pass: ``Popen``'s constructor."""

        found, real = [], subprocess.Popen.__init__

        def started(process, args, *rest, **options):
            frame = sys._getframe(1)
            while frame.f_code.co_filename == subprocess.__file__:
                frame = frame.f_back
            path = Path(frame.f_code.co_filename).resolve()
            if path.is_relative_to(SOURCE) and not path.is_relative_to(SOURCE / "core") \
                    and os.path.basename(args[0]) == "git":
                module = ".".join(path.relative_to(SOURCE).with_suffix("").parts)
                found.append(((module, frame.f_code.co_name), list(args), options.get("env")))
            real(process, args, *rest, **options)

        with mock.patch.object(subprocess.Popen, "__init__", started):
            yield found

    def fixture(self, case: type[unittest.TestCase]):
        made = case()
        made.setUp()
        self.addCleanup(made.doCleanups)
        return made

    def test_every_git_process_has_the_one_environment(self) -> None:
        with self.starts() as found:
            prepared = prepare_genesis(self.spec(), self.home, self.trees)
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
            (self.product / "guide.md").write_text("moved\n")
            commit(self.product, "moved")
            with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
                self.assertTrue(cli.Composition("demo", self.product).serve("main")["absorbed"])

            collection = self.fixture(l8l.DispatcherCollection)

            def dispatcher(*args, status=0):  # its own command line, in this process
                with mock.patch.object(cli, "ssds_home", lambda: collection.home.root):
                    result = CliRunner().invoke(cli.app, [
                        "dispatcher", "serve", "--ledger", "demo", "--repository", str(collection.product),
                        "--observed-ref", "integration", "--governed-repository", str(collection.governed), *args])
                self.assertEqual(result.exit_code, status, result.output)
                return json.loads(result.output)

            collection.dispatcher_cli = dispatcher
            collection.test_serve_handoff_and_collection_with_signed_candidate()

            scratch = init_repo(self.root / "scratch")
            for _, write, _ in WRITERS.values():
                write(scratch, self.product)
            self.assertIsNone(envelope.fetch(scratch, self.product, TASK))

            restores = self.fixture(h1c.Restores)
            ledger = restores.ledger()
            source, head, tip = restores.rewound(ledger, "clone")
            ledger.admission().restore(Source(source, head))
            self.assertEqual(ledger.ref, tip)
        self.assertEqual({runner for runner, _, _ in found}, RUNNERS)
        for runner, argv, environment in found:
            options, subcommand = parsed(argv)
            more, variables = extras(runner, subcommand, argv)
            self.assertEqual(options, sorted(pairs(HARDENED) + pairs(more)), (runner, argv))
            self.assertEqual(environment, git_environment(variables), (runner, argv))

    def test_the_copies_hold_the_same_values(self) -> None:
        """``content`` may not import the ledger, and the pilot's sensor reads without the program."""

        self.assertEqual(pairs(content_git._NO_REPLACE), pairs(HARDENED))
        self.assertEqual(content_git._environment(), git_environment())
        self.assertEqual(pairs(clone_boundary.HARDENED), pairs(HARDENED))
        self.assertEqual(clone_boundary.ENV, git_environment({"GIT_OPTIONAL_LOCKS": "0"}))


class ShadowScripts(Repositories):
    def test_a_commit_is_resolved_in_the_named_repository(self) -> None:
        other = self.scratch()
        with self.home(GIT_DIR=str(other / ".git")):
            with mock.patch.object(shadow_genesis, "HARDENED", []), \
                    mock.patch.object(shadow_genesis, "ENV", dict(os.environ)):
                control = shadow_genesis.resolve_commit(self.product, "HEAD")
            resolved = shadow_genesis.resolve_commit(self.product, "HEAD")
        self.assertEqual((control, resolved), (git(other, "rev-parse", "HEAD"), self.head))

    def test_a_users_fsmonitor_does_not_run(self) -> None:
        with self.home(f"[core]\n\tfsmonitor = {self.program('fsmonitor')}\n"):
            former = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "LC_ALL": "C"}
            with mock.patch.object(shadow_boundary, "HARDENED", []), mock.patch.object(shadow_boundary, "ENV", former):
                shadow_boundary.git(self.product, "status", "--porcelain")
            self.assertEqual(self.left(), ["ran-fsmonitor"], "control")
            shadow_boundary.git(self.product, "status", "--porcelain")
        self.assertEqual(self.left(), [])


class NoDefence(Repositories):
    """Disclosed (Q-H1): what happens today, recorded so that a change is noticed."""

    def test_cores_runner_honours_the_users_configuration(self) -> None:
        with self.home(f"[trace2]\n\teventTarget = {self.root}/trace2\n"):
            core_git.run_git(self.product, ["rev-parse", "HEAD"])
        self.assertEqual(self.left(), ["trace2"])


# -- H6b: the local host (readings H6R4 to H6R6 and H6R8) --------------------------------------------------------------


def mode(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


class OneLedger(h1b.Fixture):
    """The ledger ``demo`` after its genesis, with its home and its witness as production places them."""

    def setUp(self) -> None:
        super().setUp()
        self.root = self.root.resolve()
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.state = self.home.root / "state/demo"

    def change(self, text: str = "moved\n") -> str:
        (self.product / "guide.md").write_text(text)
        return commit(self.product, "moved")

    def admission(self) -> Admission:
        return Admission(self.home, "demo", self.trees, product=self.product)

    def absorb(self, head: str) -> None:
        admission = self.admission()
        admission.absorb(list(admission.chain().entries), head)

    def read(self) -> tuple[str, int | None]:
        held = qualified(HomeAccess(Home(self.home.root), "demo"))[-1]
        return held.state, held.head

    def entries(self) -> int:
        return len(read_chain(self.home.ledger_repository("demo"), "demo").entries)

    def held(self) -> set[int]:
        return {c.position for c in FileWitness(self.home.witness_root).read("demo")}

    def forge(self, oid: str, old: bytes, new: bytes):
        """Give the product's loose object ``oid`` other bytes under its name; the value puts the honest ones back."""

        path = self.product / ".git/objects" / oid[:2] / oid[2:]
        honest = path.read_bytes()
        data = zlib.decompress(honest)
        self.assertEqual((data.count(old), len(old)), (1, len(new)))
        path.chmod(0o644)
        path.write_bytes(zlib.compress(data.replace(old, new)))
        return partial(path.write_bytes, honest)


class WriteAccess(OneLedger):
    """Q-H1, §23.4: who can write the home is out of model; what a witness still holds is detected."""

    def copied(self) -> Path:
        shutil.copytree(self.home.root, self.root / "copy")
        return self.root / "copy"

    def put_back(self, copy: Path, name: str = "") -> None:
        shutil.rmtree(self.home.root / name)
        shutil.copytree(copy / name, self.home.root / name)

    def test_no_defence_the_whole_home_put_back_is_not_detected(self) -> None:
        copy = self.copied()
        self.absorb(self.change())
        self.assertEqual(self.read(), ("QUALIFIED", 1))
        self.put_back(copy)
        self.assertEqual(self.read(), ("QUALIFIED", 0))

    def test_a_ledger_put_back_without_its_witness_is_a_rollback(self) -> None:
        copy = self.copied()
        self.absorb(self.change())
        for name, mark in (("ledgers", 1), ("state", 0)):  # the ledger, then the mark too
            with self.subTest(put_back=name):
                self.put_back(copy, name)
                self.assertEqual(self.home.high_water("demo").get().position, mark)
                self.assertEqual((self.held(), self.read()), ({0, 1}, ("ROLLBACK", None)))

    def test_a_home_put_back_alone_is_a_rollback_to_an_outside_witness(self) -> None:
        ledger = self.ledger()
        ledger.read()
        ledger.admit(ledger.redesignation(ledger.witnesses("LOCAL_TRUST", "b")))
        outside = ledger.at("b0")
        self.assertFalse(outside.root.resolve().is_relative_to(self.home.root.resolve()))

        def newest() -> int:
            return max(c.position for c in outside.read(ledger.name))

        copy = self.copied()
        self.put_back(copy)
        self.assertEqual((ledger.read().state, ledger.read().head), ("QUALIFIED", 1), "control: nothing newer exists")
        ledger.ordinary()
        self.assertEqual(newest(), 2)
        self.put_back(copy)
        self.assertEqual(ledger.state(), "ROLLBACK")
        with self.assertRaisesRegex(AdmissionHalted, "ROLLBACK"):
            ledger.ordinary()
        self.assertEqual((len(ledger.chain().entries), newest()), (2, 2))


class BetweenCheckAndUse(OneLedger):
    """H6R4: only who can write the folder that holds a name can put another in its place after a check."""

    def setUp(self) -> None:
        super().setUp()
        self.outside, self.kept = self.root / "outside", self.root / "kept"
        self.outside.mkdir()

    def redirect(self) -> None:
        self.state.rename(self.kept)
        self.state.symlink_to(self.outside)

    def restore(self) -> None:
        self.state.unlink()
        self.kept.rename(self.state)

    def test_no_defence_the_mark_goes_where_a_link_put_there_leads(self) -> None:
        head, real, swapped = self.change(), qualification.publish_private, []

        def publish_private(path: Path, data: bytes) -> None:
            if not swapped:
                self.redirect()
            swapped.append(path)
            real(path, data)

        with mock.patch.object(qualification, "publish_private", publish_private):
            self.absorb(head)
        self.assertEqual(swapped, [self.home.root / "state/demo/high-water.json"])
        self.assertEqual((self.entries(), self.held()), (2, {0, 1}))
        self.assertEqual([p.name for p in self.outside.iterdir()], ["high-water.json"], "written outside the home")
        self.assertEqual(json.loads((self.outside / "high-water.json").read_bytes())["position"], 1)
        with self.assertRaisesRegex(HomeRefused, "state/demo is a symbolic link"):
            self.admission()
        self.restore()
        self.assertEqual(self.home.high_water("demo").get().position, 0)
        self.admission().held_head()
        self.assertEqual((self.read(), self.entries()), (("QUALIFIED", 1), 2))

    def test_the_dispatchers_journal_is_never_reached_through_a_link(self) -> None:
        journal = Journal(Home(self.home.root), "demo")
        journal.finished("before")
        self.redirect()
        with self.assertRaisesRegex(HomeRefused, "state/demo is a symbolic link"):
            Journal(Home(self.home.root), "demo")
        with self.assertRaisesRegex(HomeRefused, "resolves outside"):
            journal.finished("now")
        self.restore()
        walk, swapped = DispatcherHome._directory, []

        def directory(home, parts, create):  # the link appears once the path has been checked
            self.redirect()
            swapped.append(parts)
            return walk(home, parts, create)

        for ask in (lambda: journal.finished("later"), journal.entries):
            with mock.patch.object(DispatcherHome, "_directory", directory), \
                    self.assertRaisesRegex(HomeRefused, "demo under the SSDS home is not a directory of its own"):
                ask()
            self.restore()
        self.assertEqual((swapped, list(self.outside.iterdir())), ([("state", "demo")] * 2, []))
        self.assertEqual([e["task_id"] for e in journal.entries()], ["before"])

    def test_a_history_that_becomes_shallow_before_the_fetch_is_refused(self) -> None:
        self.change("first\n")
        head, shallow = self.change("second\n"), self.product / ".git/shallow"
        real, appeared = subprocess.run, []

        def run(argv, *args, **options):
            if "fetch" in argv:
                shallow.write_text(head + "\n")
                appeared.append(argv)
            return real(argv, *args, **options)

        with mock.patch.object(append.subprocess, "run", run), self.assertRaises(AdmissionHalted) as halted:
            self.absorb(head)
        self.assertEqual((len(appeared), self.entries()), (1, 1))
        self.assertIsInstance(halted.exception.__context__, append.AppendFailed)
        self.assertIn("history is incomplete", str(halted.exception.__context__))
        shallow.unlink()
        self.absorb(head)
        self.assertEqual((self.read(), self.entries()), (("QUALIFIED", 1), 2))
        self.assertEqual(git(self.home.ledger_repository("demo"), "rev-list", head).split(),
                         git(self.product, "rev-list", head).split())


class BetweenCheckAndWrite(Repositories):
    """H6R4, §8.7: the same for a scratch repository and its run ref."""

    def test_no_defence_a_store_replaced_after_the_check(self) -> None:
        for name, (module, write, refusal) in WRITERS.items():
            with self.subTest(writer=name):
                Repositories.setUp(self)
                scratch, real, swapped = self.scratch(), qualification.scratch_refusal, []
                store = self.product / ".git/objects"

                def refused(*repositories: Path) -> str | None:
                    found = real(*repositories)
                    if not swapped:
                        (scratch / ".git/objects").rename(self.root / "aside")
                        (scratch / ".git/objects").symlink_to(store)
                        swapped.append(found)
                    return found

                before = state(store)
                with mock.patch.object(module, "scratch_refusal", refused):
                    made = write(scratch, self.product)
                self.assertEqual(swapped, [None])
                self.assertEqual(git(self.product, "cat-file", "-t", made), "commit", "it landed in the product")
                landed = state(store)
                self.assertGreater(len(landed), len(before))
                with self.assertRaisesRegex(refusal, "governed product repository"):
                    write(scratch, self.product)
                self.assertEqual(state(store), landed)

    def test_a_run_ref_moved_between_the_two_reads_changes_no_answer(self) -> None:
        scratch, made = self.scratch(), {}
        for outcome in "AB":
            blob = git(scratch, "hash-object", "-w", "--stdin", data=json.dumps({"outcome": outcome}).encode())
            tree = git(scratch, "mktree", data=f"100644 blob {blob}\tresult.json\n".encode())
            made[outcome] = git(scratch, "commit-tree", tree, "-m", outcome)
        git(scratch, "update-ref", RUN, made["A"])
        real, moved = envelope._git, []

        def _git(repo, args, *more, **options):
            result = real(repo, args, *more, **options)
            if args[0] == "rev-parse":
                git(scratch, "update-ref", RUN, made["B"])
                moved.append(args)
            return result

        with mock.patch.object(envelope, "_git", _git):
            found = envelope.fetch(scratch, self.product, TASK)
        self.assertEqual((found, len(moved)), ({"commit": made["A"], "result": {"outcome": "A"}}, 1))
        self.assertEqual(git(scratch, "rev-parse", RUN), made["B"])


class Mounts(Repositories):
    """Q-H1: the containment checks resolve paths and compare no mounted folders. No defence."""

    def child(self, source: Path, target: Path, code: str, *args: object) -> str:
        """What ``code`` prints where ``source`` is mounted at ``target`` too; skipped without a namespace."""

        if shutil.which("bwrap") is None or subprocess.run(["bwrap", "--dev-bind", "/", "/", "true"],
                                                           capture_output=True).returncode != 0:
            self.skipTest("unexecuted: no mount namespace can be made here")
        ran = subprocess.run(["bwrap", "--dev-bind", "/", "/", "--bind", str(source), str(target), sys.executable, "-c",
                              code, *map(str, args)], capture_output=True, text=True,
                             env={**os.environ, "PYTHONPATH": str(SOURCE.parent)})
        self.assertEqual(ran.returncode, 0, ran.stderr)
        return ran.stdout.strip()

    def test_no_defence_the_products_store_mounted_over_the_scratchs(self) -> None:
        scratch = self.scratch()
        made = self.child(self.product / ".git/objects", scratch / ".git/objects",
                          "import sys; from pathlib import Path; from ssds.interface import envelope\n"
                          "print(envelope.publish(*map(Path, sys.argv[1:]), "
                          "{'envelope': {'task_id': 't'}, 'signature': 's'}, b'brief'))", scratch, self.product)
        self.assertEqual(git(self.product, "cat-file", "-t", made), "commit", "it landed in the product")

    def test_no_defence_a_home_below_a_mount_of_the_products_folder(self) -> None:
        elsewhere = self.root / "elsewhere"
        for folder in (elsewhere, self.product / "folder/home"):
            folder.mkdir(parents=True)
        code = ("import sys; from pathlib import Path; from ssds.ledger.qualification import Home\n"
                "home = Path(sys.argv[1]); Home(home).check('demo'); print('accepted', home.is_dir())")
        self.assertEqual(self.child(self.product / "folder", elsewhere, code, elsewhere / "home"), "accepted True")


class Permissions(GenesisFixture):
    """H6R6, §26.3: a genesis makes its home private whatever the umask, and changes no home that is there."""

    def test_the_home_is_private_from_its_creation(self) -> None:
        self.addCleanup(os.umask, os.umask(0o022))
        for umask in (0o000, 0o002):
            for there in (False, True):
                with self.subTest(umask=oct(umask), there=there):
                    home = AdmissionHome(self.root / f"home-{umask}-{there}")
                    if there:
                        home.root.mkdir()
                        home.root.chmod(0o775)
                    os.umask(umask)
                    made, real = [], Path.mkdir

                    def mkdir(path, *args, root=home.root, made=made, real=real, **kw):
                        new = not root.exists()
                        real(path, *args, **kw)
                        if new and root.exists():  # its mode at once, not after a later chmod
                            made.append(mode(root))

                    with mock.patch.object(Path, "mkdir", mkdir):
                        prepared = prepare_genesis(self.spec(), home, self.trees)
                    self.assertEqual(made, [] if there else [0o700])
                    self.assertEqual((prepared.problems, mode(home.root)), ((), 0o775 if there else 0o700))
                    admitted = admit_genesis(home, "demo", sshsig(self.private, prepared.message))
                    self.assertEqual((admitted.qualification, mode(home.root)),
                                     ("QUALIFIED", 0o775 if there else 0o700))


class RawTrees:
    """Commits whose trees hold names that no Git command would make, on a product repository."""

    def kinds(self) -> dict[str, tuple[bytes, str]]:
        blob = git(self.product, "hash-object", "-w", "--stdin", data=b"x")
        return {"file": (b"100644", blob), "link": (b"120000", blob), "submodule": (b"160000", MISSING)}

    def tree(self, entries: list[tuple[bytes, bytes, str]]) -> str:
        ordered = sorted(entries, key=lambda e: e[1] + b"/" * (e[0] == b"40000"))
        return git(self.product, "hash-object", "-w", "-t", "tree", "--literally", "--stdin",
                   data=b"".join(mode + b" " + name + b"\0" + bytes.fromhex(oid) for mode, name, oid in ordered))

    def folder(self, *entries: tuple[bytes, bytes, str]) -> tuple[bytes, str]:
        return b"40000", self.tree(list(entries))

    def holding(self, parent: str, names: tuple[bytes, ...], kind: tuple[bytes, str]) -> str:
        """A child of ``parent`` with the baseline's files and one entry more, below the folders ``names[:-1]``."""

        for name in reversed(names[1:]):
            kind = self.folder((kind[0], name, kind[1]))
        listed = [line.split(None, 3) for line in git(self.product, "ls-tree", self.baseline).splitlines()]
        entries = [(mode.lstrip("0").encode(), name.encode(), oid) for mode, _, oid, name in listed]
        return git(self.product, "commit-tree", self.tree([*entries, (kind[0], names[0], kind[1])]), "-p", parent,
                   "-m", "named")

    def with_the_tree_of(self, commit_id: str, parent: str) -> str:
        return git(self.product, "commit-tree", commit_id + "^{tree}", "-p", parent, "-m", "clean")


#: Each way in which §8.6 says that a path is not representable, by the names in its trees. The first of each pair is
#: tracked and governed; the second is one the manifest of ``UnreadableNames`` ignores.
UNREPRESENTABLE: dict[str, tuple[tuple[bytes, ...], ...]] = {
    "not UTF-8": ((b"bad\xff",), (b"odd", b"bad\xff")),
    "a backslash": ((b"a\\b",), (b"a\\b.tmp",)),
    "a backslash in a folder's name": ((b"a\\b", b"x"), (b"odd", b"a\\b", b"x")),
    "an empty component": ((b"a//b",), (b"odd", b"/b")),
    "a folder whose name ends in a slash": ((b"a/", b"b"), (b"odd", b"a/", b"b")),
    "the component .": ((b".",), (b"odd", b".", b"x")),
    "the component ..": ((b"..",), (b"odd", b"..")),
}
IGNORE = ("odd/**", "*.tmp")


class UnreadableNames(RawTrees, OneLedger):
    """H6R7, §8.6 with Amendment A25: a head with a file, link or submodule, ignored or not, whose path the content
    model cannot represent is not absorbed, and the ledger stays readable."""

    def setUp(self) -> None:
        manifest = genesis_fixture.MANIFEST + f"\n[governed]\nignore = {json.dumps(IGNORE)}\n"
        with mock.patch.object(genesis_fixture, "MANIFEST", manifest):
            super().setUp()
        patched = mock.patch.object(cli, "ssds_home", lambda: self.home.root)
        patched.start()
        self.addCleanup(patched.stop)

    def serve(self, head: str) -> dict:
        git(self.product, "update-ref", "refs/heads/main", head)
        composition = cli.Composition("demo", self.product)
        self.addCleanup(composition.close)
        return composition.serve("main")

    def status(self) -> tuple[str, int | None]:
        cli.connect("demo", self.product).status()
        return self.read()

    def cases(self, way: str):
        """Every kind of entry, governed and ignored, whose path is unrepresentable in this ``way``."""

        for names, ignore in zip(UNREPRESENTABLE[way], (False, True)):
            path = b"/".join(names)
            if way != "not UTF-8":
                self.assertEqual(ignored(path.decode(), IGNORE), ignore)
            for kind, value in self.kinds().items():
                with self.subTest(way=way, ignored=ignore, kind=kind):
                    yield names, value, repr(path if way == "not UTF-8" else path.decode())

    def test_the_head_is_halted_and_a_clean_child_goes_on(self) -> None:
        clean, ledger = self.baseline, self.home.ledger_repository("demo")
        for position, way in enumerate(UNREPRESENTABLE):
            for names, value, shown in self.cases(way):
                named = self.holding(clean, names, value)
                self.admission()._retain([named])  # the import judges no path; the read after it decides
                with TreeReader(ledger) as reader:
                    for read in (partial(read_tree, ledger), reader.tree):
                        with self.assertRaises(UnrepresentablePath) as raised:
                            read(named)
                        self.assertIn(shown, str(raised.exception))
                with self.assertRaises(AdmissionHalted) as halted:
                    self.serve(named)
                self.assertIn(named, str(halted.exception))
                self.assertIn(shown, str(halted.exception))
                self.assertEqual((self.entries(), self.status()), (position + 1, ("QUALIFIED", position)))
            clean = self.with_the_tree_of(self.baseline, named)
            self.assertTrue(self.serve(clean)["absorbed"])
            self.assertEqual((self.entries(), self.status()), (position + 2, ("QUALIFIED", position + 1)))

    def test_a_genesis_over_one_is_refused(self) -> None:
        for names, value, shown in (case for way in UNREPRESENTABLE for case in self.cases(way)):
            named = self.holding(self.baseline, names, value)
            home = AdmissionHome(self.root / "another-home")
            prepared = prepare_genesis(self.spec(baseline_commit=named), home, self.trees)
            self.assertIsNone(prepared.message)
            self.assertEqual([p for p in prepared.problems if named in p and shown in p], list(prepared.problems[:1]))
            self.assertFalse(home.ledger_repository("demo").exists())

    def test_one_beside_the_observed_branch_is_named_with_its_path(self) -> None:
        """SD-64's refusal stands, and names the path too; for a readable head it is the one of before."""

        self.assertTrue(self.serve(self.change())["absorbed"])
        for name, path in ((b"a\\b", ". It also has a file, link or submodule whose path SSDS cannot represent "
                                     "(not a repository-relative path: 'a\\\\b')"), (b"new.md", "")):
            with self.subTest(name=name):
                beside = self.holding(self.baseline, (name,), self.kinds()["file"])
                with self.assertRaises(cli.Refused) as refused:
                    self.serve(beside)
                self.assertRegex(str(refused.exception),
                                 f"at {beside} does not descend from .*{re.escape('(§23)' + path)}$")
                self.assertEqual((self.entries(), self.status()), (2, ("QUALIFIED", 1)))

    def test_a_folder_that_holds_nothing_and_a_name_with_a_newline_are_read(self) -> None:
        """§1.3 speaks of tracked paths, which an empty folder is not; the content model holds the other."""

        head = self.baseline
        for at, (names, value) in enumerate({(b"a\\b",): self.folder(), (b"odd", b".."): self.folder(),
                                             (b"a\nb",): self.kinds()["file"]}.items(), 1):
            with self.subTest(names=names):
                head = self.holding(head, names, value)
                home = AdmissionHome(self.root / f"home-{at}")
                prepared = prepare_genesis(self.spec(baseline_commit=head), home, self.trees)
                self.assertEqual(prepared.problems, ())
                admitted = admit_genesis(home, "demo", sshsig(self.private, prepared.message))
                self.assertEqual(admitted.qualification, "QUALIFIED")
                self.assertTrue(self.serve(head)["absorbed"])
                self.assertEqual(self.status(), ("QUALIFIED", at))

    def test_an_entry_without_any_name_is_refused_by_git_itself(self) -> None:
        """No path to show: Git lists no such tree, and the import stops at it."""

        named = self.holding(self.baseline, (b"",), self.kinds()["file"])
        with self.assertRaisesRegex(AdmissionHalted, f"{named} could not be imported .*empty filename in tree entry"):
            self.serve(named)
        self.assertEqual((self.entries(), self.status()), (1, ("QUALIFIED", 0)))

    def test_any_other_value_error_halts_without_a_word_about_names(self) -> None:
        """R100: nothing is concluded from a tree that cannot be read."""

        def trees(commit_id: str):
            if commit_id == head:
                raise ValueError("no such mode")
            return self.trees(commit_id)

        head = self.change()
        admission = Admission(self.home, "demo", trees, product=self.product)
        with self.assertRaises(AdmissionHalted) as halted:
            admission.absorb(list(admission.chain().entries), head)
        self.assertRegex(str(halted.exception), f"{head} cannot be read.*: no such mode$")
        self.assertNotRegex(str(halted.exception), "path|name|file|represent")
        self.assertEqual(self.entries(), 1)


class RequestsAtAnUnreadableHead(RawTrees, l7c.Publishing):
    """H6R7 with P21's states: a request that needs the observation waits under its own identity and is decided once,
    after the clean child (§8.3 step 9); a publication under way stays pending and is settled once (§22.2)."""

    def setUp(self) -> None:
        super().setUp()
        self.request_ = self.human_request()

    def waits(self, admission: Admission, *obs: str) -> None:
        """Two passes at the bad head: halted, naming it, the request still first in the queue, nothing appended."""

        before, bad = self.bodies(), obs[0] if obs else self.ref()
        admission.submit(self.request_)
        queued = admission.queue[0]
        for _ in range(2):
            with self.assertRaises(AdmissionHalted) as halted:
                admission.process(*obs)
            self.assertIn(bad, str(halted.exception))
            self.assertIn(repr("a\\b"), str(halted.exception))
            self.assertEqual(len(admission.queue), 1)
            self.assertIs(admission.queue[0], queued)
            self.assertEqual(self.bodies(), before)

    def decided(self, admission: Admission, clean: str, kinds: list[str], *obs: str) -> None:
        """At ``clean``: the entries of ``kinds``, the last deciding the request; given again, the same decision."""

        before = len(self.bodies())
        (decision,) = admission.process(*obs)
        self.assertEqual((decision.decision, decision.request_id, admission.queue),
                         ("ACCEPT", request_id(self.request_), []))
        added = self.bodies()[before:]
        self.assertEqual([(b["entry_kind"], b["obs"]) for b in added], [(kind, clean) for kind in kinds])
        again = admission.admit(self.request_, *obs)
        self.assertEqual((again.request_id, again.position, again.appended),
                         (decision.request_id, decision.position, False))
        self.assertEqual(len(self.bodies()), before + len(kinds))

    def test_with_a_publisher_and_no_effect(self) -> None:
        admission = self.composed()
        bad = self.holding(self.baseline, (b"a\\b",), self.kinds()["file"])
        self.set_ref(bad)
        self.waits(admission)
        clean = self.with_the_tree_of(self.baseline, bad)
        self.set_ref(clean)
        self.decided(admission, clean, ["ABSORPTION", "ADMISSION"])

    def test_with_an_effect_pending(self) -> None:
        """The bad commit is on ``B_n`` or on ``C_n``, and its clean child has the tree of either."""

        for on_candidate, kinds, settled in ((False, ["ABSORPTION", "ADMISSION"], OVERTAKEN),
                                             (True, ["ADMISSION"], PUBLISHED)):
            with self.subTest(on="C_n" if on_candidate else "B_n"):
                self.setUp()
                publisher = self.publisher()
                admission = self.composed(publisher)
                n, base, candidate = self.effect()
                on = candidate if on_candidate else base
                bad = self.holding(on, (b"a\\b",), self.kinds()["file"])
                self.set_ref(bad)
                self.waits(admission)
                self.assertEqual(self.classes()[n], PENDING)
                clean = self.with_the_tree_of(on, bad)
                self.set_ref(clean)
                self.decided(admission, clean, kinds)
                self.assertEqual((self.classes()[n], publisher.swaps, self.ref()), (settled, [], clean))

    def test_without_a_publisher(self) -> None:
        admission = Admission(self.home, "demo", self.trees, product=self.product)
        bad = self.holding(self.baseline, (b"a\\b",), self.kinds()["file"])
        self.waits(admission, bad)
        clean = self.with_the_tree_of(self.baseline, bad)
        with mock.patch.object(cli, "ssds_home", lambda: self.home.root):
            composition = cli.Composition("demo", self.product)
            self.addCleanup(composition.close)
            self.set_ref(bad)
            with self.assertRaisesRegex(AdmissionHalted, bad):
                composition.serve("integration")
            self.set_ref(clean)
            self.assertTrue(composition.serve("integration")["absorbed"])
        self.assertEqual((self.bodies()[-1]["entry_kind"], self.bodies()[-1]["obs"]), ("ABSORPTION", clean))
        self.decided(admission, clean, ["ADMISSION"], clean)

    def test_a_read_that_gives_no_answer_keeps_the_request(self) -> None:
        """Not a ``ValueError``: with an effect pending it stays undecidable, as before (R100)."""

        n, base, candidate = self.effect()
        head = self.same_tree(candidate, base, "an equivalent publication")
        self.set_ref(head)

        def trees(commit_id: str):
            if commit_id == head:
                raise GitReadError("no answer")
            return self.trees(commit_id)

        with mock.patch.object(self, "trees", trees):
            admission = self.composed()
        admission.submit(self.request_)
        with self.assertRaises(Undecidable):
            admission.process()
        self.assertEqual((len(admission.queue), len(self.entries())), (1, n + 1))

    def test_a_signed_record_that_observes_the_head_is_refused_for_its_path(self) -> None:
        """§8.6: any attempt to observe such a head names the commit and the path; another foreign head only waits."""

        for effect in (False, True):
            for names, why in (((b"a\\b",), re.escape(repr("a\\b"))), ((b"new.md",), "")):
                with self.subTest(effect_pending=effect, names=names):
                    self.setUp()
                    admission = self.composed()
                    base = self.effect()[1] if effect else self.baseline
                    head = self.holding(base, names, self.kinds()["file"])
                    self.set_ref(head)
                    before = self.bodies()
                    rec = record("KEY_LIFECYCLE", target=None, actor=self.human(),
                                 fields={"action": "REGISTER", "key": {"id": "human:SHA256:x", "public_key": "x"}})
                    with self.assertRaisesRegex(AdmissionHalted, why or f"{head} is not the expected head") as halted:
                        admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), head)
                    self.assertIn(head, str(halted.exception))
                    self.assertEqual("whose path SSDS cannot represent" in str(halted.exception), bool(why))
                    self.assertEqual(self.bodies(), before)

    def test_a_signed_record_at_a_head_that_cannot_be_read_is_refused_as_before(self) -> None:
        """Only the path replaces the older refusal, which names the expected head."""

        foreign = self.holding(self.baseline, (b"new.md",), self.kinds()["file"])

        def unread(commit_id: str):
            if commit_id == foreign:
                raise GitReadError("no answer")
            return self.trees(commit_id)

        for obs, trees, product in (("12" * 20, self.trees, self.product), ("main", self.trees, self.product),
                                    (foreign, unread, self.product), (foreign, self.trees, None)):
            with self.subTest(obs=obs, product=product):
                admission = Admission(self.home, "demo", trees, product=product)
                rec = record("KEY_LIFECYCLE", target=None, actor=self.human(),
                             fields={"action": "REGISTER", "key": {"id": "human:SHA256:x", "public_key": "x"}})
                before = self.bodies()
                with self.assertRaises(AdmissionHalted) as halted:
                    admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), obs)
                self.assertEqual(str(halted.exception),
                                 f"the observed head {obs} is not the expected head {self.baseline}")
                self.assertEqual(self.bodies(), before)

    def registration(self) -> dict:
        return record("KEY_LIFECYCLE", target=None, actor=self.human(),
                      fields={"action": "REGISTER", "key": self.issuer_at("another-issuer").trust_root()})

    def test_a_signed_record_whose_head_moves_to_one_is_refused_for_its_path(self) -> None:
        """Signed at the clean head; the branch moves before Admission's first or second read of it (R93). A move to
        a readable head is refused as before."""

        for read in (1, 2):
            for name, shown in ((b"a\\b", repr("a\\b")), (b"new.md", None)):
                with self.subTest(read=read, name=name):
                    self.setUp()
                    publisher = self.publisher()
                    admission = self.composed(publisher)
                    head = self.holding(self.baseline, (name,), self.kinds()["file"])
                    rec, before = self.registration(), self.bodies()
                    signature = sshsig(self.private, admission.lifecycle_message(rec))
                    publisher.on_read[publisher.reads + read] = lambda: self.set_ref(head)
                    with self.assertRaises(AdmissionHalted) as halted:
                        admission.admit_lifecycle(rec, signature, self.baseline)
                    self.assertEqual((self.ref(), self.bodies()), (head, before))
                    if shown:
                        self.assertIn(head, str(halted.exception))
                        self.assertIn(shown, str(halted.exception))
                    else:
                        self.assertRegex(str(halted.exception), "^the live integration ref (is|moved)")

    def test_a_definite_answer_of_the_graph_needs_no_tree(self) -> None:
        """An effect pending and a head that does not descend from its base, and whose tree gives no answer: no
        equivalent publication, so the signed record is refused as before."""

        self.effect()
        beside = git(self.product, "commit-tree", f"{self.baseline}^{{tree}}", "-m", "beside")
        self.set_ref(beside)

        def trees(commit_id: str):
            if commit_id == beside:
                raise GitReadError("no answer")
            return self.trees(commit_id)

        with mock.patch.object(self, "trees", trees):
            admission = self.composed()
        rec, before = self.registration(), self.bodies()
        with self.assertRaisesRegex(AdmissionHalted, f"^the observed head {beside} is not the expected head"):
            admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), beside)
        self.assertEqual(self.bodies(), before)

    def test_a_recorded_request_needs_no_key_to_be_told_the_path(self) -> None:
        """Given again while its effect is pending, it signs nothing (H7R1), and gets its decision at a clean head."""

        n, base, candidate = self.effect(request=request_id(self.request_))
        bad = self.holding(base, (b"a\\b",), self.kinds()["file"])
        self.set_ref(bad)
        self.home.admission_key("demo").unlink()
        admission = self.composed()
        self.waits(admission)
        self.set_ref(self.with_the_tree_of(candidate, bad))
        (decision,) = admission.process()
        self.assertEqual((decision.position, decision.appended, len(self.bodies())), (n, False, n + 1))

    def test_with_an_effect_pending_any_other_value_error_halts_with_its_cause(self) -> None:
        n, base, candidate = self.effect()
        head = self.same_tree(candidate, base, "an equivalent publication")
        self.set_ref(head)

        def trees(commit_id: str):
            if commit_id == head:
                raise ValueError("no such mode")
            return self.trees(commit_id)

        with mock.patch.object(self, "trees", trees):
            admission = self.composed()
        admission.submit(self.request_)
        with self.assertRaisesRegex(AdmissionHalted, f"{head} cannot be read.*: no such mode$"):
            admission.process()
        self.assertEqual((len(admission.queue), len(self.entries()), self.classes()[n]), (1, n + 1, PENDING))

    def test_a_recovery_entry_that_observes_nothing_is_admitted(self) -> None:
        """§22.1, §8.6: the retirement does not wait for the branch."""

        admission = self.composed()
        self.set_ref(self.holding(self.baseline, (b"a\\b",), self.kinds()["file"]))
        rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(), fields=l7c.RETIREMENT_FIELDS)
        admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), None)
        self.assertEqual(admission.qualification(admission.chain()).state, "RETIRED")


class FoldedNames(workspaces.Fixture):
    """§1.5: a workspace is the tree or nothing, also on a filesystem that folds case (emulated at the file calls)."""

    @contextlib.contextmanager
    def folding(self):
        def folded(real):
            def call(name, *args, dir_fd=None, **options):
                if dir_fd is not None:  # a name that is there in another case is that entry
                    name = next((n for n in os.listdir(dir_fd) if n.casefold() == name.casefold()), name)
                return real(name, *args, dir_fd=dir_fd, **options)
            return call

        with mock.patch.object(os, "open", folded(os.open)), mock.patch.object(os, "mkdir", folded(os.mkdir)):
            yield

    def test_two_names_that_fold_into_one_leave_no_workspace(self) -> None:
        for names, why in ((("A", "a"), "^'a' collides with another entry$"),
                           (("D/x", "d/y"), "^the workspace is not the tree: 'D/y' is not in the tree$")):
            with self.subTest(names=names):
                tree = Tree({name: Entry("100644", name.encode()) for name in names})
                self.workspaces.remove(self.workspaces.materialize("demo", tree))  # control: as names, they differ
                with self.folding(), self.assertRaisesRegex(MaterializeRefused, why):
                    self.workspaces.materialize("demo", tree)
                self.assertEqual(os.listdir(self.home.root / "runs/demo"), [])


class ForgedObjects(OneLedger):
    """H6R5, §21.2: what the ledger rests on is what it imported, each object under the name of its bytes."""

    def test_an_absorption_over_one_is_halted(self) -> None:
        for kind, old, new in (("blob", b"moved", b"other"), ("tree", b"guide.md", b"guidf.md"),
                               ("commit", b"\n\nmoved", b"\n\nother")):
            with self.subTest(forged=kind):
                self.setUp()
                head = self.change()
                named = {"blob": "HEAD:guide.md", "tree": "HEAD^{tree}", "commit": "HEAD"}[kind]
                repair = self.forge(git(self.product, "rev-parse", named), old, new)
                with self.assertRaises(AdmissionHalted) as halted:
                    self.absorb(head)
                self.assertIsInstance(halted.exception.__context__, append.AppendFailed)
                self.assertEqual(self.entries(), 1)
                repair()
                self.absorb(head)
                self.assertEqual((self.read(), self.entries()), (("QUALIFIED", 1), 2))

    def test_no_defence_a_direct_read_returns_the_forged_bytes(self) -> None:
        """The doctrine text of a brief, and a commit's parents."""

        head = self.change("the honest text\n")
        with mock.patch.object(cli, "ssds_home", lambda: self.home.root):
            composition = cli.Composition("demo", self.product)
        self.addCleanup(composition.close)
        self.forge(git(self.product, "rev-parse", "HEAD:guide.md"), b"honest", b"forged")
        self.assertEqual(composition.doctrine(head, "guide.md"), b"the forged text\n")
        self.forge(head, self.baseline.encode(), MISSING.encode())
        self.assertEqual(composition.parents()(head), (MISSING,))


class ForgedBaseline(GenesisFixture):
    def test_a_genesis_over_a_forged_blob_is_refused_until_it_is_whole(self) -> None:
        """As often as it is tried, with no entry; then the same signature admits it (H4R2)."""

        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        signature = sshsig(self.private, prepared.message)
        repair = OneLedger.forge(self, git(self.product, "rev-parse", "HEAD:guide.md"), b"Hello", b"Other")
        for _ in range(2):
            with self.assertRaisesRegex(GenesisRefused, "was not completed: .*missing blob object"):
                admit_genesis(self.home, "demo", signature)
            self.assertEqual(git(self.home.ledger_repository("demo"), "for-each-ref"), "")
        repair()
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")


class RewrittenCache(OneLedger):
    """Q-H1, §21.6: the digest of a derivation checkpoint finds an accident and authenticates nothing."""

    def test_no_defence_body_and_digest_rewritten_together_are_accepted(self) -> None:
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        payload = json.loads(History(chain, self.trees).checkpoint(0))
        self.assertEqual(payload["body"]["positions"][0][0], self.baseline)
        payload["body"]["positions"][0][0] = MISSING
        with self.assertRaises(CheckpointInvalid):
            History(chain, self.trees, checkpoint=json.dumps(payload).encode())
        payload["digest"] = "sha256:" + hashlib.sha256(canonical_json(payload["body"])).hexdigest()
        self.assertEqual(History(chain, self.trees, checkpoint=json.dumps(payload).encode()).head(0), MISSING)


class FailingPrimitives(h1b.Fixture):
    """§22.4, §23.3: one link or sync of an absorption fails once with an error; the next start completes the entry."""

    @contextlib.contextmanager
    def failing(self, name: str, meant):
        real, failed = getattr(os, name), []

        def call(*args, **options):
            if not failed and meant(*args):
                failed.append(args)
                raise OSError(errno.EPERM if name == "link" else errno.EIO, "injected")
            return real(*args, **options)

        with mock.patch.object(os, name, call):
            yield failed

    def fails_once(self, name: str, at, halt: str | None, holding: bool, mark: int) -> None:
        """``at(folder, state)`` is the path whose link or sync fails: a folder, or the start of a file's name."""

        ledger = self.ledger()
        ledger.read()  # its genesis is pinned and its mark kept
        folder, kept = ledger.at("a0").directory(ledger.name), self.home.root / "state" / ledger.name
        meant = str(at(folder.resolve(), kept.resolve()))
        (self.product / "guide.md").write_text("moved\n")
        head = commit(self.product, "moved")

        def found() -> tuple:
            return (len(ledger.chain().entries), ledger.holders(1), self.home.high_water(ledger.name).get().position,
                    list(self.root.rglob("*.tmp")))

        def named(target, *_) -> bool:
            path = str(target) if name == "link" else os.readlink(f"/proc/self/fd/{target}")
            return path == meant or os.path.basename(meant).startswith(".") and path.startswith(meant)

        admission = ledger.admission(product=self.product)
        with self.failing(name, named) as failed, \
                self.assertRaisesRegex(AdmissionHalted, halt) if halt else contextlib.nullcontext():
            admission.absorb(list(admission.chain().entries), head)
        self.assertEqual(len(failed), 1)
        self.assertEqual(found(), (2, ["a0"] if holding else [], mark, []))
        ledger.admission(product=self.product).held_head()
        held = ledger.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", 1, None))
        self.assertEqual(found(), (2, ["a0"], 1, []))

    def test_the_link_of_the_checkpoint(self) -> None:
        self.fails_once("link", lambda folder, state: folder / ".000000000001-", "not yet held", False, 0)

    def test_the_sync_of_the_checkpoint(self) -> None:
        self.fails_once("fsync", lambda folder, state: folder / ".000000000001-", "not yet held", False, 0)

    def test_no_defence_the_sync_of_the_witnesss_folder(self) -> None:
        """F-H6-1: reported as admitted, though its checkpoint may not be durable."""

        self.fails_once("fsync", lambda folder, state: folder, None, True, 1)

    def test_the_sync_of_the_mark(self) -> None:
        self.fails_once("fsync", lambda folder, state: state / ".high-water.json.", "cannot be kept", True, 0)

    def test_the_sync_of_the_state_folder(self) -> None:
        self.fails_once("fsync", lambda folder, state: state, "cannot be kept", True, 1)


# -- H6R9: the claims and their tests ----------------------------------------------------------------------------------


#: H6R8's rows, each with the tests that hold its claim, or the step that owes them.
CLAIMS: dict[str, tuple[str, ...] | str] = {
    "write access to the home or the account": ("test_phase_h_h6.WriteAccess",),
    "replacement between check and use": (
        "test_phase_h_h6.BetweenCheckAndUse", "test_phase_h_h6.BetweenCheckAndWrite",
        "test_phase_f_step9f_i.Materialized.test_a_file_swapped_after_it_was_examined"),
    "mount and bind aliases": ("test_phase_h_h6.Mounts",),
    "hostile configuration, hooks, templates": (
        "test_phase_h_h6.HostileConfiguration", "test_phase_h_h6.PartialClone", "test_phase_h_h6.ReplaceRefs",
        "test_phase_h_h6.ShadowScripts", "test_phase_h_h6.Inventory", "test_phase_h_h6.NoDefence",
        "test_phase_h_h1a.HostileHome", "test_phase_g_step11a.NothingRuns", "test_phase_g_step11a.HistoryRewriting",
        "test_phase_g_step11a.LazyFetch", "test_phase_h_h1c.Foreign"),
    "links and hard links": (
        "test_phase_h_h6.Containment",
        "test_admission_genesis.Refusals.test_a_symbolic_link_at_a_file_never_carries_a_write_out_of_the_home",
        "test_admission_genesis.Refusals.test_no_symbolic_link_anywhere_in_the_operator_tree",
        "test_admission_genesis.Refusals.test_operator_files_are_published_never_written_through"),
    "permissions and umask": ("test_phase_h_h6.Permissions",),
    "names": ("test_phase_h_h6.UnreadableNames", "test_phase_h_h6.RequestsAtAnUnreadableHead",
              "test_phase_h_h6.FoldedNames"),
    "forged product objects": ("test_phase_h_h6.ForgedObjects", "test_phase_h_h6.ForgedBaseline"),
    "filesystems that defeat the primitives": ("test_phase_h_h6.FailingPrimitives",),
    "coherently rewritten private cache": ("test_phase_h_h6.RewrittenCache",),
    "high-water mark under concurrent readers": ("test_phase_h_h1a.MarkTable", "test_phase_h_h1a.Races"),
    "hostile or replayed witness": "H3",
    "authentication, retirement, custody": "H7",
    "storage exhaustion": "H9",
}


class Claims(unittest.TestCase):
    def test_every_named_test_exists(self) -> None:
        for claim, names in CLAIMS.items():
            for name in names if isinstance(names, tuple) else ():
                with self.subTest(claim=claim, name=name):
                    loader = unittest.TestLoader()
                    self.assertGreater(loader.loadTestsFromName(f"{__package__}.{name}").countTestCases(), 0)
                    self.assertEqual(loader.errors, [])


if __name__ == "__main__":
    unittest.main()
