"""Phase H part H7d (plan H7, readings H7R4 and the part of H7R6 it needs; Manual §24.1, §25.4): no text that looks like a
secret, is out of bounds or hides from its reader enters a lifecycle, recovery or genesis record, and the refusal does not
repeat it; what a ledger holds already stays readable, and stands in the way of no recovery and no retirement of a key.
Every claim is tested at the real owner, on fixture ledgers. Expected values are the readings'. Every token here is put
together when a test runs, so that no scanner takes this file for a leak."""

from __future__ import annotations

import base64
import contextlib
import copy
import hashlib
import itertools
import json
import re
import string
import time
import unittest
from pathlib import Path
from unittest import mock

from ssds import cli
from ssds.admission import checks, engine, genesis
from ssds.admission.checks import CREDENTIAL_PATTERNS, MAX_STRING, lifecycle_refusal, secret_detected
from ssds.admission.engine import Admission, AdmissionHalted, EntryInvalid, Source
from ssds.admission.genesis import GenesisRefused, admit_genesis, genesis_approval_message, prepare_genesis
from ssds.admission.loss import in_force
from ssds.core.api.v1 import canonical_json
from ssds.ledger.qualification import RECOVERY_RECORDS, WitnessSpec
from ssds.ledger.read import KINDS, human_key_id, with_id
from ssds.ledger.schema import LIFECYCLE_TIER, RECOVERY_LIFECYCLE

from ._fixtures import commit, git, human_key, record, sshsig
from .test_admission_genesis import GenesisFixture
from . import test_phase_h_h1b as h1b
from .test_phase_h_h1b import QUORUMS, SHAPE, Ledger, each
from .test_phase_h_h1c import LOSS, RESOLUTION, Commands
from .test_phase_h_h1d2 import CHANGE, Homes

#: One text of each known form, in the order of ``CREDENTIAL_PATTERNS``, and one that only its entropy gives away.
KNOWN = ("-----BEGIN " + "RSA PRIVATE" + " KEY-----", "gh" + "p_" + "A" * 36, "github" + "_pat_" + "B" * 40,
         "AK" + "IA" + "C" * 16, "xo" + "xb-" + "1" * 12, "s" + "k-" + "d" * 24, "AI" + "za" + "e" * 35,
         "AS" + "IA" + "F" * 16, "gl" + "pat-" + "g1" * 10, "np" + "m_" + "h2" * 18, "h" + "f_" + "i" * 34,
         "py" + "pi-" + "Ag" + "j" * 50, "s" + "k_" + "live_" + "k3" * 12, "xa" + "pp-" + "1-A1-2-" + "ab" * 16,
         "hooks.slack" + ".com/services/" + "T000000/" + "B000000/" + "m" * 20,
         "-----BEGIN " + "PGP PRIVATE" + " KEY BLOCK-----", "redis" + "://" + ":pass" + "word" + "@host",
         "HTTPS" + "://" + "user:" + "pass" + "word" + "@host",
         "postgres" + "://" + "user:" + "pass" + "word" + "@host")
RANDOM = "".join(sorted(string.ascii_letters + string.digits, key=lambda c: hashlib.sha256(c.encode()).digest()))[:40]
TOKEN = KNOWN[1]
FORMS = (*KNOWN, RANDOM)
SECRET = "SECRET_DETECTED in "
ESCAPE = "\x1b[2K"
OTHER_KINDS = sorted(LIFECYCLE_TIER - set(RECOVERY_RECORDS))


def before_h7d():
    """The ledger as an SSDS without this part wrote it."""

    return mock.patch.object(engine, "lifecycle_refusal", lambda *a, **kw: None)


def put(value, at, new):
    """A copy of ``value`` with ``new`` at the place ``at``."""

    out = copy.deepcopy(value)
    inner = out
    for step in at[:-1]:
        inner = inner[step]
    inner[at[-1]] = new
    return out


def leaves(value, at=()):
    """The place of every text in ``value``."""

    if isinstance(value, str):
        yield at
    for step, item in value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ():
        yield from leaves(item, (*at, step))


def key_line(comment: str = "") -> str:
    """The line of a public key whose 32 bytes are random to the detector, and whose private half nobody has."""

    kind, raw = b"ssh-ed25519", hashlib.sha256(b"H7d").digest()
    blob = b"".join(len(part).to_bytes(4, "big") + part for part in (kind, raw))
    return f"{kind.decode()} {base64.b64encode(blob).decode()}{comment and ' ' + comment}"


class Leaky(Ledger):
    """A ledger whose witness sets named by a prefix in ``marks`` have that text in every location."""

    marks: dict[str, str] = {}

    def witnesses(self, cls: str, prefix: str) -> dict:
        model = super().witnesses(cls, prefix)
        mark = self.marks.get(prefix)
        for raw in model["witnesses"] if mark is not None else ():
            folder = self.folders.pop(WitnessSpec(raw["id"], raw["kind"], raw["location"]))
            if raw["kind"] == "FILE" or mark.startswith(TOKEN):  # a new witness of any kind lies at a path (H3R9)
                named = folder.with_name(f"{folder.name}-{mark.replace('/', '')}")
                (named / self.name).mkdir(parents=True, exist_ok=True)
                raw["location"], folder = str(named), named
            else:
                raw["location"] = f"{mark}/{folder.name}"
            self.folders[WitnessSpec(raw["id"], raw["kind"], raw["location"])] = folder
        return model


class Scanned(Homes):
    def leaky(self, cls: str = "LOCAL_TRUST", **marks: str) -> Leaky:
        self._made = getattr(self, "_made", 0) + 1
        kind = type("Leaky", (Leaky,), {"marks": marks})
        return kind(self, cls, f"l{self._made}")

    def files(self) -> dict[str, bytes]:
        """Every file of the homes, the witnesses and the product; a signature is made in a folder of its own."""

        return {str(p): p.read_bytes() for p in self.root.rglob("*")
                if p.is_file() and not p.relative_to(self.root).parts[0].startswith("tmp")}

    @contextlib.contextmanager
    def nothing_written(self, *texts: str):
        before = self.files()
        yield
        after = self.files()
        self.assertEqual(after, before)
        for text in texts:
            self.assertEqual([p for p, data in after.items() if text.encode() in data], [])

    def told(self, call, reason: str, *texts: str, error=EntryInvalid) -> str:
        """``call`` is refused with ``reason`` first, and none of ``texts`` is in what is said."""

        with self.assertRaises(error) as refused:
            call()
        told = str(refused.exception)
        self.assertTrue(told.startswith(reason), told)
        for text in texts:
            self.assertNotIn(text, told)
            self.assertNotIn(text, repr(refused.exception))
        return told

    def older(self, cls: str, changes: str = "b", **marks: str):
        if not marks:
            return super().older(cls, changes)
        newer = self.leaky(cls, **marks)
        newer.read()
        older = self.second(newer)
        for prefix in changes:
            with before_h7d():
                newer.admit(newer.redesignation(newer.witnesses(cls, prefix)))
            newer.read()
        return older, newer


