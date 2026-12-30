"""Phase H §3.11 H5a, on fixture ledgers with private files signed by fixture humans."""

from __future__ import annotations

import errno
import hashlib
import json
import unittest
from unittest import mock

from typer.testing import CliRunner

from ssds.admission import engine
from ssds.admission.engine import Admission, EntryInvalid, IncidentOpen
from ssds.admission.request import request_id
from ssds.admission.ruleset import LifecycleRefused, digest as policy_digest
from ssds import cli
from ssds.cli import HomeAccess
from ssds.core.api.v1 import canonical_json
from ssds.derivation import History
from ssds.interface import mcp
from ssds.interface.operations import Session
from ssds.ledger import qualification
from ssds.ledger.append import AppendRefused, retirement_statement, write_retirement
from ssds.ledger.qualification import HomeRefused, StateRefused, publish_private
from ssds.ledger.read import human_key_id, ledger_ref, lifecycle_message
from ssds.ledger.schema import ENTRY_KINDS, LIFECYCLE_TIER

from ._fixtures import commit, entry, git, human_key, record, sshsig
from .test_admission_requests import finding
from .test_gate_lift_l7c import WAIT, Publishing
from .test_gate_lift_l7f import CLAIMS
from . import test_gate_lift_l8l_admission
from .test_gate_lift_l9h_adoption import AdoptionFixture
from .test_phase_h_h1a import free
from .test_phase_h_h1b import Fixture, NOWHERE
from .test_phase_h_h1c import Fixture as LossFixture


def identity(entry):
    return {"position": entry.position, "digest": entry.digest}


def snapshot(home, ledger_id, *witnesses):
    repo = home.ledger_repository(ledger_id)
    paths = [home.witness_root, home.root / "keys", *witnesses]
    journal = home.root / "state" / ledger_id / "dispatcher-journal.jsonl"
    return (git(repo, "rev-parse", ledger_ref(ledger_id)),
            {p: p.read_bytes() for path in paths for p in path.rglob("*") if p.is_file()},
            journal.read_bytes() if journal.is_file() else None)


class IncidentFiles:
    def directory(self, ledger_id):
        return self.home.root / "state" / ledger_id / "incidents"

    def signed_file(self, chain, *, close=None, anchor=None, private=None, namespace="ssds-incident", **fields):
        base = {"incident": "OPEN" if close is None else "CLOSE", "ledger_id": chain.ledger_id,
                "genesis_digest": chain.entries[0].digest, "entry": identity(anchor or chain.entries[-1]),
                "actor": self.human(), "recorded_at": "2026-10-19T00:00:00Z"}
        if close is None:
            base["exposed"] = ["test credential"]
        else:
            base.update(opening=close, replaces=[], outcome="ERROR", record=None,
                        account=["the fixture reported no exposure"], document=None)
        body = {**base, **fields}
        signature = sshsig(private or self.private, b"ssds incident v1\n" + canonical_json(body), namespace)
        return canonical_json({"body": body, "signature": signature})

    def put(self, ledger_id, data, name=None):
        digest = hashlib.sha256(data).hexdigest()
        publish_private(self.directory(ledger_id) / (name or digest + ".json"), data)
        return digest

    def write(self, led, *, name=None, **fields):
        return self.put(led.name, self.signed_file(led.chain(), **fields), name)

    def view(self, led):
        return Session(led.access(), self.trees).status()["incident"]

    def opened(self, led):
        shown = self.view(led)
        self.assertIsNotNone(shown, "the incident must be visible")
        return {f["digest"] for f in shown["files"]}


