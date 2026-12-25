"""Phase G step 13b: the in-process tier and the limits (plan §3.10, GR55-GR58; SD-342 to SD-344).

Slice i, the tier: lazy trees through one persistent reader per repository, entries carrying their blob identity and
size, the blob store, the memos keyed by blob identity, the ``cid`` memo and streamed hashing, and the view bound.
Every derived value stays identical: the oracles are the harness's ``--tier off`` (today's eager reader with no store
or memo), 13a's commit's own code run as a subprocess, and the in-memory trees of the determinism generators. The
reads are counted by wrapping ``TreeReader._read``, as the harness does.

Slice ii, the limits: the memory ceiling and its stop, which no failure-to-value handler can catch and which never
fires inside an append; the disk cap and floor, one gate before each growth-capable operation and none inside it; and
the ``[resources]`` settings. The limits are set per test through the environment overrides and a mocked free space,
on each test's own SSDS home.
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
        persistent = [call.args[0] for call in started.call_args_list
                      if "--batch" in call.args[0] or "--batch-check" in call.args[0]]
        # The primary reader and 13d's two auxiliary readers (GR68), each pinned alike.
        self.assertEqual(sorted(argv[-1] for argv in persistent), ["--batch", "--batch", "--batch-check"])
        for argv in persistent:
            for option in content_git._NO_REPLACE + content_git._PINNED:
                self.assertIn(option, argv)
        effective = subprocess.run(["git", "-C", str(self.clone), *content_git._NO_REPLACE, *content_git._PINNED,
                                    "config", "core.deltaBaseCacheLimit"], capture_output=True,
                                   env=content_git._environment(), check=True).stdout.decode().strip()
        self.assertEqual(effective, "96m", "the command line wins over the repository's value")



# == slice ii: the limits ===============================================================================================

from ssds.admission.genesis import AdmissionHome, admit_genesis, host_key, prepare_genesis  # noqa: E402
from ssds.core.api.v1 import OrchestratorError  # noqa: E402
from ssds.core.config import load_config, load_resources, parse_config  # noqa: E402
from ssds.dispatcher.home import DispatcherHome  # noqa: E402
from ssds.dispatcher.leases import Leases  # noqa: E402
from ssds.dispatcher.runner import Execution, Workspaces  # noqa: E402
from ssds.ledger import append as ledger_append  # noqa: E402
from ssds.ledger import resources  # noqa: E402
from ssds.ledger.append import AppendFailed, create_ledger_repository, import_commits, import_estimate  # noqa: E402
from ssds.ledger.qualification import ResourceExhausted, check_memory, home_size, reset_resources  # noqa: E402

from ._fixtures import commit, init_repo, sshsig  # noqa: E402
from . import test_phase_f_step9d_iii as admitted_runs  # noqa: E402
from . import test_phase_f_step9f_ii_iii as runs  # noqa: E402
from .test_admission_genesis import GenesisFixture  # noqa: E402


@contextlib.contextmanager
def limits(*, cap: int | None = None, floor: int = 0, free: int = 1 << 50, ceiling: str | None = None):
    """The limits for one block: the environment overrides, a mocked free space, and every cached setting and
    measured home forgotten before and after."""

    env = {"SSDS_DISK_CAP": str(cap if cap is not None else 1 << 50), "SSDS_DISK_FLOOR": str(floor)}
    if ceiling is not None:
        env["SSDS_MEMORY_CEILING"] = ceiling
    with mock.patch.dict(os.environ, env), mock.patch.object(resources, "free_space", lambda root: free):
        reset_resources()
        try:
            yield
        finally:
            reset_resources()


def files_of(root: Path) -> dict[str, tuple[int, bytes]]:
    """Every file under ``root`` with its size and bytes, and every directory: "unchanged" means equal."""

    found: dict[str, tuple[int, bytes]] = {}
    for directory, names, files in os.walk(root):
        for name in names:
            found[os.path.relpath(os.path.join(directory, name), root) + "/"] = (0, b"")
        for name in files:
            path = os.path.join(directory, name)
            found[os.path.relpath(path, root)] = (os.lstat(path).st_size, Path(path).read_bytes())
    return found


def stop(*_args, **_kwargs):
    raise ResourceExhausted("injected")


# -- 4. memory --------------------------------------------------------------------------------------------------------

class Ceiling(unittest.TestCase):
    """The ceiling from mocked ``sysconf`` and cgroup files, and the stop."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.proc, self.cgroup = self.root / "proc", self.root / "cgroup"
        (self.proc / "self").mkdir(parents=True)
        self.cgroup.mkdir()

    def write(self, relative: str, text: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def limit(self) -> int | None:
        return resources.cgroup_limit(self.proc, self.cgroup)

    def test_a_lower_limit_on_an_ancestor_wins(self) -> None:
        self.write("proc/self/cgroup", "0::/a/b\n")
        self.write("cgroup/memory.max", "max\n")
        self.write("cgroup/a/memory.max", "1000\n")
        self.write("cgroup/a/b/memory.max", "5000\n")
        self.assertEqual(self.limit(), 1000)

    def test_max_means_none(self) -> None:
        self.write("proc/self/cgroup", "0::/a\n")
        self.write("cgroup/a/memory.max", "max\n")
        self.assertIsNone(self.limit())

    def test_cgroup_v1(self) -> None:
        self.write("proc/self/cgroup", "7:cpu:/x\n4:memory:/x\n")
        self.write("cgroup/memory/memory.limit_in_bytes", "9223372036854771712\n")
        self.write("cgroup/memory/x/memory.limit_in_bytes", "2000\n")
        self.assertEqual(self.limit(), 2000)

    def test_without_proc_installed_memory_alone(self) -> None:
        empty = self.root / "no-proc"
        self.assertIsNone(resources.cgroup_limit(empty, self.cgroup))
        with mock.patch.object(resources, "installed_memory", lambda: 8000):
            self.assertEqual(resources.memory_ceiling(0.5, None, empty, self.cgroup), 4000)
            self.write("proc/self/cgroup", "0::/\n")
            self.write("cgroup/memory.max", "1000\n")
            self.assertEqual(resources.memory_ceiling(0.5, None, self.proc, self.cgroup), 1000, "the lower limit")
            self.assertEqual(resources.memory_ceiling(None, 3000, self.proc, self.cgroup), 1000)
            self.assertEqual(resources.memory_ceiling(None, 500, self.proc, self.cgroup), 500)
        with mock.patch.object(resources, "installed_memory", lambda: None):
            self.assertIsNone(resources.memory_ceiling(0.5, None, empty, self.cgroup))
        found = resources.installed_memory()
        self.assertTrue(found is None or found > 0)

    def test_the_stop_is_no_exception(self) -> None:
        self.assertTrue(issubclass(ResourceExhausted, BaseException))
        self.assertFalse(issubclass(ResourceExhausted, Exception))
        self.assertFalse(issubclass(ResourceExhausted, AppendFailed))

    def test_above_the_ceiling_empties_then_stops(self) -> None:
        emptied: list[int] = []
        with limits(ceiling="1000"), mock.patch.object(resources, "PRESSURE", [lambda: emptied.append(1)]):
            readings = iter([5000, 500])
            with mock.patch.object(resources, "resident", lambda proc=None: next(readings)):
                check_memory(self.root)  # emptied, then under: it continues
            self.assertEqual(emptied, [1])
            with mock.patch.object(resources, "resident", lambda proc=None: 5000), \
                    self.assertRaises(ResourceExhausted):
                check_memory(self.root)
            self.assertEqual(emptied, [1, 1])
            with mock.patch.object(resources, "resident", lambda proc=None: None):
                check_memory(self.root)  # without /proc the check is off
            with mock.patch.object(resources, "resident", lambda proc=None: 5000):
                with resources.suppressed():
                    check_memory(self.root)  # suppressed: never fires
                with self.assertRaises(ResourceExhausted):
                    check_memory(self.root)

    def test_the_resident_reading(self) -> None:
        self.write("proc/self/status", "Name:\tx\nRssAnon:\t   100 kB\n")
        self.write("proc/self/task/1/children", "41 42\n")
        self.write("proc/41/status", "RssAnon:\t10 kB\n")
        self.write("proc/42/status", "VmRSS:\t10 kB\n")  # no RssAnon: counts nothing
        self.assertEqual(resources.resident(self.proc), 110 * 1024)
        self.assertIsNone(resources.resident(self.root / "no-proc"))
        real = resources.resident()
        self.assertTrue(real is None or real > 0)


class Handlers(unittest.TestCase):
    """``ResourceExhausted`` raised inside each handler that maps a failure to a value propagates as a stop."""

    SOURCE = REPOSITORY / "orchestrator" / "src" / "ssds"

    def test_every_broad_handler_reraises(self) -> None:
        """Every ``except BaseException`` and bare ``except`` in the program re-raises, so only ``except Exception``
        handlers map failures to values, and the stop passes them by construction."""

        import ast

        broad = []
        for path in sorted(self.SOURCE.rglob("*.py")):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if not isinstance(node, ast.ExceptHandler):
                    continue
                names = [] if node.type is None else [n.id for n in ast.walk(node.type) if isinstance(n, ast.Name)]
                if node.type is None or "BaseException" in names:
                    raises = any(isinstance(n, ast.Raise) for statement in node.body for n in ast.walk(statement))
                    broad.append((str(path.relative_to(self.SOURCE)), node.lineno, raises))
        self.assertTrue(broad, "the scan sees the program's handlers")
        self.assertEqual([b for b in broad if not b[2]], [], "a broad handler that does not re-raise")

    def test_publication(self) -> None:
        from ssds.derivation import publication

        history = SimpleNamespace(ancestry=lambda base, obs: True, trees=stop)
        with self.assertRaises(ResourceExhausted):
            publication.equivalent(history, "o", "b", "c")

    def test_frames_and_icommit(self) -> None:
        from ssds.derivation import frames, icommit

        history = SimpleNamespace(head=lambda position: "h", trees=stop, manifest_path=".ssds/manifest.toml",
                                  ledger_id="demo")
        x = SimpleNamespace(id="x", adopts=(), base="b", candidate="c")
        with mock.patch.object(icommit, "icommit_spec", stop), self.assertRaises(ResourceExhausted):
            frames.frame_destination(history, 0, x)
        y = SimpleNamespace(id="y", adopts=(), base="b2", candidate="c2")
        with mock.patch.object(icommit, "icommit_spec", stop), self.assertRaises(ResourceExhausted):
            icommit.is_rebase_of(y, x, stop, ".ssds/manifest.toml", "demo", unreadable="no")

    def test_the_fold(self) -> None:
        from ssds.derivation.history import History

        with self.assertRaises(ResourceExhausted):  # never Undecidable
            History._fold_modes(SimpleNamespace(trees=stop), 1, "c", {}, {}, {})


class AdmissionLimits(admitted_runs.AdmittedRuns):
    """On a genesis-admitted ledger: a stop inside derivation and the append's gate and suppression."""

    def setUp(self) -> None:
        super().setUp()
        reset_resources()
        self.addCleanup(reset_resources)

    def register(self) -> None:
        self.lifecycle("REGISTER", admitted_runs.RunnerKey().trust_root())

    def test_a_stop_inside_derivation_changes_no_ledger(self) -> None:
        """An absorption whose derivation reads the new head's tree: the stop passes every handler on the way (the
        fold's, publication's, the frames'), and no entry, witness, mark or state file changes. Only the import's
        unreferenced objects may remain in the ledger repository (13c's)."""

        from . import test_admission_genesis

        def outside_objects() -> dict:
            return {p: v for p, v in files_of(self.home.root).items() if "/objects/" not in "/" + p}

        self.write({"a.py": "v = 2\n"})
        moved = commit(self.product, "T1")
        n, before = len(self.entries()), outside_objects()
        with mock.patch.object(test_admission_genesis, "read_tree", stop), self.assertRaises(ResourceExhausted):
            self.admission.absorb(self.entries(), moved)
        self.assertEqual(len(self.entries()), n)
        self.assertEqual(outside_objects(), before, "the chain, the witnesses, the mark and the state unchanged")
        self.admission.absorb(self.entries(), moved)  # with the stop gone, the same absorption
        self.assertEqual(len(self.entries()), n + 1)

    def test_the_append_gate_refuses_before_writing(self) -> None:
        n = len(self.entries())
        for block in (dict(cap=home_size(self.home.root) + 1000),
                      dict(floor=1 << 30, free=(1 << 30) + 1000)):
            before = files_of(self.home.root)
            with limits(**block), self.assertRaises(ResourceExhausted):
                self.register()
            self.assertEqual(files_of(self.home.root), before, block)
        with limits(cap=home_size(self.home.root) + (1 << 20)):
            self.register()
        self.assertEqual(len(self.entries()), n + 1)

    def test_nothing_after_append_entry_stops(self) -> None:
        from ssds.admission import engine

        started = []
        real_append, real_chain = engine.append_entry, self.admission.chain

        def appending(*args, **kwargs):
            started.append(1)
            return real_append(*args, **kwargs)

        def chain(*args, **kwargs):
            if started:
                check_memory(self.home.root)  # a check due inside commit(): suppressed
            return real_chain(*args, **kwargs)

        def gate(this, estimate, what):
            if started:
                stop()  # any disk gate taken after append_entry began

        n = len(self.entries())
        over = lambda proc=None: (1 << 40) if started else 1  # noqa: E731
        with limits(ceiling="1000000"), mock.patch.object(resources, "resident", over), \
                mock.patch.object(engine, "append_entry", appending), \
                mock.patch.object(self.admission, "chain", chain):
            with mock.patch.object(resources.DiskGate, "check", gate):
                self.register()  # no gate and no memory check fires inside the append
            self.assertEqual(len(self.entries()), n + 1)
            with self.assertRaises(ResourceExhausted):
                check_memory(self.home.root)  # one due after commit() returns fires

    def test_an_import_overrun_leaves_the_entry_unappended(self) -> None:
        n = len(self.entries())
        measured = iter([home_size(self.home.root), 1 << 40])
        with limits(cap=1 << 30), mock.patch.object(resources, "home_size", lambda root: next(measured)), \
                self.assertRaises(ResourceExhausted):
            self.tree("T1", **{"a.py": "v = 2\n"})
        self.assertEqual(len(self.entries()), n, "stopped after the import, before the absorption is appended")

    def test_the_import_gate_refuses_before_fetching(self) -> None:
        ledger = self.home.ledger_repository("demo")
        before = files_of(ledger)
        with limits(cap=home_size(self.home.root) + 100), self.assertRaises(ResourceExhausted):
            self.tree("T1", **{"a.py": "v = 2\n"})
        self.assertEqual(files_of(ledger), before)

    def test_reads_proceed_at_the_limit(self) -> None:
        with limits(cap=0, free=0, ceiling="1"):
            with mock.patch.object(resources, "resident", lambda proc=None: 1 << 40):
                self.assertEqual(self.derive().s.n, len(self.entries()) - 1)
                self.assertTrue(self.head())


class GenesisLimits(GenesisFixture):
    def setUp(self) -> None:
        super().setUp()
        reset_resources()
        self.addCleanup(reset_resources)

    def test_a_refused_genesis_leaves_no_ledger_and_a_retry_succeeds(self) -> None:
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        before = files_of(self.home.root)
        with limits(cap=home_size(self.home.root) + 100), self.assertRaises(ResourceExhausted):
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertFalse(self.home.ledger_repository("demo").exists(), "no ledgers/<id>.git")
        self.assertEqual(files_of(self.home.root), before)
        admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertEqual(admitted.qualification, "QUALIFIED")

    def test_prepare_at_the_cap(self) -> None:
        with limits(cap=10), self.assertRaises(ResourceExhausted):
            prepare_genesis(self.spec(), self.home, self.trees)
        self.assertEqual([p for p in files_of(self.home.root) if not p.endswith("/")], [], "nothing written")
        key = host_key(self.home, "demo")  # with room: the key and the folder, then a refused draft
        self.home.witness_directory("demo").mkdir(parents=True)
        with limits(cap=home_size(self.home.root) + 10), self.assertRaises(ResourceExhausted):
            prepare_genesis(self.spec(), self.home, self.trees)
        self.assertEqual(host_key(self.home, "demo").key_id, key.key_id, "the retry reuses the key")
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)


