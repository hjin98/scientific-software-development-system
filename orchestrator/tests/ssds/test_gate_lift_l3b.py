"""Gate-lift plan L3b: the result gate (plan §4.3, "L3 detailed"; SD-70's gate lifted; SD-152 to SD-158).

Through the real Admission (``Admission.admit``):
- a bound records-only ``TASK_RESULT`` is admitted; an unbound one (a human's) stays ``SCHEMA_UNSUPPORTED`` until L8
  (R23, SD-158);
- S5 §8's group 5 cases with ``tr`` (R9, R34): a rejected request salvages only its never-lost records, never the
  result; a non-clean result refuses the request's passing judgments and keeps the rest; a clean request admits all;
- R24: the envelope names its obligation's contract, else ``AUTH_ENVELOPE`` with nothing salvaged;
- R25: F1 is unchanged, so every kind L3 admits is refused at a real shadow ledger's boundary;
- R32: a result with a non-empty ``adopts`` is admitted only when each element is its key's current, adoptable delta;
- R33: the ``INTAKE`` wait's wording; SD-152: a memory ``INCOMPLETE`` arising only after admission is no discrepancy.

Expected values come from the register rows and S5, S-8 and S-2b cases as written, never from the code under test.
S5 §8's ``fail`` (a failing assessment) is left out of this envelope-bound fixture, which holds no realization; the
same ``never_lost`` predicate salvages it in ``test_phase_f_step12.RejectedRequestSalvage``.
"""

from __future__ import annotations

import unittest

from ssds.admission.engine import _BOUNDARY_KINDS as BOUNDARY_KINDS_FOR_TEST, gated
from ssds.ledger.read import with_id

from ._fixtures import record
from .test_admission_requests import RequestFixture, finding
from .test_phase_f_step4b import derive_state
from .test_gate_lift_l2e import TERMS

REF = {"store": "HOME", "digest": "sha256:" + "c" * 64, "media_type": "text/markdown"}
CLEAN_SLOTS = {"claims": [{"claim": REF}], "findings": {"none": "NONE_FOUND"}}  # the system contract's (JUDGMENT_SLOTS)


class Reviewer(RequestFixture):
    """A reviewer's task on ``guide``'s ``ACCEPT`` obligation: its result, judgments and reports."""

    def result(self, issued, slots=None, outcome="COMPLETE") -> dict:
        return self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome=outcome,
                                fields={"slots": dict(CLEAN_SLOTS if slots is None else slots)}), issued)

    def review(self, issued, outcome: str) -> dict:
        from ._scenario import content

        state = derive_state(self)
        subject, scope, rev = state.subject_triple("guide")
        return self.bind(record("REVIEW", target={"subject": subject, "scope_id": scope, "rev": rev}, outcome=outcome,
                                basis=[content("guide", rev)]), issued)


