"""Phase H part H2a (plan §3.4, HR27; finding S-26): every authenticated entry gets an answer. An entry is judged at its
place in the chain, a value of any kind in it is a fault like every other, a newer version is told before anything else,
and nothing is current, issued or recovered at or past an entry that cannot be read. Expected values are Manual §3.6's
and §5.7's and the reading's own."""

from __future__ import annotations

import contextlib
import copy
import functools
import hashlib
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from ssds.admission.engine import AdmissionHalted
from ssds.admission.genesis import host_key
from ssds.admission.request import EntryInvalid
from ssds.cli import RECOVERY_REFUSALS, HomeAccess
from ssds.dispatcher.consult import consultation
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.requests import reissue, reissues
from ssds.dispatcher.schedule import NotIssuable, issue, observe, ready, task_id
from ssds.interface.operations import Session
from ssds.ledger.append import append_entry, create_ledger_repository, write_checkpoint, write_retirement
from ssds.ledger.evolution import read_declarations
from ssds.ledger.qualification import (RECOVERY_RECORDS, RETIREMENT_FILE, SCOPE_FORMAT, Checkpoint, FileWitness, Notice,
                                       RetirementStatement, Scope, abandonments, checkpoint_body, checkpoint_message,
                                       currentness, lineage_witnesses, retirement_message)
from ssds.ledger.read import ChainRejected, RawEntry, entry_digest, ledger_ref, read_chain, read_raw, verify_chain, with_id
from ssds.ledger.schema import CUTOVER_RULESET, KINDS
from ssds.ledger.signatures import HostKey, entry_message

from . import test_phase_f_step8a as schedule
from . import test_phase_f_step8g_ii as retained
from . import test_phase_h_h1b as ledgers
from ._fixtures import RULESET, entry, genesis_record, git, human_key, record, sshsig
from .test_phase_g_step8d import PRODUCER_GIT, Consultation, ProducerMixin

D, C = "sha256:" + "a" * 64, "c" * 40
REV, TRIPLE = {"unit": "guide", "rev": D}, {"subject": "guide", "scope_id": D, "rev": D}
RECORD, UNITS = {"record": D}, {"units": ["guide"]}
REPORT = {"materiality": "ROUTINE", "blocking": False}
MODEL = {"class": "LOCAL_TRUST", "N": 1, "q_a": 1, "r": 1, "f": 0,
         "witnesses": [{"id": "w1", "kind": "FILE", "location": "/w"}]}
HEAD = {"position": 9, "digest": D, "status": "PROVED_NEVER_ADMITTED"}

#: One sound record of every kind that an entry carries: its target, its outcome, and each of its kind's fields that such
#: a record may have. GENESIS is the fixture's own.
SOUND = {
    "ACCEPTANCE": (TRIPLE, "PASS", {}),
    "REVIEW": ({"transformation": D}, "PASS", {"memory_uncertainty": {"obligation": "o", "cause": "ABSENT"},
                                               "offer_acceptance": ["guide.md"]}),
    "CONFORMANCE": ({"transformation": D}, "CONFORMANT", {}),
    "EQUIVALENCE": ({"unit": "guide", "from": D, "to": D, "class": "EDITORIAL"}, "EQUIVALENT", {}),
    "COMPLETENESS": ({"scope": ["guide"], "classes": ["DEF"], "membership": D}, "COMPLETE", {}),
    "EVIDENCE_ASSESSMENT": ({"realization": D, "obligation": "o"}, "PASS", {
        "mode": "ORDINARY", "reading": REV, "failing_outputs": [], "observations": []}),
    "IMMATERIALITY": ({"records": [D]}, "IMMATERIAL", {}),
    "PLAN_ACCEPTANCE": (UNITS, "ACCEPTED", {"objective": REV, "items": [REV]}),
    "INTAKE_CLASSIFICATION": ({"paths": ["a"]}, "PROPOSED", {"kind": "D3"}),
    "INTAKE_DISPOSITION": ({"absorption": D}, "QUARANTINE", {"paths": ["a"]}),
    "LEGACY_ACCEPTANCE": (TRIPLE, "IMPORTED", {"legacy": ["x"]}),
    "EXTERNAL_ACCEPTANCE": (TRIPLE, "IMPORTED", {}),
    "RECONSTRUCTION_PROPOSAL": (TRIPLE, "PROPOSED", {"status": "PARTIAL"}),
    "TASK_RESULT": ({"task": "t"}, "COMPLETE", {"slots": {}, "offers": [D]}),
    "FINDING": (UNITS, None, REPORT), "AMENDMENT_REQUEST": (UNITS, None, REPORT), "BLOCKER": (UNITS, None, REPORT),
    "HUMAN_QUESTION": (UNITS, None, REPORT),
    "COORDINATION_DECISION": (UNITS, "PARTITION", {"tasks": ["t"]}),
    "MATERIALITY_RECLASSIFICATION": (RECORD, "ROUTINE", {}),
    "HUMAN_DECISION": ({"obligation": "o"}, "ANSWER", {"content_ref": {"digest": D}}),
    "GATE_DECISION": ({"gate": "g", "subject": TRIPLE, "core": D}, "ACCEPT", {
        "adequacy": "ADEQUATE", "qualification": "QUALIFIED", "qualifying": [D]}),
    "PRODUCT_SCOPE_ACCEPTANCE": (REV, "ACCEPTED", {}),
    "LINEAGE_ATTESTATION": (RECORD, "HUMAN_ATTESTED_FRESH", {}),
    "NON_AUTHORSHIP_ATTESTATION": (RECORD, "NOT_AUTHOR", {}),
    "CHALLENGE": (RECORD, None, {"blocking": True, "serious": False, "inquiry": "EXPLORATORY", "locus": "guide",
                                 "materiality": "ROUTINE"}),
    "ADJUDICATION": (RECORD, "UPHELD", {}), "WITHDRAWAL": (RECORD, None, {}),
    "RISK_OVERRIDE": (RECORD, None, {"continuation": {"subjects": ["guide"], "items": [], "kinds": []}}),
    "CONTINUITY_ATTESTATION": ({"loss": D}, None, {"scope_form": "COMPLEMENT", "listed": [], "evidence": [D]}),
    "REALIZATION": ({"spec": REV, "claim": []}, "COMPLETE", {"execution": {}, "configuration": {}, "evaluated": D}),
    "CHECK_EXECUTION": ({"obligation": "o", "candidate": C}, "CLEAN", {"template": "T", "tool": "x", "params": {}}),
    "EXTERNAL_CONSULTATION": (TRIPLE, "ACCEPTED", {
        "ledger": D, "checkpoints": [], "head": D, "of": TRIPLE, "repository": "file:///r",
        "newer": {**TRIPLE, "rev": "sha256:" + "b" * 64}}),
    "ANALYZER_OUTPUT": ({"analyzer": "a", "inputs": []}, None, {"output": D}),
    "AVAILABILITY": ({"digest": D}, "AVAILABLE", {}),
    "CUSTODY_ENUMERATION": ({"runner": "r"}, None, {"runs": [D]}),
    "INTAKE_OFFER": ({"commit": C, "base": C}, None, {}),
    "RULESET_ADOPTION": (None, None, {"system": CUTOVER_RULESET, "policy": D, "analyzers": [],
                                      "doctrine": {"version": "7.2.1", "source": C}}),
    "SCHEMA_MIGRATION": (None, None, {"to": 2, "rules": read_declarations()}),
    "MODE_TRANSITION": (None, None, {"subject": "guide", "from": {"mode": "NATIVE", "ruleset": CUTOVER_RULESET},
                                     "to": {"mode": "LEGACY", "protocol": "7.2.1"},
                                     "baseline": {"protocol": "7.2.1", "public_source": "NONE", "recovery": C}}),
    "LEGACY_RELEASE": (None, None, {"scope": ["guide"]}),
    "KEY_LIFECYCLE": (None, None, {"action": "COMPROMISED", "key": {"role": "ISSUE", "id": "k"}, "from_position": 1,
                                   "outstanding": []}),
    "TRUST_MECHANISM_CHANGE": (None, None, {"mechanism": {}}),
    "PROJECT_FORK": (None, None, {"project": "p", "repositories": []}),
    "REPOSITORY_IDENTITY": (None, None, {"repositories": ["file:///r"]}),
    "REPLICA_REDESIGNATION": (None, None, {"location": {}}),
    "WITNESS_SET_REDESIGNATION": (None, None, {"witnesses": MODEL, "continues_from": D}),
    "LEDGER_LOSS": (None, None, {"retained": {"position": 1, "digest": D}, "abandoned": [HEAD], "report": D,
                                 "controls": {"witnesses": MODEL, "trust_roots": {}, "ruleset": {}}}),
    "FORK_RESOLUTION": (None, None, {"abandoned": [HEAD]}),
    "LINEAGE_MIGRATION": (None, None, {"predecessor": {}}),
    "LINEAGE_RETIREMENT": (None, None, {"successor": {"ledger_id": "next", "genesis_digest": D}}),
    "REDACTION_NOTICE": (None, None, {"objects": [D]}),
}
#: The other forms of a mode transition, whose fields exclude one another.
FORMS = ({"subject": "guide", "mode": {"mode": "UNGOVERNED"}},
         {"unit": "guide", "from": {"mode": "LEGACY", "protocol": "7.2.1"}, "to": {"mode": "UNGOVERNED"},
          "quiescence": []})

