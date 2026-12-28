"""Phase H part H4a-1 (plan §3, reading H4R2; findings F-H4-2, F-H4-7): an interrupted genesis is finished by the same
command with the same signature, and by nothing else. Every claim is tested at the real owner, on fixture ledgers; the
outcomes and the sentences expected are the reading's. "Unchanged" leaves out the files of the two locks alone."""

from __future__ import annotations

import contextlib
import errno
import hashlib
import os
import re
import shutil
import subprocess
import unittest
from collections.abc import Iterator
from pathlib import Path
from unittest import mock

from ssds.admission import genesis
from ssds.admission.engine import Admission, AdmissionHalted
from ssds.admission.genesis import AdmissionHome, GenesisRefused, admit_genesis, genesis_approval_message
from ssds.core.api.v1 import canonical_json
from ssds.ledger import append, qualification, resources
from ssds.ledger.append import AppendRefused, HostKey, write_checkpoint
from ssds.ledger.qualification import FileWitness, HomeRefused
from ssds.ledger.read import ledger_head, ledger_ref, read_chain

from ._fixtures import commit, git, human_key, sshsig
from . import test_gate_lift_l7c as l7c, test_phase_g_step11c as pilot, test_phase_h_h3f as h3f
from .test_phase_h_h1b import Killed
from .test_phase_h_h1c import RESOLUTION, Fixture
from .test_phase_h_h3f import away, back, cut_at, halted

EXISTS = ("ledger demo already exists at {}: a genesis creates its own ledger repository and never writes into an existing "
          "one")
ASK = "; the genesis may be admitted already: ask `ssds status --ledger demo`"
UNWRITTEN = ("Its first receipt was never written, or the witness has lost what it held. If this home and its witness were "
             "never put back from a copy, and nothing was lost from the witness, repeat the genesis command with the same "
             "signature. If you do not know that, change nothing, keep every copy, and ask.")
OTHER = ("The witness's folder {} holds {!r}, which does not read as the checkpoint that this host signs for this genesis. "
         "This command changed nothing. Change nothing, keep every copy, and ask.")
NOT_COMPLETED = (r"(?s)^The genesis of demo was not completed: .+\. Once that is resolved, repeat this command with the same "
                 r"signature: it looks first at what is there\.$")
GIT_WRITES = {"init", "fetch", "hash-object", "mktree", "commit-tree", "update-ref"}


def tree(root: Path) -> dict[str, str | None] | None:
    """Everything under ``root``, each file by its digest, folders and Git's leftover locks too, but not the home's own
    two locks."""

    if not root.is_dir():
        return None
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
            for p in sorted(root.rglob("*")) if p.name not in ("writer.lock", "high-water.lock")}


def listing(root: Path) -> list[tuple[str, int]]:
    """Names and sizes, for a tree with a file that cannot be read."""

    return sorted((str(p.relative_to(root)), p.lstat().st_size) for p in root.rglob("*") if p.is_file())


def written(root: Path) -> dict[str, tuple[int, int]]:
    """When everything under ``root`` was last written, for a write that leaves the same bytes."""

    return {str(p): (p.stat().st_ino, p.stat().st_mtime_ns) for p in root.rglob("*")}


def killed_at(number: int, home: Path, call) -> bool:
    """:func:`cut_at`, which also ends before each Git process that writes."""

    def counted() -> None:
        real = subprocess.run

        def run(argv, *args, **kw):
            if GIT_WRITES & set(argv):
                with contextlib.suppress(FileNotFoundError):
                    os.unlink(home / ".a Git process that writes")  # never there: an effect that only counts
            return real(argv, *args, **kw)

        with mock.patch.object(subprocess, "run", run):
            call()

    return cut_at(number, home, counted)


