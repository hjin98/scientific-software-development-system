"""Phase H part H7b: project files that no parser can take (Phase H plan H7R2; Manual §25.4 T1; F-H7-2, B4).

A project file is anybody's content, and an absorbed one stays in the chain. So each function that is given such a file's
bytes gives its own result for a malformed file, whatever the content raises, and gives it whatever the caller's stack.
Expected values are H7R2's table and the plan's test rows, never computed by the code under test.
"""

from __future__ import annotations

import dataclasses
import datetime
import hashlib
import json
import re
import subprocess
import sys
import threading
import unittest
from fractions import Fraction
from types import SimpleNamespace
from unittest import mock

from ssds.analyzers import classify, pem, python
from ssds.cli import HomeAccess
from ssds.content import (
    Check, Entry, GitReadError, Item, ItemFailure, Manifest, ManifestFailure, SpecDeclaration, SpecFailure, Structure, Tree, TreeView,
    in_full, merge3, parse_item, parse_manifest, parse_spec, static_errors,
)
from ssds.content.lines import comment_bodies
from ssds.derivation import Workflow, conformance
from ssds.derivation.conformance import CLEAN, INCOMPLETE, VIOLATION, Conformance, params_key
from ssds.derivation.plans import work_key
from ssds.derivation.state import Policy
from ssds.dispatcher.checks import CheckExecutor, CheckRun
from ssds.interface.operations import Session
from ssds.interface.render import Renderer
from ssds.ledger.read import with_id

from . import test_lint
from ._fixtures import commit
from ._rr_replay import observe
from .test_admission_requests import RequestFixture, finding
from .test_conformance import accepted_plan, realize, submit
from .test_conformance_python import classes_of
from .test_gate_lift_l2a import ROOT_PATH, facts, memory, partition, publish, scenario
from .test_gate_lift_l9h_adoption import AdoptionFixture, digest, policy_refusal_detail

DEEP = "[" * 20000 + "]" * 20000
DIGITS = "1" * 5000
MANIFEST = "schema = 1\n[[unit]]\nid = 'a'\nkind = 'D3'\nscope = [{ path = 'a.md' }]\n"
ITEM = test_lint.item_block()
SPEC = test_lint.CONV_DECLARATION
UNPARSED = python.ImportFacts((), ("dynamic-code",))


def nested(levels: int) -> str:
    return "[" * levels + "]" * levels


def terms(count: int) -> str:
    return "+".join(["1"] * count)


def swap(text: str, old: str, new: str) -> bytes:
    assert text.count(old) >= 1, (old, text)
    return text.replace(old, new, 1).encode()


def unparsable(data: bytes) -> frozenset[str]:
    return frozenset({"<unparsable sha256:" + hashlib.sha256(data).hexdigest() + ">"})


def at_depth(depth: int, read):
    """``read()`` with ``depth`` frames under it, on a stack of its own: the test runner's frames do not count."""

    def down(left: int):
        return read() if left == 0 else down(left - 1)

    found: list = []

    def run() -> None:
        try:
            found.append((down(depth), None))
        except Exception as error:  # raised again in the test's own thread
            found.append((None, error))

    thread = threading.Thread(target=run)
    thread.start()
    thread.join()
    value, error = found[0]
    if error is not None:
        raise error
    return value