class Verdict(IncidentFiles, Fixture):
    def test_copied_closings_cannot_cover_another_opening_or_its_lapsed_closing(self):
        led = self.ledger()
        a = self.write(led, exposed=["a"])
        b = self.write(led, exposed=["b"])
        bad = self.write(led, close=b, namespace="ssds")
        self.assertEqual(self.opened(led), {a, b, bad})
        self.assertEqual((self.directory(led.name) / (bad + ".lapsed")).read_bytes(), b"")
        self.write(led, close=a, replaces=[b, bad])
        self.assertEqual(self.opened(led), {b, bad})
        clean = self.write(led, close=b)
        self.assertEqual(self.opened(led), {bad})
        self.assertNotEqual(clean, bad)
        self.write(led, close=b, replaces=[bad])
        self.assertIsNone(self.view(led))

    def test_closing_record_must_match_an_admitted_entry_of_its_outcome(self):
        for outcome, reference in (("ROTATED", lambda e: identity(e)),
                                   ("RETIRED", lambda e: {"position": e.position, "digest": NOWHERE}),
                                   ("ERROR", lambda e: identity(e))):
            with self.subTest(outcome=outcome):
                led = self.ledger()
                opening = self.write(led)
                led.ordinary()
                closer = self.write(led, close=opening, outcome=outcome, record=reference(led.chain().entries[-1]))
                self.assertEqual(self.opened(led), {opening, closer})
                self.write(led, close=opening, replaces=[closer], outcome="ROTATED")
                self.assertIsNone(self.view(led))

    def test_copied_closing_account_is_an_intake_check(self):
        led = self.ledger()
        opening = self.write(led)
        closer = self.write(led, close=opening, account=[], document=None)
        self.assertIsNone(self.view(led))
        self.assertFalse((self.directory(led.name) / (closer + ".lapsed")).exists())

    def test_provisional_anchor_is_outside_verdict_but_held_anchor_can_close(self):
        led = self.ledger()
        head = led.chain().entries[-1]
        opening = self.write(led)
        led.append()
        future = self.write(led, close=opening)
        self.assertEqual(self.opened(led), {opening, future})
        self.assertEqual(led.read().provisional, 1)
        self.write(led, close=opening, anchor=head, replaces=[future])
        self.assertIsNone(self.view(led))
        self.assertEqual(led.read().provisional, 1)

    def test_unqualified_and_rollback_are_visible_and_do_not_mark(self):
        led = self.ledger()
        opening = self.write(led)
        led.silence("a0")
        self.assertEqual(led.read().state, "UNQUALIFIED")
        self.assertEqual(self.opened(led), {opening})
        closer = self.write(led, close=opening, namespace="ssds")
        shown = self.view(led)
        self.assertIsNotNone(shown)
        self.assertEqual(shown["message"], "whether an incident is open cannot be told now")
        led.answer("a0")
        led.ordinary()
        newest_opening = self.write(led, exposed=["lately"])
        closing = self.write(led, close=newest_opening)
        tip = led.rewind()
        self.assertEqual(led.read().state, "ROLLBACK")
        self.assertFalse((self.directory(led.name) / (closing + ".lapsed")).exists())
        led.move(tip)
        self.write(led, close=opening, replaces=[closer])
        self.assertIsNone(self.view(led))

    def test_damaged_foreign_oversize_and_nested_files(self):
        led = self.ledger()
        opening = self.signed_file(led.chain())
        digest = hashlib.sha256(opening).hexdigest()
        cut = self.put(led.name, opening[:-1], digest + ".json")
        foreign = self.write(led, ledger_id="unrelated")
        unknown_key, unknown_public = human_key(self.root, "unknown")
        unknown = self.write(led, private=unknown_key, actor=human_key_id(unknown_public))
        real_read = qualification.read_whole

        def cannot_read(path, bound):
            if path.name == "unreadable":
                raise PermissionError(errno.EACCES, "unreadable")
            return real_read(path, bound)

        oversized = self.put(led.name, b"x" * (qualification.JSON_BYTES + 1), "over-bound")
        self.put(led.name, b"temp", ".leftover.tmp")
        self.put(led.name, b"partial", "unreadable")
        directory = self.directory(led.name)
        (directory / "backup").mkdir()
        with mock.patch.object(qualification, "read_whole", cannot_read):
            shown = self.view(led)
        self.assertEqual({item["digest"] for item in shown["files"]}, {cut, oversized, foreign, unknown, None})
        self.assertIn("incident file cannot be read", {item["reason"] for item in shown["files"]})
        self.assertIn("subfolder in the incident directory", {item["reason"] for item in shown["files"]})
        (directory / "backup").rmdir()
        (directory / "unreadable").unlink()
        self.write(led, close=digest, replaces=[cut])
        for damaged in (foreign, unknown, oversized):
            self.write(led, close=damaged)
        self.assertIsNone(self.view(led))
        self.put(led.name, opening, "good-copy")
        self.assertIsNone(self.view(led), "identity follows the bytes")
        (directory / "link").symlink_to("good-copy")
        with self.assertRaises(HomeRefused):
            led.access()

    def test_compromise_after_the_anchor_lapses_but_retirement_and_rotation_do_not(self):
        for action in ("ROTATE", "RETIRE", "COMPROMISED"):
            with self.subTest(action=action):
                led = self.ledger()
                other, public = human_key(self.root, f"other-{action}")
                next_actor = human_key_id(public)
                first = {"role": "HUMAN", "id": self.human(), "public_key": self.public}
                second = {"role": "HUMAN", "id": next_actor, "public_key": public}
                admission = led.admission()

                def change(actor, key, private, **fields):
                    req = record("KEY_LIFECYCLE", target=None, actor=actor, fields={"key": key, **fields})
                    sig = sshsig(private, admission.lifecycle_message(req))
                    admission.admit_lifecycle(req, sig, self.baseline)

                change(self.human(), second, self.private, action="REGISTER")
                opening = self.write(led)
                closer = self.write(led, close=opening)
                self.assertIsNone(self.view(led))
                if action == "ROTATE":
                    _, third = human_key(self.root, "third")
                    change(next_actor, {"role": "HUMAN", "id": human_key_id(third), "public_key": third,
                                        "retires": self.human()}, other, action=action)
                else:
                    extra = {"from_position": 2} if action == "COMPROMISED" else {}
                    change(next_actor, first, other, action=action, **extra)
                if action == "COMPROMISED":
                    self.assertEqual(self.opened(led), {opening, closer})
                    self.assertTrue((self.directory(led.name) / (closer + ".lapsed")).exists())
                else:
                    self.assertIsNone(self.view(led))

    def test_retired_view_needs_quorum_or_a_closing_at_the_held_retirement(self):
        led = self.ledger("TEAM")
        opening = self.write(led)
        with mock.patch.object(engine, "write_retirement", side_effect=OSError(errno.EIO, "statement unavailable")):
            with self.assertRaisesRegex(engine.AdmissionHalted, "q_a"):
                led.admit(led.retirement())
        chain = led.chain()
        statement = retirement_statement(led.key, led.name, chain.entries[-1])
        write_retirement(led.at("a0"), statement)
        self.assertEqual(led.read().state, "RETIRED")
        shown = self.view(led)
        self.assertIsNotNone(shown)
        self.assertEqual(shown["message"], "the end of the incident halt cannot be told now")
        self.write(led, close=opening, outcome="RETIRED", record=identity(chain.entries[-1]))
        self.assertIsNone(self.view(led))
        self.write(led, exposed=["other incident"])
        self.assertIsNotNone(self.view(led))
        write_retirement(led.at("a1"), retirement_statement(led.other, led.name, chain.entries[-1]))
        self.assertIsNone(self.view(led))

    def test_start_completes_a_partly_held_entry_during_the_halt(self):
        led = self.ledger("TEAM")
        opening = self.write(led)
        self.kill(lambda: led.ordinary(), 1)
        self.assertEqual((led.read().state, led.holders(1)), ("UNQUALIFIED", ["a0"]))
        self.assertEqual(self.opened(led), {opening})
        head = led.admission().held_head().entries[-1]
        self.assertEqual((head.position, led.read().state), (1, "QUALIFIED"))
        self.assertGreaterEqual(len(led.holders(1)), led.model["q_a"])
        self.assertEqual(self.opened(led), {opening})

    def test_retirement_statement_without_entry_is_not_a_retirement_record(self):
        led = self.ledger("TEAM")
        opening = self.write(led)
        bogus = self.signed(led, position=1)
        write_retirement(led.at("a0"), bogus)
        self.write(led, close=opening, outcome="RETIRED", record={"position": 1, "digest": NOWHERE})
        held = led.read()
        self.assertEqual(held.state, "RETIRED")
        self.assertIn(opening, self.opened(led))
        self.assertFalse(list(self.directory(led.name).glob("*.lapsed")))


