"""7a slice 1, T1: SD-228's closed objects, through the real schema and authenticated reader."""

from itertools import product
import json
from unittest import TestCase

from ssds.ledger.read import CUTOVER_RULESET, is_mode, record_violations, verify_chain
from ._fixtures import entry, record
from . import test_ledger as ledger

LEGACY = {"mode": "LEGACY", "protocol": "7.2.1"}
NATIVE = {"mode": "NATIVE", "ruleset": CUTOVER_RULESET}
MODES = (LEGACY, NATIVE, {"mode": "UNGOVERNED"}, {"mode": "UNCLASSIFIED"})


def fields(**delta):
    return {"subject": "doc", "from": LEGACY, "to": NATIVE, "quiescence": [], **delta}


def transition(value):
    return record("MODE_TRANSITION", target=None, fields=value)


#: ``ssds.ledger.schema._mode_transition_form_problems``' form message (PG12-Q Q15-09/Q15-10 pin it literally)
ONE_FORM = ("a MODE_TRANSITION is {subject, mode}, {unit, from, to}, {subject|unit, from, to, quiescence} or "
            "{subject|unit, from, to, baseline}, exactly one form")


class ClosedObjects(TestCase):
    def test_modes_are_shapes_not_transition_permissions(self):
        """T1; GR28 and 7a-R2: all closed sides reach the separate semantic check."""
        for source, target in product(MODES, repeat=2):
            with self.subTest(source=source, target=target):
                self.assertTrue(is_mode(source))
                self.assertEqual(record_violations(transition(fields(**{"from": source, "to": target}))), [])

    def test_all_run_kinds_and_dispositions_and_empty_list(self):
        """T1; SD-228: every 3x3 pairing and an empty enumeration have closed grammar."""
        for kind, disposition in product(("WORKPLAN", "BRANCH", "TASK"), ("DRAINED", "PINNED", "MIGRATED")):
            value = [{"run": {"kind": kind, "locator": "literal path with spaces/../$(inert)"},
                      "disposition": disposition}]
            self.assertEqual(record_violations(transition(fields(quiescence=value))), [])
        self.assertEqual(record_violations(transition(fields())), [])

    def test_identity_and_locator_bounds(self):
        """T1; SD-228 and R2: exact typed identity, 1..4096 characters, no normalization."""
        def run(kind, locator, disposition="PINNED"):
            return {"run": {"kind": kind, "locator": locator}, "disposition": disposition}
        for length, valid in ((0, False), (1, True), (4096, True), (4097, False)):
            self.assertEqual(not record_violations(transition(fields(quiescence=[run("TASK", "x" * length)]))), valid)
        self.assertTrue(record_violations(transition(fields(quiescence=[run("TASK", "a"), run("TASK", "a", "DRAINED")]))))
        # PG12-Q Q15-08 (L9g.2 account table Q11-Q15 §A2): each refusal is the quiescence grammar's, alone
        for value in ([run("TASK", "")], [run("TASK", "x" * 4097)], [run("TASK", "a"), run("TASK", "a", "DRAINED")]):
            self.assertEqual(record_violations(transition(fields(quiescence=value))),
                             ["kind field quiescence outside its grammar"])
        self.assertEqual(record_violations(transition(fields(quiescence=[run("TASK", "a"), run("BRANCH", "a")]))), [])
        self.assertEqual(record_violations(transition(fields(quiescence=[run("TASK", "a"), run("TASK", "./a")]))), [])

    def test_nested_objects_are_closed(self):
        """T1; D-C7-OBJECTS and SD-228: missing, extra, null and mistyped members refuse."""
        good = {"run": {"kind": "TASK", "locator": "a"}, "disposition": "DRAINED"}
        invalid = [None, {}, [None], ["x"], [{**good, "note": "x"}], [{"run": good["run"]}],
                   [{**good, "disposition": "UNKNOWN"}], [{**good, "run": {"kind": "task", "locator": "a"}}],
                   [{**good, "run": {"kind": "TASK", "locator": 3}}],
                   [{**good, "run": {**good["run"], "path": "a"}}]]
        for value in invalid:
            with self.subTest(value=value):
                self.assertTrue(record_violations(transition(fields(quiescence=value))))
                # PG12-Q Q15-09: the quiescence grammar refuses it, not an earlier member
                self.assertIn("kind field quiescence outside its grammar",
                              record_violations(transition(fields(quiescence=value))))
        for key in fields():
            value = fields(); del value[key]
            self.assertTrue(record_violations(transition(value)))
            self.assertIn(ONE_FORM, record_violations(transition(value)))  # PG12-Q Q15-09
        for side in ("from", "to"):
            for malformed in ({"mode": "LEGACY"}, {**LEGACY, "note": "x"}, "LEGACY", None):
                self.assertTrue(record_violations(transition(fields(**{side: malformed}))))
                self.assertIn(f"kind field {side} outside its grammar",  # PG12-Q Q15-09
                              record_violations(transition(fields(**{side: malformed}))))
        self.assertTrue(record_violations(transition(fields(unit="doc"))))
        self.assertIn(ONE_FORM, record_violations(transition(fields(unit="doc"))))  # PG12-Q Q15-09

    def test_staged_unit_and_rollback_forms(self):
        """T2; 7b-ii-R2 opens native unit entry; 7b-iii-R1 (SD-228, register row 1) the closed baseline rollback
        forms. RN9's missing-baseline envelopes stay unpersistable (a lifecycle ENACTMENT_ROLLBACK refusal)."""
        self.assertEqual(record_violations(transition({"unit": "doc", "from": LEGACY, "to": NATIVE, "quiescence": []})), [])
        baseline = {"protocol": "7.2.1", "public_source": "NONE", "recovery": "a" * 40}
        for identity in ("subject", "unit"):
            self.assertEqual(record_violations(transition({identity: "doc", "from": NATIVE, "to": LEGACY,
                                                           "baseline": baseline})), [])
        for value in ({"unit": "doc", "from": LEGACY, "to": NATIVE}, {"subject": "doc", "from": NATIVE, "to": LEGACY}):
            self.assertTrue(record_violations(transition(value)))
        # PG12-Q Q15-10: the staged unit entry waits for the cutover; the baseline-less subject rollback has no form
        self.assertIn("a unit MODE_TRANSITION to or from NATIVE waits for the cutover (L9)",
                      record_violations(transition({"unit": "doc", "from": LEGACY, "to": NATIVE})))
        self.assertIn(ONE_FORM, record_violations(transition({"subject": "doc", "from": NATIVE, "to": LEGACY})))


class AuthenticatedObjects(ledger.LedgerFixture):
    raws = ledger.ChainVerification.raws
    resigned = ledger.ChainVerification.resigned

    def test_malformed_chain_keeps_previous_readable_prefix(self):
        """T1; D-C7-OBJECTS: authenticated malformed object halts at 1; good shape reads."""
        raws = self.raws()
        prev = json.loads(raws[1].files["entry.json"])["prev"]
        for valid in (True, False):
            value = fields(quiescence=[] if valid else [{"run": {"kind": "TASK", "locator": "a"}}])
            body = entry("demo", 1, prev, self.key, lifecycle=transition(value), obs=self.baseline)
            chain = verify_chain("demo", [raws[0], self.resigned(raws[1], body)])
            self.assertEqual((chain.halt, chain.readable_through), (None, 1) if valid else (1, 0))
