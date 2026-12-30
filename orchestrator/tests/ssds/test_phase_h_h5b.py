"""Phase H §3.11 H5b through the commands and the real Admission gates, on fixture ledgers."""

from __future__ import annotations

import errno
import hashlib
import json
import shutil
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission import engine
from ssds.admission.genesis import AdmissionHome
from ssds.ledger import qualification
from ssds.ledger.append import retirement_statement, write_retirement
from ssds.ledger.read import ledger_ref

from ._fixtures import commit, git, human_key, sshsig
from .test_gate_lift_l7c import Publishing, WAIT
from .test_phase_h_h1b import Fixture
from .test_phase_h_h5a import IncidentFiles, identity, snapshot


def invoke(home, cmd, ledger, *args):
    with mock.patch.object(cli, "ssds_home", return_value=home.root):
        return CliRunner().invoke(cli.app, ["admission", cmd, "--ledger", ledger, *args])


def prepared(case, result):
    case.assertEqual(result.exit_code, 0, result.output or repr(result.exception))
    return Path(result.output.split("prepared in ")[1].splitlines()[0])


def sign(directory, key, namespace):
    message = directory / "request-message.txt"
    message.with_suffix(".txt.sig").write_text(sshsig(key, message.read_bytes(), namespace))


class Incidents(IncidentFiles, Fixture):
    def command(self, led, *args):
        return invoke(self.home, "incident", led.name, *args)

    def intake(self, led, data):
        directory = self.root / "intake"
        directory.mkdir(exist_ok=True)
        signed = json.loads(data)
        (directory / "body.json").write_text(json.dumps(signed["body"]))
        (directory / "request-message.txt.sig").write_text(signed["signature"])
        return self.command(led, "--admit", str(directory))

    def before(self, led):
        return (snapshot(self.home, led.name, *led.folders.values()),
                {p.name: p.read_bytes() for p in self.directory(led.name).glob("*") if p.is_file()})

    def refuses(self, led, data, note):
        before = self.before(led)
        result = self.intake(led, data)
        self.assertEqual(result.exit_code, 1, result.output or repr(result.exception))
        self.assertIn(note, json.loads(result.output)["refused"])
        self.assertEqual(self.before(led), before)
        return result

    def test_open_prepare_sign_repeat_show_and_failed_later_look(self):
        led = self.ledger()
        label = "fixture service credential"
        directory = prepared(self, self.command(led, "open", "--actor", self.human(), "--exposed", label))
        message = (directory / "request-message.txt").read_bytes()
        self.assertEqual(directory, self.home.root / "state" / led.name / "incident-preparations" /
                         hashlib.sha256(message).hexdigest())
        self.assertEqual(directory.stat().st_mode & 0o777, 0o700)
        self.assertEqual((directory / "body.json").stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads((directory / "body.json").read_bytes())["entry"], identity(led.chain().entries[0]))
        self.assertFalse(self.directory(led.name).exists())
        sign(directory, self.private, "ssds-incident")
        before = self.before(led)[0]
        with mock.patch.object(cli, "qualified", side_effect=qualification.HomeRefused("later look unavailable")):
            result = self.command(led, "--admit", str(directory))
        self.assertEqual(result.exit_code, 0, result.output)
        report = json.loads(result.output)
        self.assertIn("cannot be told", report["incident"]["message"])
        expected = report["digest"]
        saved = self.directory(led.name) / (expected + ".json")
        self.assertEqual(hashlib.sha256(saved.read_bytes()).hexdigest(), expected)
        again = self.command(led, "--admit", str(directory))
        self.assertEqual(again.exit_code, 0, again.output)
        self.assertEqual(json.loads(again.output)["digest"], expected)
        shown = self.command(led, "show")
        self.assertEqual(json.loads(shown.output)["files"], [{"digest": expected, "reason": "incident opening"}])
        self.assertNotIn(label, shown.output + result.output + again.output)
        self.assertEqual((self.before(led)[0], sorted(self.directory(led.name).iterdir())), (before, [saved]))

        mirror = AdmissionHome(self.root / "mirror-home")
        shutil.copytree(led.repository, mirror.ledger_repository(led.name))
        mirrored = invoke(mirror, "incident", led.name, "--admit", str(directory))
        self.assertEqual(mirrored.exit_code, 0, mirrored.output or repr(mirrored.exception))
        self.assertEqual(json.loads(mirrored.output)["digest"], expected)
        self.assertIn("incident opening", invoke(mirror, "incident", led.name, "show").output)

    def test_preparation_displays_the_signed_message_and_default_entry(self):
        led = self.ledger()
        led.ordinary()
        result = self.command(led, "open", "--actor", self.human(), "--exposed", "test credential")
        directory = prepared(self, result)
        message = (directory / "request-message.txt").read_text()
        self.assertIn(f"message to sign: {message}\n", result.output)
        self.assertEqual(json.loads(message.split("\n", 1)[1])["entry"], identity(led.chain().entries[-1]))

    def test_mirror_can_intake_an_opening_beyond_its_mark_when_witnesses_are_silent(self):
        led = self.ledger()
        led.ordinary()
        mirror = AdmissionHome(self.root / "mirror-home")
        replica = mirror.ledger_repository(led.name)
        shutil.copytree(led.repository, replica)
        self.assertEqual(cli.qualified(cli.HomeAccess(mirror, led.name))[-1].head, 1)
        led.ordinary()
        led.ordinary()
        options = ("open", "--actor", self.human(), "--exposed", "test credential")
        directory = prepared(self, self.command(led, *options))
        sign(directory, self.private, "ssds-incident")
        ref = ledger_ref(led.name)
        git(replica, "fetch", "--quiet", str(led.repository), f"{ref}:{ref}")
        self.assertEqual(cli.HomeAccess(mirror, led.name).chain().entries[-1].position, 3)

        led.silence("a0")
        access = cli.HomeAccess(mirror, led.name)
        self.assertFalse(cli.qualified(access)[-1].current)
        self.assertEqual(access.high_water().position, 1)
        refused = invoke(mirror, "incident", led.name, *options, "--at", "3")
        self.assertEqual(refused.exit_code, 1, refused.output)
        self.assertIn("choose an entry in the readable admitted prefix", refused.output)
        result = invoke(mirror, "incident", led.name, "--admit", str(directory))
        self.assertEqual(result.exit_code, 0, result.output or repr(result.exception))
        shown = invoke(mirror, "incident", led.name, "show")
        self.assertEqual(json.loads(shown.output)["files"], [
            {"digest": json.loads(result.output)["digest"], "reason": "incident opening"}])
        self.assertEqual(access.high_water().position, 1)

    def test_show_reports_the_actual_refusal_of_the_look(self):
        led = self.ledger()
        self.write(led)
        for error in (qualification.HomeRefused, engine.ChainRejected, OSError):
            with self.subTest(error=error), mock.patch.object(cli, "qualified", side_effect=error("look unavailable")):
                result = self.command(led, "show")
                self.assertEqual(result.exit_code, 1, result.output or repr(result.exception))
                self.assertEqual(json.loads(result.output), {"refused": "look unavailable"})

    def test_unqualified_open_with_explicit_position_and_no_close(self):
        led = self.ledger()
        led.silence("a0")
        command = ("open", "--actor", self.human(), "--exposed", "test credential")
        refused = self.command(led, *command)
        self.assertIn("give --at", refused.output)
        result = self.command(led, *command, "--at", "0")
        directory = prepared(self, result)
        self.assertIn("cannot prove the entry admitted", result.output)
        sign(directory, self.private, "ssds-incident")
        opened = self.command(led, "--admit", str(directory))
        self.assertEqual(opened.exit_code, 0, opened.output)
        self.refuses(led, self.signed_file(led.chain(), close=json.loads(opened.output)["digest"]), "last admitted")
        self.assertIn("an incident is open", self.command(led, "show").output)

        led.answer("a0")
        led.ordinary()
        led.rewind()
        self.assertEqual(led.state(), "ROLLBACK")
        self.assertIn("give --at", self.command(led, *command).output)
        prepared(self, self.command(led, *command, "--at", "0"))

        # The mark names a different entry of this very position. Position alone cannot prove this side admitted.
        led.append(key=led.other)
        self.assertEqual(led.chain().entries[-1].position, 1)
        self.assertIn("give --at", self.command(led, *command).output)
        result = self.command(led, *command, "--at", "1")
        prepared(self, result)
        self.assertIn("cannot prove the entry admitted", result.output)

    def test_held_anchor_with_provisional_tail_and_stale_anchor(self):
        led = self.ledger()
        opening = self.write(led)
        genesis = led.chain().entries[0]
        led.ordinary()
        held = led.chain().entries[-1]
        led.append(key=led.other)
        chain = led.chain()
        self.assertEqual(led.read().provisional, 2)
        for wrong in (genesis, chain.entries[-1]):
            with self.subTest(position=wrong.position):
                self.refuses(led, self.signed_file(chain, close=opening, anchor=wrong), "last admitted")
        right = self.intake(led, self.signed_file(chain, close=opening, anchor=held))
        self.assertEqual(right.exit_code, 0, right.output)
        self.assertIsNone(json.loads(right.output)["incident"])
        self.assertEqual(led.read().provisional, 2)

    def test_closing_files_account_signature_and_other_incident(self):
        led = self.ledger()
        chain = led.chain()
        opening, other = self.write(led), self.write(led, exposed=["another system"])
        lapsed = self.write(led, close=other, namespace="ssds")
        tests = (
            ({"close": opening, "replaces": [other]}, "each replacement"),
            ({"close": opening, "replaces": [lapsed]}, "each replacement"),
            ({"close": opening, "replaces": ["f" * 64]}, "each replacement"),
            ({"close": "f" * 64}, "opening is absent"),
            ({"close": opening, "account": [], "document": "sha256:" + "f" * 64}, "needs an account"),
            ({"close": opening, "namespace": "ssds"}, "verifying signature"),
            ({"close": opening, "actor": "unregistered-human"}, "key in force"),
        )
        for fields, note in tests:
            with self.subTest(note=note, fields=fields):
                self.refuses(led, self.signed_file(chain, **fields), note)
        signed_opening = json.loads((self.directory(led.name) / (opening + ".json")).read_bytes())["signature"]
        signed_close = json.loads(self.signed_file(chain, close=opening))
        signed_close["signature"] = signed_opening
        self.refuses(led, json.dumps(signed_close).encode(), "verifying signature")

    def test_damaged_opening_and_its_lapsed_closing_are_proposed(self):
        led = self.ledger()
        opening = self.write(led)
        lapsed = self.write(led, close=opening, namespace="ssds")
        led.read()  # retain the lapse
        path = self.directory(led.name) / (opening + ".json")
        intact = path.read_bytes()
        path.write_bytes(b"damaged")
        damaged = hashlib.sha256(b"damaged").hexdigest()
        # Keep the well-formed copy of the lapsed closing as a second file, with a cut at its usual name.
        lapsed_body = self.signed_file(led.chain(), close=opening, namespace="ssds")
        self.assertEqual(hashlib.sha256(lapsed_body).hexdigest(), lapsed)
        self.put(led.name, lapsed_body, "backup")
        (self.directory(led.name) / (lapsed + ".json")).write_bytes(b"cut closing")
        result = self.command(led, "close", "--actor", self.human(), "--opening", opening,
                              "--outcome", "ERROR", "--account", "nothing was exposed")
        directory = prepared(self, result)
        body = json.loads((directory / "body.json").read_bytes())
        self.assertEqual(body["opening"], opening)
        self.assertEqual(set(body["replaces"]), {lapsed, damaged, hashlib.sha256(b"cut closing").hexdigest()})
        self.assertIn(f"message to sign: {(directory / 'request-message.txt').read_text()}\n", result.output)
        sign(directory, self.private, "ssds-incident")
        accepted = self.command(led, "--admit", str(directory))
        self.assertEqual(accepted.exit_code, 0, accepted.output)
        self.assertIsNone(json.loads(accepted.output)["incident"])
        path.write_bytes(intact)
        self.assertIsNone(self.view(led))

    def test_body_scan_preparation_and_every_intake_text(self):
        led = self.ledger()
        chain = led.chain()
        opening = self.write(led)
        secret = "https://user:fixture-password@example.invalid/"
        texts = (("SECRET_DETECTED", secret), ("CONTROL_CHARACTER", "fixture\x07text"), ("SCHEMA_BOUND", "a" * 4097))
        for code, bad in texts:
            result = self.command(led, "open", "--actor", self.human(), "--exposed", bad)
            self.assertIn(code, result.output)
            self.assertNotIn(bad, result.output)
            for key, collection in (("exposed", True), ("actor", False), ("recorded_at", False), ("ledger_id", False),
                                    ("genesis_digest", False), ("entry", False), ("incident", False), ("opening", False),
                                    ("replaces", True), ("outcome", False), ("record", False), ("account", True),
                                    ("document", False)):
                with self.subTest(code=code, key=key):
                    value = [bad] if collection else {"position": 0, "digest": bad} if key in ("entry", "record") else bad
                    fields = {"close": opening} if key != "exposed" else {}
                    result = self.refuses(led, self.signed_file(chain, **fields, **{key: value}), code)
                    self.assertNotIn(bad, result.output)
        self.assertFalse((self.home.root / "state" / led.name / "incident-preparations").exists())

    def test_publication_failure_is_repeatable(self):
        led = self.ledger()
        data = self.signed_file(led.chain())
        path = self.directory(led.name) / (hashlib.sha256(data).hexdigest() + ".json")
        fsync = qualification.os.fsync

        def fails_at_parent(descriptor):
            if Path(f"/proc/self/fd/{descriptor}").resolve() == path.parent.parent:
                raise OSError(errno.EIO, "fixture sync failure")
            return fsync(descriptor)

        with mock.patch.object(qualification.os, "fsync", fails_at_parent):
            result = self.intake(led, data)
        self.assertEqual(result.exit_code, 1, result.output)
        self.assertFalse(path.exists())
        writes = qualification.publish_private

        def after_rename(target, value):
            writes(target, value)
            if target == path:
                raise OSError(errno.EIO, "fixture later sync failure")

        with mock.patch.object(qualification, "publish_private", after_rename):
            result = self.intake(led, data)
        self.assertEqual(result.exit_code, 1, result.output)
        self.assertEqual(path.read_bytes(), data)
        self.assertIn("incident opening", self.command(led, "show").output)
        accepted = self.intake(led, data)
        self.assertEqual(accepted.exit_code, 0, accepted.output)
        self.assertEqual(path.read_bytes(), data)

    def test_retirement_statement_is_not_the_record(self):
        led = self.ledger()
        opening = self.write(led)
        chain = led.chain()
        # A witness signed a statement but the named retirement entry was never appended.
        fake_last = mock.Mock(position=1, digest="sha256:" + "0" * 64,
                              lifecycle={"fields": {"successor": {"ledger_id": "other", "genesis_digest": chain.entries[0].digest}}})
        write_retirement(led.at("a0"), retirement_statement(led.key, led.name, fake_last))
        self.assertEqual(led.state(), "RETIRED")
        self.refuses(led, self.signed_file(chain, close=opening, outcome="RETIRED", record=identity(fake_last)),
                     "admitted record")


