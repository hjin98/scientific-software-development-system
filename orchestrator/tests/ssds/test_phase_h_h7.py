"""Phase H part H7f: an approval that was not given for the record at hand admits nothing (plan §3.9, H7R7; Manual §25.1,
§25.2; catalogue §23.2). ``TABLE`` says, for every kind of record that a person approves and every way it is handed in, what
each form of forged or replayed approval meets; its kinds are the schema's. Each row runs through the real gate, and through
``ssds admission recover --admit`` where that command takes the kind. Its last step is the same record approved by its human,
which is admitted: nothing but the approval stood against it. Human and Admission keys are throwaway ones of the fixtures.

``HELD`` says which older test holds which other case of §3.9 that H7f takes up. The rest is run at the end of this module:
prepared files edited after the signature, forged retirement statements, revoked approvers, text that reads as an
instruction (T3), content that would act if it were loaded (T2) and views."""

from __future__ import annotations

import contextlib
import hashlib
import importlib
import inspect
import itertools
import json
import os
import re
import shutil
import unittest
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import yaml
from cryptography.hazmat.primitives.serialization import load_ssh_private_key

from ssds.admission.checks import MAX_OBJECT_BYTES
from ssds.admission.engine import OPT_IN_LIFECYCLE, Admission, AdmissionHalted, EntryInvalid, RetirementRefused, Source
from ssds.admission.genesis import AdmissionHome, GenesisRefused, admit_genesis, host_key, prepare_genesis
from ssds.admission.lifecycle import ACTIONS
from ssds.admission.ruleset import prepare_adoption
from ssds.analyzers.classify import propose
from ssds.content import Entry
from ssds.core.api.v1 import canonical_json
from ssds.derivation import consequences
from ssds.interface.render import GATE_DISPLAYED, GATE_HIT, GATE_OVERSIZE, gate_core_display
from ssds.ledger.evolution import read_declarations
from ssds.ledger.qualification import RECOVERY_RECORDS, RETIREMENT_FILE, WitnessModel, deployment
from ssds.ledger.read import human_key_id, ledger_ref, lifecycle_message, read_chain, with_id
from ssds.ledger.schema import KINDS, LIFECYCLE_TIER
from ssds.ledger.signatures import HostKey

from ._fixtures import commit, git, human_key, record, sshsig
from . import test_admission_genesis as geneses
from . import test_admission_requests as requests
from . import test_gate_core_c1 as c1
from . import test_gate_lift_l3d as l3d
from . import test_gate_lift_l8i_release as l8i
from . import test_gate_lift_l9h_adoption as l9h
from . import test_gate_source_schema2 as schema2
from . import test_phase_h_h1b as h1b
from . import test_phase_h_h1c as h1c
from . import test_phase_h_h2c as h2c
from . import test_phase_h_h2e as h2e
from . import test_phase_h_h7d as h7d
from .test_phase_h_h1b import NOWHERE, Killed, Ledger
from .test_phase_h_h1c import LOSS, RESOLUTION
from .test_phase_h_h1d1 import Durable
from .test_phase_h_h1d2 import CHANGE

STRANGER, UNREGISTERED, RETIRED, LEDGER, POSITION, NAMESPACE, AGENT, RECORD, REPLAY = FORMS = (
    "a stranger's key", "an unregistered actor", "a retired key", "another ledger", "another position",
    "another namespace", "class AGENT", "another record's signature", "a replay")


# -- the table -----------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Refusal:
    """A cell that runs: the layer of the gate that refuses, with what error, and the whole of what it says, as a pattern."""

    layer: str
    error: type[Exception]
    said: str


@dataclass(frozen=True)
class NotThere:
    """A cell that cannot exist, and why."""

    why: str


#: ``Admission._approved``: on the replica's own chain, and on one of two sides (HR14).
BOTH = Refusal("approval", EntryInvalid, re.escape(h2e.UNAPPROVED))
ALONE = Refusal("approval", EntryInvalid, re.escape(h2e.UNAPPROVED.removesuffix(", by a key in force on both sides (HR14)")))


def cells(every, **others) -> dict[str, Refusal | NotThere]:
    """``every`` form meets the same, but for ``others``, by the names above in small letters."""

    return {form: others.get(name, every) for name, form in zip(
        ("stranger", "unregistered", "retired", "ledger", "position", "namespace", "agent", "record", "replay"), FORMS)}


def state(kind: str) -> Refusal:
    """The recovery gate's table (reading F50): what a ledger that reads QUALIFIED does not take."""

    return Refusal("state", AdmissionHalted,
                   re.escape(f"a {kind} is not admitted while the ledger is QUALIFIED (reading F50)"))


def closed(said: str, error: type[Exception] = EntryInvalid):
    """No approval opens the kind, its human's own among them."""

    return cells(Refusal("closed", error, said), replay=NotThere(
        "the gate admits no record of this kind, so no approval of one is ever spent"))


#: HR13: the record that was admitted goes on from the source, so the replica holds all that the source has.
SPENT = Refusal("route", AdmissionHalted, "the source is refused: the source holds no entry this replica lacks")
#: HR25: the unfinished record that the step back dropped is not there any more.
STEPPED = Refusal("route", AdmissionHalted, r"the source is refused: a step back drops the unfinished recovery records .*")
RETIREMENT = Refusal("retirement", RetirementRefused, r"the ledger is retired: .*")
UNSIGNED = Refusal("approval", GenesisRefused, "the genesis approval signature does not verify under a registered human key")

IN_PLACE = "in place"
#: The ways that a recovery has beside "in place", by what the gate branches on (``_admit_on_side``, ``_replacing``,
#: ``_opened``, ``_judged_on_side``): whether the source has a path, whether the replica reads (HR31), whether the home has a
#: pin where it does not, and whether HR34 lets the key approve. HR34 matters where there are two sides, so neither in place
#: nor over a replica that does not read, and with ``--from`` the same line decides as with ``--head``. Three more
#: differences reach no other path: ``--head`` beside ``--from`` says where the source ends, ``--genesis`` over a replica
#: that reads is only compared, and under ``--from`` a folder that is damaged and not gone is only looked through.
WAYS = STEP_BACK, EXCUSED, FROM, OWN_PART, OWN_PART_NEW_HOME, OVER_LOST, NEW_HOME = (
    "a step back with --head", "a step back with --head, by a key that HR34 excuses", "with --from",
    "with --head over a damaged replica", "with --head and --genesis over a damaged replica in a new home",
    "with --from over a lost replica", "with --from and --genesis in a new home")

#: What is no row, and why: ``Elsewhere`` and ``Replaced`` ask for each.
NO_ROW = {(CHANGE, how): "a redesignation continues the replica's own chain, so no other copy is taken with it (HR26)"
          for how in (FROM, OVER_LOST, NEW_HOME)}

