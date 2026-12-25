"""Phase H part H3f (plan §3, reading H3R8; finding F-H3-1): a ``FILE`` witness whose ledger folder is missing is never
taken for one that holds nothing, and only the first preparation of a genesis makes that folder. Every claim is tested at
the real owner, on fixture ledgers; the outcomes and the sentences expected are the reading's. A medium is a folder that
is moved away: "an empty mount point" is an empty folder in its place."""

from __future__ import annotations

import contextlib
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission import engine, genesis
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid
from ssds.admission.genesis import AdmissionHome, GenesisRefused, admit_genesis, prepare_genesis
from ssds.ledger.append import HostKey, append_entry, write_checkpoint, write_retirement
from ssds.ledger.qualification import FileWitness, RetirementStatement
from ssds.ledger.read import human_key_id, read_chain

from ._fixtures import record, sshsig
from . import test_phase_g_step11c as pilot, test_phase_h_h7a as h7a, test_shadow_genesis_script as shadow
from .test_phase_h_h1b import Killed, Ledger
from .test_phase_h_h1c import LOSS, Fixture

CHANGE = "WITNESS_SET_REDESIGNATION"
UNMOUNTED = "its medium may not be mounted: mount it and start again. Do not make this folder"
NEW_SET = "If the witness is lost, a person names a new set with `recover`"
NO_FOLDER = ("The new witness '{0}' at `{1}` has no folder for this ledger, so it does not answer. Do not make one there: "
             "this place may have kept this ledger. Choose a new place. Mount the medium, and see that `findmnt -T <a "
             "folder on it>` names it. There run `mkdir \"NEW\" && mkdir \"NEW/{2}\"`, where NEW is a folder that does not "
             "exist yet. If the first `mkdir` fails, choose another name. Then name NEW as the witness's location.")
GONE = ("The witness's folder {0}/{1} is missing. Its medium may be away, the folder may have been lost, or a preparation "
        "may have stopped before creating it. If a medium belongs at `{0}`, mount it and repeat the command. Do not make "
        "the folder. If it is still missing then, use another ledger id.")
SIGNER = ("The witness is the folder `{0}/{1}`. Sign only if this ledger id was never used before, and if a medium that "
          "belongs at `{0}` is mounted now. If you cannot tell, do not sign: use another ledger id.")
ELSEWHERE = ("This genesis was prepared in another place: its witness is at {0}/witness, and this home's is at {1}/witness. "
             "Admit it in the home that prepared it, or prepare a genesis with another ledger id here. If both are the same "
             "folder, set `SSDS_HOME` to {0}.")


def tree(root: Path) -> dict[str, bytes | str | None] | None:
    """Everything under ``root``, folders too, but no lock's own file; None where ``root`` is not there."""

    if not root.is_dir():
        return None
    return {str(p.relative_to(root)): os.readlink(p) if p.is_symlink() else p.read_bytes() if p.is_file() else None
            for p in sorted(root.rglob("*")) if not p.name.endswith(".lock")}


def away(root: Path, how: str = "empty") -> Path:
    """The medium at ``root`` is not mounted; ``how`` says whether an empty mount point is left. Where it is now."""

    medium = root.with_name(f"{root.name}-medium")
    root.rename(medium)
    if how == "empty":
        root.mkdir(mode=0o700)
    return medium


def back(root: Path) -> None:
    if root.is_dir():
        root.rmdir()  # still empty: nothing was written there
    root.with_name(f"{root.name}-medium").rename(root)


def halted(admission: Admission) -> str:
    try:
        admission.held_head()
    except AdmissionHalted as why:
        return str(why)
    raise AssertionError("the start did not halt")


# -- a ledger whose witness's medium is away ---------------------------------------------------------------------------


class Mounts(Fixture):
    def folder(self, led: Ledger, w: str = "a0") -> Path:
        return led.at(w).directory(led.name)

    def unmounted(self, led: Ledger, w: str = "a0") -> str:
        return f"The witness {w!r} has no folder {self.folder(led, w)}: {UNMOUNTED}"


