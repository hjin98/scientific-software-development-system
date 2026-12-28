"""Phase H part H4a-2 (plan §3, readings H4R3 to H4R5; findings F-H4-3 to F-H4-5): what an interrupted pass, run, check
or hand-out leaves in the operator's and the Dispatcher's files. Every claim is tested at the real owner, on fixture
ledgers; only the confined process is a stand-in. The outcomes expected are the readings' and rows D2, D6 and D7's."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from ssds.admission.request import binding_digest
from ssds.content import commit_parents
from ssds.core.api.v1 import canonical_json
from ssds.derivation.queries import intake_object
from ssds.dispatcher import runner
from ssds.dispatcher.collection import Collector
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.runner import MaterializeRefused, Workspaces
from ssds.dispatcher.schedule import issue, would_issue
from ssds.interface.operations import Refused
from ssds.ledger.read import L8KN_RULESET

from . import (test_gate_lift_l5d as checks, test_gate_lift_l8l_admission as l8l, test_phase_f_step10b as step10b,
               test_phase_f_step9f_ii_iii as realizations)
from ._fixtures import git
from .test_phase_h_h4a1 import GIT_WRITES, tree

WRITES = os.O_WRONLY | os.O_RDWR | os.O_CREAT
EFFECTS = {"os.mkdir", "os.link", "os.rename", "os.remove", "os.rmdir", "os.symlink", "os.truncate", "shutil.rmtree"}


def killed_before(number: int, call) -> bool:
    """``call`` in a child process that ends itself just before its durable effect ``number``: a file opened for writing,
    a name made or removed, or a Git process that writes. Whether it was ended there; else it ran to its end."""

    child = os.fork()
    if child == 0:
        code, seen = 1, []

        def hook(event, args):
            if event == "open":
                counts = isinstance(args[2], int) and args[2] & WRITES and args[0] != os.devnull
            else:
                counts = event in EFFECTS or event == "subprocess.Popen" and GIT_WRITES & set(map(str, args[1]))
            if counts:
                if len(seen) == number:
                    os._exit(86)
                seen.append(event)

        try:
            sys.addaudithook(hook)
            call()
            code = 0
        finally:
            os._exit(code)
    status = os.waitstatus_to_exitcode(os.waitpid(child, 0)[1])
    if status not in (0, 86):
        raise AssertionError(f"the child ended with {status}")
    return status == 86


class ObservedRef(step10b.Served):
    """H4R3: a line of ``observed-ref.jsonl`` that was never finished is no line."""

    fail = unittest.TestCase.fail  # the fixture's own ``fail`` admits a failure record

    def setUp(self) -> None:
        super().setUp()
        self.composition().serve("main")
        git(self.product, "branch", "other")
        self.path = self.home.root / "state" / "demo" / "observed-ref.jsonl"
        self.first = self.path.read_bytes()

    def passed(self, data: bytes, name: str, rebind: bool = False) -> bytes:
        """The file after one pass on ``name`` that found ``data`` in it."""

        self.path.write_bytes(data)
        self.composition().serve(name, rebind)
        return self.path.read_bytes()

    def refused(self, data: bytes, name: str) -> None:
        self.path.write_bytes(data)
        with self.assertRaisesRegex(Refused, "needs --rebind-observed-ref"):
            self.composition().serve(name)
        self.assertEqual(self.path.read_bytes(), data)

    def named(self, data: bytes) -> list[tuple[str, str | None]]:
        return [(e["ref"], e["previous"]) for e in map(json.loads, data.decode().splitlines())]

    def test_one_line_cut_at_every_byte(self) -> None:
        for cut in range(len(self.first)):
            with self.subTest(cut=cut):
                self.assertEqual(self.named(self.passed(self.first[:cut], "other")), [("other", None)])
        self.assertEqual(self.passed(self.first, "main"), self.first)
        self.refused(self.first, "other")

    def test_the_second_of_two_lines_cut_at_every_byte(self) -> None:
        both = self.passed(self.first, "other", rebind=True)
        self.assertEqual(self.named(both), [("main", None), ("other", "main")])
        for cut in range(len(self.first), len(both)):
            with self.subTest(cut=cut):
                self.assertEqual(self.passed(both[:cut], "main"), both[:cut], "nothing is written")
                self.refused(both[:cut], "other")
                after = self.passed(both[:cut], "other", rebind=True)
                self.assertEqual(self.named(after), [("main", None), ("other", "main")])
                self.assertTrue(after.startswith(self.first))
        self.assertEqual(self.passed(both, "other"), both)
        self.refused(both, "main")

    def test_a_finished_line_that_is_no_json_is_an_error(self) -> None:
        torn = b'{"ref": "ot\n'
        for data in (torn, self.first + torn, self.first + b"\n", self.first + torn + b'{"r'):
            with self.subTest(data=data):
                self.path.write_bytes(data)
                with self.assertRaises(json.JSONDecodeError):
                    self.composition().serve("main")
                self.assertEqual(self.path.read_bytes(), data)


class Runs:
    """H4R4 for one kind of run. The fixture gives ``make`` (a fresh executor), ``go`` (the one run), ``INTENT`` and
    ``OTHER`` (its own and the other kind's intent), ``LINES`` (how many of its journal's lines a write follows),
    ``results`` (what the ledger holds of it) and ``reported`` (what it then holds, by the journal the kill left)."""

    fail = unittest.TestCase.fail  # the fixture's own ``fail`` admits a failure record

    def folder(self) -> Path:
        return self.home.root / "runs" / "demo"

    def left(self) -> set[str]:
        return set(os.listdir(self.folder())) if self.folder().is_dir() else set()

    def intend(self, journal: Journal, run_id: str, kind: str) -> None:
        if kind == "EXEC_INTENT":
            journal.exec_intent(run_id, "o-1", "hold-1", {})
        else:
            journal.check_intent(run_id, "o-1", "hold-1", "t-1", {})

    def bystanders(self) -> set[str]:
        """An ended run of the other kind, a hand-out's workspace that nothing names, and an artifact."""

        ex = self.make()
        other, unnamed = (ex.workspaces.materialize("demo", {}) for _ in range(2))
        for workspace in (other, unnamed):
            (workspace.root / "work.md").write_text("another's work\n")
        self.intend(ex.journal, "0" * 32, self.OTHER)
        ex.journal.exec_started("0" * 32, other.run_id)
        ex.journal.exec_ended("0" * 32, None)
        ex._keep(b"kept")
        return {other.run_id, unnamed.run_id, "artifacts"}

    def interrupted(self) -> str:
        """The run ended and the Dispatcher killed before its request was sent and its workspace removed; the
        workspace's name."""

        ex = self.make()
        with mock.patch.object(Workspaces, "remove", side_effect=KeyboardInterrupt), \
                mock.patch.object(ex, "submit", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.go(ex)
        self.assertEqual((self.results(), len(ex.journal.undecided())), ([], 1))
        (name,) = self.left() - {"artifacts"}
        return name

    def test_killed_at_every_cut(self) -> None:
        there = self.bystanders()
        theirs = {name: tree(self.folder() / name) for name in there}
        before = self.make().journal.entries()
        saved = self.root.with_name(self.root.name + "-saved")
        shutil.copytree(self.root, saved, symlinks=True)
        self.addCleanup(shutil.rmtree, saved)
        number, seen, unnamed = 0, set(), 0
        while killed_before(number, lambda: self.go(self.make())):
            with self.subTest(cut=number):
                lines = self.make().journal.entries()[len(before):]
                kinds = {e["kind"] for e in lines}
                nameless = self.left() - there - {e["workspace"] for e in lines if e["kind"] == "EXEC_STARTED"}
                self.assertEqual([list((self.folder() / name).iterdir()) for name in nameless], [[]] * len(nameless))
                expected = self.reported(kinds)
                ex, listed = self.make(), []
                send = ex.submit
                ex.submit = lambda request: (listed.append(self.left() - there), send(request))[1]
                ex.recover()
                self.assertEqual(self.left() - there, nameless)
                self.assertTrue(all(one == nameless for one in listed), "removed before anything is sent")
                self.assertEqual({name: value for name in there - {"artifacts"} if
                                  (value := tree(self.folder() / name)) != theirs[name]}, {})
                self.assertLessEqual(theirs["artifacts"].items(), tree(self.folder() / "artifacts").items())
                self.assertEqual(self.results(), expected)
                self.assertEqual(sum(e["kind"] == "ATTEMPT" for e in ex.journal.entries()), "ATTEMPT" in kinds)
                after = tree(self.home.root)
                self.assertEqual(self.make().recover(), [])
                self.assertEqual(tree(self.home.root), after, "the second recovery changes nothing")
                seen.add(frozenset(kinds))
                unnamed += len(nameless)
            shutil.rmtree(self.root)
            shutil.copytree(saved, self.root, symlinks=True)
            number += 1
        self.assertEqual(self.left(), there, "the whole run leaves nothing")
        order = ("ATTEMPT", self.INTENT, "EXEC_STARTED", "REQUEST", "EXEC_ENDED", "DECIDED")
        self.assertEqual(seen, {frozenset(order[:n]) for n in range(self.LINES + 1)}, "killed after each line")
        self.assertGreater(unnamed, 0, "a cut between the folder and its line")

    def test_an_id_that_is_taken(self) -> None:
        there = self.bystanders()
        (taken,) = [n for n in there - {"artifacts"} if n not in
                    {e.get("workspace") for e in self.make().journal.entries()}]
        theirs = tree(self.folder())
        started = [e for e in self.make().journal.entries() if e["kind"] == "EXEC_STARTED"]
        with mock.patch.object(runner, "secrets", SimpleNamespace(token_hex=lambda size: taken)):
            self.collided()
        for _ in range(2):
            self.make().recover()
            self.assertEqual(tree(self.folder()), theirs)
        lines = self.make().journal.entries()
        self.assertEqual([e for e in lines if e["kind"] == "EXEC_STARTED"], started)
        self.assertEqual([e["incomplete"] for e in lines if e["kind"] == "EXEC_ENDED"], [None, self.COLLISION])

    def test_a_named_folder_that_is_gone(self) -> None:
        shutil.rmtree(self.folder() / self.interrupted())
        self.make().recover()
        self.assertEqual(self.results(), self.reported({"REQUEST"}))
        self.assertEqual(self.make().recover(), [])

    def test_a_named_folder_that_cannot_be_removed(self) -> None:
        name = self.interrupted()
        (self.folder() / name).chmod(0o500)
        self.addCleanup(lambda: (self.folder() / name).exists() and (self.folder() / name).chmod(0o700))
        for _ in range(2):
            with self.assertRaises(PermissionError):
                self.make().recover()
            self.assertEqual(self.left() - {"artifacts"}, {name})
            self.assertEqual(self.results(), self.reported({"REQUEST"}), "its request is answered all the same")
            self.assertEqual(self.make().journal.undecided(), [])
        (self.folder() / name).chmod(0o700)
        self.assertEqual(self.make().recover(), [])
        self.assertEqual(self.left() - {"artifacts"}, set())

    def test_a_journal_of_the_old_form(self) -> None:
        """The line was written after the folder was filled."""

        ex = self.make()
        workspace = ex.workspaces.materialize("demo", self.trees(self.head()))
        self.intend(ex.journal, "1" * 32, self.INTENT)
        ex.journal.exec_started("1" * 32, workspace.run_id)
        ex.journal.exec_ended("1" * 32, "TIME_BOUND")
        self.assertEqual(self.left(), {workspace.run_id})
        self.assertEqual(ex.recover(), [])
        self.assertEqual(self.left(), set())


RAW = json.dumps(realizations.GOOD.outcome).encode()


class Writing(realizations.FakeSandbox):
    """The stand-in, which also leaves the outputs where the real one's process does."""

    def execute(self, workspace, *args):
        out = workspace.root.parent / "out"
        out.mkdir()
        (out / "outputs.json").write_bytes(RAW)
        return super().execute(workspace, *args)


class Realization(Runs, realizations.Fixture):
    INTENT, OTHER, COLLISION = "EXEC_INTENT", "CHECK_INTENT", "FAILED_TO_START"
    LINES = 5  # its workspace is removed before its request is sent

    def make(self):
        ex = self.executor()
        ex.sandbox = Writing(realizations.GOOD)
        return ex

    def go(self, ex):
        support = self.derive()
        return ex.run(support, next(r for r in ex.runs(support) if r.obligation.kind == "REALIZE"))

    def results(self) -> list:
        s = self.derive().s
        return [(r["outcome"], r["fields"]["execution"].get("incomplete"), [ref["digest"] for ref in r["refs"]])
                for r in map(s.record, s.of_kind("REALIZATION"))]

    def reported(self, kinds: set[str]) -> list:
        if "REQUEST" in kinds:
            return [("COMPLETE", None, [])]
        if "EXEC_INTENT" not in kinds:
            return []
        written = any(p.read_bytes() == RAW for p in self.folder().glob("*/out/outputs.json"))
        return [("INCOMPLETE", "CRASHED", ["sha256:" + hashlib.sha256(RAW).hexdigest()] if written else [])]

    def collided(self) -> None:
        self.go(self.make())
        self.assertEqual(self.results(), [("INCOMPLETE", "FAILED_TO_START", [])])

    def test_a_lost_run_whose_folder_is_gone(self) -> None:
        ex = self.make()
        with mock.patch.object(ex.sandbox, "execute", side_effect=KeyboardInterrupt), \
                self.assertRaises(KeyboardInterrupt):
            self.go(ex)
        (name,) = self.left()
        shutil.rmtree(self.folder() / name)
        self.assertEqual(len(self.make().recover()), 1)
        self.assertEqual(self.results(), [("INCOMPLETE", "CRASHED", [])])
        self.assertEqual(self.make().recover(), [])


class Check(Runs, checks.Fixture):
    INTENT, OTHER, COLLISION = "CHECK_INTENT", "EXEC_INTENT", "CRASHED"
    LINES = 6  # its workspace is removed last

    def make(self):
        return self.producer()

    def go(self, ex):
        return ex.run(self.derive(), self.job(ex))

    def results(self) -> list:
        s = self.derive().s
        return [s.record(r)["outcome"] for r in s.of_kind("CHECK_EXECUTION")]

    def reported(self, kinds: set[str]) -> list:
        return ["CLEAN"] if "REQUEST" in kinds else []

    def collided(self) -> None:
        with self.assertRaisesRegex(MaterializeRefused, "already exists"):
            self.go(self.make())
        self.assertEqual(self.results(), [])
        self.assertIn("backoff", self.job(self.make()).held)


class Handed(l8l.DispatcherCollection):
    """H4R5: of several attempts at one task, at one head, the one handed out is the one read, bound and collected."""

    def setUp(self) -> None:
        super().setUp()
        self.journal = Journal(self.home, "demo")
        admission = self.composed()
        chain = admission.held_head()
        self.held = admission.qualification(chain)
        self.task = next(t for t in would_issue(chain, self.trees, self.held, ancestry=self.graph,
                                                parents=commit_parents(self.product)) if t.obligation_id == self.o.id)
        self.collector = Collector(self.journal, self.issuer, admission.publisher, Workspaces(self.journal.home))

    def attempt(self, route: str):
        return issue(self.journal, self.issuer, self.task, self.held, workflow=self.wf(), route=route,
                     governs={"mode": "NATIVE", "ruleset": L8KN_RULESET})

    def cut(self, route: str) -> str:
        """An attempt killed once its envelope is journaled and before its hand-out; the envelope's digest."""

        with mock.patch.object(Journal, "handed", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.attempt(route)
        return [e for e in self.journal.entries() if e["kind"] == "ISSUED"][-1]["envelope"]

    def outstanding(self) -> list[str]:
        finished = [e["task_id"] for e in self.journal.entries() if e["kind"] == "FINISHED"]
        return self.journal.outstanding(self.issuer.key_id, finished)

    def recovered(self, *tasks: str) -> None:
        self.assertEqual(self.journal.recover(), list(tasks))
        self.assertEqual(self.journal.recover(), [])

    def test_two_attempts_cut_and_the_third_handed_out(self) -> None:
        task, digests = self.task.task_id, []
        for route in ("MANUAL", "HARNESS"):
            digests.append(self.cut(route))
            self.recovered(task)
            self.assertEqual((self.journal.open_tasks(), self.journal.envelope(task)), ([], None))
            self.assertEqual(self.outstanding(), sorted(digests))
        issued = self.attempt("HARNESS")
        digests.append(binding_digest(issued.binding()))
        self.assertEqual(len(set(digests)), 3)
        self.recovered()
        # the attempts' intents are equal, field for field: only the envelope's digest and the result tell them apart
        intents = [e for e in self.journal.entries() if e["kind"] == "INTENT"]
        self.assertEqual(intents, intents[:1] * 3)
        self.assertEqual([(e["task_id"], e["obligation_id"], e["position"], e["head_digest"])
                          for e in self.journal.open_tasks()],
                         [(task, self.o.id, self.held.head, self.held.head_digest)])
        self.assertEqual(self.journal.envelope(task), issued.envelope)
        self.assertEqual(self.journal.envelope(task)["route"], "HARNESS")
        handoff = self.collector.handoff(self.state(), task)
        self.assertEqual(handoff.envelope, digests[-1])
        self.assertEqual(self.collector.handoff(self.state(), task), handoff)
        self.assertEqual(self.outstanding(), sorted(digests))

        request, result, *_ = self.principal(self.o, files=self.contracted(), slots=l8l.CLAIMS, decision=None,
                                             candidates=True, issued=issued)
        for path, contents in self.contracted().items():
            (handoff.workspace.root / path).write_text(contents)
        (handoff.workspace.root / "leftover.md").write_text("unreported\n")
        self.assertIn(result["id"], self.put(request).admitted)
        outcome = self.dispatcher_cli("--collect-result", result["id"])
        self.assertEqual(outcome["collection"], "ACCEPT", outcome)
        (offer,) = outcome["decision"]["admitted"]
        self.assertEqual(intake_object(self.wf(), {"offer": offer})["paths"], ["leftover.md"])
        self.assertEqual((self.journal.open_tasks(), self.outstanding()), ([], []))

    def test_a_workspace_bound_to_an_abandoned_attempt_is_not_bound_again(self) -> None:
        first = self.cut("HARNESS")
        self.recovered(self.task.task_id)
        self.cut("HARNESS")
        self.recovered(self.task.task_id)
        issued = self.attempt("HARNESS")
        state = self.state()
        # what an earlier SSDS's hand-out wrote: it took the task's first envelope
        old = self.collector.workspaces.materialize("demo", state.h.tree(self.held.head))
        (old.root / "work.md").write_text("begun\n")
        parts = self.collector._parts(state, "workspace", first)
        saved = canonical_json({"run": old.run_id, "base": state.h.head(self.held.head),
                                "location": self.collector.publisher.collection_location()})
        self.assertTrue(self.journal.home.create_private(parts, saved))
        theirs = tree(old.root)
        handoff = self.collector.handoff(state, self.task.task_id)
        self.assertEqual(handoff.envelope, binding_digest(issued.binding()))
        self.assertNotEqual(handoff.workspace.run_id, old.run_id)
        self.assertEqual(json.loads(self.journal.home.read_private(
            self.collector._parts(state, "workspace", handoff.envelope)))["run"], handoff.workspace.run_id)
        self.assertEqual((self.journal.home.read_private(parts), tree(old.root)), (saved, theirs))


for _name in [n for n in dir(l8l.DispatcherCollection) if n.startswith("test_")]:
    setattr(Handed, _name, None)  # the inherited tests run in their own module