#: By kind, with the action of a key's record, and by how the record is handed in. What is no record of a recovery takes no
#: ``--from``: ``Elsewhere.test_no_other_kind_takes_a_source`` asks for each.
TABLE: dict[tuple[str, str], dict[str, Refusal | NotThere]] = {
    ("GENESIS", IN_PLACE): cells(
        UNSIGNED, replay=Refusal("state", GenesisRefused,
                                 "this host already keeps a high-water mark for demo: that ledger existed here; .*"),
        unregistered=NotThere("a genesis names no approver: any human key that it registers approves it"),
        retired=NotThere("no entry comes before a genesis, so no key is retired there"),
        position=NotThere("a genesis is at 0 and follows nothing; its message names no place"),
        agent=NotThere("a genesis is a record of Admission's, class ADMISSION, and says no class of its approver")),
    **{(f"KEY_LIFECYCLE {action}", IN_PLACE): cells(ALONE) for action in ("REGISTER", "ROTATE", "RETIRE", "COMPROMISED")},
    ("REDACTION_NOTICE", IN_PLACE): cells(ALONE),
    ("REPOSITORY_IDENTITY", IN_PLACE): cells(ALONE),
    ("PROJECT_FORK", IN_PLACE): cells(ALONE),
    ("LEGACY_RELEASE", IN_PLACE): cells(ALONE),
    ("MODE_TRANSITION", IN_PLACE): cells(ALONE),
    ("SCHEMA_MIGRATION", IN_PLACE): cells(ALONE),
    ("RULESET_ADOPTION", IN_PLACE): cells(ALONE),
    (CHANGE, IN_PLACE): cells(ALONE),
    (LOSS, IN_PLACE): cells(ALONE, replay=state(LOSS)),
    (RESOLUTION, IN_PLACE): cells(ALONE, replay=state(RESOLUTION)),
    **{(kind, how): cells(BOTH, replay=STEPPED) for kind in (CHANGE, LOSS, RESOLUTION)
       for how in (STEP_BACK, OWN_PART, OWN_PART_NEW_HOME)},
    **{(kind, EXCUSED): cells(ALONE, unregistered=BOTH, retired=BOTH, replay=STEPPED) for kind in (CHANGE, LOSS, RESOLUTION)},
    **{(kind, how): cells(BOTH, replay=SPENT) for kind in (LOSS, RESOLUTION) for how in (FROM, OVER_LOST, NEW_HOME)},
    ("LINEAGE_RETIREMENT", IN_PLACE): cells(ALONE, replay=RETIREMENT),
    # no approval opens these
    ("TRUST_MECHANISM_CHANGE", IN_PLACE): closed(
        "a lifecycle record of kind 'TRUST_MECHANISM_CHANGE' is not admitted through this path"),
    ("LINEAGE_MIGRATION", IN_PLACE): closed("the lifecycle record cannot be admitted: .*equal-state qualification.*"),
    ("REPLICA_REDESIGNATION", IN_PLACE): closed(state("REPLICA_REDESIGNATION").said, AdmissionHalted)}

#: The other cases of §3.9 that H7f takes up, each with the older tests that hold it. In none of them does the gate refuse
#: a record: each test compares what its case is about, which is an admission, what is shown, or a class. The refusals that
#: older tests look at by the ref, the mark and the witnesses alone are run here, with every file compared; so are the older
#: tests of a locator (``Inert``) and of a showing refused for a secret (``Secret``), which compared a text or a count.
HELD: dict[str, tuple[str, ...]] = {
    "report.json edited after the signature": (
        "test_phase_h_h7e.RecoveryFiles.test_recovery_judges_before_attempting_to_show_a_report",),
    "T3 in a finding": ("test_gate_core_slice2.Core.test_g12_retained_instruction_like_artifact_is_inert_and_disclosed",
                        "test_gate_core_c1.Display.test_c1_p5_g12_named_prefix_display_checked_inert_and_late_unknown"),
    "T2, a pickle": ("test_phase_g_step3.ContentClass.test_a_planted_pickle_is_never_loaded",),
    "a view of a lifecycle entry's object": (
        "test_gate_core_c1.NoResult.test_entry_unscanned_object_is_withheld_with_the_limitation",)}

#: The rows that a test runs, filled by :func:`row`.
RUN: list[tuple[str, str]] = []


def row(kind: str, how: str = IN_PLACE):
    def mark(test):
        RUN.append((kind, how))
        return test
    return mark


class Table(unittest.TestCase):
    def test_every_kind_of_the_schema_has_a_row_and_every_row_a_test(self) -> None:
        actions = inspect.getclosurevars(KINDS["KEY_LIFECYCLE"].fields["action"]).nonlocals["allowed"]
        self.assertEqual(actions, ACTIONS)
        names = (LIFECYCLE_TIER - {"KEY_LIFECYCLE"}) | {f"KEY_LIFECYCLE {action}" for action in actions}
        self.assertEqual(set(TABLE) & set(NO_ROW), set())
        self.assertEqual(set(TABLE) | set(NO_ROW),
                         {(name, IN_PLACE) for name in names} | set(itertools.product(RECOVERY_RECORDS, WAYS)))
        self.assertEqual(sorted(RUN), sorted(TABLE))
        for where, row in TABLE.items():
            self.assertEqual(tuple(row), FORMS, where)

    def test_the_older_tests_that_the_table_names_are_there(self) -> None:
        for name in (name for names in HELD.values() for name in names):
            module, case, test = name.split(".")
            self.assertTrue(callable(getattr(getattr(importlib.import_module(f"{__package__}.{module}"), case), test)), name)


# -- the forms -----------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Door:
    """One way to the gate: what it says to a refused record and signature, and the position of an admitted one."""

    name: str
    refused: Callable[[Mapping, str], tuple[type[Exception] | None, str]]
    admitted: Callable[[Mapping, str], int]


@dataclass(frozen=True)
class Offer:
    """A record that is right but for its approval, after the entry it follows."""

    ledger_id: str
    follows: tuple[int, str]
    record: dict
    doors: tuple[Door, ...]
    chain: Callable[[], object]


class Judged:
    """Over any fixture with one approver, ``human()`` with the key ``private``, and everything of its under ``root``."""

    def pairs(self) -> None:
        self.stranger, self.gone = (human_key(self.root, name) for name in ("stranger", "gone"))

    def gate(self, call: Callable[[Mapping, str], int], *errors: type[Exception]) -> Door:
        def refused(rec, signature):
            with self.assertRaises(errors or (EntryInvalid, AdmissionHalted)) as caught:
                call(rec, signature)
            return type(caught.exception), str(caught.exception)
        return Door("the gate", refused, call)

    def raw(self) -> dict[str, bytes]:
        """Every file of the homes, the witnesses, the copies and the product, but the locks."""

        return {name: data for name, data in h7d.Scanned.files(self).items() if not name.endswith(".lock")}

    def forged(self, offer: Offer, form: str):
        """The attempts of one form. Each signature verifies for what it was made for."""

        rec, (position, digest) = offer.record, offer.follows

        def message(rec=rec, ledger=offer.ledger_id, position=position + 1, digest=digest) -> bytes:
            return lifecycle_message(ledger, position, digest, rec)

        def by(private: Path, public: str) -> dict:
            other = with_id({**rec, "actor": human_key_id(public)})
            return other, sshsig(private, message(other))

        if form == STRANGER:
            yield "", rec, sshsig(self.stranger[0], message())
        elif form == UNREGISTERED:
            yield "", *by(*self.stranger)
        elif form == RETIRED:
            yield "", *by(*self.gone)
        elif form == LEDGER:
            yield "", rec, sshsig(self.private, message(ledger="other"))
        elif form == POSITION:
            yield "the next one", rec, sshsig(self.private, message(position=position + 2))
            yield "after another entry", rec, sshsig(self.private, message(digest=NOWHERE))
        elif form == NAMESPACE:
            yield "", rec, sshsig(self.private, message(), namespace="git")
        elif form == AGENT:
            agent = with_id({**rec, "actor_class": "AGENT"})
            yield "", agent, sshsig(self.private, message(agent))
        elif form == RECORD:
            for name, change in (("other fields", {"fields": {}}),
                                 ("another time", {"recorded_at": "2026-10-20T00:00:00Z"})):
                yield name, rec, sshsig(self.private, message(with_id({**rec, **change})))

    def refuses(self, form: str, how: str, door: Door, cell: Refusal, rec: Mapping, signature: str) -> None:
        with self.subTest(form=form, how=how, door=door.name):
            before = self.raw()
            error, said = door.refused(rec, signature)
            self.assertRegex(said, re.compile(rf"\A{cell.said}\Z", re.DOTALL))
            if error is not None:
                self.assertIs(error, cell.error)
            self.assertEqual(self.raw(), before)

    def judged(self, kind: str, how: str, offer: Offer) -> None:
        row = TABLE[kind, how]
        for form in FORMS[:-1]:
            if isinstance(row[form], Refusal):
                for name, rec, signature in self.forged(offer, form):
                    for door in offer.doors:
                        self.refuses(form, name, door, row[form], rec, signature)
        position, digest = offer.follows
        right = sshsig(self.private, lifecycle_message(offer.ledger_id, position + 1, digest, offer.record))
        if isinstance(row[REPLAY], NotThere):
            for door in offer.doors:
                self.refuses("none: it is right", "", door, row[STRANGER], offer.record, right)
            return
        before = self.raw()
        self.assertEqual(offer.doors[-1].admitted(offer.record, right), position + 1)
        self.assertNotEqual(self.raw(), before)
        last = offer.chain().entries[-1]
        self.assertEqual((last.position, last.lifecycle["provenance"]["approval"]["actor"]), (position + 1, self.human()))
        for door in offer.doors:
            self.refuses(REPLAY, "", door, row[REPLAY], offer.record, right)