class Away(Mounts):
    def test_a_copy_put_back_over_a_longer_ledger(self) -> None:
        """Its last entry an ordinary one or a loss, its mark old or lost, the root gone or an empty mount point."""

        for last in ("ordinary", "loss"):
            for how in ("gone", "empty"):
                for mark in ("old", "lost"):
                    with self.subTest(last=last, how=how, mark=mark):
                        led = self.ledger()
                        led.ordinary()
                        if last == "loss":
                            led.stray()
                            led.admit(led.loss())
                        led.read()
                        home, copy = led.home.root, self.root / f"{led.name}-copy"
                        shutil.copytree(home, copy)
                        old = len(led.chain().entries) - 1
                        led.ordinary(), led.ordinary(), led.read()
                        root = led.at("a0").root
                        away(root, how)
                        shutil.rmtree(home)
                        shutil.copytree(copy, home)
                        if mark == "lost":
                            led.forget_mark()
                        empty = tree(root)
                        said = halted(led.admission())
                        self.assertEqual(self.unmounted(led) in said, how == "empty")
                        self.assertNotIn(led.state(), ("QUALIFIED",))
                        with self.assertRaises(AdmissionHalted):
                            led.ordinary()
                        self.assertEqual((len(led.chain().entries) - 1, tree(root)), (old, empty))
                        back(root)
                        self.assertEqual(led.state(), "ROLLBACK")

    def test_an_admitted_head_is_not_denied_by_an_empty_mount_point(self) -> None:
        led = self.ledger()
        led.ordinary()
        led.ordinary()
        x = led.chain().entries[2]
        source = self.clone(led)
        led.rewind()
        led.forget_mark()
        root = led.at("a0").root
        away(root)
        prepared = self.prepared(led, CHANGE, witnesses=led.witnesses(led.cls, "b"))
        self.assertEqual([w["id"] for w in prepared.showing["silent"]], ["a0"])
        reading = led.admission().reading(led.chain(), (), (read_chain(source, led.name),))
        self.assertEqual(reading.status(x.position, x.digest), "POSSIBLY_ADMITTED")
        self.assertEqual(tree(root), {})

    def test_a_loss_over_a_witness_that_is_gone_needs_a_new_set(self) -> None:
        """The folder of the witness in force is gone, and the chain is shorter than the mark."""

        led = self.ledger()
        led.ordinary(), led.read()
        led.rewind()
        shutil.rmtree(self.folder(led))
        before = led.ref
        for kw in ({}, {"witnesses": led.model}, {"witnesses": led.witnesses(led.cls, "b")}):
            with self.subTest(named=list(kw)), self.assertRaises((AdmissionHalted, EntryInvalid)):
                self.admitted(led, self.prepared(led, LOSS, **kw))
        self.assertEqual((led.ref, tree(led.at("a0").root)), (before, {}))
        position = self.recover(led, LOSS, witnesses=led.witnesses(led.cls, "b"), lost=[led.chain().entries[0].digest])
        self.assertEqual((position, led.state(), tree(led.at("a0").root)), (1, "QUALIFIED", {}))
        self.works(led)

    def test_a_root_emptied_between_the_look_and_the_write(self) -> None:
        led = self.ledger()
        real, root = engine.write_checkpoint, led.at("a0").root

        def write(witness, checkpoint):
            shutil.rmtree(witness.directory(led.name))
            real(witness, checkpoint)

        with mock.patch.object(engine, "write_checkpoint", write), self.assertRaises(AdmissionHalted):
            led.ordinary()
        self.assertEqual(tree(root), {})
        self.assertFalse(engine._writable(led.at("a0"), led.name), "so none is appended for it either")
        checkpoint = led.admission()._checkpoint(led.chain(), led.chain().entries[-1])
        for call in (lambda: write_checkpoint(led.at("a0"), checkpoint),
                     lambda: write_retirement(led.at("a0"), self.signed(led))):
            with self.assertRaises(FileNotFoundError):
                call()
        self.assertEqual(tree(root), {})

    def test_what_a_start_says_of_the_witness_in_force(self) -> None:
        led = self.ledger()
        away(led.at("a0").root)
        said = halted(led.admission())
        self.assertTrue(said.endswith(f". {self.unmounted(led)}. {NEW_SET}"), said)
        back(led.at("a0").root)
        led.admission().held_head()

    def test_a_start_names_no_witness_that_is_stated_lost(self) -> None:
        """A loss that replaces a lost set, interrupted before its first checkpoint: only the new witness is waited for."""

        led = self.ledger()
        led.ordinary(), led.read()
        led.rewind()
        shutil.rmtree(self.folder(led))
        lost = self.prepared(led, LOSS, witnesses=led.witnesses(led.cls, "b"), lost=[led.chain().entries[0].digest])
        self.kill(lambda: self.admitted(led, lost), 0)
        away(led.at("b0").root)
        said = halted(led.admission())
        self.assertIn(self.unmounted(led, "b0"), said)
        self.assertNotIn("'a0'", said)
        back(led.at("b0").root)
        led.admission().held_head()
        self.assertEqual((led.read().state, led.read().head, tree(led.at("a0").root)), ("QUALIFIED", 1, {}))

    def test_a_folder_that_cannot_be_looked_at_is_not_a_missing_one(self) -> None:
        """No answer in each case; that the medium may not be mounted is said only of the missing folder."""

        for name in ("missing", "a file", "a link to nowhere", "not to be listed", "not to be looked up"):
            if name.startswith("not") and os.geteuid() == 0:
                continue
            with self.subTest(folder=name):
                led = self.ledger()
                new = led.witnesses(led.cls, "b")
                for w in ("a0", "b0"):
                    folder = self.folder(led, w)
                    if name == "not to be listed":
                        folder.chmod(0o300)
                        self.addCleanup(folder.chmod, 0o700)
                    elif name == "not to be looked up":
                        folder.parent.chmod(0o600)
                        self.addCleanup(folder.parent.chmod, 0o700)
                    else:
                        shutil.rmtree(folder)
                        if name == "a file":
                            folder.touch()
                        elif name == "a link to nowhere":
                            folder.symlink_to(self.root / "nowhere")
                    self.assertIsNone(led.at(w).names(led.name))
                    self.assertIsNone(led.at(w).read(led.name))
                if name == "not to be looked up":
                    with self.assertRaises(PermissionError):  # of the retirement it may hold, as before
                        led.admission().held_head()
                else:
                    self.assertEqual("may not be mounted" in halted(led.admission()), name == "missing")
                why = "; ".join(led.admission()._unfit(genesis.WitnessModel.from_json(new)))
                self.assertTrue(why)
                self.assertEqual("has no folder for this ledger" in why, name == "missing")


