"""Phase H part H7b: project files that no parser can take (Phase H plan H7R2; Manual §25.4 T1; F-H7-2, B4).

A project file is anybody's content, and an absorbed one stays in the chain. So each function that is given such a file's
bytes gives its own result for a malformed file, whatever the content raises, and gives it whatever the caller's stack.
Expected values are H7R2's table and the plan's test rows, never computed by the code under test.
"""

from __future__ import annotations

import hashlib
import json
import sys
import threading
import unittest

from ssds.analyzers import classify, pem, python
from ssds.cli import HomeAccess
from ssds.content import Item, ItemFailure, Manifest, ManifestFailure, SpecFailure, parse_item, parse_manifest, parse_spec
from ssds.derivation import Workflow
from ssds.derivation.conformance import CLEAN, VIOLATION
from ssds.derivation.state import Policy
from ssds.interface.operations import Session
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
                self.assertIsInstance(self.both(lambda: parse_manifest(manifest)), Manifest)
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


class AnAbsorbedFile(RequestFixture):
    """F-H7-2 whole: a push of such a file, then requests and readers over it, and over a push that repairs it."""

    def sequence(self, path: str, text: str) -> None:
        file = self.product / path
        before = file.read_text() if file.exists() else None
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

    def test_a_deep_manifest(self) -> None:
        self.sequence(".ssds/manifest.toml", f"\n[x]\na = {DEEP}\n")

    def test_a_manifest_with_a_long_number(self) -> None:
        self.sequence(".ssds/manifest.toml", f"\n[x]\na = {DIGITS}\n")

    def test_a_python_file_with_many_terms(self) -> None:
        self.sequence("src/tool.py", f"\nimport os\nx = {terms(50001)}\n")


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


class ARecordedChain(unittest.TestCase):
    def test_what_parsed_before_derives_the_same(self) -> None:
        self.assertEqual(hashlib.sha256(at_depth(0, lambda: recorded(480))).hexdigest(), RECORDED)


if __name__ == "__main__":
    unittest.main()
