"""SD-407, Phase H §§3.8 and 3.10. Storage refusals on fixture ledgers and scratch Dispatcher compositions."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock

from ssds.admission.engine import AdmissionHalted
from ssds.admission.request import request_id
from ssds.core.api.v1 import canonical_json
from ssds.ledger.read import ledger_ref

from . import _cuts, test_phase_h_h4b1 as h4b1, test_phase_h_h4c as h4c, test_phase_h_h9 as h9
from .test_gate_lift_l7e import WAIT, Paused, pause
from .test_phase_h_h1a import Child

CAUSE = r"No space left on device|File too large|File size limit exceeded"
# Directory creation, bytes, publication and sync can consume storage. Removing scratch files is allowed.
STORAGE = {*h9.FullDisk.syscalls, "fchmod", "unlink", "rmdir"}
APPEND = ("ledger.qualification:Home.writer", "ledger.qualification:HighWaterStore.", "ledger.append:build_entry",
          "ledger.append:move_ref", "ledger.append:import_commits", "admission.engine:Admission._distribute")


class Disk(h9.FullDisk):
    """H9b's real limits, with H4's owner names and hardened Git argument recognition."""

    watch = None
    syscalls = (*h9.FullDisk.syscalls, "fchmod", "unlink", "rmdir")

    def fails(self, kind, name):
        frame = sys._getframe(1)
        while frame is not None:
            site = f"{frame.f_globals.get('__name__', '')[5:]}:{frame.f_code.co_qualname}"
            if frame.f_globals.get("__name__", "").startswith("ssds.") and site not in _cuts.SHARED:
                if kind in ("unlink", "rmdir") and site != "dispatcher.runner:Workspaces.remove":
                    return False  # ordinary removal of a temporary file is not an owned state transition
                refused = super().fails(kind, (site, name))
                if refused and kind == "write" and self.watch is not None and (
                        site.startswith(("dispatcher.journal:Journal.", "dispatcher.leases:Leases.")) or
                        site in ("cli:Composition.boundary", "cli:Composition._record_ref")):
                    # H4's audit uses a writable open as a proxy for the line write. In the write-refused
                    # form the actual open took place, but it left no complete line.
                    opened = next(i for i in reversed(range(len(self.watch.seen)))
                                  if self.watch.seen[i].kind == "open" and self.watch.seen[i].site == site)
                    del self.watch.seen[opened]
                return refused
            frame = frame.f_back
        return False

    def syscall(self, kind, real):
        call = super().syscall(kind, real)

        def regular(value, *args, **kwargs):
            # Pipes and the fixture driver's report are outside the durable command.
            if kind in {"write", "fsync", "ftruncate"} and not os.readlink(f"/proc/self/fd/{value}").startswith("/"):
                return real(value, *args, **kwargs)
            return call(value, *args, **kwargs)

        return regular

    def git(self, real):
        def run(argv, *args, **kwargs):
            verb = _cuts.git_verb(argv) if isinstance(argv, (tuple, list)) else None
            if verb:
                repo = next((Path(argv[i + 1]) for i, arg in enumerate(argv[:-1])
                             if arg in ("-C", "--git-dir")), None)
                if repo is not None and self.owns(repo):
                    command = argv.index(verb)
                    if verb == "hash-object" and self.already_stored(real, repo, argv[:command], kwargs):
                        return real(argv, *args, **kwargs)
                    if self.fails("git", verb):
                        env = dict(kwargs.get("env", os.environ))
                        env["PATH"] = f"{self.wrapper}:{env['PATH']}"
                        env["SSDS_TEST_GIT_DISK_MODE"] = "error"
                        start = len(self.watch.seen) if self.watch is not None else 0
                        answer = real(argv, *args, **{**kwargs, "env": env, "check": False})
                        self.git_results.append(answer)
                        if answer.returncode and self.watch is not None:
                            del self.watch.seen[start:]
                        if kwargs.get("check"):
                            answer.check_returncode()
                        return answer
            return real(argv, *args, **kwargs)
        return run

    @contextlib.contextmanager
    def installed(self):
        # Sandbox.execute writes its input with a buffered file rather than os.write.
        fdopen = os.fdopen

        @contextlib.contextmanager
        def limited(handle, fd):
            with h9.file_limit(os.fstat(fd).st_size), handle:
                yield handle

        def opened(fd, mode="r", *args, **kwargs):
            handle = fdopen(fd, mode, *args, **kwargs)
            if mode == "wb":
                path = self.path(fd)
                if path.name == "input.json" and self.owns(path) and self.fails("write", path.name):
                    return limited(handle, fd)
            return handle

        with super().installed(), mock.patch.object(os, "fdopen", opened):
            yield


class StorageSweep(h9.DiskFixture):
    """Run H4c's scenarios with ENOSPC or a file limit at a specific real storage call."""

    owners = ()
    only = frozenset()

    def trial(self, run, cut=None, persistent=False):
        def body(say, wait):
            disk = Disk((self.root,), self.wrapper, cut, persistent=persistent)
            watch = _cuts._Watch(self.root, None, lambda: None)
            sys.addaudithook(watch)
            disk.watch = watch
            stdout, stderr = io.StringIO(), io.StringIO()
            error = ""
            try:
                with disk.installed(), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    answer = run()
                    if disk.faults and isinstance(answer, str):
                        error = answer
            except subprocess.CalledProcessError as exc:
                detail = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else exc.stderr
                error = f"{type(exc).__name__}: {exc}: {detail}"
            except Exception as exc:
                error = f"{type(exc).__name__}: {exc}"
            watch.on = False
            say(json.dumps([disk.sites, disk.faults, watch.seen, error, stdout.getvalue(), stderr.getvalue(),
                            [result.returncode for result in disk.git_results]]))

        child = Child(self, body)
        answer = json.loads(child.hear())
        self.assertEqual(child.wait(), 0)
        return answer

    def candidates(self, sites):
        for index, (kind, (owner, name)) in enumerate(sites):
            if (kind in STORAGE or kind == "git") and (not self.only or kind in self.only):
                if owner.startswith(self.owners):
                    yield index, kind, owner, name

    def sweep(self, run, rows, finished, after, how="kill", change=None):
        self.assertIsNone(change)
        # Keep H4c's independent count check and its hand-written outcome for a whole operation.
        if rows is None:
            self.begun = self.copy()
        else:
            self.whole(run, rows, finished)
            self.restore()
        sites, faults, _, error, out, err, _ = self.trial(run)
        self.assertEqual((faults, error), ([], ""), out + err)
        finished()
        targets = list(self.candidates(sites))
        self.assertTrue(targets)
        print(f"{type(self).__name__}.{self._testMethodName}: {len(targets)} storage cuts, two forms",
              file=sys.stderr)
        for index, kind, owner, name in targets:
            for persistent in (False, True):
                with self.subTest(write=index, kind=kind, owner=owner, file=name, persistent=persistent):
                    self.restore()
                    attempted, refused, effects, message, out, err, git = self.trial(run, index, persistent)
                    self.assertEqual(attempted[:index + 1], sites[:index + 1])
                    self.assertTrue(refused)
                    self.assertEqual(refused[0], sites[index])
                    self.assertEqual(refused, attempted[index:] if persistent else [sites[index]])
                    self.assertEqual(len(git), sum(call == "git" for call, _ in refused))
                    for status in git:
                        self.assertNotEqual(status, 0)
                    done = [_cuts._effect(effect) for effect in effects]
                    # Disk oracles come before assertions on the command's report.
                    after(done)
                    self.assert_report(kind, owner, name, persistent, done, message, out, err)

    def assert_report(self, kind, owner, name, persistent, effects, message, out, err):
        self.assertNotIn("Traceback", out + err)
        self.assertEqual(out, "")
        diagnostic = message or err
        # H9g's disk and restart oracles also run at these diagnostic limits: Git may omit the storage cause,
        # Admission refuses when quorum is missing, and SD-370 covers visible post-link state at process death.
        if owner == "admission.engine:Admission._distribute":
            if "appended but not yet held by a witness quorum" in diagnostic:
                self.assertRegex(diagnostic,
                                 r"^AdmissionHalted: entry \d+ is appended but not yet held by a witness quorum")
                return
            if (kind, name) == ("fsync", "demo") and not persistent and not diagnostic:
                self.assertTrue(h4c.wrote(effects, "Admission._distribute", "os.link"))
                return
        if (kind, name) == ("git", "update-ref"):
            self.assertRegex(diagnostic, CAUSE + r"|not a valid ref|couldn't write")
            return
        self.assertRegex(diagnostic, CAUSE)