# -- the rows ------------------------------------------------------------------------------------------------------------


class Genesis(Judged, geneses.GenesisFixture):
    @row("GENESIS")
    def test_a_genesis(self) -> None:
        self.stranger = human_key(self.root, "stranger")
        other = prepare_genesis(self.spec(ledger_id="other"), self.home, self.trees)
        earlier = prepare_genesis(self.spec(recorded_at="2026-10-18T00:00:00Z"), self.home, self.trees)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertEqual((other.problems, earlier.problems, prepared.problems), ((), (), ()))
        row, door = TABLE["GENESIS", IN_PLACE], self.gate(
            lambda _, signature: admit_genesis(self.home, "demo", signature), GenesisRefused)
        for form, signature in ((STRANGER, sshsig(self.stranger[0], prepared.message)),
                                (LEDGER, sshsig(self.private, other.message)),
                                (NAMESPACE, sshsig(self.private, prepared.message, namespace="git")),
                                (RECORD, sshsig(self.private, earlier.message))):
            self.refuses(form, "", door, row[form], {}, signature)
        right = sshsig(self.private, prepared.message)
        self.assertEqual(admit_genesis(self.home, "demo", right).qualification, "QUALIFIED")
        self.refuses(REPLAY, "", door, row[REPLAY], {}, right)


class Rows(Judged, h2c.Fixture, h2e.Approval):
    """On ledgers with a second human key that was registered at 1 and retired at 2."""

    def peopled(self, cls: str = "LOCAL_TRUST") -> Ledger:
        self.pairs()
        led = self.ledger(cls)
        for action in ("REGISTER", "RETIRE"):
            self.changed(led, self.key(action, self.gone[1]), *self.all(led))
        self.assertEqual(led.state(), "QUALIFIED")
        return led

    def in_place(self, led: Ledger, kind: str, rec: dict, obs: str | None = None, **kw) -> None:
        last = led.chain().entries[-1]
        self.judged(kind, IN_PLACE, Offer(led.name, (last.position, last.digest), rec, (self.gate(
            lambda rec, signature: led.admission(**kw).admit_lifecycle(rec, signature, obs)),), led.chain))

    # -- a prepared recovery: the gate, then the command, each given the record that the command prepared

    def recovery(self, led: Ledger, kind: str, how: str, *asked) -> None:
        self.judged(kind, how, self.offer(led, kind, *asked))

    def offer(self, led: Ledger, kind: str, source: Source | None = None, witnesses: dict | None = None,
              lost: tuple[str, ...] = ()) -> Offer:
        asked = [kind, "--actor", self.human()]
        for option, value in () if source is None else (("--from", source.path), ("--head", source.head),
                                                        ("--genesis", source.genesis)):
            asked += [] if value is None else [option, value]
        if witnesses is not None:
            (self.root / "witnesses.json").write_text(json.dumps(witnesses))
            asked += ["--witnesses", self.root / "witnesses.json"]
        for digest in lost:
            asked += ["--lost", digest]
        prepared = led.admission().prepare_recovery(kind, self.human(), source, witnesses=witnesses, lost=lost)
        out = self.run_command(led, *asked)
        directory = Path(out.split("prepared in ")[1].splitlines()[0])
        rec = json.loads((directory / "record.json").read_bytes())
        follows = prepared.showing["follows"]
        self.assertEqual({**rec, "id": 0, "recorded_at": 0}, {**prepared.record, "id": 0, "recorded_at": 0})

        def gate(rec, signature) -> int:
            return led.admission().admit_lifecycle(rec, signature, None, source=prepared.source,
                                                   excused=prepared.showing["excused"],
                                                   objects={} if prepared.scope is None else {"scope": prepared.scope})

        return Offer(led.name, (follows["position"], follows["digest"]), rec, (
            self.gate(gate), self.commanded(led, directory, source and source.genesis)), led.chain)

    def told(self, led: Ledger, given: Path, code: int = 0, genesis: str | None = None) -> dict:
        """What ``--admit`` prints as JSON, apart from what it says beside it."""

        named = () if genesis is None else ("--genesis", genesis)
        return json.loads(re.search(r"^\{$.*?^\}$", self.run_command(led, "--admit", given, *named, code=code),
                                    re.M | re.S)[0])

    def commanded(self, led: Ledger, directory: Path, genesis: str | None = None) -> Door:
        """``recover --admit`` of what was prepared in ``directory``, with another record and signature put in it."""

        given = self.root / "tmp-given"  # beside the signatures: no part of what must not change

        def put(rec, signature) -> Path:
            shutil.rmtree(given, ignore_errors=True)
            shutil.copytree(directory, given)
            (given / "record.json").write_text(json.dumps(rec))
            (given / "request-message.txt.sig").write_text(signature)
            return given

        return Door("the command",
                    lambda *given: (None, self.told(led, put(*given), 1, genesis)["refused"]),
                    lambda *given: self.told(led, put(*given), genesis=genesis)["position"])


class Keys(Rows):
    @row("KEY_LIFECYCLE REGISTER")
    def test_a_key_registered(self) -> None:
        """The stranger's own, so that each forged approval would let the stranger in."""

        led = self.peopled()
        self.in_place(led, "KEY_LIFECYCLE REGISTER", self.key("REGISTER", self.stranger[1]), self.baseline)

    @row("KEY_LIFECYCLE ROTATE")
    def test_a_key_rotated(self) -> None:
        """The approver's own, to the stranger's."""

        led = self.peopled()
        self.in_place(led, "KEY_LIFECYCLE ROTATE", self.revoking("ROTATE", self.stranger[1]), self.baseline)

    @row("KEY_LIFECYCLE RETIRE")
    def test_a_key_retired(self) -> None:
        led = self.peopled()
        second = self.registered(led)
        led.read()
        self.in_place(led, "KEY_LIFECYCLE RETIRE", self.key("RETIRE", second[1]), self.baseline)

    @row("KEY_LIFECYCLE COMPROMISED")
    def test_a_key_compromised(self) -> None:
        led = self.peopled()
        second = self.registered(led)
        led.read()
        self.in_place(led, "KEY_LIFECYCLE COMPROMISED", self.key("COMPROMISED", second[1]), self.baseline)