#: One value of each JSON type, a number that is no integer beside an integer.
VALUES = {"null": None, "boolean": True, "integer": 7, "number": 1.5, "string": "text", "array": [[]], "object": {"x": []}}
#: The members whose sound values are of more than one type.
UNIONS = {"frame": {"string", "object"}, "binding": {"null", "object"}, "provenance": {"null", "object"},
          "evaluated": {"null", "string"}, "locus": {"null", "string"}, "obs": {"null", "string"},
          "admission": {"null", "object"}, "absorption": {"null", "object"}, "lifecycle": {"null", "object"}}


def kind_of(value) -> str:
    return next(name for name, of in (("null", type(None)), ("boolean", bool), ("integer", int), ("number", float),
                                      ("string", str), ("array", list), ("object", dict)) if isinstance(value, of))


def wrong(member: str, sound) -> list:
    """One value of each type that ``member`` never has."""

    return [(name, v) for name, v in VALUES.items() if name not in UNIONS.get(member, {kind_of(sound)})]


#: The members that readers take from inside the objects of a recovery record or a retirement.
_SET = [*((name,) for name in ("class", "N", "q_a", "r", "f", "witnesses")),
        *(("witnesses", 0, name) for name in ("id", "kind", "location"))]
TAKEN = [("LINEAGE_RETIREMENT", ("successor", name)) for name in ("ledger_id", "genesis_digest")] \
    + [(kind, ("abandoned", 0, name)) for kind in ("LEDGER_LOSS", "FORK_RESOLUTION") for name in HEAD] \
    + [("LEDGER_LOSS", ("retained", "position")), ("LEDGER_LOSS", ("controls", "witnesses"))] \
    + [(kind, (*at, *path)) for kind, at in (("LEDGER_LOSS", ("controls", "witnesses")),
                                             ("WITNESS_SET_REDESIGNATION", ("witnesses",))) for path in _SET]


def at(fields: dict, path: tuple):
    return functools.reduce(lambda found, name: found[name], path, fields)


def changed(fields: dict, path: tuple, value=None, *, absent: bool = False) -> dict:
    """A copy of ``fields`` with ``value`` at ``path``, or without that member."""

    out = copy.deepcopy(fields)
    if absent:
        del at(out, path[:-1])[path[-1]]
    else:
        at(out, path[:-1])[path[-1]] = value
    return out


def text(body: dict) -> bytes:
    """``body`` in the canonical form's order and spacing, for values that form refuses, too."""

    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8", "surrogatepass")


def identified(rec: dict) -> dict:
    """``rec`` under its own identity, where it has one: then only what was changed in it is wrong."""

    try:
        return with_id(rec)
    except (ValueError, RecursionError):
        return rec


class Chains(unittest.TestCase):
    """Chains of signed entries in memory, given to the one owner that reads every chain."""

    @classmethod
    def setUpClass(cls) -> None:
        with tempfile.TemporaryDirectory() as folder:
            line = human_key(Path(folder))[1]
        cls.key = HostKey.generate()
        body = genesis_record(cls.key, line, Path("/w"), C)
        cls.genesis = with_id({**body, "ruleset": {**RULESET, "system": CUTOVER_RULESET}})

    def raw(self, position: int, body: dict | bytes, before: RawEntry | None = None) -> RawEntry:
        """A signed entry: ``body``, or the bytes that stand for it."""

        data = body if isinstance(body, bytes) else text(body)
        return RawEntry(f"{position:040x}", () if before is None else (before.commit,),
                        {"entry.json": data, "entry.sig": self.key.sign(entry_message(data))})

    def after(self, raws: list[RawEntry], change: dict | None = None, **more) -> RawEntry:
        """The next entry, an absorption unless ``more`` says otherwise, with its members ``change``d."""

        last = raws[-1] if raws else None
        prev = entry_digest(last.files["entry.json"], last.files["entry.sig"]) if last is not None else None
        body = entry("demo", len(raws), prev, self.key,
                     **(more or {"kind": "ABSORPTION", "obs": C, "absorption": {"fence": None}}))
        return self.raw(len(raws), {**body, **(change or {})}, last)

    def start(self) -> list[RawEntry]:
        """Two good entries, the genesis and one more."""

        raws = [self.carrying([], "GENESIS", self.genesis)]
        return [*raws, self.after(raws)]

    def carrying(self, raws: list[RawEntry], kind: str, rec: dict | None = None, refused: list | None = None,
                 **change) -> RawEntry:
        """The next entry, which carries ``rec``, a sound record of ``kind`` where none is given; an admission may carry
        none, but what it ``refused``."""

        if rec is None:
            target, outcome, fields = SOUND[kind]
            rec = record(kind, target=target, outcome=outcome, fields=fields)
        if KINDS[kind].tier == "lifecycle":
            return self.after(raws, change, lifecycle=rec, obs=C if raws else None)
        admission = {"request_id": D, "decision": "ACCEPT", "reasons": [], "base_commit": C, "admitted_commit": C,
                     "adopted_deltas": [], "integrates": None, "refused": refused or []}
        return self.after(raws, change, kind="ADMISSION", obs=C, admission=admission, records=[] if refused else [rec])

    def ends(self, raws: list[RawEntry]):
        """The chain that ends in the last entry of ``raws``, and the one that a good entry goes on."""

        yield verify_chain("demo", raws)
        yield verify_chain("demo", [*raws, self.after(raws)])

    def halted(self, raws: list[RawEntry]) -> None:
        for chain in self.ends(raws):
            self.assertEqual((chain.halt, chain.unreadable), (len(raws) - 1, None))
            self.assertEqual((len(chain.entries) >= len(raws), bool(chain.halt_reasons)), (True, True))

    def unread(self, raws: list[RawEntry], newer: bool) -> None:
        for chain in self.ends(raws):
            at = len(raws) - 1
            self.assertEqual((chain.halt, chain.unreadable, chain.newer), (None, at, at if newer else None))

    def rejected(self, raws: list[RawEntry]) -> None:
        with self.assertRaises(ChainRejected):
            verify_chain("demo", raws)