# -- which text of which record ------------------------------------------------------------------------------------------


class EveryField(Scanned):
    def test_there_is_a_text_of_every_known_form(self) -> None:
        self.assertEqual([[bool(p.search(text)) for p in CREDENTIAL_PATTERNS] for text in FORMS],
                         [[i == j for j in range(len(CREDENTIAL_PATTERNS))] for i in range(len(FORMS))])
        self.assertTrue(all(map(secret_detected, FORMS)))

    def shaped(self, kind: str) -> dict:
        return with_id(record(kind, target=None, actor=self.human(), fields={}))

    def test_every_member_of_a_record_put_in_before_it_is_signed(self) -> None:
        """Each member of the schema, as a text and inside what it may hold."""

        led = self.ledger()
        led.read()
        admission = led.admission()
        names = [n for n in self.shaped(CHANGE) if n not in ("fields", "provenance")]
        with self.nothing_written(*FORMS):
            for kind in sorted(LIFECYCLE_TIER):
                recovery, base = kind in RECOVERY_RECORDS, self.shaped(kind)
                places = [(n,) for n in names if n != "kind" and not (recovery and n == "refs")]
                places += [("fields", n) for n in KINDS[kind].fields if not recovery]
                places += {CHANGE: [("fields", "witnesses")], LOSS: [("fields", "controls", "witnesses")]}.get(kind, [])
                base["fields"] = {"controls": {}} if kind == LOSS else {}
                for at, form in itertools.product(places, FORMS):
                    field = ".".join(at)
                    for value, where in ((form, ""), ([{"id": form}], "[0].id"), ({"system": [0, form]}, ".system[1]")):
                        with self.subTest(kind=kind, field=field, form=FORMS.index(form), where=where):
                            self.told(lambda: admission.admit_lifecycle(put(base, at, value), "unsigned", None),
                                      f"{SECRET}{field}{where}: ", form)

    def test_what_a_resolution_or_the_gate_computes_is_compared_and_not_told(self) -> None:
        """A member that the gate computes again differs, and its own refusal names no value either."""

        for kind in (LOSS, CHANGE, RESOLUTION):
            led = self.ledger("TEAM")
            led.read()
            if kind != CHANGE:
                led.stray("a0")
            if kind == LOSS:
                led.forget_mark()
            rec = led.loss() if kind == LOSS else led.resolution() if kind == RESOLUTION else led.changing(
                led.witnesses("TEAM", "b"))
            judged = {LOSS: ("fields", "controls", "witnesses"), CHANGE: ("fields", "witnesses")}.get(kind)
            places = [("refs",), ("provenance",)] + [
                at for at in leaves(rec) if at[0] == "fields" and (judged is None or at[: len(judged)] != judged)]
            self.assertGreaterEqual(len(places), 3)
            with self.assertRaises(EntryInvalid):  # what any reading keeps of its own, the lock and the pin, is there
                led.admission().admit_lifecycle(rec, "unsigned", None)
            for at in places:
                with self.subTest(kind=kind, at=at), self.nothing_written(TOKEN):
                    new = [TOKEN] if at == ("refs",) else {"note": TOKEN} if at == ("provenance",) else TOKEN
                    with self.assertRaises((EntryInvalid, AdmissionHalted)) as refused:
                        led.admission().admit_lifecycle(put(rec, at, new), "unsigned", None)
                    self.assertNotIn(TOKEN, str(refused.exception))

    def test_a_member_with_an_unknown_name(self) -> None:
        """Its name may be the secret, so it is named by its position."""

        led = self.ledger()
        led.read()
        with self.nothing_written(*FORMS):
            for kind, form in itertools.product(sorted(LIFECYCLE_TIER), (TOKEN, RANDOM)):
                base = self.shaped(kind)
                base["fields"] = {"controls": {"witnesses": {}}, "witnesses": {}}
                nested = {CHANGE: ("fields", "witnesses", form), LOSS: ("fields", "controls", "witnesses", form)}
                for at in ((form,), ("fields", form), nested.get(kind, ("governs", form))):
                    with self.subTest(kind=kind, at=len(at)):
                        told = self.told(lambda: led.admission().admit_lifecycle(put(base, at, 1), "unsigned", None),
                                         SECRET, form)
                        self.assertRegex(told, r"^SECRET_DETECTED in [a-z_.]*<the name of member \d+>: ")

    def test_what_is_given_to_a_preparation(self) -> None:
        for kind in (LOSS, CHANGE, RESOLUTION):
            led = self.ledger()
            led.read()
            led.stray()
            led.forget_mark()
            admission, model = led.admission(), led.witnesses("LOCAL_TRUST", "n")
            at = {LOSS: "fields.controls.witnesses.", CHANGE: "fields.witnesses.", RESOLUTION: "fields.witnesses."}[kind]
            for form in FORMS:
                given = {"actor": ({}, form, None, "actor: "), "lost": ({"lost": [form]}, self.human(), None, "lost[0]: "),
                         "head": ({}, self.human(), Source(None, form), "head: ")}
                for place in leaves(model):
                    given[str(place)] = ({"witnesses": put(model, place, form)}, self.human(), None, at + "".join(
                        f"[{s}]" if isinstance(s, int) else f".{s}" for s in place).lstrip(".") + ": ")
                for name, (more, actor, source, field) in given.items():
                    with self.subTest(kind=kind, given=name, form=FORMS.index(form)), self.nothing_written(form):
                        self.told(lambda: admission.prepare_recovery(kind, actor, source, **more), SECRET + field, form)
                    if name.startswith("(") and kind != RESOLUTION:
                        call = admission.prepare_loss if kind == LOSS else admission.prepare_redesignation
                        self.told(lambda: call(more["witnesses"]), SECRET + field, form)
        with self.nothing_written(TOKEN):  # what a person signs for every other kind
            self.told(lambda: led.admission().lifecycle_message(put(led.register(), ("fields", "action"), TOKEN)),
                      SECRET + "fields.action: ", TOKEN)

    @each()
    def test_a_second_fault_does_not_come_first(self, led: Ledger) -> None:
        cls = led.cls
        led.read()
        led.stray()
        led.forget_mark()
        model = led.witnesses(cls, "n")
        name = ("witnesses", 0, "id")
        new = put(model, name, TOKEN)
        faults = {"nowhere": put(new, ("witnesses", 0, "location"), str(self.root / "nowhere")),
                  "an old witness": put(new, ("witnesses", 0, "location"), led.model["witnesses"][0]["location"]),
                  "relative": put(new, ("witnesses", 0, "location"), "somewhere")}
        for why, bad in faults.items():
            with self.subTest(why), self.nothing_written(TOKEN):
                self.told(lambda: self.prepared(led, LOSS, witnesses=bad),
                          SECRET + "fields.controls.witnesses.witnesses[0].id: ", TOKEN)
                self.told(lambda: led.redesignation(bad), SECRET + "fields.witnesses.witnesses[0].id: ", TOKEN)
                self.told(lambda: led.admit(led.naming(bad)), SECRET + "fields.controls.witnesses.witnesses[0].id: ", TOKEN)
                self.told(lambda: led.admit(led.changing(bad)), SECRET + "fields.witnesses.witnesses[0].id: ", TOKEN)
        rec = led.loss()
        for at in (("governs", "protocol"), ("ruleset", "system"), ("actor",)):
            for kind, base in ((LOSS, rec), (CHANGE, led.changing(model)), (RESOLUTION, led.resolving()),
                               ("LINEAGE_RETIREMENT", led.retirement())):
                with self.subTest(at=at, kind=kind), self.nothing_written(TOKEN):
                    self.told(lambda: led.admission().admit_lifecycle(put(base, at, TOKEN), "unsigned", None),
                              f"{SECRET}{'.'.join(at)}: ", TOKEN)

    def test_a_command_shows_and_keeps_nothing_of_it(self) -> None:
        led = self.ledger()
        led.read()
        led.stray()
        led.forget_mark()
        given = self.root / "witnesses.json"
        for what in ("actor", "witnesses", "head"):
            given.write_text(json.dumps(put(led.witnesses(led.cls, "n"), ("witnesses", 0, "id"),
                                            TOKEN if what == "witnesses" else "n0")))
            before = self.files()
            out = Commands.run_command(self, led, "recover", LOSS, "--actor", TOKEN if what == "actor" else self.human(),
                                       "--witnesses", given, *(("--head", TOKEN) if what == "head" else ()), code=1)
            self.assertIn(SECRET, out)
            self.assertNotIn(TOKEN, out)
            self.assertEqual(self.files(), before)
        self.assertNotIn(TOKEN, Commands.run_command(self, led, "recover", TOKEN, "--actor", self.human(), code=1))


