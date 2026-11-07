"""Gate-lift plan L4a: the Git readers and the integration commit's pure spec (plan §4.6, "L4 detailed"; the
integration design I5; SD-164, SD-169; readings R42, R43).

* Every content reader runs with replace objects disabled (R43; the design's D8).
* ``commit_parents`` reads a commit's parents in order, or answers ``None``: the filter of ``REF_REBASE_IDENTITY``
  and of the entry's readback, which compute the spec where it cannot say (I5 "its filter and cost").
* A pure encoder of Git's loose-object format gives the trees and commits Git gives.
* ``icommit_spec`` has I5's three branches, the empty one tested first (design check N10), constant metadata (SD-169),
  the message naming ``id(X)``, and no merge branch outside SHA-1 (R42).
* The parent reader is threaded beside ``ancestry`` through derivation, Admission and the composition root.

Expected values come from Git itself (``write-tree``, ``commit-tree``, ``hash-object``, ``cat-file``) and from the
texts cited, never from the code under test.
"""

from __future__ import annotations

import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path

from ssds.content import Entry, Tree, ancestry, commit_parents, merge3, read_tree
from ssds.derivation import History, derive, trial
from ssds.derivation.frames import Transformation
from ssds.derivation.icommit import (CONSTANT_TIME, MACHINERY_IDENTITY, commit_object, icommit_spec,
                                     integration_message, tree_objects)

from ._fixtures import GIT_ENV, chain_of, commit, genesis_body, git, init_repo

MANIFEST = ".ssds/manifest.toml"
MACHINE_ENV = {**GIT_ENV, "GIT_AUTHOR_NAME": "SSDS machinery", "GIT_AUTHOR_EMAIL": "ssds@machinery.invalid",
               "GIT_COMMITTER_NAME": "SSDS machinery", "GIT_COMMITTER_EMAIL": "ssds@machinery.invalid",
               "GIT_AUTHOR_DATE": "@0 +0000", "GIT_COMMITTER_DATE": "@0 +0000"}


def _git_machine(root: Path, *args: str, data: bytes | None = None) -> str:
    result = subprocess.run(["git", "-C", str(root), *args], input=data, capture_output=True, env=MACHINE_ENV,
                            check=True)
    return result.stdout.decode("ascii").strip()


class Scratch(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = init_repo(Path(self._tmp.name) / "product")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, files: dict[str, bytes]) -> None:
        for path, data in files.items():
            p = self.root / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)

    def trees(self, c: str) -> Tree:
        return read_tree(self.root, c)


class TheEncoderIsGits(Scratch):
    """Integration design I5 ("a pure encoder of Git's loose-object format"); re-check probe p5."""

    def test_trees_and_commits_match_git(self) -> None:
        self.write({"crlf.txt": b"a\r\nb\n", "bin.dat": b"\x00\x01bin", "run.sh": b"#!/bin/sh\n", "a.b/f": b"x\n",
                    "a/f": b"y\n", "b/sp ace": b"z\n", "empty": b"", "deep/er/still/f": b"w\n"})
        (self.root / "run.sh").chmod(0o755)
        (self.root / "link").symlink_to("crlf.txt")
        git(self.root, "add", "-A")
        git(self.root, "update-index", "--add", "--cacheinfo", "160000,1111111111111111111111111111111111111111,sub")
        tree_id = git(self.root, "write-tree")
        first = _git_machine(self.root, "commit-tree", tree_id, "-m", "first")
        other = _git_machine(self.root, "commit-tree", tree_id, "-m", "other")
        c = _git_machine(self.root, "commit-tree", tree_id, "-p", first, "-p", other, "-m", "second")
        t = read_tree(self.root, c)
        self.assertEqual(sorted(t), ["a.b/f", "a/f", "b/sp ace", "bin.dat", "crlf.txt", "deep/er/still/f", "empty",
                                     "link", "run.sh", "sub"])
        mine, objects = tree_objects(t)
        self.assertEqual(mine, tree_id)  # Git's name ordering: "a.b" sorts before "a/" (a tree compares as "a/")
        self.assertEqual(commit_object(mine, (first, other), "second\n")[0], c)
        for oid, loose in objects.items():  # every loose object is Git's
            kind = loose.split(b" ", 1)[0].decode()
            body = loose.split(b"\0", 1)[1]
            self.assertEqual(git(self.root, "hash-object", "-t", kind, "--stdin", data=body), oid)

    def test_the_constant_metadata_is_no_persons(self) -> None:
        """SD-169: a fixed machinery identity, the constant time ``0 +0000``, no name or address of a person."""

        self.assertEqual(CONSTANT_TIME, b"0 +0000")
        self.assertNotIn(b"@", MACHINERY_IDENTITY.split(b"<")[0])
        self.assertTrue(MACHINERY_IDENTITY.endswith(b".invalid>"))