# -- 5. disk ----------------------------------------------------------------------------------------------------------

class ImportEstimate(_Scratch):
    """The estimate bounds the actual growth of the ledger's object store, below and above ``fetch.unpackLimit``
    (100 objects by default) and with an incompressible blob; the ledger fetch runs no auto-gc."""

    def objects(self, ledger: Path) -> int:
        return home_size(ledger / "objects")

    def test_the_estimate_bounds_the_growth(self) -> None:
        product = init_repo(self.root / "product")
        commits = []
        (product / "a.txt").write_text("one\n")
        commits.append(commit(product, "small"))
        for number in range(150):
            (product / f"many/{number}.txt").parent.mkdir(exist_ok=True)
            (product / f"many/{number}.txt").write_text(f"{number}\n" * 50)
        commits.append(commit(product, "above unpackLimit"))
        (product / "noise.bin").write_bytes(os.urandom(1 << 20))
        commits.append(commit(product, "incompressible"))
        ledger = self.root / "ledger.git"
        create_ledger_repository(ledger)
        for c in commits:
            estimate = import_estimate(ledger, product, [c])
            before = self.objects(ledger)
            import_commits(ledger, product, [c])
            grown = self.objects(ledger) - before
            self.assertGreater(grown, 0)
            self.assertGreaterEqual(estimate, grown, c)
        with limits(cap=0):  # nothing missing: no gate, no fetch
            import_commits(ledger, product, commits, home=self.root)

    def test_the_ledger_fetch_runs_no_auto_gc(self) -> None:
        product = init_repo(self.root / "product")
        (product / "a.txt").write_text("one\n")
        c = commit(product, "one")
        ledger = self.root / "ledger.git"
        create_ledger_repository(ledger)
        with mock.patch.object(ledger_append.subprocess, "run", wraps=subprocess.run) as ran:
            import_commits(ledger, product, [c])
        (fetch,) = [call.args[0] for call in ran.call_args_list if "fetch" in call.args[0]]
        self.assertLess(fetch.index("gc.auto=0"), fetch.index("fetch"))
        self.assertLess(fetch.index("maintenance.auto=false"), fetch.index("fetch"))