class Marks(IncidentFiles, Fixture):
    def test_failed_first_mark_refuses_and_does_not_rewrite_an_older_mark(self):
        led = self.ledger()
        opening = self.write(led)
        bad = self.write(led, close=opening, namespace="ssds")
        self.view(led)
        mark = self.directory(led.name) / (bad + ".lapsed")
        original = mark.stat()
        next_bad = self.write(led, close=opening, outcome="RETIRED")
        failed = self.directory(led.name) / (next_bad + ".lapsed")
        writes = []

        def fail(path, data):
            self.assertFalse(free(self.home.high_water(led.name).lock), "lapse writes hold the mark's lock")
            writes.append(path)
            publish_private(path, data)
            raise OSError(errno.EIO, "directory sync failed")

        before = snapshot(self.home, led.name, *led.folders.values())
        with mock.patch.object(qualification, "publish_private", fail):
            with self.assertRaisesRegex(StateRefused, "lapse mark"):
                self.view(led)
            with self.assertRaisesRegex(engine.AdmissionHalted, "lapse mark"):
                led.ordinary()
        self.assertEqual(writes, [failed, failed])
        self.assertFalse(failed.exists())
        self.assertEqual(mark.stat().st_ino, original.st_ino)
        self.assertEqual(snapshot(self.home, led.name, *led.folders.values()), before)
        self.assertEqual(self.opened(led), {opening, bad, next_bad})

    def test_trial_does_not_keep_a_lapse(self):
        led = self.ledger()
        opening = self.write(led)
        closer = self.write(led, close=opening, namespace="ssds")
        trial, _ = led.admission().trial_qualification(led.chain())
        self.assertEqual(trial.state, "QUALIFIED")
        mark = self.directory(led.name) / (closer + ".lapsed")
        self.assertFalse(mark.exists())
        self.assertEqual(self.opened(led), {opening, closer})
        self.assertTrue(mark.is_file())

    def test_older_qualified_reader_retries_before_marking_a_new_closing(self):
        led = self.ledger()
        opening = self.write(led)
        led.read()
        old = led.chain()
        real = qualification.HighWaterStore.advance

        def interleave(store, seen, head, unmoved, pin=None, incidents=None):
            qualification.HighWaterStore.advance = real
            # The next entry has reached its witness, but nobody has kept the new high-water mark yet.
            led.hold(led.append())
            self.assertEqual(store.get(), seen)
            self.write(led, close=opening)
            return real(store, seen, head, unmoved, pin, incidents)

        with mock.patch.object(qualification.HighWaterStore, "advance", interleave):
            held = led.read()
        self.assertEqual(held.head, old.entries[-1].position + 1)
        self.assertIsNone(held.incident.view)
        self.assertFalse(list(self.directory(led.name).glob("*.lapsed")))