class PartialWitness(h9.DiskFixture, h4b1.Entry):
    """H4R1. Keep one checkpoint, then refuse storage through the end of the command."""

    def check_partial(self, model):
        ledger = self.of(model)
        send = self.request_to(ledger)
        holder_ids = self.ids(ledger, "a")
        self.whole(send, self.rows(model), lambda: self.standing(ledger, [], 1, holder_ids, 1))
        self.restore()
        discovery = Disk((self.root,), self.wrapper)
        with discovery.installed():
            send()
        links = [i for i, (kind, (site, _)) in enumerate(discovery.sites)
                 if kind == "link" and site == "admission.engine:Admission._distribute"]
        self.assertGreaterEqual(len(links), 2)
        cut = links[1]
        self.restore()
        disk = Disk((self.root,), self.wrapper, cut, persistent=True)
        with disk.installed(), self.assertRaises(AdmissionHalted) as refusal:
            send()
        self.assertEqual(disk.faults[0], discovery.sites[cut])
        self.assertEqual(disk.faults, disk.sites[cut:])
        ref = ledger.repository / ledger_ref(ledger.name)
        stored = h4b1.entered(ledger.repository, ref.read_text().strip())
        mark = ledger.home.root / "state" / ledger.name / "high-water.json"
        self.assertEqual(mark.read_bytes(), self.kept_at(ledger.key, ledger.name, 0, ledger.first)["high-water.json"])
        expected = self.kept_at(ledger.key, ledger.name, 1, stored)
        checkpoint = f"000000000001-{stored.digest[7:]}.json"
        holdings = {}
        for witness, directory in ledger.folders.items():
            folder = directory / ledger.name
            self.assertFalse((folder / "RETIREMENT").exists())
            for file in folder.glob("000000000001-*.json"):
                self.assertEqual(file.name, checkpoint)
                self.assertEqual(file.read_bytes(), expected[checkpoint])
                holdings[witness.id] = file.read_bytes()
        self.assertEqual(list(holdings), holder_ids[:1])
        self.assertLess(len(holdings), h4b1.SHAPE[model][1])
        self.assertEqual(h4b1.git(ledger.repository, "rev-parse", stored.commit + "^1"), ledger.first.commit)
        self.assertEqual({key: json.loads(stored.data)[key] for key in self.sent}, self.sent)
        self.assertEqual(self.verdict(ledger), ("UNQUALIFIED", None, None))
        ledger.admission().held_head()
        self.assertEqual(self.verdict(ledger), ("QUALIFIED", 1, None))
        self.assertEqual(ref.read_text().strip(), stored.commit)
        self.assertEqual(mark.read_bytes(), expected["high-water.json"])
        for directory in ledger.folders.values():
            held = directory / ledger.name / checkpoint
            self.assertEqual(held.read_bytes(), expected[checkpoint])
        saved = {file: file.read_bytes() for directory in ledger.folders.values()
                 for file in (directory / ledger.name).glob("*.json")}
        result = send()
        self.assertEqual((result.decision, result.position, result.appended), ("ACCEPT", 1, False))
        self.assertEqual(ref.read_text().strip(), stored.commit)
        self.assertEqual(mark.read_bytes(), expected["high-water.json"])
        self.assertEqual({file: file.read_bytes() for directory in ledger.folders.values()
                          for file in (directory / ledger.name).glob("*.json")}, saved)
        self.assertRegex(str(refusal.exception), r"appended but not yet held by a witness quorum")

    def test_team(self):
        self.check_partial("TEAM")

    def test_hardened(self):
        self.check_partial("HARDENED")