# -- a new set -----------------------------------------------------------------------------------------------------------


class NewSet(Mounts):
    def test_the_text_makes_a_place_that_answers(self) -> None:
        for name in ("new", "a new place"):
            with self.subTest(place=name):
                led = self.ledger()
                new = led.witnesses(led.cls, "b")
                refused = led.at("b0").root
                shutil.rmtree(self.folder(led, "b0"))
                with self.assertRaises(EntryInvalid) as why:
                    led.redesignation(new)
                said = str(why.exception)
                self.assertTrue(said.endswith(NO_FOLDER.format("b0", refused, led.name)), said)
                self.assertEqual(said.count(str(refused)), 1, "no command names the refused place")
                command = re.search(r"There run `(.+?)`, where NEW", said)[1]
                place = self.root / f"{led.name}-medium" / name
                place.parent.mkdir()
                subprocess.run(["sh", "-c", command.replace("NEW", str(place))], check=True, timeout=60)
                self.assertNotEqual(subprocess.run(["sh", "-c", command.replace("NEW", str(place))], timeout=60,
                                                   capture_output=True).returncode, 0, "never a place that is there")
                named = {**new, "witnesses": [{**new["witnesses"][0], "location": str(place)}]}
                self.assertEqual(led.admit(led.redesignation(named)), 1)
                self.assertEqual((led.holders(1), tree(refused)), (["a0"], {}))
                self.assertEqual([c.position for c in FileWitness(place).read(led.name)], [1])

    def test_one_whose_folder_went_after_the_preparation(self) -> None:
        led = self.ledger()
        change, before = led.redesignation(led.witnesses(led.cls, "b")), led.ref
        shutil.rmtree(self.folder(led, "b0"))
        with self.assertRaisesRegex((AdmissionHalted, EntryInvalid), "has no folder for this ledger"):
            led.admit(change)
        self.assertEqual((led.ref, tree(led.at("b0").root)), (before, {}))


