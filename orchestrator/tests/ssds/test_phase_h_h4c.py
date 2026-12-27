"""Phase H §3.8, SD-407. Publication and Dispatcher cuts on disposable fixtures.

Raw state is read before recovery, then the owning operation is retried with fresh objects.
The counts describe write attempts at H4R6 boundaries, including the cut at the end.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from argparse import Namespace
from dataclasses import replace
from pathlib import Path
from unittest import mock

from ssds.admission.engine import Admission, AdmissionHalted
from ssds.admission.genesis import AdmissionHome, host_key
from ssds.admission.publish import Publisher
from ssds.admission.request import PublicationWaiting, request_id
from ssds.content import ancestry, read_tree
from ssds.content.git import commit_parents
from ssds.core.api.v1 import canonical_json
from ssds.derivation import icommit_spec, transformation_of
from ssds.derivation.history import History
from ssds.derivation.publication import Publication
from ssds.dispatcher.collection import Collector
from ssds.dispatcher.effects import IntegrationCommitWriter
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.leases import Leases
from ssds.dispatcher import runner
from ssds.dispatcher.runner import RunnerProvider, Sandbox, Workspaces
from ssds.dispatcher.schedule import issuable
from ssds.interface import envelope
from ssds.ledger.append import append_entry, write_checkpoint
from ssds.ledger.qualification import FileWitness, Home, checkpoint_message
from ssds.ledger.read import ledger_ref, read_chain, transformation_id, with_id

from scripts import retire_shadow

from ._cuts import DURABLE, Effect
from ._fixtures import approve, entry, git, init_repo, sshsig
from . import test_gate_lift_l5d as checks
from . import test_gate_lift_l3c as plan_fixture
from . import test_gate_lift_l9e as dispatcher_pass
from . import test_gate_lift_l9e_suspension as suspension
from . import test_phase_f_step9f_ii_iii as realizations
from .test_phase_f_step9f_ii_ii import FakeProcess
from .test_phase_h_h1a import Child
from .test_gate_lift_l7e import WAIT, Lifted
from .test_gate_lift_l8l_admission import CLAIMS
from .test_phase_h_h1b import Fixture as LedgerFixture
from .test_phase_h_h4b1 import Covers, entered, temporaries, through
from . import test_phase_h_h4a2 as h4a2


def journal_lines(path: Path) -> list[dict]:
    """Read the complete bytes directly, without Journal's reader or torn-tail handling."""

    if not path.exists():
        return []
    data = path.read_bytes()
    if path.stat().st_mode & 0o777 != 0o600 or (data and not data.endswith(b"\n")):
        raise AssertionError(f"non-private or incomplete journal at {path}")
    return [json.loads(line) for line in data.splitlines()]


def wrote(done: list[Effect], method: str, kind: str = "open") -> int:
    return through(done, kind, site=method)


class H4c(Covers):
    def check_temporaries(self, done):
        expected = temporaries(done)
        paths = list(self.home.root.rglob("*.tmp"))
        self.assertEqual(sorted(re.sub(r"[0-9a-f]{16,}", "*", path.name) for path in paths), expected)
        self.assertTrue(all(path.is_file() and path.stat().st_mode & 0o777 == 0o600 for path in paths))
        return paths

    @classmethod
    def tearDownClass(cls) -> None:
        super().tearDownClass()
        name = f"test_phase_h_h4c.{cls.__name__}"
        missing = {row.site for row in DURABLE if name in row.where.split(", ")} - cls.lines
        if missing and cls.ran == set(unittest.defaultTestLoader.getTestCaseNames(cls)):
            raise AssertionError(f"{name} does not reach {sorted(missing)}")


class JournalCuts(H4c, unittest.TestCase):
    """D1, D3 and D11 over the real files. Leases and close_reading are composed here by tests."""

    def setUp(self) -> None:
        super().setUp()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.home = Home(self.root / "private")
        self.journal().path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)

    def journal(self) -> Journal:
        return Journal(self.home, "demo")

    def test_line(self) -> None:
        # D1's absent file and acknowledged line, with the journal's existing torn-tail cases left to H9.
        finished = {"kind": "FINISHED", "task_id": "task"}

        def write():
            self.journal().finished("task")

        def check(expected):
            self.assertEqual(journal_lines(self.journal().path), expected)
            self.assertEqual(self.journal().entries(), expected)

        def after(done):
            stored = bool(wrote(done, "Journal.finished"))
            check([finished] if stored else [])
            if not stored:
                write()
            check([finished])

        self.sweep(write, {"D3 D4 D10": 4}, lambda: check([finished]), after)

    def test_close_reading(self) -> None:
        journal = self.journal()
        journal.intent("task", "reading", 4, "digest", ("science",))
        journal.handed("task")
        prefix = journal_lines(journal.path)
        closed = {"kind": "READING_CLOSED", "task_id": "task", "obligation_id": "reading", "failure": "failure"}
        finished = {"kind": "FINISHED", "task_id": "task"}

        def close():
            self.journal().close_reading("task", "reading", "failure")

        def check(tail):
            self.assertEqual(journal_lines(journal.path), prefix + tail)
            self.assertEqual(self.journal().closed_readings(), {"reading"} if closed in tail else set())
            self.assertEqual([line["surfaces"] for line in self.journal().open_tasks()],
                             [] if finished in tail else [["science"]])

        def after(done):
            tail = [closed] * wrote(done, "Journal.close_reading") + [finished] * wrote(done, "Journal.finished")
            check(tail)
            if finished not in tail:
                close()
                check([*tail, closed, finished])

        self.sweep(close, {"D3": 4, "D3 D4 D10": 4}, lambda: check([closed, finished]), after, how="raise")

    def test_read_line(self):
        journal = self.journal()
        read = {"unit": "fixture", "rev": "revision"}
        expected = {"kind": "READ", "task_id": "task", "read": read}

        def write():
            self.journal().record_read("task", read)

        def after(done):
            acknowledged = bool(wrote(done, "Journal.record_read"))
            self.assertEqual(journal_lines(journal.path), [expected] if acknowledged else [])
            if not acknowledged:
                write()
            self.assertEqual(journal_lines(journal.path), [expected])
            self.assertEqual(self.journal().reads("task"), [read])

        self.sweep(write, {"D4": 4}, lambda: self.assertEqual(journal_lines(journal.path), [expected]),
                   after, how="raise")

    def test_lease_acquire_and_release(self) -> None:
        def leases():
            return Leases(self.home, "demo")

        path = leases().home.path(leases().parts)
        acquired = {"kind": "ACQUIRED", "worktree": "tree", "task_id": "task", "expires": 15}
        released = {"kind": "RELEASED", "worktree": "tree", "task_id": "task"}

        def run():
            self.assertTrue(leases().acquire("tree", "task", 10, 5))
            leases().release("tree", "task")

        def check(tail):
            self.assertEqual(journal_lines(path), tail)
            self.assertEqual(leases().holder("tree", 14), "task" if tail == [acquired] else None)
            self.assertIsNone(leases().holder("tree", 15))
            self.assertEqual(journal_lines(path), tail, "expiry is a clock reading")

        def after(done):
            tail = [acquired] * wrote(done, "Leases.acquire") + [released] * wrote(done, "Leases.release")
            check(tail)
            if acquired not in tail:
                run()
            elif released not in tail:
                leases().release("tree", "task")
            check([acquired, released])

        self.sweep(run, {"D11": 8}, lambda: check([acquired, released]), after, how="raise")


