"""Phase G step 13d: subtree sharing in the tree reader (plan §3.12, GR67-GR71; SD-347, SD-350 to SD-352).

``TreeReader.tree`` assembles a canonical tree from its directories' listings, read through two auxiliary readers and
cached per reader, and runs today's sequence (``ls-tree``, its parsing, then ``self.commit``) for anything else. The
reference is the same reader with the class switch off, which is today's sequence. Trees are compared as exact
ordered records ``(path, mode, identity, size, gitlink data)`` plus ``identity``, never by ``Tree`` equality, which
short-circuits on equal identities and ignores sizes. Every case asserts the path taken through the reader's
counters. Test 8 runs each named mutant, made by rewriting one method's source, and requires a check to fail.

Fixtures are Git-built scratch repositories below TMPDIR, with raw objects written by ``hash-object --literally``.
"""

from __future__ import annotations

import contextlib
import dataclasses
import gc
import inspect
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from collections import OrderedDict
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from ssds.content import git as content_git
from ssds.content import store
from ssds.content.git import GitReadError, ObjectReadFailed, TreeReader
from ssds.ledger import resources
from ssds.ledger.qualification import ResourceExhausted

from ._fixtures import git, human_key
from .test_phase_g_step11c import _load

perf_harness = sys.modules.get("perf_harness") or _load("perf_harness")
SHAPE = ["--files", "60", "--megabytes", "0.2", "--commits", "12", "--baseline-index", "2", "--merge-every", "4",
         "--seed", "7"]
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
GITLINK = "1234567890abcdef1234567890abcdef12345678"
AUTHOR = b"author a <a@a.invalid> 0 +0000\ncommitter a <a@a.invalid> 0 +0000\n\nm\n"


# -- helpers ----------------------------------------------------------------------------------------------------------

@contextlib.contextmanager
def sharing(on: bool):
    saved = TreeReader.SHARING
    TreeReader.SHARING = on
    try:
        yield
    finally:
        TreeReader.SHARING = saved


@contextlib.contextmanager
def bounds(listings: int, interned: int, answers: int):
    saved = (TreeReader.LISTING_UNITS, TreeReader.INTERNED, TreeReader.ANSWERS)
    TreeReader.LISTING_UNITS, TreeReader.INTERNED, TreeReader.ANSWERS = listings, interned, answers
    try:
        yield
    finally:
        TreeReader.LISTING_UNITS, TreeReader.INTERNED, TreeReader.ANSWERS = saved


def records(tree) -> tuple[list, str | None]:
    return ([(path, e.mode, e.oid, e.size, e.data if e.mode == "160000" else None) for path, e in tree.items()],
            tree.identity)


def outcome(call) -> tuple:
    try:
        return ("ok", records(call()))
    except (Exception, ObjectReadFailed) as exc:  # noqa: BLE001 - the outcome compared, type and message
        return ("raise", type(exc).__name__, str(exc))


@contextlib.contextmanager
def mutant(owner, name: str, *changes: tuple[str, str]):
    """``owner.name`` replaced by its own source with each ``(old, new)`` applied once, compiled in its module's
    globals, so the mutant raises and catches the module's real classes."""

    function = owner.__dict__[name]
    source = inspect.getsource(function)
    for old, new in changes:
        if source.count(old) != 1:
            raise AssertionError(f"mutant text not found once in {name}: {old!r}")
        source = source.replace(old, new)
    source = textwrap.dedent(source)
    namespace = dict(sys.modules[function.__module__].__dict__)
    exec(compile(source, f"<mutant {name}>", "exec"), namespace)  # noqa: S102 - the test's own mutant
    with mock.patch.object(owner, name, namespace[name]):
        yield


def loose(repo: Path, oid: str) -> Path:
    return repo / "objects" / oid[:2] / oid[2:]


class Repo:
    """A bare scratch repository with loose objects only (no automatic packing)."""

    def __init__(self, root: Path, name: str) -> None:
        self.path = root / name
        git(root, "init", "--quiet", "--bare", str(self.path))
        git(self.path, "config", "gc.auto", "0")

    def blob(self, data: bytes) -> str:
        return git(self.path, "hash-object", "-w", "--stdin", data=data)

    def raw(self, kind: str, body: bytes) -> str:
        return git(self.path, "hash-object", "-t", kind, "--literally", "-w", "--stdin", data=body)

    def tree(self, entries: list[tuple[str, str, str]]) -> str:
        """A canonical tree object from ``(mode, name, identity)``, Git-sorted by ``mktree``."""

        kinds = {"40000": "tree", "160000": "commit"}
        data = b"".join(f"{mode} {kinds.get(mode, 'blob')} {oid}\t".encode() + name.encode("utf-8", "surrogateescape")
                        + b"\0" for mode, name, oid in entries)
        return git(self.path, "mktree", "-z", "--missing", data=data)

    def raw_tree(self, entries: list[tuple[bytes, bytes, str]]) -> str:
        """A tree object written exactly as given (any order, mode or name)."""

        return self.raw("tree", b"".join(mode + b" " + name + b"\0" + bytes.fromhex(oid) for mode, name, oid in entries))

    def commit(self, tree: str, *parents: str, token: bytes | None = None) -> str:
        head = b"tree " + (token if token is not None else tree.encode()) + b"\n"
        head += b"".join(b"parent " + p.encode() + b"\n" for p in parents)
        return self.raw("commit", head + AUTHOR)

    def delete(self, oid: str) -> None:
        loose(self.path, oid).unlink()

    def copy_object(self, other: Repo, oid: str) -> None:
        target = loose(other.path, oid)
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(loose(self.path, oid), target)