class Members(Chains):
    """§5.7: a value of a type its member never has halts the chain at its place; a wrong ``prev`` or ``host_key_id``
    is no authenticated entry."""

    def sound(self):
        """Every kind of record, and every form of the one kind whose fields exclude one another."""

        for kind in sorted(SOUND):
            target, outcome, fields = SOUND[kind]
            for form in [fields, *(FORMS if kind == "MODE_TRANSITION" else [])]:
                rec = record(kind, target=target, outcome=outcome, fields=form)
                yield kind, with_id({**rec, "provenance": {"locator": "file:///r"}}) if kind == "INTAKE_OFFER" else rec
        yield "GENESIS", self.genesis

    def placed(self, kind: str, rec: dict) -> list[RawEntry]:
        """The chain whose last entry carries ``rec``; a genesis is the first."""

        raws = [] if kind == "GENESIS" else self.start()
        return [*raws, self.carrying(raws, kind, rec)]

    def holding(self, kind: str, fields: dict) -> list[RawEntry]:
        """The chain whose last entry carries a record of ``kind`` with ``fields``."""

        return self.placed(kind, identified({**record(kind, target=None), "fields": fields}))

    def good(self, raws: list[RawEntry]):
        chain = verify_chain("demo", raws)
        self.assertEqual((chain.halt, chain.unreadable), (None, None), chain.halt_reasons)
        return chain

    def test_the_sound_records_are_of_every_kind_and_every_field(self) -> None:
        found: dict[str, set] = {}
        for kind, rec in self.sound():
            found.setdefault(kind, set()).update(rec["fields"])
            chain = verify_chain("demo", self.placed(kind, rec))
            self.assertEqual((chain.halt, chain.unreadable), (None, None), chain.halt_reasons)
        self.assertEqual(found, {kind: set(spec.fields) - ({"repositories"} if kind == "GENESIS" else set())
                                 for kind, spec in KINDS.items()})

    def test_every_member_of_an_entry(self) -> None:
        raws = self.start()
        for name, last in (("ABSORPTION", self.after(raws)), ("ADMISSION", self.carrying(raws, "WITHDRAWAL")),
                           ("LIFECYCLE", self.carrying(raws, "KEY_LIFECYCLE"))):
            body = json.loads(last.files["entry.json"])
            for member in sorted(set(body) - {"schema"}):
                for of, value in wrong(member, body[member]):
                    with self.subTest(name, member=member, of=of):
                        changed = [*raws, self.raw(2, {**body, member: value}, raws[-1])]
                        (self.rejected if member in ("prev", "host_key_id") else self.halted)(changed)

    def test_every_member_of_every_record(self) -> None:
        for kind, rec in self.sound():
            changes = [(name, of, {**rec, name: value}) for name in sorted(set(rec) - {"schema"})
                       for of, value in wrong(name, rec[name])]
            changes += [(name, of, {**rec, "fields": {**rec["fields"], name: value}}) for name in sorted(rec["fields"])
                        for of, value in wrong(name, rec["fields"][name])]
            for name, of, changed in changes:
                with self.subTest(kind, member=name, of=of):
                    raws = self.placed(kind, changed if name == "id" else identified(changed))
                    # without its trust roots a genesis gives no key to authenticate anything with
                    (self.rejected if kind == "GENESIS" and name in ("fields", "trust_roots") else self.halted)(raws)

    def test_the_keys_of_a_genesis(self) -> None:
        """What a genesis declares under ``admission_keys`` gives its keys, or rejects the chain."""

        good = self.genesis["fields"]["trust_roots"]["admission_keys"]
        for name, keys in (("null", None), ("a number", 5), ("an object", {"id": "k"}), ("a string", "k"),
                           ("another member", [*good, 5]), ("a key that is no string", [{**good[0], "public_key": 5}]),
                           ("an identifier that is a list", [{**good[0], "id": []}])):
            fields = {**self.genesis["fields"], "trust_roots": {"admission_keys": keys}}
            with self.subTest(name):
                self.rejected(self.placed("GENESIS", with_id({**self.genesis, "fields": fields})))
        fields = {**self.genesis["fields"], "trust_roots": {"admission_keys": 5}}
        raws = [*self.start(), self.carrying(self.start(), "GENESIS", with_id({**self.genesis, "fields": fields}))]
        self.assertEqual(len(verify_chain("demo", [*raws, self.after(raws)]).entries), 4)  # it changes no key

    def test_what_is_read_inside_a_recovery_record(self) -> None:
        """A member that a reader takes from inside a recovery record or a retirement is one like every other: without
        it, or with another type, the record halts the chain. What nobody reads there says nothing."""

        for kind, path in TAKEN:
            good = at(SOUND[kind][2], path)
            number = type(good) is int
            values = [(of, value) for of, value in wrong(path[-1], good) if not (number and value is True)]  # it equals 1
            for of, value in values + [("negative", -1)] * number:
                with self.subTest(kind, member=path, of=of):
                    self.halted(self.holding(kind, changed(SOUND[kind][2], path, value)))
            if path[0] != "retained":  # its place has a default
                with self.subTest(kind, member=path, of="absent"):
                    self.halted(self.holding(kind, changed(SOUND[kind][2], path, absent=True)))
            for name, fields in (("another member", changed(SOUND[kind][2], (*path[:-1], "note"), [1])),
                                 *([("true", changed(SOUND[kind][2], path, True))] if number else [])):
                with self.subTest(kind, member=path, sound=name):
                    self.good(self.holding(kind, fields))
        self.good(self.holding("LEDGER_LOSS", {**SOUND["LEDGER_LOSS"][2], "retained": {}, "abandoned": []}))

    def test_a_set_that_is_not_sound(self) -> None:
        """A witness set with every member and no sound quorums is no halt (F59): nothing qualifies under it."""

        for kind in ("WITNESS_SET_REDESIGNATION", "LEDGER_LOSS"):
            path = ("witnesses",) if kind != "LEDGER_LOSS" else ("controls", "witnesses")
            for name, value in (("class", "OTHER"), ("N", 7), ("q_a", 0), ("witnesses", [])):
                with self.subTest(kind, member=name):
                    chain = self.good(self.holding(kind, changed(SOUND[kind][2], (*path, name), value)))
                    for reports in ({}, {w: [] for w in lineage_witnesses(chain)}):
                        self.assertEqual(currentness(chain, reports, {}).state, "UNQUALIFIED")

    def test_what_the_objects_of_a_record_hold(self) -> None:
        """An object is no member of an entry, so nothing in it is a halt: a head that a redesignation's report names
        without its members is none, and a scope with a set that is not written as one is no scope."""

        raws = self.start()
        for named, found in (([5, {}, {**HEAD, "position": -100}, {**HEAD, "status": None}, HEAD], [HEAD]), (5, []), (None, [])):
            data = text({"abandoned": named})
            digest = hashlib.sha256(data).hexdigest()
            rec = with_id({**record("WITNESS_SET_REDESIGNATION", target=None, fields=SOUND["WITNESS_SET_REDESIGNATION"][2]),
                           "refs": [{"store": "LEDGER", "digest": "sha256:" + digest, "media_type": "application/json"}]})
            raw = self.carrying(raws, "WITNESS_SET_REDESIGNATION", rec)
            chain = self.good([*raws, replace(raw, files={**raw.files, f"objects/{digest}.json": data})])
            self.assertEqual(abandonments(chain.entries[-1]), found)
        scope = {"format": SCOPE_FORMAT, "stages": [MODEL], "lost": [], "changes": [], "statement": None}
        self.assertEqual(len(Scope.decode(text(scope)).sets), 1)
        for name in ("id", "kind", "location"):
            for value in (None, 5, [], {}):
                self.assertIsNone(Scope.decode(text({**scope, "stages": [changed(MODEL, ("witnesses", 0, name), value)]})))