class EveryOwner(unittest.TestCase):
    """Each owner of H7R2's table, with bytes of its own: the table's result, never an exception."""

    def test_toml_too_deep_or_with_too_long_a_number(self) -> None:
        for value, error in ((DEEP, "RecursionError"), (DIGITS, "ValueError")):
            data = f"a = {value}\n".encode()
            with self.subTest(error):
                self.assertEqual(parse_manifest(data), ManifestFailure("PARSE", error))
                self.assertEqual(parse_spec(data), SpecFailure("TOML", error))
                self.assertEqual(parse_item(data), ItemFailure("PARSE", error))
                self.assertEqual(python.declared_requirements("pyproject.toml", data), unparsable(data))
                with self.assertRaises(ValueError):
                    Policy.parse(data)

    def test_a_syntax_error_is_reported_as_before(self) -> None:
        self.assertEqual(python.declared_requirements("pyproject.toml", b"]"), frozenset({"<unparsable>"}))
        for found, kind in ((parse_manifest(b"]"), "PARSE"), (parse_spec(b"]"), "TOML"), (parse_item(b"]"), "PARSE")):
            self.assertEqual(getattr(found, "reason", None) or found.code, kind)
            self.assertIn("line 1", found.detail, "the parser's own text")

    def test_a_value_of_a_wrong_type(self) -> None:
        data = b"project = 1\n"
        self.assertEqual(python.declared_requirements("pyproject.toml", data), unparsable(data))
        self.assertEqual(parse_item(swap(ITEM, 'kind = "IMPLEMENT"', 'kind = ["IMPLEMENT"]')),
                         ItemFailure("PARSE", "TypeError"))
        self.assertEqual(parse_manifest((MANIFEST + "semantic = { relations = 1 }\n").encode()),
                         ManifestFailure("PARSE", "TypeError"))
        with self.assertRaises(ValueError):
            Policy.parse(b"schema = 1\n[domains]\nD1 = 1\n")
        for old, new in (("coverage_state: PARTIAL", "coverage_state: [PARTIAL]"), ("state: CURRENT", "state: [CURRENT]")):
            with self.subTest(new):
                self.assertEqual(pem.read_root(swap(memory(), old, new)), pem.Document("UNPARSEABLE", "TypeError"))

    def test_an_owners_own_refusals_stay(self) -> None:
        found = parse_spec(swap(SPEC, '"EMBEDDED"', '["EMBEDDED"]'))
        self.assertEqual(found.code, "GRAMMAR")
        self.assertIn("a value outside the grammar", found.detail)
        self.assertEqual(parse_manifest(swap(MANIFEST, "'a'", "['a']")),
                         ManifestFailure("GRAMMAR", "a unit id is a string"))

    def test_python_with_too_many_terms(self) -> None:
        data = f"def f(a={terms(50000)}):\n    pass\n".encode()
        self.assertFalse(python.parses(data))
        self.assertEqual(python.definitions(data), ())
        self.assertIsNone(python.symbol_matches("a.py", data, "f"))
        self.assertIsNone(python.resolve_symbol("a.py", data, "f"))
        self.assertEqual(python.imports("a.py", data), UNPARSED)
        self.assertEqual(python.public_interface(data), {})
        self.assertIsNone(python.test_facts(data))
        self.assertEqual(python.stubs(data), frozenset())
        self.assertIsNone(python.unit_facts(data))

    def test_python_that_parses_and_cannot_be_judged(self) -> None:
        """A tolerance of 401 digits, which no float holds."""

        data = b"def test_a(self):\n    self.assertAlmostEqual(1, 2, delta=1" + b"0" * 400 + b")\n"
        self.assertTrue(python.parses(data))
        self.assertIsNone(python.test_facts(data))

    def test_python_whose_lines_end_in_a_carriage_return(self) -> None:
        """Python's parser counts such a line and the analyzer's line offsets do not."""

        data = b"x = 1\rdef f():\r    pass\r"
        self.assertTrue(python.parses(data))
        self.assertEqual(python.definitions(data), ())
        self.assertIsNone(python.symbol_matches("a.py", data, "f"))
        self.assertIsNone(python.resolve_symbol("a.py", data, "f"))

    def test_the_comments_of_python_in_no_text_encoding(self) -> None:
        for codec in ("rot13", "hex", "no-such-codec"):
            with self.subTest(codec):
                self.assertEqual(comment_bodies("a.py", f"# coding: {codec}\n# ssds:begin x\n".encode()), {})
        self.assertEqual(comment_bodies("a.py", b"# coding: latin-1\n# \xe9\n"), {0: "coding: latin-1", 1: "\xe9"})

    def test_yaml_front_matter(self) -> None:
        part = partition()
        for line, error in ((f"when: {DEEP}", "RecursionError"), (f"when: {DIGITS}", "ValueError"),
                            ("when: 2001-99-99", "ValueError")):
            for read, text in ((pem.read_root, memory()), (pem.read_partition, part)):
                with self.subTest(f"{read.__name__}: {line[:20]}"):
                    self.assertIsNone(read(text.encode()).cause)
                    self.assertEqual(read(swap(text, "\n---\n", f"\n{line}\n---\n")),
                                     pem.Document("UNPARSEABLE", error))

    def test_a_notebook(self) -> None:
        for data in (DEEP.encode(), DIGITS.encode(), b"\xff"):
            self.assertEqual(classify._notebook(data), "UNKNOWN")
        self.assertEqual(classify._notebook(b'{"cells": [{"outputs": [1]}]}'), "NOTEBOOK_WITH_OUTPUTS")

    def test_the_recursion_limit_is_put_back(self) -> None:
        before = sys.getrecursionlimit()
        for data in (MANIFEST.encode(), f"a = {DEEP}".encode()):
            parse_manifest(data)
            self.assertEqual(sys.getrecursionlimit(), before)

    def test_an_argument_given_by_name(self) -> None:
        data = f"a = {DIGITS}\n".encode()
        self.assertEqual(parse_manifest(data=data), ManifestFailure("PARSE", "ValueError"))
        self.assertEqual(parse_item(body=data), ItemFailure("PARSE", "ValueError"))
        self.assertEqual(pem.read_root(data=swap(memory(), "\n---\n", "\nwhen: 2001-99-99\n---\n")),
                         pem.Document("UNPARSEABLE", "ValueError"))
        self.assertEqual(python.declared_requirements(data=data, path="pyproject.toml"), unparsable(data))

    def test_running_out_of_memory_is_no_content(self) -> None:
        """Only ``MemoryError`` passes: it says nothing of the file. (Python's parser alone means its nesting by it.)"""

        from ssds.analyzers import total

        def exhausted(_data: bytes) -> None:
            raise MemoryError

        with self.assertRaises(MemoryError):
            total(lambda *_: "malformed")(exhausted)(b"")


