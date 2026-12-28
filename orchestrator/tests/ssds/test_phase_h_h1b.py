"""Phase H step H1b (plan §3.2, readings HR8 to HR12 and HR16, and HR13's *Statuses*; C-RET; finding F-H-3): a
retirement is read from one authentic statement and refuses every recovery kind, the genesis is pinned, and what a crash
interrupted is completed while today's evidence still allows it. Every claim is tested at the real owner, on fixture
ledgers in each deployment class; expected values are the readings'."""

from __future__ import annotations

import contextlib
import errno
import functools
import json
import os
import shutil
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission import engine
from ssds.admission.engine import RECOVERY_STATES, Admission, AdmissionHalted, EntryInvalid, RetirementRefused
from ssds.admission.genesis import GenesisRefused, admit_genesis, host_key, prepare_genesis
from ssds.admission.loss import NO_RETIREMENT_SHOWN, in_force
from ssds.cli import HomeAccess
from ssds.core.api.v1 import canonical_json
from ssds.dispatcher.consult import OUTCOMES
from ssds.dispatcher.schedule import observe
from ssds.interface.operations import present, qualified
from ssds.ledger import qualification
from ssds.ledger.append import (HostKey, append_entry, create_ledger_repository, import_commits,
                                retirement_statement, write_checkpoint, write_retirement)
from ssds.ledger.qualification import (FileWitness, HighWaterMark, Notice, RetirementStatement, StateRefused,
                                       Unjudged, WitnessSpec, currentness, gate_qualification_receipt, lineage_witnesses, noticed,
                                       qualify_gate_receipt, retirement_message, stages)
from ssds.ledger.read import ChainRejected, human_key_id, ledger_ref, read_chain, with_id

from ._fixtures import approve, commit, entry, genesis_record, git, plant_mark, record, sshsig
from . import test_gate_lift_l7c as l7c
from .test_admission_genesis import GenesisFixture

SHAPE = {"LOCAL_TRUST": (1, 1, 1, 0), "TEAM": (3, 2, 2, 0), "HARDENED": (4, 3, 3, 1)}
QUORUMS = ("TEAM", "HARDENED")
SUCCESSOR = {"ledger_id": "successor", "genesis_digest": "sha256:" + "2" * 64}
NOWHERE = "sha256:" + "7" * 64


class Killed(BaseException):
    """The process ended here: nothing after this point ran."""


class Ledger:
    """A fixture ledger of one deployment class whose witnesses are folders: ``FILE`` ones for local trust, fixture
    ``GIT`` ones otherwise (F53). Entries appended here carry no checkpoint until ``hold`` writes it. What a test does to
    the storage of a witness, or looks for there, goes through the methods here, so that a subclass can keep the
    witnesses on another medium (``test_phase_h_h3b``)."""

    def __init__(self, case: Fixture, cls: str, name: str) -> None:
        self.case, self.cls, self.name, self.home = case, cls, name, case.home
        self.key, self.other = host_key(self.home, name), HostKey.generate()  # two Admission hosts, one trusted set
        self.repository = self.home.ledger_repository(name)
        self.folders: dict[WitnessSpec, Path] = {}
        self.model = self.witnesses(cls, "a")
        body = genesis_record(self.key, case.public, case.root, case.baseline, ledger_id=name)
        body["fields"].update(witnesses=self.model, deployment_class=cls)
        body["fields"]["trust_roots"]["admission_keys"].append({"id": self.other.key_id,
                                                                "public_key": self.other.public_hex})
        self.genesis = approve(with_id(body), case.private)
        create_ledger_repository(self.repository)
        import_commits(self.repository, case.product, [case.baseline])
        self.hold(append_entry(self.repository, entry(name, 0, None, self.key, lifecycle=self.genesis), self.key, None,
                               referenced=[case.baseline]))

    # -- witnesses

    def witnesses(self, cls: str, prefix: str) -> dict:
        n, q_a, r, f = SHAPE[cls]
        specs = []
        for i in range(n):
            folder = self.case.root / f"{self.name}-{prefix}{i}"
            spec = WitnessSpec(f"{prefix}{i}", self.made(cls, folder), str(folder))
            self.folders[spec] = folder
            specs.append({"id": spec.id, "kind": spec.kind, "location": spec.location})
        return {"class": cls, "N": n, "q_a": q_a, "r": r, "f": f, "witnesses": specs}

    def made(self, cls: str, folder: Path) -> str:
        """The witness at ``folder``, which answers and holds nothing, and its kind."""

        (folder / self.name).mkdir(parents=True, exist_ok=True)  # no write makes a witness's folder (H3R8)
        return "FILE" if cls == "LOCAL_TRUST" else "GIT"

    witness = FileWitness  # what reads and writes one, by its root

    def at(self, w: str) -> FileWitness:
        return self.witness(next(folder for spec, folder in self.folders.items() if spec.id == w))

    def silence(self, *ws: str) -> None:
        for w in ws:
            root = self.at(w).root  # a file in its place: neither read nor written
            root.rename(root.with_name(root.name + "-silent"))
            root.touch()

    def answer(self, *ws: str) -> None:
        for w in ws:
            root = self.at(w).root
            root.unlink()
            root.with_name(root.name + "-silent").rename(root)

    def empty(self, *ws: str) -> None:
        for w in ws:
            folder = self.at(w).directory(self.name)
            shutil.rmtree(folder)
            folder.mkdir()

    def put(self, w: str, name: str, data: bytes) -> None:
        (self.at(w).directory(self.name) / name).write_bytes(data)

    def drop(self, w: str, name: str) -> None:
        (self.at(w).directory(self.name) / name).unlink()

    def block(self, w: str) -> None:
        """What the witness holds for the ledger cannot be read until the test ends."""

        folder = self.at(w).directory(self.name)
        folder.chmod(0)
        self.case.addCleanup(folder.chmod, 0o700)

    def unreadable(self):
        """No witness can be read, for as long as this is entered."""

        return mock.patch.object(FileWitness, "statement", side_effect=OSError(errno.EIO, "unreadable"))

    def holders(self, position: int) -> list[str]:
        digest = self.chain().entries[position].digest
        return sorted(spec.id for spec, folder in self.folders.items()
                      if any(c.entry_digest == digest for c in FileWitness(folder).read(self.name) or []))

    def statements(self) -> list[str]:
        return sorted(spec.id for spec, folder in self.folders.items()
                      if FileWitness(folder).statement(self.name) is not None)

    # -- the ledger

    def chain(self):
        return read_chain(self.repository, self.name)

    @property
    def ref(self) -> str:
        return git(self.repository, "rev-parse", ledger_ref(self.name))

    def move(self, to: str) -> None:
        git(self.repository, "update-ref", ledger_ref(self.name), to)

    def rewind(self, steps: int = 1) -> str:
        tip = self.ref
        self.move(git(self.repository, "rev-parse", f"{tip}~{steps}"))
        return tip

    def append(self, lifecycle: dict | None = None, key: HostKey | None = None, *, obs=None, **body):
        """One entry written straight to the ledger, as a crash before its first checkpoint leaves it."""

        key, chain = key or self.key, self.chain()
        last = chain.entries[-1]
        if lifecycle is None and not body:
            lifecycle, obs = self.register(), self.case.baseline
        appended = append_entry(self.repository, entry(self.name, last.position + 1, last.digest, key, lifecycle=lifecycle,
                                                       obs=obs, **body), key, last.commit)
        chain = read_chain(self.repository, self.name, appended.commit)
        if appended.position not in noticed(chain):
            return appended
        return replace(appended, checkpoint=replace(appended.checkpoint, notice=Notice.of(chain.entries[-1])))

    def hold(self, appended, *ws: str, noted: bool = True) -> None:
        """``noted`` False: as an SSDS before Phase H part H1d-1 wrote it, with no notice of a change."""

        checkpoint = appended.checkpoint if noted else replace(appended.checkpoint, notice=None)
        for w in ws or [w["id"] for w in self.model["witnesses"]]:
            write_checkpoint(self.at(w), checkpoint)

    def stray(self, *ws: str):
        """An entry this ledger's chain lost: held by ``ws``, its commit still in the repository."""

        appended = self.append()
        self.hold(appended, *ws)
        self.rewind()
        return appended

    def forget_mark(self) -> None:
        self.home.high_water(self.name).path.unlink(missing_ok=True)

    def register(self) -> dict:
        """An ordinary entry's record: another Dispatcher issue key."""

        key = HostKey.generate()
        return record("KEY_LIFECYCLE", target=None, actor=self.case.human(), fields={
            "action": "REGISTER", "key": {"role": "ISSUE", "id": key.key_id, "public_key": key.public_hex}})

    # -- readers and Admission

    def admission(self, **kw) -> Admission:
        fixtures = {spec: folder for spec, folder in self.folders.items() if spec.kind != "FILE"}
        return Admission(self.home, self.name, self.case.trees, fixture_witnesses=fixtures, **kw)

    def read(self):
        """The ordinary reader (the Interface's, and ``dispatcher serve``'s): it keeps the mark and the pin."""

        return qualified(self.access())[-1]

    def access(self) -> HomeAccess:
        return Access(self)

    def state(self) -> str:
        return self.read().state

    def admit(self, rec: dict, admission: Admission | None = None, obs: str | None = None) -> int:
        admission = admission or self.admission()
        return admission.admit_lifecycle(rec, sshsig(self.case.private, admission.lifecycle_message(rec)), obs)

    def ordinary(self, admission: Admission | None = None) -> int:
        return self.admit(self.register(), admission, self.case.baseline)

    def loss(self, admission: Admission | None = None, **controls) -> dict:
        fields = (admission or self.admission()).prepare_loss(controls.pop("witnesses", None))
        fields["controls"].update(controls)
        return record("LEDGER_LOSS", target=None, actor=self.case.human(), fields=fields)

    def naming(self, model: dict) -> dict:
        """A loss that names ``model`` without the gate's preparation, which would refuse it."""

        rec = self.loss()
        fields = {**rec["fields"], "controls": {**rec["fields"]["controls"], "witnesses": model}}
        return with_id({**rec, "fields": fields})

    def resolving(self, *heads) -> dict:
        """A resolution as an older gate judged it: every one of ``heads`` proved never admitted, whatever is true."""

        return record("FORK_RESOLUTION", target=None, actor=self.case.human(), fields={"abandoned": [
            {"position": h.position, "digest": h.digest, "status": "PROVED_NEVER_ADMITTED"} for h in heads]})

    def changing(self, model: dict) -> dict:
        return record("WITNESS_SET_REDESIGNATION", target=None, actor=self.case.human(), fields={
            "witnesses": model, "continues_from": self.chain().entries[-1].digest})

    def notes(self) -> list[Path]:
        return sorted((self.home.root / "state" / self.name / "judged").glob("*.json"))

    def resolution(self, admission: Admission | None = None) -> dict:
        return record("FORK_RESOLUTION", target=None, actor=self.case.human(),
                      fields={"abandoned": (admission or self.admission()).prepare_loss()["abandoned"]})

    def redesignation(self, model: dict, admission: Admission | None = None) -> dict:
        fields, refs = (admission or self.admission()).prepare_redesignation(model)
        return with_id({**record("WITNESS_SET_REDESIGNATION", target=None, actor=self.case.human(), fields=fields),
                        "refs": refs})

    def retirement(self) -> dict:
        return record("LINEAGE_RETIREMENT", target=None, actor=self.case.human(), fields={"successor": SUCCESSOR})


class Access(HomeAccess):
    """The composition root's reader, reaching the fixture witnesses too."""

    def __init__(self, ledger: Ledger) -> None:
        super().__init__(ledger.home, ledger.name)
        self.folders = ledger.folders

    def witness_reports(self, witnesses):
        witnesses = list(witnesses)
        files = {w: FileWitness(self.folders[w]) for w in witnesses if w in self.folders}
        return ({w: files[w].read(self.ledger_id) if w in files else None for w in witnesses},
                {w: files[w].statement(self.ledger_id) if w in files else None for w in witnesses})