class Losses(IncidentFiles, LossFixture):
    def test_lapse_seen_by_reader_or_admission_survives_loss_but_rollback_never_marks(self):
        for seen_by in ("reader", "admission", "rollback", None):
            with self.subTest(seen_by=seen_by):
                led = self.ledger()
                other, public = human_key(self.root, f"loss-{seen_by}")
                actor = human_key_id(public)
                led.admit(record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
                    "action": "REGISTER", "key": {"role": "HUMAN", "id": actor, "public_key": public}}),
                    obs=self.baseline)
                earlier = led.chain()
                opening_bytes = self.signed_file(earlier)
                opening = hashlib.sha256(opening_bytes).hexdigest()
                closing_bytes = self.signed_file(earlier, close=opening)
                admission = led.admission()
                compromise = record("KEY_LIFECYCLE", target=None, actor=actor, fields={
                    "action": "COMPROMISED", "from_position": 2,
                    "key": {"role": "HUMAN", "id": self.human(), "public_key": self.public}})
                # Another host delivers its files after the compromise was already admitted.
                admission.admit_lifecycle(compromise, sshsig(other, admission.lifecycle_message(compromise)),
                                          self.baseline)
                self.put(led.name, opening_bytes)
                closer = self.put(led.name, closing_bytes)
                mark = self.directory(led.name) / (closer + ".lapsed")
                if seen_by == "reader":
                    self.assertEqual(self.opened(led), {opening, closer})
                if seen_by == "admission":
                    admission.held_head()
                led.rewind()
                if seen_by == "rollback":
                    self.assertEqual(led.read().state, "ROLLBACK")
                kept = seen_by in ("reader", "admission")
                self.assertEqual(mark.exists(), kept)
                prepared = admission.prepare_recovery("LEDGER_LOSS", actor)
                admission.admit_lifecycle(prepared.record, sshsig(other, prepared.message), None,
                                          objects={} if prepared.scope is None else {"scope": prepared.scope})
                self.assertEqual(led.state(), "QUALIFIED")
                if kept:
                    self.assertEqual(self.opened(led), {opening, closer})
                else:
                    self.assertIsNone(self.view(led))
                    self.assertFalse(mark.exists())

    def test_fork_keeps_opening_visible_and_recovery_can_abandon_its_anchor(self):
        led = self.ledger("TEAM")
        _, _, chosen = self.forked(led, ["a0"], ["a1", "a2"])
        opening = self.write(led)
        self.assertEqual(led.read().state, "FORK")
        self.assertEqual(self.opened(led), {opening})
        with self.assertRaisesRegex(engine.AdmissionHalted, "FORK"):
            led.admission().held_head()
        self.recover(led, "FORK_RESOLUTION", chosen)
        self.assertEqual(led.read().state, "QUALIFIED")
        self.assertEqual(self.opened(led), {opening})
        self.write(led, close=opening)
        self.assertIsNone(self.view(led))

    def test_loss_of_closers_registration_and_further_anchor_keeps_a_lapse(self):
        led = self.ledger()
        other, public = human_key(self.root, "lost-closer")
        actor = human_key_id(public)
        led.ordinary()
        led.admit(record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={
            "action": "REGISTER", "key": {"role": "HUMAN", "id": actor, "public_key": public}}), obs=self.baseline)
        led.ordinary()
        opening = self.write(led, actor=actor, private=other)
        closer = self.write(led, close=opening, actor=actor, private=other)
        self.assertIsNone(self.view(led))
        led.rewind(2)
        self.assertEqual(led.read().state, "ROLLBACK")
        self.recover(led, "LEDGER_LOSS")
        self.assertEqual(led.read().head, 2)
        self.assertEqual(self.opened(led), {opening, closer})
        self.assertEqual((self.directory(led.name) / (closer + ".lapsed")).read_bytes(), b"")
        self.write(led, close=opening, replaces=[closer])
        self.assertIsNone(self.view(led), "a closing after loss may name a later, abandoned opening")

    def test_restoring_a_closers_anchor_does_not_revive_it_after_a_kept_lapse(self):
        led = self.ledger("TEAM")
        self.grow(led)
        opening = self.write(led)
        self.grow(led)
        anchor = self.grow(led)
        closer = self.write(led, close=opening)
        self.assertIsNone(self.view(led))
        old = led.rewind(2)
        self.recover(led, "LEDGER_LOSS")
        self.assertEqual(led.read().head, 2)
        self.assertEqual(self.opened(led), {opening, closer})
        led.move(old)
        self.assertEqual(led.read().state, "FORK")
        self.recover(led, "LEDGER_LOSS")
        self.assertEqual(led.read().head, 4)
        self.assertEqual(led.chain().entries[3].digest, anchor.digest)
        self.assertEqual(self.opened(led), {opening, closer})

    def test_abandoned_opening_at_ten_can_close_at_retirement_at_seven(self):
        led = self.ledger()
        for _ in range(10):
            self.grow(led)
        self.assertEqual(led.read().head, 10)
        opening = self.write(led)
        led.rewind(5)
        self.assertEqual(self.recover(led, "LEDGER_LOSS"), 6)
        with mock.patch.object(engine, "write_retirement", side_effect=OSError(errno.EIO, "statement unavailable")):
            with self.assertRaisesRegex(engine.AdmissionHalted, "q_a"):
                led.admit(led.retirement())
        retired = led.chain().entries[-1]
        self.assertEqual((retired.position, led.read().head), (7, 7))
        self.assertEqual(self.opened(led), {opening})
        self.write(led, close=opening, outcome="RETIRED", record=identity(retired))
        self.assertIsNone(self.view(led))

    def test_reader_retries_when_a_loss_and_its_closing_arrive_while_it_waits(self):
        led = self.ledger()
        self.grow(led)
        self.grow(led)
        opening = self.write(led)
        self.assertEqual(led.read().head, 2)
        advance = qualification.HighWaterStore.advance

        def interleave(store, seen, head, unmoved, pin=None, incidents=None):
            qualification.HighWaterStore.advance = advance
            led.rewind()
            self.recover(led, "LEDGER_LOSS")
            self.write(led, close=opening)
            return advance(store, seen, head, unmoved, pin, incidents)

        with mock.patch.object(qualification.HighWaterStore, "advance", interleave):
            held = led.read()
        self.assertEqual(held.head_digest, led.chain().entries[-1].digest)
        self.assertIsNone(held.incident.view)
        self.assertFalse(list(self.directory(led.name).glob("*.lapsed")))


