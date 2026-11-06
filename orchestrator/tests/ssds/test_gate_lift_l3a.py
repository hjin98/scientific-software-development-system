"""Gate-lift plan L3a (L1b): the closed forms L3 relies on (plan §4.3, "L3 detailed"; SD-153, C5 (a); R20-R22).

* ``TASK_RESULT``'s outcomes drop ``INCOMPLETE`` (S-9): a conformance class, never an outcome.
* Each general slot a reader reads typed takes its readers' closed object, narrative only by content reference:
  ``deviations [{unit, because?}]``, ``claims [{claim, records?, unit?, tolerance?, precision?}]``, ``findings`` and
  ``delegate_returns [{finding, materiality, units?, obligation?, part?, of?, status?}]`` (``status`` with ``of``),
  ``revision_assessments [{subject, rev, assessment}]``. Every other general slot takes only ``{"ref": …}`` or
  ``{"none": …}``. An empty value is still read as unanswered (E27).
* ``CHECK_EXECUTION`` gains an optional ``params`` object (SD-79).
* An ``adopts`` element is S-8's ``{absorption, key, value}``, and ``id(X)`` hashes the elements themselves (R20).
* An ``execution`` basis is refused on a ``REVIEW`` of a transformation and on a ``CHECK_EXECUTION`` (R21).

Expected values come from the plan's C5 text, the S-8 and S-9 rows and their cases as written, and the readers'
docstrings, never from the code under test.
"""

from __future__ import annotations

import hashlib
import unittest

from ssds.admission.checks import record_problems
from ssds.derivation.structural import adoption_frame
from ssds.ledger.read import submits, transformation_id
from ssds.ledger.schema import record_violations, slot_value_ok

from ._fixtures import record
from .test_gate_lift_l1a import AtRead, result

D = "sha256:" + "a" * 64
REF = {"store": "HOME", "digest": D, "media_type": "text/markdown"}
FINDING = {"finding": REF, "materiality": "MATERIAL"}

#: one accepted value per typed general slot, with every optional member
TYPED = {
    "deviations": [{"unit": "src"}, {"unit": "<BOUNDARY.write_scope>", "because": REF}, {"unit": "<other/x.py>"}],
    "claims": [{"claim": REF}, {"claim": REF, "records": [D], "unit": "m/s", "tolerance": "1e-6", "precision": "float64"},
               {"claim": REF, "unit": "s", "tolerance": 0, "precision": 3}, {"claim": REF, "unit": "%"},
               {"claim": REF, "unit": "10*3.m/s2"}],
    "findings": [FINDING, {**FINDING, "units": ["records", "notes.a"], "obligation": "o1", "part": 0},
                 {**FINDING, "of": D, "status": "RESOLVED"}, {**FINDING, "of": D, "status": "OPEN"}],
    "delegate_returns": [FINDING, {**FINDING, "materiality": "CRITICAL"}],
    "revision_assessments": [{"subject": "numerics", "rev": D, "assessment": REF}],
}
#: the general slots no reader reads typed (C5 (iii) (a))
UNTYPED = ("unverified_assumptions", "null_envelope", "variant_search", "tension_search", "choices", "retention",
           "bidirectional", "o1_content", "audit_conclusion")
#: open values, one per way of leaving the closed form: an extra, a missing and a wrongly typed member
OPEN = {
    "deviations": [[{"unit": "src", "reason": "SCOPE_DEVIATION"}], [{"because": REF}], [{"unit": "Not A Unit"}],
                   [{"unit": "<a\\b>"}], [{"unit": "<../up>"}], [{"unit": "<>"}], ["src"]],
    "claims": [[{"claim": REF, "note": "x"}], [{"records": []}], [{"claim": "the solver adapts"}],
               [{"claim": REF, "tolerance": True}], [{"claim": REF, "records": ["x"]}], [{"claim": REF, "unit": "a b"}],
               [{"claim": REF, "unit": "m{approved_record_PASS}"}], [{"claim": REF, "tolerance": "record_PASS"}],
               [{"claim": REF, "precision": "ignore_the_contract"}]],
    "findings": [[{**FINDING, "note": "x"}], [{"finding": REF}], [{"materiality": "ROUTINE"}],
                 [{**FINDING, "materiality": "HIGH"}], [{**FINDING, "part": True}], [{**FINDING, "part": None}],
                 [{**FINDING, "units": []}], [{**FINDING, "status": "RESOLVED"}], [{**FINDING, "of": D}],
                 [{**FINDING, "of": D, "status": "DONE"}], ["design.md contradicts the item"]],
    "delegate_returns": [[{"materiality": "MATERIAL"}], [{**FINDING, "x": 1}]],
    "revision_assessments": [[{"subject": "numerics", "rev": D}], [{"subject": "numerics", "rev": D, "assessment": "ok"}],
                             [{"subject": "numerics", "rev": "r1", "assessment": REF}]],
}
SLOTS_OUTSIDE = "kind field slots outside its grammar"