@contextlib.contextmanager
def killed_after(writes: int, name: str = "write_checkpoint"):
    """Admission is killed at its next ``name`` once ``writes`` of them are done."""

    real, done = getattr(engine, name), []

    def write(*args):
        if len(done) == writes:
            raise Killed
        done.append(1)
        return real(*args)

    with mock.patch.object(engine, name, write):
        yield done


def each(*classes: str):
    """Run the test on a ledger of each deployment class."""

    def wrap(test):
        @functools.wraps(test)
        def run(self):
            for cls in (cls for cls in classes or SHAPE if cls in self.classes):
                with self.subTest(cls=cls):
                    test(self, self.ledger(cls))
        return run
    return wrap


class Fixture(GenesisFixture):
    Ledger = Ledger
    classes = tuple(SHAPE)  # those that ``each`` runs a test for

    def human(self) -> str:
        return human_key_id(self.public)

    def ledger(self, cls: str = "LOCAL_TRUST", name: str | None = None) -> Ledger:
        self._made = getattr(self, "_made", 0) + 1
        return self.Ledger(self, cls, name or f"l{self._made}")

    def kill(self, call, writes: int, name: str = "write_checkpoint") -> None:
        with killed_after(writes, name), self.assertRaises(Killed):
            call()

    def command(self, led: Ledger, *command: str):
        """An ``ssds`` command on ``led``, through the program's own composition root."""

        with mock.patch.object(cli, "ssds_home", lambda: led.home.root):
            return CliRunner().invoke(cli.app, [*command, "--ledger", led.name, "--repository", str(self.product)])

    def requests(self, led: Ledger):
        """A request of every recovery kind, well enough formed to reach the gate."""

        head = {"position": 0, "digest": NOWHERE, "status": "PROVED_NEVER_ADMITTED"}
        controls = {"witnesses": led.model, "trust_roots": {}, "ruleset": {}}
        fields = {"LEDGER_LOSS": {"retained": {"position": 0, "digest": NOWHERE}, "abandoned": [head],
                                  "report": NOWHERE, "controls": controls},
                  "FORK_RESOLUTION": {"abandoned": [head]},
                  "WITNESS_SET_REDESIGNATION": {"witnesses": led.model, "continues_from": NOWHERE},
                  "REPLICA_REDESIGNATION": {"location": {}}, "LINEAGE_RETIREMENT": {"successor": SUCCESSOR}}
        self.assertEqual(set(fields), set(RECOVERY_STATES))
        for kind, f in fields.items():
            yield kind, record(kind, target=None, actor=self.human(), fields=f)

    def refused(self, led: Ledger, *, trial: bool = False) -> None:
        """The recovery gate refuses every kind for the retirement it read, and nothing is appended or moved."""

        before = led.ref
        for kind, rec in self.requests(led):
            with self.subTest(kind=kind):
                with self.assertRaises(RetirementRefused) as why:
                    led.admit(rec)
                self.assertTrue(why.exception.evidence)
                self.assertEqual(why.exception.trial is not None, trial)
                self.assertEqual(led.ref, before)


    def retired(self, led: Ledger) -> Ledger:
        led.hold(led.append())
        led.admit(led.retirement())
        self.assertEqual(led.state(), "RETIRED")
        return led

    def signed(self, led: Ledger, position: int = 9, key: HostKey | None = None, **changes) -> RetirementStatement:
        key = key or led.key
        body = {"ledger_id": led.name, "kind": "RETIREMENT", "last_position": position, "last_entry_digest": NOWHERE,
                "successor_ledger_id": "successor", "successor_genesis_digest": SUCCESSOR["genesis_digest"], **changes}
        return RetirementStatement(body, ((key.key_id, key.sign(retirement_message(body)).hex()),))

# -- C-RET: recognizing a retirement -----------------------------------------------------------------------------------


class Retirement(Fixture):
    """C-RET's cases, by number. The reader, the gate and, where a trial is made, the trial's verdict are separate."""

    @each()
    def test_01_interrupted_before_its_admission(self, led: Ledger) -> None:
        """At no witness, then at fewer than ``q_a``: the restart, or any recovery request, completes the checkpoint and
        then the statement; no entry is appended."""

        q_a = led.model["q_a"]
        for held in range(q_a):
            for kind in (None, *RECOVERY_STATES):
                with self.subTest(held=held, request=kind):
                    led = self.ledger(led.cls)
                    self.kill(lambda: led.admit(led.retirement()), held)
                    entries = len(led.chain().entries)
                    self.assertEqual((entries, len(led.holders(entries - 1)), led.statements()), (2, held, []))
                    # held by none, the retirement is a provisional entry; by some, its head is not qualified
                    self.assertEqual(led.state(), "UNQUALIFIED" if held else "QUALIFIED")
                    if kind is None:
                        with self.assertRaisesRegex(AdmissionHalted, "retired"):
                            led.admission().held_head()
                    else:
                        with self.assertRaises(RetirementRefused):
                            led.admit(dict(self.requests(led))[kind])
                    self.assertEqual(len(led.chain().entries), entries)
                    self.assertGreaterEqual(len(led.holders(entries - 1)), q_a)
                    self.assertGreaterEqual(len(led.statements()), q_a)
                    self.assertEqual(led.state(), "RETIRED")

    @each()
    def test_01_interrupted_between_its_statements(self, led: Ledger) -> None:
        for written in range(led.model["q_a"]):
            with self.subTest(written=written):
                led = self.ledger(led.cls)
                self.kill(lambda: led.admit(led.retirement()), written, "write_retirement")
                self.assertEqual(len(led.statements()), written)
                self.assertEqual(led.state(), "RETIRED" if written else "QUALIFIED", "one copy is enough (SD-373)")
                with self.assertRaisesRegex(AdmissionHalted, "retired"):
                    led.admission().held_head()
                self.assertGreaterEqual(len(led.statements()), led.model["q_a"])
                self.assertEqual(len(led.chain().entries), 2)

    @each()
    def test_01_preparing_a_record_completes_it_too(self, led: Ledger) -> None:
        self.kill(lambda: led.admit(led.retirement()), 0)
        with self.assertRaises(RetirementRefused):
            led.admission().prepare_loss()
        self.assertGreaterEqual(min(len(led.holders(1)), len(led.statements())), led.model["q_a"])
        self.assertEqual(led.state(), "RETIRED")

    @each()
    def test_01_the_refusal_shows_what_completing_it_read(self, led: Ledger) -> None:
        """Both preparations, with a publication that reaches its quorum and one that falls short of it."""

        real = engine.write_retirement
        for short in (False, True):
            for name in ("loss", "redesignation"):
                with self.subTest(short=short, preparing=name):
                    led = self.ledger(led.cls)
                    new = led.witnesses(led.cls, "b")
                    self.kill(lambda: led.admit(led.retirement()), 0, "write_retirement")
                    self.assertEqual(led.statements(), [])
                    before, admission = led.ref, led.admission()

                    def write(witness, statement):
                        if short and (led.cls == "LOCAL_TRUST" or witness.root != led.at("a0").root):
                            raise OSError(errno.EIO, "unwritable")
                        real(witness, statement)

                    with mock.patch.object(engine, "write_retirement", write), \
                            self.assertRaises(RetirementRefused) as why:
                        admission.prepare_redesignation(new) if name == "redesignation" else admission.prepare_loss()
                    held = led.statements()
                    self.assertEqual(len(held) >= led.model["q_a"], not short)
                    evidence = why.exception.evidence
                    self.assertEqual(sorted(e["witness"]["id"] for e in evidence if "witness" in e), held)
                    self.assertEqual([e["digest"] for e in evidence if "digest" in e], [led.chain().entries[-1].digest])
                    self.assertEqual(led.ref, before)

    @each()
    def test_01_an_undecided_content_check_stops_the_statement_too(self, led: Ledger) -> None:
        """R116's check precedes every write of a completion, for a retirement its quorum already holds as well."""

        self.kill(lambda: led.admit(led.retirement()), 0, "write_retirement")
        self.assertGreaterEqual(len(led.holders(1)), led.model["q_a"])
        with mock.patch.object(engine, "corrupt_from", side_effect=OSError(5, "Input/output error")):
            with self.assertRaisesRegex(AdmissionHalted, "R116"):
                led.admission().held_head()
            with self.assertRaises(RetirementRefused):
                led.admission().prepare_loss()
            self.refused(led)
            self.assertEqual(led.statements(), [])
        with self.assertRaisesRegex(AdmissionHalted, "retired"):
            led.admission().held_head()
        self.assertEqual((len(led.statements()), led.state()), (SHAPE[led.cls][0], "RETIRED"))

    @each()
    def test_01_nothing_after_a_retirement_is_completed(self, led: Ledger) -> None:
        """Not even another retirement, while the first one's statement is at no witness yet."""

        self.kill(lambda: led.admit(led.retirement()), 0, "write_retirement")
        led.append(led.retirement())
        with self.assertRaises(AdmissionHalted):
            led.admission().held_head()
        self.assertEqual((led.holders(2), led.statements()), ([], []))

    @each(*QUORUMS)
    def test_01_a_statement_at_the_older_set_does_not_complete_the_publication(self, led: Ledger) -> None:
        """After a redesignation to a disjoint set, one witness of each set holds the statement: readers read
        ``RETIRED``, and the restart still completes it at ``q_a`` of the set in force."""

        new = led.witnesses(led.cls, "b")
        led.admit(led.redesignation(new))
        self.kill(lambda: led.admit(led.retirement()), 0, "write_retirement")
        statement = retirement_statement(led.key, led.name, led.chain().entries[-1])
        for w in ("a0", "b0"):
            write_retirement(led.at(w), statement)
        self.assertEqual(led.state(), "RETIRED")
        with self.assertRaisesRegex(AdmissionHalted, "retired"):
            led.admission().held_head()
        self.assertGreaterEqual(len([w for w in led.statements() if w.startswith("b")]), led.model["q_a"])

    @each()
    def test_01_its_own_statement_stops_no_completion(self, led: Ledger) -> None:
        self.kill(lambda: led.admit(led.retirement()), 0)
        write_retirement(led.at("a0"), retirement_statement(led.key, led.name, led.chain().entries[-1]))
        with self.assertRaisesRegex(AdmissionHalted, "retired|RETIRED"):
            led.admission().held_head()
        self.assertEqual((len(led.holders(1)), len(led.statements())), (SHAPE[led.cls][0],) * 2)

    @each()
    def test_01_a_statement_naming_another_retirement_stops_the_completion(self, led: Ledger) -> None:
        self.kill(lambda: led.admit(led.retirement()), 0)
        write_retirement(led.at("a0"), self.signed(led))
        with self.assertRaises(AdmissionHalted):
            led.admission().held_head()
        self.refused(led)
        self.assertEqual((led.holders(1), led.statements()), ([], ["a0"]))

    @each(*QUORUMS)
    def test_01_a_read_quorum_can_miss_every_copy(self, led: Ledger) -> None:
        self.kill(lambda: led.admit(led.retirement()), 1, "write_retirement")
        (holder,) = led.statements()
        led.silence(holder)
        self.assertEqual(led.state(), "QUALIFIED", "correct: nothing that answers holds it")
        with self.assertRaisesRegex(AdmissionHalted, "retired"):
            led.admission().held_head()
        self.assertEqual(led.state(), "RETIRED")

    @each(*QUORUMS)
    def test_01_a_publication_short_of_its_quorum_says_so_and_resumes(self, led: Ledger) -> None:
        self.kill(lambda: led.admit(led.retirement()), 1, "write_retirement")
        (holder,) = led.statements()
        others = [w["id"] for w in led.model["witnesses"] if w["id"] != holder]
        with mock.patch.object(engine, "write_retirement", side_effect=OSError("full")), \
                self.assertRaisesRegex(AdmissionHalted, "not yet held by q_a"):
            led.admission().held_head()
        self.assertEqual((led.state(), led.statements()), ("RETIRED", [holder]))
        with self.assertRaisesRegex(AdmissionHalted, "RETIRED .retired at"):
            led.admission().held_head()
        self.assertLessEqual(set(others[:led.model["q_a"] - 1]), set(led.statements()))

    @each(*QUORUMS)
    def test_02_a_holder_that_does_not_answer(self, led: Ledger) -> None:
        self.retired(led).silence("a0")
        self.assertEqual(led.state(), "RETIRED")
        self.refused(led)
        if led.cls == "HARDENED":
            led.empty("a1")
            self.assertEqual(led.state(), "RETIRED", "one responder rolled back, one silent")
            self.refused(led)

    @each()
    def test_03_a_replica_rewound_behind_the_retirement(self, led: Ledger) -> None:
        for steps in (1, 2):
            with self.subTest(steps=steps):
                led = self.retired(self.ledger(led.cls))
                led.rewind(steps)
                self.assertEqual(led.state(), "RETIRED")
                with self.assertRaises(AdmissionHalted):
                    led.admission().held_head()
                self.refused(led)

    def test_04_an_authenticated_halt_at_genesis(self) -> None:
        """Case 4's reader half and case 12's last: ``INTEGRITY_HALT`` whatever the witnesses hold, pinned or not."""

        led = self.ledger(name="halted")
        led.read()  # the pin of the ledger as it was
        chain = led.chain()
        halted = replace(chain, halt=0, halt_reasons=("a rule this reader enforces",))
        statement = self.signed(led, 3)
        specs = lineage_witnesses(chain)
        for pin in (None, led.home.pinned("halted"), replace(led.home.pinned("halted"), keys={}),
                    replace(led.home.pinned("halted"), witnesses=()), replace(led.home.pinned("halted"), digest=None)):
            for held in (None, statement):
                with self.subTest(pin=pin, held=held is not None):
                    reports, statements = {w: [] for w in specs}, {w: held for w in specs}
                    self.assertEqual(currentness(halted, reports, statements, pin=pin).state, "INTEGRITY_HALT")
        self.assertEqual(OUTCOMES["INTEGRITY_HALT"], "UNQUALIFIED", "the consultation's outcome is as before")
        write_retirement(led.at("a0"), statement)
        with mock.patch.object(HomeAccess, "chain", lambda access: halted):
            shown = present(led.access(), self.trees)
            self.assertEqual((shown.state, shown.workflow, shown.current), ("INTEGRITY_HALT", None, False))
            report = observe(halted, self.trees, qualified(led.access())[-1])
            self.assertEqual((report["qualification"], report["would_issue"]), ("INTEGRITY_HALT", []))
        with mock.patch.object(Admission, "chain", lambda admission: halted):
            for kind, rec in self.requests(led):
                with self.subTest(kind=kind), self.assertRaisesRegex(AdmissionHalted, "no readable genesis"):
                    led.admission().admit_lifecycle(rec, "", None)

    def test_04_a_halt_the_chain_reader_finds_needs_no_witness(self) -> None:
        """A signed entry that breaks a rule, stored in the ledger and read by the commands: at genesis, pinned as a
        reader without that rule left it, and after a readable genesis. The state is the chain's, whatever a witness
        holds and also when none can be read."""

        for position in (0, 1):
            led = self.ledger()
            led.read()
            last = led.chain().entries[-1]
            body = {**(last.entry if position == 0 else entry(led.name, 1, last.digest, led.key, obs=self.baseline,
                                                              lifecycle=led.register())), "unknown": True}
            bad = append_entry(led.repository, body, led.key, last.commit)
            if position == 0:
                alone = git(led.repository, "commit-tree", f"{bad.commit}^{{tree}}", "-m", "genesis")
                led.move(alone)
                pin = led.home.root / "state" / led.name / "genesis.json"
                pin.write_bytes(qualification.PinnedGenesis.encode(led.chain().entries[0]))
            chain = led.chain()
            self.assertEqual((chain.halt, led.home.pinned(led.name).digest), (position, chain.entries[0].digest))
            for witness in ("as it was", "a statement", "unreadable"):
                if witness == "a statement":
                    write_retirement(led.at("a0"), self.signed(led))
                elif witness == "unreadable":
                    led.block("a0")
                    self.assertIsInstance(led.at("a0").statement(led.name), Unjudged)
                for command in (("status",), ("dispatcher", "serve")):
                    with self.subTest(position=position, witness=witness, command=command):
                        done = self.command(led, *command)
                        self.assertEqual(json.loads(done.stdout)["qualification"], "INTEGRITY_HALT")
                with self.subTest(position=position, witness=witness), \
                        self.assertRaisesRegex(AdmissionHalted, "INTEGRITY_HALT"):
                    led.admission().held_head()

    @each()
    def test_05_a_replica_rewound_behind_a_redesignation(self, led: Ledger) -> None:
        """Publication writes the older set too, so a replica that knows only that set reads ``RETIRED`` there; where
        it holds no statement, the retirement is not seen (disclosed)."""

        new = led.witnesses(led.cls, "b")
        led.admit(led.redesignation(new))
        led.admit(led.retirement())
        led.rewind(2)
        self.assertEqual(led.state(), "RETIRED")
        self.refused(led)
        for w in led.model["witnesses"]:
            led.drop(w["id"], qualification.RETIREMENT_FILE)
        self.assertEqual(led.state(), "ROLLBACK", "the older set holds the change's checkpoint and no statement")

