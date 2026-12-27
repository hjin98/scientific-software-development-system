"""Phase H part H7f: an approval that was not given for the record at hand admits nothing (plan §3.9, H7R7; Manual §25.1,
§25.2; catalogue §23.2). ``TABLE`` says, for every kind of record that a person approves and every way it is handed in, what
each form of forged or replayed approval meets; its kinds are the schema's. Each row runs through the real gate, and through
``ssds admission recover --admit`` where that command takes the kind. Its last step is the same record approved by its human,
which is admitted: nothing but the approval stood against it. Human and Admission keys are throwaway ones of the fixtures."""

from __future__ import annotations

import importlib
import inspect
import json
import re
import shutil
import unittest
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from unittest import mock

from ssds.admission.engine import OPT_IN_LIFECYCLE, Admission, AdmissionHalted, EntryInvalid, RetirementRefused, Source
from ssds.admission.genesis import AdmissionHome, GenesisRefused, admit_genesis, host_key, prepare_genesis
from ssds.admission.lifecycle import ACTIONS
from ssds.admission.ruleset import prepare_adoption
from ssds.ledger.evolution import read_declarations
from ssds.ledger.qualification import RECOVERY_RECORDS
from ssds.ledger.read import human_key_id, ledger_ref, lifecycle_message, read_chain, with_id
from ssds.ledger.schema import KINDS, LIFECYCLE_TIER
from ssds.ledger.signatures import HostKey

from ._fixtures import git, human_key, record, sshsig
from . import test_admission_genesis as geneses
from . import test_admission_requests as requests
from . import test_gate_lift_l8i_release as l8i
from . import test_gate_lift_l9h_adoption as l9h
from . import test_gate_source_schema2 as schema2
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
class Held:
    """A cell that an older test judges already, with the ref, the mark and the witnesses' files compared."""

    test: str


@dataclass(frozen=True)
class NotThere:
    """A cell that cannot exist, and why."""

    why: str


#: ``Admission._approved``: on the replica's own chain, and on one of two sides (HR14).
BOTH = Refusal("approval", EntryInvalid, re.escape(h2e.UNAPPROVED))
ALONE = Refusal("approval", EntryInvalid, re.escape(h2e.UNAPPROVED.removesuffix(", by a key in force on both sides (HR14)")))


def cells(every, **others) -> dict[str, Refusal | Held | NotThere]:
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

IN_PLACE, STEP_BACK, FROM, OVER_LOST, NEW_HOME = (
    "in place", "a step back with --head", "with --from", "with --from over a lost replica",
    "with --from and --genesis in a new home")

#: By kind, with the action of a key's record, and by how the record is handed in. What is no record of a recovery takes no
#: ``--from``: ``Elsewhere.test_no_other_kind_takes_a_source`` asks for each.
TABLE: dict[tuple[str, str], dict[str, Refusal | Held | NotThere]] = {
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
    (CHANGE, STEP_BACK): cells(BOTH, replay=STEPPED),
    (LOSS, IN_PLACE): cells(ALONE, replay=state(LOSS)),
    (LOSS, FROM): cells(BOTH, replay=SPENT),
    (LOSS, OVER_LOST): cells(BOTH, replay=SPENT),
    (LOSS, NEW_HOME): cells(BOTH, replay=SPENT),
    (RESOLUTION, IN_PLACE): cells(ALONE, replay=state(RESOLUTION)),
    (RESOLUTION, FROM): cells(
        BOTH, replay=SPENT,
        unregistered=Held("test_phase_h_h2b.Approvers.test_a_key_that_the_source_alone_knows"),
        retired=Held("test_phase_h_h1c.Approvals.test_the_approver_is_in_force_on_both_sides")),
    ("LINEAGE_RETIREMENT", IN_PLACE): cells(ALONE, replay=RETIREMENT),
    # no approval opens these
    ("TRUST_MECHANISM_CHANGE", IN_PLACE): closed(
        "a lifecycle record of kind 'TRUST_MECHANISM_CHANGE' is not admitted through this path"),
    ("LINEAGE_MIGRATION", IN_PLACE): closed("the lifecycle record cannot be admitted: .*equal-state qualification.*"),
    ("REPLICA_REDESIGNATION", IN_PLACE): closed(state("REPLICA_REDESIGNATION").said, AdmissionHalted)}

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
        self.assertEqual({kind for kind, _ in TABLE}, names)
        self.assertEqual({kind for kind, how in TABLE if how != IN_PLACE}, RECOVERY_RECORDS)
        self.assertEqual(sorted(RUN), sorted(TABLE))
        for where, row in TABLE.items():
            self.assertEqual(tuple(row), FORMS, where)

    def test_the_older_tests_that_the_table_names_are_there(self) -> None:
        held = [cell.test for row in TABLE.values() for cell in row.values() if isinstance(cell, Held)]
        self.assertEqual(len(held), 2)
        for name in held:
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

    def recovery(self, led: Ledger, kind: str, how: str, source: Source | None = None, witnesses: dict | None = None,
                 lost: tuple[str, ...] = ()) -> None:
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
                                                   objects={} if prepared.scope is None else {"scope": prepared.scope})

        self.judged(kind, how, Offer(led.name, (follows["position"], follows["digest"]), rec, (
            self.gate(gate), self.commanded(led, directory, source and source.genesis)), led.chain))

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
        self.recovery(led, CHANGE, IN_PLACE, witnesses=led.witnesses(led.cls, "b"))

    @row(LOSS)
    def test_a_loss(self) -> None:
        led = self.peopled()
        led.stray("a0")
        self.recovery(led, LOSS, IN_PLACE)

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

    @row(LOSS, OVER_LOST)
    def test_a_loss(self) -> None:
        led, source = self.older()
        self.recovery(led, LOSS, OVER_LOST, Source(source))

    @row(LOSS, NEW_HOME)
    def test_a_loss_in_a_new_home(self) -> None:
        led, source = self.older()
        genesis = self.moved(led)
        self.recovery(led, LOSS, NEW_HOME, Source(source, genesis=genesis))


for _name in [n for n in dir(l8i.SignedRelease) if n.startswith("test_")]:  # only what is defined here is run here
    setattr(Release, _name, None)


if __name__ == "__main__":
    unittest.main()