class Values(Chains):
    """A value that canonical JSON does not hold, wherever it stands: a halt. One Python cannot parse is no JSON object."""

    PLACE = "\"PLACE\""

    def holding(self, value: str) -> dict[str, list[RawEntry]]:
        """``value``'s own text in a member of the entry, and in one of a record that takes any object."""

        raws = self.start()
        redesignation = record("REPLICA_REDESIGNATION", target=None, fields={"location": {"x": "PLACE"}})
        bodies = {"the entry": self.after(raws, {"incarnation_id": "PLACE"}),
                  "a record": self.carrying(raws, "REPLICA_REDESIGNATION", redesignation)}
        return {name: [*raws, self.raw(2, last.files["entry.json"].decode().replace(self.PLACE, value).encode(
            "utf-8", "surrogatepass"), raws[-1])] for name, last in bodies.items()}

    def test_values_outside_the_canonical_form(self) -> None:
        nested = {f"{n} levels": "[" * n + "]" * n for n in (900, 2000, 5000)}
        for name, value in {"a number that is no integer": "1.5", "2.0": "2.0", "NaN": "NaN", "Infinity": "-Infinity",
                            "1e999": "1e999", "an integer out of range": "9" * 30, "a lone surrogate": "\"\ud800\"",
                            "an escaped one": "\"\\ud800\"", "one as a name": "{\"\\udfff\":1}", **nested}.items():
            for where, raws in self.holding(value).items():
                with self.subTest(name, where=where):
                    self.halted(raws)

    def test_every_depth_near_the_limit_of_the_form(self) -> None:
        """What reads a record goes a little deeper than what reads the entry: no depth falls between them."""

        for depth in range(900, 1000):
            (chain,) = [verify_chain("demo", raws) for name, raws in self.holding(
                "{\"x\":" * depth + "1" + "}" * depth).items() if name == "a record"]
            self.assertIn(chain.halt, (None, 2))
        self.assertEqual(chain.halt, 2)

    def test_what_does_not_parse_is_rejected(self) -> None:
        for name, value in (("20,000 levels", "[" * 20_000 + "]" * 20_000), ("no JSON", "x")):
            for where, raws in self.holding(value).items():
                with self.subTest(name, where=where):
                    self.rejected(raws)

    def test_a_kept_record_of_any_shape(self) -> None:
        """A reissue is compared with the refused record that an entry keeps: an object with any content."""

        lost = record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"})
        body = {k: v for k, v in lost.items() if k != "id"}
        for name, kept in (("a list as provenance", {**body, "provenance": [1]}), ("a number", 5),
                           ("a number that is no integer", {**body, "outcome": 1.5}),
                           ("2000 levels", "[" * 2000 + "]" * 2000)):
            data = kept.encode() if isinstance(kept, str) else text(kept)
            refused = "sha256:" + hashlib.sha256(data).hexdigest()
            raws = [self.carrying([], "GENESIS", self.genesis)]
            raws.append(self.carrying(raws, "FINDING", None, refused=[{"record_id": refused, "reasons": ["AUTH_ENVELOPE"]}]))
            raws[1] = replace(raws[1], files={**raws[1].files, f"objects/{refused[7:]}.json": data})
            raws.append(self.carrying(raws, "SCHEMA_MIGRATION"))
            self.assertIsNone(verify_chain("demo", raws).halt)
            again = with_id({**lost, "provenance": {"reissue_of": refused}})
            with self.subTest(name):
                self.halted([*raws, self.carrying(raws, "FINDING", again, schema=2)])


class Versions(Chains):
    """§3.6: an entry of a version that is not read is no corruption, and a newer one is known by its number alone."""

    def activated(self) -> list[RawEntry]:
        raws = self.start()
        return [*raws, self.carrying(raws, "SCHEMA_MIGRATION")]

    def test_every_value_of_schema(self) -> None:
        newer, unread, halt, sound = "newer", "unread", "halt", "sound"
        table = [  # (the value, with today's members before and after the activation, with another set of members)
            (1, sound, halt, halt), (2, unread, sound, halt), (True, sound, halt, halt),
            *((v, newer, newer, newer) for v in (3, 99, 10**30)),
            *((v, unread, unread, halt) for v in ("2", "99", "", 0, -1, None, False)),
            *((v, halt, halt, halt) for v in (2.0, 1.0, 99.0, float("nan"), [], [2], {}, {"schema": 2})),
        ]
        for value, before, after, others in table:
            for raws, expected in ((self.start(), before), (self.activated(), after)):
                for change, answer in (({}, expected), ({"another": 1}, others)):
                    with self.subTest(schema=value, activated=len(raws) > 2, more=bool(change)):
                        chain = [*raws, self.after(raws, {**change, "schema": value})]
                        if answer == sound:
                            (end, *_) = self.ends(chain)
                            self.assertEqual((end.halt, end.unreadable, end.newer), (None, None, None), end.halt_reasons)
                        elif answer == halt:
                            self.halted(chain)
                        else:
                            self.unread(chain, answer == newer)

    def test_a_newer_version_whatever_else_it_has(self) -> None:
        for name, change in (("fewer members", {}), ("a position that is no integer", {"position": 1.5}),
                             ("a lone surrogate", {"note": "\udc00"}), ("lists", {"entry_kind": [], "lifecycle": []})):
            raws = self.start()
            body = json.loads(self.after(raws).files["entry.json"])
            if not change:
                body = {k: body[k] for k in ("prev", "host_key_id")}
            with self.subTest(name):
                self.unread([*raws, self.raw(2, {**body, **change, "schema": 99}, raws[-1])], True)

    def test_a_record_reads_true_as_one_and_no_other_value(self) -> None:
        for value, sound in ((True, True), (2, False), (2.0, False), (1.0, False), ("1", False), (None, False),
                             ([], False), (99, False)):
            rec = identified({**record("WITHDRAWAL", target=RECORD), "schema": value})
            raws = [*self.start(), self.carrying(self.start(), "WITHDRAWAL", rec)]
            with self.subTest(schema=value):
                if sound:
                    self.assertIsNone(verify_chain("demo", raws).halt)
                else:
                    self.halted(raws)

    def test_an_older_spelling_with_a_position_that_is_no_integer(self) -> None:
        """Either cause is right: the chain is cut at that place, and it is no newer version."""

        raws = self.start()
        chain = verify_chain("demo", [*raws, self.after(raws, {"schema": "2", "position": 1.5})])
        self.assertEqual((chain.readable_through, chain.newer), (1, None))

    def test_the_first_fault_stands_and_a_newer_version_is_still_told(self) -> None:
        raws = self.start()
        for name, first, then, expected in (
                ("a halt before", {"position": "2"}, {"schema": 99}, (2, None, 3)),
                ("a halt after", {"schema": 99}, {"position": "3"}, (None, 2, 2)),
                ("another version before", {"schema": "2"}, {"schema": 99}, (None, 2, 3))):
            chain = [*raws, self.after(raws, first)]
            for found in self.ends([*chain, self.after(chain, then)]):
                with self.subTest(name):
                    self.assertEqual((found.halt, found.unreadable, found.newer), expected)
                    self.assertEqual(found.readable_through, 1)


