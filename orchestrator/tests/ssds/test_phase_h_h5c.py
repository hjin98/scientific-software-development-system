"""Operator incident drills and caller checks for Phase H §3.11, on private fixture ledgers."""

from __future__ import annotations

import errno
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from typer.testing import CliRunner

from ssds import cli
from ssds.admission import engine
from ssds.admission.genesis import AdmissionHome
from ssds.admission.request import AdmissionHalted, EntryInvalid, request_id, request_message
from ssds.admission.ruleset import LifecycleRefused, digest as policy_digest
from ssds.content.git import read_tree
from ssds.derivation import History, State, trust_roots
from ssds.dispatcher import Journal
from ssds.ledger import qualification
from ssds.ledger.append import append_entry
from ssds.ledger.read import human_key_id, ledger_ref, read_chain, with_id

from . import test_gate_lift_l8l_admission as collection, test_gate_lift_l9e as dispatcher
from . import test_phase_f_step8e as task_views, test_phase_f_step9f_ii_iii as runner
from ._cuts import Sweeps
from ._fixtures import commit, entry, git, human_key, init_repo, record, sshsig
from .test_phase_f_step10c import availability
from .test_phase_h_h1b import Fixture, Ledger, SHAPE
from .test_phase_h_h3b import Stores, bare
from .test_phase_h_h4b2 import PlainNames
from . import test_phase_h_h2b as halts
from .test_gate_lift_l7c import Publishing
from .test_gate_lift_l9h_adoption import AdoptionFixture
from .test_phase_h_h5a import IncidentFiles, snapshot
from .test_phase_h_h5b import invoke, prepared
from .test_shadow_genesis_script import MANIFEST, RELEASE_STATE, SCRIPT


def sign_file(message, key, namespace):
    subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", namespace, str(message)],
                   check=True, capture_output=True, stdin=subprocess.DEVNULL, timeout=30)


class Commands:
    def command(self, led, *args):
        with mock.patch.object(cli, "ssds_home", return_value=led.home.root):
            return CliRunner().invoke(cli.app, [*args, "--ledger", led.name, "--repository", str(self.product)])

    def cli_result(self, result, code=0):
        self.assertEqual(result.exit_code, code, result.output or repr(result.exception))
        return json.loads(result.stdout)

    def incident(self, led, *args, home=None):
        return invoke(home or self.home, "incident", led.name, *args)

    def signed_incident(self, led, action, *args, key=None, home=None):
        key, home = key or self.private, home or self.home
        actor = human_key_id(key.with_suffix(".pub").read_text())
        directory = prepared(self, self.incident(led, action, "--actor", actor, *args, home=home))
        sign_file(directory / "request-message.txt", key, "ssds-incident")
        return directory

    def opening(self, led, exposed):
        directory = self.signed_incident(led, "open", "--exposed", exposed)
        result = self.cli_result(self.incident(led, "--admit", str(directory)))
        self.assertEqual(result["admitted"], "OPEN")
        self.assertEqual(self.cli_result(self.incident(led, "show"))["message"], "an incident is open")
        return directory, result["digest"]

    def signed_lifecycle(self, led, kind, fields=None, *, key=None, successor=None):
        key = key or self.private
        actor = human_key_id(key.with_suffix(".pub").read_text())
        args = ["--actor", actor]
        if successor is not None:
            args += ["--successor", successor]
        else:
            path = self.root / "fields.json"
            path.write_text(json.dumps(fields))
            args += ["--observed-ref", "main", "--fields", str(path)]
        directory = prepared(self, self.command(led, "admission", "lifecycle", kind, *args))
        sign_file(directory / "request-message.txt", key, "ssds")
        return directory

    def start(self, led):
        return self.command(led, "admission", "serve", "--observed-ref", "main")

    def prepared_submit(self, led, note="fixture observation", key=None):
        key = key or self.private
        path = self.root / "records.json"
        body = {**availability(), "target": {"digest": "sha256:" + hashlib.sha256(note.encode()).hexdigest()}}
        path.write_text(json.dumps([body]))
        actor = human_key_id(key.with_suffix(".pub").read_text())
        directory = prepared(self, self.command(led, "submit", "--prepare", str(path), "--actor", actor))
        sign_file(directory / "request-message.txt", key, "ssds")
        return directory

    def operator_submit(self, led, directory):
        return self.command(led, "submit", "--observed-ref", "main", "--admit", str(directory))

    def state_bytes(self, led):
        return snapshot(self.home, led.name, *led.folders.values())

    def halted(self, led, directory, why="a security incident is open"):
        before = self.state_bytes(led)
        preparation = {path.name: path.read_bytes() for path in directory.iterdir()}
        report = self.cli_result(self.operator_submit(led, directory), 1)
        self.assertIn(why, report["refused"])
        self.assertNotIn("decision", report)
        self.assertEqual(self.state_bytes(led), before)
        self.assertEqual({path.name: path.read_bytes() for path in directory.iterdir()}, preparation)

    def signed_request(self, directory):
        body = json.loads((directory / "request.json").read_bytes())
        signature = (directory / "request-message.txt.sig").read_text()
        binding = {"human": {"actor": body["records"][0]["actor"], "signature": signature}}
        return {**body, "binding": binding}

    def decided_once(self, led, directory):
        rid = request_id(self.signed_request(directory))
        first = self.cli_result(self.operator_submit(led, directory))
        self.assertEqual((first["decision"], first["request_id"], first["appended"]), ("ACCEPT", rid, True))
        after = self.state_bytes(led)
        again = self.cli_result(self.operator_submit(led, directory))
        self.assertEqual((again["decision"], again["request_id"], again["position"], again["appended"]),
                         ("ACCEPT", rid, first["position"], False))
        self.assertEqual(self.state_bytes(led), after)

    def retain_fixture_object(self, led):
        data = b'{"fixture":"retained incident object"}'
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        head = led.chain().entries[-1]
        registration = led.register()
        signature = sshsig(self.private, led.admission().lifecycle_message(registration))
        registration = with_id({**registration, "provenance": {
            "approval": {"actor": self.human(), "signature": signature}}})
        led.hold(append_entry(led.repository, entry(
            led.name, head.position + 1, head.digest, led.key, lifecycle=registration, obs=self.baseline),
            led.key, head.commit, {digest: data}))
        self.assertIn(digest, led.chain().entries[-1].objects)
        return digest