class Genesis(h3f.Genesis):
    @property
    def ledger(self) -> Path:
        return self.home.ledger_repository("demo")

    @property
    def folder_(self) -> Path:
        return self.witness / "demo"

    def admit(self, signature: str):
        return admit_genesis(self.home, "demo", signature)

    def refused(self, signature: str, why: str, *more: str) -> None:
        """Refused for ``why`` alone, with everything in the home unchanged."""

        before = tree(self.home.root)
        with self.assertRaises(GenesisRefused) as caught:
            self.admit(signature)
        self.assertEqual(caught.exception.problems, (why, *more))
        self.assertEqual(tree(self.home.root), before)

    def exists(self) -> str:
        return EXISTS.format(self.ledger)

    def kept(self) -> list[str]:
        """The pin and the mark that are there."""

        return sorted(p.name for p in (self.home.root / "state" / "demo").glob("*.json") if not p.name.startswith("."))

    def entry_commits(self) -> list[str]:
        """Every commit of an entry among the repository's objects, asked of Git without the product code."""

        if not (self.ledger / "HEAD").exists():
            return []
        listed = [line.split() for line in git(self.ledger, "cat-file", "--batch-all-objects", "--batch-check").splitlines()]
        return [oid for oid, kind, _ in listed if kind == "commit"
                and re.search(r"\n\nssds ledger demo #\d+$", git(self.ledger, "cat-file", "commit", oid))]

    def cuts(self, **changes) -> Iterator[tuple[int, str]]:
        """One prepared genesis after another, each with its admission killed one effect later than the one before: that
        effect's number and the signature."""

        number = 0
        while True:
            self.fresh()
            signature = self.ready(**changes)
            if not killed_at(number, self.home.root, lambda: self.admit(signature)):  # noqa: B023
                break
            yield number, signature
            number += 1
        self.assertGreater(number, 25)

    def finished(self) -> None:
        """One genesis, held, with pin and mark, and a start goes on."""

        Admission(self.home, "demo", self.trees).held_head()
        entries = read_chain(self.ledger, "demo").entries
        self.assertEqual(len(entries), 1)
        self.assertEqual([c.entry_digest for c in FileWitness(self.witness).read("demo")], [entries[0].digest])
        self.assertEqual(self.kept(), ["genesis.json", "high-water.json"])

    def finishes(self, signature: str) -> None:
        """The ref is there: its entry stays, and nothing is written to the repository."""

        head, before = ledger_head(self.ledger, "demo"), written(self.home.root / "ledgers")
        admitted = self.admit(signature)
        self.assertEqual((admitted.qualification, admitted.entry_commit), ("QUALIFIED", head))
        self.assertEqual(written(self.home.root / "ledgers"), before)
        self.finished()

    def starts_afresh(self, signature: str) -> None:
        """No ref is there: a folder at the name is moved aside, whole, and the genesis made anew."""

        before = tree(self.ledger)
        self.assertEqual(self.admit(signature).qualification, "QUALIFIED")
        aside = [p for p in self.ledger.parent.iterdir() if p != self.ledger]
        self.assertEqual([tree(p) for p in aside], [] if before is None else [before])
        for path in aside:
            self.assertRegex(path.name, r"\Ademo\.git\.unfinished-[0-9a-f]{16}\Z")
        self.finished()

    def start(self) -> str | None:
        """What a start says, or None where it goes on."""

        try:
            return halted(Admission(self.home, "demo", self.trees))
        except AssertionError:
            return None

    # -- states that a ledger can be in later

    def before_ref(self, signature: str) -> None:
        """Killed with its entry commit written and no ref."""

        with mock.patch.object(append, "move_ref", side_effect=Killed), self.assertRaises(Killed):
            self.admit(signature)
        self.assertEqual((len(self.entry_commits()), ledger_head(self.ledger, "demo")), (1, None))

    def forget(self, *names: str) -> None:
        for name in names or ("genesis.json", "high-water.json"):
            (self.home.root / "state" / "demo" / name).unlink()

    def grown(self) -> str:
        """An admitted ledger of four entries that has lost its pin and its mark; its genesis's commit."""

        self.fresh()
        self.signature = self.ready()
        first = self.admit(self.signature).entry_commit
        for _ in range(3):
            self.ordinary()
        self.forget()
        return first

    def rewound(self, to: str | None) -> None:
        """The ref put back to ``to``, or deleted."""

        git(self.ledger, "update-ref", *([ledger_ref("demo"), to] if to else ["-d", ledger_ref("demo")]))

    def only(self, first: str) -> None:
        """No object is left but those that ``first`` reaches."""

        keep = set(git(self.ledger, "rev-list", "--objects", "--no-object-names", first).split())
        for path in (self.ledger / "objects").glob("??/*"):
            if path.parent.name + path.name not in keep:
                path.unlink()

    def emptied(self) -> None:
        for path in self.folder_.iterdir():
            path.unlink()


# -- a command that was killed ---------------------------------------------------------------------------------------------