def _tree(files: dict[str, bytes]) -> Tree:
    return Tree({p: Entry("100644", d) for p, d in files.items()})


class StubTrees:
    """Trees by fabricated identities, for the branch rules alone (no Git)."""

    def __init__(self) -> None:
        self.t: dict[str, Tree] = {}

    def add(self, name: str, files: dict[str, bytes], width: int = 40) -> str:
        oid = hashlib.sha256(name.encode()).hexdigest()[:width]
        self.t[oid] = _tree(files)
        return oid

    def __call__(self, c: str) -> Tree:
        return self.t[c]


class TheThreeBranches(unittest.TestCase):
    """The integration design I5's ``icommit(X, H)``; catalogue §10.4, §7.6, §8.3 step 2."""

    def setUp(self) -> None:
        self.s = StubTrees()
        self.B = self.s.add("B", {"code": b"c0\n", "doc": b"d0\n"})
        self.H = self.s.add("H", {"code": b"c0\n", "doc": b"d1\n"})          # an unrelated admitted change
        self.C = self.s.add("C", {"code": b"c1\n", "doc": b"d0\n"})          # the candidate changes code
        self.E = self.s.add("E", {"code": b"c0\n", "doc": b"d0\n"})          # empty: tree(E) = tree(B), E != B
        self.K = self.s.add("K", {"code": b"c0\n", "doc": b"d9\n"})          # conflicts with H

    def x(self, c: str) -> Transformation:
        return Transformation(f"sha256:{c}", self.B, c, ())

    def spec(self, c: str, head: str, ledger: str = "demo"):
        return icommit_spec(self.x(c), head, self.s, MANIFEST, ledger)

    def test_an_empty_change_at_a_moved_head_admits_the_head(self) -> None:
        """§10.4: an empty drift candidate "is reviewed and integrated as an empty transformation (C_n = B_n)"."""

        got = self.spec(self.E, self.H)
        self.assertEqual((got.branch, got.commit, got.rebase), ("empty", self.H, False))

    def test_the_empty_case_is_tested_first_at_an_unmoved_head(self) -> None:
        """Design check N10: an empty candidate with C != B at H = B gives C_n = B_n, not C."""

        got = self.spec(self.E, self.B)
        self.assertEqual((got.branch, got.commit), ("empty", self.B))

    def test_an_unmoved_head_admits_the_candidate(self) -> None:
        got = self.spec(self.C, self.B)
        self.assertEqual((got.branch, got.commit), ("unmoved", self.C))

    def test_a_moved_head_admits_the_merge_commit(self) -> None:
        """I5's third branch: parents [H, C], the pinned merge's tree, the message naming id(X) (SD-169)."""

        got = self.spec(self.C, self.H)
        merged, _ = merge3(self.s(self.B), self.s(self.H), self.s(self.C), MANIFEST)
        self.assertEqual((got.branch, got.parents, dict(got.tree.items())), ("merge", (self.H, self.C),
                                                                            dict(merged.items())))
        self.assertEqual(got.message, f"ssds integrate demo sha256:{self.C} onto {self.H}\n")
        self.assertEqual(got.commit, commit_object(tree_objects(merged)[0], (self.H, self.C), got.message)[0])
        self.assertIn(got.commit, got.objects)

    def test_the_identity_is_a_function_of_the_ledger_x_and_h_alone(self) -> None:
        """I5: constant metadata, so every component computes the same commit; the ledger and id(X) enter it."""

        self.assertEqual(self.spec(self.C, self.H).commit, self.spec(self.C, self.H).commit)
        self.assertNotEqual(self.spec(self.C, self.H).commit, self.spec(self.C, self.H, "other").commit)
        other = Transformation("sha256:another", self.B, self.C, ())
        self.assertNotEqual(icommit_spec(other, self.H, self.s, MANIFEST, "demo").commit,
                            self.spec(self.C, self.H).commit)

    def test_a_conflict_has_no_integration_commit(self) -> None:
        """§7.4: without a clean merge there is no frame (I1 end 3a)."""

        self.assertIsNone(self.spec(self.K, self.H))

    def test_no_merge_branch_outside_sha1(self) -> None:
        """R42: the merge branch needs SHA-1 identities; the empty and unmoved branches are unaffected."""

        B = self.s.add("B256", {"code": b"c0\n", "doc": b"d0\n"}, 64)
        H = self.s.add("H256", {"code": b"c0\n", "doc": b"d1\n"}, 64)
        C = self.s.add("C256", {"code": b"c1\n", "doc": b"d0\n"}, 64)
        E = self.s.add("E256", {"code": b"c0\n", "doc": b"d0\n"}, 64)
        self.assertIsNone(icommit_spec(Transformation("sha256:x", B, C, ()), H, self.s, MANIFEST, "demo"))
        self.assertEqual(icommit_spec(Transformation("sha256:x", B, C, ()), B, self.s, MANIFEST, "demo").branch,
                         "unmoved")
        self.assertEqual(icommit_spec(Transformation("sha256:e", B, E, ()), H, self.s, MANIFEST, "demo").branch,
                         "empty")


