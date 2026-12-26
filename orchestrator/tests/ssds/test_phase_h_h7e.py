"""Phase H H7R5: malformed input is refused at its door or recorded by Admission."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from ssds import cli
from ssds.admission.request import BoundaryRefused, request_id, request_message, shadow_boundary
from ssds.content import read_tree
from ssds.core.api.v1 import canonical_json
from ssds.derivation import structural
from ssds.dispatcher import runner
from ssds.interface import envelope, mcp
from ssds.ledger import qualification
from ssds.ledger.qualification import HomeRefused
from ssds.ledger.read import with_id
from ssds.ledger.schema import submits, transformation_id

from . import test_admission_requests as requests
from . import test_gate_lift_l5c as frames
from . import test_phase_f_step9f_ii_ii as sandbox
from . import test_phase_h_h1c as recovery
from . import test_phase_h_h1d2 as scopes
from . import test_phase_h_h6 as git_cases
from ._fixtures import git, sshsig
from .test_phase_h_h7a import files

WIRE_BYTES = 48 << 20
DIGEST = "sha256:" + "1" * 64


def nested(depth: int, leaf: bytes = b"0") -> bytes:
    return b"[" * depth + leaf + b"]" * depth


def stacked(depth: int, value):
    """Lists deeper than Python's own printing, comparing and JSON reading go."""

    for _ in range(depth):
        value = [value]
    return value


def wrapped(depth: int) -> bytes:
    return b'{"x":' + nested(depth - 1) + b'}'


def input_cases(wrap, bound: int):
    """The wire boundary is inclusive; semantic shape is judged after it."""

    for depth in (5000, 200000, 128, 129):
        yield str(depth), wrap(depth), depth == 128
    good = wrap(1) if wrap is not wrapped else b"{}"
    for size in (bound, bound + 1):
        yield str(size), good.ljust(size), size == bound


def at_stack(depth, function, *args):
    if depth:
        return at_stack(depth - 1, function, *args)
    return function(*args)