def write(repository: Path, key: HostKey, raw: RawEntry, parent: str | None, ledger_id: str,
          names: tuple[bytes, ...] = ()) -> Checkpoint:
    """Store the signed ``raw`` as the ledger's next entry, with further files of these ``names``, whatever its bytes
    are: what ``append_entry`` would refuse to seal. Its checkpoint is returned, and held by nobody."""

    files = {name.encode(): data for name, data in raw.files.items()} | dict.fromkeys(names, b"x")
    listing = b"".join(b"100644 blob %s\t%s\0" % (git(repository, "hash-object", "-w", "--stdin", data=data).encode(), name)
                       for name, data in files.items())
    tree = git(repository, "mktree", "-z", data=listing)
    commit = git(repository, "commit-tree", tree, "-m", "x", *(("-p", parent) if parent else ()))
    git(repository, "update-ref", ledger_ref(ledger_id), commit)
    body = checkpoint_body(ledger_id, int(raw.commit, 16), entry_digest(raw.files["entry.json"], raw.files["entry.sig"]),
                           commit, key.key_id)
    return Checkpoint(**body, signature=key.sign(checkpoint_message(body)).hex())


class Stored(Chains):
    """The same chains in a repository: the walk to the genesis, and the names of files."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repository = create_ledger_repository(Path(folder.name) / "demo.git")

    def store(self, raws: list[RawEntry], names: tuple[bytes, ...] = ()) -> Path:
        """``raws`` as the ledger, the third entry with further files of these ``names``."""

        head = None
        for i, raw in enumerate(raws):
            head = write(self.repository, self.key, raw, head, "demo", names if i == 2 else ()).entry_commit
        return self.repository

    def test_any_name_of_a_file(self) -> None:
        raws = self.start()
        raws.append(self.after(raws))
        for name in (b"\xff\xfe", b"notes", b"a\nb", b"caf\xc3\xa9", b"entry.json\xff"):
            for chain in ([*raws], [*raws, self.after(raws)]):
                with self.subTest(name, entries=len(chain)):
                    found = read_chain(self.store(chain, (name,)), "demo")
                    self.assertEqual((found.halt, len(found.entries)), (2, len(chain)))

    def test_position_zero_at_a_later_place(self) -> None:
        """The walk goes on to the genesis unless the entry has a null ``prev``, too: then it is no part of a chain."""

        raws = self.start()
        for position in (0, 0.0, False):
            for more in (False, True):
                faulty = [*raws, self.after(raws, {"position": position})]
                chain = [*faulty, self.after(faulty)] if more else faulty
                with self.subTest(position=position, more=more):
                    found = read_chain(self.store(chain), "demo")
                    self.assertEqual((found.halt, len(found.entries)), (2, len(chain)))
            with self.subTest(position=position, prev=None), self.assertRaises(ChainRejected):
                read_chain(self.store([*raws, self.after(raws, {"position": position, "prev": None})]), "demo")

    def test_a_genesis_that_was_referenced_with_a_parent(self) -> None:
        """A genesis entry's commit may have the baseline as its parent: the walk ends there, sound or halted."""

        for change, halt in (({}, None), ({"incarnation_id": 5}, 0)):
            raws = [self.after([], change, lifecycle=self.genesis)]
            root = git(self.repository, "commit-tree", git(self.repository, "mktree", data=b""), "-m", "baseline")
            write(self.repository, self.key, raws[0], root, "demo")
            with self.subTest(halt=halt):
                found = read_chain(self.repository, "demo")
                self.assertEqual((len(found.entries), found.halt), (1, halt))

    def test_a_missing_link_is_no_null_one(self) -> None:
        """An entry at position 0 with a null ``prev`` ends the walk, whatever its commit's parent is. One without a
        ``prev`` names nothing: it hides no entry beneath it, and is no part of a chain."""

        genesis = self.after([], lifecycle=self.genesis)
        body = json.loads(genesis.files["entry.json"])
        del body["prev"]
        without = self.raw(0, body)
        self.assertEqual([(len(c.entries), c.halt) for c in (
            read_chain(self.store(raws), "demo") for raws in ([genesis], [genesis, genesis]))], [(1, None), (1, None)])
        for name, raws, place in (("the root", [without], 0), ("with a parent", [genesis, without], 1),
                                  ("followed", [without, self.after([without])], 0)):
            with self.subTest(name), self.assertRaisesRegex(ChainRejected, f"position {place}: prev does not name"):
                read_chain(self.store(raws), "demo")

    def test_a_halted_genesis_alone_and_followed(self) -> None:
        """§5.7: a halt at 0 whatever follows it, and every reader says so."""

        raws = [self.after([], {"obs": 5}, lifecycle=self.genesis)]
        for chain in (raws, [*raws, self.after(raws)], [*raws, self.after(raws, {"schema": 99})]):
            with self.subTest(entries=len(chain)):
                found = read_chain(self.store(chain), "demo")
                self.assertEqual((found.halt, len(found.entries), found.genesis), (0, len(chain), None))
                self.assertEqual(currentness(found, {}, {}).state, "INTEGRITY_HALT")