class Drills(Commands, PlainNames, Fixture):
    def test_rotated_with_notice_and_without(self):
        for named in (True, False):
            with self.subTest(notice=named):
                led = self.ledger()
                if named:
                    objects = [self.retain_fixture_object(led)]
                else:
                    objects = []
                waiting = self.prepared_submit(led)
                exposed = objects[0] if named else "fixture service credential"
                _, opening = self.opening(led, exposed)
                self.halted(led, waiting)
                options = []
                if named:
                    notice = self.signed_lifecycle(led, "REDACTION_NOTICE", {"objects": [exposed]})
                    report = self.cli_result(self.command(led, "admission", "lifecycle", "--admit", str(notice)))
                    self.assertEqual(report["admitted"], "REDACTION_NOTICE")
                    options = ["--record", str(report["position"])]
                    self.halted(led, waiting)
                directory = self.signed_incident(led, "close", "--opening", opening, "--outcome", "ROTATED",
                                                 "--account", "fixture inventory and retention review complete", *options)
                self.halted(led, waiting)
                before = self.state_bytes(led)
                self.assertIsNone(self.cli_result(self.incident(led, "--admit", str(directory)))["incident"])
                self.assertEqual(self.state_bytes(led), before)
                self.assertTrue((self.home.incident_directory(led.name) / (opening + ".json")).is_file())
                self.decided_once(led, waiting)

    def test_error_ends_at_signed_intake_and_submit_stays_retryable(self):
        led = self.ledger()
        waiting = self.prepared_submit(led)
        _, opening = self.opening(led, "incorrect fixture report")
        directory = self.signed_incident(led, "close", "--opening", opening, "--outcome", "ERROR",
                                         "--account", "the reported value was public fixture text")
        self.halted(led, waiting)
        before = self.state_bytes(led)
        self.assertIsNone(self.cli_result(self.incident(led, "--admit", str(directory)))["incident"])
        self.assertEqual(self.state_bytes(led), before)
        self.decided_once(led, waiting)

    def test_second_host_and_the_lapsed_closing_follow_the_same_opening(self):
        led = self.ledger()
        other, public = human_key(self.root, "replacement")
        next_actor = human_key_id(public)
        registration = self.signed_lifecycle(led, "KEY_LIFECYCLE", {
            "action": "REGISTER", "key": {"role": "HUMAN", "id": next_actor, "public_key": public},
        })
        self.cli_result(self.command(led, "admission", "lifecycle", "--admit", str(registration)))
        mirror = AdmissionHome(self.root / "mirror")
        replica = mirror.ledger_repository(led.name)
        shutil.copytree(led.repository, replica)
        prep = self.signed_incident(led, "open", "--exposed", "incorrect fixture report")
        opening = self.cli_result(self.incident(led, "--admit", str(prep)))["digest"]
        self.assertEqual(self.cli_result(self.incident(led, "--admit", str(prep), home=mirror))["digest"], opening)
        self.assertEqual(self.cli_result(self.incident(led, "show", home=mirror))["message"], "an incident is open")
        close = self.signed_incident(led, "close", "--opening", opening, "--outcome", "ERROR",
                                     "--account", "nothing was exposed")
        digest = self.cli_result(self.incident(led, "--admit", str(close)))["digest"]
        path = self.home.incident_directory(led.name) / (digest + ".json")
        copy = mirror.incident_directory(led.name) / path.name
        shutil.copy2(path, copy)
        self.assertIsNone(self.cli_result(self.incident(led, "show", home=mirror)))

        compromise = self.signed_lifecycle(led, "KEY_LIFECYCLE", {
            "action": "COMPROMISED", "from_position": 1,
            "key": {"role": "HUMAN", "id": self.human(), "public_key": self.public},
        }, key=other)
        self.cli_result(self.command(led, "admission", "lifecycle", "--admit", str(compromise)))
        ref = ledger_ref(led.name)
        git(replica, "fetch", "--quiet", str(led.repository), f"{ref}:{ref}")
        reopened = self.cli_result(self.incident(led, "show", home=mirror))
        self.assertIsNotNone(reopened)
        self.assertEqual(reopened["message"], "an incident is open")
        self.assertEqual({file["digest"] for file in reopened["files"]}, {opening, digest})
        self.assertEqual(copy.with_suffix(".lapsed").read_bytes(), b"")

        renewed = self.signed_incident(led, "close", "--opening", opening, "--replaces", digest, "--outcome", "ERROR",
                                       "--account", "nothing was exposed", key=other)
        body = json.loads((renewed / "body.json").read_bytes())
        self.assertEqual(body["replaces"], [digest])
        self.assertIsNone(self.cli_result(self.incident(led, "--admit", str(renewed)))["incident"])

    def make_successor(self, cls, repo, baseline):
        private, public = human_key(self.root, "fresh-human")
        n, quorum, reads, faults = SHAPE[cls]
        paths = [self.root / f"fresh-witness-{i}" for i in range(n)]
        for path in paths:
            if cls == "LOCAL_TRUST":
                (path / "fresh").mkdir(parents=True)
            else:
                bare(path)
        specification = self.root / "witnesses.json"
        specification.write_text(json.dumps({
            "class": cls, "N": n, "q_a": quorum, "r": reads, "f": faults,
            "witnesses": [{"id": f"w{i}", "kind": "FILE" if cls == "LOCAL_TRUST" else "GIT", "location": str(path)}
                          for i, path in enumerate(paths)],
        }))

        def genesis(*args):
            result = subprocess.run([sys.executable, str(SCRIPT), "--repository", str(repo), "--ledger-id", "fresh",
                                     *args], env={**os.environ, "SSDS_HOME": str(self.home.root)},
                                    capture_output=True, text=True, timeout=30, check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return result.stdout

        output = genesis("prepare", "--baseline", baseline, "--public-key", str(private.with_suffix(".pub")),
                         "--witnesses", str(specification))
        message = Path(re.search(r"approval message:\s+(\S+)", output).group(1))
        sign_file(message, private, "ssds")
        self.assertIn("QUALIFIED", genesis("admit", "--signature", str(message) + ".sig"))
        return private, public

    def retirement(self, cls, history=False):
        if cls != "LOCAL_TRUST":
            self.Ledger = Stores
        product_files = {".ssds/manifest.toml": MANIFEST,
                         "PROTOCOL-RELEASE-STATE.yaml": RELEASE_STATE.replace("9.9.9", "7.2.1"),
                         "source/roles/a.md": "# A\n", "source/README.md": "# Source\n",
                         "manual.md": "# Manual\n", "orchestrator/src/tool.py": "import os\n"}
        for name, value in product_files.items():
            path = self.product / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value)
        self.baseline = commit(self.product, "configure the genesis fixture")
        if history:
            (self.product / "exposed.txt").write_text("harmless fixture value")
            old = commit(self.product, "exposure in main")
            (self.product / "exposed.txt").unlink()
            commit(self.product, "remove value from checkout")
            self.baseline = git(self.product, "rev-parse", "main")
            self.assertEqual(git(self.product, "show", f"{old}:exposed.txt"), "harmless fixture value")
        led = self.ledger(cls)
        self.retain_fixture_object(led)
        self.decided_once(led, self.prepared_submit(led, "old ledger record"))
        waiting = self.prepared_submit(led, "undecided old request")
        _, opening = self.opening(led, "main history" if history else "fixture value in retained object")
        led.append()
        self.assertIsNotNone(led.read().provisional)
        self.cli_result(self.start(led))
        settled = self.cli_result(self.command(led, "status"))
        self.assertIsNone(settled["provisional"])
        self.assertEqual(settled["head"]["position"], len(led.chain().entries) - 1)
        self.halted(led, waiting)
        mirror = AdmissionHome(self.root / "stale-mirror")
        shutil.copytree(led.repository, mirror.ledger_repository(led.name))
        repo = self.product
        if history:
            repo = init_repo(self.root / "new-product")
            for name in (".ssds", "src", "source", "orchestrator"):
                shutil.copytree(self.product / name, repo / name)
            for name in ("guide.md", "manual.md", "PROTOCOL-RELEASE-STATE.yaml"):
                shutil.copy2(self.product / name, repo / name)
            baseline = commit(repo, "fresh product")
            self.assertEqual(git(repo, "rev-list", "main"), baseline)
            self.assertNotEqual(baseline, self.baseline)
            self.assertEqual(git(repo, "log", "--format=%H", "--all", "--", "exposed.txt"), "")
        else:
            baseline = self.baseline
        self.assertFalse(led.statements())
        key, public = self.make_successor(cls, repo, baseline)
        fresh = self.home.ledger_repository("fresh")
        successor = read_chain(fresh, "fresh")
        previous = led.chain()
        self.assertEqual(len(successor.entries), 1)
        new, = successor.entries
        self.assertEqual(set(trust_roots(successor.entries).humans), {human_key_id(public)})
        old_humans = {human for i in range(len(previous.entries))
                      for human in trust_roots(previous.entries[:i + 1]).humans}
        self.assertFalse(old_humans & set(trust_roots(successor.entries).humans))
        self.assertEqual(new.entry["records"], [])
        self.assertEqual(set(new.objects), {new.entry["lifecycle"]["ruleset"][field]
                                           for field in ("policy", "analyzers")})
        self.assertFalse(set(new.objects) & {digest for old in previous.entries for digest in old.objects})
        old_records = State(History(previous, self.trees)).records
        self.assertTrue(any(fact.record["kind"] == "AVAILABILITY" for fact in old_records.values()))
        fresh_records = State(History(successor, lambda oid: read_tree(repo, oid))).records
        self.assertFalse(old_records.keys() & fresh_records.keys())
        self.assertTrue(all(fact.record["kind"] == "GENESIS" for fact in fresh_records.values()))
        self.assertEqual(new.lifecycle["kind"], "GENESIS")
        self.assertFalse(led.statements())
        self.assertEqual(led.chain().entries[-1].digest, previous.entries[-1].digest)

        retirement = self.signed_lifecycle(led, "LINEAGE_RETIREMENT", successor="fresh")
        allowed = led.model["q_a"] - 1
        real = engine.write_retirement
        stores = set()

        def stop_before_quorum(witness, statement):
            if witness.root not in stores and len(stores) >= allowed:
                raise OSError(errno.EIO, "fixture retirement write interrupted")
            real(witness, statement)
            stores.add(witness.root)

        with mock.patch.object(engine, "write_retirement", stop_before_quorum):
            report = self.cli_result(self.command(led, "admission", "lifecycle", "--admit", str(retirement)))
            self.assertIs(report["retirement_at_quorum"], False)
            self.assertEqual(len(led.statements()), allowed)
            self.assertIsNotNone(report["incident"])
            self.halted(led, waiting, "q_a")
        self.assertEqual(read_chain(fresh, "fresh").entries, successor.entries)
        allowed = led.model["q_a"]
        with mock.patch.object(engine, "write_retirement", stop_before_quorum):
            self.assertIn("RETIRED", self.cli_result(self.start(led), 1)["refused"])
        self.assertEqual(len(led.statements()), led.model["q_a"])
        self.assertIsNone(self.cli_result(self.command(led, "status"), 1)["incident"])
        self.assertEqual(cli.qualified(cli.HomeAccess(mirror, led.name))[-1].state, "RETIRED")
        self.halted(led, waiting, "RETIRED")

        document = self.root / "private-inventory"
        document.write_text("Inventory: fixture ledger, mirror, witnesses and backups.\n"
                            "Retention: keep digests privately. Old evidence, judgments and checkpoints are lost "
                            "with any authorized purge. Copies outside our control may survive.\n")
        document.chmod(0o600)
        digest = "sha256:" + hashlib.sha256(document.read_bytes()).hexdigest()
        directory = self.signed_incident(led, "close", "--opening", opening, "--outcome", "RETIRED",
                                         "--record", str(report["position"]), "--document", str(document))
        body = json.loads((directory / "body.json").read_bytes())
        self.assertEqual(body["document"], digest)
        self.assertEqual(document.stat().st_mode & 0o777, 0o600)
        closing = self.cli_result(self.incident(led, "--admit", str(directory)))
        self.assertIsNone(closing["incident"])
        self.assertEqual(read_chain(fresh, "fresh").entries, successor.entries)
        self.halted(led, waiting, "RETIRED")
        # The drill stops before requesting any purge. The old repo, mirror, and evidence remain present.
        self.assertTrue(led.repository.exists())
        self.assertTrue(mirror.ledger_repository(led.name).exists())
        self.assertTrue((self.home.incident_directory(led.name) / (closing["digest"] + ".json")).exists())
        fresh_request_ledger = SimpleNamespace(name="fresh", home=self.home, folders=dict(enumerate(
            sorted(self.root.glob("fresh-witness-*")))))
        with mock.patch.object(self, "product", repo):
            self.decided_once(fresh_request_ledger, self.prepared_submit(fresh_request_ledger, key=key))

    def test_retired_local_trust(self):
        self.retirement("LOCAL_TRUST")

    def test_retired_team(self):
        self.retirement("TEAM")

    def test_retired_hardened_with_main_history(self):
        self.retirement("HARDENED", history=True)