class Integration(StorageSweep, h4c.Integration):
    """C1 materialization, C2 retention, C3 CAS. C4 is the uninterrupted run's stored swap."""

    owners = ("admission.publish:Publisher.materialize", "admission.publish:Publisher.compare_and_swap",
              "ledger.append:import_commits")

    def sweep(self, run, rows, finished, after, how="kill", change=None):
        def whole_and_start():
            finished()
            target = self.ref()
            fresh = self.incarnation()
            fresh.held_head()
            fresh.admit(self.human_request())
            self.assertEqual(self.ref(), target)
            self.replay({self.position: "PUBLISHED", self.position + 1: "PENDING"})
            replayed = fresh.admit(self.requested)
            self.assertEqual((replayed.position, replayed.appended), (self.position, False))

        super().sweep(run, rows, whole_and_start, after, how, change)


class Fence(StorageSweep, h4c.Fence):
    """C5's fence effect and its swap, alongside C1 and C2."""

    owners = (*Integration.owners, *APPEND)


class Issue(StorageSweep, h4c.Issue):
    """D2 intent, issued, handed and abandoned."""

    owners = ("dispatcher.journal:Journal.",)


class Journals(StorageSweep, h4c.JournalCuts):
    """D3 close and D11 acquire/release. D1 belongs to H9b."""

    test_line = None
    owners = ("dispatcher.journal:Journal.", "dispatcher.leases:Leases.")