class Heads(ledgers.Fixture):
    """§3.6: a head is current only before the first entry that is not read, whoever holds that entry."""

    def unread(self, led: ledgers.Ledger, schema=99, **more):
        """The next entry, of a schema version that is not read, or with other members changed."""

        last = led.chain().entries[-1]
        body = {**entry(led.name, last.position + 1, last.digest, led.key, kind="ABSORPTION", obs=self.baseline,
                        absorption={"fence": None}), "schema": schema, **more}
        return append_entry(led.repository, body, led.key, last.commit)

    def nothing_recovers(self, led: ledgers.Ledger, why: str = "") -> None:
        """No record in place is prepared, and none admitted that was made without the gate's preparation."""

        before = led.ref
        for kind in sorted(RECOVERY_RECORDS):
            new = led.witnesses(led.cls, "b") if kind == "WITNESS_SET_REDESIGNATION" else None
            with self.subTest(kind=kind), self.assertRaisesRegex(AdmissionHalted, why):
                led.admission().prepare_recovery(kind, self.human(), witnesses=new)
        for kind, rec in self.requests(led):
            with self.subTest(kind=kind, admitted=True), self.assertRaisesRegex(AdmissionHalted, why):
                led.admit(rec)
        self.assertEqual(led.ref, before)

    @ledgers.each()
    def test_by_who_holds_the_entry(self, led: ledgers.Ledger) -> None:
        led.hold(led.append())
        self.assertEqual((led.read().state, led.read().head), ("QUALIFIED", 1))
        ws, q_a = [w["id"] for w in led.model["witnesses"]], led.model["q_a"]
        unread = self.unread(led)
        held = led.read()
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", 1, 2), "before it, as today")
        self.assertEqual(observe(led.chain(), self.trees, held)["would_issue"], [])
        self.nothing_recovers(led)
        for w in ws[: q_a - 1]:
            led.hold(unread, w)
            held = led.read()
            self.assertEqual((held.state, held.missing), ("UNQUALIFIED", ()), "fewer than an admission quorum, as today")
            self.nothing_recovers(led)
        led.hold(unread)
        for _ in range(2):  # alone, then followed by a held entry, of another unread version
            held = led.read()
            self.assertEqual((held.state, held.head), ("UNQUALIFIED", None))
            self.assertRegex(" ".join(held.missing), r"\bentry 2$")
            self.assertRegex(" ".join(observe(led.chain(), self.trees, held)["missing"]), r"\bentry 2$")
            self.nothing_recovers(led, "F50|does not read the schema version of entry 2")
            led.hold(self.unread(led, "2"))
        self.assertEqual(led.home.high_water(led.name).get().position, 1, "the mark never moved past it")

    @ledgers.each()
    def test_another_spelling_and_a_halt(self, led: ledgers.Ledger) -> None:
        """An older or no version at all ends currentness as a newer one does; a halt before it does not hide a newer one
        from a request that asks for a loss."""

        led.read()
        led.hold(self.unread(led, "2"))
        self.assertEqual(led.state(), "UNQUALIFIED")
        self.nothing_recovers(led, "F50|does not read the schema version of entry 1")
        led.rewind()
        led.empty(*(w["id"] for w in led.model["witnesses"]))
        led.hold(self.unread(led, 1, position=1, lifecycle={}))
        led.hold(self.unread(led))
        self.assertEqual(led.state(), "INTEGRITY_HALT")
        self.nothing_recovers(led, "INTEGRITY_HALT")
        with self.assertRaisesRegex(AdmissionHalted, "does not read the schema version of entry 2"):
            led.admission().prepare_loss()

    def test_a_record_beside_a_witness_that_holds_a_faulty_entry(self) -> None:
        """S-26 (1): the ref was moved back by hand, and one witness still holds the entry that nobody can read. One is
        no quorum, so it was never admitted (§23.6), as on the chain that ends in it (HR28)."""

        led = self.ledger("TEAM")
        good = led.append()
        led.hold(good)
        led.hold(self.unread(led, 1, obs=5), "a0")
        led.rewind(1)
        self.assertEqual(led.chain().entries[-1].digest, good.digest)
        prepared = led.admission().prepare_recovery("FORK_RESOLUTION", self.human())
        self.assertEqual([a["position"] for a in prepared.showing["abandoned"]], [2])


    def faults(self, led: ledgers.Ledger):
        """A recovery record or a retirement, sound but for one member inside it that a reader takes."""

        new = led.witnesses(led.cls, "b")
        sound = {"LINEAGE_RETIREMENT": {"successor": ledgers.SUCCESSOR}, "FORK_RESOLUTION": {"abandoned": [HEAD]},
                 "WITNESS_SET_REDESIGNATION": {"witnesses": new, "continues_from": led.chain().entries[-1].digest},
                 "LEDGER_LOSS": {**SOUND["LEDGER_LOSS"][2], "controls": {"witnesses": new, "trust_roots": {}, "ruleset": {}}}}
        for kind, path, value in (
                *((kind, ("abandoned",), [item]) for kind in ("LEDGER_LOSS", "FORK_RESOLUTION") for item in (
                    {}, {"digest": D}, {"position": 1}, {**HEAD, "position": "x"}, {**HEAD, "position": None},
                    {**HEAD, "position": []}, {**HEAD, "position": -100}, {**HEAD, "digest": []},
                    {"position": 1, "digest": D})),
                ("LINEAGE_RETIREMENT", ("successor",), {}), ("LEDGER_LOSS", ("controls",), {}),
                ("LEDGER_LOSS", ("controls", "witnesses"), {}), ("LEDGER_LOSS", ("retained", "position"), "x"),
                ("WITNESS_SET_REDESIGNATION", ("witnesses",), {})):
            yield kind, path, value, record(kind, target=None, actor=self.human(), fields=changed(sound[kind], path, value))

    @ledgers.each("LOCAL_TRUST", "TEAM")
    def test_a_fault_inside_a_recovery_record(self, led: ledgers.Ledger) -> None:
        """The chain is halted there for every reader, so no part of Admission reads the record: not one that starts,
        nor one that prepares, whether witnesses hold the entry or not."""

        led.read()
        ws = [w["id"] for w in led.model["witnesses"]]
        for kind, path, value, rec in self.faults(led):
            appended = led.append(rec)
            for holders in ([], ws[:1], ws):
                with self.subTest(kind, member=path, value=value, holders=holders):
                    if holders:
                        led.hold(appended, *holders)
                    self.assertEqual((led.chain().halt, led.state()), (1, "INTEGRITY_HALT"))
                    with self.assertRaisesRegex(AdmissionHalted, "INTEGRITY_HALT"):
                        led.admission().held_head()
                    # a retirement is evidence also past a halt, and no recovery follows it (HR12)
                    self.nothing_recovers(led, "is retired" if kind == "LINEAGE_RETIREMENT" else "INTEGRITY_HALT")
                    for prepare in (lambda: led.admission().prepare_loss(),
                                    lambda: led.admission().prepare_redesignation(led.witnesses(led.cls, "c"))):
                        with contextlib.suppress(*RECOVERY_REFUSALS):
                            prepare()
            led.rewind()
            led.empty(*ws)

    def test_a_notice_of_such_a_record(self) -> None:
        """The ref was moved back by hand, and one witness still holds the entry with what would be its notice. It is
        judged as on the chain that halts at it (HR29): what names no set, or no heads, that can be read is stated by the
        human, and the record is a loss where the entry or a head it names may have been admitted."""

        led = self.ledger("TEAM")
        led.hold(led.append())
        led.read()
        for kind, path, value, rec in self.faults(led):
            if kind == "LINEAGE_RETIREMENT":
                continue  # it has no notice
            with self.subTest(kind, member=path, value=value):
                appended = led.append(rec)
                notice = Notice.of(led.chain().entries[-1])
                led.hold(replace(appended, checkpoint=replace(appended.checkpoint, notice=notice)), "a0")
                led.rewind()
                no_set = path[0] in ("controls", "witnesses")
                unread = no_set or path == ("abandoned",)
                heads = [(2, appended.digest)] + ([(9, D)] if kind == "LEDGER_LOSS" and path != ("abandoned",) else [])
                wanted, lost = "LEDGER_LOSS" if no_set or len(heads) > 1 else "FORK_RESOLUTION", [appended.digest]
                if unread:
                    with self.assertRaisesRegex(AdmissionHalted, f"--lost {appended.digest}"):
                        led.admission().prepare_recovery(wanted, self.human())
                prepared = led.admission().prepare_recovery(wanted, self.human(), lost=lost if unread else ())
                self.assertEqual([(a["position"], a["digest"]) for a in prepared.showing["abandoned"]], heads)
                self.assertEqual(prepared.showing["unreadable"], [(2, appended.digest)] if unread else [])
                led.empty("a0")

    def test_a_notice_with_what_its_kind_does_not_have(self) -> None:
        """Only a notice shows the record. A member that its kind does not have says nothing: the answer is the one for
        the same record without it. A scope that cannot be read refuses, as it does on a chain (HR22)."""

        led = self.ledger("TEAM")
        led.hold(led.append())
        led.read()
        new, last = led.witnesses("TEAM", "b"), led.chain().entries[-1]
        head = {"position": 1, "digest": last.digest, "status": "POSSIBLY_ADMITTED"}
        scope = text({"format": SCOPE_FORMAT, "stages": [led.model], "lost": [], "changes": [], "statement": None})
        left = {"witnesses": new, "continues_from": last.digest}

        def put(kind: str, fields: dict, scope: bytes | None = None) -> str:
            refs = [] if scope is None else [{"store": "LEDGER", "digest": "sha256:" + hashlib.sha256(scope).hexdigest(),
                                              "media_type": "application/json"}]
            if kind == "WITNESS_SET_REDESIGNATION" and refs:
                refs.insert(0, {**refs[0], "digest": D})  # its report's place
            made = led.append(with_id({**record(kind, target=None, actor=self.human(), fields=fields), "refs": refs}))
            stored = led.chain().entries[-1]
            led.rewind()
            body = checkpoint_body(led.name, 2, made.digest, "c" * 40, led.key.key_id)
            write_checkpoint(led.at("a0"), Checkpoint(**body, signature=led.key.sign(checkpoint_message(body)).hex(),
                                                      notice=Notice(stored.entry_json, stored.signature, scope)))
            return made.digest

        def shown(kind: str, fields: dict, scope: bytes | None = None) -> list:
            digest = put(kind, fields, scope)
            try:
                for asked in ("LEDGER_LOSS", "FORK_RESOLUTION"):
                    with contextlib.suppress(EntryInvalid):  # its heads' statuses ask for the other record
                        found = led.admission().prepare_recovery(asked, self.human()).showing["abandoned"]
                        self.assertEqual([(a["position"], a["digest"]) for a in found], [(2, digest)])
                        return [asked, *(a["status"] for a in found)]
                self.fail("neither record is prepared")
            finally:
                led.empty("a0")

        for kind, fields, scoped, others, expected in (
                ("WITNESS_SET_REDESIGNATION", left, None, [{"abandoned": v} for v in (5, None, [5], [head])],
                 ["FORK_RESOLUTION", "PROVED_NEVER_ADMITTED"]),
                ("FORK_RESOLUTION", {"abandoned": []}, scope, [{"controls": v} for v in (5, {"witnesses": new})],
                 ["LEDGER_LOSS", "POSSIBLY_ADMITTED"])):
            for other in ({}, *others):
                with self.subTest(kind, other=other):
                    self.assertEqual(shown(kind, {**fields, **other}, scoped), expected)
        for kind, fields in (("WITNESS_SET_REDESIGNATION", left), ("FORK_RESOLUTION", {"abandoned": []}),
                             ("LEDGER_LOSS", {**SOUND["LEDGER_LOSS"][2], "controls": {
                                 "witnesses": new, "trust_roots": {}, "ruleset": {}}})):
            with self.subTest(kind, scope="unreadable"), self.assertRaisesRegex(AdmissionHalted, "cannot be read"):
                shown(kind, fields, b"{}")
        led.silence("b0", "b1", "b2")
        with self.subTest("beside a change that may have been admitted"):
            put("WITNESS_SET_REDESIGNATION", left)
            with self.assertRaisesRegex(AdmissionHalted, "cannot be read"):
                shown("FORK_RESOLUTION", {"abandoned": []}, b"{}")

    def test_a_notice_of_an_entry_that_follows_none(self) -> None:
        """Signed like any other, but it names no entry before it, which a recovery reads."""

        led = self.ledger("TEAM")
        led.hold(led.append())
        led.read()
        led.append(led.changing(led.witnesses("TEAM", "b")))
        sound = led.chain().entries[-1].entry
        led.rewind()
        for prev in (..., [], 5, None):
            with self.subTest(prev=prev):
                data = text({k: v for k, v in {**sound, "prev": prev}.items() if v is not ...})
                signature = led.key.sign(entry_message(data))
                body = checkpoint_body(led.name, 2, entry_digest(data, signature), "c" * 40, led.key.key_id)
                made = Checkpoint(**body, signature=led.key.sign(checkpoint_message(body)).hex(), notice=Notice(data, signature))
                write_checkpoint(led.at("a0"), made)
                prepared = led.admission().prepare_recovery("LEDGER_LOSS", self.human())
                self.assertEqual([a["digest"] for a in prepared.showing["abandoned"]], [made.entry_digest])
                led.empty("a0")

    def test_a_set_at_a_location_that_no_path_can_have(self) -> None:
        led = self.ledger("LOCAL_TRUST")
        led.read()
        new = led.witnesses("LOCAL_TRUST", "b")
        new["witnesses"][0]["location"] = "a\0b"
        led.append(led.changing(new))
        self.assertIsNone(led.chain().halt)
        self.assertEqual(led.state(), "UNQUALIFIED")
        with self.assertRaises(RECOVERY_REFUSALS):
            led.admission().held_head()