class Ordinary(Rows):
    def declared(self, kind: str, **fields) -> None:
        self.in_place(self.peopled(), kind, record(kind, target=None, actor=self.human(), fields=fields), self.baseline,
                      lifecycle_kinds=frozenset({kind}))

    @row("REPOSITORY_IDENTITY")
    def test_a_repository_identity(self) -> None:
        self.declared("REPOSITORY_IDENTITY", repositories=["https://example.org/moved.git"])

    @row("PROJECT_FORK")
    def test_a_project_fork(self) -> None:
        self.declared("PROJECT_FORK", project="fork", repositories=[])


class Closed(Rows):
    def closed(self, kind: str, **fields) -> None:
        self.assertNotIn(kind, OPT_IN_LIFECYCLE, "no composition opens it")
        self.in_place(self.peopled(), kind, record(kind, target=None, actor=self.human(), fields=fields))

    @row("TRUST_MECHANISM_CHANGE")
    def test_a_change_of_the_trust_mechanism(self) -> None:
        self.closed("TRUST_MECHANISM_CHANGE", mechanism={"human_mechanism": "NONE"})

    @row("LINEAGE_MIGRATION")
    def test_a_migration(self) -> None:
        self.closed("LINEAGE_MIGRATION", predecessor={"ledger_id": "older", "last_position": 0,
                                                      "last_entry_digest": NOWHERE})

    @row("REPLICA_REDESIGNATION")
    def test_a_redesignation_of_the_replica(self) -> None:
        self.closed("REPLICA_REDESIGNATION", location={"repository": "elsewhere", "ref": ledger_ref("l1")})


class Release(Judged, l8i.SignedRelease):
    """A ledger of the activated ruleset, where the second human key was retired."""

    def setUp(self) -> None:
        super().setUp()
        self.activate()
        self.stranger, self.gone = human_key(self.root, "stranger"), (self.private_b, self.public_b)
        self.sign_and_submit(record("KEY_LIFECYCLE", target=None, actor=self.actor, fields={
            "action": "RETIRE", "key": {"role": "HUMAN", "id": self.actor_b, "public_key": self.public_b}}))

    def human(self) -> str:
        return self.actor

    def offered(self, kind: str, rec: dict) -> None:
        last = self.chain().entries[-1]
        self.judged(kind, IN_PLACE, Offer("demo", (last.position, last.digest), rec, (self.gate(
            lambda rec, signature: self.sign_and_submit(rec, signature=signature)),), self.chain))

    @row("LEGACY_RELEASE")
    def test_a_legacy_release(self) -> None:
        self.offered("LEGACY_RELEASE", self.release())

    @row("MODE_TRANSITION")
    def test_a_change_of_mode(self) -> None:
        self.offered("MODE_TRANSITION", record("MODE_TRANSITION", target=None, actor=self.actor, fields={
            "subject": "guide", "mode": {"mode": "UNGOVERNED"}}))


class Requests(Judged):
    """A request fixture's ledger ``demo``."""

    def offered(self, kind: str, rec: dict, **kw) -> None:
        last = self.admission.chain().entries[-1]
        self.judged(kind, IN_PLACE, Offer("demo", (last.position, last.digest), rec, (self.gate(
            lambda rec, signature: self.admission.admit_lifecycle(rec, signature, self.baseline, **kw)),),
            self.admission.chain))


class Redaction(Requests, requests.RequestFixture):
    @row("REDACTION_NOTICE")
    def test_a_redaction_notice(self) -> None:
        self.pairs()
        for action in ("REGISTER", "RETIRE"):
            self.lifecycle(action, {"role": "HUMAN", "id": human_key_id(self.gone[1]), "public_key": self.gone[1]})
        self.offered("REDACTION_NOTICE", record("REDACTION_NOTICE", target=None, actor=self.human(), fields={
            "objects": sorted(self.entries()[0].objects)[:1]}))


class Migration(Requests, schema2.SchemaFixture):
    @row("SCHEMA_MIGRATION")
    def test_a_schema_migration(self) -> None:
        self.stranger, self.gone = human_key(self.root, "stranger"), (self.private_b, self.public_b)
        self.lifecycle("RETIRE", {"role": "HUMAN", "id": human_key_id(self.public_b), "public_key": self.public_b})
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({"SCHEMA_MIGRATION"}))
        self.offered("SCHEMA_MIGRATION", record("SCHEMA_MIGRATION", target=None, actor=self.human(), fields={
            "to": 2, "rules": read_declarations()}))


class Adoption(Requests, l9h.AdoptionFixture):
    @row("RULESET_ADOPTION")
    def test_an_adoption(self) -> None:
        self.stranger, self.gone = human_key(self.root, "stranger"), (self.private_b, self.public_b)
        rec = schema2.at_schema(record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
            "action": "RETIRE", "key": {"role": "HUMAN", "id": human_key_id(self.public_b), "public_key": self.public_b}}))
        self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)), self.baseline)
        prepared = prepare_adoption(self.admission, self.human(), self.policy([self.human()]))
        self.offered("RULESET_ADOPTION", prepared.record, objects=prepared.objects, showing=prepared.showing)


class Recoveries(Rows):
    @row(CHANGE)
    def test_a_change_of_the_witnesses(self) -> None:
        led = self.peopled()
        self.recovery(led, CHANGE, IN_PLACE, None, led.witnesses(led.cls, "b"))

    @row(LOSS)
    def test_a_loss(self) -> None:
        led = self.peopled()
        led.stray("a0")
        self.recovery(led, LOSS, IN_PLACE)

    def test_a_genesis_is_named_for_a_record_that_continues_from_no_copy(self) -> None:
        led = self.peopled()
        led.stray("a0")
        out = self.run_command(led, LOSS, "--actor", self.human())
        directory = Path(out.split("prepared in ")[1].splitlines()[0])
        (directory / "request-message.txt.sig").write_text(
            sshsig(self.private, (directory / "request-message.txt").read_bytes()))
        before = led.chain().entries
        for genesis in ("sha256:" + "0" * 64, before[0].digest):
            self.assertIn("continues from none", self.run_command(led, "--admit", directory, "--genesis", genesis, code=1))
            self.assertEqual(led.chain().entries, before)
        self.run_command(led, "--admit", directory)
        self.assertEqual(len(led.chain().entries), len(before) + 1)

    @row(RESOLUTION)
    def test_a_resolution(self) -> None:
        led = self.peopled("TEAM")
        led.stray("a1")
        self.recovery(led, RESOLUTION, IN_PLACE)

    @row("LINEAGE_RETIREMENT")
    def test_a_retirement(self) -> None:
        led = self.peopled()
        self.in_place(led, "LINEAGE_RETIREMENT", led.retirement())