class AdmissionPaths(IncidentFiles, Publishing):
    def chain(self):
        return self.admission.chain()

    def test_every_commit_kind_uses_the_allow_list(self):
        head = self.entries()[-1]
        self.put("demo", self.signed_file(self.chain()))
        before = snapshot(self.home, "demo")
        allowed = {"KEY_LIFECYCLE", "REDACTION_NOTICE", "LEDGER_LOSS", "FORK_RESOLUTION",
                   "WITNESS_SET_REDESIGNATION", "LINEAGE_RETIREMENT"}
        cases = [(kind, name, request) for kind in ENTRY_KINDS
                 for name in (sorted(LIFECYCLE_TIER) if kind == "LIFECYCLE" else [None])
                 for request in ((False, True) if kind == "ABSORPTION" else (False,))]
        cases.append(("UNKNOWN", None, False))
        for kind, name, request in cases:
            with self.subTest(kind=kind, lifecycle=name, request=request):
                body = entry("demo", head.position + 1, head.digest, self.admission.key, kind=kind,
                             lifecycle={"kind": name} if name else None)
                admitted = kind == "ABSORPTION" and not request or name in allowed
                expected = AppendRefused if admitted else IncidentOpen
                with mock.patch.object(engine, "append_entry", side_effect=AppendRefused("append reached")):
                    with self.assertRaises((AppendRefused, IncidentOpen)) as result:
                        self.admission.commit(body, head, for_request=request)
                    self.assertIs(type(result.exception), expected)
                self.assertEqual(snapshot(self.home, "demo"), before)

    def test_moved_head_halts_before_and_during_absorption_then_same_request_decides(self):
        writer = Admission(self.home, "demo", self.trees, product=self.product)
        moved = commit(self.product, "new observation")
        req = self.human_request()
        opened = self.signed_file(writer.chain())
        opening = self.put("demo", opened)
        before = snapshot(self.home, "demo")
        with self.assertRaises(IncidentOpen):
            writer.admit(req, moved)
        self.assertEqual(snapshot(self.home, "demo"), before)
        (self.directory("demo") / (opening + ".json")).unlink()
        reconcile = writer._reconcile
        def interrupt(*args, **kwargs):
            self.put("demo", opened)
            return reconcile(*args, **kwargs)

        with mock.patch.object(writer, "_reconcile", interrupt):
            with self.assertRaises(IncidentOpen):
                writer.admit(req, moved)
        self.assertEqual(snapshot(self.home, "demo"), before)
        self.put("demo", self.signed_file(writer.chain(), close=opening))
        decided = writer.admit(req, moved)
        self.assertEqual(decided.request_id, request_id(req))
        self.assertFalse(writer.admit(req, moved).appended)

    def test_acceptance_rejection_and_salvage_wait_even_when_opening_arrives_at_commit(self):
        writer = self.composed()
        previous = writer.admit(self.human_request()).admitted[0]
        accepted = self.human_request()
        rejected = self.request([finding(note="unbound fixture")])
        issued = self.issue()
        report = self.bind(finding(note="retain this report"), issued)
        malformed = self.bind(finding(note="invalid reference"), issued)
        malformed["id"] = NOWHERE
        challenge = self.bind(record("CHALLENGE", target={"record": previous}, fields={"blocking": True}), issued)
        salvaged = self.signed(issued, [report, malformed, challenge])
        for req, outcome, retained in ((accepted, "ACCEPT", None), (rejected, "REJECT", ()),
                                      (salvaged, "REJECT", (report["id"],))):
            with self.subTest(outcome=outcome, retained=retained):
                before = snapshot(self.home, "demo")
                append = writer.commit

                def interrupt(*args, **kwargs):
                    self.put("demo", self.signed_file(self.chain(), exposed=[request_id(req)]))
                    return append(*args, **kwargs)

                with mock.patch.object(writer, "commit", interrupt), self.assertRaises(IncidentOpen):
                    writer.admit(req)
                self.assertEqual(snapshot(self.home, "demo"), before)
                digest = next(item["digest"] for item in Session(
                    HomeAccess(self.home, "demo"), self.trees).status()["incident"]["files"])
                self.put("demo", self.signed_file(self.chain(), close=digest))
                decided = writer.admit(req)
                self.assertEqual((decided.decision, decided.request_id), (outcome, request_id(req)))
                if retained is not None:
                    self.assertEqual(decided.admitted, retained)
                self.assertFalse(writer.admit(req).appended)

    def test_retry_of_recorded_request_can_complete_pending_publication(self):
        writer = self.composed()
        req = self.human_request()
        position, base, final = self.effect(incarnation=writer.incarnation_id, request=request_id(req))
        self.assertEqual(self.ref(), base)
        self.put("demo", self.signed_file(self.chain()))
        before = snapshot(self.home, "demo")
        try:
            decided = writer.admit(req)
        except IncidentOpen as why:
            self.fail(f"the recorded request must be answered: {why}")
        self.assertEqual((decided.position, decided.appended, self.ref()), (position, False, final))
        self.assertEqual(snapshot(self.home, "demo"), before)

    def test_fencing_on_behalf_of_an_undecided_request_halts(self):
        publisher = self.publisher()
        writer = self.composed(publisher)
        self.effect()
        req = self.human_request()
        with self.assertRaises(engine.PublicationWaiting):
            writer.admit(req)
        self.now += WAIT + 1
        real = writer._fence

        def interrupt(*args, **kwargs):
            self.put("demo", self.signed_file(self.chain()))
            return real(*args, **kwargs)

        before = snapshot(self.home, "demo")
        with mock.patch.object(writer, "_fence", interrupt), self.assertRaises(IncidentOpen):
            writer.admit(req)
        self.assertEqual(snapshot(self.home, "demo"), before)

    def test_views_and_replay_differ_only_in_incident(self):
        access = HomeAccess(self.home, "demo")
        old = Session(access, self.trees)
        obligation = self.obligation()
        before = [old.status(), old.ask("changed", 0), old.read("guide.md"), old.open(obligation), old.inspect()]
        chain = self.chain()
        replay = History(chain, self.trees).checkpoint(chain.entries[-1].position)
        self.put("demo", self.signed_file(chain))
        after = Session(access, self.trees)
        shown = [after.status(), after.ask("changed", 0), after.read("guide.md"), after.open(obligation), after.inspect()]
        for clean, active in zip(before, shown, strict=True):
            self.assertIsNone(clean["incident"])
            self.assertEqual(active.pop("incident")["message"], "an incident is open")
            self.assertIsNone(clean.pop("incident"))
            self.assertEqual(active, clean)
        self.assertEqual(replay, History(self.chain(), self.trees).checkpoint(chain.entries[-1].position))

    def test_a_notice_alone_does_not_close_but_a_copied_closing_naming_it_does(self):
        objects = sorted({digest for item in self.entries() for digest in item.objects})
        self.assertGreaterEqual(len(objects), 2)
        opening = self.put("demo", self.signed_file(self.chain(), exposed=[objects[0]]))
        access = HomeAccess(self.home, "demo")
        rec = record("REDACTION_NOTICE", target=None, actor=self.human(), fields={"objects": [objects[1]]})
        signature = sshsig(self.private, self.admission.lifecycle_message(rec))
        position = self.admission.admit_lifecycle(rec, signature, self.baseline)
        self.assertIsNotNone(Session(access, self.trees).status()["incident"])
        notice = self.entries()[-1]
        self.assertEqual(notice.position, position)
        closer = self.put("demo", self.signed_file(self.chain(), close=opening, outcome="ROTATED",
                                                  record=identity(notice)))
        self.assertIsNone(Session(access, self.trees).status()["incident"])
        self.assertFalse((self.directory("demo") / (closer + ".lapsed")).exists())

    def cli_call(self, *args):
        with mock.patch.object(cli, "ssds_home", lambda: self.home.root):
            return CliRunner().invoke(cli.app, [*args, "--ledger", "demo", "--repository", str(self.product)])

    def test_admission_refusal_has_no_incident_view_or_second_look(self):
        self.put("demo", self.signed_file(self.chain()))
        with mock.patch.object(cli, "qualified", side_effect=StateRefused("the ledger kept moving")) as look:
            refused = self.cli_call("admission", "serve", "--observed-ref", "missing")
        self.assertEqual(refused.exit_code, 1, refused.output)
        report = json.loads(refused.stdout)
        self.assertEqual(set(report), {"refused"})
        self.assertIn("is not a branch", report["refused"])
        look.assert_not_called()

    def test_admitted_absorption_is_reported_when_the_incident_look_fails(self):
        self.put("demo", self.signed_file(self.chain()))
        position = len(self.entries())
        moved = commit(self.product, "move the observation")
        self.set_ref(moved)

        def failed_look(access):
            entry = access.chain().entries[-1]
            self.assertEqual((entry.position, entry.entry["entry_kind"], entry.entry["obs"]),
                             (position, "ABSORPTION", moved))
            raise StateRefused("the ledger kept moving")

        with mock.patch.object(cli, "qualified", side_effect=failed_look) as look:
            result = self.cli_call("admission", "serve", "--observed-ref", "integration")
        look.assert_called_once()
        self.assertEqual(result.exit_code, 0, result.output)
        report = json.loads(result.stdout)
        self.assertNotIn("refused", report)
        self.assertEqual((report["absorbed"], report["position"], report["obs"]), (True, position, moved))
        self.assertEqual(report["incident"], {"message": "whether an incident is open cannot be told now", "files": []})

    def test_cli_and_mcp_show_the_halt_outside_the_brief(self):
        obligation = self.obligation()
        commands = [("status",), ("dispatcher", "serve"), ("admission", "serve", "--observed-ref", "integration")]
        clean = [self.cli_call(*command) for command in commands]
        brief = self.cli_call("open", obligation, "--text")
        self.put("demo", self.signed_file(self.chain()))
        for old, command in zip(clean, commands, strict=True):
            with self.subTest(command=command):
                new = self.cli_call(*command)
                self.assertEqual((old.exit_code, new.exit_code), (0, 0), new.output)
                before, after = json.loads(old.stdout), json.loads(new.stdout)
                self.assertIsNone(before.pop("incident"))
                self.assertEqual(after.pop("incident")["message"], "an incident is open")
                self.assertEqual(before, after)
        shown = self.cli_call("open", obligation, "--text")
        self.assertEqual(shown.exit_code, brief.exit_code)
        self.assertEqual(shown.stdout, brief.stdout)
        self.assertEqual(shown.stderr.strip(), "an incident is open")
        reply = mcp.handle(lambda *_: Session(HomeAccess(self.home, "demo"), self.trees),
                           {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                            "params": {"name": "status", "arguments": {"ledger": "demo"}}})
        self.assertEqual(json.loads(reply["result"]["content"][0]["text"])["incident"]["message"],
                         "an incident is open")


