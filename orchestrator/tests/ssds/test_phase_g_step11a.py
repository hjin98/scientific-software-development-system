"""Phase G step 11a: the product repository's Git boundary, hardened and proven (plan §3.9, GR41-GR43; F-G11-1,
F-G11-2).

A hostile bare clone carries repository-local configuration that names a marker-writing program for every
executable vector Git offers, and the test home carries a hostile user-level ``~/.gitconfig``. First, each vector is
shown to fire under a command that honours it (a positive control), or is shown inert by Git's own rule. Then
every Git read SSDS performs on a product repository runs against the clone: the content readers, the ledger's
import fetch, genesis, an absorption and a derivation from scratch. Nothing fires, the answers equal the honest
ones, and ``scripts/clone_boundary.py`` reports the clone unchanged after each command. Mutants show that the
tests would detect each hardening's removal.
"""

from __future__ import annotations

import importlib.util
import json
import os
import pty
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.content import git as content_git
from ssds.content import read_tree
from ssds.content.git import ancestry, branch_head, commit_parents
from ssds.derivation import consequences
from ssds.ledger import append
from ssds.ledger.append import AppendFailed, import_commits
from ssds.ledger.read import read_chain

from ._fixtures import GIT_ENV, commit, git, sshsig
from .test_admission_genesis import GenesisFixture

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "clone_boundary.py"
_spec = importlib.util.spec_from_file_location("clone_boundary", SCRIPT)
clone_boundary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(clone_boundary)  # type: ignore[union-attr]

#: Repository-local vectors with a positive control (GR43).
LOCAL = ("fsmonitor", "hook-pre-commit", "hook-reference-transaction", "hook-post-checkout", "filter-clean",
         "filter-smudge", "filter-process", "textconv", "pager", "editor", "alias", "include")
#: Repository-local keys that Git itself never honours here (GR43, inert by Git's own rule).
INERT = ("packobjects-local", "alias-builtin", "ssh", "gitproxy", "askpass", "credential")
#: User-level vectors (F-G11-1).
USER = ("user-packobjects", "user-fsmonitor", "user-hook-pre-commit")


def control_env(**extra: str) -> dict[str, str]:
    """A plain Git environment for the fixtures and positive controls: no user or system configuration and no
    editor or pager from the caller, so only what a test plants can fire."""

    env = {k: v for k, v in GIT_ENV.items() if k not in ("EDITOR", "VISUAL", "GIT_EDITOR", "PAGER", "GIT_PAGER")}
    return {**env, "GIT_CONFIG_NOSYSTEM": "1", **extra}


def run(repo: Path, *args: str, env: dict[str, str] | None = None, data: bytes | None = None):
    return subprocess.run(["git", "-C", str(repo), *args], input=data, capture_output=True, check=False,
                          env=env or control_env())