class TheMergeCommitIsGitReadable(Scratch):
    """I5: written twice, the spec's objects are one commit Git reads with the merged tree."""

    def test_the_spec_writes_a_commit_git_reads(self) -> None:
        self.write({"code": b"c0\n", "doc": b"d0\n"})
        b = commit(self.root, "base")
        self.write({"doc": b"d1\n"})
        h = commit(self.root, "head")
        git(self.root, "checkout", "--quiet", "-b", "cand", b)
        self.write({"code": b"c1\n"})
        c = commit(self.root, "candidate")
        spec = icommit_spec(Transformation("sha256:x", b, c, ()), h, self.trees, MANIFEST, "demo")
        self.assertEqual(spec.branch, "merge")
        for oid, loose in spec.objects.items():
            kind = loose.split(b" ", 1)[0].decode()
            body = loose.split(b"\0", 1)[1]
            self.assertEqual(git(self.root, "hash-object", "-w", "-t", kind, "--stdin", data=body), oid)
        self.assertEqual(git(self.root, "cat-file", "-t", spec.commit), "commit")
        self.assertEqual(dict(read_tree(self.root, spec.commit).items()), dict(spec.tree.items()))
        self.assertEqual(commit_parents(self.root)(spec.commit), (h, c))
        self.assertIn(b"author " + MACHINERY_IDENTITY + b" " + CONSTANT_TIME,
                      subprocess.run(["git", "-C", str(self.root), "cat-file", "commit", spec.commit],
                                     capture_output=True, env=GIT_ENV, check=True).stdout)


class TheReaders(Scratch):
    """R43 (every reader ignores replace objects) and the parent reader (L4a)."""

    def test_the_parent_reader_reads_parents_in_order(self) -> None:
        self.write({"f": b"1\n"})
        a = commit(self.root, "a")
        git(self.root, "checkout", "--quiet", "-b", "side")
        self.write({"g": b"1\n"})
        s = commit(self.root, "side")
        git(self.root, "checkout", "--quiet", "main")
        self.write({"h": b"1\n"})
        m = commit(self.root, "main")
        git(self.root, "merge", "--quiet", "--no-edit", "side")
        merge = git(self.root, "rev-parse", "HEAD")
        parents = commit_parents(self.root)
        self.assertEqual(parents(merge), (m, s))
        self.assertEqual(parents(a), ())
        self.assertIsNone(parents("0" * 40))                                      # missing
        blob = git(self.root, "rev-parse", "HEAD:f")
        self.assertIsNone(parents(blob))                                          # not a commit
        self.assertIsNone(parents("HEAD"))                                        # never a ref name
        self.assertIsNone(commit_parents(self.root / "absent")(merge))            # no repository

    def test_replace_objects_change_nothing_any_reader_reads(self) -> None:
        """R43: a ``refs/replace`` entry would change what ``cat-file``, ``ls-tree`` and ``merge-base`` see."""

        self.write({"f": b"1\n"})
        a = commit(self.root, "a")
        self.write({"f": b"2\n"})
        b = commit(self.root, "b")
        self.write({"f": b"3\n"})
        c = commit(self.root, "c")
        git(self.root, "replace", b, a)      # b now reads as a: the tree of a, and a's (empty) parents
        self.assertEqual(git(self.root, "cat-file", "-p", f"{b}:f"), "1")  # Git itself follows the replacement
        self.assertEqual(read_tree(self.root, b)["f"].data, b"2\n")
        self.assertEqual(commit_parents(self.root)(b), (a,))
        self.assertTrue(ancestry(self.root)(a, c))   # c -> b -> a, whatever b's replacement says


class TheReaderIsThreaded(unittest.TestCase):
    """L4a: the parent reader reaches derivation beside ``ancestry``."""

    def test_derive_and_trial_carry_it(self) -> None:
        chain = chain_of("demo", [genesis_body("a" * 40, {})])
        reader = lambda c: None  # noqa: E731
        self.assertIs(derive(chain, lambda c: Tree({}), parents=reader).s.h.parents, reader)
        self.assertIsNone(derive(chain, lambda c: Tree({})).s.h.parents)
        self.assertIs(History(chain, lambda c: Tree({}), parents=reader).parents, reader)
        import inspect

        self.assertIn("parents", inspect.signature(trial).parameters)

    def test_admission_carries_it(self) -> None:
        from ssds.admission.engine import Admission

        self.assertIn("parents", Admission.__dataclass_fields__)


if __name__ == "__main__":
    unittest.main()
