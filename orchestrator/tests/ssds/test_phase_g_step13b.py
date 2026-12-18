"""Phase G step 13b, slice i: the in-process tier (plan §3.10, GR55, GR56; SD-342).

Lazy trees through one persistent reader per repository, entries carrying their blob identity and size, the blob
store, the memos keyed by blob identity, the ``cid`` memo and streamed hashing, and the view bound. Every derived
value stays identical: the oracles are the harness's ``--tier off`` (today's eager reader with no store or memo),
13a's commit's own code run as a subprocess, and the in-memory trees of the determinism generators. The reads are
counted by wrapping ``TreeReader._read``, as the harness does.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from ssds.content import Entry, Structure, Tree, TreeView, merge3, parse_term, read_tree
from ssds.content import git as content_git
from ssds.content import store
from ssds.content.git import GitReadError, ObjectReadFailed, TreeReader
from ssds.content.resolve import Span
from ssds.content.view import _field, _hash
from ssds.content.lines import normalized

from ._fixtures import git, human_key, manifest
from .test_determinism import SEEDS, generate, snapshot
from ._fixtures import chain_of
from .test_phase_g_step11a import Hostile, clone_boundary
from .test_phase_g_step11c import _load, listing

perf_harness = sys.modules.get("perf_harness") or _load("perf_harness")
REPOSITORY = Path(__file__).resolve().parents[3]
#: 13a's commit, whose code is the independent oracle (13b test 1).
ORACLE_COMMIT = "024d5cf27"
SHAPE = ["--files", "60", "--megabytes", "0.2", "--commits", "12", "--baseline-index", "2", "--merge-every", "4",
         "--seed", "7"]


@contextlib.contextmanager
def counted_reads():
    """Blobs read through every persistent reader, by wrapping ``TreeReader._read`` (the harness's hook)."""

    reads: list[str] = []
    original = TreeReader._read

    def counted(this, oid):
        found = original(this, oid)
        if found is not None and found[0] == "blob":
            reads.append(oid)
        return found

    with mock.patch.object(TreeReader, "_read", counted):
        yield reads


@contextlib.contextmanager
def budget(value: int | None):
    saved = store.STORE._budget
    store.empty()
    store.STORE.budget = value
    try:
        yield
    finally:
        store.STORE.budget = saved
        store.empty()


def fast_import(repo: Path, trees: dict[str, Tree]) -> dict[str, str]:
    """Each tree written as one commit of ``repo``; returns key -> commit identity."""

    stream = io.BytesIO()
    keys = list(trees)
    for number, key in enumerate(keys, 1):
        stream.write(b"commit refs/heads/t%d\nmark :%d\ncommitter t <t@t.invalid> 0 +0000\ndata 0\ndeleteall\n"
                     % (number, number))
        for path, entry in trees[key].items():
            if entry.mode == "160000":
                stream.write(b"M 160000 %s %s\n" % (entry.data, path.encode()))
            else:
                stream.write(b"M %s inline %s\ndata %d\n" % (entry.mode.encode(), path.encode(), entry.size))
                stream.write(entry.data + b"\n")
    marks = repo / "marks"
    git(repo, "fast-import", "--quiet", "--force", f"--export-marks={marks}", data=stream.getvalue())
    commits = {}
    for line in marks.read_text().splitlines():
        mark, oid = line.split()
        commits[keys[int(mark[1:]) - 1]] = oid
    marks.unlink()
    return commits


def bare(root: Path, name: str, *options: str) -> Path:
    repo = root / name
    git(root, "init", "--quiet", "--bare", *options, str(repo))
    return repo


def commit_tree(repo: Path, tree: str, *parents: str) -> str:
    args = [arg for p in parents for arg in ("-p", p)]
    return git(repo, "commit-tree", tree, *args, "-m", "t")


class _Scratch(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        store.empty()
        self.addCleanup(store.empty)


# -- 1. equality ------------------------------------------------------------------------------------------------------

class TierEquality(unittest.TestCase):
    """13a's harness at a small size: ``rederive`` with 13b's tier equals ``--tier off`` and 13a's own code, position
    by position, over the same home."""

    root: Path

    @classmethod
    def setUpClass(cls) -> None:
        cls.root = Path(tempfile.mkdtemp(prefix="ssds-13b-")).resolve()
        cls.plain_home = cls.root / "home"
        cls.plain_home.mkdir()
        _, _ = human_key(cls.root, "live-ledger")
        cls.code, cls.out, cls.err = cls.tool(["run", "--work", str(cls.root / "w"), "--report",
                                               str(cls.root / "run.json"), "--exclude-key",
                                               str(cls.root / "live-ledger.pub"), *SHAPE])
        cls.report = json.loads((cls.root / "run.json").read_text()) if cls.code == 0 else None
        cls.home, cls.pilot = cls.root / "w" / "home", cls.root / "w" / "pilot.git"

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.root, ignore_errors=True)

    @classmethod
    def environment(cls) -> dict[str, str]:
        environment = {k: v for k, v in os.environ.items() if k != "SSDS_HOME"}
        environment["HOME"] = str(cls.plain_home)
        return environment

    @classmethod
    def tool(cls, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, cls.environment(), clear=True), \
                mock.patch.object(sys.modules["pilot_genesis"].pwd, "getpwuid",
                                  return_value=SimpleNamespace(pw_dir=str(cls.root / "pw-home"))), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = perf_harness.main(argv)
        return code, out.getvalue(), err.getvalue()

    def setUp(self) -> None:
        self.assertEqual(self.code, 0, self.err + self.out)

    def rederive(self, name: str, *extra: str) -> list[dict]:
        code, out, err = self.tool(["rederive", "--home", str(self.home), "--pilot", str(self.pilot), "--report",
                                    str(self.root / name), *extra])
        self.assertEqual(code, 0, err + out)
        return json.loads((self.root / name).read_text())["digests"]

    def test_the_tier_equals_tier_off(self) -> None:
        before = (listing(self.home), listing(self.pilot))
        on, off = self.rederive("on.json"), self.rederive("off.json", "--tier", "off")
        self.assertGreater(len(on), 5)
        self.assertEqual(on, off)
        self.assertEqual(on, self.report["digests"], "and the run's own list")
        self.assertEqual((listing(self.home), listing(self.pilot)), before, "rederive writes nothing")

    def test_the_independent_oracle(self) -> None:
        """13a's commit's code, exported by ``git archive`` and run as a subprocess with ``PYTHONPATH`` unset."""

        found = subprocess.run(["git", "-C", str(REPOSITORY), "cat-file", "-e", ORACLE_COMMIT + "^{commit}"],
                               capture_output=True, check=False)
        if found.returncode != 0:
            self.skipTest(f"13a's commit {ORACLE_COMMIT} is not in this repository's history (a shallow clone)")
        oracle = self.root / "oracle"
        oracle.mkdir()
        archive = subprocess.run(["git", "-C", str(REPOSITORY), "archive", ORACLE_COMMIT, "orchestrator/src",
                                  "orchestrator/scripts"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(oracle)], input=archive, check=True)
        environment = {k: v for k, v in self.environment().items() if k != "PYTHONPATH"}
        report = self.root / "oracle.json"
        result = subprocess.run([sys.executable, str(oracle / "orchestrator" / "scripts" / "perf_harness.py"),
                                 "rederive", "--home", str(self.home), "--pilot", str(self.pilot), "--report",
                                 str(report)], capture_output=True, env=environment, cwd=str(self.root), check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode() + result.stdout.decode())
        self.assertEqual(json.loads(report.read_text())["digests"], self.rederive("on-2.json"))

    def composition(self, repository: Path):
        from ssds.cli import Composition

        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(perf_harness.ssds_home(self.home))
        composition = Composition("pilot", repository)
        self.addCleanup(composition.close)
        return composition

    def test_the_baseline_is_checked_once_and_first(self) -> None:
        """A composition given a wrong repository refuses at its first tree, though the ledger retains it (GR55;
        the mutant that skips the check)."""

        from ssds.interface.operations import Refused

        commits = [row["pilot"] for row in (json.loads(line) for line in
                                            (self.root / "w" / "pilot.map").read_text().splitlines()) if "pilot" in row]
        wrong = bare(self.root, "wrong.git")
        with self.assertRaises(Refused):
            self.composition(wrong).trees(commits[-1])
        composition = self.composition(self.pilot)
        with mock.patch.object(TreeReader, "commit", autospec=True, side_effect=TreeReader.commit) as read:
            for commit in commits:
                composition.trees(commit)
            composition.trees(commits[0])
        product = [call.args[1] for call in read.call_args_list if call.args[0].repository == self.pilot]
        self.assertEqual(product.count(composition._baseline), 1, "the product baseline is read once")

    def test_a_failed_resolution_is_not_memoized(self) -> None:
        """A blob listed but missing is an unreadable tree at the tree read (``GitReadError``, so ``Refused`` from
        the composition, as today); once the blob exists, the same commit resolves."""

        from ssds.interface.operations import Refused

        copy = self.root / "pilot-copy.git"
        git(self.root, "clone", "--quiet", "--bare", "--no-local", str(self.pilot), str(copy))
        missing = b"written later\n"
        oid = git(copy, "hash-object", "--stdin", data=missing)
        tree = git(copy, "mktree", "--missing", data=f"100644 blob {oid}\tlate.txt\n".encode())
        head = git(copy, "rev-parse", "HEAD")
        late = commit_tree(copy, tree, head)
        composition = self.composition(copy)
        with self.assertRaises(Refused):
            composition.trees(late)
        with self.assertRaises(GitReadError):
            TreeReader(copy).tree(late)
        with self.assertRaises(GitReadError):
            read_tree(copy, late)  # today's eager reader fails at the same place
        git(copy, "hash-object", "-w", "--stdin", data=missing)
        self.assertEqual(composition.trees(late)["late.txt"].data, missing)


class LazyDeterminism(_Scratch):
    """The determinism generators (8 seeds), their trees written to a scratch repository and read lazily: every
    position's snapshot equals the in-memory one."""

    def test_every_position_equals_the_in_memory_snapshot(self) -> None:
        repo = bare(self.root, "trees.git")
        with TreeReader(repo) as reader:
            for seed in SEEDS:
                sc = generate(seed)
                commits = fast_import(repo, sc.trees)
                lazy = {key: reader.tree(commit) for key, commit in commits.items()}
                for key, tree in lazy.items():
                    self.assertEqual(tree, sc.trees[key])
                chain = chain_of("demo", sc.entries, sc.objects)
                with self.subTest(seed=seed):
                    for n in range(len(sc.entries)):
                        self.assertEqual(snapshot(chain, lazy.__getitem__, n), snapshot(chain, sc.trees.__getitem__, n))


PY = b"import os\n# ssds:begin part\nX = 1\n# ssds:end part\n\n\ndef run():\n    return X\n"
MD = b"# Title\n\nintro\n\n## Usage\n\nuse it\n<!-- ssds:rel cites other -->\n"


class Cid(_Scratch):
    def trees(self) -> list[Tree]:
        base = {"src/a.py": PY, "doc/guide.md": MD, "doc/empty.md": b"", "data/blob.bin": b"\x00\x01\x02",
                "doc/notes.txt": b"one\ntwo\n"}
        same_size = dict(base, **{"doc/notes.txt": b"one\ntwX\n"})
        renamed = {("doc/renamed.txt" if p == "doc/notes.txt" else p): v for p, v in base.items()}
        mode = Tree({**{p: Entry("100644", v) for p, v in base.items()}, "src/a.py": Entry("100755", PY)})
        return [Tree(base), Tree(same_size), Tree(renamed), mode]

    def cases(self, tree: Tree) -> list[tuple]:
        """Hand-built regions of every term kind and shape, not only resolved ones (13b test 1)."""

        terms = [parse_term(t) for t in ({"path": "doc/notes.txt"}, {"file": "src/a.py"}, {"prefix": "doc/"},
                                         {"prefix": ""}, {"file": "doc/guide.md", "heading": ["Title", "Usage"]},
                                         {"file": "src/a.py", "symbol": "run"}, {"file": "src/a.py", "anchor": "part"},
                                         {"path": "doc/missing.txt"})]
        prefix_doc = tuple(Span(p, 0, tree[p].size) for p in tree if p.startswith("doc/"))
        prefix_all = tuple(Span(p, 0, tree[p].size) for p in tree)
        out = []
        for term in terms:
            if term.kind == "prefix":
                regions = [prefix_doc if term.file else prefix_all, (), prefix_doc[:1]]
            elif term.file in tree:
                size = tree[term.file].size
                regions = [(Span(term.file, 0, size),), (Span(term.file, 0, 3),), (Span(term.file, 2, size),),
                           (Span(term.file, 0, 0),), (Span(term.file, 0, 3), Span(term.file, 5, size))]
            else:
                regions = []
            out.extend((term, region) for region in [*regions, None])
        return out

    def test_the_memo_never_changes_an_identity(self) -> None:
        """One shared memo across every tree and region equals each identity computed afresh: a key missing the
        blob identity (a same-size edit), the mode (a mode-only change) or the paths (a rename keeping the bytes)
        would serve a stale value."""

        structure = Structure({})
        computed = 0
        for tree in self.trees():
            view = TreeView(tree, structure)
            for term, region in self.cases(tree):
                with self.subTest(term=term, region=region):
                    self.assertEqual(view.cid(term, region), view._cid(term, region))
                    computed += 1
        self.assertGreater(computed, 100)

    def test_memo_off_equals_memo_on(self) -> None:
        structure = Structure({})
        with_memo = [TreeView(t, structure).cid(term, region) for t in self.trees() for term, region in self.cases(t)]
        saved = [item.bound for item in store.MEMOS]
        try:
            for item in store.MEMOS:
                item.bound = 0
            store.empty()
            without = [TreeView(t, structure).cid(term, region) for t in self.trees()
                       for term, region in self.cases(t)]
        finally:
            for item, bound in zip(store.MEMOS, saved):
                item.bound = bound
        self.assertEqual(with_memo, without)

    def test_streamed_hashing_equals_the_joined_hash(self) -> None:
        """For empty files, empty regions, anchor-normalized files and a blob over the budget."""

        def joined(tree: Tree, region) -> str:
            args = json.dumps({"prefix": "doc/"}, separators=(",", ":")).encode()
            files = [_field(s.path.encode()) + _field(tree[s.path].mode.encode())
                     + _field(normalized(s.path, tree[s.path].data, 0, tree[s.path].size)) for s in region]
            return _hash(b"ssds.cid.v1", b"prefix", args, b"", b"RESOLVED", b"".join(files))

        term = parse_term({"prefix": "doc/"})
        big = b"x" * 5000 + b"\n"
        files = {"doc/a.py": PY, "doc/empty.txt": b"", "doc/guide.md": MD, "doc/big.txt": big}
        repo = bare(self.root, "stream.git")
        commit = fast_import(repo, {"t": Tree(files)})["t"]
        with budget(1000), TreeReader(repo) as reader:  # the big blob is over the budget: served, not stored
            lazy = reader.tree(commit)
            for tree in (Tree(files), lazy):
                view = TreeView(tree, Structure({}))
                for region in (tuple(Span(p, 0, tree[p].size) for p in tree if p.startswith("doc/")), ()):
                    with self.subTest(lazy=tree is lazy, region=len(region)):
                        self.assertEqual(view._cid(term, region), joined(tree, region))
            self.assertNotIn(lazy["doc/big.txt"].oid, store.STORE._blobs)
            self.assertIn(lazy["doc/a.py"].oid, store.STORE._blobs, "serving the big blob evicted nothing")
            self.assertEqual(store.STORE.accounted, sum(len(v) for v in store.STORE._blobs.values()))
            self.assertLessEqual(store.STORE.accounted, 1000)

    def test_entries_and_gitlinks(self) -> None:
        """An in-memory entry equals the lazy one with the same mode and bytes; an in-memory gitlink equals a
        Git-read one with the same commit, neither carrying a blob identity."""

        target = "1" * 40
        repo = bare(self.root, "entries.git")
        commit = fast_import(repo, {"t": Tree({"f.txt": b"bytes\n", "sub": Entry("160000", target.encode())})})["t"]
        with TreeReader(repo) as reader:
            lazy = reader.tree(commit)
        memory = Entry("100644", b"bytes\n")
        self.assertEqual(lazy["f.txt"], memory)
        self.assertEqual(hash(lazy["f.txt"]), hash(memory))
        self.assertEqual((memory.oid, memory.size), (lazy["f.txt"].oid, 6))
        link = Entry("160000", target.encode())
        self.assertEqual(lazy["sub"], link)
        self.assertEqual(hash(lazy["sub"]), hash(link))
        self.assertIsNone(lazy["sub"].oid)
        self.assertIsNone(link.oid)
        self.assertNotEqual(Entry("100644", b"bytes\n"), Entry("100755", b"bytes\n"))
        self.assertNotEqual(Entry("160000", ("2" * 40).encode()), link)

    def test_two_merges_differing_only_in_bytes(self) -> None:
        base = Tree({"a.txt": b"one\ntwo\nthree\n", "b.txt": b"x\n"})
        head = Tree({"a.txt": b"one\ntwo\nthree\n", "b.txt": b"y\n"})
        first, _ = merge3(base, head, Tree({"a.txt": b"ONE\ntwo\nthree\n", "b.txt": b"x\n"}), ".ssds/manifest.toml")
        second, _ = merge3(base, head, Tree({"a.txt": b"one\ntwo\nTHREE\n", "b.txt": b"x\n"}), ".ssds/manifest.toml")
        assert first is not None and second is not None
        term = parse_term({"path": "a.txt"})
        region = (Span("a.txt", 0, 14),)
        cids = [TreeView(t, Structure({})).cid(term, region) for t in (first, second)]
        self.assertNotEqual(cids[0], cids[1])
        self.assertEqual(cids, [TreeView(t, Structure({}))._cid(term, region) for t in (first, second)])

    def test_a_sha256_repository_is_refused(self) -> None:
        try:
            repo = bare(self.root, "sha256.git", "--object-format=sha256")
        except subprocess.CalledProcessError:
            self.skipTest("this Git cannot create a SHA-256 repository")
        with self.assertRaises(GitReadError):
            TreeReader(repo)


# -- 2. trees ---------------------------------------------------------------------------------------------------------

class Trees(_Scratch):
    def test_three_identities_one_listing(self) -> None:
        """A plain tree, the same with an empty subtree (``mktree``), and the same with a ``100664`` mode
        (``hash-object --literally``) have distinct identities but one listing: equal, as today's eager trees."""

        repo = bare(self.root, "three.git")
        blob = git(repo, "hash-object", "-w", "--stdin", data=b"content\n")
        plain = git(repo, "mktree", data=f"100644 blob {blob}\tfile.txt\n".encode())
        empty = git(repo, "mktree", data=b"")
        with_empty = git(repo, "mktree", data=f"100644 blob {blob}\tfile.txt\n040000 tree {empty}\tvoid\n".encode())
        raw = b"100664 file.txt\0" + bytes.fromhex(blob)
        odd_mode = git(repo, "hash-object", "-w", "-t", "tree", "--literally", "--stdin", data=raw)
        self.assertEqual(len({plain, with_empty, odd_mode}), 3, "three tree identities")
        commits = [commit_tree(repo, t) for t in (plain, with_empty, odd_mode)]
        with TreeReader(repo) as reader, counted_reads() as reads, budget(0):
            lazy = [reader.tree(c) for c in commits]
            self.assertEqual(len({t.identity for t in lazy}), 3)
            for other in lazy[1:]:
                self.assertEqual(lazy[0], other)
            self.assertEqual(reads, [], "equality reads no bytes")
        eager = [read_tree(repo, c) for c in commits]
        for index in range(3):
            self.assertEqual(eager[index], eager[0])
            self.assertEqual(lazy[index], eager[index])

    def test_equal_identities_compare_equal_without_reading(self) -> None:
        repo = bare(self.root, "same.git")
        commit = fast_import(repo, {"t": Tree({"a.txt": b"a\n", "b/c.txt": b"c\n"})})["t"]
        with TreeReader(repo) as reader, counted_reads() as reads, budget(0):
            first, second = reader.tree(commit), reader.tree(commit)
            self.assertIsNot(first, second)
            self.assertIsNotNone(first.identity)
            self.assertEqual(first, second)
            self.assertEqual(reads, [])

    def test_a_read_after_close(self) -> None:
        repo = bare(self.root, "closed.git")
        commit = fast_import(repo, {"t": Tree({"a.txt": b"a\n"})})["t"]
        reader = TreeReader(repo)
        tree = reader.tree(commit)
        self.assertEqual(tree["a.txt"].data, b"a\n")
        reader.close()
        store.empty()
        with self.assertRaises(ObjectReadFailed):
            tree["a.txt"].data  # noqa: B018
        with self.assertRaises(ObjectReadFailed):
            reader.tree(commit)
        self.assertFalse(issubclass(ObjectReadFailed, Exception))

    def test_a_vanished_object_stops(self) -> None:
        repo = bare(self.root, "vanish.git")
        commit = fast_import(repo, {"t": Tree({"a.txt": b"vanishing\n"})})["t"]
        with TreeReader(repo) as reader, budget(0):
            tree = reader.tree(commit)
            oid = tree["a.txt"].oid
            for path in (repo / "objects").rglob("*"):
                if path.is_file() and (path.parent.name + path.name == oid or path.suffix in (".pack", ".idx")):
                    path.chmod(0o600)
                    path.unlink()
            with self.assertRaises(ObjectReadFailed):
                tree["a.txt"].data  # noqa: B018


# -- 3. reads ---------------------------------------------------------------------------------------------------------

MANIFEST_UNITS = '''
[[unit]]
id = "docs"
kind = "D4"
scope = [{ prefix = "docs/" }]
[[unit]]
id = "code"
kind = "D4"
scope = [{ prefix = "code/" }]
[[unit]]
id = "marked"
kind = "D4"
scope = [{ file = "code/marked.py", anchor = "part" }]
'''
MANIFEST = manifest(MANIFEST_UNITS)


class Reads(_Scratch):
    """By the instrumented reader, with the blob store at its default budget, emptied first. A prefix term's ``cid``
    hashes every file under the prefix, so a step re-hashes unchanged files' bytes from the store: the store and the
    memos together spare every read from Git but the changed files'."""

    def setUp(self) -> None:
        super().setUp()
        files = {f"docs/d{n}.md": b"doc %d\n" % n for n in range(20)}
        files.update({f"code/c{n}.py": b"x = %d\n" % n for n in range(20)})
        files.update({"code/marked.py": PY, "README": b"readme\n", ".ssds/manifest.toml": MANIFEST})
        changed = dict(files, **{"docs/d3.md": b"doc three\n", "code/c4.py": b"x = 'four'\n"})
        self.repo = bare(self.root, "reads.git")
        self.commits = fast_import(self.repo, {"before": Tree(files), "after": Tree(changed)})
        from ssds.content import parse_manifest

        self.structure = Structure(parse_manifest(MANIFEST).decl)

    def everything(self, view: TreeView) -> tuple:
        return tuple(view.rev(u) for u in sorted(self.structure.units)), view.semantic_declarations

    def test_a_second_view_reads_no_blob(self) -> None:
        with TreeReader(self.repo) as reader, budget(None):
            tree = reader.tree(self.commits["before"])
            first = self.everything(TreeView(tree, self.structure))
            with counted_reads() as reads:
                second = self.everything(TreeView(reader.tree(self.commits["before"]), self.structure))
            self.assertEqual(first, second)
            self.assertEqual(reads, [])

    def test_a_step_reads_only_what_changed(self) -> None:
        """Two files change: at most those two blobs are read, plus the file the anchor term names."""

        with TreeReader(self.repo) as reader, budget(None):
            self.everything(TreeView(reader.tree(self.commits["before"]), self.structure))
            after = reader.tree(self.commits["after"])
            with counted_reads() as reads:
                found = self.everything(TreeView(after, self.structure))
            allowed = {after["docs/d3.md"].oid, after["code/c4.py"].oid, after["code/marked.py"].oid}
            self.assertLessEqual(set(reads), allowed)
            self.assertIn(after["code/c4.py"].oid, reads)
        store.empty()
        for item in store.MEMOS:
            item.clear()
        eager = read_tree(self.repo, self.commits["after"])
        self.assertEqual(found, self.everything(TreeView(eager, self.structure)))


# -- 6. hardening -----------------------------------------------------------------------------------------------------

class Hardening(Hostile):
    """11a's repository-local vectors and a hostile ``HOME``, plus a repository-local ``core.deltaBaseCacheLimit``:
    the persistent reader fires no marker, leaves the clone unchanged and runs with the pinned values."""

    def test_the_persistent_reader(self) -> None:
        git(self.root, "config", "--file", str(self.clone / "config"), "core.deltaBaseCacheLimit", "1")
        before = self.root / "before-reader.json"
        self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(self.clone), "--out", str(before)]), 0)
        honest = {c: read_tree(self.product, c) for c in (self.baseline, self.later)}
        store.empty()
        with self.hostile_home(), mock.patch.object(subprocess, "Popen", wraps=subprocess.Popen) as started:
            with TreeReader(self.clone) as reader:
                for commit in (self.baseline, self.later):
                    tree = reader.tree(commit)
                    self.assertEqual(tree, honest[commit])
                    self.assertEqual({p: e.data for p, e in tree.items()},
                                     {p: e.data for p, e in honest[commit].items()})
                self.assertEqual(reader.commit(self.later)[1], (self.baseline,))
        self.assertEqual(self.fired(), [], "nothing fires")
        self.assertEqual(clone_boundary.differences(json.loads(before.read_text()),
                                                    clone_boundary.snapshot(self.clone)), [], "the clone is unchanged")
        persistent = [call.args[0] for call in started.call_args_list if "--batch" in call.args[0]]
        self.assertEqual(len(persistent), 1, "one persistent reader")
        argv = persistent[0]
        for option in content_git._NO_REPLACE + content_git._PINNED:
            self.assertIn(option, argv)
        effective = subprocess.run(["git", "-C", str(self.clone), *content_git._NO_REPLACE, *content_git._PINNED,
                                    "config", "core.deltaBaseCacheLimit"], capture_output=True,
                                   env=content_git._environment(), check=True).stdout.decode().strip()
        self.assertEqual(effective, "96m", "the command line wins over the repository's value")


if __name__ == "__main__":
    unittest.main()