class Recognized(Fixture):
    """C-RET's cases 6 to 12."""

    @each()
    def test_06_an_entry_of_its_own_at_the_retirements_position(self, led: Ledger) -> None:
        self.retired(led)
        led.rewind()
        led.append()
        self.assertEqual(led.state(), "RETIRED", "the chain's own entry there makes the statement no less genuine")
        self.refused(led)

    def test_07_nothing_read_shows_one(self) -> None:
        """The gate does not refuse, and the report says what was not seen: the witnesses that did not respond, and that
        a retirement cannot be excluded."""

        led = self.ledger("TEAM")
        led.hold(led.append(), "a0", "a1")
        led.rewind()
        led.silence("a2")
        admission = led.admission()
        fields, report = admission.reading(led.chain()).fields(self.trees)
        self.assertEqual(fields, admission.prepare_loss())
        shown = json.loads(report)
        self.assertEqual((shown["not_responding"], shown["retirement"]), (["a2"], NO_RETIREMENT_SHOWN))
        self.assertIn("does not exclude", shown["retirement"])
        self.assertEqual([(w["id"], w["kind"], w["location"], w["checkpoints"] and len(w["checkpoints"]))
                          for w in shown["witnesses"]],
                         [(w["id"], w["kind"], w["location"], n) for w, n in zip(led.model["witnesses"], (2, 2, None))])
        position = led.admit(led.loss())
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", position))
        self.assertIn(fields["report"], led.chain().entries[position].objects, "stored with the loss (F55)")

    @each()
    def test_08_only_the_chain_shows_it(self, led: Ledger) -> None:
        """An intact retired replica whose witnesses are empty or silent; another host's provisional retirement; and a
        suffix whose retirement only a checkpoint's commit leads to."""

        ids = [w["id"] for w in led.model["witnesses"]]
        self.retired(led)
        led.empty(*ids)
        self.assertNotEqual(led.state(), "RETIRED")
        self.refused_without_completion(led)
        led.silence(*ids)
        self.refused_without_completion(led)

        led = self.ledger(led.cls)
        led.append(led.retirement(), led.other)
        self.assertEqual((led.state(), led.statements()), ("QUALIFIED", []), "provisional, and another host's")
        self.refused(led)
        self.assertEqual(led.statements(), [], "this host completes no other host's entry")

        led = self.ledger(led.cls)
        lost = led.append(led.retirement())
        led.hold(lost, "a0")
        led.rewind()
        self.assertEqual(led.statements(), [])
        self.refused(led)

    def refused_without_completion(self, led: Ledger) -> None:
        with mock.patch.object(engine, "write_checkpoint", side_effect=OSError("lost")), \
                mock.patch.object(engine, "write_retirement", side_effect=OSError("lost")):
            self.refused(led)

    @each()
    def test_09_an_old_witness_returns_with_the_statement(self, led: Ledger) -> None:
        """After a case 7 recovery: every reader that reaches it reads ``RETIRED`` and ordinary Admission halts."""

        new = led.witnesses(led.cls, "b")
        ids = [w["id"] for w in led.model["witnesses"]]
        led.silence(*ids)
        position = led.admit(led.redesignation(new))
        self.assertEqual((led.state(), led.read().head), ("QUALIFIED", position))
        led.answer(*ids)
        write_retirement(led.at("a0"), self.signed(led))
        self.assertEqual(led.state(), "RETIRED")
        with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
            led.ordinary()
        self.refused(led)

    @each()
    def test_10_a_proposed_witness_set_holds_the_statement(self, led: Ledger) -> None:
        """The state check finds none; read at the trial, the proposed set does: refused before the append, the trial's
        own verdict recorded apart from the refusal."""

        new = led.witnesses(led.cls, "b")
        rec = led.redesignation(new)
        write_retirement(led.at("b0"), self.signed(led))
        before = led.ref
        self.assertEqual(led.state(), "QUALIFIED")
        with self.assertRaises(RetirementRefused) as why:
            led.admit(rec)
        self.assertEqual([e["witness"]["id"] for e in why.exception.evidence], ["b0"])
        self.assertEqual((why.exception.trial.state, why.exception.trial.head), ("QUALIFIED", 1))
        self.assertEqual(led.ref, before)

        # a loss that re-establishes the set reads the proposed set's witnesses too
        led = self.ledger(led.cls)
        new = led.witnesses(led.cls, "b")
        led.hold(led.append())
        led.rewind()
        rec = led.loss(witnesses=new)
        write_retirement(led.at("b0"), self.signed(led))
        with self.assertRaises(RetirementRefused) as why:
            led.admit(rec)
        self.assertIsNotNone(why.exception.trial)
        self.assertEqual(len(led.chain().entries), 1)
        with self.assertRaises(RetirementRefused):
            led.loss(witnesses=new)  # nor is one prepared once it shows

    def reused(self, cls: str) -> tuple[Ledger, WitnessSpec, WitnessSpec]:
        """A ledger whose second set reuses the identifier ``a0`` at another location: H1b admits no such change, but a
        chain that already carries one is still read."""

        led = self.ledger(cls)
        new = led.witnesses(cls, "b")
        moved = led.folders.pop(WitnessSpec(**new["witnesses"][0]))
        new["witnesses"][0] = {**new["witnesses"][0], "id": "a0"}
        later = WitnessSpec(**new["witnesses"][0])
        led.folders[later] = moved
        appended = led.append(record("WITNESS_SET_REDESIGNATION", target=None, actor=self.human(), fields={
            "witnesses": new, "continues_from": led.chain().entries[0].digest}))
        for folder in led.folders.values():
            write_checkpoint(led.witness(folder), appended.checkpoint)
        return led, WitnessSpec(**led.model["witnesses"][0]), later

    def test_11_one_identifier_names_two_locations(self) -> None:
        for cls in SHAPE:
            with self.subTest(cls=cls):
                led, earlier, later = self.reused(cls)
                self.assertEqual({w for w in lineage_witnesses(led.chain()) if w.id == "a0"}, {earlier, later})
                self.assertEqual((led.state(), led.read().head), ("QUALIFIED", 1))
                write_retirement(led.witness(led.folders[earlier]), self.signed(led))
                self.assertEqual(led.state(), "RETIRED")
                self.refused(led)

    @each()
    def test_12_no_chain_and_a_pinned_genesis(self, led: Ledger) -> None:
        led.read()
        pin = led.home.pinned(led.name)
        git(led.repository, "update-ref", "-d", ledger_ref(led.name))
        self.assertEqual(led.read().missing, ("no readable genesis",))
        write_retirement(led.at("a0"), self.signed(led))
        held = led.read()
        self.assertEqual(held.state, "RETIRED")
        shown = present(led.access(), self.trees)
        self.assertEqual((shown.state, shown.current, shown.head["label"]), ("RETIRED", False, "UNQUALIFIED"))
        self.assertEqual(shown.head["qualification"], "RETIRED", "every answer names the state")
        chain, reports, statements, mark, _ = qualified(led.access())
        self.assertEqual(currentness(chain, reports, statements, mark).state, "UNQUALIFIED",
                         "a consultation has the other ledger's digest only")
        for without, name in ((None, "no genesis is pinned"),
                              (replace(pin, keys={}, missing=("no key",)), "no key"),
                              (replace(pin, witnesses=(), missing=("no set",)), "no set")):
            with self.subTest(missing=name), mock.patch.object(HomeAccess, "pinned", lambda access: without):
                held = led.read()
                self.assertEqual((held.state, held.missing), ("UNQUALIFIED", ("no readable genesis", name)))

    def test_a_statement_signed_by_anyone_else_is_none(self) -> None:
        led = self.ledger()
        for statement in (self.signed(led, key=HostKey.generate()), self.signed(led, ledger_id="other"),
                          self.signed(led, kind="CHECKPOINT"), self.signed(led, position=0)):
            led.put("a0", qualification.RETIREMENT_FILE, json.dumps(statement.to_json()).encode())
            self.assertEqual(led.state(), "QUALIFIED", statement.body)
        self.assertEqual(led.ordinary(), 1)

    def test_two_hosts_complete_one_publication(self) -> None:
        """The same body under two genesis keys adds up; different bodies never do (review 749b37d N2)."""

        led = self.ledger("TEAM")
        self.kill(lambda: led.admit(led.retirement()), 0, "write_retirement")
        last, admission = led.chain().entries[-1], led.admission()
        ours, theirs, unknown = (retirement_statement(key, led.name, last)
                                 for key in (led.key, led.other, HostKey.generate()))
        self.assertEqual(ours.body, theirs.body)
        write_retirement(led.at("a0"), ours), write_retirement(led.at("a1"), unknown)
        self.assertFalse(admission._published_at_quorum(led.chain(), ours.body), "a stranger's signature is none")
        led.drop("a1", qualification.RETIREMENT_FILE)
        write_retirement(led.at("a1"), theirs)
        self.assertTrue(admission._published_at_quorum(led.chain(), ours.body))
        write_retirement(led.at("a2"), self.signed(led))
        self.assertFalse(admission._published_at_quorum(led.chain(), self.signed(led).body))