class Transitions(StorageSweep, h4c.ServeTransitions):
    """D4 suspend and resume in the fixture pass."""

    owners = ("dispatcher.journal:Journal.",)


class Handoff(StorageSweep, h4c.Handoff):
    """D9 workspace and binding."""

    test_failed_materialization_removes_its_workspace = None
    owners = ("dispatcher.runner:Workspaces.materialize", "dispatcher.runner:_write",
              "dispatcher.collection:Collector.handoff")


class Collection(StorageSweep, h4c.Collection):
    """D10 offer, completion, admission and finish."""

    owners = ("admission.publish:Publisher.materialize", "dispatcher.collection:Collector.collect",
              "dispatcher.journal:Journal.finished", *APPEND)


class Envelope(StorageSweep, h4c.GitEnvelope):
    """D12 task envelope and create-once ref."""

    owners = ("interface.envelope:publish",)


class Rerun(StorageSweep, h4c.RerunWriter):
    """D12 rerun objects and isolated ref."""

    owners = ("dispatcher.effects:IntegrationCommitWriter.write",)


class Workspaces(StorageSweep, h4b1.Workspaces):
    """B8 byte writes and syncs beyond H4b-1 Workspaces.test_*_and_the_storage_is_full."""

    test_a_request = None
    test_a_recovery = None
    owners = ("cli:Composition.prepare", "cli:Composition._private_preparation")
    only = frozenset({"write", "fsync"})


class OptionalRecovery(StorageSweep, h4b1.Recoveries):
    """B8: the three optional files that H4b-1 tests under a kill only."""

    owners = Workspaces.owners
    only = frozenset({"open", "write", "fsync", "link"})

    def candidates(self, sites):
        for cut in super().candidates(sites):
            if any(name in cut[-1] for name in ("source.json", "scope.json", "approver.json")):
                yield cut


class Logs(StorageSweep, h4b1.Logs):
    """B9 byte writes and syncs beyond H4b-1 Logs.test_both_logs (clean and torn)."""

    owners = ("cli:Composition.boundary", "cli:Composition._record_ref")
    only = frozenset({"write", "fsync"})

    def logged(self, file, write, first, torn, line, how):
        path = self.state / file
        final = first + json.dumps(line, sort_keys=True).encode() + b"\n"
        path.write_bytes(first + torn)
        path.chmod(0o600)

        def after(done):
            stored = path.read_bytes()
            self.assertIn(stored, (first, first + torn, final))
            if stored != final:
                write()
            self.stood(done, {path: final})

        rows = {"B9": 5 if torn else 4}
        finished = lambda: self.stood([], {path: final})
        if how == "kill":
            self.whole(write, rows, finished)
        else:
            self.sweep(write, rows, finished, after)

    def observe(self):
        # _record_ref returns a refusal for the CLI to report.
        return self.composition._record_ref(self.composition.observed("main", rebind=True)[1])