class ThePolicyOfARefusal(AdoptionFixture):
    """The policy read again for a retained refusal (``policy_refusal_detail``)."""

    def test_a_number_too_long(self) -> None:
        data = self.policy() + b"[workflow]\nx = " + DIGITS.encode() + b"\n"
        refusal = self.refusal(self.adoption(data), {digest(data): data}, "SCHEMA_POLICY")
        self.assertIn("5000 digits", policy_refusal_detail(self.history(), refusal.position)["detail"])

    def test_deep_policy_bytes_are_a_value_error(self) -> None:
        from ssds.derivation.state import _policy_toml

        with self.assertRaisesRegex(ValueError, "RecursionError"):
            _policy_toml(f"a = {DEEP}".encode())


class TheSameAtEveryDepth(unittest.TestCase):
    """A result does not depend on the caller's stack, and what a file declares is still read."""

    def both(self, read, depths=(0, 700)):
        first, second = (at_depth(depth, read) for depth in depths)
        self.assertEqual(first, second)
        return first

    def test_five_hundred_terms(self) -> None:
        self.assertEqual(self.both(lambda: python.unit_facts(f"x = {terms(500)}\n".encode())),
                         python.UnitFacts((), (), (), ()))

    def test_yaml_and_every_toml_owner(self) -> None:
        for levels in (200, 480):
            deep = nested(levels)
            with self.subTest(levels):
                root = swap(memory(), "\n---\n", f"\nextra: {deep}\n---\n")
                self.assertIsNone(self.both(lambda: pem.read_root(root)).cause)
                manifest = (MANIFEST + f"semantic = {{ relations = [{{ type = 'T', object = {deep} }}] }}\n").encode()
                self.assertEqual(self.both(lambda: parse_manifest(manifest)),
                                 ManifestFailure("GRAMMAR", "unit a: relation object is a string"))
                item = test_lint.item_block(o1_verifier=f'{{ check = "A.b", params = {{ x = {deep} }} }}').encode()
                self.assertIsInstance(self.both(lambda: parse_item(item)), Item)
                policy = f"schema = 1\n[domains.D1]\nowner = {deep}\n".encode()
                self.assertIsInstance(self.both(lambda: Policy.parse(policy)), Policy)
                product = f"[tool.x]\na = {deep}\n".encode()
                self.assertEqual(self.both(lambda: python.declared_requirements("pyproject.toml", product)), frozenset())
                # A specification has no member that may hold a table of any depth: it is parsed, and then refused.
                spec = (f"x = {deep}\n" + SPEC).encode()
                self.assertEqual(self.both(lambda: parse_spec(spec)), SpecFailure("GRAMMAR", "unknown keys ['x']"))

    def test_a_long_dotted_key(self) -> None:
        data = b"[tool.x]\n" + b"a." * 2000 + b"b = 1\n"
        self.assertEqual(self.both(lambda: python.declared_requirements("pyproject.toml", data)), frozenset())


class Unparse(unittest.TestCase):
    """B4a: what the Python analyzer writes back from the syntax tree needs more stack than the parse."""

    def outcomes(self, source: str, read) -> None:
        for count, parsed in ((150, True), (300, True), (400, False)):
            data = source.format(terms(count)).encode()
            for depth in (0, 600):
                with self.subTest(terms=count, depth=depth):
                    self.assertTrue(at_depth(depth, lambda: python.parses(data)))
                    read(at_depth(depth, lambda: self.owner(data)), count if parsed else None)

    def test_a_functions_default_value(self) -> None:
        self.owner = python.public_interface
        self.outcomes("def f(a={}):\n    pass\n", lambda found, count: self.assertEqual(
            found, {} if count is None else {"f": f"(a={' + '.join(['1'] * count)})"}))

    def test_the_base_of_a_class(self) -> None:
        self.owner = python.public_interface
        self.outcomes("class K(b[{}]):\n    pass\n", lambda found, count: self.assertEqual(
            found, {} if count is None else {"K": f"class(b[{' + '.join(['1'] * count)}])"}))

    def test_the_base_of_a_class_in_a_test_file(self) -> None:
        self.owner = python.test_facts
        self.outcomes("class C(b[{}], TestCase):\n    def test_a(self):\n        assert 1\n",
                      lambda found, count: self.assertEqual(
                          None if found is None else (found.tests, found.assertions),
                          None if count is None else (frozenset({"C.test_a"}), (("C.test_a", 1),))))