# -- what an earlier SSDS can have left ------------------------------------------------------------------------------------


class Earlier(Mounts):
    """It made a witness's folder with the first checkpoint, so before that there is none."""

    def same(self, led: Ledger, w: str, hold) -> str:
        """The start's text where the folder was never made, and where a medium that holds the checkpoint is away."""

        root = led.at(w).root
        shutil.rmtree(self.folder(led, w))
        never = halted(led.admission())
        self.assertEqual(tree(root), {})
        self.folder(led, w).mkdir()
        hold()
        away(root)
        self.assertEqual(halted(led.admission()), never)
        self.assertEqual(tree(root), {})
        self.assertIn(self.unmounted(led, w), never)
        self.assertNotRegex(never.replace("Do not make this folder", ""), r"(?i)\bmake|mkdir|reported")
        return never

    def test_a_change_interrupted_before_the_new_sets_first_checkpoint(self) -> None:
        for medium in (True, False):
            with self.subTest(medium=medium):
                led = self.ledger()
                led.read()
                kept = self.grow(led)
                change = led.append(led.changing(led.witnesses(led.cls, "b")))
                led.hold(change, "a0")
                said = self.same(led, "b0", lambda: led.hold(change, "b0"))  # noqa: B023
                self.assertNotIn(NEW_SET, said)
                step = f"ssds admission recover {LOSS} --ledger {led.name} --head {kept.commit}"
                self.assertIn(f"{UNMOUNTED}. Otherwise step back from it: {step}", said)
                if medium:
                    back(led.at("b0").root)
                    led.admission().held_head()
                    self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 2))
                    continue
                with self.assertRaisesRegex((AdmissionHalted, EntryInvalid), r"lost for good, state that \(--lost sha256:"):
                    self.prepared(led, LOSS, head=kept.commit)
                self.recover(led, LOSS, head=kept.commit, lost=[change.digest])
                self.assertEqual(tree(led.at("b0").root), {})
                self.works(led)

    def test_a_genesis_without_its_checkpoint(self) -> None:
        """Its ledger ref is there; neither the mark nor the pin is."""

        for medium in (True, False):
            with self.subTest(medium=medium):
                led = self.ledger()
                held = led.admission()._checkpoint(led.chain(), led.chain().entries[0])
                said = self.same(led, "a0", lambda: write_checkpoint(led.at("a0"), held))  # noqa: B023
                self.assertIn(NEW_SET, said)
                if medium:
                    back(led.at("a0").root)
                    self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 0))
                    continue
                self.assertEqual(self.recover(led, CHANGE, witnesses=led.witnesses(led.cls, "b")), 1)
                self.assertEqual((led.state(), tree(led.at("a0").root)), ("QUALIFIED", {}))
                self.works(led)


# -- genesis -----------------------------------------------------------------------------------------------------------------


def cut_at(number: int | None, inside: Path, call) -> bool:
    """``call`` in a child process that ends just before its effect ``number`` under ``inside``: a file opened for
    writing, a write, a link, a rename, a folder made or a name removed. Whether it was ended there."""

    def place(target) -> str:
        return os.readlink(f"/proc/self/fd/{target}") if isinstance(target, int) else os.path.abspath(os.fsdecode(target))

    child = os.fork()
    if child == 0:
        code, seen = 1, []

        def before(real, writes=lambda args: True):
            def effect(target, *args, **kw):
                if writes(args) and place(target).startswith(f"{inside}/"):
                    if len(seen) == number:
                        os._exit(86)
                    seen.append(target)
                return real(target, *args, **kw)
            return effect

        try:
            for name in ("write", "link", "replace", "rename", "mkdir", "unlink", "rmdir"):
                setattr(os, name, before(getattr(os, name)))
            os.open = before(os.open, lambda args: args[0] & (os.O_WRONLY | os.O_RDWR))
            call()
            code = 0
        finally:
            os._exit(code)
    status = os.waitstatus_to_exitcode(os.waitpid(child, 0)[1])
    if status not in (0, 86):
        raise AssertionError(f"the child ended with {status}")
    return status == 86