# -- HR11: what a crash interrupted ------------------------------------------------------------------------------------


class Restart(Fixture):
    def settled(self, led: Ledger, position: int) -> None:
        """One start completes the entry at ``position`` and appends nothing."""

        length = len(led.chain().entries)
        led.admission().held_head()
        held = led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", position, None))
        self.assertEqual(len(led.chain().entries), length)

    def held_back(self, led: Ledger, *, requests: bool = True) -> None:
        """No start completes the last entry, nor does a request of any recovery kind; each request is refused."""

        chain = led.chain()
        last = len(chain.entries) - 1
        holders, before = led.holders(last), led.ref
        with contextlib.suppress(AdmissionHalted):
            led.admission().held_head()
        self.assertEqual(led.holders(last), holders)
        self._made += 1
        asked = [(kind, lambda rec=rec: rec) for kind, rec in self.requests(led)] + [
            ("a new set", lambda: led.redesignation(led.witnesses(led.cls, f"n{self._made}-"))),
            ("loss", led.loss), ("resolution", led.resolution)]
        for kind, make in asked if requests else ():
            with self.subTest(request=kind), self.assertRaises((AdmissionHalted, EntryInvalid)):
                led.admit(make())
        self.assertEqual((led.holders(last), led.ref), (holders, before))

    def nothing_follows(self, led: Ledger) -> None:
        """No recovery record follows an unfinished one (Phase H HR21); stepping back from it is H1d-2's (HR25)."""

        before = led.ref
        for make in (led.loss, led.resolution, lambda: led.redesignation(led.witnesses(led.cls, "after"))):
            with self.assertRaisesRegex(AdmissionHalted, "nothing follows an unfinished recovery record"):
                make()
        self.assertEqual(led.ref, before)

    def interrupt(self, led: Ledger, kind: str, writes: int) -> int:
        """A record of ``kind`` admitted by the real gate and killed after ``writes`` checkpoints; its position."""

        if kind == "ordinary":
            rec, obs = led.register(), self.baseline
        elif kind == "redesignation":
            rec, obs = led.redesignation(led.witnesses(led.cls, "b")), None
        else:
            led.stray(*(["a0"] if kind == "resolution" else []))
            rec, obs = getattr(led, kind)(), None
        self.kill(lambda: led.admit(rec, obs=obs), writes)
        position = len(led.chain().entries) - 1
        self.assertEqual((position, len(led.holders(position))), (1, writes))
        return position