class Hostile(GenesisFixture):
    """A baseline and a later commit, a bare clone of them planted with hostile configuration, a non-bare twin with
    the same configuration for the positive controls, and a hostile scratch ``HOME``."""

    def setUp(self) -> None:
        super().setUp()
        (self.product / "src" / "late.c").write_text("int late;\n")
        self.later = commit(self.product, "a later commit")
        self.marks = self.root / "marks"
        self.marks.mkdir()
        self.clone = self.root / "clone.git"
        git(self.root, "clone", "--quiet", "--bare", str(self.product), str(self.clone))
        self.plant(self.clone, self.root / "hooks-clone")
        self.twin = self.root / "twin"
        git(self.root, "clone", "--quiet", str(self.clone), str(self.twin))
        self.plant(self.twin / ".git", self.root / "hooks-twin")
        self.user_home = self.root / "user-home"
        self.user_home.mkdir()
        user_hooks = self.root / "user-hooks"
        user_hooks.mkdir()
        self.script(user_hooks / "pre-commit", "user-hook-pre-commit")
        (self.user_home / ".gitconfig").write_text(
            f"[uploadpack]\n\tpackObjectsHook = {self.script(self.root / 'bin' / 'user-pack', 'user-packobjects', run_args=True)}\n"
            f"[core]\n\tfsmonitor = {self.script(self.root / 'bin' / 'user-fsmonitor', 'user-fsmonitor')}\n"
            f"\thooksPath = {user_hooks}\n\tpager = {self.script(self.root / 'bin' / 'user-pager', 'user-pager')}\n")

    # -- planting -------------------------------------------------------------------------------
    def script(self, path: Path, name: str, *, run_args: bool = False, body: str = "") -> Path:
        """A program that appends its arguments to ``marks/<name>``. With ``run_args`` it then runs its arguments,
        as ``uploadpack.packObjectsHook`` must for the fetch to complete."""

        path.parent.mkdir(parents=True, exist_ok=True)
        tail = 'exec "$@"\n' if run_args else body
        path.write_text(f'#!/bin/sh\necho "$*" >> "{self.marks / name}"\n{tail}')
        path.chmod(0o755)
        return path

    def plant(self, gitdir: Path, hooks: Path) -> None:
        bin_ = gitdir.parent / (gitdir.name + "-bin")
        for hook in ("pre-commit", "reference-transaction", "post-checkout"):
            self.script(hooks / hook, f"hook-{hook}")
            self.script(gitdir / "hooks" / hook, f"hook-{hook}")
        values = {
            "core.fsmonitor": self.script(bin_ / "fsmonitor", "fsmonitor"),
            "core.hooksPath": hooks,
            "filter.evilc.clean": self.script(bin_ / "clean", "filter-clean", body='cat\n'),
            "filter.evilc.smudge": self.script(bin_ / "smudge", "filter-smudge", body='cat\n'),
            "filter.evilp.process": self.script(bin_ / "process", "filter-process"),
            "diff.evild.textconv": self.script(bin_ / "textconv", "textconv", body='cat "$1"\n'),
            "core.pager": self.script(bin_ / "pager", "pager", body='cat >/dev/null\n'),
            "core.editor": self.script(bin_ / "editor", "editor"),
            "alias.hostile": "!" + str(self.script(bin_ / "alias", "alias")),
            "alias.ls-tree": "!" + str(self.script(bin_ / "alias-builtin", "alias-builtin")),
            "uploadpack.packObjectsHook": self.script(bin_ / "packobjects", "packobjects-local", run_args=True),
            "core.sshCommand": self.script(bin_ / "ssh", "ssh"),
            "core.gitProxy": self.script(bin_ / "gitproxy", "gitproxy"),
            "core.askPass": self.script(bin_ / "askpass", "askpass"),
            "credential.helper": "!" + str(self.script(bin_ / "credential", "credential")),
            "include.path": gitdir / "hostile-include",
        }
        for key, value in values.items():
            git(self.root, "config", "--file", str(gitdir / "config"), key, str(value))
        (gitdir / "hostile-include").write_text(
            f"[alias]\n\tincluded = !{self.script(bin_ / 'include', 'include')}\n")
        (gitdir / "info").mkdir(exist_ok=True)
        (gitdir / "info" / "attributes").write_text("*.c filter=evilc\n*.p filter=evilp\n* diff=evild\n")

    def fired(self) -> list[str]:
        return sorted(p.name for p in self.marks.iterdir())

    def clear(self) -> None:
        for path in self.marks.iterdir():
            path.unlink()

    def hostile_home(self):
        """The process environment SSDS runs in during an attack: the hostile ``HOME``, and no Git variable from
        the test runner that could mask it."""

        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["HOME"] = str(self.user_home)
        return mock.patch.dict(os.environ, env, clear=True)