class Callers(Commands, Sweeps):
    def demo(self):
        return SimpleNamespace(name="demo", home=self.home, folders={})

    def close_error(self, led, opening):
        directory = self.signed_incident(led, "close", "--opening", opening, "--outcome", "ERROR",
                                         "--account", "the reported value was public fixture text")
        self.assertIsNone(self.cli_result(self.incident(led, "--admit", str(directory)))["incident"])

    def retire_for_test(self, led):
        key, public = human_key(self.root, "caller-fresh")
        with mock.patch.multiple(self, private=key, public=public):
            successor = Ledger(self, "LOCAL_TRUST", "caller-successor")
        directory = self.signed_lifecycle(led, "LINEAGE_RETIREMENT", successor=successor.name)
        result = self.cli_result(self.command(led, "admission", "lifecycle", "--admit", str(directory)))
        self.assertIs(result["retirement_at_quorum"], True)

    def recorded(self, led, rid):
        return [e for e in read_chain(self.home.ledger_repository(led.name), led.name).entries
                if (e.entry["admission"] or {}).get("request_id") == rid]


class Queue(Callers, Fixture):
    def test_process_keeps_same_request_until_close_or_retirement(self):
        led = self.ledger()
        command = self.prepared_submit(led)
        request = self.signed_request(command)
        rid = request_id(request)
        _, opening = self.opening(led, "fixture exposure")
        admission = led.admission()
        admission.submit(request)
        self.assertEqual([request_id(r) for r in admission.queue], [rid])
        before = self.state_bytes(led)
        with self.assertRaisesRegex(AdmissionHalted, "this request is not decided"):
            admission.process(self.baseline)
        self.assertEqual(self.state_bytes(led), before)
        self.assertEqual([request_id(r) for r in admission.queue], [rid])
        self.assertFalse(self.recorded(led, rid))
        with self.on_a_copy():
            self.retire_for_test(led)
            before = self.state_bytes(led)
            with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
                admission.process(self.baseline)
            self.assertEqual(self.state_bytes(led), before)
            self.assertEqual([request_id(r) for r in admission.queue], [rid])
            self.assertFalse(self.recorded(led, rid))
        self.close_error(led, opening)
        decision, = admission.process(self.baseline)
        self.assertEqual((decision.request_id, decision.decision), (rid, "ACCEPT"))
        self.assertEqual(admission.process(self.baseline), [])
        self.assertEqual(len(self.recorded(led, rid)), 1)