class OneLook(Restart):
    """HR12, "on anything read during the attempt" (the Codex review, B1; its recheck, R2-B1): a genuine statement that
    one look finds, and no other, refuses the attempt, whichever look it is, and whatever cannot be read after it. The
    looks are those before the first append or checkpoint of the last entry; a pin, a mark or a note may come earlier."""

    unread: type[Exception] = OSError  # what a request gives where no witness can be read and nothing shows a retirement

    def shown_at(self, led: Ledger, look: int | None, looks: list, failing: str = ""):
        """Admission's looks at the witnesses, each noted with the ref and the last entry's holders at that moment. In
        look number ``look`` the first witness asked holds a genuine statement; from the next ``failing`` on (``read``
        or ``look``) no witness can be read any more, or (``pin``) after that look neither can the pinned genesis."""

        ask, held, read = Admission._ask, FileWitness.statement, FileWitness.read
        pin, genuine, now = engine.AdmissionHome.pinned, self.signed(led), {"shown": None}

        def asked(admission, chain, witnesses, pin):
            witnesses = list(witnesses)
            now["look"] = len(looks) if witnesses else None
            found = ask(admission, chain, witnesses, pin)
            if witnesses:
                with mock.patch.object(FileWitness, "read", read):
                    looks.append(self.written(led))
                now["done"] = now["shown"] is not None
            return found

        def pinned(home, ledger_id):
            if failing == "pin" and now.get("done"):
                raise StateRefused("unreadable")
            return pin(home, ledger_id)

        def readable():
            if failing in ("read", "look") and now["shown"] is not None \
                    and (failing == "read" or now["look"] != now["shown"]):
                raise OSError(errno.EIO, "unreadable")

        def statement(witness, ledger_id):
            readable()
            if look is not None and now.get("look") == look and now["shown"] is None:
                now["shown"] = look
                return genuine
            return held(witness, ledger_id)

        def checkpoints(witness, ledger_id):
            readable()
            return read(witness, ledger_id)

        patched = contextlib.ExitStack()
        patched.enter_context(mock.patch.object(Admission, "_ask", asked))
        patched.enter_context(mock.patch.object(FileWitness, "statement", statement))
        patched.enter_context(mock.patch.object(FileWitness, "read", checkpoints))
        patched.enter_context(mock.patch.object(engine.AdmissionHome, "pinned", pinned))
        return patched

    def written(self, led: Ledger) -> tuple[str, list[str]]:
        return led.ref, led.holders(len(led.chain().entries) - 1)

    def every_look(self, led: Ledger, run, why: str = "RETIRED|retired", writes: bool = True) -> int:
        """``run`` with no statement anywhere, then with one at each look it made before its first append or checkpoint
        of the last entry."""

        start, looks = self.written(led), []
        kept = [(folder, shutil.copytree(folder, self.root / f"kept-{led.name}-{i}", symlinks=True))
                for i, folder in enumerate((led.home.root, *led.folders.values())) if folder.is_dir()]
        with self.shown_at(led, None, looks), contextlib.suppress(AdmissionHalted):
            run()
        self.assertEqual(self.written(led) != start, writes)
        before = looks.count(start)
        for look in range(before):
            for folder, copy in kept:
                shutil.rmtree(folder), shutil.copytree(copy, folder, symlinks=True)
            with self.subTest(look=look):
                with self.shown_at(led, look, []), self.assertRaisesRegex(AdmissionHalted, why):
                    run()
                self.assertEqual(self.written(led), start)
        return before

    @each()
    def test_every_kind_at_its_admission(self, led: Ledger) -> None:
        for kind in ("loss", "resolution", "redesignation", "retirement"):
            if led.cls == "LOCAL_TRUST" and kind == "resolution":
                continue
            with self.subTest(kind=kind):
                led = self.ledger(led.cls)
                if kind in ("loss", "resolution"):
                    led.stray(*(["a0"] if kind == "resolution" else []))
                rec = led.redesignation(led.witnesses(led.cls, "b")) if kind == "redesignation" else getattr(led, kind)()
                self.assertGreater(self.every_look(led, lambda: led.admit(rec)), 2)

    @each()
    def test_every_preparation(self, led: Ledger) -> None:
        led.stray()
        self.assertTrue(self.every_look(led, lambda: led.admission().prepare_loss(), writes=False))
        led = self.ledger(led.cls)
        new = led.witnesses(led.cls, "b")
        self.assertTrue(self.every_look(led, lambda: led.admission().prepare_redesignation(new), writes=False))

    @each()
    def test_every_read_that_fails_after_it(self, led: Ledger) -> None:
        """The refusal and its evidence stand when no witness can be read any more, from the next one asked or from the
        next look on, or when the pinned genesis cannot, with the trial's verdict once one was made; and so they do for
        the same instance afterwards, when the statement is gone. With no statement shown the failure stays one."""

        kinds = ("loss", "redesignation", "retirement", "prepared loss", "prepared redesignation",
                 *(["resolution"] if led.cls != "LOCAL_TRUST" else []))
        for kind in kinds:
            led = self.ledger(led.cls)
            name = kind.split()[-1]
            new = led.witnesses(led.cls, "b") if name == "redesignation" else None
            if name in ("loss", "resolution"):
                led.stray(*(["a0"] if name == "resolution" else []))
            led.read()
            if kind.startswith("prepared"):
                run = lambda a: a.prepare_redesignation(new) if new else a.prepare_loss()  # noqa: B023, E731
            else:
                rec = led.redesignation(new) if new else getattr(led, name)()
                run = lambda a: led.admit(rec, a)  # noqa: B023, E731
            start, trials = self.written(led), {"read": [], "look": [], "pin": []}
            for look in range(20):  # more than any request makes
                reached = None
                for failing in trials:
                    with self.subTest(kind=kind, look=look, failing=failing):
                        admission = led.admission()
                        with self.shown_at(led, look, [], failing), \
                                mock.patch.object(Admission, "commit", side_effect=Killed):
                            try:
                                run(admission)
                                reached = "end"
                            except Killed:
                                reached = "append"
                            except RetirementRefused as why:
                                self.assertIn("a0", [e["witness"]["id"] for e in why.evidence if "witness" in e])
                                trials[failing].append(why.trial)
                        self.assertEqual(self.written(led), start)
                        if reached is None:
                            with self.assertRaises(RetirementRefused):
                                run(admission)
                if reached is not None:
                    break
            with self.subTest(kind=kind):
                self.assertIsNotNone(reached, "a look was never refused, or never reached")
                self.assertGreaterEqual(look, 1 if kind.startswith("prepared") else 3)
                if not kind.startswith("prepared"):
                    self.assertIsNotNone(trials["read"][-1], "shown after the trial")
                    self.assertIsNone(trials["read"][0])
                    self.assertTrue(all(trials["look"][-2:] + trials["pin"][-2:]), "shown in the trial, or after it")
                with led.unreadable(), self.assertRaises(self.unread):
                    run(led.admission())
                self.assertEqual(self.written(led), start)

    @each()
    def test_a_statement_read_with_no_chain_at_all(self, led: Ledger) -> None:
        """The ledger's ref is gone, and the pinned genesis's keys still show the statement: it is what refuses, beside
        a chain that can no longer be read too. Without one the refusal names the missing genesis."""

        led.read()
        sign = lambda r: sshsig(self.private, led.admission().lifecycle_message(r))  # noqa: E731
        requests = [*((k, lambda a, r=r, s=sign(r): a.admit_lifecycle(r, s, None)) for k, r in self.requests(led)),
                    ("prepared loss", lambda a: a.prepare_loss()),
                    ("prepared redesignation", lambda a: a.prepare_redesignation(led.model))]
        git(led.repository, "update-ref", "-d", ledger_ref(led.name))
        for kind, run in requests:
            with self.subTest(kind=kind), self.assertRaisesRegex(AdmissionHalted, "no readable genesis"):
                run(led.admission())
        write_retirement(led.at("a0"), self.signed(led))
        for kind, run in requests:
            admission = led.admission()
            self.assertEqual(admission.qualification(led.chain()).state, "RETIRED")
            with self.subTest(kind=kind), self.assertRaises(RetirementRefused) as why:
                run(admission)
            self.assertEqual([e["witness"]["id"] for e in why.exception.evidence], ["a0"])
            self.assertRegex(str(why.exception.__cause__), "no readable genesis")
            with self.subTest(kind=kind, chain="unreadable"), self.assertRaises(RetirementRefused), \
                    mock.patch.object(engine, "read_chain", side_effect=OSError(errno.EIO, "unreadable")):
                run(admission)

    @each()
    def test_a_retirement_in_the_chain_itself_when_no_witness_can_be_read(self, led: Ledger) -> None:
        led.read()
        requests = self.requests(led)
        retired = led.append(led.retirement())
        for kind, run in (*((k, lambda a, r=r: led.admit(r, a)) for k, r in requests),
                          ("prepared", lambda a: a.prepare_loss())):
            with self.subTest(kind=kind), led.unreadable(), self.assertRaises(RetirementRefused) as why:
                run(led.admission())
            self.assertEqual([e.get("digest") for e in why.exception.evidence], [retired.digest])
            self.assertEqual(led.ref, retired.commit)

    @each()
    def test_every_completion_of_a_record(self, led: Ledger) -> None:
        """An interrupted loss or resolution (HR11's case 3) and an interrupted retirement (case 2, where the statement
        names another one), at the next start."""

        for kind in ("loss", "resolution", "retirement"):
            if led.cls == "LOCAL_TRUST" and kind == "resolution":
                continue
            with self.subTest(kind=kind):
                led = self.ledger(led.cls)
                if kind == "retirement":
                    self.kill(lambda: led.admit(led.retirement()), 0)
                else:
                    self.interrupt(led, kind, 0)
                self.assertGreater(self.every_look(led, lambda: led.admission().held_head(), ""), 2)

    @each()
    def test_every_completion_of_a_provisional_entry(self, led: Ledger) -> None:
        """HR11's case 1; a resolution is provisional once the head it abandons is silent."""

        for kind in ("ordinary", "redesignation", "resolution"):
            if led.cls == "LOCAL_TRUST" and kind == "resolution":
                continue
            with self.subTest(kind=kind):
                led = self.ledger(led.cls)
                self.interrupt(led, kind, 0)
                if kind == "resolution":
                    led.silence("a0")
                self.assertIsNotNone(led.read().provisional)
                self.assertGreater(self.every_look(led, lambda: led.admission().held_head(), ""), 1)

    def test_a_retirement_nobody_admitted_stops_no_provisional_entry(self) -> None:
        """An old witness returns with a chain that holds one: recovery is closed (C-RET), ordinary work goes on. A change
        of witness set is not completed while it shows (Phase H HR21), and is once it does not."""

        for kind in ("ordinary", "redesignation", "resolution"):
            with self.subTest(kind=kind):
                led = self.ledger("TEAM")
                led.read()
                led.hold(led.append(led.retirement()), "a0")
                led.rewind()
                led.silence("a0")
                led.admit(led.redesignation(led.witnesses("TEAM", "b")))
                led.read()
                if kind == "resolution":
                    led.stray("b0")
                rec = led.redesignation(led.witnesses("TEAM", "c")) if kind == "redesignation" else \
                    led.resolution() if kind == "resolution" else led.register()
                self.kill(lambda: led.admit(rec, obs=self.baseline if kind == "ordinary" else None), 0)
                if kind == "resolution":
                    led.silence("b0")
                led.answer("a0")
                last = len(led.chain().entries) - 1
                self.assertEqual(led.read().provisional, last)
                if kind == "redesignation":
                    self.held_back(led)
                    led.silence("a0")
                    self.settled(led, last)
                    continue
                self.assertEqual(led.ordinary(), last + 1)
                with self.assertRaises(RetirementRefused):
                    led.admission().prepare_loss()

    def test_a_retirement_an_admitted_loss_abandons_stops_the_next_record(self) -> None:
        """Its commit was missing when both records were judged and is back at the next start (HR11's case 3)."""

        led = self.ledger("TEAM")
        led.read()
        lost, real = led.append(led.retirement()), engine.read_chain
        led.hold(lost, "a0")
        led.rewind()

        def missing(repository, ledger_id, commit=None, **kw):
            if commit == lost.commit:
                raise ChainRejected("missing")
            return real(repository, ledger_id, commit, **kw) if commit else real(repository, ledger_id, **kw)

        with mock.patch.object(engine, "read_chain", missing):
            led.admit(led.loss())
            led.stray("a1")
            self.kill(lambda: led.admit(led.resolution()), 0)
            admission = led.admission()
            chain, held, _ = admission._settled()
            self.assertEqual(admission._completable(chain, held).position, 2, "nothing else holds it back")
        admission = led.admission()
        chain, held, _ = admission._settled()
        self.assertIsNone(admission._completable(chain, held))

    def test_a_statement_read_beside_another_genesis(self) -> None:
        """It counts by the pinned genesis's keys, as the state does, and is kept or dropped with the state."""

        for genuine in (True, False):
            with self.subTest(genuine=genuine):
                led = self.ledger("TEAM")
                led.read()
                new = led.witnesses("TEAM", "b")
                admission, right, other = led.admission(), led.ref, HostKey.generate()
                body = json.loads(json.dumps({k: v for k, v in led.genesis.items() if k != "id"}))
                body["fields"]["trust_roots"]["admission_keys"] = [{"id": other.key_id, "public_key": other.public_hex}]
                foreign = approve(with_id({**body, "provenance": None}), self.private)
                led.move(append_entry(led.repository, entry(led.name, 0, None, other, lifecycle=foreign), other,
                                      right).commit)
                write_retirement(led.at("a0"), self.signed(led, key=led.key if genuine else other))
                self.assertEqual(admission.qualification(led.chain()).state, "RETIRED" if genuine else "UNQUALIFIED")
                led.move(right)
                led.drop("a0", qualification.RETIREMENT_FILE)
                rec = led.redesignation(new)
                if genuine:
                    self.assertRaises(RetirementRefused, led.admit, rec, admission)
                else:
                    led.admit(rec, admission)
                self.assertEqual(led.ref == right, genuine)

    def test_a_retirement_only_a_side_chain_shows_at_one_look(self) -> None:
        """The chain read through one checkpoint shows it at the first look; then its witness is silent."""

        led = self.ledger("TEAM")
        led.read()
        led.hold(led.append(led.retirement()), "a0")
        led.rewind()
        admission = led.admission()
        admission.reading(led.chain())
        self.assertTrue(admission._retirement)
        led.silence("a0")
        self.assertEqual(led.state(), "QUALIFIED", "nothing read now shows it")
        for kind, rec in self.requests(led):
            with self.subTest(kind=kind), self.assertRaises(RetirementRefused):
                led.admit(rec, admission)