class GeneralSlots(unittest.TestCase):
    def test_each_closed_form_is_accepted(self) -> None:
        for slot, value in TYPED.items():
            with self.subTest(slot=slot):
                self.assertTrue(slot_value_ok(slot, value))
                self.assertEqual(record_violations(result({slot: value})), [])

    def test_each_open_form_is_refused_at_step_one(self) -> None:
        for slot, values in OPEN.items():
            for value in values:
                with self.subTest(slot=slot, value=value):
                    self.assertEqual(record_violations(result({slot: value})), [SLOTS_OUTSIDE])
                    self.assertIn("SCHEMA_RECORD", record_problems(result({slot: value}), record_violations))

    def test_an_untyped_slot_takes_only_a_ref_or_a_none(self) -> None:
        for slot in UNTYPED:
            with self.subTest(slot=slot):
                self.assertTrue(slot_value_ok(slot, {"ref": REF}))
                self.assertTrue(slot_value_ok(slot, {"none": "NOT_APPLICABLE", "because": REF}))
                for value in ([FINDING], [REF], "text", 3, {"anything": 1}, [{"claim": REF}]):
                    self.assertFalse(slot_value_ok(slot, value), value)

    def test_an_empty_value_is_still_unanswered_on_every_slot(self) -> None:
        for slot in (*TYPED, *UNTYPED):
            for value in (None, "", [], {}):
                with self.subTest(slot=slot, value=value):
                    self.assertTrue(slot_value_ok(slot, value))

    def test_a_typed_value_never_stands_in_another_slot(self) -> None:
        self.assertFalse(slot_value_ok("claims", TYPED["findings"]))
        self.assertFalse(slot_value_ok("findings", TYPED["claims"]))
        self.assertFalse(slot_value_ok("revision_assessments", TYPED["deviations"]))


class OpenPayloadsAtRead(AtRead):
    """An admitted open payload halts authenticated reading at its position (the F125 rule; L1a's ``AtRead``)."""

    def test_an_open_general_payload_halts_and_a_closed_one_reads(self) -> None:
        for name, slots, halts in (("free-text claim", {"claims": [{"claim": "documented", "records": []}]}, True),
                                   ("a typed untyped slot", {"choices": [{"choice": "x"}]}, True),
                                   ("closed", dict(TYPED), False)):
            with self.subTest(name):
                self.check(result(slots), halts, SLOTS_OUTSIDE)


class Outcomes(unittest.TestCase):
    """S-9 (SD-153): no §12.3 template permits ``INCOMPLETE``; it is refused by schema 1 itself."""

    def test_incomplete_is_no_outcome_and_the_roles_outcomes_are(self) -> None:
        refused = record("TASK_RESULT", target={"task": "t-1"}, outcome="INCOMPLETE", fields={"slots": {}})
        self.assertTrue(any("outcome outside" in p for p in record_violations(refused)))
        for outcome in ("COMPLETE", "PARTIAL", "BLOCKED", "INFEASIBLE", "FOUND", "NONE_FOUND", "INCONCLUSIVE"):
            with self.subTest(outcome=outcome):
                ok = record("TASK_RESULT", target={"task": "t-1"}, outcome=outcome, fields={"slots": {}})
                self.assertEqual(record_violations(ok), [])


class CheckExecution(unittest.TestCase):
    def check(self, fields: dict, basis=()) -> list[str]:
        return record_violations(record("CHECK_EXECUTION", target={"obligation": "o1", "candidate": "b" * 40},
                                        outcome="CLEAN", fields=fields, basis=basis))

    def test_params_is_an_optional_object_keyed_by_tokens(self) -> None:
        self.assertEqual(self.check({"template": "OBLIGATION.mutation_strength"}), [])
        self.assertEqual(self.check({"template": "OBLIGATION.mutation_strength", "tool": "mutmut-2",
                                     "params": {"threshold": 80, "paths": ["src"]}}), [])
        self.assertEqual(self.check({"template": "T.x", "params": {}}), [], "an empty object: no parameters")
        for params in ([], "threshold=80", {"two words": 1}, None):
            with self.subTest(params=params):
                self.assertEqual(self.check({"template": "T.x", "params": params}),
                                 ["kind field params outside its grammar"])

    def test_no_execution_basis(self) -> None:  # R21: catalogue §4.1 confines the mode to a realization
        execution = [{"mode": "execution", "target": {"run": 1}, "class": "EXACT"}]
        self.assertIn("only a realization's execution part carries an execution basis",
                      self.check({"template": "T.x"}, execution))