class Genesis(h7a.Genesis):
    @property
    def witness(self) -> Path:
        return self.home.root / "witness"

    def gone(self) -> str:
        return GONE.format(self.witness, "demo")

    def again(self, why: str) -> None:
        """A preparation that is refused for ``why`` alone and leaves key and witness as they are."""

        before = tree(self.witness), tree(self.home.root / "keys")
        prepared = self.prepared()
        self.assertEqual((prepared.valid, prepared.problems), (False, (why,)))
        self.assertEqual((tree(self.witness), tree(self.home.root / "keys")), before)

    def another_id(self) -> None:
        """Another id is prepared and admitted in the same home."""

        prepared = self.prepared(ledger_id="other")
        self.assertTrue(prepared.valid, prepared.problems)
        self.assertEqual(admit_genesis(self.home, "other", sshsig(self.private, prepared.message)).qualification,
                         "QUALIFIED")

    def ordinary(self) -> int:
        admission, key = Admission(self.home, "demo", self.trees), HostKey.generate()
        rec = record("KEY_LIFECYCLE", target=None, actor=human_key_id(self.public), fields={
            "action": "REGISTER", "key": {"role": "ISSUE", "id": key.key_id, "public_key": key.public_hex}})
        return admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), self.baseline)


class Prepare(Genesis):
    def test_the_folder_is_made_empty_and_private(self) -> None:
        self.ready()
        self.assertEqual(tree(self.witness), {"demo": None})
        self.assertEqual([p.stat().st_mode & 0o777 for p in (self.witness, self.witness / "demo")], [0o700, 0o700])
        self.ready()
        self.assertEqual(tree(self.witness), {"demo": None})

    def test_ended_before_each_of_its_effects(self) -> None:
        """The command is given again, and nothing is removed by hand. Cut from the key's own name up to the folder, it is
        refused, and the id is given up."""

        refused, cut = 0, 0
        while True:
            with self.subTest(cut=cut):
                self.fresh()
                self.home.root.mkdir()
                if not cut_at(cut, self.home.root, self.prepared):
                    break
                if self.path.exists() and not (self.witness / "demo").exists():
                    refused += 1
                    self.again(self.gone())
                    self.assertFalse((self.witness / "demo").exists())
                    self.another_id()
                else:
                    self.assertEqual(admit_genesis(self.home, "demo", self.ready()).qualification, "QUALIFIED")
            cut += 1
        self.assertEqual(refused, 3, "the key's temporary name removed, the root made, the folder made: nothing between")
        self.assertGreater(cut - refused, 20)

    def test_ended_while_the_medium_was_away(self) -> None:
        """Then the medium is mounted and the command given again. Where that succeeds: an entry is added, a copy from
        before it is put back, the mark is lost, and the medium is away again. The bare mount point never answers."""

        cut, went_on = 0, 0
        while cut is not None:
            with self.subTest(cut=cut):
                self.fresh()
                self.witness.mkdir(parents=True)
                away(self.witness)
                if not cut_at(cut, self.home.root, self.prepared):
                    cut = None
                bare = self.witness.with_name("bare")
                self.witness.rename(bare)  # what was written on the mount point stays there, under the medium
                self.witness.with_name("witness-medium").rename(self.witness)
                prepared = self.prepared()
                if prepared.valid:
                    went_on += 1
                    admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
                    copy = self.root / f"copy-{cut}"
                    shutil.copytree(self.home.root / "ledgers", copy)
                    self.assertEqual(self.ordinary(), 1)
                    shutil.rmtree(self.home.root / "ledgers")
                    shutil.copytree(copy, self.home.root / "ledgers")
                    self.home.high_water("demo").path.unlink()
                    self.witness.rename(self.witness.with_name("witness-medium"))
                    bare.rename(self.witness)
                    self.assertIsNone(FileWitness(self.witness).names("demo"))
                    self.assertIn(UNMOUNTED, halted(Admission(self.home, "demo", self.trees)))
                    self.assertEqual(tree(self.witness), {})
                else:
                    self.assertEqual(prepared.problems, (self.gone(),))
            cut = None if cut is None else cut + 1
        self.assertGreater(went_on, 0)

    def test_a_signed_preparation_outlives_one_given_while_the_medium_is_away(self) -> None:
        signed, before = self.ready(), tree(self.home.root)
        self.witness.rename(self.witness.with_name("witness-medium"))
        self.assertEqual(self.prepared().problems, (self.gone(),))
        self.witness.with_name("witness-medium").rename(self.witness)
        self.assertEqual(tree(self.home.root), before)
        admit_genesis(self.home, "demo", signed)

    def test_a_problem_that_is_mended(self) -> None:
        """A record that is refused; a root, or the home that will hold it, that cannot be written."""

        self.assertFalse(self.prepared(recorded_at="yesterday").valid)
        self.assertEqual(admit_genesis(self.home, "demo", self.ready()).qualification, "QUALIFIED")
        if os.geteuid() == 0:
            return
        for made in (True, False):
            with self.subTest(root_there=made):
                self.fresh()
                place = self.witness if made else self.home.root
                (self.home.root / "state" / "demo").mkdir(parents=True)
                (self.home.root / "keys").mkdir()
                (self.home.root / "genesis").mkdir()
                place.mkdir(exist_ok=True)
                place.chmod(0o500)
                prepared = self.prepared()
                place.chmod(0o700)
                self.assertEqual(prepared.problems, (
                    f"the witness's folder {self.witness / 'demo'} cannot be made: {place} cannot be written",))
                self.assertFalse(self.path.exists(), "no key before the root is asked")
                self.assertEqual(admit_genesis(self.home, "demo", self.ready()).qualification, "QUALIFIED")

    def test_what_the_signer_is_asked(self) -> None:
        for _ in range(2):  # the first preparation and a later one
            prepared = self.prepared()
            said = genesis.json.loads(prepared.report.read_bytes())["before_signing"]
            self.assertEqual(said, SIGNER.format(self.witness, "demo"))
        report = self.prepared(baseline_commit="0" * 40).report
        self.assertIsNone(genesis.json.loads(report.read_bytes())["before_signing"])