class BoundResult(Reviewer):
    def test_a_bound_records_only_result_is_admitted(self) -> None:
        issued = self.issue()
        result = self.result(issued)
        decision = self.admit(self.signed(issued, [result]))
        self.assertEqual((decision.decision, decision.admitted), ("ACCEPT", (result["id"],)), decision)

    def test_an_unbound_result_stays_unsupported_until_l8(self) -> None:  # R23 (SD-158)
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        result = with_id({**record("TASK_RESULT", target={"task": "t"}, outcome="COMPLETE",
                                   fields={"slots": dict(CLEAN_SLOTS)}), "actor": self.human()})
        req = self.request([result], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        decision = self.admit(req)
        self.assertEqual((decision.decision, decision.reasons, decision.admitted), ("REJECT", ("SCHEMA_UNSUPPORTED",), ()))


class GroupFive(Reviewer):
    """S5 §8 (``cases_s5_8_13``): REQ = tr, pass, rep, adv (and bad, a report failing its own checks)."""

    def records(self, issued, clean: bool):
        tr = self.result(issued, None if clean else {"claims": [], "findings": {"none": "NONE_FOUND"}})
        return {"tr": tr, "pass": self.review(issued, "PASS"), "rep": self.bind(finding(note="rep"), issued),
                "adv": self.review(issued, "NO_PASS")}

    def admitted(self, decision, recs) -> set[str]:
        return {name for name, r in recs.items() if r["id"] in decision.admitted}

    def test_rejected_request_salvages_never_lost(self) -> None:
        issued = self.issue()
        recs = self.records(issued, clean=True)
        recs["bad"] = self.bind(finding(note="bad", carrying="ghp_" + "a1B2" * 9), issued)
        decision = self.admit(self.signed(issued, list(recs.values())))
        self.assertEqual(decision.decision, "REJECT")
        self.assertEqual(self.admitted(decision, recs), {"rep", "adv"}, "R34: a TASK_RESULT is not never-lost")

    def test_unclean_result_refuses_passing_judgments(self) -> None:
        issued = self.issue()
        recs = self.records(issued, clean=False)
        decision = self.admit(self.signed(issued, list(recs.values())))
        self.assertEqual(self.admitted(decision, recs), {"tr", "rep", "adv"}, decision)
        self.assertEqual(dict(decision.refused).get(recs["pass"]["id"]), ("CONFORMANCE_RESULT",))

    def test_clean_request_admits_all(self) -> None:
        issued = self.issue()
        recs = self.records(issued, clean=True)
        decision = self.admit(self.signed(issued, list(recs.values())))
        self.assertEqual(self.admitted(decision, recs), {"tr", "pass", "rep", "adv"}, decision)


class EnvelopeContract(Reviewer):
    """R24: step 3 checks which contract the envelope names, at the base."""

    def issue_naming(self, contract):
        head = len(self.entries()) - 1
        obligation = self.obligation()
        return self.issuer.issue(task_id=f"task-{head}-{len(str(contract))}", obligation_id=obligation, role="REVIEWER",
                                 contract_revision=contract, governs={"mode": "LEGACY", "protocol": "7.2.1"},
                                 route="HARNESS", issued_at_position=head)

    def test_another_contract_authenticates_nothing(self) -> None:
        own = self.contract_of(self.obligation())
        rev = derive_state(self).subject_triple("guide")[2]
        for contract in ({"unit": "guide", "rev": rev}, {"system": "REVIEW", "version": own["version"]}, None):
            with self.subTest(contract=contract):
                issued = self.issue_naming(contract)
                report = self.bind(finding(note=str(contract)), issued)
                decision = self.admit(self.signed(issued, [report, self.result(issued)]))
                self.assertIn("AUTH_ENVELOPE", decision.reasons)
                self.assertEqual(decision.admitted, (), "nothing under an envelope failing step 3 is salvaged")

    def test_its_own_contract_at_another_version_authenticates(self) -> None:
        # only the identity is checked at step 3 (R24); the system version is the ruleset's, not the envelope's claim
        own = self.contract_of(self.obligation())
        issued = self.issue_naming({**own, "version": "ssds-rules/other"})
        result = self.result(issued)
        decision = self.admit(self.signed(issued, [result]))
        self.assertNotIn("AUTH_ENVELOPE", decision.reasons)


class Boundary(unittest.TestCase):
    """R25: F1 unchanged. Every kind L3 admits is outside a real shadow ledger's boundary kinds, except ``REVIEW``,
    whose transformation form names an ``X`` only an admitted ``TASK_RESULT`` fixes."""

    def test_the_boundary_kinds_are_phase_fs(self) -> None:
        for kind in ("TASK_RESULT", "PLAN_ACCEPTANCE", "HUMAN_DECISION", "CHECK_EXECUTION"):
            self.assertNotIn(kind, BOUNDARY_KINDS_FOR_TEST, kind)
        self.assertIn("REVIEW", BOUNDARY_KINDS_FOR_TEST)

    def test_gated_lifts_only_a_bound_result(self) -> None:
        from types import SimpleNamespace
        from unittest import mock

        support = SimpleNamespace(s=SimpleNamespace(of_kind=lambda *k: [], submissions={}))
        with mock.patch("ssds.admission.engine.Workflow",
                        lambda s: SimpleNamespace(items=SimpleNamespace(of=lambda c: object() if c == "o" else None))):
            bound = {"kind": "TASK_RESULT", "target": {"task": "t"}, "binding": {"task": "t"}}
            self.assertFalse(gated({}, [bound], support, None))
            self.assertTrue(gated({}, [{**bound, "binding": None}], support, None), "R23")
            # gate-lift L7e (R108): integrations claiming their item obligation are lifted; a candidate claiming none
            # stays closed unless it is a principal's (L7f, R125; ``test_gate_lift_l7f``)
            self.assertTrue(gated({"candidates": ["c"]}, [bound], support, None), "no item claim")
            self.assertFalse(gated({"candidates": ["c"], "claims": ["o"]}, [bound], support, None), "L7e (R108)")


if __name__ == "__main__":
    unittest.main()


class SD152(unittest.TestCase):
    """SD-152 (Q-L7 (a)): a memory template's ``INCOMPLETE`` counts in ``outcome_consistent`` only if it also holds in
    the result's admission state (``X``'s frame at its position); one arising only later takes its own class's route
    (§16.11 (f)) and feeds no ``recurrence.discrepancy``."""

    def setUp(self) -> None:
        from .test_gate_lift_l2e import TemplateThree

        self.slots = TemplateThree().slots

    def flow(self):
        from .test_gate_lift_l2a import family
        from .test_gate_lift_l2e import Flow, blocks
        from .test_gate_lift_l2c import MemFlow  # noqa: F401 - the fixture's base

        return Flow(*blocks(), family("FF-001"), extra=TERMS)

    def classes(self, w, rid) -> dict[str, str]:
        return {h.template: h.cls for h in w.conformance(rid).hits if h.cls != "CLEAN"}

    def recurrences(self, w) -> list:
        return [o for o in w.obligations if isinstance(o.target, dict) and o.target.get("recurrence") == "discrepancy"]

    def test_a_has_staling_after_admission_is_incomplete_not_a_discrepancy(self) -> None:
        from .test_gate_lift_l2a import family
        from .test_gate_lift_l2e import blocks

        f = self.flow()
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001", "FF-001")))
        f.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"))
        w = f.w()
        self.assertEqual(self.classes(w, rid), {"OBLIGATION.has_fresh": "INCOMPLETE"})
        self.assertNotIn("DISCREPANCY", w.conformance(rid).classes)
        self.assertEqual(self.recurrences(w), [])

    def test_a_has_stale_at_admission_is_both(self) -> None:
        from .test_gate_lift_l2a import family
        from .test_gate_lift_l2e import blocks

        f = self.flow()
        k = f.at()
        has = f.has(k, "PC-001", "SP-001", "FF-001")
        f.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"))  # before the result's admission
        rid = f.submit_issued(k, self.slots(has))
        self.assertEqual(self.classes(f.w(), rid), {"OBLIGATION.has_fresh": "INCOMPLETE",
                                                   "FAITHFULNESS.outcome_consistent": "DISCREPANCY"})

    def test_a_corroborated_pem_unavailable_after_the_reader_recovers(self) -> None:
        from .test_gate_lift_l2a import ROOT_PATH, family, memory
        from .test_gate_lift_l2e import GARBAGE, UNAVAILABLE_SLOTS, Flow

        f = Flow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: GARBAGE})
        rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS)
        self.assertEqual(self.classes(f.w(), rid), {}, "corroborated at admission")
        f.sc.absorb({ROOT_PATH: memory(family("FF-001"))})  # the reader recovers
        w = f.w()
        self.assertEqual(set(self.classes(w, rid)), {"OBLIGATION.pem_unavailable_reason"})
        self.assertNotIn("DISCREPANCY", w.conformance(rid).classes)