class SmallWrites(_Scratch):
    """Each small write at the cap or into the floor is refused before the file exists or grows."""

    def setUp(self) -> None:
        super().setUp()
        self.home = DispatcherHome(self.root / "home")
        reset_resources()
        self.addCleanup(reset_resources)

    def at_the_cap(self):
        return limits(cap=home_size(self.home.root) + 10)

    def test_the_journal_and_boundary_lines(self) -> None:
        parts = ("state", "demo", "boundary.jsonl")
        line = b'{"refused":"' + b"x" * 64 + b'"}\n'
        for _ in range(3):  # repeated refused requests: the file never grows
            with self.at_the_cap(), self.assertRaises(ResourceExhausted):
                self.home.append_line(parts, line)
            self.assertIsNone(self.home.read_private(parts))
        with self.at_the_cap():
            self.home.append_line(parts, line, gated=False)  # an exempt line is written
        self.assertEqual(self.home.read_private(parts), line)
        with limits(floor=1 << 30, free=(1 << 30) + 10), self.assertRaises(ResourceExhausted):
            self.home.append_line(parts, line)
        self.assertEqual(self.home.read_private(parts), line)

    def test_private_files_leases_drafts_and_workspaces(self) -> None:
        parts = ("state", "demo", "workspace-x")
        with self.at_the_cap(), self.assertRaises(ResourceExhausted):
            self.home.create_private(parts, b"x" * 100)  # a request workspace or a collection record
        self.assertIsNone(self.home.read_private(parts))
        leases = Leases(self.home, "demo")
        with self.at_the_cap(), self.assertRaises(ResourceExhausted):
            leases.acquire("wt", "task", 0.0, 60.0)
        self.assertIsNone(self.home.read_private(self.home.lease_parts("demo")))
        admission_home = AdmissionHome(self.home.root)
        with self.at_the_cap(), self.assertRaises(ResourceExhausted):
            admission_home.write_workspace("demo", "proposal.json", b"x" * 100)
        self.assertFalse(admission_home.workspace_file("demo", "proposal.json").exists())
        tree = Tree({"a.py": Entry("100644", b"x" * 1000)})
        before = files_of(self.home.root)
        with self.at_the_cap(), self.assertRaises(ResourceExhausted):
            Workspaces(self.home).materialize("demo", tree)
        self.assertEqual(files_of(self.home.root), before, "no run directory")
        with limits(cap=home_size(self.home.root) + 2000):
            workspace = Workspaces(self.home).materialize("demo", tree)
        self.assertEqual((workspace.root / "a.py").read_bytes(), b"x" * 1000)


