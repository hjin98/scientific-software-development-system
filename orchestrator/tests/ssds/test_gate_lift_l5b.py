"""L5b, gate-lift plan §4.7 R64 and its test row; SD-164; integration design I5, C23 and §8.

Real Git stores below TMPDIR, with L4b's merge fixture (also reused by L4f). No operator home or real ledger.
R64: the ref is I5's isolated ref, refs/ssds/integration/<the 64 hex digits of id(X')> (Git forbids the colon).
"""

from __future__ import annotations

import ast
from dataclasses import replace
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from ssds.content import read_tree
from ssds.derivation import IntegrationCommit, icommit_spec
from ssds.dispatcher.effects import CommitWriteRefused, IntegrationCommitWriter
from ssds.ledger.read import transformation_id

from . import test_gate_lift_l4b as l4b
from ._fixtures import GIT_ENV, commit, git, init_repo
from .fitness import GIT_WRITERS, PROCESS_EXCEPTIONS
from .test_fitness import S, _run


def snapshot(root: Path) -> dict:
    """Bytes and modification metadata: a repeat/refusal must not even rewrite the same object or ref."""

    return {p.relative_to(root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns, p.stat().st_ino)
            for p in root.rglob("*") if p.is_file()}


class RerunCommitWriter(unittest.TestCase):
    def setUp(self) -> None:
        fixture = l4b.StepTwoOnAScenario()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.f = fixture
        self.spec = fixture.spec
        self.frame = transformation_id(fixture.h, self.spec.commit)
        self.ref = "refs/ssds/integration/" + self.frame.removeprefix("sha256:")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.scratch = init_repo(self.root / "scratch")
        self.governed = init_repo(self.root / "governed")
        self.writer = IntegrationCommitWriter(self.scratch, governed_product=self.governed)

    def test_written_merge_identity_and_constant_metadata_equal_the_spec(self) -> None:
        """R64: written commit identity equals spec.commit; I5/C23: no metadata read or rewritten by the writer."""

        self.assertEqual(self.spec.branch, "merge")
        self.assertEqual(self.writer.write(self.spec, self.frame), self.spec.commit)
        self.assertEqual(git(self.scratch, "rev-parse", "--verify", self.ref + "^{commit}"), self.spec.commit)
        body = git(self.scratch, "cat-file", "commit", self.spec.commit)
        self.assertIn("author SSDS machinery <ssds@machinery.invalid> 0 +0000\n", body)
        self.assertIn("committer SSDS machinery <ssds@machinery.invalid> 0 +0000\n", body)
        self.assertIn(f"parent {self.f.h}\nparent {self.f.c}\n", body)
        self.assertIn(f"ssds integrate demo {self.f.x} onto {self.f.h}", body)
        self.assertEqual(git(self.scratch, "hash-object", "-t", "commit", "--stdin",
                             data=(body + "\n").encode()), self.spec.commit)

    def test_every_spec_object_is_readable_and_the_real_tree_reader_reads_the_merge(self) -> None:
        """R64 writes the spec's objects; brief's content.git readback requirement; I5's merged tree."""

        self.writer.write(self.spec, self.frame)
        for oid, loose in self.spec.objects.items():
            with self.subTest(oid=oid):
                kind = loose.partition(b" ")[0].decode()
                self.assertEqual(git(self.scratch, "cat-file", "-t", oid), kind)
                self.assertEqual(git(self.scratch, "hash-object", "-t", kind, "--stdin",
                                     data=loose.partition(b"\0")[2]), oid)
                raw = subprocess.run(["git", "-C", str(self.scratch), "cat-file", kind, oid],
                                     capture_output=True, env=GIT_ENV, check=True)
                self.assertEqual(raw.stdout, loose.partition(b"\0")[2])
        tree = read_tree(self.scratch, self.spec.commit)
        self.assertEqual(dict(tree.items()), dict(self.spec.tree.items()))
        self.assertEqual(tree["u.md"].data, b"2\n")  # candidate's change (L4b fixture)
        self.assertEqual(tree["w.md"].data, b"6\n")  # admitted head's unrelated change

    def test_empty_and_unmoved_write_neither_objects_nor_refs(self) -> None:
        """R64 and I5's first two branches: empty/unmoved integrate X itself; no commit and no rebase-frame ref."""

        f = self.f
        x = l4b.transformation_of(f.sc.derive().s, f.x)
        empty = replace(x, candidate=x.base)
        specs = [icommit_spec(empty, f.h, f.sc.trees.__getitem__, l4b.M, "demo"),
                 icommit_spec(empty, x.base, f.sc.trees.__getitem__, l4b.M, "demo"),
                 icommit_spec(x, x.base, f.sc.trees.__getitem__, l4b.M, "demo")]
        self.assertEqual([s.branch for s in specs], ["empty", "empty", "unmoved"])
        before = snapshot(self.root)
        for spec in specs:
            with self.subTest(branch=spec.branch, commit=spec.commit):
                self.assertIsNone(self.writer.write(spec, self.frame))
                self.assertEqual(snapshot(self.root), before)

    def test_repeat_write_is_a_no_op_even_with_a_new_writer(self) -> None:
        """R64/I5: idempotence concerns the real object store and ref, not a process-local completed cache."""

        self.writer.write(self.spec, self.frame)
        before = snapshot(self.root)
        writer = IntegrationCommitWriter(self.scratch, governed_product=self.governed)
        self.assertEqual(writer.write(self.spec, self.frame), self.spec.commit)
        self.assertEqual(snapshot(self.root), before)

    def test_ref_names_the_callers_frame_not_the_original_transformation(self) -> None:
        """R64: one scratch ref per id(Y), caller-supplied; I5's commit message instead names id(X)."""

        self.assertNotEqual(self.frame, self.f.x)
        before = snapshot(self.governed)
        self.writer.write(self.spec, self.frame)
        self.assertEqual(git(self.scratch, "show-ref"), self.spec.commit + " " + self.ref)
        self.assertEqual(snapshot(self.governed), before)
        # A second caller frame retains its own ref without replacing the first one's reachability.
        other = "sha256:" + "f" * 64
        self.writer.write(self.spec, other)
        self.assertEqual(git(self.scratch, "rev-parse", self.ref), self.spec.commit)
        self.assertEqual(git(self.scratch, "rev-parse", "refs/ssds/integration/" + "f" * 64), self.spec.commit)

    def test_governed_repository_and_aliases_are_refused_before_any_write(self) -> None:
        """R64/design §8: governed product refusal is a repository boundary, including aliases and worktrees."""

        commit(self.governed, "fixture baseline")
        sub = self.governed / "subdirectory"
        sub.mkdir()
        alias = self.root / "alias"
        alias.symlink_to(self.governed, target_is_directory=True)
        linked = self.root / "linked"
        git(self.governed, "worktree", "add", "--quiet", "--detach", str(linked), "HEAD")
        nested = init_repo(self.governed / "nested")
        before = snapshot(self.root)
        for target in (self.governed, sub, alias, linked, nested, self.governed / ".git"):
            with self.subTest(target=target):
                writer = IntegrationCommitWriter(target, governed_product=self.governed)
                with self.assertRaisesRegex(CommitWriteRefused, "governed"):
                    writer.write(self.spec, self.frame)
                self.assertEqual(snapshot(self.root), before)

    def test_non_sha1_repository_is_refused_before_any_write(self) -> None:
        """R42 and R64: a writer refuses non-SHA-1 storage before writing any object or ref."""

        target = self.root / "sha256"
        target.mkdir()
        git(target, "init", "--quiet", "--object-format=sha256")
        before = snapshot(self.root)
        writer = IntegrationCommitWriter(target, governed_product=self.governed)
        with self.assertRaisesRegex(CommitWriteRefused, "SHA-1"):
            writer.write(self.spec, self.frame)
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(git(target, "count-objects", "-v").splitlines()[0], "count: 0")

    def test_object_store_and_ref_directory_aliases_into_the_product_are_refused(self) -> None:
        """R64/design §8: physical writes stay in scratch even when Git storage directories are symlinked."""

        for name in ("objects", "refs"):
            with self.subTest(directory=name):
                target = init_repo(self.root / ("alias-" + name))
                original = target / ".git" / name
                original.rename(original.with_name(name + "-original"))
                original.symlink_to(self.governed / ".git" / name, target_is_directory=True)
                before = snapshot(self.root)
                writer = IntegrationCommitWriter(target, governed_product=self.governed)
                with self.assertRaisesRegex(CommitWriteRefused, "governed"):
                    writer.write(self.spec, self.frame)
                self.assertEqual(snapshot(self.root), before)

    def test_missing_merge_spec_and_invalid_frame_are_refused_before_writes(self) -> None:
        """R64: no merge spec permits a ref write; frame refs must name id(Y), never arbitrary ref syntax."""

        before = snapshot(self.root)
        for spec, frame in ((None, self.frame), (IntegrationCommit("unknown", self.spec.commit), self.frame),
                            (replace(self.spec, objects={}), self.frame), (self.spec, "../../heads/main")):
            with self.subTest(spec=spec, frame=frame):
                with self.assertRaises(CommitWriteRefused):
                    self.writer.write(spec, frame)
                self.assertEqual(snapshot(self.root), before)

    def test_mismatched_object_identity_is_refused_without_a_ref(self) -> None:
        """R64: writing a different commit cannot count as writing the spec; validate bytes before writes."""

        objects = dict(self.spec.objects)
        objects[self.spec.commit] += b"altered"
        before = snapshot(self.root)
        with self.assertRaisesRegex(CommitWriteRefused, "identities"):
            self.writer.write(replace(self.spec, objects=objects), self.frame)
        self.assertEqual(snapshot(self.root), before)

    def test_a_different_written_commit_identity_is_not_retained(self) -> None:
        """R64's post-write identity check: a Git write reporting another commit cannot publish the frame ref."""

        run = subprocess.run
        injected = []

        def wrong_identity(args, **kwargs):
            result = run(args, **kwargs)
            if "hash-object" in args and "-w" in args and "commit" in args:
                injected.append(True)
                result.stdout = b"0" * 40 + b"\n"
            return result

        before = snapshot(self.scratch / ".git/refs")
        with patch("ssds.dispatcher.effects.subprocess.run", side_effect=wrong_identity):
            with self.assertRaisesRegex(CommitWriteRefused, "written object identity"):
                self.writer.write(self.spec, self.frame)
        self.assertEqual(injected, [True], "the actual commit write reached the failure injection")
        self.assertEqual(snapshot(self.scratch / ".git/refs"), before)

    def test_a_frame_ref_already_bound_to_another_commit_is_not_overwritten(self) -> None:
        """R64's one-ref-per-frame retention: a conflicting caller cannot replace an existing frame binding."""

        self.writer.write(self.spec, self.frame)
        x = l4b.transformation_of(self.f.sc.derive().s, self.f.x)
        other = icommit_spec(x, self.f.h, self.f.sc.trees.__getitem__, l4b.M, "another-ledger")
        self.assertNotEqual(other.commit, self.spec.commit)
        before = snapshot(self.root)
        with self.assertRaisesRegex(CommitWriteRefused, "already bound"):
            self.writer.write(other, self.frame)
        self.assertEqual(snapshot(self.root), before)

    def test_inherited_git_redirection_and_scratch_hooks_cannot_write_the_product(self) -> None:
        """Design §8/R64: writes stay in scratch despite process Git redirection or scratch reference hooks."""

        marker = self.root / "hook-ran"
        hook = self.scratch / ".git/hooks/reference-transaction"
        hook.write_text(f"#!/bin/sh\ntouch '{marker}'\n")
        hook.chmod(0o755)
        before = snapshot(self.governed)
        with patch.dict(os.environ, {"GIT_DIR": str(self.governed / ".git"),
                                     "GIT_COMMON_DIR": str(self.governed / ".git"),
                                     "GIT_OBJECT_DIRECTORY": str(self.governed / ".git/objects"),
                                     "GIT_WORK_TREE": str(self.governed)}):
            self.assertEqual(self.writer.write(self.spec, self.frame), self.spec.commit)
        self.assertFalse(marker.exists())
        self.assertEqual(snapshot(self.governed), before)
        self.assertEqual(read_tree(self.scratch, self.spec.commit)["u.md"].data, b"2\n")