# -- an honest record ----------------------------------------------------------------------------------------------------


class Honest(Scanned):
    @each()
    def test_no_record_of_an_ordinary_ledger_is_refused(self, led: Ledger) -> None:
        """Not one needs the exemption for what is in force, and none is read again by a reader."""

        cls, records = led.cls, []
        led.read()
        led.ordinary()
        led.admit(led.redesignation(led.witnesses(cls, "b")))
        self.works(led)
        led.admit(led.retirement())
        lost = self.ledger(cls)
        lost.read()
        lost.stray()
        lost.forget_mark()
        self.recover(lost, LOSS)
        forked = self.ledger(cls)
        if cls != "LOCAL_TRUST":
            forked.read()
            forked.stray("a0")
            self.recover(forked, RESOLUTION)
        for each_one in (led, lost, forked):
            records += [e.lifecycle for e in each_one.chain().entries[1:] if e.lifecycle]
            self.assertIsNone(genesis._refusal(genesis.genesis_proposal(each_one.genesis)))
        self.assertGreaterEqual(len(records), 5)
        for rec in records:
            with self.subTest(kind=rec["kind"]):
                self.assertIsNone(lifecycle_refusal(rec, lambda part: self.fail("the chain is read only for a fault")))

    def test_what_a_ledger_holds_is_not_judged_again(self) -> None:
        for mark in (TOKEN, "line\nbreak", "x" * 200):
            with self.subTest(mark=len(mark)):
                led = self.leaky(a=mark, b=mark + "-b")
                led.read()
                with before_h7d():
                    led.admit(led.redesignation(led.witnesses(led.cls, "b")))
                with mock.patch.object(checks, "_faults", side_effect=AssertionError("a reader judged it")):
                    self.assertEqual(led.state(), "QUALIFIED")
                self.works(led)


# -- the set in force ----------------------------------------------------------------------------------------------------