class RunLimits(runs.Fixture):
    """Nothing stops inside a run: its one gate comes before it is journaled, its completion writes are exempt, and
    a task that writes past the cap is recorded exactly as without the limit, its append then refused and resubmitted
    unchanged with room (UB1, VB1)."""

    def setUp(self) -> None:
        super().setUp()
        reset_resources()
        self.addCleanup(reset_resources)

    def item(self, ex):
        return next(r for r in ex.runs(self.derive()) if r.obligation.kind == "REALIZE")

    def test_the_run_gate_comes_before_the_journal(self) -> None:
        ex = self.executor(runs.GOOD)
        item = self.item(ex)
        before = files_of(self.home.root)
        # Room for the attempt and intent lines and the small tree, not for the run's 64 KB completion margin: only
        # the run's own gate, taken before the journal, refuses here.
        with limits(cap=home_size(self.home.root) + 20_000), self.assertRaises(ResourceExhausted):
            ex.run(self.derive(), item)
        self.assertEqual(files_of(self.home.root), before, "no attempt, intent or workspace")
        self.assertEqual(self.fake.calls, 0)

    def test_a_task_past_the_cap_completes_and_its_append_waits(self) -> None:
        raw = b'{"x":1,"x_verdict":"FAIL","pad":"' + b"p" * 300_000 + b'"}'
        ex = self.executor(Execution(None, "TIME_BOUND", -9, raw=raw))
        item = self.item(ex)
        n = len(self.entries())
        with limits(cap=home_size(self.home.root) + 250_000), self.assertRaises(ResourceExhausted):
            ex.run(self.derive(), item)
        self.assertEqual(len(self.entries()), n, "the append refused")
        (request,) = ex.journal.undecided()
        (journaled,) = request["records"]
        self.assertEqual((journaled["outcome"], journaled["fields"]["execution"]["incomplete"]),
                         ("INCOMPLETE", "TIME_BOUND"), "recorded as without the limit, never CRASHED")
        self.assertEqual(ex.journal.open_executions(), [], "the execution ended")
        self.assertEqual(os.listdir(self.home.root / "runs" / "demo"), ["artifacts"], "no run workspace remains")
        (decision,) = self.executor().recover()  # with room: resubmitted by identity, unchanged
        self.assertEqual(decision.admitted, [journaled["id"]] if isinstance(decision.admitted, list)
                         else (journaled["id"],))
        self.assertEqual(self.derive().s.record(journaled["id"]), journaled)