class DispatcherRecovery(Callers, dispatcher.Pass):
    def test_recovery_retains_journaled_integration(self):
        led = self.demo()
        self.review()
        journal = self.journal()
        request = self.expected_request()
        rid = journal.submitted(request)
        _, opening = self.opening(led, "fixture exposure")
        before = self.state_bytes(led)
        with self.assertRaisesRegex(AdmissionHalted, "this request is not decided"):
            self.serve().run()
        self.assertEqual(self.state_bytes(led), before)
        self.assertEqual(journal.undecided(), [request])
        self.assertFalse(self.recorded(led, rid))
        with self.on_a_copy():
            self.retire_for_test(led)
            before = self.state_bytes(led)
            with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
                self.serve().run()
            self.assertEqual(self.state_bytes(led), before)
            self.assertEqual(journal.undecided(), [request])
            self.assertFalse(self.recorded(led, rid))
        self.close_error(led, opening)
        recovery = self.serve().run()
        self.assertEqual(recovery.recovered, [{"request_id": rid, "task_id": self.t, "decision": "ACCEPT"}])
        self.assertNotIn(self.t, self.open_ids())
        self.assertEqual(self.serve().run().recovered, [])
        self.assertEqual(len(self.recorded(led, rid)), 1)


class RunnerResult(Callers, runner.Fixture):
    def test_a_runner_result_waits_in_the_journal(self):
        led = self.demo()
        _, opening = self.opening(led, "fixture exposure")
        ex = self.executor(runner.GOOD)
        support = self.derive()
        item, = [r for r in ex.runs(support) if r.obligation.kind == "REALIZE"]
        before = self.state_bytes(led)
        with self.assertRaisesRegex(AdmissionHalted, "this request is not decided"):
            ex.run(support, item)
        self.assertEqual(self.state_bytes(led)[:2], before[:2])
        pending = ex.journal.undecided()
        self.assertEqual(len(pending), 1)
        request, = pending
        rid = request_id(request)
        self.assertEqual([r["kind"] for r in request["records"]], ["REALIZATION"])
        self.assertFalse(self.recorded(led, rid))
        before = self.state_bytes(led)
        with self.assertRaisesRegex(AdmissionHalted, "this request is not decided"):
            self.executor().recover()
        self.assertEqual(self.state_bytes(led), before)
        with self.on_a_copy():
            self.retire_for_test(led)
            before = self.state_bytes(led)
            with self.assertRaisesRegex(AdmissionHalted, "RETIRED"):
                self.executor().recover()
            self.assertEqual(self.state_bytes(led), before)
            self.assertEqual(ex.journal.undecided(), [request])
            self.assertFalse(self.recorded(led, rid))
        self.close_error(led, opening)
        decision, = self.executor().recover()
        self.assertEqual((decision.request_id, decision.decision), (rid, "ACCEPT"))
        self.assertEqual(self.executor().recover(), [])
        self.assertEqual(len(self.recorded(led, rid)), 1)