class WriterFitness(unittest.TestCase):
    def test_both_sd164_rows_and_the_dispatcher_public_facade_import(self) -> None:
        """SD-164/R64/L5b: effects is a named process and Git-writer exception; Derivation facade is allowed."""

        self.assertIn("ssds.dispatcher.effects", GIT_WRITERS)
        self.assertIn("ssds.dispatcher.effects", PROCESS_EXCEPTIONS)
        self.assertEqual(_run({f"{S}/dispatcher/effects.py":
                               "import subprocess\nfrom ssds.derivation import IntegrationCommit\n"
                               "ARGS = ['git', *HARDENED, 'hash-object', '-w']\n"
                               "REF = ['git', *HARDENED, 'update-ref']\n"}), set())

    def test_a_writer_outside_the_rows_and_a_private_import_are_fitness_failures(self) -> None:
        """L5b's test row: a writer outside the exceptions fails; Manual §26.2 preserves the import boundary."""

        path = f"{S}/dispatcher/not_effects.py"
        self.assertEqual(_run({path: "import subprocess\nARGS = ['git', *HARDENED, 'update-ref']\n"}), {("B1", path)})
        path = f"{S}/dispatcher/effects.py"
        self.assertEqual(_run({path: "from ssds.derivation.icommit import IntegrationCommit\n"}), {("F11", path)})

    def test_production_composition_does_not_import_the_writer(self) -> None:
        """R64/design §8: only explicit scratch composition constructs the writer; cli.py wires none."""

        cli = Path(__file__).resolve().parents[2] / "src/ssds/cli.py"
        module = ast.parse(cli.read_text())
        for node in ast.walk(module):
            if isinstance(node, ast.Import):
                self.assertFalse(any("dispatcher.effects" in alias.name for alias in node.names))
            elif isinstance(node, ast.ImportFrom):
                self.assertFalse(node.module and "dispatcher.effects" in node.module)
                self.assertFalse(any(alias.name in ("effects", "IntegrationCommitWriter") for alias in node.names))


if __name__ == "__main__":
    unittest.main()
