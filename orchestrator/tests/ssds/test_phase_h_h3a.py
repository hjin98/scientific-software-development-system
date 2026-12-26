"""Phase H H3a: local Git witnesses on disposable bare repositories."""

from __future__ import annotations

import contextlib
import errno
import fcntl
import hashlib
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import time
import zlib
from dataclasses import replace
from pathlib import Path
from unittest import mock

from ssds.core.api.v1 import canonical_json
from ssds.ledger import qualification, read
from ssds.ledger.append import AppendFailed, AppendUnavailable, write_checkpoint, write_retirement
from ssds.ledger.qualification import (NOTICE_BOUND, RETIREMENT_FILE, WITNESS_FILE_BOUND, GitWitness, Unjudged,
                                       WitnessModel, currentness, host_keys, qualify)
from . import test_phase_h_h1b as fixtures

_GIT = shutil.which("git")
_IDENTITY = {
    "GIT_AUTHOR_NAME": "Fixture",
    "GIT_COMMITTER_NAME": "Fixture",
    "GIT_AUTHOR_EMAIL": "fixture@invalid",
    "GIT_COMMITTER_EMAIL": "fixture@invalid",
    "GIT_AUTHOR_DATE": "2001-01-01T00:00:00Z",
    "GIT_COMMITTER_DATE": "2001-01-01T00:00:00Z",
}