class Collection(Callers, collection.DispatcherCollection):
    # The H5c row exercises a single retained collection through the same fixture composition.
    test_serve_handoff_and_collection_with_signed_candidate = None
    test_second_dispatcher_offer_for_a_collected_task_is_refused = None
    test_two_dispatcher_offers_for_one_task_in_one_request_are_refused = None
    test_lost_completion_record_reuses_the_ledger_collection = None
    test_handoff_after_a_later_entry_binds_the_issue_position = None
    test_serve_collection_uses_original_issue_base_after_branch_moves = None
    test_serve_collection_refuses_a_different_branch_and_keeps_the_task_open = None
    test_serve_collection_refuses_the_governed_repository = None
    test_signed_handoff_uses_the_exact_admitted_result_candidate_and_retries = None
    test_collection_without_candidate_uses_issued_base_and_cold_replay = None
    test_same_obligation_keeps_collected_author_and_lineage = None

    def test_the_real_collection_keeps_its_signed_offer(self):
        led = self.demo()
        issued, _, result = self.collected_candidate_task(collect=False)
        task_id = issued.envelope["task_id"]
        operation = ("--collect-result", result["id"])
        _, opening = self.opening(led, "fixture exposure")
        before = self.state_bytes(led)
        report = self.dispatcher_cli(*operation, status=1)
        self.assertIn("this request is not decided", report["refused"])
        self.assertEqual(self.state_bytes(led), before)
        journal = Journal(self.home, led.name)
        self.assertIn(task_id, {entry["task_id"] for entry in journal.open_tasks()})
        saved, = (self.home.root / "state" / led.name / "offer-completion").glob("*.json")
        content = saved.read_bytes()
        rid = request_id(json.loads(content)["request"])
        self.assertFalse(self.recorded(led, rid))
        with self.on_a_copy():
            self.retire_for_test(led)
            before = self.state_bytes(led)
            report = self.dispatcher_cli(*operation, status=1)
            self.assertIn("RETIRED", report["refused"])
            self.assertEqual(self.state_bytes(led), before)
            self.assertEqual(saved.read_bytes(), content)
            self.assertFalse(self.recorded(led, rid))
        self.close_error(led, opening)
        first = self.dispatcher_cli(*operation)["decision"]
        self.assertEqual((first["request_id"], first["decision"], first["appended"]), (rid, "ACCEPT", True))
        self.assertEqual(saved.read_bytes(), content)
        again = self.dispatcher_cli(*operation)["decision"]
        self.assertEqual((again["request_id"], again["position"], again["appended"]), (rid, first["position"], False))
        self.assertEqual(len(self.recorded(led, rid)), 1)
        self.assertNotIn(task_id, {entry["task_id"] for entry in journal.open_tasks()})