class PositiveControls(Hostile):
    """GR43: each planted vector fires under a command that honours it, so its silence later means something."""

    def test_each_repository_local_vector_fires(self) -> None:
        env = control_env()
        run(self.twin, "status", env=env)
        (self.twin / "x.c").write_text("int x;\n")
        (self.twin / "y.p").write_text("p\n")
        run(self.twin, "add", "x.c", env=env)
        run(self.twin, "add", "y.p", env=env)
        run(self.twin, "rm", "--cached", "--quiet", "y.p", env=env)
        run(self.twin, "commit", "--quiet", "-m", "x", env=env)
        (self.twin / "x.c").unlink()
        run(self.twin, "checkout", "--", "x.c", env=env)
        run(self.twin, "checkout", "--quiet", "-b", "side", env=env)
        run(self.twin, "log", "-p", "--textconv", "-1", env=env)
        run(self.twin, "commit", "--quiet", "--amend", env=env)
        run(self.twin, "hostile", env=env)
        run(self.twin, "included", env=env)
        primary, secondary = pty.openpty()
        try:
            subprocess.run(["git", "-C", str(self.twin), "-p", "log", "-1"], stdout=secondary, stderr=secondary,
                           env=env, check=False, timeout=30)
        finally:
            os.close(primary)
            os.close(secondary)
        for name in LOCAL:
            with self.subTest(vector=name):
                self.assertIn(name, self.fired())

    def test_inert_keys_stay_inert_by_gits_own_rule(self) -> None:
        """A repository-local ``uploadpack.packObjectsHook`` is honoured only from protected configuration; an
        alias never shadows a built-in; the transport and credential keys serve non-local transports only."""

        ledger = self.root / "inert-ledger.git"
        git(self.root, "init", "--quiet", "--bare", str(ledger))
        run(ledger, "fetch", "--quiet", "--no-tags", str(self.clone), self.later)
        run(self.twin, "ls-tree", "HEAD")
        self.assertEqual([n for n in self.fired() if n in INERT], [])
        self.assertEqual(run(ledger, "cat-file", "-t", self.later).stdout, b"commit\n", "the fetch itself worked")

    def test_the_user_level_vectors_fire_without_the_hardening(self) -> None:
        """F-G11-1: today's ``import_commits`` environment kept ``HOME``, so a user-level ``packObjectsHook`` ran."""

        ledger = self.root / "user-ledger.git"
        git(self.root, "init", "--quiet", "--bare", str(ledger))
        unhardened = {"PATH": os.environ["PATH"], "HOME": str(self.user_home), "GIT_CONFIG_NOSYSTEM": "1",
                      "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
        run(ledger, "fetch", "--quiet", "--no-tags", str(self.clone), self.later, env=unhardened)
        plain = self.root / "plain"
        git(self.root, "init", "--quiet", str(plain))
        run(plain, "status", env={**unhardened, **{k: v for k, v in GIT_ENV.items() if k.startswith("GIT_A")}})
        run(plain, "commit", "--quiet", "--allow-empty", "-m", "x",
            env={**unhardened, **{k: v for k, v in GIT_ENV.items() if k.startswith(("GIT_A", "GIT_COMMITTER"))}})
        for name in USER:
            with self.subTest(vector=name):
                self.assertIn(name, self.fired())


class NothingRuns(Hostile):
    """GR41, GR42: every Git read SSDS performs on the hostile clone runs nothing and leaves it unchanged."""

    def bracket(self, label: str, action):
        before = self.root / f"before-{label}.json"
        self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(self.clone), "--out", str(before)]), 0)
        with self.hostile_home():
            result = action()
        self.assertEqual(self.fired(), [], f"{label}: nothing fires")
        snap = json.loads(before.read_text())
        self.assertEqual(clone_boundary.differences(snap, clone_boundary.snapshot(self.clone)), [],
                         f"{label}: the clone is unchanged")
        return result

    def test_the_content_readers(self) -> None:
        honest = {c: read_tree(self.product, c) for c in (self.baseline, self.later)}
        for c in (self.baseline, self.later):
            self.assertEqual(self.bracket(f"tree-{c[:7]}", lambda c=c: read_tree(self.clone, c)), honest[c])
        self.assertEqual(self.bracket("parents", lambda: commit_parents(self.clone)(self.later)), (self.baseline,))
        self.assertIs(self.bracket("ancestry", lambda: ancestry(self.clone)(self.baseline, self.later)), True)
        self.assertIs(self.bracket("not-ancestry", lambda: ancestry(self.clone)(self.later, self.baseline)), False)
        self.assertEqual(self.bracket("branch", lambda: branch_head(self.clone, "main")), self.later)

    def test_the_import_fetch(self) -> None:
        ledger = self.root / "ledger.git"
        git(self.root, "init", "--quiet", "--bare", str(ledger))
        self.bracket("fetch", lambda: import_commits(ledger, self.clone, [self.later]))
        self.assertEqual(git(ledger, "cat-file", "-t", self.later), "commit")

    def test_genesis_absorption_and_derivation_from_scratch(self) -> None:
        from ssds.cli import Composition

        def trees(commit_id: str):
            return read_tree(self.clone, commit_id)

        prepared = self.bracket("prepare", lambda: prepare_genesis(
            self.spec(product_repository=self.clone), self.home, trees))
        self.assertTrue(prepared.valid, prepared.problems)
        self.bracket("admit", lambda: admit_genesis(self.home, "demo", sshsig(self.private, prepared.message)))
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
            report = self.bracket("serve", lambda: Composition("demo", self.clone).serve("main"))
            self.assertEqual((report["absorbed"], report["obs"]), (True, self.later))
            again = self.bracket("serve-again", lambda: Composition("demo", self.clone).serve("main"))
            self.assertFalse(again["absorbed"])
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        scratch = self.bracket("derive", lambda: consequences(chain, trees))
        honest = consequences(chain, lambda c: read_tree(self.product, c))
        self.assertTrue(scratch.current_assertion, scratch.assertion_withheld)
        self.assertEqual(sorted(scratch.s.view.structure.units), sorted(honest.s.view.structure.units))
        self.assertFalse(scratch.s.s0.quarantine)