class CollectionRefusal(unittest.TestCase):
    def test_dispatcher_collection_refusal_has_no_incident_view(self):
        class Fixture(test_gate_lift_l8l_admission.DispatcherCollection, IncidentFiles):
            pass

        fixture = Fixture()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        issued, workspace = fixture.issue_workspace(fixture.o, cli=True)
        request, result, *_ = fixture.principal(
            fixture.o, files=fixture.contracted(), slots=CLAIMS, decision=None, candidates=True, issued=issued,
        )
        self.assertIn(result["id"], fixture.put(request).admitted)
        for path, contents in fixture.contracted().items():
            (workspace / path).write_text(contents)
        (workspace / "leftover.md").write_text("unreported fixture work\n")
        chain = fixture.composed(set_ref=False).chain()
        opening = IncidentFiles.put(fixture, "demo", fixture.signed_file(chain))

        before = len(fixture.entries())
        refused = fixture.dispatcher_cli("--collect-result", result["id"], status=1)
        self.assertEqual(set(refused), {"refused"})
        self.assertIn("a security incident is open for demo", refused["refused"])
        self.assertEqual(len(fixture.entries()), before)

        IncidentFiles.put(fixture, "demo", fixture.signed_file(chain, close=opening))
        self.assertEqual(fixture.dispatcher_cli("--collect-result", result["id"])["collection"], "ACCEPT")
        self.assertEqual(len(fixture.entries()), before + 1)