class Answers(Consultation):
    """HR27's table over ready work, asked at each of its columns."""

    REPOSITORIES = (PRODUCER_GIT,)

    def setUp(self) -> None:
        super().setUp()
        made = type("Producer", (ProducerMixin, schedule.Fixture), {"runTest": lambda self: None, "REPOSITORIES": self.REPOSITORIES})()
        made.setUp()
        self.addCleanup(made.doCleanups)
        self.producer, self.ledger = made, made.home.ledger_repository("demo")
        self.access = HomeAccess(made.home, "demo")
        chain = self.access.chain()
        self.expected, self.good = chain.entries[0].digest, len(chain.entries)
        self.key, self.witness = host_key(made.home, "demo"), FileWitness(made.home.witness_root)
        self.tip = chain.entries[-1].commit

    def add(self, change: dict | None = None, names: tuple[bytes, ...] = (), data: bytes | None = None, **more) -> None:
        """The producer's next entry, held by its witness."""

        last = read_raw(self.ledger, git(self.ledger, "rev-parse", ledger_ref("demo")))
        at, end = len(last), last[-1]
        body = entry("demo", at, entry_digest(end.files["entry.json"], end.files["entry.sig"]), self.key,
                     **(more or {"kind": "ABSORPTION", "obs": self.producer.baseline, "absorption": {"fence": None}}))
        data = text({**body, **(change or {})}) if data is None else text(body).replace(b'"incarnation-1"', data)
        raw = RawEntry(f"{at:040x}", (), {"entry.json": data, "entry.sig": self.key.sign(entry_message(data))})
        write_checkpoint(self.witness, write(self.ledger, self.key, raw, end.commit, "demo", names))

    def again(self) -> None:
        """The producer as it was: its good entries, their checkpoints, no statement and no mark."""

        git(self.ledger, "update-ref", ledger_ref("demo"), self.tip)
        for file in self.witness.directory("demo").iterdir():
            if file.name == RETIREMENT_FILE or int(file.name[:12]) >= self.good:
                file.unlink()
        self.producer.home.high_water("demo").path.unlink(missing_ok=True)

    def consulted(self) -> dict:
        return consultation(self.state(), "model", self.issuer.key_id, expected=self.expected,
                            read_chain=self.access.chain, read_reports=self.reports, trees=self.producer.trees,
                            recorded_at="2026-11-03T00:00:00Z", governs={"mode": "LEGACY", "protocol": "7.2.1"})

    def answers(self, state: str, consulted: str, names: str = "") -> None:
        """One state at each column: currentness for every reader, no work, the consultation, no recovery record."""

        made, chain = self.producer, self.access.chain()
        held = made.admission.qualification(chain)
        self.assertEqual(held.state, state)
        shown = Session(self.access, made.trees).status()
        self.assertEqual(shown["qualification"], state)
        self.assertFalse(shown["current_assertion"])
        self.assertIn(names, " ".join(shown["assertion_withheld"]))
        report = observe(chain, made.trees, held)
        self.assertEqual((report["would_issue"], report["held"]), ([], []))
        self.assertIn(names, " ".join([report["withheld"], *report.get("missing", [])]))
        for asked in (reissues, ready):
            with self.assertRaises(NotIssuable):
                asked(chain, made.trees, held)
        rec = self.consulted()
        self.assertEqual((rec["outcome"], rec["reason"]), (consulted, []))
        self.assertNotIn("head", rec["fields"])
        for kind in sorted(RECOVERY_RECORDS):
            new = {**chain.entries[0].lifecycle["fields"]["witnesses"]} if kind == "WITNESS_SET_REDESIGNATION" else None
            with self.assertRaises(AdmissionHalted):
                made.admission.prepare_recovery(kind, made.human(), witnesses=new)
        ordinary = record("KEY_LIFECYCLE", target=None, actor=made.human(), fields={
            "action": "REGISTER", "key": {"role": "ISSUE", "id": self.key.key_id, "public_key": self.key.public_hex}})
        with self.assertRaises(AdmissionHalted):
            made.admission.admit_lifecycle(ordinary, sshsig(made.private, made.admission.lifecycle_message(ordinary)),
                                           made.baseline)

    def each(self, rows) -> None:
        for name, adds, *expected in rows:
            with self.subTest(name):
                self.again()
                for add in adds:
                    self.add(**add)
                self.answers(*expected)
        self.again()
        self.sound()

    def sound(self) -> None:
        """None of the table's faults: the head is current, the work is offered and the ledger can be consulted."""

        made, chain = self.producer, self.access.chain()
        held = made.admission.qualification(chain)
        self.assertEqual((held.state, held.head, held.provisional), ("QUALIFIED", self.good - 1, None))
        self.assertTrue(ready(chain, made.trees, held))
        self.assertEqual(reissues(chain, made.trees, held), [])
        self.assertEqual(self.consulted()["fields"]["head"], held.head_digest)

    def corrupt(self) -> dict:
        """R116's fault: an entry that is no absorption and observes a commit that nothing led to."""

        rec = record("KEY_LIFECYCLE", target=None, actor=self.producer.human(), fields={
            "action": "RETIRE", "key": {"role": "ISSUE", "id": "nobody"}})
        return {"lifecycle": rec, "obs": "d" * 40}

    def test_each_row(self) -> None:
        self.sound()
        halt, unread = ("INTEGRITY_HALT", "UNQUALIFIED"), ("UNQUALIFIED", "UNQUALIFIED")
        bad, newer, other = ({"change": {"obs": 5}}, {"change": {"schema": 99}}, {"change": {"schema": "2"}})
        self.each([
            ("a halt", [bad], *halt), ("a halt, then a newer version", [bad, newer], *halt),
            ("a newer version", [newer], *unread, f"{self.good}"),
            ("a newer version, then a halt", [newer, bad], *unread),
            ("another version", [other], *unread), ("followed by a good entry", [other, {}], *unread),
            ("a corrupt entry", [self.corrupt()], "QUALIFIED", "UNQUALIFIED", f"INTEGRITY_HALT from position {self.good}"),
            ("a corrupt entry before the head", [self.corrupt(), {}], "QUALIFIED", "UNQUALIFIED"),
        ])

    def test_each_cause(self) -> None:
        halt = ("INTEGRITY_HALT", "UNQUALIFIED")
        self.each([(name, [add], *halt) for name, add in {
            "a position that is a string": {"change": {"position": "x"}}, "position 0": {"change": {"position": 0}},
            "a schema that is a list": {"change": {"schema": [1]}}, "another member": {"change": {"note": 1}},
            "a kind that is a list": {"change": {"entry_kind": []}},
            "a lifecycle kind that is a list": {"change": {"entry_kind": "LIFECYCLE", "absorption": None,
                                                           "lifecycle": {"kind": ["GENESIS"]}}},
            **{f"a {kind} with nothing in it": {"change": {"entry_kind": "LIFECYCLE", "absorption": None, "lifecycle": {
                "kind": kind}}} for kind in (*sorted(RECOVERY_RECORDS), "LINEAGE_RETIREMENT", "KEY_LIFECYCLE")},
            "a file name": {"names": (b"\xff",)}, "a number that is no integer": {"change": {"position": 1.5}},
            "NaN": {"data": b"NaN"}, "a lone surrogate": {"data": b'"\xed\xa0\x80"'},
            "deep nesting": {"data": b"[" * 3000 + b"]" * 3000}}.items()])

    def test_a_lifecycle_of_any_content_in_an_unreadable_entry(self) -> None:
        """What an entry of a version that is not read carries is not looked into, also where witnesses hold it."""

        self.each([(f"{schema!r} {kind} {content}", [{"change": {
            "schema": schema, "entry_kind": "LIFECYCLE", "absorption": None, "lifecycle": {"kind": kind, **content}}}],
            "UNQUALIFIED", "UNQUALIFIED", f"{self.good}")
            for schema in (99, "2") for kind in ("LEDGER_LOSS", "FORK_RESOLUTION") for content in (
                {}, {"fields": 5}, {"fields": {"left_behind": []}}, {"fields": {"abandoned": None}},
                {"fields": {"abandoned": [5, {}, {"digest": []}]}})])

    def test_a_retirement_beside_an_unreadable_entry(self) -> None:
        self.add({"schema": 99})
        body = {"ledger_id": "demo", "kind": "RETIREMENT", "last_position": 1, "last_entry_digest": D,
                "successor_ledger_id": "successor", "successor_genesis_digest": D}
        write_retirement(self.witness, RetirementStatement(body, (
            (self.key.key_id, self.key.sign(retirement_message(body)).hex()),)))
        self.answers("RETIRED", "RETIRED")
        self.add({"obs": 5})
        self.answers("RETIRED", "RETIRED")
        self.again()
        self.add({"obs": 5})
        write_retirement(self.witness, RetirementStatement(body, (
            (self.key.key_id, self.key.sign(retirement_message(body)).hex()),)))
        self.answers("INTEGRITY_HALT", "UNQUALIFIED")