class ACandidatesFiles(unittest.TestCase):
    """The checks of a result over such files (``conformance.py``): none passes for a file that cannot be read."""

    def test_a_frozen_function_and_class(self) -> None:
        for source, symbol in (("def step(a={}):\n    return 1\n", "step"), ("class Step(b[{}]):\n    pass\n", "Step")):
            base = {"src/solver.py": source.format(terms(300))}
            check = ("BOUNDARY.frozen_interface", f'{{ symbols = ["src.solver.{symbol}"] }}')
            with self.subTest(symbol):
                changed = {"src/solver.py": source.format(terms(300)) + "x = 1\n"}
                self.assertEqual(classes_of(check[0], changed, check[1], base=base), {CLEAN})
                removed = {"src/solver.py": source.format(terms(400))}
                self.assertEqual(classes_of(check[0], removed, check[1], base=base), {VIOLATION})

    def test_a_changed_test_file(self) -> None:
        source = "class C(b[{}], TestCase):\n    def test_a(self):\n        assert 1\n"
        base = {"src/test_x.py": source.format(terms(150))}
        check = "TEST_INTEGRITY.no_deletions"
        self.assertEqual(classes_of(check, {"src/test_x.py": source.format(terms(300))}, base=base), {CLEAN})
        self.assertEqual(classes_of(check, {"src/test_x.py": source.format(terms(400))}, base=base), {VIOLATION})

    def test_an_added_dependency_is_found_beside_a_value_that_cannot_be_read(self) -> None:
        check = "BOUNDARY.dependency_allowance"
        for bad in ("[dependency-groups]\ndev = 1\n", f"[tool.x]\na = {DIGITS}\n"):
            before = {"src/pyproject.toml": "[project]\ndependencies = []\n" + bad}
            after = {"src/pyproject.toml": '[project]\ndependencies = ["evil-package"]\n' + bad}
            with self.subTest(bad[:12]):
                self.assertEqual(classes_of(check, after, base=before), {VIOLATION})
                self.assertEqual(classes_of(check, {"src/solver.py": "def step():\n    return 2\n"}, base=before), {CLEAN},
                                 "the unchanged file")

    def test_a_project_that_is_no_table_and_its_repair(self) -> None:
        check, good = "BOUNDARY.dependency_allowance", "[project]\ndependencies = ['numpy']\n"
        bad = "project = 1\n"
        self.assertEqual(classes_of(check, {"src/pyproject.toml": bad}, base={"src/pyproject.toml": good}), {VIOLATION})
        self.assertEqual(classes_of(check, {"src/pyproject.toml": good}, base={"src/pyproject.toml": bad}), {CLEAN})


class AProjectMemory(unittest.TestCase):
    def test_a_bad_date_and_its_repair(self) -> None:
        sc = scenario(memory())
        publish(sc)
        self.assertIsNone(facts(sc).cause)
        sc.absorb({ROOT_PATH: swap(memory(), "\n---\n", "\nwhen: 2001-99-99\n---\n").decode()})
        self.assertEqual(facts(sc).cause, "UNPARSEABLE")
        sc.absorb({ROOT_PATH: memory()})
        self.assertIsNone(facts(sc).cause)


class ManifestWords(unittest.TestCase):
    def test_each_member_requires_text(self) -> None:
        fields = (
            ("kind", "kind = VALUE"),
            ("role", "role = VALUE"),
            ("part_of", "part_of = VALUE"),
            ("relation type", 'semantic.relations = [{type = VALUE, object = "guide"}]'),
            ("relation object", 'semantic.relations = [{type = "EVIDENCES", object = VALUE}]'),
            ("sdg id", 'semantic.sdg = [{id = VALUE, members = ["guide"]}]'),
            ("joint invariant id", 'semantic.joint_invariants = [{id = VALUE, units = ["guide"]}]'),
        )
        for member, declaration in fields:
            for value in ('["x"]', '{x = 1}', '3', '2001-01-01'):
                with self.subTest(member=member, value=value):
                    manifest = 'schema = 1\n[[unit]]\nid = "guide"\n' + declaration.replace("VALUE", value)
                    self.assertEqual(parse_manifest(manifest.encode()),
                                     ManifestFailure("GRAMMAR", f"unit guide: {member} is a string"))

    def test_a_refusal_never_shows_a_long_identity(self) -> None:
        found = parse_manifest(swap(MANIFEST, "'a'\nkind = 'D3'", f"'{'a' * 5000}'\nkind = 3"))
        self.assertEqual(found, ManifestFailure("GRAMMAR", f"unit {'a' * 255}: kind is a string"))

    def test_subject_and_strings_keep_their_findings(self) -> None:
        manifest = parse_manifest(swap(MANIFEST, "kind = 'D3'", "kind = 'unknown'\nsubject = ['x']"))
        self.assertIsInstance(manifest, Manifest)
        self.assertEqual({e.code for e in static_errors(Structure(manifest.decl))}, {"KIND_REQUIRED", "SUBJECT_FLAG"})

    def test_nonoverlapping_relation_edits_refuse_the_bad_manifest(self) -> None:
        base = MANIFEST + "[unit.semantic]\nrelations = [\n # head\n # separator\n # candidate\n]\n"
        head = base.replace("# head", '{type = 3, object = "a"},')
        candidate = base.replace("# candidate", '{type = "X", object = "a"},')

        def tree(manifest: str) -> Tree:
            return Tree({".ssds/manifest.toml": Entry("100644", manifest.encode())})

        self.assertEqual(merge3(tree(base), tree(head), tree(candidate), ".ssds/manifest.toml"),
                         (None, "a manifest that does not parse cannot be merged by key"))

    def test_inline_relation_still_reads_beside_a_refused_manifest(self) -> None:
        admitted = parse_manifest(MANIFEST.encode())
        bad_manifest = MANIFEST + 'semantic.relations = [{type = 3, object = "a"}]\n'
        path = ".ssds/manifest.toml"
        tree = Tree({path: Entry("100644", bad_manifest.encode()),
                     "a.md": Entry("100644", b"# A\n<!-- ssds:rel X a -->\n")})
        view = TreeView(tree, Structure(admitted.decl), path)
        self.assertEqual(view.manifest, ("GRAMMAR", "unit a: relation type is a string"))
        self.assertEqual(view.authored_relations(), (("a", "X", "a", {}),))