class Repeated(Genesis):
    def after_every_cut(self, between: bool) -> None:
        seen = set()
        for number, signature in self.cuts():
            with self.subTest(cut=number):
                made, head, held = self.ledger.exists(), ledger_head(self.ledger, "demo") if self.ledger.exists() else None, \
                    any(self.folder_.glob("0*.json"))
                seen.add((made, head is not None, held, len(self.kept())))
                if between:
                    before = tree(self.home.root)
                    said = self.start()
                    if held:
                        self.assertEqual((said, self.kept()), (None, ["genesis.json", "high-water.json"]))
                    else:
                        self.assertEqual(tree(self.home.root), before, "a start completes no genesis")
                        self.assertEqual(UNWRITTEN in (said or ""), head is not None, said)
                if self.kept():
                    kept = "already keeps a high-water mark" if "high-water.json" in self.kept() else "already pins a genesis"
                    before = tree(self.home.root)
                    with self.assertRaises(GenesisRefused) as why:
                        self.admit(signature)
                    self.assertIn(kept, why.exception.problems[0])
                    self.assertTrue(why.exception.problems[0].endswith(ASK))
                    self.assertEqual(tree(self.home.root), before)
                    self.finished()
                elif head:
                    self.finishes(signature)
                else:
                    self.starts_afresh(signature)
        self.assertEqual(seen, {(False, False, False, 0), (True, False, False, 0), (True, True, False, 0),
                                (True, True, True, 0), (True, True, True, 1)})

    def test_at_once(self) -> None:
        self.after_every_cut(False)

    def test_after_a_start(self) -> None:
        self.after_every_cut(True)

    def test_a_ref_that_moved_and_was_reported_as_not_moved(self) -> None:
        signature = self.ready()
        with moved_and_failed():
            self.admit(signature)
        self.finished()
        self.fresh()  # and the read that asks whether it moved fails too
        signature = self.ready()
        with moved_and_failed(), mock.patch.object(append, "ledger_head", return_value=None), \
                self.assertRaises(GenesisRefused) as why:
            self.admit(signature)
        self.assertRegex(why.exception.problems[0], NOT_COMPLETED)
        self.assertIn("was not completed: git ended with status -9 and no message; ledger demo has no ref, or it "
                      "cannot be read.", why.exception.problems[0])
        self.finishes(signature)

    def test_the_checkpoint_is_there_and_its_write_ended_in_an_error(self) -> None:
        self.fresh()
        signature, real = self.ready(), genesis.write_checkpoint

        def write(witness, checkpoint):
            real(witness, checkpoint)
            raise OSError(errno.EIO, "Input/output error")

        with mock.patch.object(genesis, "write_checkpoint", write), self.assertRaises(GenesisRefused) as why:
            self.admit(signature)
        self.assertRegex(why.exception.problems[0], NOT_COMPLETED)
        self.assertEqual(len(FileWitness(self.witness).read("demo")), 1)
        self.finishes(signature)

    def test_the_witness_is_listed_once_before_the_write(self) -> None:
        """No second answer is asked for, which a medium that goes could give as silence."""

        self.fresh()
        self.cut(signature := self.ready())
        asked, real = [], FileWitness.names

        def names(witness, ledger_id):
            asked.append(ledger_id)
            return real(witness, ledger_id)

        def write(*_):
            self.assertEqual(asked, ["demo"])
            raise Killed

        with mock.patch.object(FileWitness, "names", names), mock.patch.object(genesis, "write_checkpoint", write), \
                self.assertRaises(Killed):
            self.admit(signature)

    def test_a_product_whose_history_has_an_entry_s_message(self) -> None:
        (self.product / "note").write_text("one\n")
        git(self.product, "add", "note")
        baseline = commit(self.product, "ssds ledger demo #1")
        for ref in (True, False):
            with self.subTest(ref=ref):
                self.fresh()
                signature = self.ready(baseline_commit=baseline)
                if ref:
                    self.cut(signature)
                    self.finishes(signature)
                else:
                    with mock.patch.object(append, "move_ref", side_effect=Killed), self.assertRaises(Killed):
                        self.admit(signature)
                    self.starts_afresh(signature)

    def test_the_key_is_gone_before_the_genesis_is_finished(self) -> None:
        """There is no ledger to read yet, and a new preparation is refused."""

        path = self.home.admission_key("demo")
        for ref in (True, False):
            with self.subTest(ref=ref):
                self.fresh()
                signature = self.ready()
                self.cut(signature) if ref else self.before_ref(signature)
                raw = path.read_bytes()
                path.unlink()
                before = tree(self.home.root)
                with self.assertRaises(GenesisRefused) as why:
                    self.admit(signature)
                self.assertIn("Put the original file back from your backup. No other key is accepted. Without it this "
                              "genesis cannot be finished; if it is lost, use another ledger id.", why.exception.problems[0])
                self.assertEqual(tree(self.home.root), before)
                path.write_bytes(raw)
                path.chmod(0o600)
                self.finishes(signature) if ref else self.starts_afresh(signature)

    def test_the_first_checkpoint_could_not_be_written(self) -> None:
        """The medium went, or the folder lost its write permission, after the look. No command makes the folder."""

        for how in ("the medium went", "read-only"):
            if how == "read-only" and os.geteuid() == 0:
                continue
            with self.subTest(how=how):
                self.fresh()
                signature, real = self.ready(), genesis.write_checkpoint

                def write(witness, checkpoint, how=how):
                    if how == "read-only":
                        self.folder_.chmod(0o500)
                    else:
                        away(self.witness)
                    real(witness, checkpoint)

                with mock.patch.object(genesis, "write_checkpoint", write), self.assertRaises(GenesisRefused) as why:
                    self.admit(signature)
                self.assertRegex(why.exception.problems[0], NOT_COMPLETED)
                if how == "read-only":
                    self.refused(signature, f"The witness's folder {self.folder_} cannot be written. Give yourself that "
                                            "right (chmod 700) and repeat the command.")
                    self.folder_.chmod(0o700)
                else:
                    self.refused(signature, self.gone())
                    self.assertNotIn(UNWRITTEN, self.start())
                    self.assertEqual(tree(self.witness), {})
                    back(self.witness)
                self.finishes(signature)

    def test_the_first_checkpoint(self) -> None:
        """Whole; one byte of it changed; not there, beside a temporary file. The ref is there."""

        self.cut(signature := self.ready())
        chain = read_chain(self.ledger, "demo")
        checkpoint = Admission(self.home, "demo", self.trees)._checkpoint(chain, chain.entries[0])
        write_checkpoint(FileWitness(self.witness), checkpoint)
        path = self.folder_ / checkpoint.name
        data = path.read_bytes()
        for at in (0, len(data) // 2, len(data) - 1):
            path.write_bytes(data[:at] + bytes([data[at] ^ 1]) + data[at + 1:])
            self.refused(signature, OTHER.format(self.folder_, checkpoint.name))
        path.write_bytes(data)
        (self.folder_ / "RETIREMENT").touch()
        self.refused(signature, OTHER.format(self.folder_, "RETIREMENT"))
        (self.folder_ / "RETIREMENT").unlink()
        path.rename(self.folder_ / f".{checkpoint.name}.0a.tmp")
        self.finishes(signature)
        self.assertEqual(path.read_bytes(), data)
        self.forget()
        before = written(self.witness)
        self.finishes(signature)
        self.assertEqual(written(self.witness), before, "it holds the checkpoint: only pin and mark are written")

    def test_a_leftover_lock(self) -> None:
        for name in ("HEAD.lock", "config.lock", "packed-refs.lock", f"{ledger_ref('demo')}.lock"):
            for ref in (True, False):
                with self.subTest(lock=name, ref=ref):
                    self.fresh()
                    signature = self.ready()
                    self.cut(signature) if ref else self.before_ref(signature)
                    (self.ledger / name).parent.mkdir(parents=True, exist_ok=True)
                    (self.ledger / name).touch()
                    self.finishes(signature) if ref else self.starts_afresh(signature)


# -- whose genesis it is ---------------------------------------------------------------------------------------------------


class Whose(Genesis):
    def proposed(self, proposal: dict) -> str:
        """The genesis folder as the preparation of ``proposal`` leaves it; its signature."""

        message, source = genesis_approval_message(proposal), self.folder / "source.json"
        (self.folder / "proposal.json").write_bytes(canonical_json(proposal))
        (self.folder / "approval-message.txt").write_bytes(message)
        source.write_bytes(canonical_json({**genesis.json.loads(source.read_bytes()), "proposal": genesis._digest(
            canonical_json(proposal))}))
        return sshsig(self.private, message)

    def another_proposal(self) -> str:
        """Another preparation, by hand: none can be made beside a repository (H7R1)."""

        proposal = genesis.json.loads((self.folder / "proposal.json").read_bytes())
        proposal["recorded_at"] = "2026-10-20T00:00:00Z"
        return self.proposed(proposal)

    def test_two_registered_humans(self) -> None:
        """One proposal, the first one's admission killed before the pin; each trial from its own copy, at one path."""

        private, public = human_key(self.root, "second")
        copy, seen = self.root / "copy", set()
        for number, signature in self.cuts(human_keys=(self.public, public)):
            with self.subTest(cut=number):
                if self.kept():
                    continue
                shutil.rmtree(copy, ignore_errors=True)
                shutil.copytree(self.home.root, copy)
                entries, ref = self.entry_commits(), self.ledger.exists() and ledger_head(self.ledger, "demo") is not None
                self.finishes(signature) if ref else self.starts_afresh(signature)
                self.fresh()
                shutil.copytree(copy, self.home.root)
                second = sshsig(private, (self.folder / "approval-message.txt").read_bytes())
                if entries:
                    self.refused(second, self.exists())
                else:
                    self.starts_afresh(second)
                seen.add((bool(entries), ref))
        self.assertEqual(seen, {(False, False), (True, False), (True, True)})

    def test_another_signed_proposal(self) -> None:
        for ref in (False, True):
            with self.subTest(ref=ref):
                self.fresh()
                signature = self.ready()
                self.cut(signature) if ref else self.before_ref(signature)
                self.refused(self.another_proposal(), self.exists())

    def test_an_entry_of_another_host(self) -> None:
        """The same record, signed by a key that it does not name; with the ref and without."""

        for ref in (True, False):
            with self.subTest(ref=ref):
                self.fresh()
                signature, real = self.ready(), genesis.append_entry

                def theirs(repo, entry, key, *args, **kw):
                    other = HostKey.generate()
                    return real(repo, {**entry, "host_key_id": other.key_id}, other, *args, **kw)

                with mock.patch.object(genesis, "append_entry", theirs):
                    self.cut_unread(signature) if ref else self.before_ref(signature)
                before = tree(self.home.root)
                with self.assertRaises(GenesisRefused) as why:
                    self.admit(signature)
                self.assertTrue(why.exception.problems[0].startswith(self.exists()))
                self.assertEqual(tree(self.home.root), before)

    def cut_unread(self, signature: str) -> None:
        with mock.patch.object(genesis, "write_checkpoint", side_effect=Killed), self.assertRaises(Killed):
            self.admit(signature)

    def test_an_entry_of_another_named_host(self) -> None:
        """Both keys stand in the genesis, so the entry is authentic and its record is the same."""

        self.ready()
        proposal, other = genesis.json.loads((self.folder / "proposal.json").read_bytes()), HostKey.generate()
        proposal["fields"]["trust_roots"]["admission_keys"].append({"id": other.key_id, "public_key": other.public_hex})
        signature = self.proposed(proposal)
        mine, raw = self.path, self.path.read_bytes()
        mine.write_bytes(other.private_bytes())
        self.cut(signature)
        mine.write_bytes(raw)
        self.refused(signature, self.exists())
        mine.write_bytes(other.private_bytes())
        self.finishes(signature)


class Two(h3f.Two):
    ledger, admit, finished, finishes, kept = (vars(Genesis)[n] for n in ("ledger", "admit", "finished", "finishes",
                                                                          "kept"))

    def test_a_copied_home_finishes_nothing(self) -> None:
        """Copied after the ref and before the checkpoint; it repeats the command before the original does, and after."""

        for first in ("the copy", "the original"):
            with self.subTest(first=first):
                self.fresh()
                self.cut(signature := self.ready())
                there = self.root / "copy"
                shutil.rmtree(there, ignore_errors=True)
                shutil.copytree(self.home.root, there)
                if first == "the original":
                    self.finishes(signature)
                before = tree(self.witness)
                self.not_here(AdmissionHome(there), self.home.root, signature)
                self.assertEqual(tree(self.witness), before)
                if first == "the copy":
                    self.finishes(signature)

    def test_two_commands_at_once(self) -> None:
        """B asks for the lock while A, which holds both, is before its first Git write. B waits, then is refused."""

        for begun in (False, True):
            with self.subTest(begun=begun):
                self.fresh()
                signature = self.ready()
                if begun:
                    self.cut(signature)
                with self.held("A", genesis, "write_checkpoint" if begun else "create_ledger_repository") as (inside, go), \
                        self.held("B", AdmissionHome, "writer") as (asks, on):
                    a = self.start("A", self.admitting(signature))
                    self.assertTrue(inside.wait(60))
                    b = self.start("B", self.admitting(signature))
                    self.assertTrue(asks.wait(60))
                    on.set()
                    b["thread"].join(0.3)
                    self.assertTrue(b["thread"].is_alive(), "B waits")
                    go.set()
                    self.assertEqual(self.ended(a).qualification, "QUALIFIED")
                    self.assertTrue(self.refusal(b).endswith(ASK))
                self.finished()

    def test_the_marks_lock_is_held_until_the_checkpoint_is_written(self) -> None:
        for begun in (False, True):
            with self.subTest(begun=begun):
                self.fresh()
                signature = self.ready()
                if begun:
                    self.cut(signature)
                with self.held("A", genesis, "write_checkpoint") as (inside, go):
                    a = self.start("A", self.admitting(signature))
                    self.assertTrue(inside.wait(60))
                    with mock.patch.object(qualification, "LOCK_WAIT", 0.1), self.assertRaises(HomeRefused), \
                            qualification.exclusive(self.home.high_water("demo").lock):
                        pass
                    go.set()
                    self.assertEqual(self.ended(a).qualification, "QUALIFIED")


for _name in [n for n in dir(h3f.Two) if n.startswith("test_")]:
    setattr(Two, _name, None)  # H3f's own tests run in its module


# -- the product repository, and room --------------------------------------------------------------------------------------


class Import(Genesis):
    def test_the_product_repository_is_away(self) -> None:
        for ref in (True, False):
            with self.subTest(ref=ref):
                self.fresh()
                signature = self.ready()
                self.cut(signature) if ref else self.before_ref(signature)
                there = self.product.rename(self.root / "elsewhere")
                before = tree(self.home.root)
                try:
                    if ref:
                        self.finishes(signature)
                    else:
                        with self.assertRaises(GenesisRefused) as why:
                            self.admit(signature)
                        self.assertRegex(why.exception.problems[0], NOT_COMPLETED)
                        self.assertEqual(tree(self.home.root), before)
                finally:
                    there.rename(self.product)
                if not ref:
                    self.starts_afresh(signature)

    def test_room_for_the_entry_and_not_for_the_import(self) -> None:
        """The product brings a megabyte that does not compress; the home may grow by half of one."""

        (self.product / "large").write_bytes(os.urandom(1 << 20))
        baseline = commit(self.product, "a large file")
        for ref in (True, False):
            with self.subTest(ref=ref):
                self.fresh()
                signature = self.ready(baseline_commit=baseline)
                self.cut(signature) if ref else self.before_ref(signature)
                before = tree(self.home.root)
                cap = str(resources.home_size(self.home.root) + (1 << 19))
                with mock.patch.dict(os.environ, {"SSDS_DISK_CAP": cap, "SSDS_DISK_FLOOR": "1"}):
                    self.limits()
                    if ref:
                        self.finishes(signature)
                    else:
                        with self.assertRaisesRegex(resources.ResourceExhausted, "the import of the genesis needs"):
                            self.admit(signature)
                        self.assertEqual(tree(self.home.root), before)
                self.limits()
                if not ref:
                    self.starts_afresh(signature)

    def test_the_free_space_must_hold_both_estimates(self) -> None:
        """Each estimate alone fits above the floor, and both do not."""

        self.fresh()
        signature, asked = self.ready(), []
        real = resources.DiskGate.check

        def check(gate, estimate, what):
            asked.append((what, estimate))
            return real(gate, estimate, what)

        with mock.patch.object(resources.DiskGate, "check", check):
            self.before_ref(signature)
        (_, own), (_, both) = asked
        self.assertGreater(both, own)
        before = tree(self.home.root)
        floor = 1 << 20
        with mock.patch.dict(os.environ, {"SSDS_DISK_FLOOR": str(floor)}), \
                mock.patch("ssds.ledger.resources.free_space", return_value=floor + both - 1):
            self.limits()
            with self.assertRaisesRegex(resources.ResourceExhausted, "the import of the genesis needs"):
                self.admit(signature)
            self.assertEqual(tree(self.home.root), before)
        self.limits()
        self.starts_afresh(signature)

    def limits(self) -> None:
        """As a new command finds them."""

        resources.reset()


# -- a ledger that has lost something -------------------------------------------------------------------------------------


class Lost(Genesis):
    def test_the_medium_is_away(self) -> None:
        """The same local bytes, and a medium that holds nothing, this one entry or four: one answer while it is away."""

        first = self.grown()
        four = self.root / "witness of four"
        shutil.copytree(self.folder_, four)
        self.rewound(first)
        self.only(first)
        one = f"{0:012d}-*.json"
        local = self.root / "ledger of one"
        shutil.copytree(self.ledger, local)
        for ref in ("there", "deleted", "no repository"):
            for held in (0, 1, 4):
                with self.subTest(ref=ref, held=held):
                    for path in self.ledger.parent.iterdir():
                        shutil.rmtree(path)
                    if ref != "no repository":
                        shutil.copytree(local, self.ledger)
                    if ref == "deleted":
                        self.rewound(None)
                    self.emptied()
                    for path in sorted(four.glob(one if held == 1 else "*"))[: held]:
                        shutil.copy(path, self.folder_)
                    if self.kept():
                        self.forget()
                    away(self.witness)
                    self.refused(self.signature, self.gone())
                    self.assertFalse(self.prepared().valid)
                    self.assertEqual(tree(self.witness), {})
                    back(self.witness)
                    if ref == "there" and held < 2:
                        self.finishes(self.signature)
                    elif held == 0:
                        self.starts_afresh(self.signature)
                    else:
                        before = tree(self.home.root)
                        with self.assertRaises(GenesisRefused) as why:
                            self.admit(self.signature)
                        self.assertIn(f"The witness's folder {self.folder_} ", why.exception.problems[0])
                        self.assertEqual(tree(self.home.root), before)

    def test_the_witness_is_intact(self) -> None:
        """A ledger of four entries without pin and mark: its replica gone, without its ref, or back at genesis."""

        for how in ("gone", "without its ref", "at genesis", "at genesis, no later object"):
            with self.subTest(replica=how):
                first = self.grown()
                names = sorted(p.name for p in self.folder_.iterdir())
                if how == "gone":
                    shutil.rmtree(self.ledger)
                else:
                    self.rewound(None if how == "without its ref" else first)
                if "no later" in how:
                    self.only(first)
                self.refused(self.signature, {
                    "gone": f"The witness's folder {self.folder_} is not empty, it holds {names[0]!r}. Use another ledger id.",
                    "at genesis, no later object": OTHER.format(self.folder_, names[1])}.get(how, self.exists()))

    def test_a_home_put_back_to_genesis(self) -> None:
        """With its mark, with its pin, with neither; the witness emptied, or its folder gone. Each start halts."""

        for kept in ("high-water.json", "genesis.json", None):
            for witness in ("emptied", "gone"):
                with self.subTest(kept=kept, witness=witness):
                    self.fresh()
                    signature = self.ready()
                    self.admit(signature)
                    self.forget(*({"high-water.json", "genesis.json"} - {kept}))
                    self.emptied()
                    if witness == "gone":
                        self.folder_.rmdir()
                    before = tree(self.home.root)
                    said = self.start()
                    self.assertIsNotNone(said)
                    # with a mark or a pin the genesis command refuses, so it is not named (H3b)
                    self.assertEqual(UNWRITTEN in said, witness == "emptied" and kept is None)
                    self.assertEqual("`recover`" in said, witness == "gone" or kept is not None)
                    self.assertEqual(tree(self.home.root), before)
                    if kept is not None:
                        self.refused(signature, ("this host already keeps a high-water mark for demo" if "high" in kept else
                                                 "this host already pins a genesis for demo")
                                     + ": that ledger existed here" + ASK)
                    elif witness == "gone":
                        self.refused(signature, self.gone())
                    else:
                        self.finishes(signature)

    def test_every_checkpoint_is_lost_and_later_objects_are_left(self) -> None:
        for ref in ("at genesis", "deleted"):
            for witness in ("emptied", "gone"):
                with self.subTest(ref=ref, witness=witness):
                    first = self.grown()
                    self.rewound(first if ref == "at genesis" else None)
                    self.emptied()
                    if witness == "gone":
                        self.folder_.rmdir()
                    self.refused(self.signature, self.exists())
                    said = self.start()
                    self.assertIsNotNone(said)
                    self.assertEqual(UNWRITTEN in said, (ref, witness) == ("at genesis", "emptied"))
                    if ref == "at genesis" and witness == "gone":
                        self.assertIn("a person names a new set with `recover`", said)
                        self.assertNotIn("genesis command", said)
                    if witness == "emptied":  # the limit: without those objects nothing shows that it went on
                        self.only(first)
                        self.assertIsNotNone(self.start())
                        self.finishes(self.signature) if ref == "at genesis" else self.starts_afresh(self.signature)

    def test_a_pack_that_git_leaves_out(self) -> None:
        """Four entries in a pack without a usable index: Git lists none of them and reports no failure."""

        for ref in ("deleted", "a loose genesis"):
            for how in ("no index", "a torn index", "an index of another pack", "not readable"):
                if how == "not readable" and os.geteuid() == 0:
                    continue
                with self.subTest(ref=ref, how=how):
                    first = self.grown()
                    self.emptied()
                    loose = self.root / "loose"
                    shutil.rmtree(loose, ignore_errors=True)
                    shutil.copytree(self.ledger / "objects", loose)
                    git(self.ledger, "repack", "-adq")
                    index, = (self.ledger / "objects" / "pack").glob("*.idx")
                    self.rewound(None if ref == "deleted" else first)
                    if ref != "deleted":  # the genesis alone stands loose beside the pack
                        shutil.copytree(loose, self.ledger / "objects", dirs_exist_ok=True)
                        self.only(first)
                    index.chmod(0o600)
                    if how == "no index":
                        index.unlink()
                    elif how == "a torn index":
                        index.write_bytes(index.read_bytes()[:-30])
                    elif how == "an index of another pack":
                        data = bytearray(index.read_bytes())
                        data[-41] ^= 1
                        index.write_bytes(data)
                    else:
                        index.chmod(0)
                    before = listing(self.home.root)
                    with self.assertRaises(GenesisRefused) as why:
                        self.admit(self.signature)
                    self.assertTrue(why.exception.problems[0].startswith(self.exists()), why.exception.problems)
                    self.assertEqual(listing(self.home.root), before)

    def test_a_halt_over_a_later_entry_names_no_genesis_command(self) -> None:
        self.grown()
        self.emptied()
        self.assertIsNotNone(said := self.start())
        self.assertNotIn("genesis command", said)

    def test_a_ref_that_leads_nowhere(self) -> None:
        for how in ("torn", "empty", "a lost object", "another ref"):
            with self.subTest(ref=how):
                self.fresh()
                self.cut(signature := self.ready())
                path = self.ledger / ledger_ref("demo")
                if how == "a lost object":
                    head = path.read_text().strip()
                    (self.ledger / "objects" / head[:2] / head[2:]).unlink()
                elif how == "another ref":
                    path.rename(path.with_name("other"))
                else:
                    path.write_text(path.read_text()[:20] if how == "torn" else "")
                self.assertIsNone(ledger_head(self.ledger, "demo"), "Git says that there is none")
                self.refused(signature, self.exists())

    def test_a_packed_ref(self) -> None:
        for name in ("this genesis alone", "with three entries", "with a pin"):
            with self.subTest(ledger=name):
                if name == "with three entries":
                    self.grown()
                    self.emptied()
                    signature = self.signature
                else:
                    self.fresh()
                    self.cut(signature := self.ready())
                    if name == "with a pin":
                        self.finishes(signature)
                        self.forget("high-water.json")
                git(self.ledger, "pack-refs", "--all")
                self.assertFalse((self.ledger / ledger_ref("demo")).exists())
                if name == "this genesis alone":
                    self.finishes(signature)
                else:
                    self.refused(signature, self.exists() if "three" in name else
                                 "this host already pins a genesis for demo: that ledger existed here" + ASK)

    def test_a_repository_that_cannot_be_read(self) -> None:
        """No ref and no ``HEAD``, but objects; an object that is not one."""

        for how in ("no HEAD", "a damaged object"):
            with self.subTest(how=how):
                self.fresh()
                self.before_ref(signature := self.ready())
                if how == "no HEAD":
                    (self.ledger / "HEAD").unlink()
                else:
                    oid = self.entry_commits()[0]
                    path = self.ledger / "objects" / oid[:2] / oid[2:]
                    path.chmod(0o600)
                    path.write_bytes(b"nothing")
                before = tree(self.home.root)
                with self.assertRaises(GenesisRefused) as why:
                    self.admit(signature)
                self.assertTrue(why.exception.problems[0].startswith(f"{self.exists()}; what it holds cannot be read: "))
                self.assertEqual(tree(self.home.root), before)


# -- a ref that moved while Git reported a failure: every other kind of entry --------------------------------------------------


@contextlib.contextmanager
def moved_and_failed():
    """The first ``update-ref`` moves the ref, and its process is then killed."""

    real, done = append._git, []

    def run(repo, args, *more, **kw):
        result = real(repo, args, *more, **kw)
        if args[0] == "update-ref" and not done:
            done.append(args)
            return subprocess.CompletedProcess(result.args, -9, b"", b"")
        return result

    with mock.patch.object(append, "_git", run):
        yield
    if not done:
        raise AssertionError("no ref was moved")


class LateDeath(Fixture):
    def test_a_lifecycle_record_and_a_resolution(self) -> None:
        """Each command succeeds, for the ref names its entry, and the next start changes nothing."""

        led = self.ledger()
        led.ordinary()
        with moved_and_failed():
            self.assertEqual(led.ordinary(), 2)
        led.admission().held_head()
        self.assertEqual((led.read().state, led.read().head, len(led.chain().entries)), ("QUALIFIED", 2, 3))
        led = self.ledger("TEAM")
        _, _, source = self.forked(led, ["a0"])
        prepared = self.prepared(led, RESOLUTION, source)
        with moved_and_failed():
            self.admitted(led, prepared)
        led.admission().held_head()
        held = led.read()
        self.assertEqual((held.state, held.head, self.kinds(led).count(RESOLUTION)), ("QUALIFIED", 2, 1))


class LateRequest(l7c.Publishing):
    def test_an_ordinary_request_gives_its_recorded_decision(self) -> None:
        request, entries = self.human_request(), len(self.entries())
        with moved_and_failed():
            first = self.composed().admit(request)
        self.assertEqual((first.decision, len(self.entries())), ("ACCEPT", entries + 1))
        self.assertEqual((self.composed().admit(request).decision, len(self.entries())), ("ACCEPT", entries + 1))


for _name in [n for n in dir(l7c.Publishing) if n.startswith("test_")]:
    setattr(LateRequest, _name, None)


# -- the pilot's script ------------------------------------------------------------------------------------------------------


class PilotScript(pilot.Pilot):
    def test_an_interrupted_genesis_goes_on(self) -> None:
        """Killed between the ref and the checkpoint, or before the ref. ``prepare``, by the script and by the direct call,
        changes no byte of the genesis folder; ``admit`` with the first signature finishes."""

        for ref in (True, False):
            with self.subTest(ref=ref):
                self.pilot_home = self.root / f"home-{ref}"
                self.pilot_home.mkdir()
                self.assertEqual(self.prepare(summary=self.root / f"summary-{ref}"), 0, self.err)
                signature, folder = self.sign(), self.pilot_home / "genesis" / pilot.LEDGER
                where = (genesis, "write_checkpoint") if ref else (append, "move_ref")
                with mock.patch.object(*where, side_effect=Killed), self.assertRaises(Killed):
                    self.admit(signature=signature)
                before = tree(folder)
                self.assertEqual(self.prepare(summary=self.root / f"second-{ref}"), 2)
                self.assertIn("already has a ledger", self.err)
                spec = genesis.GenesisSpec(project="demo-pilot", ledger_id=pilot.LEDGER, product_repository=self.pilot,
                                           baseline_commit="0" * 40, human_keys=(self.pilot_public,),
                                           protocol=pilot.ACCEPTED, modes=pilot.UNGOVERNED)
                self.assertFalse(genesis.prepare_genesis(spec, AdmissionHome(self.pilot_home), {}.__getitem__).valid)
                self.assertEqual(tree(folder), before)
                self.assertEqual(self.admit(signature=signature), 0, self.err + self.out)
                aside = [p for p in (self.pilot_home / "ledgers").iterdir() if p.name != f"{pilot.LEDGER}.git"]
                self.assertEqual(len(aside), 0 if ref else 1)
                self.assertEqual(self.derive_(), 0, self.err + self.out)
                self.assertEqual(self.admit(signature=signature), 1)
                self.assertIn(f"ask `ssds status --ledger {pilot.LEDGER}`", self.out)

    def test_only_a_folder_moved_aside_passes(self) -> None:
        self.assertEqual(self.prepare(), 0, self.err)
        self.assertEqual(self.admit(), 0, self.err + self.out)
        name = f"{pilot.LEDGER}.git.unfinished-"
        for place, leftover, code in (("ledgers", f"{name}{'0a' * 8}", 0), ("ledgers", f"{name}{'0a' * 7}", 2),
                                      ("ledgers", f"{name}{'0g' * 8}", 2), ("ledgers", f"other.git.unfinished-{'0a' * 8}", 2),
                                      ("witness", f"{pilot.LEDGER}.unfinished-{'0a' * 8}", 2)):
            with self.subTest(place=place, name=leftover):
                (self.pilot_home / place / leftover).mkdir()
                self.assertEqual(self.derive_(), code, self.err + self.out)
                (self.pilot_home / place / leftover).rmdir()


if __name__ == "__main__":
    unittest.main()
