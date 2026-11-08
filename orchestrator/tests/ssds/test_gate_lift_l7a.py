"""Gate-lift plan §4.9, L7a: the publisher's machinery, the fence spec and the ``[publication]`` policy key.

Each test cites its text. Repositories are scratch repositories below TMPDIR; nothing reaches a real ledger (F1).
"""
from __future__ import annotations

import ast
import subprocess
import tempfile
import unittest
from pathlib import Path

from ssds.admission.publish import PublicationFailed, PublishRefused, Publisher
from ssds.content import read_tree
from ssds.derivation import Policy, Transformation, fence_spec, icommit_spec
from ssds.derivation.icommit import fence_message

from ._fixtures import commit, git, init_repo

SRC = Path(__file__).resolve().parents[2] / "src" / "ssds"
REF = "refs/heads/main"


class Repos(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="l7a-"))
        self.scratch = init_repo(self.tmp / "scratch")
        (self.scratch / "a.txt").write_text("a\n")
        self.base = commit(self.scratch, "base")
        (self.scratch / "a.txt").write_text("a, changed\n")
        self.cand = commit(self.scratch, "candidate")
        git(self.scratch, "checkout", "--quiet", "-b", "other", self.base)
        (self.scratch / "b.txt").write_text("b\n")
        self.moved = commit(self.scratch, "moved")
        git(self.scratch, "checkout", "--quiet", "main")
        git(self.scratch, "update-ref", REF, self.base)
        self.governed = init_repo(self.tmp / "governed")
        self.now = 100.0
        self.pub = Publisher(self.scratch, REF, governed_product=self.governed, clock=lambda: self.now)

    def trees(self, oid):
        return read_tree(self.scratch, oid)


class FenceSpec(Repos):
    def test_fence_identity_is_a_function_of_its_inputs_and_distinct_per_k(self):
        """§22.3: F_k has tree(B_n), parent B_n, message ``ssds fence <ledger_id> #<n> by #<k>``; distinct fences
        have distinct identities (R95: deterministic in (ledger_id, n, k, B_n))."""

        a = fence_spec("demo", 4, 5, self.base, self.trees)
        self.assertEqual(a, fence_spec("demo", 4, 5, self.base, self.trees))
        self.assertNotEqual(a.commit, fence_spec("demo", 4, 6, self.base, self.trees).commit)
        self.assertNotEqual(a.commit, fence_spec("other", 4, 5, self.base, self.trees).commit)
        self.assertEqual((a.branch, a.parents, a.message), ("fence", (self.base,), fence_message("demo", 4, 5)))
        self.assertEqual(a.message, "ssds fence demo #4 by #5\n")
        self.assertIsNone(fence_spec("demo", 4, 5, "sha256:" + "0" * 64, self.trees))

    def test_materialized_fence_has_the_base_tree_and_machinery_metadata(self):
        """§22.3's tree and parent; SD-169's identity and constant time carried to the fence (R95)."""

        spec = fence_spec("demo", 4, 5, self.base, self.trees)
        written = self.pub.materialize(spec, "fence/" + spec.commit)
        self.assertEqual(written, spec.commit)
        self.assertEqual(git(self.scratch, "rev-parse", f"{written}^{{tree}}"),
                         git(self.scratch, "rev-parse", f"{self.base}^{{tree}}"))
        self.assertEqual(git(self.scratch, "rev-parse", f"{written}^"), self.base)
        self.assertIn("SSDS machinery <ssds@machinery.invalid> 0 +0000",
                      git(self.scratch, "cat-file", "commit", written))
        self.assertEqual(git(self.scratch, "rev-parse", "refs/ssds/fence/" + spec.commit), written)


class Materialize(Repos):
    def spec(self):
        x = Transformation("sha256:" + "a" * 64, self.base, self.cand)
        return icommit_spec(x, self.moved, self.trees, ".ssds/manifest.toml", "demo")

    def test_merge_commit_is_the_spec_and_kept_behind_its_isolated_ref(self):
        """I5, R95: the writer's objects are the spec's; C_n's identity is recomputed by Git."""

        spec = self.spec()
        self.assertEqual(spec.branch, "merge")
        written = self.pub.materialize(spec, "integration/" + "b" * 64)
        self.assertEqual(written, spec.commit)
        body = git(self.scratch, "cat-file", "commit", written)
        recomputed = subprocess.run(["git", "-C", str(self.scratch), "hash-object", "-t", "commit", "--stdin"],
                                    input=body.encode() + b"\n", capture_output=True).stdout.decode().strip()
        self.assertEqual(recomputed, spec.commit)
        self.assertEqual(git(self.scratch, "rev-parse", "refs/ssds/integration/" + "b" * 64), written)

    def test_an_isolated_ref_accepts_its_value_again_and_refuses_another(self):
        """R95: create-only, accepting an existing ref of the same value (``dispatcher.effects`` may have made it)."""

        spec = self.spec()
        self.pub.materialize(spec, "integration/" + "b" * 64)
        self.assertEqual(self.pub.materialize(spec, "integration/" + "b" * 64), spec.commit)
        git(self.scratch, "update-ref", "refs/ssds/integration/" + "c" * 64, self.base)
        with self.assertRaises(PublishRefused):
            self.pub.materialize(spec, "integration/" + "c" * 64)

    def test_empty_and_unmoved_branches_write_nothing(self):
        """I5, R95: the empty and unmoved branches materialize nothing."""

        x = Transformation("sha256:" + "a" * 64, self.base, self.cand)
        unmoved = icommit_spec(x, self.base, self.trees, ".ssds/manifest.toml", "demo")
        self.assertEqual(unmoved.branch, "unmoved")
        self.assertIsNone(self.pub.materialize(unmoved, "integration/" + "d" * 64))
        self.assertNotIn("refs/ssds/integration/" + "d" * 64, git(self.scratch, "for-each-ref"))

    def test_the_governed_product_repository_is_refused(self):
        """The design §8, R109: the publisher refuses the governed product repository at run time."""

        (self.governed / "a.txt").write_text("a\n")
        commit(self.governed, "g")
        pub = Publisher(self.governed, REF, governed_product=self.governed)
        with self.assertRaises(PublishRefused):
            pub.materialize(self.spec(), "integration/" + "b" * 64)
        with self.assertRaises(PublishRefused):
            pub.compare_and_swap(1, git(self.governed, "rev-parse", "HEAD"), self.base)

    def test_a_non_sha1_repository_is_refused(self):
        """R42, R115: SHA-1 only, so C_n's and F_k's identities are the spec's."""

        other = self.tmp / "sha256"
        other.mkdir()
        git(other, "init", "--quiet", "--object-format=sha256", "--initial-branch=main")
        pub = Publisher(other, REF, governed_product=self.governed)
        with self.assertRaises(PublishRefused):
            pub.materialize(self.spec(), "integration/" + "b" * 64)