class HistoryRewriting(GenesisFixture):
    """F-G11-2: a clone's ``info/grafts`` or ``shallow`` file cannot change an ancestry answer, and
    ``clone_boundary`` refuses a clone carrying either, or alternates."""

    def setUp(self) -> None:
        super().setUp()
        (self.product / "later.txt").write_text("later\n")
        self.later = commit(self.product, "later")
        git(self.product, "checkout", "--quiet", "--orphan", "unrelated")
        (self.product / "u.txt").write_text("u\n")
        self.unrelated = commit(self.product, "an unrelated root")
        git(self.product, "checkout", "--quiet", "main")
        self.clone = self.root / "clone.git"
        git(self.root, "clone", "--quiet", "--bare", "--no-single-branch", str(self.product), str(self.clone))

    def unhardened(self, a: str, b: str) -> bool:
        env = {**control_env(), "GIT_NO_REPLACE_OBJECTS": "1"}
        return run(self.clone, "-c", "core.useReplaceRefs=false", "merge-base", "--is-ancestor", a, b,
                   env=env).returncode == 0

    def test_grafts_cannot_hide_or_invent_an_ancestor(self) -> None:
        grafts = self.clone / "info" / "grafts"
        grafts.parent.mkdir(exist_ok=True)
        grafts.write_text(f"{self.later} {self.unrelated}\n")
        self.assertFalse(self.unhardened(self.baseline, self.later), "control: the graft hides the true ancestor")
        self.assertTrue(self.unhardened(self.unrelated, self.later), "control: the graft invents an ancestor")
        self.assertIs(ancestry(self.clone)(self.baseline, self.later), True)
        self.assertIs(ancestry(self.clone)(self.unrelated, self.later), False)
        self.assertEqual(commit_parents(self.clone)(self.later), (self.baseline,))

    def test_a_shallow_file_cannot_hide_an_ancestor(self) -> None:
        (self.clone / "shallow").write_text(self.later + "\n")
        self.assertFalse(self.unhardened(self.baseline, self.later), "control: the shallow file cuts the history")
        self.assertIs(ancestry(self.clone)(self.baseline, self.later), True)

    def test_a_genuinely_shallow_clone_fails_closed(self) -> None:
        """R-B2: with every branch present but cut to depth 1, the walk from ``later`` reaches a parent the clone
        lacks. Git exits 1 with an error, which must read as unknown, not as "not an ancestor". An absent ancestor
        (exit 128) is unknown too."""

        shallow = self.root / "shallow.git"
        git(self.root, "clone", "--quiet", "--bare", "--depth", "1", "--no-single-branch",
            "file://" + str(self.product), str(shallow))
        env = {**control_env(), "GIT_NO_REPLACE_OBJECTS": "1", "GIT_SHALLOW_FILE": content_git._ABSENT}
        probe = run(shallow, "merge-base", "--is-ancestor", self.unrelated, self.later, env=env)
        self.assertEqual(probe.returncode, 1, "control: the repaired branch is the one exercised")
        self.assertTrue(probe.stderr.strip(), "control: Git reports the missing parent")
        self.assertIsNone(ancestry(shallow)(self.unrelated, self.later), "unknown, never 'not an ancestor'")
        self.assertIsNone(ancestry(shallow)(self.baseline, self.later), "an absent ancestor is unknown")

    def test_the_fetch_refuses_a_rewritten_history(self) -> None:
        """R-B1: ``upload-pack`` never receives the graft or shallow overrides, so ``import_commits`` refuses a
        product carrying either file, and checks that every fetched history is complete in the ledger."""

        ledger = self.root / "ledger.git"
        git(self.root, "init", "--quiet", "--bare", str(ledger))
        planted = {"info/grafts": f"{self.later}\n", "shallow": f"{self.later}\n"}
        for name, text in planted.items():
            with self.subTest(planted=name):
                (self.clone / name).parent.mkdir(exist_ok=True)
                (self.clone / name).write_text(text)
                with self.assertRaises(AppendFailed):
                    import_commits(ledger, self.clone, [self.later])
                (self.clone / name).unlink()
        self.assertNotEqual(run(ledger, "cat-file", "-e", self.later).returncode, 0, "nothing was retained")
        shallow = self.root / "shallow.git"
        git(self.root, "clone", "--quiet", "--bare", "--depth", "1", "file://" + str(self.product), str(shallow))
        with self.assertRaises(AppendFailed):
            import_commits(ledger, shallow, [self.later])
        with mock.patch.object(append.os.path, "lexists", lambda path: False), self.assertRaises(AppendFailed) as why:
            import_commits(ledger, shallow, [self.later])
        self.assertIn("incomplete", str(why.exception), "the completeness check catches what the guard would")
        import_commits(ledger, self.clone, [self.later])
        self.assertIs(ancestry(ledger)(self.baseline, self.later), True)

    def test_the_mutants_are_detected(self) -> None:
        (self.clone / "info").mkdir(exist_ok=True)
        (self.clone / "info" / "grafts").write_text(f"{self.later}\n")
        original = content_git._environment
        for dropped in ("GIT_GRAFT_FILE",):
            with self.subTest(dropped=dropped), mock.patch.object(
                    content_git, "_environment", lambda d=dropped: {k: v for k, v in original().items() if k != d}):
                self.assertIsNot(ancestry(self.clone)(self.baseline, self.later), True, "the mutant loses the answer")
        (self.clone / "info" / "grafts").unlink()
        (self.clone / "shallow").write_text(self.later + "\n")
        with mock.patch.object(content_git, "_environment",
                               lambda: {k: v for k, v in original().items() if k != "GIT_SHALLOW_FILE"}):
            self.assertIs(ancestry(self.clone)(self.baseline, self.later), False, "the mutant is wrong")

    def test_the_hardening_is_on_every_reader_command(self) -> None:
        """Structural, for what has no observable effect on these commands: no user configuration (``HOME``,
        ``GIT_CONFIG_GLOBAL``), no hooks, fsmonitor's empty value and no commit-graph. A forged commit-graph file
        is not built here; the reader does not read one."""

        env = content_git._environment()
        self.assertNotIn("HOME", env)
        self.assertEqual(env["GIT_CONFIG_GLOBAL"], os.devnull)
        self.assertFalse(os.path.lexists(env["GIT_GRAFT_FILE"]))
        self.assertEqual(env["GIT_GRAFT_FILE"], env["GIT_SHALLOW_FILE"])
        options = content_git._NO_REPLACE
        pairs = {options[i + 1] for i in range(0, len(options), 2)}
        self.assertEqual(pairs, {"core.useReplaceRefs=false", "core.hooksPath=" + os.devnull, "core.fsmonitor=",
                                 "core.commitGraph=false", "protocol.allow=never"})
        self.assertEqual(clone_boundary.HARDENED, options, "clone_boundary carries the same values")
        self.assertEqual(clone_boundary.ENV, {**env, "GIT_OPTIONAL_LOCKS": "0"})