class CollectionFixture(H4c, h4a2.Handed):
    """Fixture-only composition of the issue scheduler and scratch Publisher."""

    test_two_attempts_cut_and_the_third_handed_out = None
    test_a_workspace_bound_to_an_abandoned_attempt_is_not_bound_again = None

    def _fixture(self):
        # Handoff and collection can write the product's isolated refs and objects.
        return list(self.root.iterdir())

    def new_journal(self):
        return Journal(self.home, "demo")


class Issue(CollectionFixture):
    """D2. The test composes schedule.issue and Journal.recover with a fixture issuer."""

    def test_issue(self) -> None:
        path = self.journal.path
        task = self.task.task_id

        def issue_again():
            self.journal = self.new_journal()
            return self.attempt("HARNESS")

        def check(prefix, made):
            rows = journal_lines(path)
            self.assertEqual([entry["kind"] for entry in rows], prefix)
            self.assertTrue(all(entry["task_id"] == task for entry in rows))
            reader = self.new_journal()
            self.assertEqual(reader.entries(), rows)
            self.assertEqual([entry["task_id"] for entry in reader.open_tasks()], [task] if made else [])
            self.assertEqual(reader.envelope(task),
                             [entry["envelope_object"] for entry in rows if entry["kind"] == "ISSUED"][-1]
                             if made else None)

        def after(done):
            order = [name for name, method in (("INTENT", "intent"), ("ISSUED", "issued"), ("HANDED", "handed"))
                     if wrote(done, f"Journal.{method}")]
            made = "HANDED" in order
            check(order, made)
            self.assertEqual(issuable((self.task,), self.new_journal().open_tasks())[0],
                             () if made else (self.task,))
            recovered = self.new_journal()
            if made:
                self.assertEqual(recovered.recover(), [])
                return
            self.assertEqual(recovered.recover(), [task] if order else [])
            if order:
                order.append("ABANDONED")
            check(order, False)
            self.assertEqual(self.new_journal().recover(), [])
            issued = issue_again()
            check([*order, "INTENT", "ISSUED", "HANDED"], True)
            self.assertEqual(self.new_journal().envelope(task), issued.envelope)

        self.sweep(issue_again, {"D2": 12}, lambda: check(["INTENT", "ISSUED", "HANDED"], True), after, how="raise")

    def test_abandonment_write(self) -> None:
        with mock.patch.object(Journal, "handed", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            self.attempt("HARNESS")
        prefix = journal_lines(self.journal.path)
        abandoned = {"kind": "ABANDONED", "task_id": self.task.task_id}

        def recover():
            self.new_journal().recover()

        def check(tail):
            self.assertEqual(journal_lines(self.journal.path), prefix + tail)
            self.assertEqual(self.new_journal().open_tasks(), [])

        def after(done):
            tail = [abandoned] * wrote(done, "Journal.recover")
            check(tail)
            self.assertEqual(self.new_journal().recover(), [] if tail else [self.task.task_id])
            check([abandoned])
            self.assertEqual(self.new_journal().recover(), [])

        self.sweep(recover, {"D2": 4}, lambda: check([abandoned]), after, how="raise")


class RetirementWorkspace(LedgerFixture):
    """B7, fixture retirement script and actual lifecycle admission."""

    def test_old_message_signature_does_not_approve_new_record(self) -> None:
        current = self.ledger(name="demo")
        self.ledger(name="old-successor")
        self.ledger(name="new-successor")
        args = Namespace(repository=self.product, ledger_id=current.name, public_key=self.private.with_suffix(".pub"),
                         successor="old-successor")
        record = self.home.workspace_file(current.name, "retirement.json")
        message = self.home.workspace_file(current.name, "retirement-message.txt")
        with (open(os.devnull, "w") as sink,
              mock.patch.object(retire_shadow, "ssds_home", return_value=self.home.root),
              contextlib.redirect_stdout(sink)):
            self.assertEqual(retire_shadow.prepare(args), 0)
            old_message = message.read_bytes()
            self.assertEqual(json.loads(record.read_bytes())["fields"]["successor"]["ledger_id"], "old-successor")
            signature = self.root / "retirement.sig"
            signature.write_text(sshsig(self.private, old_message))
            old_tip = current.ref
            args.successor = "new-successor"
            args.signature = signature
            write = AdmissionHome.write_workspace

            def interrupted(home, ledger_id, name, data):
                if name == "retirement-message.txt":
                    raise InterruptedError("between the record and its message")
                return write(home, ledger_id, name, data)

            with mock.patch.object(AdmissionHome, "write_workspace", interrupted),                     self.assertRaisesRegex(InterruptedError, "between the record"):
                retire_shadow.prepare(args)
            self.assertEqual(json.loads(record.read_bytes())["fields"]["successor"]["ledger_id"], "new-successor")
            self.assertEqual(message.read_bytes(), old_message)
            self.assertEqual([path.stat().st_mode & 0o777 for path in (record, message)], [0o600, 0o600])
            self.assertEqual(retire_shadow.admit(args), 1)
            self.assertEqual(current.ref, old_tip)
            self.assertEqual(current.statements(), [])
            self.assertEqual(retire_shadow.prepare(args), 0)
            self.assertNotEqual(message.read_bytes(), old_message)
            signature.write_text(sshsig(self.private, message.read_bytes()))
            self.assertEqual(retire_shadow.admit(args), 0)
            self.assertEqual(current.state(), "RETIRED")
            self.assertEqual(git(current.repository, "rev-parse", current.ref + "^1"), old_tip)


def raw_refs(repo: Path, prefix: str) -> dict[str, str]:
    return dict(line.split() for line in git(repo, "for-each-ref", "--format=%(refname) %(objectname)",
                                             prefix).splitlines())


def object_exists(repo: Path, oid: str) -> bool:
    return subprocess.run(["git", "-C", str(repo), "cat-file", "-e", oid], check=False,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


class PublicationFixture(H4c, Lifted):
    """Scratch composition of Admission with the fixture-only Publisher."""

    def _fixture(self):
        return list(self.root.iterdir())

    def publisher(self):
        return Publisher(self.product, "refs/heads/integration", governed_product=self.governed, clock=lambda: self.now)

    def replay(self, expected, admitted=None):
        """H4R8, reopen from retained objects with the product repository unavailable."""

        disconnected = self.root / "disconnected"
        self.product.rename(disconnected)
        try:
            chain = read_chain(self.ledger, "demo")
            if admitted is not None:
                # The raw checkpoint count determines which prefix the oracle may classify.
                chain = replace(chain, entries=chain.entries[:admitted])
            history = History(chain, lambda oid: read_tree(self.ledger, oid), ancestry=ancestry(self.ledger),
                              parents=commit_parents(self.ledger))
            publication = Publication(history)
            self.assertEqual(publication.classes, {**self.early_classes, **expected})
        finally:
            disconnected.rename(self.product)

    def publication_setup(self):
        self.review()
        self.move_head()
        self.set_ref()
        self.base = self.ref()
        self.previous = self.last().commit
        self.position = self.last().position + 1
        self.early_classes = {3: "PUBLISHED", 4: "PUBLISHED", 5: "PUBLISHED"}
        self.replay({}, self.position)
        self.when = self.now
        # The fixture's candidate edits records.md and its later base independently edits notes.md.
        self.assertNotEqual(self.cand, self.base)
        self.requested = self.integrating_request()
        self.initial_product_objects = loose_objects(self.product)
        self.assertTrue(self.due().due)

    def raw_checkpoint_count(self, entry, position):
        files = sorted(self.home.witness_root.joinpath("demo").glob(f"{position:012d}-*.json"))
        if files:
            self.assertEqual(len(files), 1)
            self.assertEqual(files[0].stat().st_mode & 0o777, 0o600)
            key = host_key(self.home, "demo")
            body = {"ledger_id": "demo", "position": position, "entry_commit": entry.commit,
                    "entry_digest": entry.digest, "host_key_id": key.key_id}
            self.assertEqual(files[0].name, f"{position:012d}-{entry.digest[7:]}.json")
            self.assertEqual(files[0].read_bytes(),
                             canonical_json({**body, "signature": key.sign(checkpoint_message(body)).hex()}))
        return len(files)

    @property
    def ledger_tip(self):
        return (self.ledger / ledger_ref("demo")).read_text().strip()

    def integration_raw(self, published, appended, held, isolated, retained):
        refs = raw_refs(self.product, "refs/ssds/integration")
        self.assertEqual(len(refs), isolated)
        self.assertEqual(self.ledger_tip != self.previous, appended)
        target = next(iter(refs.values()), None)
        if target:
            self.assertEqual(git(self.product, "rev-parse", target + "^1"), self.base)
            self.assertEqual(git(self.product, "show", target + ":records.md"),
                             git(self.product, "show", self.cand + ":records.md"))
            self.assertEqual(git(self.product, "show", target + ":notes.md"),
                             git(self.product, "show", self.base + ":notes.md"))
            self.assertEqual(object_exists(self.ledger, target), retained)
        if appended:
            e = entered(self.ledger, self.ledger_tip)
            body = json.loads(e.data)
            section = body["admission"]
            self.assertEqual((body["position"], body["obs"], section["base_commit"], section["admitted_commit"],
                              section["request_id"], section["decision"]),
                             (self.position, self.base, self.base, target, request_id(self.requested), "ACCEPT"))
            self.assertEqual(git(self.ledger, "rev-parse", e.commit + "^1"), self.previous)
            self.assertEqual(git(self.ledger, "rev-parse", e.commit + "^2"), target)
            self.assertEqual(self.raw_checkpoint_count(e, self.position), held)
        else:
            self.assertEqual(list(self.home.witness_root.joinpath("demo").glob(f"{self.position:012d}-*.json")), [])
        self.assertEqual(self.ref(), target if published else self.base)
        self.replay({self.position: "PENDING"} if held else {}, self.position + held)
        return target


class Integration(PublicationFixture):
    """C1 to C4, full K sweep across the real integrating request and the A6 publication barrier."""

    def test_integration(self):
        self.publication_setup()

        def integrate():
            admission = self.incarnation()
            decision = admission.admit(self.requested)
            self.assertEqual((decision.decision, decision.position, decision.appended), ("ACCEPT", self.position, True))

        def after(done):
            appended = bool(wrote(done, "move_ref", "git update-ref"))
            held = wrote(done, "Admission._distribute", "os.link")
            published = bool(wrote(done, "Publisher.compare_and_swap", "git update-ref"))
            if not held:
                self.assertFalse(published, "§22.4 forbids publication before A6's quorum")
                self.assertEqual(self.ref(), self.base)
            isolated = wrote(done, "Publisher.materialize", "git update-ref")
            retained = bool(wrote(done, "import_commits", "git fetch"))
            self.assertEqual(len(loose_objects(self.product) - self.initial_product_objects),
                             wrote(done, "Publisher.materialize", "git hash-object"))
            target = self.integration_raw(published, appended, held, isolated, retained)
            leftovers = self.check_temporaries(done)
            if leftovers:
                for leftover in leftovers:
                    leftover.unlink()
                self.integration_raw(published, appended, held, isolated, retained)
            fresh = self.incarnation()
            self.assertEqual(fresh.publisher.attempted, set())
            if not appended:
                integrate()
                self.integration_raw(True, True, 1, 1, True)
                return
            fresh.held_head()
            request = self.human_request()
            if published:
                fresh.admit(request)
                self.assertEqual(self.ref(), target)
                self.replay({self.position: "PUBLISHED", self.position + 1: "PENDING"})
            else:
                with self.assertRaises(PublicationWaiting):
                    fresh.admit(request)
                self.assertEqual(self.ref(), self.base)
                self.now += WAIT
                try:
                    fresh.admit(request)
                    fence = self.ref()
                    self.assertNotIn(fence, (self.base, target))
                    self.assertEqual(git(self.product, "rev-parse", fence + "^{tree}"),
                                     git(self.product, "rev-parse", self.base + "^{tree}"))
                    self.replay({self.position: "OVERTAKEN", self.position + 1: "PUBLISHED", self.position + 2: "PENDING"})
                finally:
                    self.now = self.when
            stayed = fresh.admit(self.requested)
            self.assertEqual((stayed.position, stayed.appended), (self.position, False))

        self.sweep(integrate, {"A1": 6, "A2": 1, "A3": 4, "A4": 1, "A6": 3, "B2": 3, "B7": 1,
                               "C1": 3, "C3 C5": 1}, lambda: self.integration_raw(True, True, 1, 1, True), after)


class Fence(PublicationFixture):
    """C1, C2 and C5, with a dead integrating incarnation and the scratch-only Publisher."""

    def test_fence(self):
        self.publication_setup()
        # Seed the already-admitted effect without its swap. The fence itself uses real Admission throughout.
        with mock.patch.object(Admission, "_published"):
            self.assertEqual(self.incarnation().admit(self.requested).decision, "ACCEPT")
        self.integrating_tip = self.ledger_tip
        self.first_target = next(iter(raw_refs(self.product, "refs/ssds/integration").values()))
        before_fence = loose_objects(self.product)
        request = self.human_request()

        def ready():
            admission = self.incarnation()
            self.now = 0
            with self.assertRaises(PublicationWaiting):
                admission.admit(request)
            self.now = WAIT
            return admission

        def run():
            ready().admit(request)

        def raw(done):
            refs = raw_refs(self.product, "refs/ssds/fence")
            self.assertEqual(len(loose_objects(self.product) - before_fence),
                             wrote(done, "Publisher.materialize", "git hash-object"))
            self.assertEqual(len(refs), wrote(done, "Publisher.materialize", "git update-ref"))
            fence = next(iter(refs.values()), None)
            if fence:
                self.assertEqual(git(self.product, "rev-parse", fence + "^1"), self.base)
                self.assertEqual(git(self.product, "rev-parse", fence + "^{tree}"),
                                 git(self.product, "rev-parse", self.base + "^{tree}"))
                self.assertEqual(object_exists(self.ledger, fence), bool(wrote(done, "import_commits", "git fetch")))
            swaps = wrote(done, "Publisher.compare_and_swap", "git update-ref")
            moves = wrote(done, "move_ref", "git update-ref")
            held = wrote(done, "Admission._distribute", "os.link")
            self.assertLessEqual(swaps, held, "a fence is also admitted before publication")
            self.assertEqual(self.ref(), fence if swaps else self.base)
            if moves:
                commit = git(self.ledger, "rev-parse", self.ledger_tip + "~" + str(moves - 1))
                first = entered(self.ledger, commit)
                body = json.loads(first.data)
                self.assertEqual(git(self.ledger, "rev-parse", first.commit + "^1"), self.integrating_tip)
                self.assertEqual((body["entry_kind"], body["obs"], body["absorption"]["fence"]),
                                 ("ABSORPTION", self.base, {"base": self.base, "fence_commit": fence}))
                self.assertEqual(self.raw_checkpoint_count(first, self.position + 1), bool(held))
            else:
                self.assertEqual(self.ledger_tip, self.integrating_tip)
            expected = {self.position: "OVERTAKEN" if held else "PENDING"}
            if held:
                expected[self.position + 1] = "PUBLISHED" if held == 2 else "PENDING"
            if held == 2:
                expected[self.position + 2] = "PENDING"
            self.replay(expected, self.position + 1 + held)
            return fence, bool(swaps), bool(moves)

        def complete(done):
            first, swapped, appended = raw(done)
            if self.ref() == self.base:
                ready().admit(request)
            else:
                self.incarnation().admit(request)
            second_fence = appended and not swapped
            expected = {self.position: "OVERTAKEN", self.position + 1: "OVERTAKEN" if second_fence else "PUBLISHED",
                        self.position + 2: "PUBLISHED" if second_fence else "PENDING"}
            if second_fence:
                expected[self.position + 3] = "PENDING"
            self.replay(expected)
            self.assertNotIn(self.ref(), (self.base, self.first_target))
            if swapped:
                self.assertEqual(self.ref(), first)
            if second_fence:
                self.assertNotEqual(self.ref(), first, "a different incarnation fences the pending fence")

        def finished():
            fence = self.ref()
            self.assertIn(fence, raw_refs(self.product, "refs/ssds/fence").values())
            self.assertTrue(object_exists(self.ledger, fence))
            self.replay({self.position: "OVERTAKEN", self.position + 1: "PUBLISHED", self.position + 2: "PENDING"})

        self.sweep(run, {"A1": 12, "A2": 1, "A3": 8, "A4": 2, "A6": 6, "B2": 6, "B7": 2,
                         "C1": 2, "C3 C5": 1}, finished, complete, how="raise")

        # C1 and C2 are K*: also stop the process with each materializing/retaining leftover on disk.
        boundaries = [("admission.publish:Publisher.materialize", "git hash-object"),
                      ("admission.publish:Publisher.materialize", "git update-ref"),
                      ("ledger.append:import_commits", "git fetch"),
                      ("ledger.qualification:Home.writer", "os.mkdir")]
        for cut, expected in enumerate(boundaries):
            with self.subTest(killed_after=cut):
                self.restore()
                stopped = self.told(self.started(run, cut))
                self.assertEqual(stopped.code, 86, stopped.error)
                self.assertEqual([(item.site, item.kind) for item in stopped.done], boundaries[:cut])
                self.assertEqual((stopped.at.site, stopped.at.kind), expected)
                complete(stopped.done)


def workspace_files(workspace: Path) -> dict:
    return {str(path.relative_to(workspace)): (path.stat().st_mode & 0o777, path.read_bytes())
            for path in workspace.rglob("*") if path.is_file()}


def tree_files(repo: Path, commit: str) -> dict:
    out = {}
    for entry in git(repo, "ls-tree", "-r", commit).splitlines():
        fields, path = entry.split("\t")
        mode, kind, oid = fields.split()
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise AssertionError(f"unexpected fixture entry {entry}")
        data = subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", oid])
        out[path] = (0o755 if mode == "100755" else 0o644, data)
    return out


class Handoff(CollectionFixture):
    """D9, real Collector and Workspaces with the fixture-only Publisher."""

    def test_failed_materialization_removes_its_workspace(self):
        issued = self.attempt("HARNESS")
        folder = self.home.root / "runs" / "demo"
        with mock.patch.object(runner, "_read_back", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            self.collector.handoff(self.state(), issued.envelope["task_id"])
        self.assertEqual(list(folder.iterdir()), [])
        handoff = self.collector.handoff(self.state(), issued.envelope["task_id"])
        self.assertEqual(list(folder.iterdir()), [handoff.workspace.root.parent])

    def test_handoff(self) -> None:
        issued = self.attempt("HARNESS")
        state = self.state()
        base = self.head()
        folder = self.home.root / "runs" / "demo"
        filename = self.journal.home.path(("state", "demo", "offer-workspace",
                                          self.journal.entries()[-2]["envelope"][7:] + ".json"))
        files = tree_files(self.product, base)
        prefix = journal_lines(self.journal.path)

        def handoff():
            journal = self.new_journal()
            return Collector(journal, self.issuer, self.composed(set_ref=False).publisher,
                             Workspaces(journal.home)).handoff(state, issued.envelope["task_id"])

        def check(binding):
            runs = sorted(folder.iterdir()) if folder.exists() else []
            self.assertLessEqual(len(runs), 1)
            self.assertEqual(journal_lines(self.journal.path), prefix)
            self.assertEqual(self.ref(), base)
            self.assertEqual(filename.exists(), binding)
            if binding:
                (workspace,) = runs
                self.assertEqual(json.loads(filename.read_bytes()),
                                 {"run": workspace.name, "base": base, "location": {
                                     "repository": str(self.product / ".git"), "ref": "refs/heads/integration"}})
                self.assertEqual(filename.stat().st_mode & 0o777, 0o600)
                self.assertEqual(workspace_files(workspace / "tree"), files)
            return runs

        def after(done):
            bound = bool(wrote(done, "Collector.handoff", "os.link"))
            runs = check(bound)
            for run in runs:
                written = [effect.place for effect in done if effect.site.endswith("runner:_write")
                           and effect.kind == "open"]
                expected = {name: (mode if index < wrote(done, "runner:_write", "os.chmod") else 0o600, data)
                            for index, (name, (mode, data)) in enumerate(files.items()) if Path(name).name in written}
                self.assertEqual(workspace_files(run / "tree"), expected)
            hand = handoff()
            self.assertEqual(workspace_files(hand.workspace.root), files)
            self.assertEqual(journal_lines(self.journal.path), prefix)
            self.assertEqual(handoff(), hand)
            self.assertEqual(set(folder.iterdir()), {*runs, hand.workspace.root.parent})
            for leftover in self.check_temporaries(done):
                leftover.unlink()
                self.assertEqual(handoff(), hand)
            if bound:
                self.assertEqual([hand.workspace.root.parent], runs)
            elif runs:
                self.assertNotEqual(hand.workspace.root.parent, runs[0])
                # The unbound directory is inert even if an operator removes it.
                shutil.rmtree(runs[0])
                self.assertEqual(handoff(), hand)

        self.sweep(handoff, {"D6 D7 D9": 34, "D9 D10": 7}, lambda: check(True), after)


class Collection(CollectionFixture):
    """D10, real collection and Admission on a scratch ledger with a fixture-only Publisher."""

    def test_collection(self) -> None:
        issued = self.attempt("HARNESS")
        task = issued.envelope["task_id"]
        base = self.head()
        hand = self.collector.handoff(self.state(), task)
        request, result, _, _, candidate, _ = self.principal(
            self.o, files=self.contracted(), slots=CLAIMS, decision=None, candidates=True, issued=issued)
        for name, data in self.contracted().items():
            (hand.workspace.root / name).write_text(data)
        (hand.workspace.root / "leftover.md").write_bytes(b"held by the workspace\n")
        self.assertIn(result["id"], self.put(request).admitted)
        self.composed()  # the fixture binds its scratch integration branch to the admitted result
        self.assertEqual(self.ref(), candidate)
        previous = self.entries()[-1].commit
        ref = "refs/ssds/offer/" + result["id"][7:]
        completion = self.journal.home.path(("state", "demo", "offer-completion", hand.envelope[7:] + ".json"))
        prefix = journal_lines(self.journal.path)
        latest = self.ledger / ledger_ref("demo")
        finished = {"kind": "FINISHED", "task_id": task}

        def collect():
            admission = self.composed(set_ref=False)
            journal = self.new_journal()
            collector = Collector(journal, self.issuer, admission.publisher, Workspaces(journal.home))
            return collector.complete(admission, result["id"])

        def raw(has_offer, saved, appended, closed):
            refs = raw_refs(self.product, ref)
            self.assertEqual(len(refs), has_offer)
            target = refs.get(ref)
            self.assertEqual(completion.exists(), saved)
            self.assertEqual(latest.read_text().strip() != previous, appended)
            self.assertEqual(journal_lines(self.journal.path), prefix + ([finished] if closed else []))
            self.assertLessEqual(closed, appended, "D10: FINISHED only after the offer is admitted")
            self.assertEqual(self.ref(), candidate)
            if target:
                self.assertEqual(git(self.product, "rev-parse", target + "^1"), candidate)
                self.assertEqual(git(self.product, "diff", "--name-only", candidate, target), "leftover.md")
                self.assertEqual(git(self.product, "show", target + ":leftover.md"), "held by the workspace")
            if saved:
                saved_request = json.loads(completion.read_bytes())
                self.assertEqual(saved_request["result"], result["id"])
                self.assertEqual(saved_request["request"]["records"][0]["target"], {"base": candidate, "commit": target})
                self.assertEqual(completion.stat().st_mode & 0o777, 0o600)
            if appended:
                entry = entered(self.ledger, latest.read_text().strip())
                body = json.loads(entry.data)
                (offer,) = body["records"]
                self.assertEqual(offer["kind"], "INTAKE_OFFER")
                self.assertEqual(offer["target"], {"base": candidate, "commit": target})
                self.assertEqual(body["admission"]["request_id"], request_id(saved_request["request"]))
                self.assertEqual(git(self.ledger, "rev-parse", entry.commit + "^1"), previous)
                self.assertTrue(object_exists(self.ledger, target))

        def after(done):
            raw(bool(wrote(done, "Publisher.materialize", "git update-ref")),
                bool(wrote(done, "Collector.collect", "os.link")), bool(wrote(done, "move_ref", "git update-ref")),
                bool(wrote(done, "Journal.finished")))
            collect()
            raw(True, True, True, True)
            end = latest.read_bytes(), completion.read_bytes(), self.journal.path.read_bytes()
            collect()
            self.assertEqual((latest.read_bytes(), completion.read_bytes(), self.journal.path.read_bytes()), end)

        self.sweep(collect, {"C1": 4, "D10": 7, "A1": 6, "A2": 1, "A3": 6, "A4": 1, "A6": 3, "B7": 1,
                             "B2": 3, "D3 D4 D10": 4}, lambda: raw(True, True, True, True), after, how="raise")


class GitEnvelope(CollectionFixture):
    """D12. The test composes the Git envelope transport against a scratch repository."""

    def test_envelope_written_once(self) -> None:
        hand = self.attempt("HARNESS")
        binding = hand.binding()
        scratch = init_repo(self.root / "transport")
        ref = "refs/heads/ssds/run/" + self.task.task_id
        brief = b"# Brief\n"
        refs = raw_refs(scratch, "refs")
        before_product = raw_refs(self.product, "refs")

        def publish():
            return envelope.publish(scratch, self.product, binding, brief)

        def check(written):
            live = raw_refs(scratch, "refs")
            self.assertEqual(set(live) - set(refs), {ref} if written else set())
            self.assertEqual(raw_refs(self.product, "refs"), before_product)
            if written:
                self.assertEqual(git(scratch, "show", live[ref] + ":brief.md"), "# Brief")
                self.assertEqual(json.loads(git(scratch, "show", live[ref] + ":task.json")),
                                 {"envelope": binding["envelope"], "signature": binding["signature"]})

        def after(done):
            written = bool(wrote(done, "envelope:publish", "git update-ref"))
            check(written)
            if not written:
                publish()
            tip = raw_refs(scratch, ref)
            with self.assertRaisesRegex(envelope.TransportRefused, "written once"):
                publish()
            self.assertEqual(raw_refs(scratch, ref), tip)
            check(True)

        self.sweep(publish, {"D12": 5}, lambda: check(True), after, how="raise")


class RecoveryDisconnected(PublicationFixture):
    """§3.8 reconciliation: a recovery lifecycle entry can follow a pending effect with the integration host down."""

    def test_redesignation_with_no_product_repository(self):
        from .test_phase_f_step7e import redesignation, team_new

        self.publication_setup()
        with mock.patch.object(Admission, "_published"):
            self.assertEqual(self.incarnation().admit(self.requested).decision, "ACCEPT")
        previous = self.ledger_tip
        new = {f"n{i}": self.root / f"replacement-{i}" for i in range(3)}
        for folder in new.values():
            (folder / "demo").mkdir(parents=True)
        ordinary = self.human_request()
        disconnected = self.root / "unreachable"
        self.product.rename(disconnected)
        try:
            recovering = Admission(self.home, "demo", lambda oid: read_tree(self.ledger, oid),
                                   ancestry=ancestry(self.ledger), parents=commit_parents(self.ledger),
                                   publisher=self.publisher(), fixture_witnesses=new)
            with self.assertRaisesRegex(AdmissionHalted, "integration ref"):
                recovering.admit(ordinary)
            self.assertEqual(self.ledger_tip, previous)
            fields, refs = recovering.prepare_redesignation(team_new(new))
            record = redesignation(self.human(), fields, refs)
            signature = sshsig(self.private, recovering.lifecycle_message(record))
            self.assertEqual(recovering.admit_lifecycle(record, signature, None), self.position + 1)
            e = entered(self.ledger, self.ledger_tip)
            raw = json.loads(e.data)
            self.assertEqual((raw["obs"], raw["lifecycle"]["kind"]), (None, "WITNESS_SET_REDESIGNATION"))
            self.assertEqual(git(self.ledger, "rev-parse", e.commit + "^1"), previous)
            for witness in new.values():
                (file,) = witness.joinpath("demo").glob(f"{self.position + 1:012d}-*.json")
                self.assertEqual(json.loads(file.read_bytes())["entry_commit"], e.commit)
            chain = read_chain(self.ledger, "demo")
            replay = History(chain, lambda oid: read_tree(self.ledger, oid), ancestry=ancestry(self.ledger),
                             parents=commit_parents(self.ledger))
            self.assertEqual(Publication(replay).classes, {**self.early_classes, self.position: "PENDING"})
        finally:
            disconnected.rename(self.product)
        self.assertEqual(self.ref(), self.base)


def live_sandbox():
    return os.environ.get("SSDS_LIVE_SANDBOX") == "1"


def live_provider(data):
    return RunnerProvider(argv=("/usr/bin/python3", "-I", "-c",
                                f"open('/out/outputs.json', 'wb').write(bytes.fromhex({data.hex()!r}))"),
                          components=(("/usr", "host-usr"),))


def process_fixture(data):
    """Exercise Sandbox's Python owner with a fixture process boundary and no namespace or mount."""
    def popen(argv, **kwargs):
        out = int(argv[argv.index("--bind-fd") + 1])
        # Only the stand-in child writes the provider's bytes. As with a real child, these writes are
        # outside the parent's audit stream, and that stream still sees Sandbox's own input/out writes.
        subprocess.run([sys.executable, "-I", "-c",
                        "import os, sys\n"
                        "fd = os.open('outputs.json', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=int(sys.argv[1]))\n"
                        "os.write(fd, bytes.fromhex(sys.argv[2]))\nos.close(fd)",
                        str(out), data.hex()], pass_fds=(out,), check=True, timeout=5)
        return FakeProcess(argv, **kwargs)
    return popen


class ExecutionCuts(H4c):
    """Read the write-ahead prefix, workspace and admitted request before and after the restart."""

    def _fixture(self):
        return list(self.root.iterdir())

    def sweep_run(self, order, rows, kind, output, raw_result, expected_files):
        ex = self.make(output)
        journal = ex.journal.path
        before = journal_lines(journal)
        ref = self.home.ledger_repository("demo") / ledger_ref("demo")
        previous = ref.read_text()
        folder = self.home.root / "runs" / "demo"

        def run():
            self.run_one(self.make(output))

        def results():
            if ref.read_text() == previous:
                return []
            tip = ref.read_text().strip()
            repo = self.home.ledger_repository("demo")
            self.assertEqual(git(repo, "rev-parse", tip + "^1"), previous.strip())
            body = json.loads(entered(repo, tip).data)
            self.assertEqual(body["admission"]["decision"], "ACCEPT")
            records = body["records"]
            self.assertTrue(all(record["kind"] == kind for record in records))
            return records

        def remaining():
            return {p.name: p for p in folder.iterdir() if p.name != "artifacts"} if folder.exists() else {}

        def verify_result(record, desired, artifact):
            self.assertEqual(raw_result(record), desired)
            if artifact is not None:
                (ref_data,) = record["refs"]
                path = ex.home.path(ex.home.artifact_parts("demo", ref_data["digest"]))
                self.assertEqual((path.stat().st_mode & 0o777, path.read_bytes()), (0o600, artifact))
            else:
                self.assertEqual(record["refs"], [])

        def assert_finished():
            self.assertEqual([line["kind"] for line in journal_lines(journal)[len(before):]], [name for name, _ in order])
            self.assertEqual(remaining(), {})
            (record,) = results()
            verify_result(record, self.normal, self.artifact)

        def after(done):
            entries = journal_lines(journal)[len(before):]
            expected = [name for name, method in order if wrote(done, "Journal." + method)]
            self.assertEqual([line["kind"] for line in entries], expected)
            self.assertEqual(self.make(output).journal.entries(), before + entries)
            live = remaining()
            named = {line["workspace"] for line in entries if line["kind"] == "EXEC_STARTED"}
            unbound = set(live) - named
            made = wrote(done, "Workspaces.materialize", "os.mkdir") >= 4
            self.assertEqual(len(unbound), int(made and not named))
            self.assertTrue(all(not list(live[name].iterdir()) for name in unbound))
            written = [effect.place for effect in done
                       if effect.kind == "open" and effect.site.endswith("runner:_write")]
            chmods = wrote(done, "runner:_write", "os.chmod")
            removed = {effect.place for effect in done if effect.kind == "os.remove"
                       and "Workspaces.remove" in effect.site}
            self.assertEqual(len({Path(name).name for name in expected_files}), len(expected_files))
            expected_tree = {
                name: (mode if written.index(Path(name).name) < chmods else 0o600, data)
                for name, (mode, data) in expected_files.items()
                if Path(name).name in written and Path(name).name not in removed
            }
            for workspace in live.values():
                self.assertEqual(workspace_files(workspace / "tree"), expected_tree)
            survived = [p.read_bytes() for name in named & live.keys()
                        for p in live[name].glob("out/outputs.json")]
            if survived:
                self.assertEqual(survived, [output])
            admitted = bool(wrote(done, "move_ref", "git update-ref"))
            self.assertEqual(len(results()), int(admitted))
            targets = [entry["request"] for entry in entries if entry["kind"] == "REQUEST"]
            if targets:
                (request,) = targets
                verify_result(request["records"][0], self.normal, self.artifact)
            recovered = self.make(output)
            original = recovered.submit
            sent = []

            def submit(request):
                self.assertEqual(set(remaining()), unbound)
                sent.append(request)
                return original(request)

            recovered.submit = submit
            recovered.recover()
            self.assertEqual(set(remaining()), unbound)
            want = self.normal if targets else self.crashed if self.intent in expected else None
            last = results()
            self.assertEqual(len(last), int(want is not None))
            if last:
                verify_result(last[0], want, self.artifact if targets else output if survived else None)
            if targets and "DECIDED" not in expected:
                self.assertEqual(sent, targets)
            self.assertEqual(self.make(output).recover(), [])
            self.assertEqual(results(), last)
            final = journal_lines(journal)[len(before):]
            self.assertEqual(sum(line["kind"] == "ATTEMPT" for line in final), int("ATTEMPT" in expected))
            if self.intent in expected:
                self.assertEqual(sum(line["kind"] == "EXEC_ENDED" for line in final), 1)
            self.assert_budget(expected, final)

        self.sweep(run, rows, assert_finished, after)

    def assert_budget(self, expected, final):
        """Realization has no check-specific budget to attest."""


class Realization(ExecutionCuts, realizations.Fixture):
    """D6 and D5 on fixture admission, with the Sandbox process supplied by a local stand-in."""

    intent = "EXEC_INTENT"
    artifact = b"{bad output\n"
    normal = ("INCOMPLETE", "MALFORMED_OUTPUT")
    crashed = ("INCOMPLETE", "CRASHED")

    def make(self, output):
        ex = self.executor()
        if live_sandbox():
            ex.providers["ci"] = live_provider(output)
            ex.sandbox = Sandbox(ex.workspaces, (self.home.root, self.product))
        else:
            ex.sandbox = Sandbox(ex.workspaces, (self.home.root, self.product), popen=process_fixture(output))
        return ex

    def run_one(self, ex):
        support = self.derive()
        ex.run(support, next(item for item in ex.runs(support) if item.obligation.kind == "REALIZE"))

    def test_realization(self):
        order = [("ATTEMPT", "attempt"), ("EXEC_INTENT", "exec_intent"), ("EXEC_STARTED", "exec_started"),
                 ("REQUEST", "submitted"), ("EXEC_ENDED", "exec_ended"), ("DECIDED", "decided")]
        self.sweep_run(order, {"D6": 15, "D6 D7 D9": 19, "D6 D7": 21, "D5": 8, "A1": 6, "A3": 4,
                               "A4": 1, "A6": 3, "B2": 3, "B7": 1}, "REALIZATION", self.artifact,
                       lambda record: (record["outcome"], record["fields"]["execution"]["incomplete"]),
                       tree_files(self.product, self.head()))


class Check(ExecutionCuts, checks.Fixture):
    """D7, D5 and the D12 rerun writer composed here. Sandbox inputs are real, with a fixture process."""

    intent = "CHECK_INTENT"
    normal = "CLEAN"
    crashed = None

    def extra_policy(self):
        return "bound_seconds = 2.0\n" if live_sandbox() else super().extra_policy()

    def make(self, output):
        ex = self.producer()
        if live_sandbox():
            ex.providers[checks.MUTATION] = checks.CheckProvider("ci", live_provider(output))
            ex.sandbox = Sandbox(ex.workspaces, (self.home.root, self.product))
        else:
            ex.sandbox = Sandbox(ex.workspaces, (self.home.root, self.product), popen=process_fixture(output))
        return ex

    def run_one(self, ex):
        ex.run(self.derive(), self.job(ex))

    def assert_budget(self, expected, final):
        if "ATTEMPT" in expected and "REQUEST" not in expected:
            (attempt,) = [line for line in final if line["kind"] == "ATTEMPT"]
            self.assertEqual((attempt["at"], attempt["bound_seconds"]), (100.0, 2.0 if live_sandbox() else 0.01))
            self.assertIn("backoff", self.job(self.make(b"{}")).held)

    def test_check(self):
        base = self.move({"design.md": "# Design\nunrelated move\n"})
        files = tree_files(self.product, base)
        files["records.md"] = tree_files(self.product, self.cand)["records.md"]
        self.artifact = json.dumps({"seed": self.job(self.make(b"{}")).seed, "report": checks.GOOD["report"]},
                                   sort_keys=True).encode()
        order = [("ATTEMPT", "attempt"), ("CHECK_INTENT", "check_intent"), ("EXEC_STARTED", "exec_started"),
                 ("REQUEST", "submitted"), ("EXEC_ENDED", "exec_ended"), ("DECIDED", "decided")]
        self.sweep_run(order, {"D6": 11, "D7": 4, "D6 D7 D9": 32, "D6 D7": 30, "D5": 8, "D12": 17,
                               "A1": 6, "A3": 4, "A4": 1, "A6": 3, "B2": 3, "B7": 1},
                       "CHECK_EXECUTION", json.dumps(checks.GOOD).encode(), lambda record: record["outcome"], files)


@unittest.skipUnless(live_sandbox(), "D8 needs the host's live sandbox")
class SandboxDeath(unittest.TestCase):
    """D8. Observe a running real process and SIGKILL its Dispatcher parent."""

    def test_live_sandbox_dies_with_dispatcher(self):
        from ssds.content import Entry, Tree
        from ssds.dispatcher.home import DispatcherHome

        with tempfile.TemporaryDirectory() as root:
            home = DispatcherHome(Path(root) / "fixture")
            workspaces = Workspaces(home)
            tree = Tree({"input": Entry("100644", b"fixture\n")})
            workspace = workspaces.materialize("demo", tree)
            provider = RunnerProvider(
                argv=("/bin/sh", "-c", "ticks=0; while [ \"$ticks\" -lt 1000 ]; do "
                      "printf x >> /out/heartbeat || exit; ticks=$((ticks + 1)); sleep .03; done"),
                components=(("/usr", "host-usr"),))
            heartbeat = workspace.root.parent / "out" / "heartbeat"

            def launch(say, wait):
                def popen(*args, **kwargs):
                    spawned = subprocess.Popen(*args, **kwargs)
                    say(str(spawned.pid))
                    return spawned

                Sandbox(workspaces, (home.root,), popen=popen).execute(workspace, tree, provider, 15)

            parent = Child(self, launch)
            pid = int(parent.hear(5))

            def stopped():
                path = Path(f"/proc/{pid}/stat")
                try:
                    return path.read_text().rsplit(") ", 1)[1].startswith("Z ")
                except FileNotFoundError:
                    return True

            def wait_for(predicate):
                end = time.monotonic() + 5
                while time.monotonic() < end:
                    if predicate():
                        return
                    time.sleep(0.025)
                self.fail("sandbox did not reach the required state")

            try:
                wait_for(lambda: heartbeat.exists() and heartbeat.stat().st_size >= 2)
                self.assertFalse(stopped(), "the sandbox was live at the cut")
                parent.kill()
                self.assertEqual(parent.code, -signal.SIGKILL)
                wait_for(stopped)
                previous = heartbeat.read_bytes()
                time.sleep(0.15)
                self.assertEqual(heartbeat.read_bytes(), previous)
            finally:
                if parent.code is None:
                    parent.kill()
                if not stopped():
                    try:
                        os.killpg(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass


class ServeTransitions(H4c, suspension.Signed3):
    """D4, fixture-only ServePass suspended/resumed through original records and real journal writes."""

    def test_pass_repeats_a_cut_transition(self):
        report = self.bound("HUMAN_QUESTION", blocking=True)
        self.resolve_question(report)
        journal = self.journal().path
        prefix = journal_lines(journal)

        def run():
            self.serve().run()

        def check(tail):
            lines = journal_lines(journal)
            self.assertEqual(lines[:len(prefix)], prefix)
            self.assertEqual([line["kind"] for line in lines[len(prefix):]], tail)
            self.assertEqual(self.suspended(), tail == ["SUSPENDED"])
            for line in lines[len(prefix):]:
                self.assertEqual((line["task_id"], line["reports"]), (self.t, [report["id"]]))
                if line["kind"] == "RESUMED":
                    self.assertEqual(line["attempt"], 2)

        def after(done):
            check(["SUSPENDED"] * wrote(done, "Journal.suspend") + ["RESUMED"] * wrote(done, "Journal.resume"))
            run()
            check(["SUSPENDED", "RESUMED"])

        self.sweep(run, {"D4": 8}, lambda: check(["SUSPENDED", "RESUMED"]), after, how="raise")


class QuorumFixture(PublicationFixture):
    """A real integrating request under a declared non-local quorum, served by directory-backed fixture witnesses."""

    shape: tuple[str, int, int, int]

    def setUp(self):
        real = plan_fixture.admit_genesis

        def fixture_genesis(home, name, signature):
            admitted = real(home, name, signature)
            repository = home.ledger_repository(name)
            old = read_chain(repository, name).entries[0]
            deployment, count, quorum, faults = self.shape
            self.witness_paths = {f"w{i}": self.root / f"witness-{i}" for i in range(count)}
            for folder in self.witness_paths.values():
                (folder / name).mkdir(parents=True)
            model = {"class": deployment, "N": count, "q_a": quorum, "r": quorum, "f": faults,
                     "witnesses": [{"id": i, "kind": "GIT", "location": "git:" + i} for i in self.witness_paths]}
            genesis = dict(old.lifecycle)
            genesis["fields"] = {**genesis["fields"], "witnesses": model, "deployment_class": deployment}
            signed = approve(with_id(genesis), self.private)
            key = host_key(home, name)
            git(repository, "update-ref", "-d", ledger_ref(name))
            home.high_water(name).path.unlink()
            (home.root / "state" / name / "genesis.json").unlink()
            first = append_entry(repository, entry(name, 0, None, key, lifecycle=signed), key, None,
                                 referenced=[self.baseline], objects=old.objects)
            for path in self.witness_paths.values():
                write_checkpoint(FileWitness(path), first.checkpoint)
            return admitted

        with mock.patch.object(plan_fixture, "admit_genesis", side_effect=fixture_genesis):
            super().setUp()

    def register_issue_key(self):
        self.admission.fixture_witnesses = self.witness_paths
        return super().register_issue_key()

    def composed(self, publisher=None, set_ref=True):
        admission = super().composed(publisher, set_ref)
        admission.fixture_witnesses = self.witness_paths
        return admission

    def quorum_sweep(self):
        self.publication_setup()
        _, count, quorum, _ = self.shape

        def run():
            result = self.incarnation().admit(self.requested)
            self.assertEqual((result.decision, result.position), ("ACCEPT", self.position))

        def state():
            tip = self.ledger_tip
            new = tip != self.previous
            files = [file for folder in self.witness_paths.values()
                     for file in (folder / "demo").glob(f"{self.position:012d}-*.json")]
            if new:
                saved = entered(self.ledger, tip)
                for stamp in files:
                    body = json.loads(stamp.read_bytes())
                    self.assertEqual((body["entry_commit"], body["entry_digest"]), (tip, saved.digest))
                mark = json.loads(self.home.high_water("demo").path.read_bytes())
                self.assertLessEqual(mark["position"], self.position if len(files) >= quorum else self.position - 1)
            else:
                self.assertEqual(files, [])
            return new, len(files)

        def finished():
            self.assertEqual(state(), (True, count))
            target = json.loads(entered(self.ledger, self.ledger_tip).data)["admission"]["admitted_commit"]
            self.assertEqual(self.ref(), target)
            self.replay({self.position: "PENDING"})

        def after(done):
            new, held = state()
            self.assertEqual(new, bool(wrote(done, "move_ref", "git update-ref")))
            self.assertEqual(held, wrote(done, "Admission._distribute", "os.link"))
            published = bool(wrote(done, "Publisher.compare_and_swap", "git update-ref"))
            if held < quorum:
                self.assertFalse(published)
                self.assertEqual(self.ref(), self.base, "§22.4 forbids publication before A6's quorum")
            if not new:
                run()
                finished()
                return
            restarted = self.incarnation()
            restarted.held_head()
            self.assertEqual(len(self.entries()), self.position + 1)
            self.assertGreaterEqual(state()[1], quorum)
            self.replay({self.position: "PENDING"})

        self.sweep(run, {"C1": 3, "A2": 1, "A1": 6, "A3": 4, "A4": 1, "A6": 3 * count,
                         "B2": 3, "B7": 1, "C3 C5": 1}, finished, after)


class TeamQuorum(QuorumFixture):
    shape = ("TEAM", 3, 2, 0)

    def test_team_quorum(self):
        self.quorum_sweep()


class HardenedQuorum(QuorumFixture):
    shape = ("HARDENED", 4, 3, 1)

    def test_hardened_quorum(self):
        self.quorum_sweep()


class RerunWriter(ExecutionCuts, checks.Fixture):
    """D12 E cuts against the scratch-only IntegrationCommitWriter."""

    def test_rerun_commit(self):
        base = self.move({"design.md": "# Design\nkept from the moved base\n"})
        state = self.derive().s
        spec = icommit_spec(transformation_of(state, self.x), base, self.trees, state.h.manifest_path, "demo")
        self.assertEqual(spec.branch, "merge")
        frame = transformation_id(base, spec.commit)
        ref = "refs/ssds/integration/" + frame[7:]

        def write():
            writer = IntegrationCommitWriter(self.scratch, governed_product=self.product)
            self.assertEqual(writer.write(spec, frame), spec.commit)

        def check(written):
            self.assertEqual(raw_refs(self.scratch, ref), {ref: spec.commit} if written else {})
            if written:
                self.assertEqual(git(self.scratch, "show", spec.commit + ":design.md"), "# Design\nkept from the moved base")
                self.assertEqual(git(self.scratch, "show", spec.commit + ":records.md"),
                                 git(self.product, "show", self.cand + ":records.md"))

        def after(done):
            hashed = wrote(done, "IntegrationCommitWriter.write", "git hash-object")
            self.assertEqual(len(loose_objects(self.scratch)), hashed)
            check(bool(wrote(done, "IntegrationCommitWriter.write", "git update-ref")))
            write()
            check(True)

        self.sweep(write, {"D12": 17}, lambda: check(True), after, how="raise")


def loose_objects(repo: Path) -> set[str]:
    """Object names from the filesystem, independent of an isolated ref's existence."""
    objects = repo / ".git" / "objects"
    return {path.parent.name + path.name for path in objects.glob("[0-9a-f][0-9a-f]/*")
            if re.fullmatch(r"[0-9a-f]{38}|[0-9a-f]{62}", path.name)}


class ServeDecision(dispatcher_pass.Pass):
    """D5 and D4, fixture-only ServePass after Admission answered and at the task's finish."""

    def test_decision_and_finish(self):
        self.review()
        journal = self.journal().path
        review_task = self.issued[-1].envelope["task_id"]
        prefix = [*journal_lines(journal), {"kind": "FINISHED", "task_id": review_task}]
        self.assertNotEqual(review_task, self.t)
        expected = self.expected_request()
        request_row = {"kind": "REQUEST", "request": expected, "request_id": request_id(expected)}
        decided = {"kind": "DECIDED", "request_id": request_id(expected)}
        finished = {"kind": "FINISHED", "task_id": self.t}
        previous = self.entries()[-1].commit
        admission = self.composed()

        # Unlike the existing send-side cut, both of these cuts have a durable admitted entry on disk.
        with mock.patch.object(Journal, "decided", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            self.serve(admission).run()
        self.assertEqual(journal_lines(journal), [*prefix, request_row])
        ref = self.ledger / ledger_ref("demo")
        tip = ref.read_text()
        self.assertEqual(git(self.ledger, "rev-parse", tip.strip() + "^1"), previous)
        self.assertEqual(json.loads(entered(self.ledger, tip.strip()).data)["admission"]["request_id"],
                         request_id(expected))
        original = journal.read_bytes()
        restart = self.serve(self.incarnation())
        send = restart.submit
        sent = []

        def resubmit(request):
            sent.append(request)
            return send(request)

        restart.submit = resubmit
        with mock.patch.object(Journal, "finished", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            restart.run()
        self.assertEqual(sent, [expected])
        self.assertEqual(journal_lines(journal), [*prefix, request_row, decided])
        self.assertTrue(journal.read_bytes().startswith(original))
        self.assertEqual(ref.read_text(), tip)

        self.serve(self.incarnation()).run()
        self.assertEqual(journal_lines(journal), [*prefix, request_row, decided, finished])
        self.assertEqual(ref.read_text(), tip)
        self.assertNotIn(self.t, self.open_ids())