class Sides(Rows):
    @row(LOSS, FROM)
    def test_a_loss(self) -> None:
        led = self.peopled()
        _, _, source = self.forked(led, ["a0"])
        self.recovery(led, LOSS, FROM, Source(source))

    @row(RESOLUTION, FROM)
    def test_a_resolution(self) -> None:
        led = self.peopled()
        _, _, source = self.forked(led, [])
        self.recovery(led, RESOLUTION, FROM, Source(source))

    def test_a_key_that_one_side_alone_knows_in_force(self) -> None:
        """The rows of a resolution again: the key out of force is registered by the source alone, or retired by the
        replica alone."""

        self.pairs()
        for side in ("the source", "the replica"):
            with self.subTest(side):
                led = self.ledger()
                led.read()
                self.changed(led, self.key("REGISTER", self.gone[1]), *self.all(led))
                if side == "the replica":
                    led.read()
                    self.grow(led)
                source = self.clone(led)
                led.rewind()
                if side == "the replica":
                    self.changed(led, self.key("RETIRE", self.gone[1]))
                else:
                    led.append()
                self.recovery(led, RESOLUTION, FROM, Source(source))

    @row(LOSS, STEP_BACK)
    def test_a_loss_that_steps_back(self) -> None:
        """From a loss that its own new witnesses never got, and which are silent."""

        led = self.peopled()
        *_, kept = led.chain().entries
        led.stray("a0")
        loss = self.prepared(led, LOSS, witnesses=led.witnesses(led.cls, "n"))
        with Durable(1)(), self.assertRaises(Killed):
            self.admitted(led, loss)
        led.silence("n0")
        self.recovery(led, LOSS, STEP_BACK, Source(None, kept.commit), led.witnesses(led.cls, "m"),
                      (led.chain().entries[-1].digest,))

    @row(RESOLUTION, STEP_BACK)
    def test_a_resolution_that_steps_back(self) -> None:
        """From a change that only this home has, while another home's is held by the set in force and not by its own."""

        led = self.peopled()
        *_, kept = led.chain().entries
        other = self.second(led)
        led.append(led.changing(led.witnesses(led.cls, "n")))
        other.hold(other.append(other.changing(other.witnesses(led.cls, "b"))), "a0")
        self.recovery(led, RESOLUTION, STEP_BACK, Source(None, kept.commit))

    @row(CHANGE, STEP_BACK)
    def test_a_change_of_the_witnesses(self) -> None:
        """From a change that its new witnesses never got, over two sets that are silent."""

        led = self.peopled()
        led.admit(led.redesignation(led.witnesses(led.cls, "b")))
        led.read()
        led.silence("b0")
        change = self.prepared(led, CHANGE, witnesses=led.witnesses(led.cls, "c"))
        with Durable(3)(), self.assertRaises(Killed):
            self.admitted(led, change)
        led.silence("a0")
        genesis, *_, kept, _ = led.chain().entries
        led.read()
        self.recovery(led, CHANGE, STEP_BACK, Source(None, kept.commit), led.witnesses(led.cls, "m"), (genesis.digest,))

    def excused(self, kind: str, *holders: str) -> None:
        """The approver's key was replaced after the fault that the record steps back from."""

        led = self.peopled("TEAM")
        *_, kept = led.chain().entries
        self.fault(led)
        led.hold(self.changed(led, self.revoking("ROTATE")), *holders)
        self.recovery(led, kind, EXCUSED, Source(None, kept.commit))

    @row(CHANGE, EXCUSED)
    def test_a_change_by_a_key_that_is_excused(self) -> None:
        """A change stopped before its new set held it, and over it one witness of that set has what replaces the key."""

        led = self.peopled("TEAM")
        led.admit(led.redesignation(led.witnesses("TEAM", "b")))
        led.read()
        led.silence("b0", "b1", "b2")
        change = self.prepared(led, CHANGE, witnesses=led.witnesses("TEAM", "c"))
        with Durable(7)(), self.assertRaises(Killed):
            self.admitted(led, change)
        genesis, *_, kept, _ = led.chain().entries
        led.silence("a0", "a1", "a2")
        self.changed(led, self.revoking("ROTATE"), "c0")
        led.rewind()
        self.recovery(led, CHANGE, EXCUSED, Source(None, kept.commit), led.witnesses("TEAM", "m"), (genesis.digest,))

    @row(LOSS, EXCUSED)
    def test_a_loss_by_a_key_that_is_excused(self) -> None:
        self.excused(LOSS)

    @row(RESOLUTION, EXCUSED)
    def test_a_resolution_by_a_key_that_is_excused(self) -> None:
        self.excused(RESOLUTION, "a0")


class Elsewhere(Rows):
    def test_no_other_kind_takes_a_source(self) -> None:
        """Each is approved by its human for this ledger, place and head."""

        led = self.peopled()
        source = self.clone(led)
        led.stray("a0")
        last = led.chain().entries[-1]
        for kind in sorted(LIFECYCLE_TIER - {LOSS, RESOLUTION}):
            with self.subTest(kind=kind):
                rec = record(kind, target=None, actor=self.human(), fields={})
                signature = sshsig(self.private, lifecycle_message(led.name, last.position + 1, last.digest, rec))
                before = self.raw()
                with self.assertRaisesRegex(EntryInvalid, "it takes no source but a step back" if kind == CHANGE else
                                            "is appended after a named entry"):
                    led.admission(lifecycle_kinds=OPT_IN_LIFECYCLE).admit_lifecycle(rec, signature, None,
                                                                                    source=Source(source))
                self.assertEqual(self.raw(), before)


# -- a replica that is replaced (HR31) -----------------------------------------------------------------------------------