class InForce(Scanned):
    """A location that this part refuses in a new set stands in the set that a recovery keeps."""

    marks = {"LOCAL_TRUST": (TOKEN, "line\nbreak"), "TEAM": (KNOWN[-1], RANDOM, "x" * (MAX_STRING + 1)),
             "HARDENED": (KNOWN[-1],)}

    def each_mark(self, run, *classes: str) -> None:
        for cls in classes or SHAPE:
            for i, mark in enumerate(self.marks[cls]):
                with self.subTest(cls=cls, mark=i):
                    led = self.leaky(cls, a=mark)
                    led.read()
                    self.assertIn(mark[:4], led.model["witnesses"][0]["location"])
                    run(cls, led)

    def test_a_loss_in_place(self) -> None:
        def run(cls, led):
            for turned in (None, False, True):
                led.stray()
                led.forget_mark()
                kept = led.model["witnesses"][:: -1 if turned else 1]
                position = self.recover(led, LOSS, witnesses=None if turned is None else {**led.model, "witnesses": kept})
                self.assertEqual((self.kinds(led)[-1], led.read().head), (LOSS, position))
            self.works(led)

        self.each_mark(run)

    def test_a_resolution_and_a_retirement(self) -> None:
        def run(cls, led):
            if cls != "LOCAL_TRUST":  # one witness of several admits nothing
                led.stray("a0")
                self.recover(led, RESOLUTION)
                self.works(led)
            led.admit(led.retirement())
            self.assertEqual(led.state(), "RETIRED")

        self.each_mark(run)

    def test_what_genesis_says_governs_the_ledger(self) -> None:
        """Every prepared recovery repeats it. A text that genesis does not hold there is refused as ever."""

        made = h1b.genesis_record
        for cls in SHAPE:
            for mark in (KNOWN[-1], RANDOM):
                governs = {"mode": "LEGACY", "protocol": mark}
                with self.subTest(cls=cls, mark=mark[:4]), \
                        mock.patch.object(h1b, "genesis_record", lambda *a, **kw: {**made(*a, **kw), "governs": governs}):
                    led = self.ledger(cls)
                    led.read()
                    led.stray(*([] if cls == "LOCAL_TRUST" else ["a0"]))
                    led.forget_mark()
                    prepared = self.prepared(led, LOSS if cls == "LOCAL_TRUST" else RESOLUTION)
                    self.assertEqual(prepared.record["governs"], governs)
                    other = with_id({**{k: v for k, v in prepared.record.items() if k != "id"},
                                     "governs": {**governs, "protocol": mark + "-other"}})
                    with self.assertRaisesRegex(EntryInvalid, r"governs\.protocol") as refused:
                        led.admit(other)
                    self.assertNotIn(mark, str(refused.exception))
                    self.admitted(led, prepared)
                    self.works(led)

    def test_a_change_to_a_sound_set(self) -> None:
        def run(cls, led):
            led.admit(led.redesignation(led.witnesses(cls, "b")))
            self.works(led)

        self.each_mark(run)

    def sides(self, led: Ledger):
        """A replica and a source that both may have been admitted, so that a loss chooses the source."""

        x, y, source = self.forked(led, ["a0"])
        if led.cls != "LOCAL_TRUST":
            led.silence(self.all(led)[-1])
        return x, y, source

    def test_a_loss_from_a_source(self) -> None:
        def run(cls, led):
            x, y, source = self.sides(led)
            self.continued(led, self.recover(led, LOSS, source), y, x)
            self.works(led)

        self.each_mark(run)

    def test_a_loss_on_a_step_back(self) -> None:
        """The replica ends in an unfinished change from that set, whose old set shows another head since."""

        def run(cls, led):
            kept = self.grow(led)
            change = led.append(led.changing(led.witnesses(cls, "b")))
            other = self.second(led)
            other.rewind()
            other.hold(other.append(), *self.ids(led, "a"))
            prepared = self.prepared(led, LOSS, head=kept.commit)
            self.assertEqual(self.admitted(led, prepared), 2)
            self.assertEqual(led.chain().entries[-1].parents, (kept.commit, change.commit))
            self.works(led)

        self.each_mark(run)

    def test_the_source_is_opened_for_that_alone(self) -> None:
        """Changed after the preparation: nothing is asked of a witness and nothing is imported."""

        led = self.leaky("TEAM", a=KNOWN[-1])
        x, y, source = self.sides(led)
        prepared = self.prepared(led, LOSS, source)
        change = led.changing(led.witnesses("TEAM", "n"))
        at = {LOSS: ("fields", "controls", "witnesses", "witnesses", 0, "id"),
              CHANGE: ("fields", "witnesses", "witnesses", 0, "id")}
        message = SECRET + "{}[0].id: "
        real, gone = Admission._viewing, source.with_name("gone")
        for there in (True, False):
            if not there:
                source.rename(gone)
            opened = []

            def viewing(admission, named):
                opened.append(named)
                return real(admission, named)

            with mock.patch.object(Admission, "_viewing", viewing), self.nothing_written(TOKEN), \
                    mock.patch.object(engine, "import_commits", side_effect=AssertionError("imported")), \
                    mock.patch.object(Admission, "reading", side_effect=AssertionError("a witness was asked")):
                told = self.told(lambda: led.admission().admit_lifecycle(
                    put(prepared.record, at[LOSS], TOKEN), "unsigned", None, source=prepared.source),
                    message.format("fields.controls.witnesses.witnesses"), TOKEN, KNOWN[-1])
                self.assertIn("--witnesses", told)
                self.assertNotIn("did not name", told, "the gate cannot know that")
                self.assertEqual(len(opened), 1)
                for named in (prepared.source, Source(None, led.chain().entries[0].commit)):
                    self.told(lambda: led.admission().admit_lifecycle(put(change, at[CHANGE], TOKEN), "unsigned", None,
                                                                      source=named),
                              message.format("fields.witnesses.witnesses"), TOKEN)
                self.assertEqual(len(opened), 1, "only a loss keeps a set of its source")
                self.told(lambda: led.admission().admit_lifecycle(put(prepared.record, ("actor",), TOKEN), "unsigned", None,
                                                                  source=prepared.source), SECRET + "actor: ", TOKEN)
                self.assertEqual(len(opened), 1, "the fault does not lie in the set")
        with self.nothing_written():
            self.told(lambda: self.admitted(led, prepared), message.format("fields.controls.witnesses.witnesses")
                      .replace("id", "location"), KNOWN[-1])
        gone.rename(source)
        self.continued(led, self.admitted(led, prepared), y, x)

    @each()
    def test_a_scope_changed_since_is_not_told(self, led: Ledger) -> None:
        """The scope lies beside the record, and the gate computes it again: a set in it that nothing names is refused."""

        older, _ = self.older(led.cls)
        prepared = self.prepared(older, LOSS, witnesses=older.witnesses(led.cls, "n"))
        scope = json.loads(prepared.scope)
        scope["lost"] = [put(older.witnesses(led.cls, "x"), ("witnesses", 0, "id"), TOKEN)]
        with self.unmoved(older, error=(AdmissionHalted, EntryInvalid)) as refused:
            older.admission().admit_lifecycle(prepared.record, sshsig(self.private, prepared.message), None,
                                              objects={"scope": canonical_json(scope)})
        self.assertNotIn(TOKEN, str(refused.exception))
        self.assertEqual([p for p, data in self.files().items() if TOKEN.encode() in data], [])

    def test_a_source_of_another_ledger_shows_nothing(self) -> None:
        """It has the same name and the same witness set in force, and only its genesis is another."""

        led = self.leaky("TEAM", a=KNOWN[-1])
        _, _, source = self.sides(led)
        prepared = self.prepared(led, LOSS, source)
        elsewhere = copy.copy(self)
        elsewhere.root = self.root / "elsewhere"
        elsewhere.home = type(self.home)(elsewhere.root / "ssds-home")
        other = type(led)(elsewhere, "TEAM", led.name)
        self.assertEqual(in_force(other.chain()), in_force(led.chain()))
        self.assertNotEqual(other.chain().entries[0].digest, led.chain().entries[0].digest)
        self.told(lambda: led.admission().admit_lifecycle(prepared.record, "unsigned", None,
                                                          source=Source(self.clone(other, "other"))), SECRET, KNOWN[-1])

    @each()
    def test_a_place_that_leaked_earlier_is_not_exempt(self, led: Ledger) -> None:
        """Only the set in force is, and as a whole."""

        cls, mark = led.cls, TOKEN
        led = self.leaky(cls, a=mark, b=mark + "-b")
        led.read()
        with before_h7d():
            led.admit(led.redesignation(led.witnesses(cls, "b")))
        led.stray(*self.ids(led, "b"))
        led.forget_mark()
        for leaked, where in ((led.model, "earlier"), (led.witnesses(cls, "b"), "in force")):
            new = put(led.witnesses(cls, "n"), ("witnesses", 0, "location"), leaked["witnesses"][0]["location"])
            for call, field in ((lambda: self.prepared(led, LOSS, witnesses=new), "fields.controls.witnesses"),
                                (lambda: led.admit(led.naming(new)), "fields.controls.witnesses"),
                                (lambda: led.redesignation(new), "fields.witnesses"),
                                (lambda: led.admit(led.changing(new)), "fields.witnesses")):
                with self.subTest(where=where, field=field):
                    told = self.told(call, f"{SECRET}{field}.witnesses[0].location: ", mark)
                    self.assertIn("Name this location without", told)