def absolute_spec(reference: str) -> bytes:
    return f'''oracle = "DECLARATIVE"
runner = "fixture"
time_bound_hours = 1
outputs = [{{name = "x", type = "int"}}]
verdicts = [{{output = "x", template = "ABS_TOL", params = {{reference = {reference}, tol = 0}}}}]
'''.encode()


class ExactSpecNumbers(unittest.TestCase):
    def test_values_at_the_bound_stay_exact(self) -> None:
        for reference, exact in (("1.2e9999", 12 * 10**9998), ("1.2e-9997", Fraction(12, 10**9998)),
                                 (hex(10**9999), 10**9999)):
            with self.subTest(reference=reference[:32]):
                found = parse_spec(absolute_spec(reference))
                self.assertIsInstance(found, SpecDeclaration)
                value = found.verdicts[0].exact["reference"]
                self.assertIsInstance(value, Fraction)
                self.assertTrue(value == exact, "the accepted fraction equals the written number")

    def test_a_digit_plus_exponent_over_the_bound_is_refused(self) -> None:
        for reference in ("1.2e10000", "1.2e-9998", hex(10**10000)):
            with self.subTest(reference=reference[:32]):
                found = parse_spec(absolute_spec(reference))
                self.assertIs(type(found), SpecFailure)
                self.assertEqual(found.code, "GRAMMAR")
                self.assertIn("ABS_TOL's reference", found.detail)

    def test_large_exponent_is_refused_without_expanding_it(self) -> None:
        probe = """\
import resource
import sys
from ssds.content import SpecFailure, parse_spec

limit = 256 * 1024 * 1024
resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
found = parse_spec(sys.stdin.buffer.read())
assert isinstance(found, SpecFailure) and found.code == "GRAMMAR" and "ABS_TOL's reference" in found.detail
"""
        subprocess.run([sys.executable, "-c", probe], input=absolute_spec("1e30000000"), check=True, timeout=5)


class AnAbsorbedFile(RequestFixture):
    """F-H7-2 whole: a push of such a file, then requests and readers over it, and over a push that repairs it."""

    def sequence(self, path: str, text: str, *, manifest_refusal: str | None = None) -> None:
        file = self.product / path
        before = file.read_text() if file.exists() else None
        self.assertTrue(Session(HomeAccess(self.home, "demo"), self.trees).status()["current_assertion"])
        for note, content in (("pushed", (before or "") + text), ("repaired", before)):
            with self.subTest(note):
                if content is None:
                    file.unlink()
                else:
                    file.write_text(content)
                head = commit(self.product, note)
                entries = self.entries()
                request, _ = self.bound([finding(note=note)], base_commit=self.admission._expected(entries))
                self.assertEqual(self.admission.admit(request, head).decision, "ACCEPT")
                self.assertEqual([e.entry["entry_kind"] for e in self.entries()[len(entries):]], ["ABSORPTION", "ADMISSION"])
                session = Session(HomeAccess(self.home, "demo"), self.trees)
                self.assertTrue(session.status()["current_assertion"])
                self.assertTrue(session.ask("history", "guide"))
                if manifest_refusal is not None:
                    manifest = session.presented.workflow.s.view.manifest
                    if note == "pushed":
                        self.assertEqual(manifest, ("GRAMMAR", manifest_refusal))
                    else:
                        self.assertIsInstance(manifest, Manifest)

    def test_a_deep_manifest(self) -> None:
        self.sequence(".ssds/manifest.toml", f"\n[x]\na = {DEEP}\n")

    def test_a_manifest_with_a_long_number(self) -> None:
        self.sequence(".ssds/manifest.toml", f"\n[x]\na = {DIGITS}\n")

    def test_a_manifest_with_a_nontext_kind(self) -> None:
        self.sequence(".ssds/manifest.toml", '\n[[unit]]\nid = "bad"\nkind = ["D3"]\n',
                      manifest_refusal="unit bad: kind is a string")

    def test_a_python_file_in_no_text_encoding(self) -> None:
        for codec in ("rot13", "hex"):
            self.sequence(f"src/{codec}.py", f"# coding: {codec}\nx = 1\n")

    def test_a_python_file_with_many_terms(self) -> None:
        self.sequence("src/tool.py", f"\nimport os\nx = {terms(50001)}\n")


LONG = "0x" + "f" * 5000  # more decimal digits than Python writes; the TOML parser takes it in this base only
DECIMAL = in_full(str, int(LONG, 16))
FROZEN = '{ check = "BOUNDARY.frozen_interface", params = { symbols = ["src.solver.step"] } }'


def checks(*more: str) -> str:
    return test_lint.SECONDARY[:-1] + "".join(f", {c}" for c in more) + "]"


def plan(**fields) -> str:
    return test_lint.plan_text(test_lint.item_block(**fields))