from ssds.dispatcher.collection import Collector  # noqa: E402
from ssds.dispatcher.journal import Journal  # noqa: E402
from ssds.dispatcher.schedule import issue, would_issue  # noqa: E402
from ssds.content import commit_parents  # noqa: E402
from ssds.ledger.read import L8KN_RULESET  # noqa: E402

from . import test_gate_lift_l8l_admission as l8l  # noqa: E402


class HarnessRoute(l8l.DispatcherCollection):
    """On the HARNESS handoff route the stop comes before collection: the workspace's gate refuses before its run
    directory or the collection record exists, and a deferred collection with room yields the same workspace."""

    def setUp(self) -> None:
        super().setUp()
        reset_resources()
        self.addCleanup(reset_resources)

    def test_the_stop_comes_before_collection(self) -> None:
        admission = self.composed()
        chain = admission.held_head()
        held = admission.qualification(chain)
        task = next(task for task in would_issue(chain, self.trees, held, ancestry=self.graph,
                                                  parents=commit_parents(self.product))
                    if task.obligation_id == self.o.id)
        journal = Journal(self.home, "demo")
        workspaces = Workspaces(journal.home)
        issue(journal, self.issuer, task, held, governs={"mode": "NATIVE", "ruleset": L8KN_RULESET}, route="HARNESS",
              workflow=self.wf())
        collector = Collector(journal, self.issuer, admission.publisher, workspaces)
        before = files_of(self.home.root)
        with limits(cap=home_size(self.home.root) + 10), self.assertRaises(ResourceExhausted):
            collector.handoff(self.state(), task.task_id)
        self.assertEqual(files_of(self.home.root), before, "no workspace and no collection record")
        handoff = collector.handoff(self.state(), task.task_id)
        self.assertEqual(collector.handoff(self.state(), task.task_id), handoff)
        self.assertEqual(handoff.base, self.head())