class LazyFetch(Hostile):
    """The 11b check's SERIOUS CHALLENGE (GR41, GR43): a clone configured as a partial clone starts a lazy fetch on
    a missing object, running its promisor remote's ``uploadpack`` command. ``protocol.allow=never`` stops it, and the
    empty ``GIT_ALLOW_PROTOCOL`` stops it also where the repository allows the transport by name (Phase H HR7)."""

    def setUp(self) -> None:
        super().setUp()
        uploadpack = self.script(self.root / "bin" / "lazy", "lazy-fetch", run_args=True)
        for key, value in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"),
                           ("remote.origin.promisor", "true"), ("remote.origin.url", f"file://{self.product}"),
                           ("remote.origin.uploadpack", f"{uploadpack} git-upload-pack")):
            git(self.root, "config", "--file", str(self.clone / "config"), key, value)
        self.missing = "3" * 40

    def test_the_readers_start_no_lazy_fetch(self) -> None:
        run(self.clone, "cat-file", "-e", self.missing, env=control_env(GIT_NO_REPLACE_OBJECTS="1"))
        self.assertIn("lazy-fetch", self.fired(), "control: the vector runs its program")
        self.clear()
        with self.hostile_home():
            with self.assertRaises(content_git.GitReadError):
                read_tree(self.clone, self.missing)
            self.assertIsNone(commit_parents(self.clone)(self.missing))
            self.assertIsNone(ancestry(self.clone)(self.missing, self.later))
            self.assertEqual(read_tree(self.clone, self.later), read_tree(self.product, self.later), "present reads")
            before = self.root / "lazy-before.json"
            self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(self.clone), "--out",
                                                  str(before)]), 0)
        self.assertEqual(self.fired(), [], "nothing runs")
        options = list(content_git._NO_REPLACE)
        at = options.index("protocol.allow=never")
        del options[at - 1: at + 1]
        original = content_git._environment
        without = mock.patch.object(content_git, "_environment", lambda: {
            k: v for k, v in original().items() if k != "GIT_ALLOW_PROTOCOL"})
        with mock.patch.object(content_git, "_NO_REPLACE", options), without, \
                self.assertRaises(content_git.GitReadError):
            read_tree(self.clone, self.missing)
        self.assertIn("lazy-fetch", self.fired(), "the mutant without either value runs it")
        self.clear()
        git(self.root, "config", "--file", str(self.clone / "config"), "protocol.file.allow", "always")
        with self.assertRaises(content_git.GitReadError):
            read_tree(self.clone, self.missing)
        self.assertEqual(self.fired(), [], "a transport allowed by name stays closed")
        with without, self.assertRaises(content_git.GitReadError):
            read_tree(self.clone, self.missing)
        self.assertIn("lazy-fetch", self.fired(), "the mutant with the option alone runs it")