class Admit(Genesis):
    def test_ended_before_the_repository_exists(self) -> None:
        cut = 0
        while True:
            with self.subTest(cut=cut):
                self.fresh()
                signature = self.ready()
                cut_at(cut, self.home.root, lambda: admit_genesis(self.home, "demo", signature))  # noqa: B023
                if os.path.lexists(self.home.ledger_repository("demo")):
                    break
                self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")
            cut += 1
        self.assertGreater(cut, 0)

    def test_the_folder_is_gone(self) -> None:
        """By itself, or because an empty mount point took the place of the root; with the key or the proposal gone too."""

        for how in ("folder", "root", "mount point"):
            for lost in (None, "key", "proposal"):
                with self.subTest(gone=how, lost=lost):
                    self.fresh()
                    signature = self.ready()
                    if how == "folder":
                        (self.witness / "demo").rmdir()
                    else:
                        away(self.witness, "empty" if how == "mount point" else "gone")
                    if lost is not None:
                        {"key": self.path, "proposal": self.folder / "proposal.json"}[lost].unlink()
                    before = tree(self.witness)
                    said = self.not_admitted(signature)
                    if lost is None:  # without a key, or a proposal, that is said first
                        self.assertEqual(said, self.gone())
                    self.again(self.gone())
                    self.assertEqual(tree(self.witness), before)
                    if how != "folder" and lost is None:
                        back(self.witness)
                        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")
                    elif lost is None:  # what an earlier SSDS had prepared looks the same
                        self.another_id()

    def test_the_folder_cannot_be_written(self) -> None:
        """Seen before the ledger is there, so the same signature is still good once it can be."""

        signed, folder = self.ready(), self.witness / "demo"
        folder.chmod(0o500)
        self.addCleanup(folder.chmod, 0o700)
        before = tree(self.home.root)
        why = f"The witness's folder {folder} cannot be written. "
        self.assertTrue(self.prepared().problems[0].startswith(why))
        with self.assertRaisesRegex(GenesisRefused, re.escape(why)):
            admit_genesis(self.home, "demo", signed)
        self.assertEqual(tree(self.home.root), before)
        folder.chmod(0o700)
        admit_genesis(self.home, "demo", signed)

    def test_the_folder_holds_something(self) -> None:
        for name in ("a file", f"{0:012d}-{'0' * 64}.notice", "RETIREMENT", ".hidden"):
            with self.subTest(holds=name):
                self.fresh()
                signature, folder = self.ready(), self.witness / "demo"
                (folder / name).touch()
                why = f"The witness's folder {folder} is not empty, it holds {name!r}. Use another ledger id."
                self.assertEqual(self.not_admitted(signature), why)
                self.again(why)
                self.assertFalse(self.home.ledger_repository("demo").exists())

    def test_the_folder_went_while_the_admission_waited(self) -> None:
        signature, real = self.ready(), AdmissionHome.writer

        def writer(home, ledger_id):
            (self.witness / "demo").rmdir()
            return real(home, ledger_id)

        with mock.patch.object(AdmissionHome, "writer", writer), self.assertRaises(GenesisRefused) as why:
            admit_genesis(self.home, "demo", signature)
        self.assertEqual(why.exception.problems, (self.gone(),))
        self.assertEqual((tree(self.witness), self.home.ledger_repository("demo").exists()), ({}, False))


