"""Phase H step H6a (plan §3.5, readings H6R1 to H6R3): every Git process SSDS starts outside Core has one environment
and one option list, and a scratch writer's repository keeps every write out of the governed product repository.

The vectors run at the real owners, on throwaway repositories. Where a runner's environment changed, the test first
shows, under the former one kept literally here, the effect the runner had; a case without such an effect says so.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from functools import partial
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

import ssds
from ssds import cli
from ssds.admission import publish
from ssds.admission.engine import Source
from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.content import git as content_git
from ssds.core import git as core_git
from ssds.derivation import IntegrationCommit
from ssds.dispatcher import effects
from ssds.interface import envelope
from ssds.ledger import append, qualification
from ssds.ledger.read import HARDENED, git_environment

from . import test_gate_lift_l8l_admission as l8l
from . import test_phase_h_h1c as h1c
from ._fixtures import commit, git, init_repo, sshsig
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
           ("ledger.append", "_product_git"), ("ledger.qualification", "asked"), ("content.git", "_git"),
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


if __name__ == "__main__":
    unittest.main()