def every_reader(sc) -> dict:
    """What each reader gives over ``sc``, as JSON: the answer to every query and the brief of every obligation."""

    w = Workflow(sc.derive())
    session = Session.__new__(Session)  # over a fixture chain, with no home
    session.presented = SimpleNamespace(ledger_id="demo", entries=1, state="CURRENT", head={}, current=True,
                                        withheld=(), qualification=None, workflow=w, gate_receipt=None, witness_set=None,
                                        incident=None)
    session.doctrine = lambda _commit, _path: None
    out = {"status": session.status(), "inspect": Renderer(w, {}, lambda *_: None).inspector(),
           "open": {o.id: session.open(o.id) for o in w.obligations},
           "obligations": {o.id: session.ask("explain", o.id) for o in w.obligations}}
    for query in ("blocked", "stale", "governs", "depends", "explain", "history"):
        out[query] = {unit: session.ask(query, unit) for unit in ("src", "plan.work")}
    return json.loads(json.dumps(out, default=str))  # as the command line and MCP write it


def owed(sc, kind: str) -> bool:
    return any(o.kind == kind for o in Workflow(sc.derive()).obligations)


class APlan(unittest.TestCase):
    """A plan or a manifest that parses and holds a value the readers after the parse could not use."""

    def test_a_check_with_a_list_and_a_tightened_budget(self) -> None:
        """§13.4: a lower budget and an added secondary check tighten; a removed or changed one does not."""

        other = FROZEN.replace("step", "other")
        sc = accepted_plan(test_lint.item_block(secondary=checks(FROZEN)))
        self.assertEqual(sc.derive().s.plans.item_lint("plan.work.item"), ())
        for name, fields, accepted in (("lower", {"budget": 2}, True), ("back", {}, True),
                                       ("added", {"secondary": checks(FROZEN, other)}, True), ("back", {}, True),
                                       ("changed", {"secondary": checks(other)}, False), ("back", {}, True),
                                       ("removed", {"secondary": checks()}, False), ("back", {}, True)):
            with self.subTest(name):
                sc.absorb({"plans/work.md": plan(**{"secondary": checks(FROZEN), **fields})})
                self.assertTrue(every_reader(sc)["status"])
                self.assertEqual(owed(sc, "PLAN_ACCEPT"), not accepted)

    def test_a_specification_that_is_no_text(self) -> None:
        for spec in ('["tests.conv"]', "{ x = 1 }", LONG):
            check = f'{{ check = "OBLIGATION.required_evidence", params = {{ spec = {spec} }} }}'
            with self.subTest(spec):
                sc = accepted_plan()
                sc.absorb({"plans/work.md": plan(o1_verifier=check)})
                every_reader(sc)
                self.assertIn("VERIFIER", {f.code for f in sc.derive().s.plans.item_lint("plan.work.item")})
                sc.absorb({"plans/work.md": plan()})
                every_reader(sc)

    def test_a_number_too_long_to_write(self) -> None:
        check = f'{{ check = "BOUNDARY.frozen_interface", params = {{ symbols = [{LONG}] }} }}'
        for name, fields in (("verifier", {"o1_verifier": check}), ("secondary", {"secondary": checks(check)}),
                             ("budget", {"budget": LONG})):
            with self.subTest(name):
                sc = accepted_plan()
                sc.absorb({"plans/work.md": plan(**fields)})
                every_reader(sc)
                self.assertEqual("BUDGET" in {f.code for f in sc.derive().s.plans.item_lint("plan.work.item")},
                                 name == "budget")
                sc.absorb({"plans/work.md": plan()})
                every_reader(sc)
                sc = accepted_plan(test_lint.item_block(**fields))  # as a chain accepted before lint was asked
                self.assertEqual(owed(sc, "CONTRACT"), name != "secondary", "an accepted item with no clean contract")
                every_reader(sc)
                _, candidate, _ = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
                realize(sc, candidate)
                every_reader(sc)

    def test_a_number_too_long_under_many_tables(self) -> None:
        """A dotted key of 1,100 levels, which the parser takes without recursion."""

        check = f'{{ check = "BOUNDARY.credential_values", params.{"a." * 1100}patterns = {LONG} }}'
        sc = accepted_plan()
        for block in (plan(o1_verifier=check), plan()):
            sc.absorb({"plans/work.md": block})
            self.assertIsInstance(sc.derive().s.plans.items["plan.work.item"][1].parsed, Item)
            every_reader(sc)
        sc = accepted_plan(test_lint.item_block(o1_verifier=check))
        every_reader(sc)

    def test_a_number_and_the_text_that_spells_it(self) -> None:
        """SD-52: a changed verifier is other work, so the acceptance of the text supplies nothing for the number."""

        def frozen(value: str) -> str:
            return f'{{ check = "BOUNDARY.frozen_interface", params = {{ symbols = [{value}] }} }}'

        for text in (LONG, DECIMAL):
            sc = accepted_plan(test_lint.item_block(o1_verifier=frozen(f'"{text}"')))
            self.assertTrue(owed(sc, "IMPLEMENT"))
            sc.absorb({"plans/work.md": plan(o1_verifier=frozen(LONG))})
            self.assertTrue(owed(sc, "PLAN_ACCEPT"))
            self.assertFalse(owed(sc, "IMPLEMENT"))

    def test_the_text_of_a_check_is_a_dataclasss_own(self) -> None:
        @dataclasses.dataclass(frozen=True)
        class Plain:
            template: str
            params: tuple

        for value in (1, 2.5, "a'b\"", True, [1, {"b": [2]}], datetime.date(2001, 1, 1), datetime.time(1, 2), 10**4299):
            params = (("x", value), ("y", "z"))
            self.assertEqual(repr(Check("A.b", params)), "Check(" + repr(Plain("A.b", params)).split("Plain(", 1)[1])

    def test_the_digit_limit_is_put_back(self) -> None:
        self.addCleanup(sys.set_int_max_str_digits, sys.get_int_max_str_digits())
        sys.set_int_max_str_digits(5000)
        repr(Check("A.b", (("x", int(LONG, 16)),)))
        self.assertEqual(sys.get_int_max_str_digits(), 5000)
        with self.assertRaises(TypeError):
            in_full(json.dumps, datetime.date(2001, 1, 1))
        self.assertEqual(sys.get_int_max_str_digits(), 5000)
        lift = sys.set_int_max_str_digits

        def interrupted(digits: int) -> None:
            lift(digits)
            if digits == 0:
                raise KeyboardInterrupt

        with mock.patch.object(sys, "set_int_max_str_digits", interrupted), self.assertRaises(KeyboardInterrupt):
            in_full(str, 1)
        self.assertEqual(sys.get_int_max_str_digits(), 5000)

    def test_a_parameter_no_template_can_use(self) -> None:
        """Lint judges names only, so such a plan can be accepted; its check then never passes (§14.4's classes)."""

        for check, name, values, cls in (
                ("BOUNDARY.frozen_interface", "symbols", ("1", "[1]", "2001-01-01", LONG), VIOLATION),
                ("BOUNDARY.dependency_allowance", "allowance", ("1", "[[1]]", LONG), VIOLATION),
                ("BOUNDARY.credential_values", "patterns", ("1", '["("]', '["a{99999999999}"]'), VIOLATION),
                ("TEST_INTEGRITY.no_deletions", "selectors", ("1", "[1]", LONG), VIOLATION),
                ("OBLIGATION.required_artifact", "artifact", ('["src/solver.py"]', "{ x = 1 }"), INCOMPLETE)):
            for value in values:
                with self.subTest(check, value=value[:20]):
                    text = f'{{ check = "{check}", params = {{ {name} = {value} }} }}'
                    sc = accepted_plan(test_lint.item_block(secondary=checks(text)))
                    self.assertEqual(sc.derive().s.plans.item_lint("plan.work.item"), ())
                    _, candidate, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
                    realize(sc, candidate)
                    every_reader(sc)
                    hits = [h for h in Workflow(sc.derive()).conformance(result["id"]).hits
                            if h.template == check and h.obligation == "o1" and h.cls != CLEAN]
                    self.assertEqual([h.cls for h in hits], [cls])

    def test_a_nested_pattern_at_every_depth(self) -> None:
        """The expression compiler is recursive too; each reading compiles it anew. Beside it, one that never compiles."""

        for groups, cls in ((100, CLEAN), (20000, VIOLATION)):
            text = f'{{ check = "BOUNDARY.credential_values", params = {{ patterns = ["{"(" * groups}x{")" * groups}"] }} }}'
            sc = accepted_plan(test_lint.item_block(secondary=checks(text)))
            _, _, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
            for depth in (0, 800):
                with self.subTest(groups=groups, depth=depth):
                    re.purge()
                    read = Workflow(sc.derive()).conformance(result["id"])
                    self.assertEqual({h.cls for h in at_depth(depth, lambda: read.hits)
                                      if h.template == "BOUNDARY.credential_values" and h.obligation == "o1"}, {cls})

    def test_a_fault_of_the_compiler_is_not_the_plans(self) -> None:
        for text in ("(", "a{99999999999}", "a{" + "9" * 5000 + "}", "(?a)(?u)x", "(" * 20000 + "x" + ")" * 20000):
            with self.subTest(text[:20]):
                self.assertIsNone(conformance._pattern(text))
        with self.assertRaisesRegex(RuntimeError, "a fault"), \
                mock.patch.object(conformance.re, "compile", side_effect=RuntimeError("a fault")):
            conformance._pattern("x")

    def test_a_number_no_record_holds_is_held_for_that(self) -> None:
        executor = object.__new__(CheckExecutor)
        executor.real_ledger, executor.providers = False, {"T.t": object()}
        for name, value in (("long", int(LONG, 16)), ("beyond a record", 10**20)):
            run = CheckRun("id", "x", "r", "o1", "T.t", params_key({"n": value}), {}, "tree")
            with self.subTest(name):
                self.assertEqual(executor._held_check(None, run, set()),
                                 "a check parameter is outside the record value domain")

    def test_a_fault_of_a_template_is_not_the_plans(self) -> None:
        def fault(*_args):
            raise TypeError("a fault")

        with mock.patch.object(Conformance, "_t_boundary_frozen_interface", fault), \
                self.assertRaisesRegex(TypeError, "a fault"):
            classes_of("BOUNDARY.frozen_interface", {"src/solver.py": "x = 1\n"}, '{ symbols = ["src.solver.step"] }')
        for of in (MemoryError, OSError, GitReadError):  # nor is one of the machine, whatever the plan wrote
            with self.subTest(of.__name__), mock.patch.object(Conformance, "_t_obligation_required_artifact",
                                                              side_effect=of("a fault")), self.assertRaises(of):
                classes_of("OBLIGATION.required_artifact", {"src/solver.py": "x = 1\n"}, "{ artifact = [1] }")

    def test_a_parameter_that_json_cannot_hold(self) -> None:
        """An observation's parameters are JSON, without dates, which are compared as text. No observation carries such a
        number, and one of the text that spells it is another check's."""

        self.assertEqual(params_key({"patterns": [datetime.date(2001, 1, 1)]}),
                         params_key({"patterns": ["2001-01-01"]}))
        for text in (LONG, DECIMAL):
            self.assertNotEqual(params_key({"symbols": [int(LONG, 16)]}), params_key({"symbols": [text]}))

    def test_a_subject_that_json_cannot_hold(self) -> None:
        old = 'kind = "D4"'
        for value, shown in (("2001-01-01", "2001-01-01"), ("10:00:00", "10:00:00"), ("[2001-01-01]", "2001-01-01"),
                             (LONG, DECIMAL), (f"[{LONG}]", f"[{DECIMAL}]")):
            with self.subTest(value[:20]):
                sc = accepted_plan()
                sc.manifest = test_lint.MANIFEST.replace(old, f"{old}\n    subject = {value}", 1)
                sc.absorb({})
                self.assertIsInstance(sc.derive().s.view.manifest, Manifest, "accepted by the parser, as before")
                self.assertIn(shown, json.dumps(every_reader(sc)["open"]))
                sc.manifest = test_lint.MANIFEST
                sc.absorb({})
                every_reader(sc)


