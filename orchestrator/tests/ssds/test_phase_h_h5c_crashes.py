"""H5c crash cuts at the incident files and the lifecycle entries they allow."""

from __future__ import annotations

import errno
import hashlib
import json
import os
from pathlib import Path
from unittest import mock

from ssds.core.api.v1 import canonical_json
from ssds.ledger import qualification

from . import _cuts, test_phase_h_h4b1 as h4b1, test_phase_h_h4b2 as h4b2
from .test_phase_h_h1b import Fixture
from .test_phase_h_h4b2 import PlainNames
from .test_phase_h_h5a import IncidentFiles
from .test_phase_h_h5c import Commands


class Files(Commands, IncidentFiles, _cuts.Sweeps, PlainNames, Fixture):
    def file_write(self, action):
        led = self.ledger()
        led.read()
        directory = self.directory(led.name)
        if action == "open":
            prep = self.signed_incident(led, "open", "--exposed", "fixture credentials")
        elif action == "close":
            _, opening = self.opening(led, "incorrect fixture report")
            prep = self.signed_incident(led, "close", "--opening", opening, "--outcome", "ERROR",
                                        "--account", "nothing was exposed")
        else:
            _, opening = self.opening(led, "incorrect fixture report")
            digest = self.write(led, close=opening, outcome="RETIRED")
            target = directory / (digest + ".lapsed")
            return led, target, b"", lambda: self.incident(led, "show")
        body = json.loads((prep / "body.json").read_bytes())
        signature = (prep / "request-message.txt.sig").read_text()
        data = canonical_json({"body": body, "signature": signature})
        target = directory / (hashlib.sha256(data).hexdigest() + ".json")
        return led, target, data, lambda: self.incident(led, "--admit", str(prep))

    def raw_check(self, before, led, target, data, published):
        self.assertEqual(self.state_bytes(led), before)
        self.assertEqual(target.read_bytes() if target.exists() else None, data if published else None)
        self.assertEqual(target.stat().st_mode & 0o777 if published else None, 0o600 if published else None)
        if target.parent.exists():
            self.assertEqual(target.parent.stat().st_mode & 0o777, 0o700)

    def expected_view(self, led, action, published):
        report = self.cli_result(self.incident(led, "show"))
        if action == "open":
            self.assertEqual(report is not None, published)
        elif action == "close":
            self.assertEqual(report is None, published)
        else:
            self.assertEqual(report["message"], "an incident is open")
            self.assertIn("closing has lapsed", {f["reason"] for f in report["files"]})

    def crash_file(self, action):
        led, target, data, write = self.file_write(action)
        before = self.state_bytes(led)
        self.begun = self.copy()
        whole = self.told(self.started(lambda: self.cli_result(write())))
        self.assertEqual(whole.code, 0, whole.error)
        incident_path = str(target.parent.relative_to(self.root))
        points = [i for i, effect in enumerate(whole.done) if incident_path in effect.place]
        self.assertEqual([whole.done[i].kind for i in points],
                         ["os.mkdir"] * (1 if action == "mark" else 2) + ["open", "os.rename"])
        self.assertTrue(all(_cuts.reached(whole.done[i]) for i in points))
        self.raw_check(before, led, target, data, True)
        for cut in (*points, len(whole.done)):
            with self.subTest(action=action, cut=cut):
                self.restore()
                at = whole.done[cut] if cut < len(whole.done) else _cuts.END
                killed = self.told(self.started(lambda: self.cli_result(write()), cut))
                self.assertEqual((killed.code, killed.at, killed.done), (86, at, whole.done[:cut]), killed.error)
                published = cut > points[-1]
                self.raw_check(before, led, target, data, published)
                if action != "mark":
                    self.expected_view(led, action, published)
                self.cli_result(write())
                self.raw_check(before, led, target, data, True)
                self.expected_view(led, action, True)

    def test_kill_opening_at_each_file_boundary(self):
        self.crash_file("open")

    def test_kill_closing_at_each_file_boundary(self):
        self.crash_file("close")

    def test_kill_first_lapse_at_each_file_boundary(self):
        self.crash_file("mark")

    def sync_file(self, action):
        led, target, data, write = self.file_write(action)
        before = self.state_bytes(led)
        self.begun = self.copy()
        sync = os.fsync
        parent, directory = target.parent.parent, target.parent
        points = ("parent", "file", "directory") if action != "mark" else ("file", "directory")

        def name(descriptor):
            path = Path(os.readlink(f"/proc/self/fd/{descriptor}"))
            if path == parent:
                return "parent"
            if path == directory:
                return "directory"
            if path.parent == directory and path.name.startswith("." + target.name):
                return "file"
            return None

        for failed in points:
            with self.subTest(action=action, sync=failed):
                self.restore()
                visited = []

                def refuse(descriptor):
                    step = name(descriptor)
                    if step is not None:
                        visited.append(step)
                    if step == failed:
                        raise OSError(errno.EIO, "fixture sync failure")
                    return sync(descriptor)

                with mock.patch.object(qualification.os, "fsync", refuse):
                    report = self.cli_result(write(), 1)
                self.assertEqual(visited, list(points[: points.index(failed) + 1]))
                self.assertIn("fixture sync failure", report["refused"])
                published = failed == "directory" and action != "mark"
                self.raw_check(before, led, target, data, published)
                self.assertEqual(list(target.parent.glob(".*.tmp")), [])
                if action != "mark":
                    self.expected_view(led, action, published)
                self.cli_result(write())
                self.raw_check(before, led, target, data, True)
                self.expected_view(led, action, True)

    def test_each_opening_sync_failure(self):
        self.sync_file("open")

    def test_each_closing_sync_failure(self):
        self.sync_file("close")

    def test_each_first_lapse_sync_failure(self):
        self.sync_file("mark")