class _Scratch(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        store.empty()
        self.addCleanup(store.empty)
        self.addCleanup(self.assertEqual, TreeReader.SHARING, True, "the switch is restored")

    def reader(self, repo: Repo) -> TreeReader:
        made = TreeReader(repo.path)
        self.addCleanup(made.close)
        return made

    def both(self, repo: Repo, commit: str) -> tuple[tuple, dict, tuple, dict]:
        """``(shared outcome, its counters, reference outcome, its counters)``, each with a fresh reader."""

        on = self.reader(repo)
        got = outcome(lambda: on.tree(commit))
        off = self.reader(repo)
        with sharing(False):
            expected = outcome(lambda: off.tree(commit))
        return got, dict(on.stats), expected, dict(off.stats)

    def assertFallback(self, repo: Repo, commit: str, cause: str | None = None) -> tuple:
        got, stats, expected, reference = self.both(repo, commit)
        self.assertEqual(got, expected)
        self.assertNotIn("shared", stats, "the shared path declined")
        self.assertEqual(stats.get("ls_tree"), 1, "today's sequence ran")
        if cause is not None:
            self.assertEqual([k for k in stats if k.startswith("fallback_")], ["fallback_" + cause])
        self.assertEqual(reference, {"ls_tree": 1})
        return got


# -- the canonical fixture ----------------------------------------------------------------------------------------------

class Canonical(_Scratch):
    """Test 1's fixture: one repository whose commits cover every entry kind and the shared shapes."""

    def build(self) -> tuple[Repo, list[str]]:
        repo = Repo(self.root, "canon.git")
        b = {name: repo.blob(name.encode() * 3) for name in ("a", "b", "c", "d", "e", "x", "link-target")}
        empty = repo.tree([])
        self.assertEqual(empty, EMPTY_TREE)
        inner = repo.tree([("100644", "z", b["c"]), ("100755", "run", b["d"])])
        shared = repo.tree([("100644", "x", b["x"]), ("40000", "inner", inner)])
        other = repo.tree([("100644", "x", b["e"])])
        names = repo.tree([("100644", "é", b["a"]), ("100644", "sp ace", b["b"]), ("100644", "t\tab", b["c"]),
                           ("100644", "new\nline", b["d"])])
        first = repo.tree([
            ("100644", "a-b", b["a"]), ("100644", "a.b", b["b"]), ("40000", "a", repo.tree([("100644", "x", b["c"])])),
            ("120000", "link", b["link-target"]), ("100755", "tool", b["d"]), ("160000", "sub", GITLINK),
            ("40000", "empty", empty), ("40000", "deep", repo.tree([("40000", "empty2", empty),
                                                                   ("40000", "s", shared)])),
            ("40000", "s1", shared), ("40000", "s2", shared), ("40000", "names", names), ("40000", "p", shared)])
        second = repo.tree([("100644", "a-b", b["e"]), ("40000", "s1", shared), ("40000", "s2", shared),
                            ("40000", "p", other), ("40000", "names", names)])
        third = repo.tree([("40000", "p", shared), ("40000", "q", other), ("40000", "names", names)])
        c1 = repo.commit(first)
        c2 = repo.commit(second, c1)
        c3 = repo.commit(third, c2)
        return repo, [c1, c2, c3]

    def check_canonical_parity(self) -> None:
        repo, commits = self.build()
        on, off = self.reader(repo), self.reader(repo)
        for commit in commits + commits:
            got = outcome(lambda: on.tree(commit))
            with sharing(False):
                expected = outcome(lambda: off.tree(commit))
            self.assertEqual(got, expected)
            self.assertEqual(got[0], "ok")
        self.assertEqual(on.stats.get("shared"), 6, on.stats)
        self.assertNotIn("ls_tree", on.stats)
        self.assertEqual([k for k in on.stats if k.startswith("fallback_")], [])
        first = {path for path, *_ in outcome(lambda: on.tree(commits[0]))[1][0]}
        self.assertEqual({p for p in first if p.startswith(("empty", "deep/empty2"))}, set(), "empty subtrees")
        self.assertEqual(first, {"a-b", "a.b", "a/x", "link", "tool", "sub", "deep/s/x", "deep/s/inner/z",
                                 "deep/s/inner/run", "s1/x", "s1/inner/z", "s1/inner/run", "s2/x", "s2/inner/z",
                                 "s2/inner/run", "names/é", "names/sp ace", "names/t\tab", "names/new\nline", "p/x",
                                 "p/inner/z", "p/inner/run"})
        self.assertGreater(on._listings.hits, 0, "subtrees were shared")

    def test_1_canonical_parity(self) -> None:
        self.check_canonical_parity()


# -- 2. each non-canonical case falls back alone ---------------------------------------------------------------------

class NonCanonical(_Scratch):
    def setUp(self) -> None:
        super().setUp()
        self.repo = Repo(self.root, "odd.git")
        self.a, self.b = self.repo.blob(b"aaa\n"), self.repo.blob(b"bbb\n")
        self.dir = self.repo.tree([("100644", "x", self.a)])

    def raw_commit(self, entries) -> str:
        return self.repo.commit(self.repo.raw_tree(entries))

    def check_duplicate(self) -> None:
        commit = self.raw_commit([(b"100644", b"a", self.a), (b"40000", b"a", self.dir)])
        self.assertFallback(self.repo, commit, "predicate")

    def check_out_of_order(self) -> None:
        commit = self.raw_commit([(b"100644", b"b", self.b), (b"100644", b"a", self.a)])
        self.assertFallback(self.repo, commit, "predicate")

    def check_legacy_mode(self, mode: bytes = b"100664") -> None:
        commit = self.raw_commit([(mode, b"f", self.a)])
        got = self.assertFallback(self.repo, commit, "predicate")
        self.assertEqual(got[0], "ok", "Git canonicalizes the mode in today's listing")

    def check_missing_blob(self) -> None:
        absent = "0" * 39 + "1"
        commit = self.repo.commit(self.repo.tree([("100644", "f", self.a), ("100644", "g", absent)]))
        self.assertFallback(self.repo, commit, "missing")

    def check_blob_mode_naming_a_tree(self) -> None:
        commit = self.raw_commit([(b"100644", b"f", self.dir)])
        self.assertFallback(self.repo, commit, "type")

    def check_tree_mode_naming_a_blob(self) -> None:
        commit = self.raw_commit([(b"40000", b"d", self.a)])
        with mock.patch.object(TreeReader, "_object", autospec=True, side_effect=TreeReader._object) as streamed:
            self.assertFallback(self.repo, commit, "type")
        self.assertNotIn(self.a, [call.args[1] for call in streamed.call_args_list], "trees never streams a blob")

    def test_2_each_case_alone(self) -> None:
        self.check_duplicate()
        self.check_out_of_order()
        self.check_legacy_mode(b"100664")
        self.check_legacy_mode(b"100744")
        self.check_missing_blob()
        absent_tree = "0" * 39 + "2"
        self.assertFallback(self.repo, self.raw_commit([(b"40000", b"d", absent_tree), (b"100644", b"f", self.a)]),
                            "missing")
        self.assertFallback(self.repo, self.repo.commit(absent_tree), "missing")
        two = [self.raw_commit([(b"40000", b"d", absent_tree), (b"100644", name, self.a)]) for name in (b"e", b"f")]
        on, off = self.reader(self.repo), self.reader(self.repo)
        for commit in two:
            got = outcome(lambda: on.tree(commit))
            with sharing(False):
                self.assertEqual(got, outcome(lambda: off.tree(commit)))
        self.assertEqual((on.stats.get("fallback_missing"), on.stats.get("shared")), (2, None))
        self.check_blob_mode_naming_a_tree()
        self.check_tree_mode_naming_a_blob()
        for name in (b"\xff", b"a\\b", b".."):
            with self.subTest(name=name):
                self.assertFallback(self.repo, self.raw_commit([(b"100644", name, self.a)]), "predicate")


# -- 3. the root --------------------------------------------------------------------------------------------------------

class Root(_Scratch):
    def setUp(self) -> None:
        super().setUp()
        self.repo = Repo(self.root, "root.git")
        self.tree = self.repo.tree([("100644", "f", self.repo.blob(b"f\n"))])

    def check_short_commit(self) -> None:
        for body in (b"tree " + self.tree.encode() + b"\n", b"tree " + self.tree.encode()):
            self.assertFallback(self.repo, self.repo.raw("commit", body))

    def check_uppercase(self) -> None:
        commit = self.repo.commit(self.tree, token=self.tree.upper().encode())
        got = self.assertFallback(self.repo, commit, "root")
        self.assertEqual(got[0], "ok")
        self.assertEqual(got[1][1], self.tree.upper(), "identity is today's, from the commit body")

    def test_3_root(self) -> None:
        self.check_short_commit()
        self.check_uppercase()
        self.assertFallback(self.repo, self.repo.commit(self.tree, token=self.tree.encode() + b"x"))
        tag = self.repo.raw("tag", f"object {self.repo.commit(self.tree)}\ntype commit\ntag t\n"
                                   "tagger a <a@a.invalid> 0 +0000\n\nt\n".encode())
        self.assertEqual(self.assertFallback(self.repo, tag, "type")[1][1], None)
        got = self.assertFallback(self.repo, self.tree, "type")
        self.assertEqual(got[1][1], None, "a bare tree identity has no identity")


# -- 4. precedence and auxiliary failures ------------------------------------------------------------------------------

class Tripwire(BaseException):
    pass


class Failures(_Scratch):
    def setUp(self) -> None:
        super().setUp()
        self.repo = Repo(self.root, "f.git")
        self.blobs = [self.repo.blob(f"{n}\n".encode()) for n in range(6)]
        self.sub = self.repo.tree([("100644", "y", self.blobs[1])])
        self.c1 = self.repo.commit(self.repo.tree([("100644", "x", self.blobs[0]), ("40000", "d", self.sub)]))
        self.c2 = self.repo.commit(self.repo.tree([("100644", "x", self.blobs[2]), ("40000", "e", self.sub)]))
        self.c3 = self.repo.commit(self.repo.tree([("100644", "z", self.blobs[3])]))
        self.other = Repo(self.root, "other.git")
        ob = self.other.blob(b"o\n")
        self.oc = self.other.commit(self.other.tree([("100644", "o", ob)]))

    def dead_primary(self, reader: TreeReader) -> None:
        reader.commit(self.c3)
        reader._process.kill()
        reader._process.wait()

    def check_dead_primary_canonical(self) -> None:
        on, off = self.reader(self.repo), self.reader(self.repo)
        self.dead_primary(on)
        self.dead_primary(off)
        got = outcome(lambda: on.tree(self.c1))
        with sharing(False):
            expected = outcome(lambda: off.tree(self.c1))
        self.assertEqual(got, expected)
        self.assertEqual(got[1], "ObjectReadFailed")
        self.assertNotIn("ls_tree", on.stats, "the shared listing succeeded; the terminal call raised")

    def test_4a_dead_primary(self) -> None:
        legacy = self.repo.commit(self.repo.raw_tree([(b"100664", b"f", self.blobs[4])]))
        absent = self.repo.commit(self.repo.tree([("100644", "g", "0" * 39 + "3")]))
        for commit, kind in ((legacy, "ObjectReadFailed"), (absent, "GitReadError")):
            on, off = self.reader(self.repo), self.reader(self.repo)
            self.dead_primary(on)
            self.dead_primary(off)
            got = outcome(lambda: on.tree(commit))
            with sharing(False):
                self.assertEqual(got, outcome(lambda: off.tree(commit)))
            self.assertEqual(got[1], kind)
        self.check_dead_primary_canonical()

    def auxiliary_case(self, break_it) -> None:
        reader = self.reader(self.repo)
        reader.tree(self.c3)  # starts both auxiliaries
        meta, trees = reader._meta, reader._trees
        break_it(reader)
        got = outcome(lambda: reader.tree(self.c1))
        off = self.reader(self.repo)
        with sharing(False):
            self.assertEqual(got, outcome(lambda: off.tree(self.c1)))
        self.assertEqual(reader.stats.get("fallback_auxiliary"), 1, reader.stats)
        self.assertFalse(reader._sharing)
        self.assertIsNone(reader._meta)
        for process in (meta, trees):
            self.assertIsNotNone(process.poll(), "both auxiliaries closed")
        before = reader.stats.get("ls_tree", 0)
        reader.tree(self.c2)
        self.assertEqual(reader.stats["ls_tree"], before + 1, "sharing is off for this reader")
        elsewhere = self.reader(self.other)
        elsewhere.tree(self.oc)
        self.assertEqual(elsewhere.stats.get("shared"), 1, "another repository's reader still shares")

    def check_wrong_echo(self) -> None:
        real = TreeReader._ask

        def wrong(this, process, token):
            fields = real(this, process, token)
            if token == self.blobs[0]:
                fields[0] = self.blobs[5]
            return fields

        with mock.patch.object(TreeReader, "_ask", wrong):
            self.auxiliary_case(lambda reader: None)

    def check_malformed(self) -> None:
        real = TreeReader._ask

        def malformed(this, process, token):
            fields = real(this, process, token)
            return ["garbage"] if token == self.blobs[0] else fields

        with mock.patch.object(TreeReader, "_ask", malformed):
            self.auxiliary_case(lambda reader: None)

    def test_4b_each_auxiliary_failure(self) -> None:
        def kill(name):
            def broken(reader):
                process = getattr(reader, name)
                process.kill()
                process.wait()
            return broken

        def closed_pipe(reader):
            reader._meta.stdout.close()

        for name, how in (("meta", kill("_meta")), ("trees", kill("_trees")), ("pipe", closed_pipe)):
            with self.subTest(failure=name):
                self.auxiliary_case(how)
        with self.subTest(failure="wrong echo"):
            self.check_wrong_echo()
        with self.subTest(failure="malformed"):
            self.check_malformed()

    def test_4c_a_start_failing_after_the_other_started(self) -> None:
        real = subprocess.Popen
        started, failed = [], []

        def popen(argv, *args, **kwargs):
            if isinstance(argv, list) and argv[-1] == "--batch" and started and not failed:
                failed.append(argv)
                raise OSError("no more processes")
            made = real(argv, *args, **kwargs)
            if "--batch-check" in argv:
                started.append(made)
            return made

        reader = self.reader(self.repo)
        with mock.patch.object(subprocess, "Popen", popen):
            got = outcome(lambda: reader.tree(self.c1))
        off = self.reader(self.repo)
        with sharing(False):
            self.assertEqual(got, outcome(lambda: off.tree(self.c1)))
        self.assertEqual(reader.stats.get("fallback_auxiliary"), 1)
        self.assertEqual(len(started), 1)
        self.assertIsNotNone(started[0].poll(), "the started auxiliary was closed")

    def check_missing_keeps_sharing(self) -> None:
        absent = self.repo.commit(self.repo.tree([("100644", "g", "0" * 39 + "4")]))
        reader = self.reader(self.repo)
        reader.tree(self.c3)
        outcome(lambda: reader.tree(absent))
        self.assertEqual(reader.stats.get("fallback_missing"), 1)
        reader.tree(self.c1)
        self.assertEqual(reader.stats.get("shared"), 2, "sharing stays on after a predicate failure")

    def test_4d_missing_keeps_sharing(self) -> None:
        self.check_missing_keeps_sharing()

    @contextlib.contextmanager
    def schedule(self, reader: TreeReader, *, answer: bytes | None = None, delete: str | None = None,
                 vanish: bool = False):
        """A primary ``_read`` schedule for ``c1``: at its first request, optionally delete ``delete`` (and the
        commit itself when ``vanish``) and answer ``answer``; a second request for ``c1`` trips."""

        requests: list[str] = []
        real = TreeReader._read

        def read(this, oid):
            if this is reader:
                requests.append(oid)
                if oid == self.c1:
                    if requests.count(self.c1) > 1:
                        raise Tripwire("a second primary request")
                    if delete is not None:
                        self.repo.delete(delete)
                    if vanish:
                        self.repo.delete(self.c1)
                    if answer is not None:
                        return ("commit", answer)
            return real(this, oid)

        with mock.patch.object(TreeReader, "_read", read):
            yield requests

    def scheduled(self, sharing_on: bool, before: str | None = None, **schedule) -> tuple:
        """One fresh repository copy per arm, so a deletion in one arm leaves the other's store intact; ``before`` is
        deleted before the read."""

        arm = Repo(self.root, f"arm-{len(os.listdir(self.root))}.git")
        shutil.rmtree(arm.path / "objects")
        shutil.copytree(self.repo.path / "objects", arm.path / "objects")
        if before is not None:
            arm.delete(before)
        saved, self.repo = self.repo, arm
        try:
            reader = self.reader(arm)
            with self.schedule(reader, **schedule) as requests, sharing(sharing_on):
                got = outcome(lambda: reader.tree(self.c1))
            return got, list(requests), dict(reader.stats)
        finally:
            self.repo = saved

    def check_vanished_commit(self) -> None:
        on = self.scheduled(True, vanish=True)
        off = self.scheduled(False, vanish=True)
        self.assertEqual(on[0], off[0])
        self.assertEqual(on[0][0], "ok")
        self.assertIsNone(on[0][1][1], "identity=None, as today")
        self.assertEqual((on[1], on[2].get("shared")), ([self.c1], 1), "one primary request, the shared path")

    def check_disagreement(self) -> None:
        other_root = self.repo.tree([("100644", "q", self.blobs[5])])
        answer = b"tree " + other_root.encode() + b"\n" + AUTHOR
        for delete in (None, self.blobs[0]):  # no subTest: a check must raise for test 8
            if True:
                on = self.scheduled(True, answer=answer, delete=delete)
                off = self.scheduled(False, answer=answer, delete=delete)
                self.assertEqual(on[0], off[0])
                self.assertEqual(on[0][1][1], other_root, "identity from the one answer")
                self.assertEqual(on[1], off[1])
                self.assertEqual(on[1], [self.c1], "one primary request")
                self.assertEqual(on[2].get("shared"), 1)
        control_on = self.scheduled(True, before=self.blobs[0], answer=answer)
        control_off = self.scheduled(False, before=self.blobs[0], answer=answer)
        self.assertEqual(control_on[0], control_off[0])
        self.assertEqual(control_on[0][1], "GitReadError")
        self.assertEqual((control_on[1], control_off[1]), ([], []), "no primary request when the listing fails")
        self.assertEqual(control_on[2].get("fallback_missing"), 1, "its cold meta answer is missing")

    def test_4e_terminal_call_schedules(self) -> None:
        self.check_vanished_commit()
        self.check_disagreement()

    def check_direct_wrong_type(self) -> None:
        real = TreeReader._ask

        def typed(this, process, token):
            fields = real(this, process, token)
            if token == self.blobs[0] and len(fields) == 3:
                fields[1] = "tree"
            return fields

        reader = self.reader(self.repo)
        with mock.patch.object(TreeReader, "_ask", typed):
            reader.tree(self.c1)
        self.assertEqual(reader.stats.get("fallback_type"), 1)
        reader.tree(self.c3)
        self.assertEqual(reader.stats.get("shared"), 1, "a direct wrong type keeps sharing on")

    def check_peel_wrong_type(self) -> None:
        real = TreeReader._ask

        def typed(this, process, token):
            fields = real(this, process, token)
            if token == self.c1 + "^{tree}" and len(fields) == 3:
                fields[1] = "blob"
            return fields

        reader = self.reader(self.repo)
        with mock.patch.object(TreeReader, "_ask", typed):
            reader.tree(self.c1)
        self.assertEqual(reader.stats.get("fallback_auxiliary"), 1)
        reader.tree(self.c3)
        self.assertNotIn("shared", reader.stats, "a wrong-type peel turns sharing off")

    def test_4f_wrong_types(self) -> None:
        self.check_direct_wrong_type()
        self.check_peel_wrong_type()

    def check_primary_trace(self) -> None:
        reader = self.reader(self.repo)
        with self.schedule(reader) as requests:
            reader.tree(self.c1)
            reader.tree(self.c2)
        self.assertEqual(requests, [self.c1, self.c2], "only the terminal self.commit reaches the primary")
        self.assertEqual(reader.stats.get("shared"), 2)

    def test_4g_primary_trace_and_closed_reader(self) -> None:
        self.check_primary_trace()
        on, off = self.reader(self.repo), self.reader(self.repo)
        on.close()
        off.close()
        got = outcome(lambda: on.tree(self.c1))
        with sharing(False):
            self.assertEqual(got, outcome(lambda: off.tree(self.c1)))
        self.assertEqual(got[1], "ObjectReadFailed")

    def check_resource_exhausted(self) -> None:
        reader = self.reader(self.repo)
        with mock.patch.object(TreeReader, "_assemble", side_effect=ResourceExhausted("ceiling")), \
                self.assertRaises(ResourceExhausted):
            reader.tree(self.c1)

    def check_sentinel(self) -> None:
        class Sentinel(Exception):
            pass

        reader = self.reader(self.repo)
        with mock.patch.object(TreeReader, "_assemble", side_effect=Sentinel("inside")), \
                self.assertRaises(Sentinel):
            reader.tree(self.c1)
        self.assertEqual([k for k in reader.stats if k.startswith("fallback_")], [], "no fallback")

    def test_4h_exceptions_propagate(self) -> None:
        self.check_resource_exhausted()
        self.check_sentinel()


# -- 5. the composition -------------------------------------------------------------------------------------------------

class Compositions(_Scratch):
    """``Composition.trees`` and ``retained_trees`` (cli.py) over a ledger and a product repository, with the
    composition's own reader choice, memo and refusals; the home is a bare stand-in carrying the ledger path."""

    def setUp(self) -> None:
        super().setUp()
        self.home = self.root / "home"
        self.home.mkdir()
        self.product, self.ledger = Repo(self.root, "product.git"), Repo(self.root, "ledger.git")
        self.x = self.product.blob(b"shared blob\n")
        self.y = self.product.blob(b"y\n")
        self.subtree = self.product.tree([("100644", "x", self.x)])
        self.commits, self.own = {}, {}
        for name in "ABCDE":
            self.own[name] = self.product.blob(name.encode() + b"\n")
            root = self.product.tree([("40000", "s", self.subtree), ("100644", "own", self.own[name])])
            self.commits[name] = self.product.commit(root)
        only_root = self.product.tree([("100644", "p", self.y)])
        self.only_product = self.product.commit(only_root)
        only = {self.only_product, only_root, self.y}
        for directory in os.listdir(self.product.path / "objects"):
            if len(directory) == 2:
                for rest in os.listdir(self.product.path / "objects" / directory):
                    if directory + rest not in only:
                        self.product.copy_object(self.ledger, directory + rest)

    def composition(self, baseline: str | None = None):
        from ssds.cli import Composition

        made = Composition.__new__(Composition)
        made.access = SimpleNamespace(home=SimpleNamespace(root=self.home,
                                                           ledger_repository=lambda _id: self.ledger.path),
                                      ledger_id="pilot")
        made.repository = self.product.path
        made._baseline, made._baseline_checked = baseline, False
        made._readers, made._tree_memo = {}, OrderedDict()
        self.addCleanup(made.close)
        return made

    @staticmethod
    def sourced(call) -> tuple:
        try:
            tree = call()
        except (Exception, ObjectReadFailed) as exc:  # noqa: BLE001
            return ("raise", type(exc).__name__, str(exc))
        sources = {getattr(e, "_source", None) for e in tree.values()} - {None}
        return ("ok", records(tree), sorted(str(s.repository) for s in sources))

    def differential(self, action) -> tuple:
        got = action(self.composition)
        with sharing(False):
            expected = action(self.composition)
        self.assertEqual(got, expected)
        return got

    def test_5_the_composition_equals_the_reference(self) -> None:
        def baseline_guard(make):
            return self.sourced(lambda: make("0" * 40).trees(self.commits["A"]))

        self.assertEqual(self.differential(baseline_guard)[1], "Refused")
        ledger, product = str(self.ledger.path), str(self.product.path)
        self.assertEqual(self.differential(lambda make: self.sourced(lambda: make().trees(self.commits["A"])))[2],
                         [ledger])
        self.assertEqual(self.differential(lambda make: self.sourced(lambda: make().trees(self.only_product)))[2],
                         [product])
        self.ledger.delete(self.own["E"])
        self.assertEqual(self.differential(lambda make: self.sourced(lambda: make().trees(self.commits["E"])))[2],
                         [product], "a blob missing only from the ledger, read cold")
        self.assertEqual(self.differential(
            lambda make: self.sourced(lambda: make().retained_trees(self.commits["E"])))[1], "Refused",
            "ledger-only refusal though the product holds the bytes")
        absent_root = self.product.tree([("100644", "g", "0" * 39 + "5")])
        absent = self.product.commit(absent_root)
        for oid in (absent, absent_root):
            self.product.copy_object(self.ledger, oid)
        self.assertEqual(self.differential(lambda make: self.sourced(lambda: make().trees(absent)))[1], "Refused")

    def ledger_reader(self, composition) -> TreeReader:
        return composition._readers[self.ledger.path]

    def test_5_sd351_cached_reuse(self) -> None:
        """Warm A, delete the shared subtree's blob from the ledger, read B in the same composition: B is listed from
        the cache (the particular subtree reused); a new composition gives the reference's product fallback."""

        warm = self.composition()
        warm.trees(self.commits["A"])
        reader = self.ledger_reader(warm)
        self.ledger.delete(self.x)
        hits = reader._listings.hits
        asked = []
        real = TreeReader._ask

        def ask(this, process, token):
            asked.append(token)
            return real(this, process, token)

        with mock.patch.object(TreeReader, "_ask", ask):
            got = self.sourced(lambda: warm.trees(self.commits["B"]))
        self.assertEqual(got[2], [str(self.ledger.path)], "B from the cached answers")
        self.assertGreater(reader._listings.hits, hits, "the subtree's listing was reused")
        self.assertNotIn(self.x, asked, "x's presence answer was reused")
        self.assertNotIn(self.subtree, asked, "and the subtree's listing")
        self.assertEqual(reader.stats.get("shared"), 2)
        fresh = self.differential(lambda make: self.sourced(lambda: make().trees(self.commits["B"])))
        self.assertEqual(fresh[2], [str(self.product.path)], "a new composition falls back to the product")

    def check_evicted_and_emptied(self) -> None:
        for arm in ("evicted", "emptied"):  # no subTest: a check must raise for test 8
            if True:
                if not loose(self.ledger.path, self.x).exists():
                    self.product.copy_object(self.ledger, self.x)
                made = self.composition()
                made.trees(self.commits["A"])
                reader = self.ledger_reader(made)
                self.ledger.delete(self.x)
                if arm == "evicted":
                    reader._listings.discard(("s/", self.subtree))
                    reader._answers.discard(self.x)
                else:
                    store.empty()  # GR57's real emptying, which reaches every live reader's caches
                    self.assertEqual([len(c) for c in reader._caches], [0, 0, 0])
                key = self.commits["C"] if arm == "evicted" else self.commits["D"]
                got = self.sourced(lambda: made.trees(key))
                self.assertEqual(got[2], [str(self.product.path)], "the reference's product fallback")
                self.assertEqual(reader.stats.get("fallback_missing"), 1)

    def test_5_eviction_and_emptying(self) -> None:
        self.check_evicted_and_emptied()

    def check_restore(self) -> None:
        for route in ("retained", "unseen"):  # no subTest: a check must raise for test 8
            if True:
                if loose(self.ledger.path, self.x).exists():
                    self.ledger.delete(self.x)
                made = self.composition()
                first = self.sourced(lambda: made.retained_trees(self.commits["B"]) if route == "retained"
                                     else made.trees(self.commits["C"]))
                self.assertEqual(first[1 if route == "retained" else 2],
                                 "Refused" if route == "retained" else [str(self.product.path)], "cold, absent")
                reader = self.ledger_reader(made)
                self.assertEqual(reader.stats.get("fallback_missing"), 1)
                self.assertNotIn(self.x, reader._answers)
                self.product.copy_object(self.ledger, self.x)
                asked = []
                real = TreeReader._ask

                def ask(this, process, token):
                    asked.append(token)
                    return real(this, process, token)

                with mock.patch.object(TreeReader, "_ask", ask):
                    got = self.sourced(lambda: made.retained_trees(self.commits["B"]) if route == "retained"
                                       else made.trees(self.commits["D"]))
                self.assertIn(self.x, asked, "a fresh meta request for the restored blob")
                self.assertEqual(got[2], [str(self.ledger.path)])
                self.assertEqual(reader.stats.get("shared"), 1, "the shared path")

    def test_5_restore(self) -> None:
        self.check_restore()

    def test_8_negative_answer_cached(self) -> None:
        with mutant(TreeReader, "_answer", ('        if len(fields) == 2 and fields[0] == oid and fields[1] == '
                                            '"missing":\n            return None',
                                            '        if len(fields) == 2 and fields[0] == oid and fields[1] == '
                                            '"missing":\n            self._answers.put(oid, ("missing", 0))\n'
                                            '            return None')):
            killed(self, self.check_restore)


# -- 6. whole derivations -----------------------------------------------------------------------------------------------

def view_record(view) -> tuple:
    return (view.manifest_path, sorted(view.structure.decl.items(), key=repr), records(view.tree))


def change_record(change) -> tuple:
    return (change.absorption, change.position, change.paths, change.removed, view_record(change.base))


def derived_records(chain, trees, ancestry=None, parents=None) -> list:
    """At every prefix: the snapshot, the foreign changes, each absorption's base view and the intake proposals."""

    from ssds.derivation import Workflow, derive
    from ssds.derivation.queries import intake_proposals

    found = []
    for n in range(len(chain.entries)):
        support = derive(chain, trees, n, ancestry=ancestry, parents=parents)
        s = support.s
        w = Workflow(support)
        changes = s.foreign_changes
        bases = [(p, view_record(s.foreign_base(p))) for p in range(1, n + 1)
                 if chain.entries[p].entry.get("entry_kind") == "ABSORPTION"]
        found.append((n, [change_record(c) for c in changes], bases,
                      [intake_proposals(w, c) for c in changes]))
    return found


class Derivations(_Scratch):
    """Constructed histories (L8a's R139 ledgers: overtaken admissions, fences, recovery, known and unknown
    ancestry, renames and structural keys; a mode-only and file-directory history; a real adoption) with their trees
    written to Git and read through ``TreeReader`` with sharing on and off."""

    def git_backed(self, sc, ancestry) -> tuple[list, list]:
        from ._fixtures import chain_of
        from .test_phase_g_step13b import fast_import

        repo = Repo(self.root, f"h{len(os.listdir(self.root))}.git")
        commits = fast_import(repo.path, sc.trees)
        chain = chain_of("demo", sc.entries, sc.objects)
        arms = []
        for on in (True, False):
            reader = self.reader(repo)
            with sharing(on):
                arms.append((derived_records(chain, lambda c: reader.tree(commits[c]), ancestry), dict(reader.stats)))
        (got, on_stats), (expected, off_stats) = arms
        self.assertEqual(got, expected)
        self.assertNotIn("ls_tree", on_stats)
        self.assertNotIn("shared", off_stats)
        return got, [on_stats, off_stats]

    def test_6_l8a_histories(self) -> None:
        from . import test_gate_lift_l8a as l8a

        names = [n for n in dir(l8a.OvertakenBase) if n.startswith("test_") and "request_reasons" not in n
                 and "echo" not in n]
        self.assertGreaterEqual(len(names), 10)
        for name in names:
            with self.subTest(history=name):
                case = l8a.OvertakenBase(name)
                case.setUp()
                getattr(case, name)()
                ancestry = None if "no_graph" in name else case.g.ancestry
                got, _ = self.git_backed(case.sc, ancestry)
                self.assertTrue(got)

    def test_6_mode_only_and_file_directory_transitions(self) -> None:
        from ssds.content import Entry, Tree
        from . import test_gate_lift_l8a as l8a

        case = l8a.OvertakenBase("test_1_a_push_on_b_n_overtakes_the_integration")
        case.setUp()
        sc = case.sc
        base = dict(sc.trees[sc.head].items())
        path = "impl.md"
        self.assertIn(path, base)
        data = base[path].data
        rest = {p: e for p, e in base.items() if p != path}
        steps = [{**base, path: Entry("100755", data)},  # mode only
                 {**rest, path + "/inner.txt": Entry("100644", data)},  # a file becomes a directory
                 {**rest, path + "/inner.txt": Entry("100755", data)},  # mode only, inside it
                 {**base}]  # the directory becomes a file again
        parent = sc.head
        for step in steps:
            x = sc.add_tree(Tree(step))
            case.g.parent[x] = parent
            sc.observe(x)
            parent = x
        got, _ = self.git_backed(sc, case.g.ancestry)
        self.assertTrue(got[-1][1], "the transitions are foreign changes")

    def test_6_adoption(self) -> None:
        from ssds.ledger.read import read_chain
        from . import test_gate_lift_l3c as l3c

        case = l3c.ResultAdoption("test_admitted_and_refused")
        case.setUp()
        try:
            case.test_admitted_and_refused()
            chain = read_chain(case.home.ledger_repository("demo"), "demo")
            arms = []
            for on in (True, False):
                reader = TreeReader(case.product)
                self.addCleanup(reader.close)
                with sharing(on):
                    arms.append((derived_records(chain, reader.tree), dict(reader.stats)))
            self.assertEqual(arms[0][0], arms[1][0])
            self.assertGreater(arms[0][1].get("shared", 0), 0)
            self.assertNotIn("ls_tree", arms[0][1])
        finally:
            case.doCleanups()


class HarnessDerivation(unittest.TestCase):
    """13a's harness at a small size: ``rederive --subtrees on`` equals ``--subtrees off`` digest for digest at every
    position, and the derived records are literally equal through a real composition."""

    root: Path

    @classmethod
    def setUpClass(cls) -> None:
        from .test_phase_g_step13b import TierEquality

        cls.root = Path(tempfile.mkdtemp(prefix="ssds-13d-")).resolve()
        cls.plain_home = cls.root / "home"
        cls.plain_home.mkdir()
        human_key(cls.root, "live-ledger")
        cls.tool = classmethod(TierEquality.tool.__func__)
        cls.environment = classmethod(TierEquality.environment.__func__)
        cls.code, cls.out, cls.err = cls.tool(["run", "--work", str(cls.root / "w"), "--report",
                                               str(cls.root / "run.json"), "--exclude-key",
                                               str(cls.root / "live-ledger.pub"), *SHAPE])
        cls.report = json.loads((cls.root / "run.json").read_text()) if cls.code == 0 else None
        cls.home, cls.pilot = cls.root / "w" / "home", cls.root / "w" / "pilot.git"

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.root, ignore_errors=True)

    def setUp(self) -> None:
        self.assertEqual(self.code, 0, self.err + self.out)

    def rederive(self, name: str, *extra: str) -> dict:
        code, out, err = self.tool(["rederive", "--home", str(self.home), "--pilot", str(self.pilot), "--report",
                                    str(self.root / name), *extra])
        self.assertEqual(code, 0, err + out)
        return json.loads((self.root / name).read_text())

    def test_6_digest_for_digest(self) -> None:
        on, off = self.rederive("on.json"), self.rederive("off.json", "--subtrees", "off")
        self.assertGreater(len(on["digests"]), 5)
        self.assertEqual(on["digests"], off["digests"])
        self.assertEqual(on["digests"], self.report["digests"])
        self.assertEqual((on["subtrees"], off["subtrees"]), ("on", "off"))
        self.assertEqual(on["measures"]["readers"].get("ls_tree", 0), 0, on["measures"])
        self.assertGreater(on["measures"]["readers"].get("shared", 0), 0)
        self.assertEqual(off["measures"]["readers"].get("shared", 0), 0)
        self.assertGreater(on["measures"]["checkpoints"], 0)
        self.assertGreater(on["measures"]["checkpoint_peak_bytes"], 0)

    def test_6_literal_records(self) -> None:
        from ssds.cli import Composition

        arms = []
        for on in (True, False):
            with perf_harness.ssds_home(self.home), sharing(on):
                composition = Composition("pilot", self.pilot)
                try:
                    chain = composition.access.chain()
                    arms.append(derived_records(chain, composition.trees, composition.access.ancestry(),
                                                composition.parents()))
                finally:
                    composition.close()
        self.assertEqual(arms[0], arms[1])
        self.assertTrue(any(changes for _, changes, _, _ in arms[0]), "the history has foreign changes")