class ResultAdoption(unittest.TestCase):
    """R32 at its owner (``result_adoptable``): a result's ``A`` with a candidate, each element its key's current
    delta with that value, one per key, no adverse disposition standing. Admission refuses the rest ``REF_ADOPTION``
    (``test_phase_f_step4c.FrameRecordsAtAdmission``)."""

    def test_each_rule(self) -> None:
        from ssds.admission.engine import result_adoptable

        from ._scenario import judgment
        from .test_phase_f_step4c import RecordsOnlyAdoption

        case = RecordsOnlyAdoption()
        sc = case.quarantined()
        element = case.element(sc)
        d = sc.derive()
        self.assertTrue(result_adoptable(d, [element]))
        self.assertFalse(result_adoptable(d, [dict(element, absorption="sha256:" + "0" * 64)]), "not the current delta")
        self.assertFalse(result_adoptable(d, [dict(element, value=["other.md"])]), "not the delta's value")
        self.assertFalse(result_adoptable(d, [element, element]), "S-8: two elements on one key")
        self.assertFalse(result_adoptable(d, [{"key": element["key"], "value": element["value"]}]), "S-8's form")
        adverse = judgment("INTAKE_DISPOSITION", {"absorption": element["absorption"], "key": ["doc", "scope"]},
                           "REJECT")
        self.assertFalse(result_adoptable(d, [element], [adverse]), "an adverse disposition carried by the request")
        sc.admit(adverse)
        self.assertFalse(result_adoptable(sc.derive(), [element]), "an adverse disposition standing (GR23)")

    def test_the_frame_adopts_with_a_candidate(self) -> None:
        """Structure no longer refuses an adoption with a candidate (revision 15 ends): the adopted key is ``ADOPTED``
        and validated as authored, while an adopted value that is not the observed delta revalidates."""

        from ssds.derivation import Frame, Transformation
        from ssds.ledger.read import transformation_id

        from ._fixtures import tree
        from .test_phase_f_step4c import LAYERED_FILES, RecordsOnlyAdoption

        case = RecordsOnlyAdoption()
        sc = case.quarantined()
        element = case.element(sc)
        cand = sc.add_tree(tree({**LAYERED_FILES, "more.md": "m\n", "src/a.py": "a = 2\n"}, case.WIDE))
        d = sc.derive()
        x = Transformation(transformation_id(sc.head, cand, [element]), sc.head, cand,
                           ((("doc", "scope"), element["value"]),))
        check = Frame(d.s.h, d.s.n, x, None).structural
        self.assertEqual(check.classes.get(("doc", "scope")), "ADOPTED")
        self.assertEqual(check.findings, ())
        wrong = Transformation("sha256:" + "a" * 64, sc.head, cand, ((("doc", "kind"), "D3"),))
        self.assertIn("STRUCT_REVALIDATE", {f.code for f in Frame(d.s.h, d.s.n, wrong, None).structural.findings})