class Two(Genesis):
    start, ended, held, admitting, refusal = (vars(h7a.Two)[name] for name in ("start", "ended", "held", "admitting",
                                                                               "refusal"))

    def copied(self) -> tuple[str, AdmissionHome]:
        self.fresh()
        signature, copy = self.ready(), self.root / "copy"
        shutil.rmtree(copy, ignore_errors=True)
        shutil.copytree(self.home.root, copy)
        return signature, AdmissionHome(copy)

    def not_here(self, home: AdmissionHome, prepared_in: Path, signature: str) -> None:
        before = tree(home.root)
        with self.assertRaises(GenesisRefused) as why:
            admit_genesis(home, "demo", signature)
        self.assertEqual(why.exception.problems, (ELSEWHERE.format(prepared_in, home.root),))
        self.assertEqual(tree(home.root), before)

    def test_a_copied_home_admits_nothing(self) -> None:
        """The home was copied after the preparation; both admit with one signature."""

        for first in ("the original", "the copy", "the original, held before its first write"):
            with self.subTest(first=first):
                signature, copy = self.copied()
                if first == "the original":
                    admit_genesis(self.home, "demo", signature)
                if "held" in first:
                    with self.held("A", genesis, "create_ledger_repository") as (reached, go):
                        a = self.start("A", self.admitting(signature))
                        self.assertTrue(reached.wait(60))
                        self.not_here(copy, self.home.root, signature)
                        go.set()
                        self.assertEqual(self.ended(a).qualification, "QUALIFIED")
                else:
                    self.not_here(copy, self.home.root, signature)
                if first == "the copy":
                    admit_genesis(self.home, "demo", signature)
                self.assertEqual(len(FileWitness(self.witness).read("demo")), 1)
                Admission(self.home, "demo", self.trees).held_head()

    def test_a_moved_home_admits_nothing(self) -> None:
        signature, there = self.ready(), self.root / "moved"
        self.home.root.rename(there)
        self.not_here(AdmissionHome(there), self.home.root, signature)
        there.rename(self.home.root)
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")

    def test_a_preparation_that_waited(self) -> None:
        """B is held before it takes the lock. Meanwhile A is prepared; or prepared, and the medium then away; or
        prepared and admitted."""

        for name in ("prepared", "prepared, then away", "admitted"):
            with self.subTest(a=name):
                self.fresh()
                with self.held("B", AdmissionHome, "writer") as (reached, go):
                    b = self.start("B", lambda: self.prepared(recorded_at="2026-10-20T00:00:00Z"))
                    self.assertTrue(reached.wait(60))
                    signature = self.ready()
                    if name == "admitted":
                        admit_genesis(self.home, "demo", signature)
                    elif name != "prepared":
                        away(self.witness)
                    before = tree(self.witness), tree(self.folder)
                    go.set()
                    prepared = self.ended(b)
                self.assertEqual(tree(self.witness), before[0])
                if name == "prepared":
                    self.assertEqual(prepared.problems, ())
                elif name == "admitted":
                    self.assertIn("already exists", prepared.problems[0])
                    self.assertEqual(tree(self.folder), before[1])
                else:
                    self.assertEqual(prepared.problems, (self.gone(),))