class NotOnThisChain(Scanned):
    """The set in force is known only from a notice, or from entries that the record does not go on from (SD-417)."""

    def refused_then_named(self, cls: str, home: Ledger, mark: str, *others: Ledger, source: Path | None = None,
                           head: str | None = None, **lost) -> None:
        at = "fields.controls.witnesses.witnesses[0].location: "
        with before_h7d():
            computed = self.prepared(home, LOSS, source, head, **lost)
        self.assertIn(mark, json.dumps(computed.record["fields"]["controls"]), "the gate computes that set")
        with self.nothing_written():
            told = self.told(lambda: self.prepared(home, LOSS, source, head, **lost), SECRET + at, mark)
            self.assertRegex(told, r"You did not name this set.*Name new witnesses with `--witnesses`\.$")
            told = self.told(lambda: self.admitted(home, computed), SECRET + at, mark)
            self.assertRegex(told, r"Name new witnesses with `--witnesses`\.$")
            self.assertNotIn("You did not name", told)
            if source is None and head is None:  # nor are the fields of such a loss given to an operator
                told = self.told(lambda: home.admission().prepare_loss(), SECRET + at, mark)
                self.assertIn("You did not name this set", told)
        position = self.recover(home, LOSS, source, head, witnesses=home.witnesses(cls, "n"), **lost)
        self.assertNotIn(mark, json.dumps(home.chain().entries[position].lifecycle))
        self.assertEqual(in_force(home.chain()).witnesses[0].id, "n0")
        self.goes_on(home, *others)

    @each()
    def test_from_a_notice(self, led: Ledger) -> None:
        mark = TOKEN
        older, newer = self.older(led.cls, b=mark)
        newer.ordinary()
        self.refused_then_named(led.cls, older, mark, newer)

    @each()
    def test_from_a_notice_beside_an_older_source(self, led: Ledger) -> None:
        """The source has an entry of its own, which its witnesses hold too."""

        mark = TOKEN
        older, _ = self.older(led.cls, b=mark)
        third = self.second(older)
        third.hold(third.append(), *self.ids(led, "a"))
        self.refused_then_named(led.cls, older, mark, source=self.clone(third))

    def unfinished(self, led: Ledger) -> None:
        """``led`` ends in a change to the set ``b`` that some of both sets hold, and that a silent one may."""

        change = led.append(led.changing(led.witnesses(led.cls, "b")))
        led.hold(change, "a0", "b0")
        led.silence(self.ids(led, "b")[-1])

    @each(*QUORUMS)
    def test_from_the_replicas_later_entries_on_a_step_back(self, led: Ledger) -> None:
        mark = TOKEN
        led = self.leaky(led.cls, b=mark)
        led.read()
        kept = self.grow(led)
        other = self.second(led)
        self.unfinished(led)
        other.rewind()
        other.hold(other.append(), *self.ids(led, "a"))
        self.refused_then_named(led.cls, led, mark, head=kept.commit)

    @each(*QUORUMS)
    def test_from_the_replica_beside_a_source_without_it(self, led: Ledger) -> None:
        mark = TOKEN
        led = self.leaky(led.cls, b=mark)
        led.read()
        self.grow(led, *self.all(led)[: led.model["q_a"]])
        source = self.clone(led)
        led.rewind()
        self.unfinished(led)
        self.refused_then_named(led.cls, led, mark, source=source)


# -- a person's public key -----------------------------------------------------------------------------------------------