class FsmonitorFalse(unittest.TestCase):
    """B4 of revision 60's check: on Git before 2.36, ``core.fsmonitor=false`` names a program to run."""

    def test_false_runs_a_program_and_the_empty_value_does_not(self) -> None:
        version = subprocess.run(["git", "--version"], capture_output=True, text=True, check=True).stdout.split()[2]
        major, minor = (int(p) for p in version.split(".")[:2])
        if (major, minor) >= (2, 36):
            self.skipTest(f"Git {version} reads core.fsmonitor=false as a boolean")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            git(root, "init", "--quiet", str(repo))
            (repo / "f").write_text("f\n")
            git(repo, "add", "f")
            mark = root / "mark"
            (root / "bin").mkdir()
            (root / "bin" / "false").write_text(f'#!/bin/sh\necho fired >> "{mark}"\nexit 1\n')
            (root / "bin" / "false").chmod(0o755)
            env = control_env(PATH=f"{root / 'bin'}:{os.environ['PATH']}")
            run(repo, "-c", "core.fsmonitor=", "status", env=env)
            self.assertFalse(mark.exists(), "the empty value runs nothing")
            run(repo, "-c", "core.fsmonitor=false", "status", env=env)
            self.assertTrue(mark.exists(), "the mutant runs a program named false")


def old_fetch(ledger_repo, source_repo, commits, _locks) -> None:
    """The fetch as it was before GR41, by the command and environment the ledger's runner had before Phase H HR7: the
    user's ``HOME`` and configuration, hooks and every transport."""

    env = {**{k: os.environ[k] for k in ("PATH", "HOME", "SYSTEMROOT") if k in os.environ},
           "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1"}
    result = subprocess.run(["git", *append._DURABLE, "-C", str(ledger_repo), "fetch", "--quiet", "--no-tags",
                             str(source_repo), *commits], capture_output=True, check=False, env=env)
    if result.returncode != 0:
        raise AppendFailed(result.stderr.decode("utf-8", "replace").strip())