# -- 7. memory and lifecycle --------------------------------------------------------------------------------------------

class Lifecycle(Canonical):
    def check_bounded_assembly(self) -> None:
        repo, commits = self.build()
        with bounds(2, 2, 2):
            low = self.reader(repo)
            off = self.reader(repo)
            calls = []
            real = TreeReader._directory

            def directory(this, prefix, oid):
                calls.append(prefix)
                if this is low and len(calls) == 3:
                    store.empty()  # GR57's emptying during assembly
                return real(this, prefix, oid)

            with mock.patch.object(TreeReader, "_directory", directory):
                got = [outcome(lambda: low.tree(c)) for c in commits]
            with sharing(False):
                expected = [outcome(lambda: off.tree(c)) for c in commits]
        self.assertEqual(got, expected)
        self.assertEqual(low.stats.get("shared"), 3)
        self.assertGreater(low._listings.evictions + low._answers.evictions + low._interned.evictions, 0)
        self.assertGreater(low._listings.emptied + low._answers.emptied, 0, "the emptying was observed")

    def test_7a_bounded_assembly(self) -> None:
        self.check_bounded_assembly()

    def test_7b_empty_listings_are_charged(self) -> None:
        repo, commits = self.build()
        reader = self.reader(repo)
        reader.tree(commits[0])
        self.assertEqual(reader._listings._items[("empty/", EMPTY_TREE)], ((), 1))

    def check_close(self) -> None:
        repo, commits = self.build()
        reader = TreeReader(repo.path)
        entry = reader.tree(commits[0])["a-b"]
        processes = [reader._process, reader._meta, reader._trees]
        caches = reader._caches
        self.assertTrue(all(c in store.LIVE for c in caches))
        self.assertTrue(all(p is not None for p in processes), "the primary and both auxiliaries are live")
        reader.close()
        for process in processes:
            self.assertIsNotNone(process.poll(), "exited")
            self.assertTrue(process.stdin.closed and process.stdout.closed, "pipes closed")
        self.assertEqual([len(c) for c in caches], [0, 0, 0], "a kept lazy entry holds no cache contents")
        self.assertFalse(any(c in store.LIVE for c in caches), "deregistered")
        self.assertEqual(entry.oid, entry.oid)

    def test_7c_close(self) -> None:
        self.check_close()

    def test_7d_repeated_compositions(self) -> None:
        from ssds.cli import Composition

        repo, commits = self.build()
        before = set(resources.children())
        for _ in range(3):
            made = Composition.__new__(Composition)
            made.access = SimpleNamespace(home=SimpleNamespace(root=self.root, ledger_repository=lambda _id: repo.path),
                                          ledger_id="pilot")
            made.repository, made._baseline, made._baseline_checked = repo.path, None, False
            made._readers, made._tree_memo = {}, OrderedDict()
            made.trees(commits[1])
            made.close()
        gc.collect()
        self.assertEqual(len(store.LIVE), 0, "no registered caches")
        self.assertEqual(set(resources.children()) - before, set(), "no live children")

    def test_7e_gr57_callback(self) -> None:
        repo, commits = self.build()
        reader = self.reader(repo)
        reader.tree(commits[0])
        self.assertTrue(all(len(c) for c in reader._caches))
        with mock.patch.object(resources, "PRESSURE", [store.empty]), \
                mock.patch.object(resources, "configured_ceiling", return_value=1), \
                mock.patch.object(resources, "resident", side_effect=[10, 0]):
            resources.check_memory(self.root)
        self.assertEqual([len(c) for c in reader._caches], [0, 0, 0], "GR57's real callback empties them")

    def check_exceptional_close(self) -> None:
        repo, commits = self.build()
        reader = TreeReader(repo.path)
        entry = reader.tree(commits[0])["a-b"]
        entry.data
        primary, meta, trees = reader._process, reader._meta, reader._trees
        caches = reader._caches
        self.assertTrue(all(len(c) for c in caches))
        stopped = []
        real = content_git._stop

        def stop(process):
            stopped.append(process)
            if process is meta:
                raise RuntimeError("stopping meta failed")
            real(process)

        try:
            with mock.patch.object(content_git, "_stop", stop), self.assertRaises(RuntimeError):
                reader.close()
            self.assertEqual(stopped, [primary, meta, trees], "the other children's cleanup was attempted")
            self.assertIsNotNone(trees.poll())
            self.assertIsNotNone(primary.poll())
            self.assertEqual([len(c) for c in caches], [0, 0, 0])
            self.assertFalse(any(c in store.LIVE for c in caches))
        finally:
            real(meta)

    def test_7f_exceptional_close(self) -> None:
        self.check_exceptional_close()