class Lifecycle(Fixture):
    def command(self, led, *args):
        return invoke(self.home, "lifecycle", led.name, "--repository", str(self.product), *args)

    def key_change(self, led):
        fields = self.root / "fields.json"
        fields.write_text(json.dumps(led.register()["fields"]))
        return self.command(led, "KEY_LIFECYCLE", "--actor", self.human(), "--observed-ref", "main",
                            "--fields", str(fields))

    def grow(self, message):
        (self.product / "guide.md").write_text(message)
        return commit(self.product, message)

    def test_moved_observation_reconciles_even_with_an_open_incident(self):
        led = self.ledger()
        self.open_incident(led)
        one = self.grow("first branch move")
        first = prepared(self, self.key_change(led))
        sign(first, self.private, "ssds")
        two = self.grow("second branch move")
        stale = self.command(led, "--admit", str(first))
        self.assertIn("moved after preparation", stale.output)
        self.assertEqual(led.chain().entries[-1].entry["obs"], one)
        second = prepared(self, self.key_change(led))
        sign(second, self.private, "ssds")
        accepted = self.command(led, "--admit", str(second))
        self.assertEqual(accepted.exit_code, 0, accepted.output)
        entries = [e.entry for e in led.chain().entries]
        self.assertEqual([(e["entry_kind"], e["obs"]) for e in entries[1:]],
                         [("ABSORPTION", one), ("ABSORPTION", two), ("LIFECYCLE", two)])

    def open_incident(self, led):
        result = invoke(self.home, "incident", led.name, "open", "--actor", self.human(), "--exposed", "key label")
        directory = prepared(self, result)
        sign(directory, self.private, "ssds-incident")
        accepted = invoke(self.home, "incident", led.name, "--admit", str(directory))
        self.assertEqual(accepted.exit_code, 0, accepted.output)

    def test_move_after_wait_for_writer_refuses_lifecycle_append(self):
        led = self.ledger()
        directory = prepared(self, self.key_change(led))
        sign(directory, self.private, "ssds")
        writer = qualification.Home.writer
        tip = led.ref

        @contextmanager
        def after_wait(home, ledger_id):
            with writer(home, ledger_id) as lock:
                self.grow("branch moved while waiting for the lock")
                yield lock

        with mock.patch.object(qualification.Home, "writer", after_wait):
            result = self.command(led, "--admit", str(directory))
        self.assertEqual(result.exit_code, 1, result.output or repr(result.exception))
        self.assertIn("ref moved before the append", result.output)
        self.assertEqual(led.ref, tip)

    def test_successor_qualified_disjoint_and_different(self):
        led = self.ledger()
        same_key = self.ledger()
        different = self.separately_keyed_successor()
        different.silence("a0")
        for name, reason in ((led.name, "another ledger"), (same_key.name, "already registered"),
                             (different.name, "must qualify")):
            result = self.command(led, "LINEAGE_RETIREMENT", "--actor", self.human(), "--successor", name)
            self.assertEqual(result.exit_code, 1, result.output or repr(result.exception))
            self.assertIn(reason, result.output)
        different.answer("a0")
        directory = prepared(self, self.command(led, "LINEAGE_RETIREMENT", "--actor", self.human(),
                                               "--successor", different.name))
        sign(directory, self.private, "ssds")
        different.silence("a0")
        before = self.before_retirement(led)
        result = self.command(led, "--admit", str(directory))
        self.assertIn("must qualify", result.output)
        self.assertEqual(self.before_retirement(led), before)

        different.answer("a0")
        quorum = engine.Admission._published_at_quorum

        def late_look(admission, chain, body):
            if look.call_count == 3:
                raise OSError(errno.EIO, "late look")
            return quorum(admission, chain, body)

        with mock.patch.object(engine.Admission, "_published_at_quorum", autospec=True, side_effect=late_look) as look:
            report = self.command(led, "--admit", str(directory))
        self.assertEqual(report.exit_code, 0, report.output or repr(report.exception))
        report = json.loads(report.output)
        self.assertEqual(report["position"], 1)
        self.assertIsNone(report["retirement_at_quorum"])
        self.assertEqual(led.chain().entries[-1].lifecycle["kind"], "LINEAGE_RETIREMENT")
        self.assertEqual(led.statements(), ["a0"])
        self.assertEqual(led.state(), "RETIRED")

    def test_retirement_without_a_statement_at_quorum_is_admitted(self):
        led = self.ledger()
        directory = self.signed_retirement(led)
        with mock.patch.object(engine, "write_retirement", side_effect=OSError(errno.EIO, "statement write failed")):
            result = self.command(led, "--admit", str(directory))
        self.assertEqual(result.exit_code, 0, result.output or repr(result.exception))
        report = json.loads(result.output)
        self.assertEqual(report["position"], 1)
        self.assertIs(report["retirement_at_quorum"], False)
        self.assertEqual(led.holders(1), ["a0"])
        self.assertEqual(led.statements(), [])

    def test_appended_retirement_without_a_held_checkpoint_is_refused(self):
        led = self.ledger()
        directory = self.signed_retirement(led)
        with mock.patch.object(engine, "write_checkpoint", side_effect=OSError(errno.EIO, "checkpoint write failed")):
            result = self.command(led, "--admit", str(directory))
        self.assertEqual(result.exit_code, 1, result.output or repr(result.exception))
        self.assertIn("appended but not yet held by a witness quorum", json.loads(result.output)["refused"])
        self.assertEqual(led.chain().entries[-1].lifecycle["kind"], "LINEAGE_RETIREMENT")
        self.assertEqual(led.holders(1), [])
        self.assertEqual(led.statements(), [])

    def separately_keyed_successor(self):
        private, public = human_key(self.root, "successor")
        with mock.patch.multiple(self, private=private, public=public):
            return self.ledger()

    def signed_retirement(self, led):
        successor = self.separately_keyed_successor()
        directory = prepared(self, self.command(led, "LINEAGE_RETIREMENT", "--actor", self.human(),
                                               "--successor", successor.name))
        sign(directory, self.private, "ssds")
        return directory

    def before_retirement(self, led):
        return snapshot(self.home, led.name, *led.folders.values())