class Interrupted(Restart):
    @each()
    def test_every_kind_completes_after_none_or_one_of_its_checkpoints(self, led: Ledger) -> None:
        for kind in ("ordinary", "loss", "resolution", "redesignation"):
            for writes in (0, 1):
                if led.cls == "LOCAL_TRUST" and (kind == "resolution" or writes and kind != "redesignation"):
                    continue  # one witness: its only copy admits, so nothing held there was never admitted
                with self.subTest(kind=kind, writes=writes):
                    led = self.ledger(led.cls)
                    position = self.interrupt(led, kind, writes)
                    if writes and kind == "ordinary":
                        self.assertEqual((led.state(), led.holders(position)), ("UNQUALIFIED", ["a0"]))
                    self.settled(led, position)
                    if writes and kind == "ordinary":  # every witness that answers holds it then (H4R1; SD-432)
                        self.assertEqual(led.holders(position), [w["id"] for w in led.model["witnesses"]])
                    self.assertEqual(led.ordinary(), 2, "ordinary work goes on")

    @each()
    def test_an_admitted_loss_whose_witnesses_are_emptied_stays_unheld(self, led: Ledger) -> None:
        """The mark is at it: a lost witness, which the human gate decides. A root that is gone, or there without the
        ledger's folder, does not answer, and no write makes either (H3R8)."""

        led.stray()
        position = led.admit(led.loss())
        for w in led.model["witnesses"]:
            shutil.rmtree(led.at(w["id"]).root)
            if led.cls != "LOCAL_TRUST":
                led.at(w["id"]).root.mkdir()
        self.assertEqual(led.state(), "UNQUALIFIED")
        with self.assertRaises(AdmissionHalted):
            led.admission().held_head()
        self.assertEqual((led.holders(position), led.state()), ([], "UNQUALIFIED"))
        led.forget_mark()
        with self.assertRaises(AdmissionHalted):
            led.admission().held_head()
        self.assertEqual(led.state(), "UNQUALIFIED")
        # folders that list as empty hold nothing: nothing shows it was ever admitted, and what is read still allows it
        for w in led.model["witnesses"]:
            led.made(led.cls, led.at(w["id"]).root)
        self.settled(led, position)

    @each()
    def test_a_witness_holding_another_file_is_one_not_written(self, led: Ledger) -> None:
        """The first witness asked holds other bytes under the interrupted entry's own checkpoint name. The others are
        written, and with too few of them the ledger stays as it reads; either way each request is judged (HR11)."""

        for kind in ("ordinary", "loss", "resolution", "retirement"):
            if led.cls == "LOCAL_TRUST" and kind == "resolution":
                continue
            with self.subTest(kind=kind):
                led = self.ledger(led.cls)
                if kind == "retirement":
                    self.kill(lambda: led.admit(led.retirement()), 0)
                else:
                    self.interrupt(led, kind, 0)
                digest = led.chain().entries[1].digest.removeprefix("sha256:")
                led.put("a0", f"{1:012d}-{digest}.json", b"{}")
                before, others = led.ref, [w["id"] for w in led.model["witnesses"]][1:]
                retires = others and kind != "retirement"  # the completed ledger is whole, and may be retired
                for request, rec in self.requests(led):
                    if retires and request == "LINEAGE_RETIREMENT":
                        continue
                    with self.subTest(request=request), self.assertRaises((AdmissionHalted, EntryInvalid)):
                        led.admit(rec)
                self.assertEqual((led.ref, led.holders(1)), (before, others))
                if kind == "retirement":
                    self.assertEqual(led.state(), "RETIRED" if others else "QUALIFIED")
                    self.assertEqual(led.statements(), ["a0", *others] if others else [])
                elif others:
                    self.settled(led, 1)
                    self.assertEqual(led.admit(led.retirement()), 2)
                else:
                    with self.assertRaises(AdmissionHalted):
                        led.admission().held_head()

    @each()
    def test_a_loss_that_changes_the_witness_set_is_completed(self, led: Ledger) -> None:
        """While the head it abandons still shows and the ledger reads ``FORK`` (Phase H HR21)."""

        for writes in (0,) if led.cls == "LOCAL_TRUST" else (0, 1):
            with self.subTest(writes=writes):
                led = self.ledger(led.cls)
                led.stray()
                rec = led.loss(witnesses=led.witnesses(led.cls, "b"))
                self.kill(lambda: led.admit(rec), writes)
                self.assertEqual((led.state(), len(led.holders(1))), ("FORK", writes))
                self.settled(led, 1)

    @each(*QUORUMS)
    def test_a_head_the_mark_names_takes_a_loss(self, led: Ledger) -> None:
        """One witness holds it, which alone would prove it never admitted; the mark says this host saw it admitted."""

        led.read()
        x = led.stray("a0")
        plant_mark(led.home.high_water(led.name), x.position, x.digest)
        rec, before = led.resolution(), led.ref
        self.assertEqual([(a["digest"], a["status"]) for a in rec["fields"]["abandoned"]],
                         [(x.digest, "POSSIBLY_ADMITTED")])
        with self.assertRaisesRegex(EntryInvalid, "only by a LEDGER_LOSS"):
            led.admit(rec)
        self.assertEqual(led.ref, before)
        self.assertEqual(led.admit(led.loss()), 1)

    @each(*QUORUMS)
    def test_a_resolution_whose_head_proves_admitted_later_takes_a_loss(self, led: Ledger) -> None:
        x = led.stray("a0")
        self.kill(lambda: led.admit(led.resolution()), 0)
        led.hold(x)
        self.held_back(led)
        reading = led.admission().reading(led.chain())
        self.assertEqual(reading.named, [{"position": 1, "digest": x.digest, "status": "KNOWN_ADMITTED"}],
                         "a record nobody admitted hides nothing (F-H-3)")
        self.nothing_follows(led)

    @each(*QUORUMS)
    def test_no_single_write_leaves_both_sides_current(self, led: Ledger) -> None:
        for kind in ("loss", "resolution"):
            for writes in range(SHAPE[led.cls][0]):
                with self.subTest(kind=kind, writes=writes):
                    led = self.ledger(led.cls)
                    x = led.stray(*(["a0"] if kind == "resolution" else []))
                    rec = getattr(led, kind)()
                    self.kill(lambda: led.admit(rec), writes)
                    side = read_chain(led.repository, led.name, x.commit)

                    def current(chain) -> bool:
                        reports, statements = led.access().witness_reports(lineage_witnesses(chain))
                        return currentness(chain, reports, statements).current

                    self.assertFalse(current(side) and current(led.chain()))
                    self.settled(led, 1)
                    self.assertEqual((current(side), current(led.chain())), (False, True))

    @each(*QUORUMS)
    def test_which_abandonments_count(self, led: Ledger) -> None:
        """An admitted resolution whose witnesses are later lost still counts by the mark; without it, nothing shows it
        admitted, its heads come back into evidence, and nothing follows it."""

        led.stray("a0")
        led.admit(led.resolution())
        led.silence(*(w["id"] for w in led.model["witnesses"][1:]))
        self.assertEqual(led.state(), "UNQUALIFIED")
        mark = led.home.high_water(led.name).path.read_bytes()
        led.forget_mark()
        new = led.witnesses(led.cls, "b")
        self.nothing_follows(led)
        self.assertEqual(len(led.admission().reading(led.chain()).named), 1)
        led.home.high_water(led.name).path.write_bytes(mark)
        self.assertEqual(led.admission().reading(led.chain()).named, [])
        self.settled(led, led.admit(led.redesignation(new)))

    @each(*QUORUMS)
    def test_a_named_head_whose_only_witness_is_lost(self, led: Ledger) -> None:
        """This gate judged it, and nothing speaks against that now (``k6``): its note completes it, nothing else."""

        for first in ("QUALIFIED", "ROLLBACK"):  # the state of this home's first start
            for noted in (True, False):
                with self.subTest(first=first, noted=noted):
                    led = self.ledger(led.cls)
                    if first == "QUALIFIED":
                        led.read()
                    led.stray("a0")
                    if first == "ROLLBACK":
                        self.assertNotEqual(led.state(), "QUALIFIED")
                    self.kill(lambda: led.admit(led.resolution()), 0)
                    led.silence("a0")
                    self.assertEqual((led.read().state, led.read().provisional), ("QUALIFIED", 1))
                    (note,) = led.notes()
                    if noted:
                        self.settled(led, 1)
                    else:
                        for data in (None, b"{}", note.read_bytes().replace(b"NEVER", b"never")):
                            note.unlink() if data is None else note.write_bytes(data)
                            self.held_back(led)

    def test_a_note_belongs_to_one_place_in_the_chain(self) -> None:
        """The same record after another entry is not the one this gate judged."""

        led = self.ledger("TEAM")
        x = led.stray("a0")
        rec = led.resolution()
        self.kill(lambda: led.admit(rec), 0)
        led.rewind()
        led.append()
        led.append(rec)
        self.assertEqual(x.position, 1)
        self.assertFalse(led.admission()._was_judged(led.chain().entries[-1]))

    def test_a_resolution_that_cannot_be_noted_is_not_appended(self) -> None:
        led = self.ledger("TEAM")
        led.stray("a0")
        rec, before = led.resolution(), led.ref
        with mock.patch.object(engine, "publish_private", side_effect=OSError(28, "No space left")), \
                self.assertRaisesRegex(AdmissionHalted, "cannot be noted"):
            led.admit(rec)
        self.assertEqual(led.ref, before)
        led.admit(rec)
        self.settled(led, 1)


class Judged(Restart):
    """Which resolutions may be completed, and the counts behind that."""

    # -- one an older gate judged, by position alone (F-H-6; R26-2, R27-B1)

    def replaced(self, led: Ledger, x_held: bool = True):
        """The old set admitted ``x``; it was silent when a change to a new set was admitted, on a replica that had
        lost ``x`` and its mark."""

        x = led.stray(*([] if x_held else ["a0"]))
        led.forget_mark()
        ids = [w["id"] for w in led.model["witnesses"]]
        led.silence(*ids)
        self.assertEqual(led.admit(led.redesignation(led.witnesses(led.cls, "b"))), 1)
        return x, ids

    @each(*QUORUMS)
    def test_silence_never_completes_an_older_resolution(self, led: Ledger) -> None:
        x, ids = self.replaced(led)
        led.append(led.resolving(x))
        self.held_back(led)  # the old set is silent
        led.answer(*ids)
        self.held_back(led, requests=False)
        led.silence(*ids)
        self.held_back(led)

    @each(*QUORUMS)
    def test_nor_beside_another_head_that_still_shows(self, led: Ledger) -> None:
        """``k4``: through HR11's case 3."""

        x, _ = self.replaced(led)
        z = led.append()
        led.hold(z, "b0")
        led.rewind()
        led.append(led.resolving(x, z))
        self.assertNotEqual(led.state(), "QUALIFIED")
        self.held_back(led, requests=False)
        # nor does a record after it settle it unseen: what is read still names the head, and unproved
        self.assertEqual({(n["digest"], n["status"]) for n in led.admission().reading(led.chain()).named},
                         {(x.digest, "POSSIBLY_ADMITTED"), (z.digest, "PROVED_NEVER_ADMITTED")})
        self.nothing_follows(led)
        with self.assertRaises((AdmissionHalted, EntryInvalid)):
            led.admit(led.resolving(z))

    @each(*QUORUMS)
    def test_nor_in_a_home_older_than_the_change(self, led: Ledger) -> None:
        """``k5``: the chain cannot show the change, so its heads are proved by nothing here."""

        led.read()
        saved = led.home.root.with_name(f"older-home-{led.name}")
        shutil.copytree(led.home.root, saved, dirs_exist_ok=True)
        change = led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        r, y = led.chain().entries[change], led.append()
        led.hold(y, *(w["id"] for w in in_force(led.chain()).to_json()["witnesses"]))
        shutil.rmtree(led.home.root)
        shutil.copytree(saved, led.home.root)
        self.assertEqual(len(led.chain().entries), 1)
        led.append(led.resolving(r, y))
        led.silence("a0")
        self.held_back(led, requests=False)

    @each(*QUORUMS)
    def test_a_resolution_under_an_admitted_change(self, led: Ledger) -> None:
        """An old witness returning with a stray head does not stop the resolution of another one."""

        led.stray("a0")
        led.silence("a0")
        led.forget_mark()
        self.assertEqual(led.admit(led.redesignation(led.witnesses(led.cls, "b"))), 1)
        led.stray("b0")
        self.kill(lambda: led.admit(led.resolution()), 0)
        led.answer("a0"), led.silence("b0")
        self.assertEqual((led.read().state, led.read().provisional), ("QUALIFIED", 2))
        self.settled(led, 2)

    @each(*QUORUMS)
    def test_a_head_first_seen_after_the_crash_needs_a_new_record(self, led: Ledger) -> None:
        """While a named head still shows, the interrupted record must name every head in evidence (case 3)."""

        x = led.stray("a0")
        self.kill(lambda: led.admit(led.resolution()), 0)
        tip = led.rewind()
        z = led.append()
        led.hold(z, "a0")
        led.move(tip)
        self.held_back(led)
        self.assertEqual({n["digest"] for n in led.admission().reading(led.chain()).named}, {x.digest, z.digest})
        self.nothing_follows(led)

    # -- entries nobody holds

    @each(*QUORUMS)
    def test_a_record_over_an_unheld_entry_completes_at_one_start(self, led: Ledger) -> None:
        for kind in ("loss", "resolution"):
            with self.subTest(kind=kind):
                led = self.ledger(led.cls)
                led.stray(*(["a0"] if kind == "resolution" else []))
                led.append(None, led.other)  # another host's, which this one does not complete
                self.kill(lambda: led.admit(getattr(led, kind)()), 0)
                self.assertEqual(led.holders(2), [])
                self.settled(led, 2)

    @each()
    def test_a_change_over_an_unheld_entry_completes(self, led: Ledger) -> None:
        """Only the last entry is written: admitted, it settles the one beneath it (Phase H HR21)."""

        for writes in (0, 1):
            with self.subTest(writes=writes):
                led = self.ledger(led.cls)
                led.append()
                change = led.append(led.changing(led.witnesses(led.cls, "b")))
                if writes:
                    led.hold(change, "a0")
                self.settled(led, 2)
                self.assertEqual(led.holders(1), [])

    def test_another_hosts_entry_is_not_completed(self) -> None:
        """It stands in no one's way: a witness-set change is admitted over it and settles both (§22.4)."""

        led = self.ledger("TEAM")
        led.append(None, led.other)
        self.held_back(led, requests=False)
        self.assertEqual(led.admit(led.redesignation(led.witnesses("TEAM", "b"))), 2)
        self.settled(led, 2)

    # -- the counts behind these (HR13 *Statuses*)

    @each(*QUORUMS)
    def test_a_head_of_a_silent_older_set_is_possibly_admitted(self, led: Ledger) -> None:
        """One relayed copy at the new set proves nothing, with the head's bytes here and without them."""

        x, ids = self.replaced(led)
        write_checkpoint(led.at("b0"), x.checkpoint)
        for bytes_here in (True, False):
            with self.subTest(bytes_here=bytes_here):
                if not bytes_here:
                    git(led.repository, "reflog", "expire", "--expire=now", "--all")
                    git(led.repository, "prune", "--expire=now")
                reading = led.admission().reading(led.chain())
                self.assertEqual(len(reading.sides), bytes_here)
                self.assertEqual(reading.status(x.position, x.digest), "POSSIBLY_ADMITTED")
                with self.assertRaises((AdmissionHalted, EntryInvalid)):
                    led.admit(led.resolution())
        led.append(led.resolving(x))
        self.held_back(led, requests=False)

    @each(*QUORUMS)
    def test_a_head_of_a_set_no_chain_at_hand_declares(self, led: Ledger) -> None:
        """An older copy of the home restored, mark included; one copy of a later head, relayed to the first set."""

        led.read()
        saved = led.home.root.with_name(f"older-home-{led.name}")
        shutil.copytree(led.home.root, saved, dirs_exist_ok=True)
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        y = led.append()
        led.hold(y, "a0", *(w["id"] for w in in_force(led.chain()).to_json()["witnesses"]))
        shutil.rmtree(led.home.root)
        shutil.copytree(saved, led.home.root)
        self.assertEqual(led.admission().reading(led.chain()).status(y.position, y.digest), "POSSIBLY_ADMITTED")
        with self.assertRaisesRegex(AdmissionHalted, "changes no witness set, and the chain's own is not in force"):
            led.admit(led.resolution())

    @each(*QUORUMS)
    def test_a_head_the_older_set_admitted_takes_a_loss(self, led: Ledger) -> None:
        """It returns after an admitted change, and reaches past the chain: never a resolution."""

        first = led.append()
        led.hold(first)
        x = led.append()
        led.hold(x)
        led.rewind(2)
        led.forget_mark()
        ids = [w["id"] for w in led.model["witnesses"]]
        led.silence(*ids)
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        write_checkpoint(led.at("b0"), x.checkpoint)
        led.answer(*ids)
        reading = led.admission().reading(led.chain())
        self.assertEqual({(n["digest"], n["status"]) for n in reading.named},
                         {(h.digest, "KNOWN_ADMITTED") for h in (first, x)})
        with self.assertRaises(EntryInvalid):
            led.admit(led.resolution())
        self.settled(led, led.admit(led.loss()))