class LocalWitness(fixtures.Fixture):
    def setUp(self) -> None:
        super().setUp()
        self.led = self.ledger("HARDENED")
        self.model = WitnessModel.from_json(self.led.model)
        self.name = self.led.name
        self.ref = f"refs/ssds/witness/{self.name}"
        self.repo = self.bare("w.git")
        self.first = self.led.at("a0").read(self.name)[0]

    def git(self, *args: str, data: bytes | None = None, repo: Path | None = None,
            check: bool = True, hardened: bool = True):
        repo = self.repo if repo is None else repo
        return subprocess.run(
            [_GIT, *(read.HARDENED if hardened else []), "--git-dir", str(repo), *args],
            input=data, capture_output=True, check=check, env=read.git_environment(_IDENTITY),
        )

    def bare(self, name: str, *config: str) -> Path:
        repo = self.root / name
        self.git("init", "--bare", "--quiet", "--template=", *config, repo=repo)
        return repo

    def oid(self, *args: str, data: bytes | None = None, repo: Path | None = None) -> str:
        return self.git(*args, data=data, repo=repo).stdout.strip().decode("ascii")

    def tip(self, repo: Path | None = None, ref: str | None = None) -> str | None:
        res = self.git("show-ref", "--verify", "--hash", ref or self.ref, repo=repo, check=False)
        return res.stdout.strip().decode("ascii") if res.returncode == 0 else None

    def blob(self, data: bytes, repo: Path | None = None) -> str:
        return self.oid("hash-object", "-w", "--stdin", data=data, repo=repo)

    def delta(self, files, repo: Path | None = None, *, ref: str | None = None,
              parent: str | None = None, publish: bool = True) -> str:
        target = ref or self.ref
        if parent is None:
            parent = self.tip(repo, target)
        raw = b""
        for name, item in sorted(files.items()):
            mode, oid = ("100644", self.blob(item, repo)) if isinstance(item, bytes) else item
            kind = {"040000": "tree", "160000": "commit"}.get(mode, "blob")
            raw += f"{mode} {kind} {oid}\t".encode("ascii") + name + b"\0"
        tree = self.oid("mktree", "-z", "--missing", data=raw, repo=repo)
        tip = self.oid("commit-tree", tree, *([] if parent is None else ["-p", parent]), data=b"fixture\n", repo=repo)
        if publish:
            self.git("update-ref", target, tip, repo=repo)
        return tip

    @staticmethod
    def checkpoint_bytes(cp) -> bytes:
        return canonical_json(cp.to_json())

    @staticmethod
    def note_name(cp) -> str:
        return Path(cp.name).with_suffix(".notice").name

    def look(self, repo: Path | None = None) -> GitWitness:
        return GitWitness(self.repo if repo is None else repo)

    def inspect(self, oid: str) -> list[str]:
        return self.git("ls-tree", "--name-only", oid).stdout.decode().splitlines()

    def denied(self, cause: str, repo: Path | None = None) -> None:
        witness = self.look(repo)
        with mock.patch.object(read.subprocess, "Popen", side_effect=AssertionError("preflight started Git")):
            self.assertIsNone(witness.read(self.name))
            self.assertIsNone(witness.names(self.name))
            self.assertIsInstance(witness.statement(self.name), Unjudged)
            self.assertIn(cause, witness.unread[0].cause)
            with self.assertRaisesRegex(AppendFailed, cause):
                write_checkpoint(witness, self.first)

    def test_delta_history_and_oldest_flat_files(self) -> None:
        write_checkpoint(self.look(), self.first)
        first = self.tip()
        other = self.led.append().checkpoint
        write_checkpoint(self.look(), other)
        second = self.tip()
        self.assertEqual(self.inspect(first), [self.first.name])
        self.assertEqual(self.inspect(second), [other.name])
        self.assertEqual(self.oid("rev-list", "--parents", "-n", "1", second), f"{second} {first}")
        ident = "SSDS Witness <ssds-witness@invalid> 946684800 +0000"
        self.assertEqual(self.git("cat-file", "commit", second).stdout.split(b"\n", 2)[-1],
                         f"author {ident}\ncommitter {ident}\n\nSSDS witness append\n".encode())
        tree = self.oid("rev-parse", second + "^{tree}")
        self.delta({self.first.name.encode(): b"{}", b"\xff.json": b"{}",
                    b"nested": ("040000", tree), b"link.json": ("120000", self.blob(b"target"))})
        witness = self.look()
        self.assertEqual(witness.names(self.name), [self.first.name, other.name])
        self.assertEqual(witness.read(self.name), [self.first, other])
        self.assertEqual(self.git("cat-file", "blob", first + ":" + self.first.name).stdout,
                         self.checkpoint_bytes(self.first))
        raw = b"100644 duplicate\0" + bytes.fromhex(self.blob(b"first"))
        tree = self.oid("hash-object", "-w", "--literally", "-t", "tree", "--stdin", data=raw + raw)
        malformed = self.oid("commit-tree", tree, data=b"fixture\n")
        self.git("update-ref", self.ref, malformed)
        self.assertIsNone(self.look().read(self.name))

    def test_pair_is_atomic_and_notice_is_evidence_only_when_paired(self) -> None:
        self.led.admit(self.led.redesignation(self.led.witnesses("HARDENED", "b")))
        chain = self.led.chain()
        cp = self.led.at("b0").read(self.name)[0]
        file = self.note_name(cp)
        self.assertTrue(cp.noted(host_keys(chain)))
        write_checkpoint(self.look(), self.first)

        def verdict(witness):
            return qualify(chain, {w.id: witness.read(self.name) for w in self.model.witnesses}, self.model,
                           host_keys(chain)).head

        old = self.tip()
        with self.cut("kill-before", self.repo):
            with self.assertRaisesRegex(AppendFailed, "git ended with status -9 and no message"):
                write_checkpoint(self.look(), cp)
        self.assertEqual(self.tip(), old)
        self.assertEqual(verdict(self.look()), 0)
        self.delta({file.encode(): cp.notice.encode()})
        self.assertEqual(self.look().read(self.name), [self.first])
        self.assertEqual(verdict(self.look()), 0)
        self.git("update-ref", self.ref, old)
        with self.cut("kill-after", self.repo):
            write_checkpoint(self.look(), cp)
        self.assertEqual(self.inspect(self.tip()), sorted((cp.name, file)))
        self.assertEqual(verdict(self.look()), 1)

    def test_retry_repairs_only_missing_bytes_and_refuses_conflict(self) -> None:
        cp = replace(self.first, notice=qualification.Notice(b"{}", b"fixture"))
        file = self.note_name(cp)
        for missing in (file, cp.name):
            with self.subTest(missing=missing):
                repo = self.bare(missing + ".git")
                other = cp.name if missing == file else file
                value = self.checkpoint_bytes(cp) if other == cp.name else cp.notice.encode()
                self.delta({other.encode(): value}, repo)
                write_checkpoint(self.look(repo), cp)
                tip = self.tip(repo)
                self.assertEqual(self.git("ls-tree", "--name-only", tip, repo=repo).stdout.decode(), missing + "\n")
                self.assertEqual(self.look(repo).read(self.name)[0].notice, cp.notice)
                write_checkpoint(self.look(repo), cp)
                with self.assertRaisesRegex(AppendFailed, re.escape(f"holds a different file at {self.ref}:{cp.name}")):
                    write_checkpoint(self.look(repo), replace(cp, signature="00"))
                self.assertEqual(self.tip(repo), tip)

    def test_retirement_retry_uses_exact_retained_bytes(self) -> None:
        statement = self.signed(self.led)
        write_retirement(self.look(), statement)
        tip = self.tip()
        self.assertEqual(self.look().statement(self.name), statement)
        self.assertEqual(self.git("cat-file", "blob", tip + ":RETIREMENT").stdout, canonical_json(statement.to_json()))
        write_retirement(self.look(), statement)
        with self.assertRaisesRegex(AppendFailed, re.escape(f"holds a different file at {self.ref}:RETIREMENT")):
            write_retirement(self.look(), self.signed(self.led, position=3))
        self.assertEqual(self.tip(), tip)

    def test_absent_and_empty_are_distinct(self) -> None:
        empty_inside = self.repo / "empty"
        empty_inside.mkdir()
        ordinary = self.repo / "ordinary"
        ordinary.touch()
        for repo in (self.repo / "gone", empty_inside, ordinary):
            with self.subTest(repo=repo):
                witness = self.look(repo)
                self.assertIsNone(witness.read(self.name))
                self.assertIsNone(witness.names(self.name))
                self.assertIsNone(witness.statement(self.name))
                self.assertEqual(witness.unread, ())
                cp = replace(self.first, notice=qualification.Notice(b"{}", b"fixture"))
                with (mock.patch.object(qualification.Notice, "encode", side_effect=AssertionError("encoded too soon")),
                      self.assertRaisesRegex(AppendFailed, "does not answer")):
                    write_checkpoint(witness, cp)
                self.assertFalse((repo / "HEAD").exists())
        self.assertEqual(self.look().read(self.name), [])

    def test_packed_loose_alias_and_uncertain_refs(self) -> None:
        first = self.delta({self.first.name.encode(): self.checkpoint_bytes(self.first)})
        self.git("update-ref", "refs/tags/" + self.ref, first)
        self.git("update-ref", "-d", self.ref)
        self.assertEqual(self.look().read(self.name), [])
        self.git("update-ref", self.ref, first)
        self.git("tag", "-a", "-m", "fixture", "annotated", first)
        self.git("pack-refs", "--all", "--prune")
        self.assertIn(f"\n^{first}\n".encode(), (self.repo / "packed-refs").read_bytes())
        self.assertEqual(self.look().read(self.name), [self.first])
        cp = self.led.append().checkpoint
        write_checkpoint(self.look(), cp)
        new = self.tip()
        self.assertNotEqual(new, first)
        self.assertEqual(self.look().read(self.name), [self.first, cp])
        loose = self.repo / self.ref
        for raw in (b"not-an-object\n", b"ref: refs/heads/gone\n",
                    ("ref: refs/tags/" + self.ref + "\n").encode()):
            with self.subTest(raw=raw):
                loose.write_bytes(raw)
                self.assertIsNone(self.look().read(self.name))
                with self.assertRaisesRegex(AppendFailed, "cannot be read"):
                    write_checkpoint(self.look(), cp)
        loose.write_text(new + "\n")
        loose.chmod(0)
        try:
            if os.geteuid() != 0:
                self.assertIsNone(self.look().read(self.name))
        finally:
            loose.chmod(0o600)
        packed = self.repo / "packed-refs"
        packed.write_bytes(b"not-a-ref\n")
        self.assertIsNone(self.look().read(self.name))
        packed.write_text(f"# pack-refs with: sorted \n{first} refs/tags/z\n{first} refs/tags/a\n")
        self.assertIsNone(self.look().read(self.name))

    def test_store_paths_cannot_supply_foreign_evidence(self) -> None:
        outside = self.bare("outside.git")
        foreign = self.delta({self.first.name.encode(): self.checkpoint_bytes(self.first)}, outside)
        ref = self.repo / self.ref
        ref.parent.mkdir(parents=True)
        ref.write_text(foreign + "\n")
        alternate = self.repo / "objects/info/alternates"
        alternate.write_text(str(outside / "objects") + "\n")
        self.assertEqual(self.tip(), foreign, "positive control: Git alone borrows the tip object")
        self.denied("alternate object store")
        alternate.unlink()
        common = self.repo / "commondir"
        common.write_text(str(outside) + "\n")
        self.assertEqual(self.tip(), foreign, "positive control: Git alone switches stores")
        self.denied("conflicting Git metadata")
        common.unlink()
        ref.unlink()
        ref.symlink_to(outside / self.ref)
        self.denied("symbolic link")
        ref.unlink()
        logs = self.repo / "logs"
        logs.mkdir()
        os.link(outside / self.ref, logs / "linked")
        self.denied("hard-linked reflog")
        (logs / "linked").unlink()
        os.mkfifo(logs / "pipe")
        self.denied("special file")
        (logs / "pipe").unlink()
        for name in ("HEAD", "objects", "refs"):
            path = self.repo / name
            saved = path.with_suffix(".before")
            path.rename(saved)
            self.denied("partial store layout")
            saved.rename(path)
        self.assertEqual(self.tip(outside), foreign)

    def test_object_hard_links_are_local_and_crash_residue_does_not_deny_evidence(self) -> None:
        write_checkpoint(self.look(), self.first)
        tip = self.tip()
        oid = self.oid("rev-parse", tip + ":" + self.first.name)
        object_file = self.repo / "objects" / oid[:2] / oid[2:]
        os.link(object_file, object_file.with_name("tmp_obj_interrupted"))
        sibling = self.bare("sibling.git")
        external = sibling / "objects" / oid[:2] / oid[2:]
        external.parent.mkdir()
        os.link(object_file, external)
        self.assertEqual(self.look().read(self.name), [self.first])
        write_checkpoint(self.look(), self.first)
        self.assertEqual(self.tip(), tip)
        self.assertEqual(self.git("cat-file", "blob", oid, repo=sibling).stdout, self.checkpoint_bytes(self.first))

    def test_damaged_unreferenced_object_cannot_be_published(self) -> None:
        other = self.led.append().checkpoint
        write_checkpoint(self.look(), self.first)
        old = self.tip()
        oid = self.blob(self.checkpoint_bytes(other))
        damaged = self.repo / "objects" / oid[:2] / oid[2:]
        damaged.chmod(0o600)
        damaged.write_bytes(b"truncated")
        with self.assertRaisesRegex(AppendFailed, "could not verify new objects"):
            write_checkpoint(self.look(), other)
        self.assertEqual(self.tip(), old)
        self.assertEqual(self.look().read(self.name), [self.first])

    def test_retirement_resolution_precedes_payload_failures_and_quorum(self) -> None:
        witnesses = {w: self.look(self.bare(w.id + ".git")) for w in self.model.witnesses[:3]}
        for witness in witnesses.values():
            write_checkpoint(witness, self.first)
        last = self.model.witnesses[-1]
        chain = self.led.chain()

        def verdict(repo=None):
            all_witnesses = {**witnesses, last: self.look(repo)}
            reports = {w: obj.read(self.name) for w, obj in all_witnesses.items()}
            statements = {w: obj.statement(self.name) for w, obj in all_witnesses.items()}
            return currentness(chain, reports, statements).state

        bad = b"bad.json"
        unknown = "f" * 40
        self.delta({bad: ("100644", unknown)})
        self.assertEqual(verdict(), "QUALIFIED", "complete names prove retirement absent")
        repo = self.bare("old-retirement.git")
        statement = self.signed(self.led)
        write_retirement(self.look(repo), statement)
        self.delta({bad: ("100644", unknown)}, repo)
        faulted = self.look(repo)
        self.assertIsNone(faulted.read(self.name))
        self.assertEqual(faulted.statement(self.name), statement)
        self.assertEqual(verdict(repo), "RETIRED")
        missing_tree = b"tree " + unknown.encode() + b"\nauthor A <a@invalid> 1 +0000\ncommitter A <a@invalid> 1 +0000\n\n"
        missing = self.oid("hash-object", "-t", "commit", "-w", "--literally", "--stdin", data=missing_tree)
        self.git("update-ref", self.ref, missing)
        self.delta({RETIREMENT_FILE.encode(): canonical_json(statement.to_json())})
        self.assertIsInstance(self.look().statement(self.name), Unjudged)
        self.assertEqual(verdict(), "UNQUALIFIED", "newer retirement cannot decide the oldest value")
        write_retirement(self.look(witnesses[self.model.witnesses[0]].root), statement)
        witnesses[self.model.witnesses[0]] = self.look(witnesses[self.model.witnesses[0]].root)
        self.assertEqual(verdict(), "RETIRED", "an established retirement elsewhere prevails")
        file_error = self.bare("oversize-retirement.git")
        self.delta({RETIREMENT_FILE.encode(): b" " * (WITNESS_FILE_BOUND + 1)}, file_error)
        self.assertIsInstance(self.look(file_error).statement(self.name), Unjudged)

    def test_one_completed_or_failed_look_per_id_writes_look_again(self) -> None:
        original = self.look()
        self.assertEqual(original.names(self.name), [])
        write_checkpoint(original, self.first)
        self.assertEqual(original.read(self.name), [])
        self.assertEqual(self.look().read(self.name), [self.first])
        other = replace(self.first, ledger_id="other")
        write_checkpoint(original, other)
        self.assertEqual(original.read("other"), [other])
        locked = self.repo / "objects/info/alternates"
        locked.touch()
        failed = self.look()
        self.assertIsInstance(failed.statement(self.name), Unjudged)
        locked.unlink()
        self.assertIsNone(failed.names(self.name))
        write_checkpoint(failed, self.first)
        self.assertIsNone(failed.read(self.name))
        self.assertEqual(self.look().read(self.name), [self.first])

    def test_individual_bounds_and_notice_only_payload(self) -> None:
        cp = self.first
        note = self.note_name(cp)
        for name, bound in ((cp.name, WITNESS_FILE_BOUND), (RETIREMENT_FILE, WITNESS_FILE_BOUND), (note, NOTICE_BOUND)):
            with self.subTest(name=name):
                repo = self.bare(name + ".git")
                old = self.delta({name.encode(): b" " * bound}, repo)
                self.assertEqual(self.look(repo).names(self.name), [name])
                self.assertEqual(self.look(repo).read(self.name), [])
                self.git("update-ref", "-d", self.ref, repo=repo)
                self.delta({name.encode(): b" " * (bound + 1)}, repo)
                self.assertIsNone(self.look(repo).names(self.name))
                self.git("update-ref", self.ref, old, repo=repo)
        oversized = replace(cp, signature="00" * (WITNESS_FILE_BOUND // 2))
        with self.assertRaisesRegex(AppendFailed, "more than 1048576 bytes"):
            write_checkpoint(self.look(), oversized)
        self.assertIsNone(self.tip())
        empty = len(qualification.Notice(b"", b"fixture").encode())
        noted = replace(cp, notice=qualification.Notice(b"x" * (NOTICE_BOUND + 1 - empty), b"fixture"))
        self.assertEqual(len(noted.notice.encode()), 16777217)
        with self.assertRaises(AppendFailed) as refused:
            write_checkpoint(self.look(), noted)
        self.assertEqual(str(refused.exception),
                         f"Git witness {self.repo} cannot retain {self.ref}:{note}: more than 16777216 bytes")
        self.assertIsNone(self.tip())

    def test_allowed_local_config_and_disallowed_syntax_before_git_start(self) -> None:
        canonical = (self.repo / "config").read_text()
        config = self.repo / "config"
        for value in (None, "true", "false"):
            for shared in ("0", "1", "2"):
                with self.subTest(value=value, shared=shared):
                    config.write_text(canonical.replace("[core]", "[CoRe]") +
                                      f"\tSymlinks = false\n\tsharedRepository = {shared}\n" +
                                      (f"[receive]\n\tdenyDeletes = {value}\n\tdenyNonFastForwards = {value}\n"
                                       if value else ""))
                    self.assertEqual(self.look().read(self.name), [])
                    write_checkpoint(self.look(), self.first)
                    self.assertEqual(self.look().read(self.name), [self.first])
                    self.git("update-ref", "-d", self.ref)
        for mode in ("group", "all"):
            shared = self.bare(mode + ".git", "--shared=" + mode)
            self.assertEqual(self.look(shared).read(self.name), [])
            write_checkpoint(self.look(shared), self.first)
        for line, reason in (("sharedRepository = 0640", "configuration value"),
                             ("filemode = true", "duplicate configuration key"),
                             ("worktree = outside", "configuration key"),
                             ('symlinks = "false"', "configuration is not a literal"),
                             ("symlinks = false # trailing", "configuration is not a literal"),
                             ("symlinks = false\\", "configuration continuation"),
                             ("symlinks = false\0", "configuration contains"),
                             ('[core "subsection"]', "configuration is not a literal")):
            with self.subTest(line=line):
                config.write_text(canonical + line + "\n")
                self.denied(reason)
        numeric = self.bare("numeric.git", "--shared=0640")
        self.denied("configuration value", numeric)

    def test_hardening_disables_hook_and_one_bad_witness_cannot_qualify_a_different_head(self) -> None:
        marker = self.root / "ran"
        hooks = self.repo / "hooks"
        hooks.mkdir()
        hook = hooks / "reference-transaction"
        hook.write_text(f"#!/bin/sh\nprintf ran > '{marker}'\n")
        hook.chmod(0o700)
        first = self.delta({self.first.name.encode(): self.checkpoint_bytes(self.first)}, publish=False)
        self.git("update-ref", self.ref, first, hardened=False)
        self.assertEqual(marker.read_bytes(), b"ran")
        marker.unlink()
        cp = self.led.append().checkpoint
        witnesses = {}
        for spec in self.model.witnesses:
            repo = self.repo if spec.id == "a0" else self.bare(spec.id + ".git")
            write_checkpoint(self.look(repo), self.first)
            write_checkpoint(self.look(repo), cp)
            witnesses[spec] = repo
        self.assertFalse(marker.exists())
        chain = self.led.chain()
        self.git("update-ref", self.ref, first)
        self.delta({cp.name.encode(): self.checkpoint_bytes(replace(cp, signature="00"))})
        reports = {w: self.look(repo).read(self.name) for w, repo in witnesses.items()}
        state = qualify(chain, {w.id: values for w, values in reports.items()}, self.model, host_keys(chain))
        self.assertEqual((state.state, state.head, state.head_digest), ("QUALIFIED", 1, cp.entry_digest))
        reports[self.model.witnesses[-1]] = [self.first]
        state = qualify(chain, {w.id: values for w, values in reports.items()}, self.model, host_keys(chain))
        self.assertNotEqual(state.head, 1, "the forged checkpoint cannot supply the third holder")
        self.assertFalse(marker.exists())

    @contextlib.contextmanager
    def cut(self, case: str, repo: Path, *, rival=None):
        """Run the real child before or after a precisely located fixture fault."""

        real = subprocess.Popen
        calls = []
        wrapper = self.root / "cut.py"
        wrapper.write_text(
            "import os, signal, subprocess, sys, time\n"
            "from pathlib import Path\n"
            "kind, store, *argv = sys.argv[1:]\n"
            "if 'after' in kind:\n"
            "    subprocess.run(argv, check=True, close_fds=False)\n"
            "if 'corrupt' in kind:\n"
            "    listing = subprocess.check_output([argv[0], '--git-dir', store, 'ls-tree', argv[-2]])\n"
            "    oid = listing.partition(b'\\t')[0].split()[-1].decode()\n"
            "    obj = Path(store) / 'objects' / oid[:2] / oid[2:]\n"
            "    obj.chmod(0o600); obj.write_bytes(b'damaged fixture')\n"
            "if 'lost' in kind:\n"
            "    path = Path(store); path.rename(path.with_suffix('.missing'))\n"
            "if 'kill' in kind:\n"
            "    os.kill(os.getpid(), signal.SIGKILL)\n"
            "else:\n"
            "    time.sleep(30)\n"
        )

        def launch(argv, *args, **kwargs):
            if argv[0] == "git" and str(repo) in argv and "update-ref" in argv:
                calls.append(argv)
                if rival is not None:
                    rival(argv)
                if case == "no-start":
                    raise OSError(errno.EAGAIN, "fixture Git did not start")
                if case != "peer":
                    argv = [sys.executable, str(wrapper), case, str(repo), _GIT, *argv[1:]]
            return real(argv, *args, **kwargs)

        with mock.patch.object(read.subprocess, "Popen", side_effect=launch):
            yield calls

    def test_contention_counts_only_real_cas_and_final_held_bytes(self) -> None:
        write_checkpoint(self.look(), self.first)
        cp = self.led.append().checkpoint
        for publish_at in (1, 5, 6):
            with self.subTest(publish_at=publish_at):
                repo = self.bare(f"peer-{publish_at}.git")
                write_checkpoint(self.look(repo), self.first)
                count = 0

                def rival(argv):
                    nonlocal count
                    count += 1
                    items = {f"peer-{count}".encode(): str(count).encode()}
                    if count == publish_at:
                        items[cp.name.encode()] = self.checkpoint_bytes(cp)
                    self.delta(items, repo)

                with self.cut("peer", repo, rival=rival) as calls:
                    if publish_at == 6:
                        with self.assertRaisesRegex(AppendFailed, "after 5 attempts"):
                            write_checkpoint(self.look(repo), cp)
                    else:
                        write_checkpoint(self.look(repo), cp)
                self.assertEqual(len(calls), min(publish_at, 5))
                self.assertEqual(self.look(repo).read(self.name), [self.first, cp] if publish_at < 6 else [self.first])
        repo = self.bare("same-peer.git")
        write_checkpoint(self.look(repo), self.first)
        with self.cut("peer", repo, rival=lambda argv: self.git("update-ref", *argv[-3:-1], repo=repo)) as calls:
            write_checkpoint(self.look(repo), cp)
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.look(repo).read(self.name), [self.first, cp])

    def test_lock_failure_stays_known_and_start_failure_stays_operational(self) -> None:
        write_checkpoint(self.look(), self.first)
        before = self.tip()
        cp = self.led.append().checkpoint
        lock = self.repo / (self.ref + ".lock")
        lock.touch()
        with self.cut("peer", self.repo) as calls:
            with self.assertRaisesRegex(AppendFailed, "could not move.*cannot lock ref"):
                write_checkpoint(self.look(), cp)
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.tip(), before)
        self.assertTrue(lock.is_file())
        lock.unlink()
        with self.cut("no-start", self.repo), self.assertRaisesRegex(AppendUnavailable, "fixture Git did not start"):
            write_checkpoint(self.look(), cp)
        self.assertEqual(self.tip(), before)

    def test_reconciles_timeout_or_lost_observation_by_exact_readback(self) -> None:
        for case, moves in (("kill-before-lost", False), ("kill-after-lost", True),
                            ("timeout-before", False), ("timeout-after", True)):
            with self.subTest(case=case):
                repo = self.bare(case + ".git")
                before = self.tip(repo)
                with mock.patch.object(read, "_WITNESS_IDLE", 0.25), self.cut(case, repo) as calls:
                    if "lost" in case:
                        with self.assertRaisesRegex(AppendFailed, "not known whether.*witness does not answer"):
                            write_checkpoint(self.look(repo), self.first)
                    elif moves:
                        write_checkpoint(self.look(repo), self.first)
                    else:
                        with self.assertRaisesRegex(AppendFailed, "could not move.*git timed out"):
                            write_checkpoint(self.look(repo), self.first)
                if not repo.exists():
                    repo.with_suffix(".missing").rename(repo)
                self.assertEqual(len(calls), 1)
                self.assertEqual(self.tip(repo) != before, moves)
                self.assertEqual(self.look(repo).read(self.name), [self.first] if moves else [])
        with self.cut("kill-after-corrupt", self.repo) as calls:
            with self.assertRaisesRegex(AppendFailed, "cannot be read"):
                write_checkpoint(self.look(), self.first)
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.tip(), calls[0][-2], "the observed OID alone does not prove byte retention")

    def test_readback_retries_a_peer_move_between_metadata_and_git(self) -> None:
        base = self.delta({self.first.name.encode(): self.checkpoint_bytes(self.first)})
        next_cp = self.led.append().checkpoint
        new = self.delta({next_cp.name.encode(): self.checkpoint_bytes(next_cp)}, publish=False)
        original = subprocess.Popen
        looked = []

        def launch(argv, *args, **kwargs):
            if argv[0] == "git" and "show-ref" in argv and str(self.repo) in argv:
                if not looked:
                    self.git("update-ref", self.ref, new, base)
                looked.append(argv)
            return original(argv, *args, **kwargs)

        with mock.patch.object(read.subprocess, "Popen", side_effect=launch):
            self.assertEqual(self.look().read(self.name), [self.first, next_cp])
        self.assertEqual(len(looked), 2)

        lock = self.repo / (self.ref + ".lock")
        lock.touch()
        lstat = Path.lstat
        unlocked = []

        def peer_finished(path):
            if path == lock:
                unlocked.append(path)
                lock.unlink()
            return lstat(path)

        with mock.patch.object(Path, "lstat", peer_finished):
            self.assertEqual(self.look().read(self.name), [self.first, next_cp])
        self.assertEqual(unlocked, [lock])

    def test_operation_budget_and_bounded_batch_close(self) -> None:
        statement = self.signed(self.led)
        write_retirement(self.look(), statement)
        runner = self.root / "child.py"
        runner.write_text(
            "import os, signal, subprocess, sys, time\n"
            "mode, *argv = sys.argv[1:]\n"
            "if mode == 'blocked':\n"
            "    signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
            "    while True: time.sleep(0.01)\n"
            "if mode == 'close':\n"
            "    subprocess.run(argv, check=True)\n"
            "if mode == 'progress':\n"
            "    until = time.monotonic() + 1.1\n"
            "    while time.monotonic() < until:\n"
            "        os.write(2, b'bounded diagnostic\\n'); time.sleep(0.01)\n"
            "    sys.exit(7)\n"
            "while True: time.sleep(0.01)\n"
        )
        original = subprocess.Popen

        for mode in ("blocked", "close", "progress"):
            with self.subTest(mode=mode):
                stages = []

                def launch(argv, *args, **kwargs):
                    batch = argv[0] == "git" and "cat-file" in argv and str(self.repo) in argv
                    if batch:
                        argv = [sys.executable, str(runner), mode, _GIT, *argv[1:]]
                    child = original(argv, *args, **kwargs)
                    if batch:
                        stages.append(child)
                    return child

                start = time.monotonic()
                witness = self.look()
                with (mock.patch.object(read.subprocess, "Popen", side_effect=launch),
                      mock.patch.object(read, "_WITNESS_IDLE", 0.15),
                      mock.patch.object(qualification, "WITNESS_TIMEOUT", 0.55)):
                    self.assertIsNone(witness.read(self.name))
                self.assertLess(time.monotonic() - start, 0.65)
                self.assertEqual(len(stages), 1)
                self.assertIsNotNone(stages[0].returncode, "the stalled child was reaped")
                self.assertIn("git timed out", witness.unread[0].cause)
                if mode == "close":
                    self.assertEqual(witness.statement(self.name), statement)
                else:
                    self.assertIsInstance(witness.statement(self.name), Unjudged)

    def test_cas_child_keeps_writer_lock_after_parent_death(self) -> None:
        lockfile = self.root / "writer.lock"
        child_ready = self.root / "child-ready"
        release = self.root / "release-child"
        script = self.root / "lock-fixture.py"
        script.write_text(
            "import fcntl, os, subprocess, sys, time\n"
            "from pathlib import Path\n"
            "kind, *args = sys.argv[1:]\n"
            "if kind == 'cas':\n"
            "    os.fstat(int(args[0]))\n"
            "    Path(args[1]).write_text(str(os.getpid()))\n"
            "    deadline = time.monotonic() + 5\n"
            "    while not Path(args[2]).exists() and time.monotonic() < deadline: time.sleep(0.01)\n"
            "    os.execv(args[3], args[3:])\n"
            "from ssds.ledger import read\n"
            "from ssds.ledger.append import write_checkpoint\n"
            "from ssds.ledger.qualification import Checkpoint, GitWitness\n"
            "lock, ready, release, repo, git, name, oid, commit, key, sig = args\n"
            "fd = os.open(lock, os.O_RDWR | os.O_CREAT, 0o600)\n"
            "fcntl.flock(fd, fcntl.LOCK_EX)\n"
            "start = subprocess.Popen\n"
            "def wrapped(argv, *args, **kwargs):\n"
            "    if 'update-ref' in argv:\n"
            "        argv = [sys.executable, __file__, 'cas', str(fd), ready, release, git, *argv[1:]]\n"
            "    return start(argv, *args, **kwargs)\n"
            "read.subprocess.Popen = wrapped\n"
            "write_checkpoint(GitWitness(Path(repo), (fd,)), Checkpoint(name, 0, oid, commit, key, sig))\n"
        )
        witness = self.first
        with subprocess.Popen(
            [sys.executable, str(script), "writer", str(lockfile), str(child_ready), str(release), str(self.repo),
             _GIT, self.name, witness.entry_digest, witness.entry_commit, witness.host_key_id, witness.signature],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ) as writer:
            try:
                until = time.monotonic() + 2
                while not child_ready.exists():
                    if writer.poll() is not None:
                        self.fail(writer.communicate()[1].decode())
                    self.assertLess(time.monotonic(), until, "the CAS never got its writer lock")
                    time.sleep(0.01)
                self.assertIsNone(self.tip())
                writer.kill()
                writer.wait(timeout=1)
                with lockfile.open("r+b") as handle:
                    with self.assertRaises(BlockingIOError):
                        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    release.touch()
                    until = time.monotonic() + 2
                    while True:
                        try:
                            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        except BlockingIOError:
                            self.assertLess(time.monotonic(), until, "the CAS lock stayed held")
                            time.sleep(0.01)
                        else:
                            break
                self.assertEqual(self.look().read(self.name), [self.first])
            finally:
                release.touch(exist_ok=True)
                if writer.poll() is None:
                    writer.send_signal(signal.SIGKILL)
                    writer.wait(timeout=1)

    def test_aggregate_budget_counts_unknown_files_and_prospective_delta(self) -> None:
        # Use a small budget for this fast discriminator. The build separately measures the actual 64 MiB boundary.
        cp = self.checkpoint_bytes(self.first)
        head = self.delta({b"unknown": b"x" * 4000})
        tree = self.oid("rev-parse", head + "^{tree}")
        history = 4000 + sum(int(self.oid("cat-file", "-s", target)) for target in (head, tree))
        delta = self.delta({self.first.name.encode(): cp}, publish=False)
        delta_tree = self.oid("rev-parse", delta + "^{tree}")
        append_identity = b"SSDS Witness <ssds-witness@invalid> 946684800 +0000"
        change = (f"tree {delta_tree}\nparent {head}\n".encode() + b"author " + append_identity
                  + b"\ncommitter " + append_identity + b"\n\nSSDS witness append\n")
        proposed = len(cp) + len(change) + int(self.oid("cat-file", "-s", delta_tree))
        with mock.patch.object(read, "WITNESS_HISTORY_BOUND", history + proposed - 1):
            self.assertEqual(self.look().names(self.name), ["unknown"])
            with self.assertRaisesRegex(AppendFailed, "history would exceed"):
                write_checkpoint(self.look(), self.first)
        self.assertEqual(self.tip(), head)
        with mock.patch.object(read, "WITNESS_HISTORY_BOUND", history - 1):
            self.assertIsNone(self.look().names(self.name))
        with mock.patch.object(read, "WITNESS_HISTORY_BOUND", history + proposed):
            write_checkpoint(self.look(), self.first)
            self.assertEqual(self.look().names(self.name), sorted([self.first.name, "unknown"]))

    def test_object_header_identity_and_type_before_body(self) -> None:
        self.delta({self.first.name.encode(): self.checkpoint_bytes(self.first)})
        cmd = self.root / "frame.py"
        cmd.write_text(
            "import os, sys, time\n"
            "name = sys.stdin.buffer.readline().rstrip(b'\\n')\n"
            "mode = sys.argv[1]\n"
            "wrong = b'0' * 40 if mode == 'oid' else name\n"
            "kind = b'tree' if mode == 'type' else b'commit'\n"
            "size = b'90000000' if mode == 'size' else b'80'\n"
            "os.write(1, b' '.join((wrong, kind, size)) + b'\\n')\n"
            "while True: time.sleep(0.01)\n"
        )
        original = subprocess.Popen
        for case in ("oid", "type", "size"):
            with self.subTest(case=case):

                def launch(argv, *args, **kwargs):
                    if argv[0] == "git" and "cat-file" in argv:
                        argv = [sys.executable, str(cmd), case]
                    return original(argv, *args, **kwargs)

                witness = self.look()
                with (mock.patch.object(read.subprocess, "Popen", side_effect=launch),
                      mock.patch.object(read, "_WITNESS_IDLE", 0.3)):
                    self.assertIsNone(witness.read(self.name))
                self.assertIn("history exceeds" if case == "size" else "invalid commit header",
                              witness.unread[0].cause)

    def test_read_rejects_different_stored_bytes_even_if_git_reads_them(self) -> None:
        write_checkpoint(self.look(), self.first)
        oid = self.oid("rev-parse", self.tip() + ":" + self.first.name)
        obj = self.repo / "objects" / oid[:2] / oid[2:]
        wrong = self.checkpoint_bytes(replace(self.first, signature="00"))
        obj.chmod(0o600)
        obj.write_bytes(zlib.compress(f"blob {len(wrong)}\0".encode() + wrong))
        self.assertEqual(self.git("cat-file", "blob", oid).stdout, wrong)
        witness = self.look()
        self.assertIsNone(witness.read(self.name))
        self.assertIn("bytes do not match their object ID", witness.unread[0].cause)
        self.assertIsNone(witness.statement(self.name))

    def children(self, change):
        """Start the Git children of the code under test as ``change(argv, kwargs)`` says; this fixture's own as they are."""

        real = subprocess.Popen

        def launch(argv, *args, **kwargs):
            return real(change(argv, kwargs) or argv if argv[0] == "git" else argv, *args, **kwargs)

        return mock.patch.object(read.subprocess, "Popen", side_effect=launch)

    def test_a_multi_pack_index_cannot_supply_another_stores_objects(self) -> None:
        outside = self.bare("outside.git")
        foreign = self.delta({self.first.name.encode(): self.checkpoint_bytes(self.first)}, outside)
        self.git("repack", "-a", "-d", "-q", repo=outside)
        self.git("multi-pack-index", "write", repo=outside)
        packs = outside / "objects/pack"
        self.assertEqual(self.look(outside).read(self.name), [self.first], "a store's own index does no harm")
        raw = (packs / "multi-pack-index").read_bytes()
        table = [struct.unpack_from(">4sQ", raw, 12 + 12 * i) for i in range(raw[6] + 1)]
        bodies = {name: raw[at:end] for (name, at), (_, end) in zip(table, table[1:], strict=False)}
        name = b"../../../outside.git/objects/pack/" + next(packs.glob("*.idx")).name.encode() + b"\0"
        bodies[b"PNAM"] = name + b"\0" * (-len(name) % 4)
        head, body, at = raw[:12], b"", 12 + 12 * len(table)
        for chunk, data in bodies.items():
            head += struct.pack(">4sQ", chunk, at + len(body))
            body += data
        crafted = head + struct.pack(">4sQ", b"\0" * 4, at + len(body)) + body
        (self.repo / "objects/pack").mkdir(exist_ok=True)
        (self.repo / "objects/pack/multi-pack-index").write_bytes(crafted + hashlib.sha1(crafted).digest())
        self.assertEqual(self.oid("cat-file", "-t", foreign), "commit", "positive control: Git alone borrows the objects")
        write_checkpoint(self.look(), self.first)
        own = self.tip()
        self.git("update-ref", self.ref, foreign)
        self.assertIsNone(self.look().read(self.name))
        self.git("update-ref", self.ref, own)
        shutil.rmtree(outside)
        self.assertEqual(self.look().read(self.name), [self.first], "the write kept every object here")

    def test_a_failing_git_proves_no_absence(self) -> None:
        for said, cause in (("fatal: fixture", "fatal: fixture"), ("", "git ended with status 128 and no message")):
            with self.subTest(said=said):
                code = f"import sys; sys.stderr.write({said!r}); sys.exit(128)"
                witness = self.look()
                with self.children(lambda argv, _: [sys.executable, "-c", code] if "show-ref" in argv else None):
                    self.assertIsNone(witness.read(self.name))
                    self.assertIsInstance(witness.statement(self.name), Unjudged)
                    with self.assertRaisesRegex(AppendFailed, "cannot be read at .*: " + cause):
                        write_checkpoint(self.look(), self.first)
                self.assertEqual(witness.unread, (Unjudged(self.repo / self.ref, cause),))
        self.assertIsNone(self.tip())

    def test_a_lasting_disagreement_is_unreadable(self) -> None:
        write_checkpoint(self.look(), self.first)
        looked = []

        def other(argv, _):
            if "show-ref" in argv:
                looked.append(argv)
                return [sys.executable, "-c", "print('1' * 40)"]

        witness = self.look()
        with self.children(other):
            self.assertIsNone(witness.read(self.name))
        self.assertEqual((witness.unread[0].cause, len(looked)), ("Git and witness ref metadata disagree", 5))

    def test_a_batch_child_that_ends_in_failure_fails_the_look(self) -> None:
        write_checkpoint(self.look(), self.first)
        code = "import subprocess, sys; subprocess.call(sys.argv[1:]); sys.exit(3)"
        witness = self.look()
        with self.children(lambda argv, _: [sys.executable, "-c", code, *argv] if "cat-file" in argv else None):
            self.assertIsNone(witness.read(self.name))
        self.assertEqual(witness.unread[0].cause, "git ended with status 3 and no message")

    def test_an_object_file_gone_since_its_folder_was_listed(self) -> None:
        write_checkpoint(self.look(), self.first)
        gone = self.repo / "objects/tmp_obj_fixture"
        gone.touch()
        lstat = Path.lstat

        def finished(path):
            if path == gone:
                gone.unlink()
            return lstat(path)

        with mock.patch.object(Path, "lstat", finished):
            self.assertEqual(self.look().read(self.name), [self.first])
        self.assertFalse(gone.exists())

    def test_only_the_first_parents_history_is_read(self) -> None:
        other = self.led.append().checkpoint
        first = self.delta({self.first.name.encode(): self.checkpoint_bytes(self.first)})
        beside = self.delta({other.name.encode(): self.checkpoint_bytes(other)}, ref="refs/heads/beside")
        tree = self.oid("rev-parse", first + "^{tree}")
        merge = self.oid("commit-tree", tree, "-p", first, "-p", beside, data=b"fixture\n")
        self.git("update-ref", self.ref, merge)
        self.assertEqual(self.look().names(self.name), [self.first.name])

    def test_one_deadline_covers_every_attempt_of_a_write(self) -> None:
        """Each object written takes 10 seconds of a shifted clock, so the second attempt cannot end within the 60. A clock
        shifted past the deadline while the ref moves leaves its outcome unknown."""

        write_checkpoint(self.look(), self.first)
        cp = self.led.append().checkpoint
        clock, shift = time.monotonic, [0.0]
        moves = []

        def slow(argv, _):
            if "hash-object" in argv:
                shift[0] += 10
            if "update-ref" in argv:
                moves.append(argv)
                self.delta({f"peer-{len(moves)}".encode(): b"x"})

        with mock.patch.object(time, "monotonic", lambda: clock() + shift[0]), self.children(slow):
            with self.assertRaises(AppendFailed) as late:
                write_checkpoint(self.look(), cp)
        self.assertEqual((str(late.exception), len(moves)), (
            f"Git witness {self.repo} could not finish writing {self.ref}: 60-second deadline exceeded", 1))

        def late_move(argv, _):
            if "update-ref" in argv:
                moves.append(argv)
                shift[0] += 100

        before = self.tip()
        with mock.patch.object(time, "monotonic", lambda: clock() + shift[0]), self.children(late_move):
            with self.assertRaises(AppendFailed) as unknown:
                write_checkpoint(self.look(), cp)
        self.assertEqual(str(unknown.exception), f"Git witness {self.repo}: it is not known whether {self.ref} moved from "
                                                 f"{before} to {moves[-1][-2]}: no time for ref read-back")

    def test_every_child_runs_as_the_rules_say(self) -> None:
        seen = []
        lock = os.open(self.root / "lock", os.O_RDWR | os.O_CREAT, 0o600)
        try:
            with self.children(lambda argv, kwargs: seen.append((argv, kwargs))):
                write_checkpoint(GitWitness(self.repo, (lock,)), self.first)
        finally:
            os.close(lock)
        durable = "core.fsyncObjectFiles=true", "core.fsync=objects,reference", "core.fsyncMethod=fsync"
        self.assertEqual({a for argv, _ in seen for a in argv if a in ("show-ref", "hash-object", "cat-file", "update-ref")},
                         {"show-ref", "hash-object", "cat-file", "update-ref"})
        for argv, kwargs in seen:
            writes, moves = "hash-object" in argv, "update-ref" in argv
            with self.subTest(argv=argv):
                self.assertEqual(kwargs["env"]["GIT_ALLOC_LIMIT"], "64m")
                self.assertEqual(kwargs["pass_fds"], (lock,) if moves else ())
                self.assertEqual([option in argv for option in durable], [writes or moves] * 3)
                self.assertEqual("--no-deref" in argv, moves)