class Publication(IncidentFiles, Publishing):
    def test_pending_effect_wait_then_fence_without_serving_request(self):
        writer = self.composed()
        _, base, _ = self.effect()
        self.put("demo", self.signed_file(self.admission.chain()))
        before = snapshot(self.home, "demo")
        with self.assertRaises(engine.PublicationWaiting):
            writer.reconcile()
        self.assertEqual(snapshot(self.home, "demo"), before)
        self.now += WAIT + 1
        reconciled = writer.reconcile()
        entries = self.entries()
        self.assertEqual(reconciled, self.ref())
        self.assertEqual(entries[-1].entry["obs"], base)
        self.assertEqual(entries[-1].entry["entry_kind"], "ABSORPTION")
        self.assertIsNotNone(entries[-1].entry["absorption"]["fence"])
        self.assertEqual(reconciled, writer.reconcile())
        self.assertEqual(len(self.entries()), len(entries))

    def test_notice_intake_requires_the_objects_exposed(self):
        objects = sorted({digest for entry in self.entries() for digest in entry.objects})
        self.assertGreaterEqual(len(objects), 2)
        opening = self.put("demo", self.signed_file(self.admission.chain(), exposed=[objects[0]]))
        fields = self.root / "fields.json"
        fields.write_text(json.dumps({"objects": [objects[1]]}))
        args = ("--repository", str(self.product))
        ready = invoke(self.home, "lifecycle", "demo", "REDACTION_NOTICE", *args, "--actor", self.human(),
                       "--observed-ref", "integration", "--fields", str(fields))
        directory = prepared(self, ready)
        sign(directory, self.private, "ssds")
        notice = invoke(self.home, "lifecycle", "demo", *args, "--admit", str(directory))
        self.assertEqual(notice.exit_code, 0, notice.output or repr(notice.exception))
        chain = self.admission.chain()
        before = snapshot(self.home, "demo")
        for named in (identity(chain.entries[-1]), None):
            body = json.loads(self.signed_file(chain, close=opening, outcome="ROTATED", record=named))
            with self.assertRaisesRegex(engine.EntryInvalid, "every exposed digest"):
                self.admission.admit_incident(body["body"], body["signature"])
        self.assertEqual(snapshot(self.home, "demo"), before)
        self.assertEqual(len(list(self.directory("demo").glob("*.json"))), 1)