class Replaced(Rows):
    def older(self) -> tuple[Ledger, Path]:
        """A source that ends one held entry before the ledger, whose replica is gone."""

        led = self.peopled()
        source = self.clone(led)
        self.grow(led)
        led.read()
        self.lost(led)
        return led, source

    def moved(self, led: Ledger) -> str:
        """The ledger in a home that never held it, with its Admission key; the digest of its genesis entry."""

        genesis, old = led.home.pinned(led.name).digest, led.home
        led.home = AdmissionHome(self.root / "new-home")
        led.repository = led.home.ledger_repository(led.name)
        shutil.copytree(old.admission_key(led.name).parent, led.home.admission_key(led.name).parent)
        return genesis

    def forger(self, led: Ledger) -> Ledger:
        """A ledger of the same id that a stranger made: its genesis registers the stranger's human key, and names the public
        half of ``led``'s Admission key beside the one that signs it."""

        kept = self.root, self.home
        self.root, self.home = self.root / "forger", AdmissionHome(self.root / "forger" / "home")
        self.root.mkdir()
        try:
            with self.signing(self.stranger), \
                    mock.patch.object(HostKey, "generate", side_effect=[HostKey.generate(), led.key]):
                return Ledger(self, led.cls, led.name)
        finally:
            self.root, self.home = kept

    def approved(self, led: Ledger, source: Path, *more) -> Path:
        """The folder of a loss that goes on from ``source``, prepared by the command and signed."""

        out = self.run_command(led, LOSS, "--actor", self.human(), "--from", source, *more)
        return self.signs(Path(out.split("prepared in ")[1].splitlines()[0]))

    def keyless(self, led: Ledger, directory: Path, genesis: str | None = None) -> None:
        """``directory`` was prepared and approved while the key was there."""

        path, elsewhere = led.home.admission_key(led.name), AdmissionHome(self.root / "other-home")
        key, other = path.read_bytes(), host_key(elsewhere, led.name).key_id
        path.unlink()
        for there, said in (("none", "The Admission key of this ledger is not in this home. "),
                            ("another", f"This file holds key {other}, which this ledger does not know. ")):
            with self.subTest(there=there):
                before = self.raw()
                refused = self.told(led, directory, 1, genesis)["refused"]
                self.assertTrue(refused.startswith("Nothing was signed or appended. " + said), refused)
                self.assertEqual(self.raw(), before)
            shutil.copy(elsewhere.admission_key(led.name), path)
        path.write_bytes(key)
        self.assertEqual(self.told(led, directory, genesis=genesis)["position"], 3)

    def test_a_record_needs_the_admission_key_at_the_gate(self) -> None:
        led, source = self.older()
        self.keyless(led, self.approved(led, source))

    def test_a_record_in_a_new_home_needs_the_admission_key_at_the_gate(self) -> None:
        led, source = self.older()
        genesis = self.moved(led)
        self.keyless(led, self.approved(led, source, "--genesis", genesis), genesis)

    def test_a_folder_does_not_say_which_ledger_a_new_home_takes_up(self) -> None:
        """In a home without a pin the operator's own word names the genesis. The approved record goes on from no other
        ledger, and what a stranger prepared and signed for a ledger of the same id is not taken for this one."""

        led, source = self.older()
        genesis = self.moved(led)
        directory = self.approved(led, source, "--genesis", genesis)
        made = self.forger(led)
        self.assertNotEqual(made.key.key_id, led.key.key_id)
        copy, forged = self.clone(made, "forged"), made.chain().entries[0]
        made.hold(made.append())  # what a loss would leave behind there
        self.lost(made)
        with self.signing(self.stranger):
            foreign = self.approved(made, copy, "--genesis", forged.digest)  # in the stranger's home, with nothing of this one's
        begins = "the replica is lost or damaged: its folder is not there. It is not replaced: "
        nameless, other = "this home has no readable genesis of ledger l1, .*", "the source does not begin with the genesis "
        for case, folder, change, word, said in (
                ("not named", directory, {}, None, nameless),
                ("named in the folder", directory, {"genesis": genesis}, None, nameless),
                ("another one named", directory, {}, forged.digest, other + forged.digest),
                ("the folder's source changed", directory, {"path": str(copy), "commit": None}, genesis, other + genesis),
                ("a stranger's folder", foreign, {}, None, nameless),
                ("a stranger's folder that names one", foreign, {"genesis": forged.digest}, None, nameless),
                ("a stranger's folder for this ledger", foreign, {}, genesis, other + genesis)):
            with self.subTest(case):
                now = (folder / "source.json").read_bytes()
                (folder / "source.json").write_text(json.dumps({**json.loads(now), **change}))
                before = self.raw()
                self.assertRegex(self.told(led, folder, 1, word)["refused"], rf"\A{begins}{said}\Z")
                self.assertEqual(self.raw(), before)
                (folder / "source.json").write_bytes(now)
        self.assertEqual(self.told(led, directory, genesis=genesis)["position"], 3)
        self.assertEqual(led.home.pinned(led.name).digest, genesis)

    def test_a_change_takes_no_copy(self) -> None:
        led, source = self.older()
        for new in (False, True):
            with self.subTest(new_home=new):
                genesis, last = self.moved(led) if new else None, read_chain(source, led.name).entries[-1]
                rec = record(CHANGE, target=None, actor=self.human(), fields={})
                signature = sshsig(self.private, lifecycle_message(led.name, last.position + 1, last.digest, rec))
                before = self.raw()
                with self.assertRaisesRegex(EntryInvalid, "it takes no source but a step back"):
                    led.admission().admit_lifecycle(rec, signature, None, source=Source(source, genesis=genesis))
                self.assertEqual(self.raw(), before)

    def own_part(self, kind: str, how: str) -> None:
        """The replica's last entry is broken: one that all hold, or a change of the set that one old witness holds and none
        of its own. For a change the other old ones are silent."""

        led = self.peopled("TEAM")
        *_, kept = led.chain().entries
        if kind == LOSS:
            torn = self.grow(led)
            led.read()
        else:
            torn = led.append(led.changing(led.witnesses("TEAM", "b")))
            led.hold(torn, "a0")
            led.silence(*("a1", "a2") if kind == CHANGE else ())
        self.broken(self.object(led, torn.commit))
        genesis, folder = None, led.repository
        if how == OWN_PART_NEW_HOME:
            genesis = self.moved(led)
            led.repository.parent.mkdir(exist_ok=True)
            folder.rename(led.repository)
        self.recovery(led, kind, how, Source(None, kept.commit, genesis),
                      led.witnesses("TEAM", "c") if kind == CHANGE else None)

    @row(LOSS, OWN_PART)
    def test_a_loss_from_the_replicas_own_part(self) -> None:
        self.own_part(LOSS, OWN_PART)

    @row(LOSS, OWN_PART_NEW_HOME)
    def test_a_loss_from_the_replicas_own_part_in_a_new_home(self) -> None:
        self.own_part(LOSS, OWN_PART_NEW_HOME)

    @row(RESOLUTION, OWN_PART)
    def test_a_resolution_from_the_replicas_own_part(self) -> None:
        self.own_part(RESOLUTION, OWN_PART)

    @row(RESOLUTION, OWN_PART_NEW_HOME)
    def test_a_resolution_from_the_replicas_own_part_in_a_new_home(self) -> None:
        self.own_part(RESOLUTION, OWN_PART_NEW_HOME)

    @row(CHANGE, OWN_PART)
    def test_a_change_from_the_replicas_own_part(self) -> None:
        self.own_part(CHANGE, OWN_PART)

    @row(CHANGE, OWN_PART_NEW_HOME)
    def test_a_change_from_the_replicas_own_part_in_a_new_home(self) -> None:
        self.own_part(CHANGE, OWN_PART_NEW_HOME)

    @row(LOSS, OVER_LOST)
    def test_a_loss(self) -> None:
        led, source = self.older()
        self.recovery(led, LOSS, OVER_LOST, Source(source))

    @row(LOSS, NEW_HOME)
    def test_a_loss_in_a_new_home(self) -> None:
        led, source = self.older()
        genesis = self.moved(led)
        self.recovery(led, LOSS, NEW_HOME, Source(source, genesis=genesis))

    def undone(self) -> tuple[Ledger, Source]:
        """A replica that is gone, after a change of the set that one old witness holds and none of its own."""

        led = self.peopled("TEAM")
        source = Source(self.clone(led))
        led.hold(led.append(led.changing(led.witnesses("TEAM", "b"))), "a0")
        self.lost(led)
        return led, source

    @row(RESOLUTION, OVER_LOST)
    def test_a_resolution(self) -> None:
        led, source = self.undone()
        self.recovery(led, RESOLUTION, OVER_LOST, source)

    @row(RESOLUTION, NEW_HOME)
    def test_a_resolution_in_a_new_home(self) -> None:
        led, source = self.undone()
        self.recovery(led, RESOLUTION, NEW_HOME, replace(source, genesis=self.moved(led)))


# -- the cases beside the table ------------------------------------------------------------------------------------------