class ServeDecision(StorageSweep, _cuts.Sweeps, h4c.ServeDecision):
    """D4 finish and D5 integrating send/replay with the exact journal request."""

    # D5 owns the request and decision lines. Sections C3 and C5 govern pending publication.
    owners = ("dispatcher.journal:Journal.",)

    def _fixture(self):
        return list(self.root.iterdir())

    def test_the_task_stays_open_while_publication_waits(self):
        self.review()
        request, base = self.expected_request(), self.head()
        rid = request_id(request)
        previous = self.entries()[-1].commit
        journal = self.journal()
        admission = self.composed()
        admission.publisher.before_swap = pause
        with self.assertRaises(Paused):
            self.serve(admission).run()
        entry = self.entries()[-1]
        self.assertEqual(h4b1.git(self.ledger, "rev-parse", entry.commit + "^1"), previous)
        saved = entry.entry["admission"]
        self.assertEqual((saved["request_id"], saved["decision"]), (rid, "ACCEPT"))
        self.assertEqual(self.classes()[entry.position], "PENDING")
        self.assertEqual(self.ref(), base)
        self.assertEqual(journal.entries()[-1], {"kind": "REQUEST", "request_id": rid, "request": request})

        fresh = self.serve(self.incarnation())
        with mock.patch.object(fresh, "submit", wraps=fresh.submit) as sent:
            waiting = fresh.run()
            self.assertIn("waiting", waiting.recovered[0])
            self.assertIsNone(waiting.submitted)
            self.assertEqual(journal.undecided(), [request])
            self.assertEqual((self.entries()[-1].commit, self.ref()), (entry.commit, base))
            open_while_waiting = self.open_ids()

            self.now += WAIT
            resumed = fresh.run()
            self.assertEqual(resumed.recovered, [{"request_id": rid, "task_id": self.t, "decision": "ACCEPT"}])
            self.assertIsNone(resumed.submitted)
            self.assertEqual(journal.undecided(), [])
            self.assertEqual([canonical_json(args[0]) for args, _ in sent.call_args_list],
                             [canonical_json(request)] * 2)
        self.assert_fence(entry.position + 1, entry.position, base)
        self.assertEqual([e.commit for e in self.entries()[entry.position:-1]], [entry.commit])
        self.assertIn(self.t, open_while_waiting, "F73 keeps the task open until Admission returns its outcome")
        self.assertEqual(journal.entries()[-2:], [{"kind": "DECIDED", "request_id": rid},
                                                   {"kind": "FINISHED", "task_id": self.t}])

    def test_decision_and_finish(self):
        self.review()
        self.composed()
        j = self.journal().path
        request = self.expected_request()
        rid = request_id(request)
        reviewed = self.issued[-1].envelope["task_id"]
        prefix = h4c.journal_lines(j)
        review_finished = {"kind": "FINISHED", "task_id": reviewed}
        requested = {"kind": "REQUEST", "request": request, "request_id": rid}
        decided = {"kind": "DECIDED", "request_id": rid}
        finished = {"kind": "FINISHED", "task_id": self.t}
        final = [review_finished, requested, decided, finished]
        ref = self.ledger / ledger_ref("demo")
        previous = ref.read_text().strip()

        def raw():
            rows = h4c.journal_lines(j)
            self.assertEqual(rows[:len(prefix)], prefix)
            tail = rows[len(prefix):]
            self.assertEqual(tail, final[:len(tail)])
            tip = ref.read_text().strip()
            if tip != previous:
                self.assertEqual(h4b1.git(self.ledger, "rev-parse", tip + "^1"), previous)
                self.assertEqual(json.loads(h4b1.entered(self.ledger, tip).data)["admission"]["request_id"], rid)
                self.assertIn(requested, tail)
            if decided in tail:
                self.assertNotEqual(tip, previous)
            return tail, tip

        def run():
            self.serve(self.incarnation()).run()

        def whole():
            tail, tip = raw()
            self.assertEqual(tail, final)
            self.assertNotEqual(tip, previous)

        def recover(_):
            tail, tip = raw()
            fresh = self.serve(self.incarnation())
            sent = []
            original = fresh.submit

            def send(body):
                sent.append(body)
                return original(body)

            fresh.submit = send
            fresh.run()
            whole()
            self.assertEqual(sent, [] if decided in tail else [request])
            if tip != previous:
                self.assertEqual(ref.read_text().strip(), tip)
            end = (j.read_bytes(), ref.read_bytes())
            run()
            self.assertEqual((j.read_bytes(), ref.read_bytes()), end)

        # This scenario covers the pass's two FINISHED writes, including the one after DECIDED.
        self.sweep(run, None, whole, recover)