class RulesetRefusal(IncidentFiles, AdoptionFixture):
    def test_lifecycle_scan_refuses_before_looking_at_the_incident(self):
        writer = self.admission
        rec = self.adoption(self.policy(), system="x" * 4097)
        chain = writer.chain()
        head = chain.entries[-1]
        signature = sshsig(self.private, lifecycle_message("demo", head.position + 1, head.digest, rec))
        self.put("demo", self.signed_file(chain))
        before = snapshot(self.home, "demo")
        with mock.patch.object(writer, "_resumed", side_effect=writer._resumed) as resumed, \
                self.assertRaisesRegex(EntryInvalid, r"SCHEMA_BOUND in fields\.system"):
            writer.admit_lifecycle(rec, signature, self.baseline)
        resumed.assert_called_once_with()  # the scan may read the chain, so a cut replacement is finished before it
        self.assertEqual(snapshot(self.home, "demo"), before)

    def test_opening_at_refused_adoption_commit_leaves_that_attempt_undecided(self):
        writer = self.admission
        data = b"schema = 1\nx = ["
        rec = self.adoption(data)
        signature = sshsig(self.private, writer.lifecycle_message(rec))
        before = snapshot(self.home, "demo")
        append = writer.commit
        openings = []

        def interrupt(*args, **kwargs):
            openings.append(self.put("demo", self.signed_file(writer.chain())))
            return append(*args, **kwargs)

        with mock.patch.object(writer, "commit", interrupt), self.assertRaises(IncidentOpen):
            writer.admit_lifecycle(rec, signature, self.baseline, objects={policy_digest(data): data})
        self.assertEqual(snapshot(self.home, "demo"), before)
        with self.assertRaises(IncidentOpen):
            writer.admit_lifecycle(rec, signature, self.baseline, objects={policy_digest(data): data})
        self.assertEqual(snapshot(self.home, "demo"), before)
        self.put("demo", self.signed_file(writer.chain(), close=openings[0]))
        with self.assertRaises(LifecycleRefused) as caught:
            writer.admit_lifecycle(rec, signature, self.baseline, objects={policy_digest(data): data})
        self.assertEqual((caught.exception.code, writer.chain().entries[-1].entry["admission"]["decision"]),
                         ("SCHEMA_POLICY", "REJECT"))