# -- the two scripts ---------------------------------------------------------------------------------------------------------


class PilotScript(pilot.Pilot):
    @property
    def witness(self) -> Path:
        return self.pilot_home / "witness"

    def test_the_signers_text_comes_before_the_command(self) -> None:
        self.assertEqual(self.prepare(), 0, self.err)
        text = SIGNER.format(self.witness, pilot.LEDGER)
        self.assertIn(text, self.out)
        self.assertLess(self.out.index(text), self.out.index("sign it with"))
        self.assertEqual(self.workspace("report.json")["before_signing"], text)

    def test_ended_before_each_of_its_effects(self) -> None:
        """Given again it is prepared and admitted; cut from the key's own name up to the folder it is refused, and the
        pilot takes a new home."""

        key = self.pilot_home / "keys" / "admission" / f"{pilot.LEDGER}.ed25519"
        cut, refused, leftover = 0, 0, 0
        while True:
            with self.subTest(cut=cut):
                shutil.rmtree(self.pilot_home, ignore_errors=True)
                self.pilot_home.mkdir()
                self.summary.unlink(missing_ok=True)
                if not cut_at(cut, self.pilot_home, self.prepare):
                    break
                leftover += any(key.parent.glob(".*.tmp"))
                if key.exists() and not (self.witness / pilot.LEDGER).exists():
                    refused += 1
                    self.assertEqual(self.prepare(), 1, self.err)
                    self.assertIn(GONE.format(self.witness, pilot.LEDGER), self.out)
                    self.assertFalse((self.witness / pilot.LEDGER).exists())
                else:
                    self.assertEqual(self.prepare(), 0, self.err + self.out)
                    self.assertEqual(self.admit(), 0, self.err + self.out)
            cut += 1
        self.assertGreater(refused, 0)
        self.assertGreater(leftover, 1)
        self.assertEqual(self.prepare(self.root / "a new home", summary=self.root / "new.json"), 0, self.err)

    def test_ended_after_the_summary_is_made(self) -> None:
        real = Path.open

        def opened(path, mode="r", *args, **kw):
            handle = real(path, mode, *args, **kw)
            if path == self.summary:
                handle.close()
                raise Killed
            return handle

        with mock.patch.object(Path, "open", opened), self.assertRaises(Killed):
            self.prepare()
        self.assertEqual(self.prepare(), 2)
        self.assertIn(f"--summary {self.summary} exists; the summary is never overwritten: give another --summary", self.err)
        self.assertEqual(self.prepare(summary=self.root / "another.json"), 0, self.err)
        self.assertEqual(self.admit(), 0, self.err + self.out)

    def test_only_a_leftover_of_the_key_passes(self) -> None:
        place = self.pilot_home / "keys" / "admission"
        place.mkdir(parents=True)
        for name, code in ((f".{pilot.LEDGER}.ed25519.0a.tmp", 0), (f".{pilot.LEDGER}.ed25519.0a", 2),
                           (f".{pilot.LEDGER}.ed25519.zz.tmp", 2), (".other.ed25519.0a.tmp", 2)):
            with self.subTest(name=name):
                (place / name).touch()
                self.assertEqual(self.prepare(summary=self.root / f"summary-{name}"), code, self.err)
                (place / name).unlink()


class ShadowScript(shadow.ShadowGenesisScript):
    def test_the_signers_text_comes_before_the_command(self) -> None:
        prepared = self.run_script("prepare", "--public-key", str(self.public))
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        text = SIGNER.format(self.home / "witness", "demo")
        self.assertIn(text, prepared.stdout)
        self.assertLess(prepared.stdout.index(text), prepared.stdout.index("sign it with"))


for _name in [n for n in dir(shadow.ShadowGenesisScript) if n.startswith("test_")]:
    setattr(ShadowScript, _name, None)  # the script's own tests run in their module


if __name__ == "__main__":
    unittest.main()