class ExecutionSweep(StorageSweep):
    """D5–D7. Reopen the on-disk attempt, request and artifact before recovery."""

    owners = ("dispatcher.journal:Journal.", "dispatcher.runner:Workspaces.materialize",
              "dispatcher.runner:_write", "dispatcher.runner:Sandbox._out", "dispatcher.runner:Sandbox.execute",
              "dispatcher.realize:Executor._keep", "dispatcher.effects:IntegrationCommitWriter.write",
              "dispatcher.runner:Workspaces.remove")

    def sweep_run(self, order, rows, kind, output, raw_result, expected_files):
        ex = self.make(output)
        path = ex.journal.path
        prefix = h4c.journal_lines(path)
        repo = self.home.ledger_repository("demo")
        ref = repo / ledger_ref("demo")
        previous = ref.read_text().strip()
        root = self.home.root / "runs" / "demo"

        def run():
            self.run_one(self.make(output))

        def records():
            tip = ref.read_text().strip()
            if tip == previous:
                return []
            self.assertEqual(h4b1.git(repo, "rev-parse", tip + "^1"), previous)
            body = json.loads(h4b1.entered(repo, tip).data)
            self.assertEqual(body["admission"]["decision"], "ACCEPT")
            (record,) = body["records"]
            self.assertEqual(record["kind"], kind)
            return [record]

        def workspace_dirs():
            return {item.name: item for item in root.iterdir() if item.name != "artifacts"} if root.exists() else {}

        def journal():
            lines = h4c.journal_lines(path)
            self.assertEqual(lines[:len(prefix)], prefix)
            return lines[len(prefix):]

        def artifact(record, content):
            if content is None:
                self.assertEqual(record["refs"], [])
            else:
                (link,) = record["refs"]
                file = ex.home.path(ex.home.artifact_parts("demo", link["digest"]))
                self.assertEqual((file.stat().st_mode & 0o777, file.read_bytes()), (0o600, content))

        def whole():
            self.assertEqual([line["kind"] for line in journal()], [name for name, _ in order])
            (record,) = records()
            self.assertEqual(raw_result(record), self.normal)
            artifact(record, self.artifact)
            self.assertEqual(workspace_dirs(), {})

        def recover(_):
            before = journal()
            kinds = [line["kind"] for line in before]
            self.assertEqual(len(set(kinds)), len(kinds))
            self.assertLessEqual(set(kinds), {name for name, _ in order})
            intent = next((line for line in before if line["kind"] == self.intent), None)
            pending = next((line["request"] for line in before if line["kind"] == "REQUEST"), None)
            existing = records()
            if existing:
                self.assertIsNotNone(pending)
                self.assertEqual(existing, pending["records"])
            started = next((line["workspace"] for line in before if line["kind"] == "EXEC_STARTED"), None)
            surviving = None
            leftovers = {}
            for name, directory in workspace_dirs().items():
                if name == started:
                    output_file = directory / "out" / "outputs.json"
                    if output_file.exists():
                        surviving = output_file.read_bytes()
                        self.assertEqual(surviving, output)
                    files = h4c.workspace_files(directory / "tree")
                    self.assertLessEqual(files.keys(), expected_files.keys())
                    for name, (mode, data) in files.items():
                        expected_mode, expected_data = expected_files[name]
                        self.assertIn(mode, {0o600, expected_mode})
                        self.assertIn(data, (b"", expected_data))
                else:
                    leftovers[name] = directory
                    self.assertEqual(list(directory.iterdir()), [])

            fresh = self.make(output)
            send = fresh.submit
            resent = []

            def submit(request):
                resent.append(request)
                return send(request)

            fresh.submit = submit
            fresh.recover()
            self.assertEqual(workspace_dirs(), leftovers)
            end = records()
            if pending is not None:
                self.assertEqual(resent, [] if "DECIDED" in kinds else [pending])
                self.assertEqual(end, pending["records"])
                (record,) = end
                self.assertEqual(raw_result(record), self.normal)
                artifact(record, self.artifact)
            elif intent is not None and self.crashed is not None:
                (record,) = end
                self.assertEqual(raw_result(record), self.crashed)
                self.assertEqual(record["provenance"]["run"], intent["run_id"])
                artifact(record, surviving)
            else:
                self.assertEqual(end, [])
            final = journal()
            self.assertEqual(final[:len(before)], before)
            self.assertEqual(sum(line["kind"] == "ATTEMPT" for line in final), int("ATTEMPT" in kinds))
            self.assertEqual(sum(line["kind"] == "EXEC_ENDED" for line in final), int(intent is not None))
            self.assert_budget(kinds, final)

            if not before:
                run()
                whole()
            else:
                # The original attempt is resolved by recovery. Repeating recovery must do no extra work.
                state = path.read_bytes(), ref.read_bytes()
                self.assertEqual(self.make(output).recover(), [])
                self.assertEqual((path.read_bytes(), ref.read_bytes()), state)

        self.sweep(run, rows, whole, recover)


class Realization(ExecutionSweep, h4c.Realization):
    """D6 whole realization, its journal, workspace and retained output."""


class Check(ExecutionSweep, h4c.Check):
    """D7 whole check, including its scratch merge writer and the buffered input."""