class EchoRule(unittest.TestCase):
    """S-2b's six cases (``cases_gl_intake``, ``classify_key(Σ_n, decl(B), decl(T_n), decl(C))``) at the structural
    owner: the echo rule is the accepted rule (R35)."""

    def run_case(self, base_wide: bool, cand_value: str | None):
        """``Σ_n`` = the narrow scope (A), the observed head the wide one (B); ``B`` older (narrow) or ``T_n`` (wide);
        ``C`` = ``cand_value``: A, B or a third value C."""

        from ssds.derivation import Frame, Transformation
        from ssds.ledger.read import transformation_id

        from ._fixtures import tree
        from ._scenario import Scenario
        from .test_phase_f_step4c import LAYERED, LAYERED_FILES

        values = {"A": LAYERED, "B": LAYERED.replace('scope = [{ path = "doc.md" }]',
                                                  'scope = [{ path = "doc.md" }, { path = "more.md" }]'),
                  "C": LAYERED.replace('scope = [{ path = "doc.md" }]', 'scope = [{ path = "more.md" }]')}
        files = {**LAYERED_FILES, "more.md": "m\n"}
        sc = Scenario(LAYERED, files)
        older = sc.head
        sc.manifest = values["B"]
        sc.absorb({})  # a foreign widening: (doc, scope) in Q_n
        base = sc.head if base_wide else older
        cand = sc.add_tree(tree({**files, "src/a.py": "a = 2\n"}, values[cand_value]))
        d = sc.derive()
        frame = Frame(d.s.h, d.s.n, Transformation(transformation_id(base, cand), base, cand), None)
        return frame

    def outcome(self, frame) -> str:
        if not frame.exists and frame.merged is None:
            return "CONFLICT"
        codes = {f.code for f in frame.structural.findings}
        if "STRUCT_REVALIDATE" in codes:
            return "STRUCT_REVALIDATE"
        return {"CARRIED": "CARRIES", "REALIGNED": "REALIGNS", "AUTHORED": "AUTHORED"}.get(
            frame.structural.classes.get(("doc", "scope")), "?")

    def test_the_six_cases(self) -> None:
        for name, base_wide, cand, expected in (
                ("echo_of_foreign_value_from_older_base_revalidates", False, "B", "STRUCT_REVALIDATE"),
                ("untouched_key_from_older_base_carries", False, "A", "CARRIES"),
                ("rebased_candidate_carries_the_quarantine", True, "B", "CARRIES"),
                ("candidate_realigns_the_key", True, "A", "REALIGNS"),
                ("third_value_on_current_base_revalidates", True, "C", "STRUCT_REVALIDATE"),
                ("both_sides_changed_differently_is_a_conflict", False, "C", "CONFLICT")):
            with self.subTest(name):
                self.assertEqual(self.outcome(self.run_case(base_wide, cand)), expected)