def recorded(levels: int) -> bytes:
    """What a chain with a third-party array of ``levels`` levels absorbed derives, a judged change of that file
    included. It uses only interfaces the code before H7b has, so the same function gave :data:`RECORDED` there."""

    sc = accepted_plan()
    product = f"[project]\ndependencies = ['numpy']\n[tool.x]\na = {nested(levels)}\n"
    sc.absorb({"src/pyproject.toml": product})
    _, candidate, result = submit(sc, {"src/pyproject.toml": product.replace("'numpy'", "'numpy', 'scipy'")})
    realize(sc, candidate)
    state = sc.derive().s
    hits = [[h.template, h.obligation, h.cls, h.finding] for h in Workflow(sc.derive()).conformance(result["id"]).hits]
    return json.dumps([observe(state), hits], sort_keys=True).encode()


#: ``sha256`` of :func:`recorded` at 480 levels with the source of ``0681da3ce``, on a stack of its own.
RECORDED = "ca5be0529b92a56e4bb55490d2e897222a182269398d54c42bce98490491cdfd"


def recorded_plans() -> bytes:
    """What a chain of plans and manifests derives whose values are odd and were read before the repair of the plan's
    readers. It uses only interfaces the code before that repair has."""

    dated = '{ check = "BOUNDARY.credential_values", params = { patterns = [2001-01-01] } }'
    fraction = '{ check = "OBLIGATION.mutation_strength", params = { threshold = 0.5 } }'
    word = '{ check = "TEST_INTEGRITY.no_deletions", params = { selectors = "src/" } }'
    sc = accepted_plan(test_lint.item_block(o1_verifier=dated, secondary=checks(fraction, word)))
    out = []

    def seen(result: str | None = None) -> None:
        state = sc.derive().s
        items = [[work_key(p.parsed, state.plans.prose(p)), repr(p.parsed)] for _, p in state.plans.items.values()
                 if isinstance(p.parsed, Item)]
        hits = [] if result is None else [[h.template, h.obligation, h.cls, h.finding]
                                          for h in Workflow(sc.derive()).conformance(result).hits]
        out.append([observe(state), items, repr(state.plans.lint), hits])

    seen()
    for fields in ({"budget": 2}, {"budget": 99}, {"secondary": checks(word)}, {"secondary": checks(word, fraction)}):
        sc.absorb({"plans/work.md": plan(**{"o1_verifier": dated, "secondary": checks(fraction, word), **fields})})
        seen()
    for subject in ("['x']", "1.5", "''", "2001-01-01"):
        sc.manifest = test_lint.MANIFEST.replace('kind = "D4"', f'kind = "D4"\n    subject = {subject}', 1)
        sc.absorb({})
        seen()
    sc.manifest = test_lint.MANIFEST
    sc.absorb({"plans/work.md": plan(o1_verifier=dated, secondary=checks(fraction, word))})
    _, candidate, result = submit(sc, {"src/test_x.py": "def test_a():\n    assert 1\n"})
    realize(sc, candidate)
    seen(result["id"])
    return json.dumps(out, sort_keys=True).encode()


#: ``sha256`` of :func:`recorded_plans` with the source of ``868efa158``.
RECORDED_PLANS = "e4624e07ff217970458231fbd562f62a34ae894530757a9cb6d266ebb84f28c9"


class ARecordedChain(unittest.TestCase):
    def test_the_plans_read_before_derive_the_same(self) -> None:
        self.assertEqual(hashlib.sha256(recorded_plans()).hexdigest(), RECORDED_PLANS)

    def test_what_parsed_before_derives_the_same(self) -> None:
        self.assertEqual(hashlib.sha256(at_depth(0, lambda: recorded(480))).hexdigest(), RECORDED)


if __name__ == "__main__":
    unittest.main()