class CorruptEntry(l7c.Corrupt):
    """R116's fixture: a verified, witnessed entry that is corrupt. Nothing after it is completed (HR11)."""

    def test_no_kind_is_completed(self) -> None:
        (self.root / "w2" / "demo").mkdir(parents=True)
        for kind in ("KEY_LIFECYCLE", "WITNESS_SET_REDESIGNATION", "LINEAGE_RETIREMENT", "LEDGER_LOSS",
                     "FORK_RESOLUTION"):
            with self.subTest(kind=kind):
                before = self.ref_of()
                fields = {"KEY_LIFECYCLE": {"action": "REGISTER", "key": self.issuer_at(kind).trust_root()},
                          "WITNESS_SET_REDESIGNATION": {"witnesses": {**self.model(), "witnesses": [
                              {"id": "w2", "kind": "FILE", "location": str(self.root / "w2")}]},
                              "continues_from": self.entries()[-1].digest},
                          "LINEAGE_RETIREMENT": {"successor": SUCCESSOR}}.get(kind) or {
                              "abandoned": [{"position": 99, "digest": NOWHERE, "status": "PROVED_NEVER_ADMITTED"}],
                              **({} if kind == "FORK_RESOLUTION" else {
                                  "retained": {"position": 0, "digest": NOWHERE}, "report": NOWHERE,
                                  "controls": {"witnesses": self.model(), "trust_roots": {}, "ruleset": {}}})}
                body = entry("demo", 0, None, host_key(self.home, "demo"), obs=self.stray
                             if kind == "KEY_LIFECYCLE" else None,
                             lifecycle=record(kind, target=None, actor=self.human(), fields=fields))
                last = self.entries()[-1]
                body.update(position=last.position + 1, prev=last.digest)
                appended = append_entry(self.ledger, body, host_key(self.home, "demo"), last.commit)
                try:
                    held = len(FileWitness(self.home.witness_root).read("demo"))
                    plain = Admission(self.home, "demo", self.trees, ancestry=self.ancestry, product=self.product)
                    if kind == "FORK_RESOLUTION":
                        plain._note(body["lifecycle"], last.digest)  # judged by this gate
                    chain, state, _ = plain._settled()
                    self.assertIsNone(plain._completable(chain, state))
                    with mock.patch.object(Admission, "_corrupt", return_value=False):
                        self.assertEqual(plain._completable(chain, state).digest, appended.digest, "the only reason")
                    with contextlib.suppress(AdmissionHalted):
                        plain.held_head()
                    self.assertEqual(len(FileWitness(self.home.witness_root).read("demo")), held)
                finally:
                    git(self.ledger, "update-ref", ledger_ref("demo"), before)

    def ref_of(self) -> str:
        return git(self.ledger, "rev-parse", ledger_ref("demo"))

    def model(self) -> dict:
        return self.entries()[0].lifecycle["fields"]["witnesses"]


for _name in [n for n in dir(l7c.Corrupt) if n.startswith("test_")]:
    setattr(CorruptEntry, _name, None)  # step L7c's own tests run in their module


# -- HR16: an open witness-set change ----------------------------------------------------------------------------------


class OpenChange(Fixture):
    @each()
    def test_no_loss_and_no_resolution_is_judged_on_one(self, led: Ledger) -> None:
        """The old set is back and holds a later head."""

        y = led.stray()
        ids = [w["id"] for w in led.model["witnesses"]]
        led.forget_mark(), led.silence(*ids)
        self.kill(lambda: led.admit(led.redesignation(led.witnesses(led.cls, "b"))), 0)
        led.answer(*ids)
        self.assertEqual(led.admission().reading(led.chain()).unfinished.position, 1)
        before = led.ref
        with self.assertRaisesRegex(AdmissionHalted, "follows an unfinished recovery record.*step back"):
            led.admission().prepare_loss()
        for kind, rec in self.requests(led):
            if kind in ("LEDGER_LOSS", "FORK_RESOLUTION"):
                with self.subTest(kind=kind), self.assertRaisesRegex(AdmissionHalted, "step back|reading F50"):
                    led.admit(rec)
        self.assertEqual((led.ref, y.position), (before, 1))

    @each(*QUORUMS)
    def test_a_resolution_nobody_admitted_hides_no_head_there(self, led: Ledger) -> None:
        """Nor from a further redesignation: one over an open change is refused while a head the resolution names is in
        evidence, with this host's mark and without it."""

        for marked in (True, False):
            with self.subTest(marked=marked):
                led = self.ledger(led.cls)
                led.read()
                x = led.stray("a0")
                self.kill(lambda: led.admit(led.resolution()), 0)
                led.append(led.changing(led.witnesses(led.cls, "b")))
                led.hold(x)
                if not marked:
                    led.forget_mark()
                before = led.ref
                reading = led.admission().reading(led.chain())
                self.assertFalse(reading.shown(2))
                self.assertEqual([n["digest"] for n in reading.named], [x.digest])
                with self.assertRaises((AdmissionHalted, EntryInvalid)):
                    led.admit(led.redesignation(led.witnesses(led.cls, "c")))
                self.assertEqual((led.ref, led.holders(1), led.holders(2)), (before, [], []))


# -- HR10: the pinned genesis -----------------------------------------------------------------------------------------


class Pinned(Fixture):
    def pin(self, led: Ledger) -> Path:
        return led.home.root / "state" / led.name / "genesis.json"

    def test_a_genesis_pins_its_entry_before_its_first_mark(self) -> None:
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        real, order = qualification.publish_private, []

        def publish(path, data):
            order.append(path.name)
            return real(path, data)

        with mock.patch.object(qualification, "publish_private", publish):
            admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertEqual(order, ["genesis.json", "high-water.json"])
        pin = self.home.pinned("demo")
        first = read_chain(admitted.repository, "demo").entries[0]
        self.assertEqual((pin.digest, pin.missing), (first.digest, ()))
        self.assertEqual([w.location for w in pin.witnesses], [str(self.home.witness_root)])
        self.assertEqual(set(pin.keys), {host_key(self.home, "demo").key_id})

    def test_a_pin_without_its_ledger_refuses_a_second_genesis(self) -> None:
        led = self.ledger(name="demo")
        led.read()
        shutil.rmtree(led.repository), led.home.high_water("demo").path.unlink()
        self.assertRegex(prepare_genesis(self.spec(), self.home, self.trees).problems[0], "already pins a genesis")
        pin = self.pin(led).read_bytes()
        self.pin(led).unlink()  # as when it was prepared: the preparation looks too (Phase H H7R1)
        led.home.witness_directory("demo").mkdir(parents=True)  # and its folder there (H3R8)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.pin(led).write_bytes(pin)
        with self.assertRaisesRegex(GenesisRefused, "already pins a genesis"):
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertFalse(led.repository.exists())

    def test_any_qualified_reader_repairs_a_missing_pin_and_none_replaces_one(self) -> None:
        for reader in ("interface", "admission"):
            with self.subTest(reader=reader):
                led = self.ledger()
                read = led.read if reader == "interface" else lambda: led.admission().held_head()
                read()
                written, mark = self.pin(led).read_bytes(), led.home.high_water(led.name).get()
                self.pin(led).unlink()
                read()  # the mark does not move
                self.assertEqual((self.pin(led).read_bytes(), led.home.high_water(led.name).get()), (written, mark))
                written = self.pin(led).stat()
                led.ordinary(), read()
                again = self.pin(led).stat()
                self.assertEqual((again.st_ino, again.st_mtime_ns), (written.st_ino, written.st_mtime_ns), "once")

    def test_a_pin_written_meanwhile_is_kept(self) -> None:
        """Another reader pins between this one's look and the lock: asked again under it, nothing is replaced."""

        led, real = self.ledger(), qualification.HighWaterStore.advance

        def beaten(store, *args, **kw):
            self.pin(led).parent.mkdir(parents=True, exist_ok=True)
            self.pin(led).write_bytes(b"another reader's")
            return real(store, *args, **kw)

        with mock.patch.object(qualification.HighWaterStore, "advance", beaten):
            led.read()
        self.assertEqual(self.pin(led).read_bytes(), b"another reader's")

    def test_a_ledger_that_moved_since_it_was_read_pins_nothing(self) -> None:
        """Also where the mark is already at the head that qualified."""

        led = self.ledger()
        held, mark, chain = led.read(), led.home.high_water(led.name).get(), led.chain()
        self.assertEqual((mark.position, mark.entry_digest), (held.head, held.head_digest))
        self.pin(led).unlink()
        led.append()
        self.assertFalse(led.home.settle(led.name, chain, mark, held))
        self.assertFalse(self.pin(led).exists())

    def test_only_a_qualified_reading_pins(self) -> None:
        led = self.ledger("TEAM")
        led.silence("a0", "a1")
        self.assertEqual(led.state(), "UNQUALIFIED")
        self.assertFalse(self.pin(led).exists())

    def test_a_pin_that_cannot_be_written_presents_nothing(self) -> None:
        led = self.ledger()
        with mock.patch.object(qualification, "publish_private", side_effect=OSError(28, "No space left")), \
                self.assertRaisesRegex(StateRefused, "cannot be pinned"):
            led.read()
        self.assertIsNone(led.home.high_water(led.name).get(), "the mark is not written before the pin")

    def swapped(self, led: Ledger) -> str:
        """The same ledger id with another genesis, held by the same witness."""

        body = {**self.led_genesis(led)}
        appended = append_entry(led.repository, entry(led.name, 0, None, led.key, lifecycle=body), led.key, led.ref)
        led.move(appended.commit)
        led.empty("a0")
        led.hold(appended)
        return appended.digest

    def led_genesis(self, led: Ledger) -> dict:
        other = {k: v for k, v in led.genesis.items() if k != "id"}
        return approve(with_id({**other, "fields": {**other["fields"], "project": "another"}}), self.private)

    def test_a_ledger_with_another_genesis_is_no_chain_of_this_one(self) -> None:
        led = self.ledger()
        led.read()
        pin = led.home.pinned(led.name).digest
        other = self.swapped(led)
        led.home.high_water(led.name).path.unlink()  # the mark is gone too: the pin alone shows it
        chain, *_, held = qualified(led.access())
        self.assertEqual((held.state, chain.entries), ("UNQUALIFIED", ()))
        self.assertEqual(held.missing, (f"the chain read begins with {other}, not with the pinned genesis {pin}",))
        shown = present(led.access(), self.trees)
        self.assertEqual((shown.workflow, shown.withheld), (None, held.missing))
        self.assertEqual(led.home.pinned(led.name).digest, pin, "never replaced")
        report = observe(chain, self.trees, held)
        self.assertEqual((report["would_issue"], report["missing"]), ([], list(held.missing)))
        with self.assertRaises(AdmissionHalted):
            led.admission().held_head()
        for kind, rec in self.requests(led):
            with self.subTest(kind=kind), self.assertRaisesRegex(AdmissionHalted, "no readable genesis"):
                led.admit(rec)
        self.assertEqual(len(led.chain().entries), 1)
        # halted, it is still another ledger's chain; without the pin it is only a halted one
        halted = replace(led.chain(), halt=0)
        self.assertEqual(currentness(halted, {}, {}, pin=led.home.pinned(led.name)).state, "UNQUALIFIED")
        self.assertEqual(currentness(halted, {}, {}).state, "INTEGRITY_HALT")

    def test_a_rejected_chain_is_raised_unless_the_pin_shows_a_retirement(self) -> None:
        led = self.ledger()
        led.read()
        last = led.chain().entries[-1]
        forged = append_entry(led.repository, entry(led.name, 1, last.digest, HostKey.generate(), kind="ABSORPTION",
                                                    obs=self.baseline, absorption={"fence": None}),
                              HostKey.generate(), last.commit)
        self.assertEqual(led.ref, forged.commit)
        with self.assertRaises(ChainRejected):
            led.read()
        write_retirement(led.at("a0"), self.signed(led))
        self.assertEqual(led.state(), "RETIRED")

    def test_the_commands_read_a_rejected_chain_so_too(self) -> None:
        """``ssds status`` and ``dispatcher serve`` through the composition root, which itself looks at no chain."""

        led = self.ledger()
        led.read()
        last, stranger = led.chain().entries[-1], HostKey.generate()
        append_entry(led.repository, entry(led.name, 1, last.digest, stranger, kind="ABSORPTION", obs=self.baseline,
                                           absorption={"fence": None}), stranger, last.commit)

        run = functools.partial(self.command, led)
        for command in (("status",), ("dispatcher", "serve")):
            with self.subTest(command=command):
                self.assertIsInstance(run(*command).exception, ChainRejected, "raised as today")
        write_retirement(led.at("a0"), self.signed(led))
        for command in (("status",), ("dispatcher", "serve")):
            with self.subTest(command=command):
                done = run(*command)
                self.assertEqual((done.exit_code, json.loads(done.stdout)["qualification"]), (1, "RETIRED"))

    def test_a_damaged_pin_is_named_and_never_taken_as_none(self) -> None:
        led = self.ledger()
        led.read()
        good = json.loads(self.pin(led).read_bytes())
        for data in (b"", b"[]", json.dumps({**good, "digest": NOWHERE}).encode(),
                     json.dumps({**good, "entry": good["entry"].replace("demo-project", "demo-projecu")}).encode(),
                     json.dumps({k: v for k, v in good.items() if k != "signature"}).encode()):
            with self.subTest(data=data[:40]):
                self.pin(led).write_bytes(data)
                held = led.read()
                self.assertEqual(held.state, "UNQUALIFIED")
                self.assertRegex(held.missing[0], "does not match its own digest")
                self.assertEqual(self.pin(led).read_bytes(), data)
                with self.assertRaises(AdmissionHalted):
                    led.ordinary()