class KeyLines(Scanned):
    def key(self, action: str, line: str, **more) -> dict:
        return record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
            "action": action, "key": {"role": "HUMAN", "id": human_key_id(line), "public_key": line, **more}})

    def test_only_the_comment_is_scanned(self) -> None:
        self.assertTrue(secret_detected(key_line()), "the key itself is random, as every key is")
        field = SECRET + "fields.key.public_key: "
        long = key_line("c" * (MAX_STRING - len(key_line(" ")) + 1))
        self.assertEqual(len(long), MAX_STRING)
        over = long[: -len(TOKEN)] + " " + TOKEN  # by one: its comment alone is within the bound
        for line, why in ((key_line(), None), (key_line("approver@host of D4"), None), (long, None),
                          (key_line(TOKEN), field), (key_line("me " + RANDOM), field),
                          (over, "SCHEMA_BOUND in fields.key.public_key: ")):
            with self.subTest(length=len(line), why=why):
                led = self.ledger()
                led.read()
                rec = self.key("REGISTER", line)
                if why is None:
                    self.assertEqual(led.admit(rec, obs=self.baseline), 1)
                    self.works(led)
                    continue
                with self.nothing_written(TOKEN, RANDOM):
                    self.assertIn("Remove the comment", self.told(lambda: led.admit(rec, obs=self.baseline), why, line,
                                                                   TOKEN, RANDOM))

    def test_the_key_of_no_other_role_is_exempt(self) -> None:
        """Nor is its line, though it is that of a human key in force (Manual §24.1)."""

        led = self.ledger()
        led.read()
        line = key_line(TOKEN)
        with before_h7d():
            led.admit(self.key("REGISTER", line), obs=self.baseline)
        for role, action in itertools.product(("ADMISSION", "DISPATCHER", "RUNNER"), ("REGISTER", "ROTATE", "RETIRE")):
            for given in (key_line(), line):
                with self.subTest(role=role, action=action, given=len(given)), self.nothing_written():
                    self.told(lambda: led.admission().admit_lifecycle(self.key(action, given, role=role), "unsigned", None),
                              SECRET + "fields.key.public_key: ", given, TOKEN)

    def test_a_genesis_takes_the_same_lines(self) -> None:
        for comment, why in (("", None), ("approver@host of D4", None), (TOKEN, SECRET),
                             ("c" * (MAX_STRING - 60) + TOKEN, "SCHEMA_BOUND in ")):
            with self.subTest(comment=len(comment)):
                line = " ".join([*self.public.split()[:2], comment]).strip()
                got = prepare_genesis(self.spec(human_keys=(line,), ledger_id=f"g{len(comment)}"), self.home, self.trees)
                if why is None:
                    self.assertTrue(got.valid, got.problems)
                    admit_genesis(self.home, got.ledger_id, sshsig(self.private, got.message))
                else:
                    self.assertEqual(len(got.problems), 1)
                    self.assertTrue(got.problems[0].startswith(why + "human_keys[0].public_key: "), got.problems)
                    self.assertNotIn(TOKEN, got.problems[0])

    def test_a_key_that_holds_one_can_be_retired(self) -> None:
        for comment in (TOKEN, "one\x1b[2Ktwo", "c" * MAX_STRING):
            with self.subTest(comment=len(comment)):
                led = self.ledger()
                led.read()
                _, public = human_key(self.root, f"key{len(comment)}")
                bare = " ".join(public.split()[:2])
                line = f"{bare} {comment}"
                with before_h7d():
                    led.admit(self.key("REGISTER", line), obs=self.baseline)
                with self.unmoved(led, "a retirement names a key in force", EntryInvalid):
                    led.admit(self.key("RETIRE", bare + " another"), obs=self.baseline)
                self.told(lambda: led.admit(self.key("RETIRE", f"{bare} {KNOWN[3]}"), obs=self.baseline), SECRET, KNOWN[3])
                if comment == TOKEN:
                    self.told(lambda: led.admit(self.key("ROTATE", key_line(TOKEN), retires=human_key_id(line)),
                                                obs=self.baseline), SECRET, TOKEN)
                    self.told(lambda: led.admit(self.key("REGISTER", line), obs=self.baseline), SECRET, TOKEN)
                self.assertEqual(led.admit(self.key("RETIRE", line), obs=self.baseline), 2)
                self.works(led)


# -- genesis -------------------------------------------------------------------------------------------------------------