class FetchMutants(Hostile):
    def test_the_old_fetch_runs_the_user_level_hook(self) -> None:
        ledger = self.root / "mutant-ledger.git"
        git(self.root, "init", "--quiet", "--bare", str(ledger))

        with self.hostile_home(), mock.patch.object(append, "_fetch_product", old_fetch):
            import_commits(ledger, self.clone, [self.later])
        self.assertIn("user-packobjects", self.fired(), "the unhardened fetch is detected")

    def test_a_product_path_is_never_an_option(self) -> None:
        ledger = self.root / "option-ledger.git"
        git(self.root, "init", "--quiet", "--bare", str(ledger))
        hostile = f"--upload-pack={self.script(self.root / 'bin' / 'upload', 'upload-pack-option')}"
        cwd = os.getcwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, cwd)
        with self.assertRaises(AppendFailed):
            import_commits(ledger, Path(hostile), [self.later])
        self.assertNotIn("upload-pack-option", self.fired())

        with mock.patch.object(append, "_fetch_product", old_fetch), self.assertRaises(AppendFailed):
            import_commits(ledger, Path(hostile), [self.later])
        self.assertIn("upload-pack-option", self.fired(), "the mutant without -- and an absolute path runs it")


class FailsClosed(GenesisFixture):
    """GR41: a fetch the product repository refuses (as Git's ownership check does once the user's
    ``safe.directory`` is no longer read) halts a retention. A base is left unproven where the product cannot be read,
    and halts Admission where it can (Phase H H9R5)."""

    def test_a_refused_fetch_halts_retention_and_proves_no_base(self) -> None:
        from ssds.admission.engine import Admission, AdmissionHalted

        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        (self.product / "n.txt").write_text("n\n")
        moved = commit(self.product, "moved")
        admission = Admission(self.home, "demo", self.trees, product=self.product)
        refusal = AppendFailed("fatal: detected dubious ownership in repository")
        with mock.patch.object(append, "_fetch_product", side_effect=refusal):
            with self.assertRaises(AdmissionHalted):
                admission._retain([moved])
            with self.assertRaises(AdmissionHalted):
                admission._make_available(moved)
        (self.product / ".git").chmod(0)
        self.addCleanup((self.product / ".git").chmod, 0o755)
        with self.assertRaises(AdmissionHalted):
            admission._retain([moved])
        self.assertIsNone(admission._make_available(moved))
        ledger = self.home.ledger_repository("demo")
        self.assertNotEqual(run(ledger, "cat-file", "-e", moved).returncode, 0, "nothing was imported")