# -- HR8: responses by witness ----------------------------------------------------------------------------------------


class Malformed(Fixture):
    @each(*QUORUMS)
    def test_one_witness_holding_files_nobody_could_sign_stops_nothing(self, led: Ledger) -> None:
        """Neither a reader nor the gate: such a file is no checkpoint and no statement."""

        led.read()
        good = {"ledger_id": led.name, "position": 5, "entry_digest": NOWHERE, "entry_commit": "0" * 40,
                "host_key_id": led.key.key_id, "signature": "00" * 64}
        statement, stray = self.signed(led).to_json(), {"key_id": "\ud800", "signature": "00"}
        deep = b"[" * 200_000
        cases = [("x.json", json.dumps({**good, **bad}).encode()) for bad in (
            {"signature": "zz"}, {"signature": 7}, {"position": "a"}, {"position": True}, {"position": float("nan")},
            {"position": 10**30}, {"entry_digest": ["a"]}, {"entry_commit": "\ud800"}, {"host_key_id": {}},
            {"ledger_id": None})]
        cases += [("x.json", deep), ("RETIREMENT", deep),
                  *(("RETIREMENT", json.dumps({**statement, "last_position": bad}).encode())
                    for bad in (float("nan"), "\ud800")),
                  ("RETIREMENT", json.dumps({**statement, "signatures": [stray]}).encode())]
        folder = led.at("a0").directory(led.name)
        for name, data in cases:
            with self.subTest(name=name, data=data[-60:]):
                (folder / name).write_bytes(data)
                _, reports, statements, mark, held = qualified(led.access())
                self.assertEqual(held.state, "QUALIFIED")
                canonical_json(gate_qualification_receipt(reports, statements, mark))
                led.ordinary()
                (folder / name).unlink()
        (folder / "x.json").write_bytes(deep), (folder / "RETIREMENT").write_bytes(deep)
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        self.assertEqual(led.state(), "QUALIFIED")
        # beside a genuine signature one that nothing can encode hides no retirement
        both = {**statement, "signatures": [stray, *statement["signatures"]]}
        (folder / "RETIREMENT").write_bytes(json.dumps(both).encode())
        self.assertEqual(led.state(), "RETIRED")

    @each()
    def test_a_witness_whose_folder_cannot_be_listed_is_silent(self, led: Ledger) -> None:
        """It does not answer that it holds nothing: a head it may have admitted takes a loss (HR13)."""

        led.read()
        q_a, folder = led.model["q_a"], led.at("a0").directory(led.name)
        x = led.stray(*[w["id"] for w in led.model["witnesses"]][:q_a])  # admitted, then lost here with its mark
        led.forget_mark()
        found = {"position": x.position, "digest": x.digest}
        asked = {"abandoned": [{**found, "status": "PROVED_NEVER_ADMITTED"}]}
        real = os.listdir

        def unlisted(path="."):
            if Path(path) == folder:
                raise OSError(errno.EIO, "Input/output error")
            return real(path)

        for how in ("mode", "error"):
            with self.subTest(how=how), contextlib.ExitStack() as after:
                if how == "mode":
                    folder.chmod(0o300)
                    after.callback(folder.chmod, 0o700)
                else:
                    after.enter_context(mock.patch.object(os, "listdir", unlisted))
                self.assertIsNone(led.at("a0").read(led.name))
                reading, before = led.admission().reading(led.chain()), led.ref
                self.assertNotEqual(reading.status(x.position, x.digest), "PROVED_NEVER_ADMITTED")
                with self.assertRaises((AdmissionHalted, EntryInvalid)):
                    led.admit(record("FORK_RESOLUTION", target=None, actor=self.human(), fields=asked))
                self.assertEqual(led.ref, before)
        root, look = led.at("a0").root, os.stat

        def unreachable(path, *args, **kw):
            if Path(path) == root:
                raise OSError(errno.EIO, "Input/output error")
            return look(path, *args, **kw)

        with mock.patch.object(os, "stat", unreachable):
            self.assertIsNone(led.at("a0").read(led.name), "nor one whose root cannot be looked at")
        root = folder
        with mock.patch.object(os, "stat", unreachable):
            self.assertFalse(engine._writable(led.at("a0"), led.name), "nor is one to write")
        shutil.rmtree(folder)
        self.assertIsNone(led.at("a0").read(led.name), "nor does a root without the folder")
        folder.symlink_to(folder.with_name("elsewhere"))
        self.assertIsNone(led.at("a0").read(led.name), "a link to nowhere")
        folder.unlink()

        def vanished(path="."):
            folder.parent.rename(folder.parent.with_name("gone"))
            return real(path)

        with mock.patch.object(os, "listdir", vanished):
            self.assertIsNone(led.at("a0").read(led.name), "the medium went away after the root was looked at")

    def test_a_folder_that_cannot_be_searched_is_not_taken_as_no_statement(self) -> None:
        led = self.ledger()
        folder = led.at("a0").directory(led.name)
        folder.chmod(0)
        self.addCleanup(folder.chmod, 0o700)
        self.assertIsInstance(led.at("a0").statement(led.name), Unjudged)


class ByWitness(Fixture):
    reused = Recognized.reused

    def test_each_location_of_one_identifier_is_a_witness_of_its_own(self) -> None:
        led, earlier, later = self.reused("TEAM")
        chain = led.chain()
        self.assertEqual(sorted(w.location for s in stages(chain, 1) for w in s.model.witnesses if w.id == "a0"),
                         sorted((earlier.location, later.location)), "the change is written to both")
        reports, _ = led.access().witness_reports(lineage_witnesses(chain))
        self.assertEqual(len(reports), 6)
        # only the later one of the two answers for the set in force
        shutil.rmtree(led.folders[later]), led.silence("b1")
        self.assertEqual(led.state(), "UNQUALIFIED")

    @each()
    def test_a_change_may_not_reuse_an_identifier_for_another_witness(self, led: Ledger) -> None:
        new = led.witnesses(led.cls, "b")
        clash = {**new, "witnesses": [{**new["witnesses"][0], "id": "a0"}, *new["witnesses"][1:]]}
        with self.assertRaisesRegex(EntryInvalid, "another witness of this ledger"):
            led.admission().prepare_redesignation(clash)
        rec = led.redesignation(new)
        rec = with_id({**rec, "fields": {**rec["fields"], "witnesses": clash}})
        with self.assertRaisesRegex(EntryInvalid, "another witness of this ledger"):
            led.admit(rec)
        led.hold(led.append())
        led.rewind()
        with self.assertRaisesRegex(EntryInvalid, "another witness of this ledger"):
            led.admit(led.naming(clash))
        self.assertEqual(len(led.chain().entries), 1)
        # nor may the same witness be kept under its own identifier (Phase H HR19)
        kept = {**new, "witnesses": [led.model["witnesses"][0], *new["witnesses"][1:]]}
        if led.cls != "LOCAL_TRUST":  # there it is the set in force, which a loss may name
            with self.assertRaisesRegex(EntryInvalid, "another witness of this ledger"):
                led.admit(led.naming(kept))

    def receipt(self, led: Ledger):
        chain, reports, statements, mark, held = qualified(led.access())
        return chain, gate_qualification_receipt(reports, statements, mark), held

    def test_a_gate_receipt_replays_the_rule_it_was_made_under(self) -> None:
        led = self.ledger("TEAM")
        led.admit(led.redesignation(led.witnesses("TEAM", "b")))
        chain, receipt, held = self.receipt(led)
        last = chain.entries[-1]
        self.assertTrue(qualify_gate_receipt(chain, receipt, last.position, last.digest).current)
        # one kept with a statement at a witness of the older set qualified when it was made, and still does; a new one
        # on the same evidence is not made
        write_retirement(led.at("a0"), self.signed(led))
        reports, statements = led.access().witness_reports(lineage_witnesses(chain))
        kept = gate_qualification_receipt(reports, statements, HighWaterMark(last.position, last.digest))
        self.assertIsNotNone(kept["statements"]["a0"])
        self.assertTrue(qualify_gate_receipt(chain, kept, last.position, last.digest).current)
        shown = present(led.access(), self.trees)
        self.assertEqual((shown.state, shown.gate_receipt), ("RETIRED", None))

    def test_the_v1_rule_still_counts_at_the_set_in_force(self) -> None:
        led = self.ledger("TEAM")
        chain, receipt, _ = self.receipt(led)
        statement = self.signed(led).to_json()
        for holders, current in ((1, True), (2, False)):
            kept = {**receipt, "statements": {w: statement if i < holders else None
                                              for i, w in enumerate(sorted(receipt["statements"]))}}
            with self.subTest(holders=holders):
                if current:
                    self.assertTrue(qualify_gate_receipt(chain, kept, 0, chain.entries[0].digest).current)
                else:
                    with self.assertRaisesRegex(ValueError, "does not qualify"):
                        qualify_gate_receipt(chain, kept, 0, chain.entries[0].digest)

    def test_a_receipt_cannot_name_two_witnesses_of_one_identifier(self) -> None:
        led, *_ = self.reused("TEAM")
        _, receipt, held = self.receipt(led)
        self.assertEqual((receipt, held.state), (None, "QUALIFIED"))
        self.assertIsNone(present(led.access(), self.trees).gate_receipt)


if __name__ == "__main__":
    unittest.main()