for _name in [n for n in dir(HarnessRoute) if n.startswith("test_") and n != "test_the_stop_comes_before_collection"]:
    setattr(HarnessRoute, _name, None)  # the inherited tests run in their own module


class RunStops(runs.Fixture):
    """The build check's B1 and B2: nothing inside a run, or inside ``recover``'s completion of a crashed run, is
    gated; the stop comes only at Admission's append, with the request undecided and resubmitted unchanged."""

    def setUp(self) -> None:
        super().setUp()
        reset_resources()
        self.addCleanup(reset_resources)

    def item(self, ex):
        return next(r for r in ex.runs(self.derive()) if r.obligation.kind == "REALIZE")

    def test_the_floor_dropping_inside_a_run_stops_nothing_in_it(self) -> None:
        ex = self.executor(runs.GOOD)
        item = self.item(ex)
        floor, inside = 1 << 30, []
        real = Workspaces.materialize

        def materializing(this, *args, **kwargs):
            found = real(this, *args, **kwargs)
            inside.append(1)  # from here the filesystem is all but full
            return found

        n = len(self.entries())
        with limits(floor=floor), mock.patch.object(resources, "free_space",
                                                    lambda root: floor + (10 if inside else 10 << 20)), \
                mock.patch.object(Workspaces, "materialize", materializing), self.assertRaises(ResourceExhausted):
            ex.run(self.derive(), item)
        self.assertEqual(len(self.entries()), n, "stopped at the append, after the run")
        (request,) = ex.journal.undecided()
        (journaled,) = request["records"]
        self.assertEqual(journaled["outcome"], "COMPLETE", "recorded as without the limit")
        self.assertEqual(ex.journal.open_executions(), [])
        self.assertEqual([p for p in os.listdir(self.home.root / "runs" / "demo") if p != "artifacts"], [])
        (decision,) = self.executor().recover()
        self.assertEqual(self.derive().s.record(journaled["id"]), journaled)
        self.assertIn(journaled["id"], decision.admitted)

    def test_a_memory_check_due_inside_a_run_does_not_fire(self) -> None:
        """N1: a run composed with a checking tree reader (as ``Composition.trees`` is) reads trees after its intent;
        above the ceiling from then on, the run still completes and the stop comes at Admission's append."""

        ex = self.executor(runs.GOOD)
        item = self.item(ex)
        inside, real = [], Workspaces.materialize

        def materializing(this, *args, **kwargs):
            found = real(this, *args, **kwargs)
            inside.append(1)
            return found

        def checking(commit):
            check_memory(self.home.root)
            return self.trees(commit)

        ex.trees = checking
        with limits(ceiling="1000000"), \
                mock.patch.object(resources, "resident", lambda proc=None: (1 << 40) if inside else 1), \
                mock.patch.object(Workspaces, "materialize", materializing), self.assertRaises(ResourceExhausted):
            ex.run(self.derive(), item)
        (request,) = ex.journal.undecided()
        self.assertEqual(request["records"][0]["outcome"], "COMPLETE")
        self.assertEqual(ex.journal.open_executions(), [])

    def test_recover_removes_a_crashed_runs_workspace_before_it_submits(self) -> None:
        class Crashing(runs.FakeSandbox):
            def execute(self, workspace, tree, provider, bound_seconds):
                out = workspace.root.parent / "out"
                out.mkdir()
                (out / "big.bin").write_bytes(b"z" * 400_000)  # the task's own output, any amount (UN1)
                raise KeyboardInterrupt  # the Dispatcher dies mid-run

        ex = self.executor()
        ex.sandbox = Crashing()
        with self.assertRaises(KeyboardInterrupt):
            ex.run(self.derive(), self.item(ex))
        runs_dir = self.home.root / "runs" / "demo"
        n = len(self.entries())
        with limits(cap=home_size(self.home.root) - 300_000):  # the home fits without the task's output
            (decision,) = self.executor().recover()
        self.assertEqual(len(self.entries()), n + 1)
        (real,) = decision.admitted
        self.assertEqual(self.derive().s.record(real)["fields"]["execution"]["incomplete"], "CRASHED")
        self.assertEqual([p for p in os.listdir(runs_dir) if p != "artifacts"], [], "the workspace removed")
        self.assertEqual((self.executor().journal.open_executions(), self.executor().journal.undecided()), ([], []))