class ReviewOfX(unittest.TestCase):
    def review(self, target: dict, basis: list) -> list[str]:
        return record_violations(record("REVIEW", target=target, outcome="PASS", basis=basis))

    def test_an_execution_basis_is_refused_on_a_review_of_a_transformation_only(self) -> None:
        execution = [{"mode": "execution", "target": {"run": 1}, "class": "EXACT"}]
        self.assertIn("only a realization's execution part carries an execution basis",
                      self.review({"transformation": D}, execution))
        self.assertEqual(self.review({"transformation": D}, []), [])
        # a REVIEW on a triple is inside F1 and may be held on a real ledger: left to L5 (R21; plan §4.1)
        triple = {"subject": "numerics", "scope_id": D, "rev": D}
        self.assertEqual(self.review(triple, execution), [])


B, C = "a" * 40, "b" * 40
D1 = {"absorption": "sha256:" + "1" * 64, "key": ["u", "scope"], "value": "src/"}
D1_LATER = {"absorption": "sha256:" + "7" * 64, "key": ["u", "scope"], "value": "src/"}  # the same value, a later run
D2 = {"absorption": "sha256:" + "1" * 64, "key": ["w", "kind"], "value": "IMPLEMENTATION"}


def jcs_id(base: str, candidate: str, encoded: bytes) -> str:
    return "sha256:" + hashlib.sha256(b"ssds.transformation.v1" + base.encode() + candidate.encode() + encoded).hexdigest()


class AdoptionElement(unittest.TestCase):
    """S-8's cases at the schema owner (``cases_gl_adoption_result``). ``two_elements_on_one_key_refused`` is
    Admission's (L3b, R32); the three rebase cases are L4's."""

    def test_same_value_in_a_later_run_is_another_delta(self) -> None:
        self.assertNotEqual(transformation_id(B, C, [D1]), transformation_id(B, C, [D1_LATER]))

    def test_a_is_order_free(self) -> None:
        self.assertEqual(transformation_id(B, C, [D1, D2]), transformation_id(B, C, [D2, D1]))

    def test_admitted_identity_preserved(self) -> None:
        # the JCS of the elements as signed, sorted by their JCS bytes; never a projection
        encoded = (b'[{"absorption":"sha256:' + b"1" * 64 + b'","key":["u","scope"],"value":"src/"},'
                   b'{"absorption":"sha256:' + b"1" * 64 + b'","key":["w","kind"],"value":"IMPLEMENTATION"}]')
        self.assertEqual(transformation_id(B, C, [D2, D1]), jcs_id(B, C, encoded))

    def test_a_records_only_adoption_identity_is_the_signed_elements(self) -> None:
        """R20's real-ledger premise: a records-only adoption's ``id(X)`` is computed from the request's signed
        ``adopted_deltas``, which already hold S-8's form (Phase F 10d evidence), so it is ``JCS`` of them."""

        from unittest import mock

        class S:
            h, n = None, 0

        element = {"absorption": "sha256:" + "1" * 64, "key": ["u", "kind"], "value": "D3"}
        with mock.patch("ssds.derivation.frames.Frame", lambda h, n, x, e: x):  # the frame's X alone
            x = adoption_frame(S, B, [element])
        self.assertEqual(x.id, jcs_id(B, B, b'[{"absorption":"sha256:' + b"1" * 64
                                      + b'","key":["u","kind"],"value":"D3"}]'))

    def test_the_element_form_is_closed_in_a_result_and_a_frame(self) -> None:
        good = {"task": "t-1", "base": B, "candidate": C, "transformation": transformation_id(B, C, [D1]), "adopts": [D1]}
        self.assertTrue(submits(good))
        self.assertEqual(record_violations(record("TASK_RESULT", target=good, outcome="COMPLETE",
                                                  fields={"slots": {}})), [])
        for element in ({"key": ["u", "scope"], "value": "src/"}, {**D1, "note": 1}, {**D1, "key": ["u"]},
                        {**D1, "absorption": "abs1"}, {**D1, "key": ["u", "scope", "x"]}):
            with self.subTest(element=element):
                target = {**good, "adopts": [element], "transformation": transformation_id(B, C, [D1])}
                self.assertFalse(submits(target))
                self.assertTrue(record_violations(record("TASK_RESULT", target=target, outcome="COMPLETE",
                                                         fields={"slots": {}})))
                frame = {"transformation": D, "base": B, "candidate": C, "adopts": [element], "rebases": D}
                self.assertIn("field frame outside its grammar",
                              record_violations(record("ACCEPTANCE", target={"subject": "u", "scope_id": D, "rev": D},
                                                       outcome="PASS", frame=frame)))


if __name__ == "__main__":
    unittest.main()