from .test_phase_f_step10b import Served  # noqa: E402 - the real composition's fixture


class RealComposition(Served):
    """R25 through ``cli.py``'s entry policy: each kind L3 admits is refused at a real shadow ledger's boundary and
    logged, and nothing is appended; a ``REVIEW`` of a transformation, passing or not, passes the boundary and is
    refused ``REF_TRANSFORMATION`` at step 2, as before L3 (GR13's guard)."""

    def test_each_kind_l3_admits_is_refused_at_the_boundary(self) -> None:
        from ssds.admission.engine import BoundaryRefused

        admission = self.composition().admission()
        before = len(self.entries())
        h = self.human()
        kinds = [record("TASK_RESULT", target={"task": "t"}, outcome="COMPLETE", fields={"slots": {}}, actor=h),
                 record("PLAN_ACCEPTANCE", target={"units": ["code"]}, outcome="ACCEPTED", actor=h,
                        fields={"objective": {"unit": "code", "rev": "sha256:" + "1" * 64}, "items": []}),
                 record("HUMAN_DECISION", target={"obligation": "sha256:" + "2" * 64}, outcome="ACCEPT", actor=h),
                 record("CHECK_EXECUTION", target={"obligation": "o1", "candidate": "0" * 40}, outcome="CLEAN",
                        fields={"template": "T.x"}, actor=h)]
        for rec in kinds:
            with self.subTest(kind=rec["kind"]):
                with self.assertRaises(BoundaryRefused):
                    admission.admit(self.human_request(rec), self.head())
        self.assertEqual(len(self.entries()), before, "nothing appended")
        self.assertEqual(len(self.logged("boundary.jsonl")), len(kinds), "each refusal logged")

    def test_a_review_of_a_transformation_is_refused_as_before(self) -> None:
        admission = self.composition().admission()
        x = "sha256:" + "7" * 64
        for outcome in ("PASS", "NO_PASS"):
            with self.subTest(outcome=outcome):
                rec = record("REVIEW", target={"transformation": x}, outcome=outcome, actor=self.human(),
                             frame={"transformation": x})
                decision = admission.admit(self.human_request(rec), self.head())
                self.assertEqual(dict(decision.refused).get(rec["id"]), ("REF_TRANSFORMATION",), decision)
                self.assertEqual(decision.admitted, ())