class Signings(retained.Retained):
    """HR27, *nothing issued or reissued*, at the two calls that sign: a qualification alone reads ``QUALIFIED`` at a
    corrupt entry."""

    add, corrupt = Answers.add, Answers.corrupt

    def setUp(self) -> None:
        super().setUp()
        self.producer, self.ledger = self, self.home.ledger_repository("demo")
        self.key, self.witness = host_key(self.home, "demo"), FileWitness(self.home.witness_root)

    def signing(self, held, workflow, task, original):
        """Both calls, with the key in force; the journal is the fixture's own."""

        governs = {"mode": "LEGACY", "protocol": "7.2.1"}
        return (lambda: reissue(self.in_force, original, held, workflow),
                lambda: issue(Journal(self.home, "demo"), self.in_force, replace(task, task_id=task_id(
                    task.obligation_id, held.head)), held, governs=governs, route="MANUAL", workflow=workflow))

    def test_nothing_is_signed_at_or_past_a_corrupt_entry(self) -> None:
        (original, _), good = self.pending(), self.workflow()
        task = ready(self.chain(), self.trees, self.held())[0]
        for more, why in ((self.corrupt(), "INTEGRITY_HALT from position 5"), ({}, "INTEGRITY_HALT from position 5")):
            self.add(**more)
            held = self.held()
            self.assertEqual((held.state, held.provisional), ("QUALIFIED", None))
            for workflow, reason in ((self.workflow(), why), (good, "not at the named head")):
                for sign in self.signing(held, workflow, task, original):
                    with self.subTest(head=held.head, reason=reason), \
                            mock.patch.object(self.in_force, "issue", wraps=self.in_force.issue) as signed:
                        with self.assertRaisesRegex(NotIssuable, reason):
                            sign()
                        signed.assert_not_called()
                        self.assertEqual(Journal(self.home, "demo").entries(), [])

    def test_both_are_signed_at_a_sound_head(self) -> None:
        """And not for another entry at the same place."""

        (original, _), held = self.pending(), self.held()
        task = ready(self.chain(), self.trees, held)[0]
        for sign in self.signing(replace(held, head_digest="sha256:" + "0" * 64), self.workflow(), task, original):
            with self.assertRaisesRegex(NotIssuable, "not at the named head"):
                sign()
        for sign in self.signing(held, self.workflow(), task, original):
            self.assertEqual(sign().envelope["issued_at_position"], held.head)
        self.assertEqual([e["kind"] for e in Journal(self.home, "demo").entries()], ["INTENT", "ISSUED", "HANDED"])


class Undeclared(Answers):
    """A consulted ledger that does not declare the repository: a corrupt entry is told before the link is asked."""

    REPOSITORIES = None
    test_each_cause = test_a_retirement_beside_an_unreadable_entry = None
    test_a_lifecycle_of_any_content_in_an_unreadable_entry = None

    def sound(self) -> None:
        rec = self.consulted()
        self.assertEqual((rec["outcome"], rec["reason"]), ("NOT_ACCEPTED", ["REPOSITORY_NOT_DECLARED"]))

    def test_each_row(self) -> None:
        self.each([("a corrupt entry", [self.corrupt()], "QUALIFIED", "UNQUALIFIED")])


if __name__ == "__main__":
    unittest.main()