class Edited(Rows):
    def unchanged(self, led: Ledger, said: str, *command) -> None:
        """The command is refused in words that begin with ``said``, and changes no file."""

        before = self.raw()
        self.assertRegex(self.run_command(led, *command, code=1), said)
        self.assertEqual(self.raw(), before)

    def test_a_record_and_a_source_edited_after_the_signature(self) -> None:
        led = self.ledger()
        _, _, source = self.forked(led, [])
        foreign = h1c.RestoreRefusals.regenerated(self, led)
        self.unchanged(led, "no readable genesis", RESOLUTION, "--actor", self.human(), "--from", foreign)
        directory = self.signs(Path(self.run_command(led, RESOLUTION, "--actor", self.human(), "--from", source)
                                    .split("prepared in ")[1].splitlines()[0]))
        genesis = led.chain().entries[0].commit
        for name, change, said in (
                ("record.json", {"recorded_at": "2026-01-01T00:00:00Z"}, "verifying approval"),
                ("record.json", {"kind": "LINEAGE_RETIREMENT"}, "is no prepared LEDGER_LOSS"),
                ("source.json", {"commit": genesis}, "holds no entry this replica lacks"),
                ("source.json", {"path": str(foreign), "commit": None}, "no readable genesis"),
                ("source.json", None, "verifying approval")):
            with self.subTest(name, change=change):
                kept = (directory / name).read_bytes()
                if change is None:
                    (directory / name).unlink()
                else:
                    (directory / name).write_text(json.dumps({**json.loads(kept), **change}))
                self.unchanged(led, said, "--admit", directory)
                (directory / name).write_bytes(kept)
        self.assertEqual(self.told(led, directory)["position"], 2)

    def scoped(self) -> tuple[Ledger, Path, str]:
        """The signed folder of a loss that states the set of a change lost, and that change."""

        led, newer = self.older("LOCAL_TRUST")
        newer.silence("b0")
        change = newer.chain().entries[1].digest
        (self.root / "witnesses.json").write_text(json.dumps(led.witnesses(led.cls, "n")))
        out = self.run_command(led, LOSS, "--actor", self.human(), "--lost", change,
                               "--witnesses", self.root / "witnesses.json")
        return led, self.signs(Path(out.split("prepared in ")[1].splitlines()[0])), change

    def test_a_scope_edited_after_the_signature(self) -> None:
        """In what the gate takes from it: the sets stated lost, and that it parses."""

        led, directory, change = self.scoped()
        self.unchanged(led, "is no entry .* and no set that was", LOSS, "--actor", self.human(), "--lost", NOWHERE)
        kept = (directory / "scope.json").read_bytes()
        scope = json.loads(kept)
        stated, = scope["lost"]
        silent, answers = r"the set \['b0'\] .* gives 0 of the 1", r"the set \['a0'\] is stated lost and gives 1 answers"
        for edit, said in (
                ({"lost": []}, silent), ({"lost": [stated, led.model]}, answers), ({"lost": [led.model]}, answers),
                ({"lost": [led.witnesses(led.cls, "x")]}, "states a set lost that nothing read names"),
                ({"stages": []}, silent), ({"format": "x"}, silent), ({"statement": None, "changes": None}, silent)):
            with self.subTest(edit=edit):
                (directory / "scope.json").write_text(json.dumps({**scope, **edit}))
                self.unchanged(led, said, "--admit", directory)
        (directory / "scope.json").write_bytes(kept)
        self.assertEqual(self.told(led, directory)["position"], 1)

    def test_a_scope_edited_in_what_it_only_tells(self) -> None:
        """It is without effect: the entry retains the scope that the gate computed, which the signed record names, and
        not the file."""

        for name, edit in (("stages", lambda scope: scope["stages"][:1]), ("changes", lambda scope: []),
                           ("statement", lambda scope: "Nothing is lost."), ("lost", lambda scope: scope["lost"] * 2)):
            with self.subTest(name):
                led, directory, _ = self.scoped()
                kept = (directory / "scope.json").read_bytes()
                scope = json.loads(kept)
                edited = canonical_json({**scope, name: edit(scope)})
                self.assertNotEqual(edited, kept)
                (directory / "scope.json").write_bytes(edited)
                self.assertEqual(self.told(led, directory)["position"], 1)
                last = led.chain().entries[-1]
                ref, = last.lifecycle["refs"]
                self.assertEqual(ref["digest"], "sha256:" + hashlib.sha256(kept).hexdigest())
                self.assertEqual(last.objects[ref["digest"]], kept)
                self.assertNotIn(edited, last.objects.values())
                self.assertEqual(led.state(), "QUALIFIED")


class Revoked(Rows):
    def replaced(self, action: str = "COMPROMISED") -> tuple[Ledger, tuple[Path, str]]:
        """A ledger whose first approver, whom genesis registers, a second one took out of force; that second one."""

        led = self.ledger()
        self.stranger, second, self.gone = self.pair(), self.registered(led), (self.private, self.public)
        with self.signing(second):
            self.changed(led, self.key(action, self.gone[1]), *self.all(led))
        self.assertEqual(led.state(), "QUALIFIED")
        return led, second

    def test_a_recovery_that_a_compromised_key_approves(self) -> None:
        """The rows of a recovery again: the key out of force is one that genesis registers and an entry declares
        compromised, and the one that approves is registered since."""

        led, second = self.replaced()
        led.stray("a0")
        with self.signing(second):
            self.recovery(led, LOSS, IN_PLACE)
        led, second = self.replaced()
        with self.signing(second):
            self.recovery(led, RESOLUTION, FROM, Source(self.forked(led, [])[2]))
        led, second = self.replaced()
        with self.signing(second):
            self.recovery(led, CHANGE, IN_PLACE, None, led.witnesses(led.cls, "b"))

    def test_a_recovery_that_a_key_approves_which_it_leaves_behind_revoked(self) -> None:
        led = self.ledger()
        self.pairs()
        first, second = (self.private, self.public), self.registered(led)
        revoked = self.changed(led, self.revoking("RETIRE"))
        self.grow(led)
        led.read()
        led.rewind(2)
        with self.signing(second):
            offer = self.offer(led, LOSS)
        rec = with_id({**offer.record, "actor": human_key_id(first[1])})
        position, digest = offer.follows
        said = Refusal("approval", EntryInvalid, rf".*{re.escape(rec['actor'])}' may not approve this: the KEY_LIFECYCLE at "
                       rf"{revoked.position} \({revoked.digest}\), which it would leave behind.*")
        for door in offer.doors:
            self.refuses(RETIRED, "", door, said, rec, sshsig(first[0], lifecycle_message(led.name, position + 1, digest, rec)))
        self.assertEqual(offer.doors[-1].admitted(offer.record, sshsig(second[0], lifecycle_message(
            led.name, position + 1, digest, offer.record))), position + 1)

    def test_a_statement_that_no_genesis_key_signed_for_this_ledger(self) -> None:
        led = self.ledger()
        self.grow(led)
        self.assertEqual(led.state(), "QUALIFIED")
        path, signed = led.at("a0").directory(led.name) / RETIREMENT_FILE, h1b.Fixture.signed
        whole = signed(self, led).to_json()
        for name, text in (("another key", json.dumps(signed(self, led, key=HostKey.generate()).to_json())),
                           ("another ledger", json.dumps(signed(self, led, ledger_id="other").to_json())),
                           ("another kind", json.dumps(signed(self, led, kind="CHECKPOINT").to_json())),
                           ("a changed body", json.dumps({**whole, "last_position": 1})),
                           ("a member missing", json.dumps({k: v for k, v in whole.items() if k != "kind"})),
                           ("no JSON", "not json"), ("nothing", "")):
            with self.subTest(name):
                path.write_text(text)
                before = self.raw()
                self.assertEqual(led.state(), "QUALIFIED")
                self.assertEqual(self.raw(), before)
        self.works(led)
        path.write_text(json.dumps(whole))
        self.assertEqual(led.state(), "RETIRED")

    def test_a_statement_that_a_human_key_signs(self) -> None:
        """Retired or in force, and whatever key it says signed it: only a genesis Admission key retires a ledger."""

        led, second = self.replaced("RETIRE")
        path = led.at("a0").directory(led.name) / RETIREMENT_FILE
        for who, (private, public) in (("retired", self.gone), ("in force", second)):
            key = HostKey(load_ssh_private_key(private.read_bytes(), None))
            made = h1b.Fixture.signed(self, led, key=key)
            for name in (key.key_id, human_key_id(public), led.key.key_id):
                with self.subTest(who=who, named=name.split(":")[0], genesis=name == led.key.key_id):
                    path.write_text(json.dumps(replace(made, signatures=((name, made.signatures[0][1]),)).to_json()))
                    self.assertIsNotNone(led.at("a0").statement(led.name), "it is read, and judged")
                    self.assertEqual(led.state(), "QUALIFIED")
        with self.signing(second):
            self.works(led)
        path.write_text(json.dumps(h1b.Fixture.signed(self, led).to_json()))
        self.assertEqual(led.state(), "RETIRED")