class OpenDuringCut(Commands):
    def of(self, cls):
        led = super().of(cls)
        self.opening(led, "fixture credential")
        return led


class KeyAndNotice(OpenDuringCut, h4b1.Entry):
    def lifecycle_cut(self, kind):
        led = self.of("LOCAL_TRUST")
        if kind == "KEY_LIFECYCLE":
            fields = led.register()["fields"]
        else:
            fields = {"objects": [self.retain_fixture_object(led)]}
            led.read()
            led.first, led.base = h4b1.entered(led.repository, led.ref), 1
        directory = self.signed_lifecycle(led, kind, fields)
        rec = json.loads((directory / "record.json").read_bytes())
        signature = (directory / "request-message.txt.sig").read_text()
        self.sent = {**self.approved(rec, signature), "obs": self.baseline}
        position = led.base + 1

        def send():
            return led.admission(product=self.product).admit_lifecycle(rec, signature, self.baseline)

        def after(done):
            moved = self.moved(done)
            stored = self.stored(done, "_distribute")
            mark = h4b1.through(done, "os.rename", "high-water.json")
            raw = self.standing(led, done, moved, ["a0"] if stored else [], mark)
            read = led.read()
            self.assertEqual(read.head, position if stored else led.base)
            self.assertIsNotNone(read.incident)
            if moved:
                led.admission().held_head()
            else:
                self.assertEqual(send(), position)
            final = self.standing(led, done, 1, ["a0"], 1)
            if moved:
                self.assertEqual(final, raw)
            self.assertEqual(led.read().head, position)
            self.assertEqual(self.cli_result(self.incident(led, "show"))["message"], "an incident is open")

        self.sweep(send, {**self.rows("LOCAL_TRUST"), "A1": 10},
                   lambda: self.standing(led, [], 1, ["a0"], 1), after)

    def test_key_change_completes_after_each_cut(self):
        self.lifecycle_cut("KEY_LIFECYCLE")

    def test_redaction_notice_completes_after_each_cut(self):
        self.lifecycle_cut("REDACTION_NOTICE")


class RetirementCuts(OpenDuringCut, h4b2.Stored, h4b1.Retiring):
    def sweep(self, run, rows, finished, after, **kwargs):
        # The two incident looks also take the high-water lock.
        super().sweep(run, {**rows, "A1": rows["A1"] + 4}, finished, after, **kwargs)

    def test_retirement_completes_after_each_cut(self):
        self.retired("TEAM")


class LossCuts(OpenDuringCut, h4b2.Replaced):
    def test_loss_completes_after_each_cut(self):
        self.scene(True, True)
        self.swept(self.recording(), True, {**self.DAMAGED, **self.RECORD}, {})