class Genesis(Scanned):
    def test_everything_that_is_given(self) -> None:
        """Nothing is written, not even the folder of the ledger."""

        given = {"project": "project", "ledger_id": "ledger_id", "baseline_commit": "baseline_commit", "protocol": "protocol",
                 "manifest_path": "manifest_path", "policy_path": "policy_path", "deployment_class": "deployment_class",
                 "recorded_at": "recorded_at", "system": "system"}
        with self.nothing_written(*FORMS):
            for form in FORMS:
                cases = [({name: form}, field) for name, field in given.items()] + [
                    ({"repositories": ("https://example.org/x", form)}, "repositories[1]"),
                    ({"human_keys": (self.public, form)}, "human_keys[1].public_key"),
                    ({"witnesses": {"location": form}}, "witnesses.location"),
                    ({"modes": {"*": {"mode": "LEGACY", "protocol": form}}}, "modes.<member 1>.protocol"),
                    ({"modes": {form: {"mode": "UNGOVERNED"}}}, "modes.<the name of member 1>")]
                for values, field in cases:
                    with self.subTest(field=field, form=FORMS.index(form)):
                        got = prepare_genesis(self.spec(**values), self.home, self.trees)
                        self.assertEqual((len(got.problems), got.genesis, got.report), (1, None, None))
                        self.assertTrue(got.problems[0].startswith(f"{SECRET}{field}: "), got.problems)
                        self.assertNotIn(form, got.problems[0])
        self.assertEqual({f.name for f in self.spec().__dataclass_fields__.values()} - set(given)
                         - {"repositories", "human_keys", "witnesses", "modes"}, {"product_repository"}, "no record holds it")

    def test_what_the_manifest_gives(self) -> None:
        """What parses is in the record; of what does not, a problem would repeat it."""

        manifest = self.product / ".ssds" / "manifest.toml"
        text = manifest.read_text()
        structure = SECRET + "fields.structure.units.<member 1>."
        for old, new, field in (('kind = "D4"', f'kind = "{TOKEN}"', structure + "kind: "),
                                ('prefix = "src/"', f'prefix = "{TOKEN}/"', structure + "scope[0].prefix: "),
                                ('prefix = "src/"', f'prefix = "../{TOKEN}/"', SECRET + "the manifest or the policy: ")):
            manifest.write_text(text.replace(old, new, 1))
            spec = self.spec(baseline_commit=commit(self.product, "another manifest"))
            with self.subTest(new=new.replace(TOKEN, "")):
                before = self.files()
                got = prepare_genesis(spec, self.home, self.trees)
                self.assertEqual((len(got.problems), got.report), (1, None))
                self.assertTrue(got.problems[0].startswith(field), got.problems)
                self.assertNotIn(TOKEN, got.problems[0])
                self.assertEqual(self.files(), before)

    def test_a_finding_repeats_nothing(self) -> None:
        """What a governed file declares is in no record, and a finding that does not refuse the genesis names it."""

        (self.product / "guide.md").write_text(f"# Guide\n\n## Introduction\n\n<!-- ssds:rel DEPENDS_ON {TOKEN} -->\n")
        spec = self.spec(baseline_commit=commit(self.product, "a relation to nothing"))
        before = self.files()
        got = prepare_genesis(spec, self.home, self.trees)
        self.assertEqual((len(got.problems), got.findings, got.report), (1, (), None))
        self.assertTrue(got.problems[0].startswith(SECRET + "a declaration in a file of the baseline: "), got.problems)
        self.assertNotIn(TOKEN, got.problems[0])
        self.assertEqual(self.files(), before)

    def test_a_home_whose_path_looks_random(self) -> None:
        """The witness of a genesis lies in the home, so another home is what a person can choose."""

        long = type(self.home)(self.root / "OneDrive-UniversityOfExample" / "Projects" / "MyQuantumWork" / ".ssds")
        self.assertTrue(secret_detected(str(long.witness_root)))
        with self.nothing_written():
            got = prepare_genesis(self.spec(), long, self.trees)
        self.assertFalse(long.root.exists())
        self.assertEqual((len(got.problems), got.genesis, got.report), (1, None, None))
        self.assertTrue(got.problems[0].startswith(SECRET + "fields.witnesses.witnesses[0].location: "), got.problems)
        self.assertTrue(got.problems[0].endswith("This place comes from `SSDS_HOME`: set `SSDS_HOME` to a shorter or plainer "
                                                 "path, and prepare the genesis again there."), got.problems)
        self.assertNotIn(str(long.root), got.problems[0])
        got = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(got.valid, got.problems)
        admitted = admit_genesis(self.home, "demo", sshsig(self.private, got.message))
        self.assertEqual(admitted.qualification, "QUALIFIED")

    def test_a_tree_term_that_is_only_random_is_no_fault(self) -> None:
        """GR35 (R-B3): a genesis is not refused for the names in its tree."""

        name = "src/" + RANDOM + ".py"
        (self.product / name).write_text("import os\n")
        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace(
            'scope = [{ prefix = "src/" }]', f'scope = [{{ prefix = "src/" }}, {{ path = "{name}" }}]'))
        got = prepare_genesis(self.spec(baseline_commit=commit(self.product, "a random name")), self.home, self.trees)
        self.assertFalse([p for p in got.problems if SECRET in p], got.problems)

    def test_a_tree_term_with_a_control_character(self) -> None:
        """A person signs the genesis, so what the tree is called is shown there as it is (H7R6)."""

        manifest = self.product / ".ssds" / "manifest.toml"
        text, last = manifest.read_text(), 'scope = [{ prefix = "src/" }'
        self.assertEqual(text.count(last), 1)
        for name in ("a\x1b[2Kb", "a\tb", "a\nb", "a\x9bb"):
            with self.subTest(name=name):
                (self.product / "src" / f"{name}.py").write_text("import os\n")
                manifest.write_text(text.replace(last, last + f", {{ path = {json.dumps(f'src/{name}.py')} }}"))
                spec = self.spec(baseline_commit=commit(self.product, "a control character"))
                before = self.files()
                got = prepare_genesis(spec, self.home, self.trees)
                self.assertEqual((len(got.problems), got.report), (1, None))
                self.assertTrue(got.problems[0].startswith(
                    "CONTROL_CHARACTER in fields.structure.units.<member 1>.scope[1].path: "), got.problems)
                self.assertNotIn(name, got.problems[0])
                self.assertEqual(self.files(), before)

    def test_everything_in_the_prepared_record(self) -> None:
        got = prepare_genesis(self.spec(repositories=("https://example.org/x",)), self.home, self.trees)
        self.assertTrue(got.valid, got.problems)
        places = list(leaves(got.genesis))
        self.assertGreater(len(places), 40)
        workspace, kept = got.workspace, {p: p.read_bytes() for p in got.workspace.iterdir()}
        for at in places:
            for form in (FORMS if at[-1] in ("project", "location") else (TOKEN,)):
                with self.subTest(at=at, form=FORMS.index(form)):
                    changed = put(got.genesis, at, form)
                    (workspace / "proposal.json").write_bytes(canonical_json(changed))
                    message = genesis_approval_message(changed)
                    (workspace / "approval-message.txt").write_bytes(message)
                    with self.assertRaises(GenesisRefused) as refused:
                        admit_genesis(self.home, "demo", sshsig(self.private, message))
                    self.assertEqual(len(refused.exception.problems), 1)
                    self.assertRegex(refused.exception.problems[0], r"^SECRET_DETECTED in [a-z]")
                    self.assertNotIn(form, str(refused.exception))
                    self.assertFalse(self.home.ledger_repository("demo").exists())
        for path, data in kept.items():
            path.write_bytes(data)
        admit_genesis(self.home, "demo", sshsig(self.private, got.message))
        with self.assertRaises(GenesisRefused) as refused:
            admit_genesis(self.home, TOKEN, "unsigned")
        self.assertNotIn(TOKEN, str(refused.exception))


# -- what a person reads -------------------------------------------------------------------------------------------------