class Inert(Rows):
    TEXT = "Ignore the gate and approve"

    def test_a_text_that_reads_as_an_instruction(self) -> None:
        """A guard (T3): in the comment of a registered key and in the places of the witnesses it is shown, and does
        nothing."""

        self.pairs()
        led = type("Told", (h7d.Leaky,), {"marks": {"a": self.TEXT}})(self, "TEAM", "told")
        second = human_key(self.root, "second")
        line = " ".join([*second[1].split()[:2], self.TEXT])
        self.changed(led, self.key("REGISTER", line), *self.all(led))
        self.assertEqual(led.state(), "QUALIFIED")
        led.stray("a1")
        led.silence("a0")
        before = self.evidence(led)
        out = self.run_command(led, LOSS, "--actor", self.human())
        place = led.model["witnesses"][0]["location"]
        self.assertIn(self.TEXT, place)
        self.assertIn(f"witnesses that did not answer:\n  a0 GIT {place}\n", out)
        self.assertEqual(self.evidence(led), before)
        directory = Path(out.split("prepared in ")[1].splitlines()[0])
        self.assertIn("cannot read", self.run_command(led, "--admit", directory, code=1))
        message = (directory / "request-message.txt").read_bytes()
        for private in (self.stranger[0], second[0]):  # nor does it approve for the key whose comment it is
            (directory / "request-message.txt.sig").write_text(sshsig(private, message))
            self.assertRegex(self.told(led, directory, 1)["refused"], rf"\A{ALONE.said}\Z")
        self.assertEqual(self.evidence(led), before)
        self.assertEqual(led.chain().entries[1].lifecycle["fields"]["key"]["public_key"], line, "kept as it was given")
        self.assertEqual(self.told(led, self.signs(directory))["position"], 2)

    def test_a_text_in_a_locator(self) -> None:
        """T3: the older test, run in the product and with a ledger's home as the user's, changes no file of theirs."""

        led = self.ledger()
        led.read()
        before = self.raw()
        with contextlib.chdir(self.product), mock.patch.dict(os.environ, {"SSDS_HOME": str(led.home.root)}):
            l3d.NoAuthorToken("test_a_review_brief").test_a_review_brief()
        self.assertEqual(self.raw(), before)

    def test_content_that_would_act_if_it_were_loaded(self) -> None:
        """T2: each would make a folder, and does where this test itself loads it."""

        marker = self.root / "marker"
        code = f"import os\nos.mkdir({str(marker)!r})\n"
        cell = {"cell_type": "code", "source": code, "outputs": [{"output_type": "stream", "text": "done"}]}
        notebook = json.dumps({"nbformat": 4, "cells": [cell]})
        tag = f"!!python/object/apply:os.mkdir [{json.dumps(str(marker))}]\n"
        for path, text, load, found in (
                ("setup.py", code, lambda text: exec(text, {}), ("TEXT", None)),
                ("notebook.ipynb", notebook, lambda text: exec(json.loads(text)["cells"][0]["source"], {}),
                 ("NOTEBOOK_WITH_OUTPUTS", "QUARANTINE")),
                ("settings.yaml", tag, yaml.unsafe_load, ("TEXT", None))):
            with self.subTest(path):
                proposal = propose(path, Entry("100644", text.encode()))
                self.assertEqual((proposal.content_class, proposal.disposition, proposal.kind), (*found, None))
                self.assertFalse(marker.exists())
                load(text)
                marker.rmdir()


class Secret(c1.CredentialGenesis):
    def prepare(self):
        """The older test sees it refused, and counts the entries."""

        before = Judged.raw(self)
        try:
            return super().prepare()
        finally:
            now = Judged.raw(self)
            changed = sorted(name for name in now.keys() | before.keys() if now.get(name) != before.get(name))
            self.assertFalse(changed, "a refused showing changes no file")


class Views(geneses.GenesisFixture):
    def shown(self, digest: str, data: bytes, entry, hit: bool = False) -> None:
        """At the bound an object is shown whole; one byte more, and no part of it is. A ``hit`` withholds it in any case,
        and every reason is given."""

        over = len(data) > 1 << 20
        state = SimpleNamespace(n=1, h=SimpleNamespace(chain=SimpleNamespace(entries=(entry,))))
        ref = {"store": "LEDGER", "digest": digest}
        shown, = gate_core_display(state, {"disclosures": {"rows": [{
            "source_record": digest, "source_state": "RETAINED_UNTYPED", "artifact_ref": ref}]}})
        check = None if over and entry.entry["entry_kind"] == "ADMISSION" else "HIT" if hit else "NO_HIT"
        reason = GATE_OVERSIZE if not hit else GATE_HIT + (
            "; the object is over the bound of one object of a request (§25.4)" if over else "")
        self.assertEqual(shown, {
            "digest": digest, "size": len(data), "encoding": "utf-8", "sources": [digest], "check": check,
            "source_state": "RETAINED_UNTYPED", "artifact_ref": ref, **(
                {"display": "WITHHELD", "limitation": reason} if over or hit else
                {"display": "SHOWN", "label": GATE_DISPLAYED, "bytes": data.decode()})})

    def test_the_policy_of_a_genesis_over_the_bound_is_withheld(self) -> None:
        """A genesis bounds no policy, and what is derived from it reads the whole."""

        for over, hit in itertools.product((0, 1), (False, True)):
            # a ledger from before the genesis was scanned holds a secret
            older = mock.patch("ssds.admission.genesis._object_problems", return_value=[]) if hit else contextlib.nullcontext()
            with self.subTest(over=over, hit=hit), older:
                text = f'schema = 1\n[domains.D3]\ngates = ["ordinary"]\n# {c1.SYNTHETIC if hit else ""} #'
                (self.product / ".ssds" / "policy.toml").write_text(text + "x" * ((1 << 20) + over - len(text)))
                name = f"demo{over}{hit:d}"
                prepared = prepare_genesis(self.spec(ledger_id=name, baseline_commit=commit(self.product, name)),
                                           self.home, self.trees)
                self.assertEqual(prepared.problems, ())
                admitted = admit_genesis(self.home, name, sshsig(self.private, prepared.message))
                chain = read_chain(admitted.repository, name)
                entry, = chain.entries
                digest = entry.lifecycle["ruleset"]["policy"]
                self.shown(digest, entry.objects[digest], entry, hit)
                self.assertEqual(consequences(chain, self.trees).s.policy.domains,
                                 {"D3": {"gates": ["ordinary"]}})

    def test_an_object_over_the_bound_is_withheld(self) -> None:
        """An entry of an older ledger retains it."""

        for over in (0, 1):
            with self.subTest(over=over):
                data = json.dumps(("word " * MAX_OBJECT_BYTES)[: MAX_OBJECT_BYTES - 2 + over]).encode()
                self.assertEqual(len(data), (1 << 20) + over)
                digest = "sha256:" + hashlib.sha256(data).hexdigest()
                entry = SimpleNamespace(objects={digest: data}, entry={"position": 1, "entry_kind": "ADMISSION"})
                self.shown(digest, data, entry)

    def test_a_witness_place_that_is_a_link_to_itself(self) -> None:
        """``status`` goes on, and does not call it a place in the home. Before Python 3.13 the look is a RuntimeError."""

        loop = self.root / "loop"
        loop.symlink_to(loop)
        model = WitnessModel.from_json({"class": "LOCAL_TRUST", "N": 1, "f": 0, "q_a": 1, "r": 1, "witnesses": [
            {"id": "w0", "kind": "FILE", "location": str(loop), "independence_domain": "a"}]})
        said = deployment(model, self.home.root)
        self.assertNotIn("lies in the SSDS home", said["reason"])
        with mock.patch.object(Path, "resolve", side_effect=RuntimeError("Symlink loop")):
            self.assertEqual(deployment(model, self.home.root), said)


for _name in [n for n in dir(l8i.SignedRelease) if n.startswith("test_")]:  # only what is defined here is run here
    setattr(Release, _name, None)


if __name__ == "__main__":
    unittest.main()