class ReadAndRecover(Callers, IncidentFiles, halts.Halts):
    def assert_state_preserved(self, led, state, request):
        held = self.cli_result(self.command(led, "status"), 1)
        self.assertEqual(held["qualification"], state)
        before = self.state_bytes(led)
        opening = self.signed_incident(led, "open", "--at", "0", "--exposed", "fixture exposure")
        result = self.cli_result(self.incident(led, "--admit", str(opening)))
        self.assertEqual(result["incident"]["message"], "an incident is open")
        self.assertEqual(self.state_bytes(led), before)
        self.halted(led, request, state)

    def test_opening_preserves_each_noncurrent_state_and_its_recovery(self):
        for state in ("UNQUALIFIED", "ROLLBACK", "FORK", "INTEGRITY_HALT"):
            with self.subTest(state=state):
                self.Ledger = Stores if state == "FORK" else Ledger
                led = self.ledger("TEAM" if state == "FORK" else "LOCAL_TRUST")
                request = self.prepared_submit(led)
                led.read()
                if state == "UNQUALIFIED":
                    led.silence("a0")
                    self.assert_state_preserved(led, state, request)
                    led.answer("a0")
                    self.cli_result(self.start(led))
                elif state == "ROLLBACK":
                    self.grown(led)
                    led.rewind()
                    self.assert_state_preserved(led, state, request)
                    self.recover(led, "LEDGER_LOSS")
                elif state == "FORK":
                    _, _, source = self.forked(led, ["a0"], ["a1", "a2"])
                    self.assert_state_preserved(led, state, request)
                    self.recover(led, "FORK_RESOLUTION", source)
                else:
                    kept = self.grown(led)
                    self.fault(led, None, "a0")
                    self.assert_state_preserved(led, state, request)
                    self.recover(led, "LEDGER_LOSS", head=kept.commit)
                self.assertEqual(self.cli_result(self.command(led, "status"))["qualification"], "QUALIFIED")
                self.halted(led, request)

    def test_seen_lapse_survives_loss_and_a_later_failed_mark_write(self):
        led = self.ledger()
        other, public = human_key(self.root, "loss-closer")
        actor = human_key_id(public)
        registration = self.signed_lifecycle(led, "KEY_LIFECYCLE", {
            "action": "REGISTER", "key": {"role": "HUMAN", "id": actor, "public_key": public},
        })
        self.cli_result(self.command(led, "admission", "lifecycle", "--admit", str(registration)))
        _, opening = self.opening(led, "incorrect fixture report")
        self.close_error(led, opening)
        incident_dir = self.directory(led.name)
        old, = [p for p in incident_dir.glob("*.json") if p.stem != opening]
        comp = self.signed_lifecycle(led, "KEY_LIFECYCLE", {
            "action": "COMPROMISED", "from_position": 1,
            "key": {"role": "HUMAN", "id": self.human(), "public_key": self.public},
        }, key=other)
        self.cli_result(self.command(led, "admission", "lifecycle", "--admit", str(comp)))
        mark = old.with_suffix(".lapsed")
        inode = mark.stat().st_ino
        led.rewind()
        admission = led.admission()
        recovery = admission.prepare_recovery("LEDGER_LOSS", actor)
        admission.admit_lifecycle(recovery.record, sshsig(other, recovery.message), None,
                                  objects={} if recovery.scope is None else {"scope": recovery.scope})
        self.assertEqual(self.opened(led), {opening, old.stem})
        self.assertEqual(mark.read_bytes(), b"")
        new = self.write(led, close=opening, actor=actor, private=other, outcome="RETIRED")
        later = incident_dir / (new + ".lapsed")
        before = self.state_bytes(led)
        real = qualification.publish_private

        def fail(path, data):
            real(path, data)
            if path == later:
                raise OSError(errno.EIO, "fixture lapse sync failed")

        with mock.patch.object(qualification, "publish_private", fail):
            result = self.cli_result(self.incident(led, "show"), 1)
        self.assertIn("fixture lapse sync failed", result["refused"])
        self.assertEqual(self.state_bytes(led), before)
        self.assertEqual((mark.read_bytes(), mark.stat().st_ino), (b"", inode))
        self.assertFalse(later.exists())
        self.assertEqual(self.opened(led), {opening, old.stem, new})

    def test_unreadable_file_halts_until_a_good_copy_replaces_it(self):
        led = self.ledger()
        pending = self.prepared_submit(led)
        # The host has a good signed closing in its backup, but the installed copy cannot be read.
        _, opening = self.opening(led, "incorrect fixture report")
        self.close_error(led, opening)
        saved, = [p for p in self.directory(led.name).glob("*.json") if p.stem != opening]
        copy = saved.read_bytes()
        backup = self.root / "saved-closing"
        backup.write_bytes(copy)
        saved.chmod(0)
        real = qualification.read_whole

        def unreadable(path, bound):
            if path == saved and path.stat().st_mode & 0o777 == 0:
                raise PermissionError(errno.EACCES, "fixture unreadable")
            return real(path, bound)

        with mock.patch.object(qualification, "read_whole", unreadable):
            shown = self.cli_result(self.incident(led, "show"))
            self.assertIn({"digest": None, "reason": "incident file cannot be read"}, shown["files"])
            self.halted(led, pending)
            backup.chmod(0o600)
            backup.replace(saved)
            self.assertIsNone(self.cli_result(self.incident(led, "show")))
        self.decided_once(led, pending)