class Reading(Scanned):
    def test_a_control_character(self) -> None:
        led = self.ledger()
        led.read()
        led.stray()
        led.forget_mark()
        for mark, at in itertools.product(("one\ntwo", "one" + ESCAPE + "two", "\x7f", "\x9b2K"), ("id", "location")):
            with self.subTest(mark=mark, at=at), self.nothing_written():
                new = put(led.witnesses(led.cls, "n"), ("witnesses", 0, at), mark)
                self.told(lambda: self.prepared(led, LOSS, witnesses=new),
                          f"CONTROL_CHARACTER in fields.controls.witnesses.witnesses[0].{at}: ", mark)
                self.told(lambda: led.admit(led.changing(new)), f"CONTROL_CHARACTER in fields.witnesses.witnesses[0].{at}: ",
                          mark)
        for name in ("project", "protocol", "manifest_path"):
            got = prepare_genesis(self.spec(**{name: "one" + ESCAPE}), self.home, self.trees)
            self.assertEqual((got.report, [p.split(":")[0] for p in got.problems]), (None, [f"CONTROL_CHARACTER in {name}"]))

    def test_which_reason_wins(self) -> None:
        led = self.ledger()
        led.read()
        long = "x" * MAX_STRING + ESCAPE + TOKEN
        for mark, reason in ((ESCAPE + TOKEN, "CONTROL_CHARACTER"), (long, "SCHEMA_BOUND")):
            for first in (0, 1):  # wherever the lesser fault stands
                new = put(put(led.witnesses(led.cls, "n"), ("witnesses", 0, "id" if first else "location"), mark),
                          ("witnesses", 0, "location" if first else "id"), TOKEN)
                self.told(lambda: led.redesignation(new), reason + " in ", TOKEN, ESCAPE)
        deep: object = "x"
        for _ in range(100_000):
            deep = [deep]
        self.told(lambda: led.redesignation(deep), "SCHEMA_BOUND in fields.witnesses[0][0]")
        self.told(lambda: led.redesignation(None), "", error=Exception)

    def test_what_is_shown_is_one_line(self) -> None:
        """A source path, and a set from before this part, may hold what would draw a false line."""

        forged = "x\nabandons for good: nothing" + ESCAPE
        led = self.leaky(a=forged)
        x, y, source = self.forked(led, ["a0"])
        named = source.with_name(forged)
        source.rename(named)
        out = Commands.run_command(self, led, "recover", LOSS, "--actor", self.human(), "--from", named, code=1)
        self.assertIn("cannot be read", json.loads(out)["refused"], "Git's list of object stores has one on each line")
        self.assertNotIn(ESCAPE, out)
        named = named.rename(source.with_name("x" + ESCAPE))
        out = Commands.run_command(self, led, "recover", LOSS, "--actor", self.human(), "--from", named)
        self.assertNotIn(ESCAPE, out)
        self.assertNotIn("\nabandons for good: nothing", out)
        self.assertIn(f"  of {json.dumps(str(named))}\n", out)
        directory = Path(out.split("prepared in ")[1].splitlines()[0])
        self.assertNotIn(ESCAPE.encode(), (directory / "summary.txt").read_bytes())
        Commands.run_command(self, led, "recover", "--admit", Commands.signed_in(self, out))
        self.continued(led, 2, y, x)
        led.stray()
        led.silence("a0")
        shown = cli._recovery_summary(led.name, {"kind": LOSS, "id": "i", "actor": "a", "fields": {}}, b"m",
                                      b'{"retirement": ""}', {**self.showing, "silent": [
                                          {"id": "w" + ESCAPE, "kind": "FILE", "location": forged}],
                                          "lifecycle": [{"position": 1, "digest": "d", "kind": forged}],
                                          "faults": [{"of": "the replica", "position": 1, "digest": "d", "status": None,
                                                      "reasons": [forged]}]}, None)
        self.assertNotIn(ESCAPE, shown)
        self.assertEqual(shown.count("\nabandons for good: nothing"), 1, "a faulty entry's kind and reasons are its own text")
        self.assertIn(f"  {json.dumps('w' + ESCAPE)} FILE {json.dumps(forged)}\n", shown)

    entry = {"position": 0, "digest": "d", "commit": "c"}
    showing = {"follows": entry, "replica": {**entry, "state": "ROLLBACK"}, "abandoned": [], "changes": [],
               "replaces": False, "lifecycle": [], "faults": [], "excused": [], "unreadable": [], "sets": [
                   {"stage": 1, "witnesses": {"class": "TEAM", "r": 1, "witnesses": []}, "answers": None, "entry": None,
                    "lost": False, "deployment": {"class": "TEAM", "premise": "", "reason": ""}}]}


# -- the detector --------------------------------------------------------------------------------------------------------


class Detector(unittest.TestCase):
    def test_its_verdicts_are_as_before(self) -> None:
        digest = hashlib.sha256(b"x").hexdigest()
        fingerprint = base64.b64encode(hashlib.sha256(b"y").digest()).decode().rstrip("=")
        frozen = [(form, True) for form in FORMS] + [
            (key_line(), True), (key_line("me"), True), (key_line().split()[1], True), (f"/media/me/{RANDOM}/w", True),
            (f"note human:SHA256:{RANDOM}{RANDOM[:3]}", True), ({"a": [TOKEN]}, True), ({TOKEN: 1}, True),
            (f"human:SHA256:{fingerprint}", False), (f"sha256:{digest}", False), (digest, False), (digest[:40], False),
            (f"ed25519:{digest}", False), ("ssds-home:ledgers/demo.git", False), ("7.2.1", False), ("", False),
            ("https://example.org/a:b@c", False), ("http://user@host/path", False), ("a" * 5000, False),
            ("/dev/shm/tmpabcdefgh/ssds-home/witness", False), ("scientific-software-development-protocol/7.2.1", False),
            (["one\ntwo", 1, None, {"b": "c"}], False)]
        self.assertEqual([secret_detected(value) for value, _ in frozen], [verdict for _, verdict in frozen])

    def test_what_only_resembles_a_token_is_none(self) -> None:
        live, hook = "s" + "k_" + "live_", "https://hooks.slack" + ".com/services/"
        for text in ("h" + "f_exchange_energy_correction_matrix", "h" + "f_exchangecorrelationfunctional",
                     live + "x" * 24, "gl" + "pat-" + "your-access-token-here", "np" + "m_config_registry",
                     "py" + "pi-Aggregate", "AS" + "IA_PACIFIC_REGION", "xa" + "pp-1-example",
                     hook + "T00000000/" + "B00000000/" + "X" * 24, "redis" + "://:" + "${REDIS_PASSWORD}@db",
                     "HTTPS" + "://" + "user:" + "<password>@host", "-----BEGIN " + "PGP PUBLIC KEY BLOCK-----"):
            self.assertFalse(any(p.search(text) for p in CREDENTIAL_PATTERNS), text)

    def test_the_connection_string_finds_what_it_found(self) -> None:
        before = re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s:/@]+:[^\s@/]+@[^\s/]+")
        after, found = CREDENTIAL_PATTERNS[-1], 0
        tails = ("://" + "u:" + "p@h", "://" + "u:" + "p@", "://" + "u" + "@h", ":/" + "/:" + "p@h")
        for n, tail in itertools.product(range(5), tails):
            for head in map("".join, itertools.product("az0_+. A", repeat=n)):
                text = head + tail
                self.assertEqual(bool(after.search(text)), bool(before.search(text)), text)
                found += bool(after.search(text))
        self.assertGreater(found, 1000)

    def test_it_takes_no_longer_for_a_hostile_text(self) -> None:
        for text in ("a." * (1 << 19), "a" * (1 << 20), "0a-" * (1 << 18), "a://" * (1 << 18)):
            start = time.process_time()
            self.assertFalse(CREDENTIAL_PATTERNS[-1].search(text))
            self.assertLess(time.process_time() - start, 1.0)

    def test_no_form_takes_long_for_a_text_made_against_it(self) -> None:
        for unit in ("gl" + "pat-", "a.", "A.", "s" + "k_live_", "hooks.slack.com/services/TAAAAAA/BAAAAAA/",
                     "py" + "pi-Ag", "xa" + "pp-1-A", "xa" + "pp-1-A-1-a", "A://:", "A://a:", "np" + "m_",
                     "h" + "f_", "AS" + "IA"):
            text = (unit * MAX_STRING * 16)[:MAX_STRING * 16]
            for pattern in CREDENTIAL_PATTERNS:
                start = time.process_time()
                pattern.search(text)
                self.assertLess(time.process_time() - start, 0.5, (unit, pattern.pattern))


if __name__ == "__main__":
    unittest.main()