class FloorGates(GenesisFixture):
    """Genesis and a workspace under a mocked ``statvfs`` (the build check's N9)."""

    def setUp(self) -> None:
        super().setUp()
        reset_resources()
        self.addCleanup(reset_resources)

    def test_genesis_and_a_workspace_into_the_floor(self) -> None:
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        before = files_of(self.home.root)
        with limits(floor=1 << 30, free=(1 << 30) + 100), self.assertRaises(ResourceExhausted):
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertFalse(self.home.ledger_repository("demo").exists())
        self.assertEqual(files_of(self.home.root), before)
        tree = Tree({"a.py": Entry("100644", b"x" * 1000)})
        home = DispatcherHome(self.home.root)
        with limits(floor=1 << 30, free=(1 << 30) + 100), self.assertRaises(ResourceExhausted):
            Workspaces(home).materialize("demo", tree)
        self.assertEqual(files_of(self.home.root), before)


class Settings(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.home = Path(self._tmp.name)
        reset_resources()
        self.addCleanup(reset_resources)

    def config(self, text: str) -> Path:
        path = self.home / "config.toml"
        path.write_text("schema_version = 1\n" + text)
        return path

    def test_parsed(self) -> None:
        self.config('[resources]\nmemory_ceiling = 0.25\nblob_budget = "512M"\ndisk_cap = "1G"\ndisk_floor = 1024\n')
        with mock.patch.dict(os.environ, {}, clear=False):
            for name in ("SSDS_MEMORY_CEILING", "SSDS_DISK_CAP", "SSDS_DISK_FLOOR"):
                os.environ.pop(name, None)
            found = resources.settings(self.home)
        self.assertEqual(found, resources.Settings(0.25, None, 512 << 20, 1 << 30, 1024))
        self.config('[resources]\nmemory_ceiling = "8G"\n')
        reset_resources()
        self.assertEqual(resources.settings(self.home).ceiling_bytes, 8 << 30)
        (self.home / "config.toml").unlink()
        reset_resources()
        self.assertEqual(resources.settings(self.home),
                         resources.Settings(0.5, None, None, 20 << 30, 10 << 30), "the defaults (SD-343, SD-344)")

    def test_refused(self) -> None:
        for text in ('[resources]\nswap = 1\n', '[resources]\ndisk_cap = "5T"\n', '[resources]\ndisk_cap = "G"\n',
                     '[resources]\nmemory_ceiling = 1.5\n', '[resources]\nmemory_ceiling = 0.0\n',
                     '[resources]\ndisk_floor = -1\n', '[resources]\nblob_budget = true\n', 'resources = 3\n'):
            self.config(text)
            with self.assertRaises(OrchestratorError, msg=text):
                load_resources(self.home)

    def test_a_symlinked_config_is_refused(self) -> None:
        target = self.home / "elsewhere.toml"
        target.write_text("schema_version = 1\n")
        (self.home / "config.toml").symlink_to(target)
        with self.assertRaises(OrchestratorError):
            load_resources(self.home)

    def test_an_invalid_unrelated_section_is_ignored(self) -> None:
        path = self.config('[core]\ndefault_project = 5\n[resources]\ndisk_cap = "1G"\n')
        self.assertEqual(load_resources(self.home).disk_cap, "1G")
        with self.assertRaises(OrchestratorError):
            load_config(path)  # the Core loader still refuses its own invalid section
        self.config("[resources\n")
        with self.assertRaises(OrchestratorError):
            load_resources(self.home)  # not valid TOML still fails

    def test_environment_overrides(self) -> None:
        self.config('[resources]\ndisk_cap = "1G"\nmemory_ceiling = 0.25\n')
        with mock.patch.dict(os.environ, {"SSDS_DISK_CAP": "2G", "SSDS_DISK_FLOOR": "5M",
                                          "SSDS_MEMORY_CEILING": "0.1"}):
            reset_resources()
            found = resources.settings(self.home)
            self.assertEqual((found.disk_cap, found.disk_floor, found.ceiling_fraction), (2 << 30, 5 << 20, 0.1))
            os.environ["SSDS_MEMORY_CEILING"] = "1000"
            reset_resources()
            self.assertEqual((resources.settings(self.home).ceiling_fraction,
                              resources.settings(self.home).ceiling_bytes), (None, 1000))

    def test_the_identity_is_unchanged_and_the_core_loader_accepts_the_section(self) -> None:
        plain = parse_config({"schema_version": 1})
        with_section = parse_config({"schema_version": 1, "resources": {"disk_cap": "1G"}})
        self.assertEqual(plain.identity, with_section.identity)
        path = self.config('[resources]\ndisk_cap = "1G"\n')
        self.assertEqual(load_config(path).identity, plain.identity)
        with self.assertRaises(OrchestratorError):
            parse_config({"schema_version": 1, "resources": {"disk_cap": "huge"}})


if __name__ == "__main__":
    unittest.main()