# -- 8. mutants ----------------------------------------------------------------------------------------------------------

def killed(case: unittest.TestCase, check) -> None:
    """``check`` must fail under the active mutant: an assertion or any exception the mutant causes."""

    try:
        check()
    except (Exception, ObjectReadFailed, Tripwire):  # noqa: BLE001 - any failure kills the mutant
        return
    case.fail(f"the mutant survived {check.__name__}")


class Mutants(_Scratch):
    def fresh(self, cls, check: str):
        """A fresh instance of ``cls`` set up in this test's scratch, whose ``check`` is run."""

        case = cls(next(n for n in dir(cls) if n.startswith("test_")))
        case.setUp()
        self.addCleanup(case.doCleanups)
        return getattr(case, check)

    def kill(self, owner, name, changes, cls, check) -> None:
        with mutant(owner, name, *changes):
            killed(self, self.fresh(cls, check))

    def test_8_predicate_mutants(self) -> None:
        D = "_directory"
        cases = [
            ("no uniqueness check", D, [(" or name in names", "")], NonCanonical, "check_duplicate"),
            ("no order check", D, [("if previous is not None and ordered <= previous:", "if False:")], NonCanonical,
             "check_out_of_order"),
            ("no blob presence check", D, [('            if kind is None:\n                raise _NotShared("missing")'
                                            '\n', "")], NonCanonical, "check_missing_blob"),
            ("legacy modes accepted", D, [("if mode not in _BLOB_MODES and mode != _GITLINK:", "if False:")],
             NonCanonical, "check_legacy_mode"),
            ("no blob type check", D, [('if kind[0] != "blob":', "if False:")], NonCanonical,
             "check_blob_mode_naming_a_tree"),
            ("no tree type check", D, [('if answer[0] != "tree":', "if False:")], NonCanonical,
             "check_tree_mode_naming_a_blob"),
            ("a wrong-type direct reply as an auxiliary failure", D,
             [('            if kind[0] != "blob":\n                raise _NotShared("type")',
               '            if kind[0] != "blob":\n                raise _Auxiliary("type")')], Failures,
             "check_direct_wrong_type"),
        ]
        for label, name, changes, cls, check in cases:
            with self.subTest(mutant=label):
                self.kill(TreeReader, name, changes, cls, check)

    def test_8_assembly_mutants(self) -> None:
        A = "_assemble"
        with self.subTest(mutant="a cache keyed by tree identity alone"):
            self.kill(TreeReader, A, [('self._listings.get(("", root))', "self._listings.get(root)"),
                                      ("self._listings.get((child_prefix, value))", "self._listings.get(value)"),
                                      ("self._listings.put((prefix, oid), done", "self._listings.put(oid, done")],
                      Canonical, "check_canonical_parity")
        with self.subTest(mutant="empty subtrees listed"):
            self.kill(TreeReader, A, [("done = tuple(records)",
                                       'done = tuple(records) or ((prefix + ".empty", self._intern("100644", oid, 0)),)')],
                      Canonical, "check_canonical_parity")
        with self.subTest(mutant="eviction without assembly's own references"):
            self.kill(TreeReader, A, [("stack[-1][4].extend(done)",
                                       "stack[-1][4].extend(self._listings.get((prefix, oid)) or ())")],
                      Lifecycle, "check_bounded_assembly")

    def test_8_dispatch_mutants(self) -> None:
        T = "tree"
        cases = [
            ("a broad except Exception turned into a fallback", T,
             [("except _NotShared as why:", "except Exception as why:"),
              ('self._count("fallback_" + why.cause)', 'self._count("fallback_" + getattr(why, "cause", "other"))')],
             Failures, "check_sentinel"),
            ("ResourceExhausted caught", T,
             [("except _NotShared as why:", "except BaseException as why:"),
              ('self._count("fallback_" + why.cause)', 'self._count("fallback_" + getattr(why, "cause", "other"))')],
             Failures, "check_resource_exhausted"),
            ("the terminal self.commit omitted", T,
             [("identity = self.commit(commit)  #", "identity = None  #")], Failures, "check_dead_primary_canonical"),
            ("sharing turned off on a predicate rejection", T,
             [('self._count("fallback_" + why.cause)', 'self._count("fallback_" + why.cause); self._sharing = False')],
             Failures, "check_missing_keeps_sharing"),
            ("a second primary request or a relisting on disagreement", T,
             [('                return Tree._validated(',
               '                if identity is not None and identity[0] != self._peel(commit):\n'
               '                    return self._listed(commit)\n                return Tree._validated(')],
             Failures, "check_disagreement"),
            ("a terminal None turned into a relisting", T,
             [('                return Tree._validated(',
               '                if identity is None:\n                    return self._listed(commit)\n'
               '                return Tree._validated(')], Failures, "check_vanished_commit"),
        ]
        for label, name, changes, cls, check in cases:
            with self.subTest(mutant=label):
                self.kill(TreeReader, name, changes, cls, check)

    def test_8_root_and_reply_mutants(self) -> None:
        S = "_shared"
        with self.subTest(mutant="peel admission removed"):
            self.kill(TreeReader, S, [("root = self._peel(commit)", "root = None"),
                                      ("fields is None or fields[0] != root", "fields is None"),
                                      ("return self._assemble(root)", "return self._assemble(fields[0])")],
                      Root, "check_short_commit")
        with self.subTest(mutant="agreement with _commit_fields removed"):
            self.kill(TreeReader, S, [("fields is None or fields[0] != root", "fields is None")], Root,
                      "check_uppercase")
        with self.subTest(mutant="the primary used for speculative requests"):
            self.kill(TreeReader, S, [('body = self._object(commit, "commit")', "body = self._read(commit)[1]")],
                      Failures, "check_primary_trace")
        with self.subTest(mutant="a successful peel rejected by a literal echo rule"):
            self.kill(TreeReader, "_peel", [("not _SHA1.fullmatch(fields[0])", "fields[0] != token")], Canonical,
                      "check_canonical_parity")
        with self.subTest(mutant="a wrong-identity or malformed reply treated as missing"):
            for check in ("check_wrong_echo", "check_malformed"):
                self.kill(TreeReader, "_answer", [('raise _Auxiliary(f"unexpected answer for {oid}")', "return None")],
                          Failures, check)
        with self.subTest(mutant="a wrong-type peel treated as a predicate failure"):
            self.kill(TreeReader, "_peel", [('fields[1] != "tree" or not fields[2].isdigit():',
                                             'not fields[2].isdigit():'),
                                            ("        return fields[0]",
                                             '        if fields[1] != "tree":\n            raise _NotShared("type")\n'
                                             "        return fields[0]")], Failures, "check_peel_wrong_type")

    def test_8_lifecycle_mutants(self) -> None:
        with self.subTest(mutant="caches not emptied by close"):
            self.kill(TreeReader, "_retire", [("cache.clear()", "pass")], Lifecycle, "check_close")
        with self.subTest(mutant="caches emptied only on the normal path of close"):
            self.kill(TreeReader, "close", [("        finally:\n            self._retire()",
                                             "        except BaseException:\n            raise\n"
                                             "        else:\n            self._retire()")],
                      Lifecycle, "check_exceptional_close")
        with self.subTest(mutant="auxiliary readers left open by close"):
            self.kill(TreeReader, "close", [("processes = [self._process, self._meta, self._trees]",
                                             "processes = [self._process]")], Lifecycle, "check_close")


if __name__ == "__main__":
    unittest.main()