class CloneBoundary(GenesisFixture):
    """GR42: the clone check snapshots without Git, compares, and refuses what it cannot bracket soundly."""

    def setUp(self) -> None:
        super().setUp()
        self.clone = self.root / "clone.git"
        git(self.root, "clone", "--quiet", "--bare", str(self.product), str(self.clone))
        self.before = self.root / "before.json"

    def snap(self) -> int:
        return clone_boundary.main(["snapshot", "--repository", str(self.clone), "--out", str(self.before)])

    def compare(self) -> int:
        return clone_boundary.main(["compare", "--repository", str(self.clone), "--before", str(self.before)])

    def test_unchanged_compares_equal(self) -> None:
        self.assertEqual(self.snap(), 0)
        self.assertEqual(self.compare(), 0)

    def test_every_kind_of_change_is_seen(self) -> None:
        changes = {
            "config": lambda: git(self.root, "config", "--file", str(self.clone / "config"), "x.y", "z"),
            "hook": lambda: (self.clone / "hooks" / "post-update").write_text("#!/bin/sh\n"),
            "ref": lambda: git(self.clone, "update-ref", "refs/heads/extra", self.baseline),
            "object": lambda: git(self.clone, "hash-object", "-w", "--stdin", data=b"new object\n"),
            "head": lambda: (self.clone / "HEAD").write_text("ref: refs/heads/other\n"),
            "mode": lambda: (self.clone / "config").chmod(0o600),
            "top mode": lambda: self.clone.chmod(0o700),
            "same bytes": lambda: os.utime(self.clone / "config", ns=(1, 1)),
        }
        for label, change in changes.items():
            with self.subTest(change=label):
                if self.before.exists():
                    self.before.unlink()
                self.assertEqual(self.snap(), 0)
                change()
                self.assertEqual(self.compare(), 1)

    def test_refusals(self) -> None:
        cases = {
            "alternates": lambda: (self.clone / "objects" / "info" / "alternates").write_text("/elsewhere\n"),
            "http-alternates": lambda: (self.clone / "objects" / "info" / "http-alternates").write_text("x\n"),
            "grafts": lambda: ((self.clone / "info").mkdir(exist_ok=True),
                               (self.clone / "info" / "grafts").write_text(self.baseline + "\n")),
            "shallow": lambda: (self.clone / "shallow").write_text(self.baseline + "\n"),
            "commondir": lambda: (self.clone / "commondir").write_text("..\n"),
            "symlink": lambda: (self.clone / "linked").symlink_to(self.root),
        }
        for label, plant in cases.items():
            with self.subTest(refused=label):
                shutil.rmtree(self.clone)
                git(self.root, "clone", "--quiet", "--bare", str(self.product), str(self.clone))
                if self.before.exists():
                    self.before.unlink()
                plant()
                self.assertEqual(self.snap(), 2)
                self.assertFalse(self.before.exists())
        self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(self.product),
                                              "--out", str(self.before)]), 2, "a non-bare repository is refused")
        self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(self.product / ".git"),
                                              "--out", str(self.before)]), 2, "so is a working tree's .git")
        self.assertFalse(self.before.exists())
        missing = self.root / "missing.json"
        self.assertEqual(clone_boundary.main(["compare", "--repository", str(self.product / ".git"),
                                              "--before", str(missing)]), 2, "a missing snapshot is refused")
        shutil.rmtree(self.clone)
        git(self.root, "clone", "--quiet", "--bare", str(self.product), str(self.clone))
        self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(self.clone),
                                              "--out", str(self.clone / "inside.json")]), 2)
        self.assertEqual(self.snap(), 0)
        self.assertEqual(self.snap(), 2, "a snapshot is never overwritten")
        (self.clone / "linked").symlink_to(self.root)
        self.assertEqual(self.compare(), 2, "a refusal at compare time is never 'unchanged'")
        (self.clone / "linked").unlink()
        self.assertEqual(self.compare(), 0)
        other = self.root / "other.git"
        git(self.root, "clone", "--quiet", "--bare", str(self.product), str(other))
        self.assertEqual(clone_boundary.main(["compare", "--repository", str(other), "--before", str(self.before)]),
                         1, "a snapshot of another clone is a difference")
        for malformed in ("[]", '{"schema": "ssds-clone-boundary/2", "files": []}',
                          '{"schema": "ssds-clone-boundary/2", "files": {"config": "x"}}'):
            with self.subTest(malformed=malformed):
                self.before.write_text(malformed + "\n")
                self.assertEqual(self.compare(), 2, "a malformed snapshot is refused")

    def test_the_alternates_control_reads_from_elsewhere(self) -> None:
        """Positive control for the alternates refusal: an object only in the alternate is readable through the
        clone, so a clone carrying one would read from outside the bracket."""

        elsewhere = self.root / "elsewhere.git"
        git(self.root, "init", "--quiet", "--bare", str(elsewhere))
        oid = git(elsewhere, "hash-object", "-w", "--stdin", data=b"only elsewhere\n")
        self.assertNotEqual(run(self.clone, "cat-file", "-e", oid).returncode, 0)
        (self.clone / "objects" / "info" / "alternates").write_text(str(elsewhere / "objects") + "\n")
        self.assertEqual(run(self.clone, "cat-file", "-e", oid).returncode, 0)

    def test_the_blind_mutants_are_detected(self) -> None:
        original = clone_boundary.fingerprint
        for blind in ("config", "hooks"):
            with self.subTest(blind=blind):
                if self.before.exists():
                    self.before.unlink()

                def mutant(root, blind=blind):
                    return {k: v for k, v in original(root).items() if not k.startswith(blind)}

                with mock.patch.object(clone_boundary, "fingerprint", mutant):
                    self.assertEqual(self.snap(), 0)
                    target = self.clone / ("config" if blind == "config" else "hooks/post-update")
                    target.write_text(target.read_text() + "\n# changed\n" if target.exists() else "#!/bin/sh\n")
                    self.assertEqual(self.compare(), 0, "the blind mutant misses the change")
                self.assertEqual(self.compare(), 1, "the real check sees it")
        with mock.patch.object(clone_boundary, "REFUSED_FILES", ()):
            (self.clone / "objects" / "info" / "alternates").write_text("/elsewhere\n")
            self.before.unlink()
            self.assertEqual(self.snap(), 0, "the mutant brackets a clone with alternates")
        self.before.unlink()
        self.assertEqual(self.snap(), 2)


if __name__ == "__main__":
    unittest.main()