class Admission(requests.RequestFixture):
    def unsigned(self, **options):
        return self.request([], **options)

    def good_request(self, label, **options):
        rec = with_id({**requests.finding(note=label), "actor": self.human()})
        request = self.request([rec], base_position=len(self.entries()) - 1, **options)
        signature = sshsig(self.private, request_message(request))
        request["binding"] = {"human": {"actor": self.human(), "signature": signature}}
        return request

    def process(self, *inputs):
        for request in inputs:
            self.admission.submit(request)
        decisions = self.admission.process(self.baseline)
        self.assertEqual(len(decisions), len(inputs))
        self.assertEqual(self.admission.queue, [])
        return decisions

    def test_bad_objects_and_deltas_get_recorded_and_the_queue_continues(self):
        for label, raw, reason in (
            ("parser", b"[" * 200000, "SCHEMA_BOUND"),
            ("65", nested(65), "SCHEMA_BOUND"),
            ("64", nested(64), None),
            ("unencodable", b"\\ud800", "SCHEMA_OBJECT"),
        ):
            with self.subTest(case=label):
                digest = "sha256:" + hashlib.sha256(raw).hexdigest()
                text = "\ud800" if label == "unencodable" else raw.decode()
                # An unsigned invalid input reaches the same object owner as a signed one.
                objects = {digest: text}
                first = self.unsigned(objects=objects) if reason else self.good_request(label, objects=objects)
                second = self.good_request("after-" + label)
                # Submit the bad request with a report so the existing never-lost priority does not reorder the pair.
                if reason:
                    first["records"] = [requests.finding(note=label)]
                decided = self.process(first, second)
                self.assertEqual([d.request_id for d in decided], [request_id(first), request_id(second)])
                self.assertEqual([d.decision for d in decided], ["REJECT" if reason else "ACCEPT", "ACCEPT"])
                if reason:
                    self.assertIn(reason, decided[0].reasons)
                self.assertTrue(all(d.appended for d in decided))
                self.assertEqual(self.entries()[-2].entry["admission"]["request_id"], request_id(first))

        for depth in (500, 5000):
            with self.subTest(delta=depth):
                delta = {"value": json.loads(nested(depth))}
                first = self.request([requests.finding(note=str(depth))], adopted_deltas=[delta])
                second = self.good_request("after-" + str(depth))
                bad, good = self.process(first, second)
                self.assertEqual((bad.decision, bad.reasons, bad.appended), ("REJECT", ("SCHEMA_BOUND",), True))
                self.assertEqual((good.decision, good.appended), ("ACCEPT", True))

    def test_a_field_of_a_wrong_shape_gets_recorded_and_the_queue_continues(self):
        """Signed as sent, so that authentication passes and the checks behind it meet the shape."""

        cases = [(name, value) for name, values in (
            ("claims", (5, [[]], {"a": []}, "ab")), ("candidates", (5, [5], [[]], {"a": 1}, [5, 5])),
            ("records", (5, True, "ab", {"a": 1})), ("adopted_deltas", (5, [5])), ("objects", (5,)),
            ("base_position", ([],)), ("base_commit", ([],))) for value in values]
        for name, value in cases:
            with self.subTest(field=name, value=value):
                bad = {**self.good_request(f"{name} {value}"), name: value}
                bad["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(bad))}}
                decided = {d.request_id: d for d in self.process(bad, self.good_request(f"after {name} {value}"))}
                refused = decided.pop(request_id(bad))
                self.assertEqual((refused.decision, refused.appended), ("REJECT", True))
                self.assertIn("SCHEMA_REQUEST", refused.reasons)
                self.assertEqual([(d.decision, d.appended) for d in decided.values()], [("ACCEPT", True)])

    def test_an_adopted_change_of_a_wrong_shape_gets_recorded_and_the_queue_continues(self):
        sound = {"absorption": "sha256:" + "0" * 64, "key": ["ssds.manifest", "kind"], "value": 1}
        for change, reason in (
                ({"value": 1.5}, "SCHEMA_REQUEST"), ({"value": 10 ** 20}, "SCHEMA_REQUEST"),
                ({"value": "\ud800"}, "SCHEMA_REQUEST"), ({"key": [[], "kind"]}, "REF_ADOPTION"),
                ({"key": [{}, "kind"]}, "REF_ADOPTION"), ({"key": ["ssds.manifest", []]}, "REF_ADOPTION"),
                ({"absorption": []}, "REF_ADOPTION"), ({"value": [[]]}, "REF_ADOPTION"), ({"value": {"a": 1}}, "REF_ADOPTION"),
                ({"key": ["governed", "ignore"], "value": 5}, "REF_ADOPTION"),
                ({"key": ["governed", "ignore"], "value": [None]}, "REF_ADOPTION")):
            with self.subTest(change=ascii(change)):
                bad = self.good_request(ascii(change), adopted_deltas=[{**sound, **change}])
                refused, good = self.process(bad, self.good_request(f"after {ascii(change)}"))
                self.assertEqual((refused.decision, refused.appended), ("REJECT", True))
                self.assertIn(reason, refused.reasons)
                self.assertEqual((good.decision, good.appended), ("ACCEPT", True))

    def test_a_result_with_an_element_that_no_record_can_hold_gets_recorded(self):
        for value in (1.5, 10 ** 20, "\ud800"):
            with self.subTest(value=ascii(value)):
                target = {"task": "t-1", "base": self.baseline, "candidate": self.baseline, "transformation": DIGEST,
                          "adopts": [{"absorption": DIGEST, "key": ["guide", "kind"], "value": value}]}
                self.assertFalse(submits(target))
                bad = self.request([{**requests.finding(), "kind": "TASK_RESULT", "actor": self.human(), "target": target}],
                                   base_position=len(self.entries()) - 1)
                refused, good = self.process(bad, self.good_request(f"after {ascii(value)}"))
                self.assertEqual((refused.decision, refused.appended), ("REJECT", True))
                self.assertEqual((good.decision, good.appended), ("ACCEPT", True))

    def test_a_result_whose_binding_is_no_object_gets_recorded(self):
        for binding in ("x", 5, [[]]):
            with self.subTest(binding=binding):
                target = {"task": "t-1", "base": self.baseline, "candidate": self.baseline,
                          "transformation": transformation_id(self.baseline, self.baseline)}
                bad = self.request([{**requests.finding(), "kind": "TASK_RESULT", "actor": self.human(),
                                     "target": target, "binding": binding}],
                                   base_position=len(self.entries()) - 1)
                refused, good = self.process(bad, self.good_request(f"after {binding}"))
                self.assertEqual((refused.decision, refused.appended), ("REJECT", True))
                self.assertEqual((good.decision, good.appended), ("ACCEPT", True))

    def test_an_equal_value_that_no_record_can_hold_adopts_nothing(self):
        """``1.0 == True``: the element names the current value, and has no identity."""

        name, key = "sha256:" + "0" * 64, ("guide", "kind")
        state = SimpleNamespace(current_delta=lambda asked: (name, True) if asked == key else None)
        element = {"absorption": name, "key": list(key), "value": 1.0}
        self.assertTrue(structural.adopted_elements_ok(state, [element]))
        self.assertEqual(structural.adoption_codes(state, self.baseline, [element], {(name, key)}), {"REF_ADOPTION"})

    def test_an_actor_of_any_depth_is_no_runner_and_the_queue_continues(self):
        runner = {"kind": "REALIZATION", "actor": stacked(20000, 0)}
        bad, good = self.request([runner]), self.good_request("after-actor")
        decided = {d.request_id: d for d in self.process(bad, good)}
        self.assertEqual((decided[request_id(bad)].reasons, decided[request_id(bad)].appended), (("SCHEMA_BOUND",), True))
        self.assertEqual(decided[request_id(good)].decision, "ACCEPT")

    def test_priority_reorders_deep_requests_without_comparing_their_bodies(self):
        def deep(records, leaf):
            deltas = [{"value": stacked(20000, leaf)}]
            return {"adopted_deltas": deltas, **self.request(records, adopted_deltas=deltas)}

        ordinary = deep([], 0)
        report = deep([requests.finding()], 1)
        good = self.good_request("after-deep-pair")
        decided = self.process(ordinary, report, good)
        self.assertEqual([d.request_id for d in decided], list(map(request_id, (report, good, ordinary))))
        self.assertEqual([d.reasons for d in decided], [("SCHEMA_BOUND",), (), ("SCHEMA_BOUND",)])
        self.assertTrue(all(d.appended for d in decided))

    def test_odd_shadow_shapes_refuse_and_allow_the_next_request(self):
        self.admission.entry_policy = shadow_boundary
        deep = [{"absorption": json.loads(nested(5000)), "key": ["ssds.manifest", "kind"]} for _ in range(2)]
        absorb = {"kind": "INTAKE_DISPOSITION", "outcome": "ABSORB", "target": deep[0]}
        for label, bad in (("kind", {"records": [{"kind": []}]}), ("key", {"adopted_deltas": [{"key": [["a"], "b"]}]}),
                           ("deltas", {"adopted_deltas": 5}), ("delta", {"adopted_deltas": [5]}),
                           ("record", {"records": [5]}), ("records", {"records": 5}), ("candidates", {"candidates": 5}),
                           ("deep", {"records": [absorb], "adopted_deltas": [deep[1]]})):
            with self.subTest(bad=label):
                request, before = {**self.unsigned(), **bad}, files(self.root)
                with self.assertRaises(BoundaryRefused):
                    self.admission.submit(request)
                self.assertEqual(files(self.root), before)
                good, = self.process(self.good_request(label))
                self.assertEqual((good.decision, good.appended), ("ACCEPT", True))

    def test_identity_ignores_stack_and_sorts_keys_and_distinguishes_deep_leaves(self):
        for depth in (64, 128, 129, 500):
            body = {"z": 1, "a": json.loads(nested(depth - 1))}
            rid = request_id(body)
            with self.subTest(depth=depth):
                self.assertEqual(at_stack(700, request_id, body), rid)
                self.assertEqual(request_id(dict(reversed(list(body.items())))), rid)
                if depth <= 128:
                    self.assertEqual(rid, "sha256:" + hashlib.sha256(
                        b"ssds.request.v1" + canonical_json(body)).hexdigest())
        rids = []
        for leaf in (b"0", b"1"):
            body = self.unsigned(adopted_deltas=[{"value": json.loads(nested(5000, leaf))}])
            first, repeat = self.process(body, body)
            self.assertEqual((first.decision, first.reasons, first.appended), ("REJECT", ("SCHEMA_BOUND",), True))
            self.assertEqual((repeat.request_id, repeat.position, repeat.appended),
                             (first.request_id, first.position, False))
            rids.append(first.request_id)
        self.assertNotEqual(*rids)

    def test_sender_supplied_id_cannot_change_the_decision_in_either_order(self):
        def boundary(request):
            self.assertNotIn("request_id", request)
            return None

        self.admission.entry_policy = boundary
        for bad_first in (True, False):
            sound = self.good_request(str(bad_first))
            bad_id = {**sound, "request_id": json.loads(nested(500))}
            first, repeat = self.process(*(bad_id, sound) if bad_first else (sound, bad_id))
            self.assertEqual(first.request_id, request_id(sound))
            self.assertEqual((first.decision, first.reasons, first.appended), ("ACCEPT", (), True))
            self.assertEqual((repeat.request_id, repeat.position, repeat.appended),
                             (first.request_id, first.position, False))
        straight = self.admission.admit({**self.good_request("no queue"), "request_id": json.loads(nested(80))},
                                        self.baseline)  # as the CLI and the collector call it
        self.assertEqual((straight.decision, straight.reasons), ("ACCEPT", ()))
        body = self.unsigned(adopted_deltas=[{"value": json.loads(nested(5000))}])
        first, repeat = self.process({**body, "request_id": "one"}, {**body, "request_id": "two"})
        self.assertEqual((first.decision, first.reasons, first.appended), ("REJECT", ("SCHEMA_BOUND",), True))
        self.assertEqual((repeat.request_id, repeat.position, repeat.appended),
                         (first.request_id, first.position, False))


class RetainedObjects(unittest.TestCase):
    def test_a_previously_admitted_deep_object_is_withheld(self):
        from ssds.admission.request import retained_object_check
        from ssds.interface.render import GATE_UNCHECKED, gate_core_display

        data = nested(65)
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        entry = SimpleNamespace(objects={digest: data}, entry={"position": 1, "entry_kind": "ADMISSION"})
        self.assertEqual(retained_object_check([entry], digest), (data, None))
        state = SimpleNamespace(n=1, h=SimpleNamespace(chain=SimpleNamespace(entries=(entry,))))
        core = {"disclosures": {"rows": [{"source_record": digest, "source_slot": None, "source_entry": None,
                "asserter": "human:SHA256:x", "artifact_ref": {"store": "LEDGER", "digest": digest},
                "source_state": "RETAINED_UNTYPED"}]}}
        row, = gate_core_display(state, core)
        self.assertEqual((row["display"], row["check"], row["limitation"]), ("WITHHELD", None, GATE_UNCHECKED))
        self.assertNotIn("bytes", row)


class ExecutionTrees(frames.FrameFixture):
    def test_a_merge_commit_nobody_can_read_refuses_but_git_that_cannot_run_raises(self):
        """The one execution tree that nothing reads before: ``C'``, which a scratch holds and the product does not."""

        self.candidate()
        self.move({"other.txt": "moved\n"})
        ex, sent = self.executor(frames.GOOD, writer=self.scratch_writer()), []
        ex.submit = sent.append
        with contextlib.suppress(AttributeError):  # the run wants a decision; only its request is needed here
            ex.run(self.derive(), self.frame_item(ex))
        (request,) = sent
        merged = request["records"][0]["fields"]["execution"]["tree"]

        def product(commit):
            return read_tree(self.product, commit)

        def without_git(commit):
            with mock.patch.dict(os.environ, {"PATH": str(self.root)} if commit == merged else {}):
                return product(commit)

        def without_memory(commit):
            if commit == merged:
                raise HomeRefused("not enough memory")
            return product(commit)

        def admit(trees):
            self.admission.trees = trees
            fresh = {**request, "binding": None, "base_position": len(self.entries()) - 1}
            decision = self.admission.admit(self.runner.sign(fresh), self.head())
            self.assertTrue(decision.appended)
            return decision.decision, dict(decision.refused).get(request["records"][0]["id"])

        for trees, error in ((without_git, FileNotFoundError), (without_memory, HomeRefused)):
            before = len(self.entries())
            with self.subTest(trees=trees.__name__), self.assertRaises(error):
                admit(trees)
            self.assertEqual(len(self.entries()), before)
        with mock.patch.object(cli, "ssds_home", return_value=self.home.root):
            composition = cli.Composition("demo", self.product)
        self.addCleanup(composition.close)
        for trees in (product, composition.trees):
            with self.subTest(trees=trees.__qualname__):
                self.assertEqual(admit(trees), ("REJECT", ("REF_EXECUTION", "REF_TRANSFORMATION")))  # its frame's own
        self.assertEqual(admit(self.trees), ("ACCEPT", None), "control: with C' at hand")


class Fetch(git_cases.Repositories):
    def result_commit(self, scratch: Path, data: bytes, folder=False) -> str:
        oid = git(scratch, "hash-object", "-w", "--stdin", data=data)
        mode = "100644 blob"
        if folder:
            oid = git(scratch, "mktree", data=f"100644 blob {oid}\tmember\n".encode())
            mode = "040000 tree"
        tree = git(scratch, "mktree", data=f"{mode} {oid}\tresult.json\n".encode())
        return git(scratch, "commit-tree", tree, "-m", "result")

    def roundtrip(self, scratch, data, folder=False):
        tip = self.result_commit(scratch, data, folder)
        git(scratch, "update-ref", git_cases.RUN, tip)
        return envelope.fetch(scratch, self.product, git_cases.TASK)

    def test_fetch_checks_size_and_depth_before_returning_results(self):
        scratch = self.scratch()
        real = envelope._git
        for name, data, passes in input_cases(wrapped, WIRE_BYTES):
            with self.subTest(variant=name), mock.patch.object(envelope, "_git", wraps=real) as calls:
                result = self.roundtrip(scratch, data)
                self.assertEqual(result is not None, passes)
                reads = [call.args[1][:2] for call in calls.call_args_list if call.args[1][0] == "cat-file"]
                expected = [["cat-file", "-s"]]
                if len(data) <= WIRE_BYTES:
                    expected.append(["cat-file", "blob"])
                self.assertEqual(reads, expected)
            self.assertEqual(self.roundtrip(scratch, b'{"next":true}')["result"], {"next": True})

    def test_fetch_refuses_a_tree_and_uses_the_commit_it_sized(self):
        scratch = self.scratch()
        real = envelope._git
        with mock.patch.object(envelope, "_git", wraps=real) as calls:
            self.assertIsNone(self.roundtrip(scratch, b"{}", folder=True))
        reads = [call.args[1][:2] for call in calls.call_args_list if call.args[1][0] == "cat-file"]
        self.assertEqual(reads, [["cat-file", "-s"], ["cat-file", "blob"]])
        first = self.result_commit(scratch, b'{"outcome":"A"}')
        next_ = self.result_commit(scratch, b'{"outcome":"B"}')
        git(scratch, "update-ref", git_cases.RUN, first)

        def move(repo, args, *more, **options):
            found = real(repo, args, *more, **options)
            if args[:2] == ["cat-file", "-s"]:
                git(scratch, "update-ref", git_cases.RUN, next_)
            return found

        with mock.patch.object(envelope, "_git", move):
            self.assertEqual(envelope.fetch(scratch, self.product, git_cases.TASK),
                             {"commit": first, "result": {"outcome": "A"}})
        self.assertEqual(git(scratch, "rev-parse", git_cases.RUN), next_)

    def test_fetch_leaves_room_for_escaped_objects(self):
        from ssds.admission.checks import MAX_REQUEST_BYTES, measured_size

        scratch = self.scratch()
        # Canonical object text counts one escape per quote. The JSON wrapper must escape both bytes.
        texts = ['"' + '\\"' * n + '"' for n in range(499996, 500004)]
        objects = {"sha256:" + hashlib.sha256(text.encode()).hexdigest(): text for text in texts}
        request = {"objects": objects}
        data = json.dumps(request, separators=(",", ":")).encode()
        self.assertLess(measured_size(request), MAX_REQUEST_BYTES)
        self.assertGreater(len(data), MAX_REQUEST_BYTES)
        self.assertEqual(self.roundtrip(scratch, data)["result"], request)


class Mcp(unittest.TestCase):
    @staticmethod
    def ping(depth):
        return b'{"jsonrpc":"2.0","method":"ping","id":' + nested(depth - 1) + b'}'

    def test_mcp_bounds_lines_and_continues_including_a_deep_id(self):
        ping = self.ping(1)
        for name, data, passes in (*input_cases(self.ping, WIRE_BYTES), ("deep id", self.ping(201), False)):
            with self.subTest(variant=name):
                output = io.StringIO()
                with tempfile.TemporaryFile() as stream:
                    stream.write(data)
                    stream.write(b"\n" + ping + b"\n")
                    stream.seek(0)
                    mcp.serve(self.fail, stream, output)
                answer, after = map(json.loads, output.getvalue().splitlines())
                self.assertEqual(answer.get("error", {}).get("code"), None if passes else -32700)
                self.assertEqual(after, {"jsonrpc": "2.0", "id": 0, "result": {}})

    def test_a_hundred_mib_unterminated_pipe_line_stays_below_200_mb(self):
        script = """
import io, json, sys
from pathlib import Path
from ssds.interface.mcp import serve

def memory(field):
    return next(int(line.split()[1]) for line in Path("/proc/self/status").read_text().splitlines()
                if line.startswith(field + ":"))

answer = io.StringIO()
before = memory("VmRSS")
print("ready", flush=True)
serve(None, sys.stdin.buffer, answer)
print(json.dumps([json.loads(answer.getvalue()), memory("VmHWM") - before]))
"""
        with subprocess.Popen([sys.executable, "-c", script], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
            self.assertEqual(child.stdout.readline(), b"ready\n")
            chunk = b" " * (1 << 20)
            child.stdin.write(b"{}" + chunk[2:])
            for _ in range(99):
                child.stdin.write(chunk)
            child.stdin.close()
            answer, peak_kib = json.loads(child.stdout.readline())
            self.assertEqual(child.wait(), 0)
        self.assertEqual(answer["error"]["code"], -32700)
        self.assertLess(peak_kib * 1024, 200_000_000)


class Runner(unittest.TestCase):
    def setUp(self):
        sandbox.Executions.setUp(self)

    def test_outcome_uses_the_json_door_and_its_byte_bound(self):
        for name, data, passes in input_cases(wrapped, 1 << 20):
            with self.subTest(variant=name):
                outcome = sandbox.Executions.execute(self, outputs=data)
                self.assertEqual(outcome.incomplete, None if passes else "MALFORMED_OUTPUT")
                self.assertEqual(sandbox.Executions.execute(self, outputs=b"{}").outcome, {})

    def test_status_skips_deep_lines_and_never_reads_beyond_its_remaining_budget(self):
        for depth in (128, 129, 5000):
            with self.subTest(levels=depth), tempfile.TemporaryFile() as stream:
                stream.write(wrapped(depth) + b'\n{"child-pid":7}\n')
                stream.seek(0)
                status = runner._status(stream.fileno())
                self.assertEqual(status.get("child-pid"), 7)
                self.assertEqual("x" in status, depth == 128)
        with tempfile.TemporaryFile() as stream:
            bound = 1 << 16
            good = b'{"within":true}'.ljust(bound - 1) + b"\n"
            stream.write(good + b'{"too-far":true}\n')
            stream.seek(0)
            read = os.read

            def short_first(descriptor, size):
                return read(descriptor, min(size, 19)) if stream.tell() == 0 else read(descriptor, size)

            with mock.patch.object(runner.os, "read", short_first):
                self.assertEqual(runner._status(stream.fileno()), {"within": True})
            self.assertEqual(stream.tell(), bound)
            self.assertEqual(stream.read(), b'{"too-far":true}\n')

    def test_an_overlong_workspace_component_is_refused_and_removed(self):
        from ssds.content import Entry, Tree

        for path in ("a" * 1024, "a" * 1024 + "/file"):
            with self.subTest(parent="/" in path):
                old = list(self.ws.root.parent.parent.iterdir())
                with self.assertRaisesRegex(runner.MaterializeRefused, "name too long"):
                    self.workspaces.materialize("demo", Tree({path: Entry("100644", b"one")}))
                self.assertCountEqual(self.ws.root.parent.parent.iterdir(), old)


class CommandFiles(requests.RequestFixture):
    def command(self, *args, command="report"):
        from typer.testing import CliRunner

        with mock.patch.object(cli, "ssds_home", return_value=self.home.root):
            return CliRunner().invoke(cli.app, [command, "--ledger", "demo", "--repository", str(self.product),
                                                *map(str, args)])

    def test_prepare_and_adopt_inputs_pass_only_the_bounded_door(self):
        records, delta = self.root / "records.json", self.root / "delta.json"
        record = {k: v for k, v in requests.finding().items() if k not in ("id", "actor")}
        good = json.dumps([record]).encode()
        command = ["--prepare", records, "--actor", self.human()]
        for path, options, wrap, sound in (
            (records, command, nested, good),
            (delta, [*command, "--adopt", delta], wrapped, b"{}"),
        ):
            for name, data, passes in input_cases(wrap, WIRE_BYTES):
                with self.subTest(file=path.name, variant=name):
                    records.write_bytes(good)
                    if passes and len(data) == WIRE_BYTES:
                        data = sound.ljust(WIRE_BYTES)
                    path.write_bytes(data)
                    before = files(self.home.root)
                    result = self.command(*options)
                    if not passes:
                        self.assertEqual(files(self.home.root), before)
                    self.assertNotIsInstance(result.exception, (TypeError, RecursionError))
                    self.assertEqual("cannot read the request's input" not in result.output, passes, result.output)
                    records.write_bytes(good)
                    after = self.command(*command)
                    self.assertEqual(after.exit_code, 0, after.output)

    def test_records_of_a_wrong_shape_are_refused_at_the_door(self):
        records, link = self.root / "records.json", self.root / "link.json"
        link.symlink_to(records)
        record = {k: v for k, v in requests.finding().items() if k not in ("id", "actor")}
        before = files(self.home.root)
        for change in ({"kind": []}, {"kind": {}}, {"note": 1.5}, {"note": "\ud800"}, {"reason": [float("nan")]}):
            for command in ("report", "decide"):
                with self.subTest(command=command, change=str(change)):
                    records.write_text(json.dumps([{**record, **change}]))
                    result = self.command("--prepare", records, "--actor", self.human(), command=command)
                    self.assertEqual(result.exit_code, 1, result.output)
                    self.assertIn("refused", json.loads(result.output))
        records.write_text(json.dumps([record]))
        result = self.command("--prepare", link, "--actor", self.human())
        self.assertEqual(result.exit_code, 1, result.output)
        self.assertIn("a link, which is not followed", json.loads(result.output)["refused"])
        self.assertEqual(files(self.home.root), before)

    def test_a_prepared_request_of_a_wrong_shape_is_refused_at_the_door(self):
        directory = self.root / "prepared"
        directory.mkdir()
        record = {**requests.finding(), "actor": self.human()}
        before = files(self.home.root)
        for change in ({"kind": []}, {"kind": {}}, {"actor": []}, {"actor": {}}, {"note": 1.5}):
            with self.subTest(change=str(change)):
                (directory / "request.json").write_text(json.dumps({"records": [{**record, **change}]}))
                (directory / "request-message.txt.sig").write_text(sshsig(self.private, b"x"))
                result = self.command("--admit", directory, "--observed-ref", "main")
                self.assertEqual(result.exit_code, 1, result.output)
                self.assertIn("refused", json.loads(result.output))
        self.assertEqual(files(self.home.root), before)

    def test_an_oversized_file_is_never_read_whole(self):
        path, taken = self.root / "records.json", []
        with path.open("wb") as stream:
            stream.truncate(2 * WIRE_BYTES)
        inode, read = path.stat().st_ino, os.read

        def counted(descriptor, size):
            data = read(descriptor, size)
            if os.fstat(descriptor).st_ino == inode:
                taken.append(len(data))
            return data

        with mock.patch.object(qualification.os, "read", counted):
            refusal = self.command("--prepare", path, "--actor", self.human())
        self.assertEqual(refusal.exit_code, 1, refusal.output)
        self.assertIn("larger than", refusal.output)
        self.assertLessEqual(sum(taken), WIRE_BYTES + (1 << 16))

    def test_signed_request_and_signature_inputs_are_bounded(self):
        directory = self.root / "prepared"
        directory.mkdir()
        body, signature = directory / "request.json", directory / "request-message.txt.sig"
        command = ("--admit", directory, "--observed-ref", "main")
        record = {k: v for k, v in requests.finding().items() if k not in ("id", "actor")}
        file = self.root / "records.json"
        file.write_text(json.dumps([record]))
        result = self.command("--prepare", file, "--actor", self.human())
        self.assertEqual(result.exit_code, 0, result.output)
        prepared = Path(result.output.split("prepared in ")[1].splitlines()[0])
        original = (prepared / body.name).read_bytes()
        signed = sshsig(self.private, (prepared / "request-message.txt").read_bytes()).encode()
        for name, data, passes in input_cases(wrapped, WIRE_BYTES):
            with self.subTest(file=body.name, variant=name):
                if passes and len(data) == WIRE_BYTES:
                    data = original.ljust(WIRE_BYTES)
                body.write_bytes(data)
                signature.write_bytes(signed)
                result = self.command(*command)
                self.assertEqual("cannot read the prepared request" not in result.output, passes, result.output)
                self.assertNotIsInstance(result.exception, (TypeError, RecursionError))
        for size in (WIRE_BYTES, WIRE_BYTES + 1):
            with self.subTest(file=signature.name, size=size):
                body.write_bytes(original)
                signature.write_bytes(signed.ljust(size))
                result = self.command(*command)
                self.assertEqual(result.exit_code, int(size > WIRE_BYTES), result.output)
        signature.write_bytes(signed)
        self.assertEqual(self.command(*command).exit_code, 0)


class RecoveryFiles(scopes.Homes):
    run_command = recovery.Commands.run_command
    signed_in = recovery.Commands.signed_in

    def recover(self, led, directory, code=0):
        return json.loads(self.run_command(led, "recover", "--admit", directory, code=code))

    def held(self, led):
        return led.ref, files(led.home.root / "keys", *led.folders.values())

    def prepare(self, named=False):
        led = self.ledger()
        if named:
            _, _, source = self.forked(led, [])
            kind, options = recovery.RESOLUTION, ("--from", source)
        else:
            led.read()
            led.stray("a0")
            kind, options = recovery.LOSS, ()
        directory = self.signed_in(self.run_command(led, "recover", kind, "--actor", self.human(), *options))
        return led, directory

    def test_recovery_judges_before_attempting_to_show_a_report(self):
        for condition in ("prepared", "oversize", "cut", "FIFO", "missing", "record FIFO", "edited"):
            with self.subTest(condition=condition):
                led, directory = self.prepare()
                report, before = directory / "report.json", self.held(led)
                if condition == "oversize":
                    with report.open("wb") as handle:
                        handle.truncate(WIRE_BYTES + 1)
                elif condition == "cut":
                    report.write_bytes(b'{"rules":')
                elif condition == "edited":
                    report.write_bytes(b'{"edited":true}')
                elif condition in ("FIFO", "missing"):
                    report.unlink()
                    if condition == "FIFO":
                        os.mkfifo(report)
                elif condition == "record FIFO":
                    record = directory / "record.json"
                    record.unlink()
                    os.mkfifo(record)
                report_reads = []
                real = cli.read_whole

                def watch(path, bound):
                    if path == report:
                        report_reads.append(led.ref)
                    return real(path, bound)

                fifo = condition in ("FIFO", "record FIFO")
                with mock.patch.object(cli, "read_whole", watch):
                    result = self.recover(led, directory, code=int(fifo))
                if fifo:
                    self.assertIn("is neither a file nor a directory", result["refused"])
                    self.assertEqual((report_reads, self.held(led)), ([], before))
                else:
                    self.assertNotEqual(led.ref, before[0])
                    self.assertEqual(report_reads, [led.ref])
                    self.assertEqual(result["admitted"], recovery.LOSS)
                    if condition == "prepared":
                        self.assertNotIn("showing_changed", result)
                    elif condition == "edited":
                        self.assertEqual(result["prepared_on"], {"edited": True})
                        self.assertIn("showing_changed", result)
                        self.assertNotEqual(result["judged_on"], result["prepared_on"])
                    else:
                        self.assertIn("cannot be shown", result["prepared_on"])
                        self.assertIn({"oversize": "larger", "cut": "Expecting",
                                       "missing": "No such file"}[condition], result["prepared_on"])
                    self.assertEqual(led.state(), "QUALIFIED")

    def test_witness_file_has_its_own_bounded_door(self):
        led = self.ledger()
        led.read()
        led.stray("a0")
        witnesses = self.root / "witnesses.json"
        args = ("recover", recovery.LOSS, "--actor", self.human())
        for name, data, passes in input_cases(wrapped, WIRE_BYTES):
            with self.subTest(variant=name):
                witnesses.write_bytes(data)
                output = self.run_command(led, *args, "--witnesses", witnesses, code=1)
                self.assertEqual("cannot read the new witness set" not in output, passes, output)
        for data in ({"r": 1.5}, {"class": "\ud800"}):
            with self.subTest(data=str(data)):
                witnesses.write_text(json.dumps(data))
                output = self.run_command(led, *args, "--witnesses", witnesses, code=1)
                self.assertIn("cannot read the new witness set", output)
        output = self.run_command(led, *args, "--witnesses", self.root / "none.json", code=1)
        self.assertIn("No such file", output)
        self.assertIn("prepared in", self.run_command(led, *args))

    def test_prepared_recovery_files_refuse_bad_input_before_judgment(self):
        led, directory = self.prepare(named=True)
        self.check_recovery_files(led, directory, "record.json", "source.json")
        self.assertEqual(self.recover(led, directory)["admitted"], recovery.RESOLUTION)

        led, newer = self.older("LOCAL_TRUST")
        newer.silence(*self.ids(newer, "b"))
        lost = newer.chain().entries[1].digest
        witnesses = self.root / "new-witnesses.json"
        witnesses.write_text(json.dumps(led.witnesses(led.cls, "n")))
        directory = self.signed_in(self.run_command(led, "recover", recovery.LOSS, "--actor", self.human(),
                                                    "--lost", lost, "--witnesses", witnesses))
        self.check_recovery_files(led, directory, "scope.json")
        self.assertEqual(self.recover(led, directory)["admitted"], recovery.LOSS)

    def check_recovery_files(self, led, directory, *names):
        before = self.held(led)
        for filename in names:
            path = directory / filename
            original = path.read_bytes()
            for name, data, passes in input_cases(wrapped, WIRE_BYTES):
                with self.subTest(file=filename, variant=name):
                    path.write_bytes(data)
                    result = self.recover(led, directory, code=1)
                    if passes:
                        self.assertNotIn("JSON nested deeper", result["refused"])
                        self.assertNotIn("larger than", result["refused"])
                    elif len(data) > WIRE_BYTES:
                        self.assertIn("larger than", result["refused"])
                    else:
                        self.assertIn("JSON nested deeper", result["refused"])
                    self.assertEqual(self.held(led), before)
            path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