class Decisions(Callers, Publishing):
    def test_a_standalone_challenge_decides_once_after_closing(self):
        led = self.demo()
        admission = self.composed()
        challenged, = admission.admit(self.human_request()).admitted
        rec = record("CHALLENGE", target={"record": challenged}, actor=self.human(),
                     fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"})
        request = self.request([rec], base_position=len(self.entries()) - 1, base_commit=self.baseline)
        request["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(request))}}
        rid = request_id(request)
        _, opening = self.opening(led, "fixture exposure")
        before = self.state_bytes(led)
        with self.assertRaisesRegex(AdmissionHalted, "this request is not decided"):
            admission.admit(request)
        self.assertEqual(self.state_bytes(led), before)
        self.assertFalse(self.recorded(led, rid))
        self.close_error(led, opening)
        decision = admission.admit(request)
        self.assertEqual((decision.decision, decision.request_id, decision.admitted), ("ACCEPT", rid, (rec["id"],)))
        self.assertFalse(admission.admit(request).appended)
        self.assertEqual(len(self.recorded(led, rid)), 1)


class Adoption(Callers, AdoptionFixture):
    def test_a_refused_ruleset_adoption_preserves_the_signed_attempt_identity(self):
        led = self.demo()
        data = b"schema = 1\nx = ["
        rec = self.adoption(data)
        signature = sshsig(self.private, self.admission.lifecycle_message(rec))
        anchor = self.admission.chain().entries[-1]
        rid = request_id({"record": rec, "signature": signature, "ledger_id": "demo",
                          "base_position": anchor.position, "head": anchor.digest, "obs": self.baseline})
        _, opening = self.opening(led, "fixture exposure")
        before = self.state_bytes(led)

        def attempt():
            return self.admission.admit_lifecycle(rec, signature, self.baseline, objects={policy_digest(data): data})

        with self.assertRaisesRegex(AdmissionHalted, "this request is not decided"):
            attempt()
        self.assertEqual(self.state_bytes(led), before)
        self.assertFalse(self.recorded(led, rid))
        self.close_error(led, opening)
        with self.assertRaises(LifecycleRefused) as result:
            attempt()
        self.assertEqual(result.exception.code, "SCHEMA_POLICY")
        refusal, = self.recorded(led, rid)
        self.assertEqual((refusal.position, refusal.entry["admission"]["decision"]),
                         (result.exception.position, "REJECT"))
        before = self.state_bytes(led)
        with self.assertRaisesRegex(EntryInvalid, "verifying approval"):
            attempt()
        self.assertEqual(self.state_bytes(led), before)
        self.assertEqual(len(self.recorded(led, rid)), 1)



class TaskViews(Callers, task_views.Fixture):
    issued = task_views.TaskBound.issued
    session = task_views.TaskBound.session

    def test_task_views_keep_their_answers_and_issued_brief(self):
        led = self.demo()
        task, envelope = self.issued()
        journal = Journal(self.home, led.name)

        def answers():
            session = self.session()
            return [session.open_task(task.task_id, journal),
                    session.read_task(task.task_id, "guide.md", journal),
                    session.changed_since_basis(task.task_id, journal)]

        before = answers()
        self.opening(led, "fixture exposure")
        after = answers()
        for clean, active in zip(before, after, strict=True):
            self.assertIsNone(clean.pop("incident"))
            shown = active.pop("incident")
            self.assertIsNotNone(shown, active["query"])
            self.assertEqual(shown["message"], "an incident is open")
            self.assertEqual(active, clean)
        self.assertEqual(after[0]["answer"]["digest"], envelope.envelope["brief"])