class CompareAndSwap(Repos):
    def test_moves_only_from_the_exact_predecessor(self):
        """§22.3: a compare-and-swap from the exact predecessor; never overwrites foreign work."""

        self.assertEqual(self.pub.read_ref(), self.base)
        self.assertTrue(self.pub.compare_and_swap(3, self.base, self.cand))
        self.assertEqual(self.pub.read_ref(), self.cand)
        self.assertIn(3, self.pub.attempted)

    def test_a_lost_swap_is_an_attempt(self):
        """§22.3, R101: the ref held another commit: the effect is attempted, and the ref is untouched."""

        git(self.scratch, "update-ref", REF, self.moved)
        self.assertFalse(self.pub.compare_and_swap(3, self.base, self.cand))
        self.assertIn(3, self.pub.attempted)
        self.assertEqual(self.pub.read_ref(), self.moved)

    def test_a_git_failure_is_not_an_attempt(self):
        """§22.4 (appends stop, fail closed), R101 (check N4): an unreadable ref raises and is never an attempt,
        so it never leads to a fence."""

        pub = Publisher(self.scratch, "refs/heads/missing", governed_product=self.governed)
        with self.assertRaises(PublicationFailed):
            pub.read_ref()
        with self.assertRaises(PublicationFailed):
            pub.compare_and_swap(3, self.base, self.cand)
        self.assertNotIn(3, pub.attempted)


    def test_a_held_lock_is_a_git_failure_whatever_the_ref_holds(self):
        """R101 (Codex re-check M3): a failed update with the ref locked is never a lost compare-and-swap, with a
        foreign or a matching value there; only Git's expected-value refusal is (the mismatch control above)."""

        lock = Path(git(self.scratch, "rev-parse", "--path-format=absolute", "--git-path", REF + ".lock"))
        for current in (self.moved, self.base):
            with self.subTest(current=current):
                git(self.scratch, "update-ref", REF, current)
                lock.write_text("")
                try:
                    pub = Publisher(self.scratch, REF, governed_product=self.governed)
                    with self.assertRaises(PublicationFailed):
                        pub.compare_and_swap(3, self.base, self.cand)
                    self.assertNotIn(3, pub.attempted)
                finally:
                    lock.unlink()
                self.assertEqual(git(self.scratch, "rev-parse", REF), current)


class TakeoverWait(Repos):
    def test_the_wait_runs_from_the_first_observation_and_is_not_restarted(self):
        """R102: the instant is this incarnation's first observation of the effect, held per effect."""

        self.assertFalse(self.pub.takeover_due(4, 300))
        self.now += 200
        self.assertFalse(self.pub.takeover_due(4, 300))
        self.assertFalse(self.pub.takeover_due(5, 300))  # another effect has its own instant
        self.now += 100
        self.assertTrue(self.pub.takeover_due(4, 300))
        self.assertFalse(self.pub.takeover_due(5, 300))


class PublicationPolicy(unittest.TestCase):
    def test_the_key_and_its_default(self):
        """SD-169, R103: ``[publication] takeover_wait_seconds``, default 300 (§22.3's proposed default)."""

        self.assertEqual(Policy.parse(b"schema = 1\n").takeover_wait_seconds, 300.0)
        self.assertEqual(Policy.parse(None).takeover_wait_seconds, 300.0)
        self.assertEqual(Policy.parse(b"schema = 1\n[publication]\ntakeover_wait_seconds = 12.5\n")
                         .takeover_wait_seconds, 12.5)

    def test_refusals(self):
        """R103: finite, positive, the one key; nothing else in the table."""

        for body in ("takeover_wait_seconds = 0", "takeover_wait_seconds = -1", "takeover_wait_seconds = inf",
                     "takeover_wait_seconds = nan", "takeover_wait_seconds = true", 'takeover_wait_seconds = "300"',
                     "other = 1"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                Policy.parse(f"schema = 1\n[publication]\n{body}\n".encode())


class NoProductionWiring(unittest.TestCase):
    def test_no_publisher_is_constructed_in_src(self):
        """The design §8, R109: the production composition root wires no publisher; only tests and explicit scratch
        compositions construct one."""

        constructed = []
        for path in SRC.rglob("*.py"):
            for node in ast.walk(ast.parse(path.read_text())):
                if isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", None)) \
                        == "Publisher":
                    constructed.append(path.relative_to(SRC))
        self.assertEqual(constructed, [])


if __name__ == "__main__":
    unittest.main()
