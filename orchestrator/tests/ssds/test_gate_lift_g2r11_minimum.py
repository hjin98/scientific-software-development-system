"""Revision 11 row 3 (SD-244): C refuses the coverless passing work members.
Signed Admission on scratch ledgers. No answer-side skip; pre-C records remain readable.
"""
from ssds.admission.checks import REASONS
from ssds.derivation import Workflow, trial
from ssds.ledger.read import read_chain
from ._fixtures import admission_body, record
from .test_gate_lift_l9_review_family import RevokedAloneBuild
from .test_gate_lift_l9c import ItemLevelBuild, NONE_FOUND
from .test_gate_lift_l8b import partition_spent
from .test_gate_lift_l7f_contract import ContractLedger, CAUSE


class ItemMinimum(RevokedAloneBuild):
    def review_obligation(self, x):
        return next(o for o in self.workflow().obligations if o.kind == "REVIEW" and o.target == {"transformation": x})

    def test_p3_and_human_coverless_pass_refused_then_completed(self):
        o = self.review_obligation(self.x)
        reviewer = self.issue_for(o)
        deficient = self.bind(record("REVIEW", target=o.target, frame={"transformation": self.x}, outcome="PASS"), reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(NONE_FOUND)}), reviewer)
        got = self.admit(self.signed(reviewer, [deficient, own]))
        self.assertEqual(dict(got.refused).get(deficient["id"]), ("REVIEW_BASIS_MINIMUM",), got)
        self.assertIsNone(self.workflow().answer(o), "SD-244: P3's independent bound answer was refused")
        # Rejection retains no permissive task result. End that task in a separate signed
        # records-only request, then the real serve pass frees the obligation for a new judge.
        got = self.admit(self.signed(reviewer, [own]))
        self.assertIn(own["id"], got.admitted, "the reviewer task ended without an admitted judgment (§10.3)")
        finished = self.serve().run().finished
        self.assertIn(reviewer.envelope["task_id"], [t["task_id"] for t in finished])
        bad = record("REVIEW", target={"transformation": self.x}, frame={"transformation": self.x},
                     outcome="PASS", actor=self.human())
        req = self.request([bad], base_position=len(self.entries()) - 1)
        from ssds.admission.request import request_message
        from ._fixtures import sshsig
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admit(req)
        self.assertEqual(dict(got.refused).get(bad["id"]), ("REVIEW_BASIS_MINIMUM",), got)
        self.assertIn("REVIEW_BASIS_MINIMUM", REASONS)
        self.assertIsNone(self.workflow().answer(o))
        self.assertEqual(self.workflow().readiness(o).state, "READY")
        self.review()
        self.assertEqual(self.workflow().discharge(o), "DISCHARGED")
        self.assertEqual(self.composed().admit(self.integrating_request()).decision, "ACCEPT")

    def test_pre_c_coverless_pass_remains_answer_but_discharges_nothing(self):
        # Explicit historical trial; C never retroactively filters already admitted fixture history (SD-244).
        o = self.review_obligation(self.x)
        reviewer = self.issue_for(o)
        old = self.bind(record("REVIEW", target=o.target, frame={"transformation": self.x}, outcome="PASS"), reviewer)
        chain = read_chain(self.ledger, "demo")
        entry = admission_body(len(chain.entries), self.head(), self.head(), records=[old])
        w = Workflow(trial(chain, self.trees, entry, None, None, self.graph))
        self.assertEqual(w.answer(o), old["id"])
        self.assertEqual(w.discharge(o), "OPEN")
        # SD-244 requires the item predicate to read that same minimum too. A pre-C
        # integration trial is history-read evidence only, never sent to Admission/published.
        entry = admission_body(len(chain.entries), self.head(), self.cand, records=[old], integrates=self.x)
        integrated = Workflow(trial(chain, self.trees, entry, None, None, self.graph))
        item = integrated.items.all[0]
        self.assertEqual(item.predicate_terms["review"], 0, "SD-244/SD-46: pre-C coverless review supports no item")
        self.assertEqual(item.discharge(), "OPEN")

    def test_c_exempts_adverse_and_subject_judgments(self):
        # SD-244 scope; §5.10(d) permits the coverless objection by existence.
        state = self.workflow().s
        target = dict(zip(("subject", "scope_id", "rev"), state.subject_triple("plan.work")))
        for kind in ("REVIEW", "ACCEPTANCE"):
            rec = record(kind, target=target, outcome="PASS", actor=self.human())
            self.human_records([rec])
            self.assertIn(rec["id"], self.workflow().s.records)
        adverse = record("REVIEW", target={"transformation": self.x}, frame={"transformation": self.x},
                         outcome="NO_PASS", actor=self.human())
        self.human_records([adverse])
        self.assertIn(adverse["id"], self.workflow().s.records)


class PartMinimum(ItemLevelBuild):
    def test_p6_refused_then_covering_review_integrates(self):
        partition_spent(self)
        issued = self.issue_for(self.w().items.all[0].parts[0].obligation)
        result, x = self.part_result(issued, {"records.md": "# Records\nPart.\n"})
        self.assertEqual(self.put(self.signed(issued, [result])).decision, "ACCEPT")
        req, bad, _ = self.reviewer_request(x, self.verdict(x, basis=[]), slots=NONE_FOUND)
        self.assertEqual(dict(self.put(req).refused).get(bad["id"]), ("REVIEW_BASIS_MINIMUM",))
        req, good, _ = self.reviewer_request(x, self.part_verdict(x), slots=NONE_FOUND)
        self.assertEqual(self.put(req).decision, "ACCEPT")
        from ssds.dispatcher.requests import integration_request
        self.assertEqual(self.put(integration_request(issued, result["target"]["candidate"],
                                                     len(self.entries()) - 1, self.head())).decision, "ACCEPT")


class PrincipalMinimum(ContractLedger):
    def test_p4_refused_then_covering_review_integrates(self):
        _, x, cand, issued = self.pending_x()
        req, bad, _ = self.reviewer_request(x, self.verdict(x, uncertainty={"obligation": self.o.id, "cause": CAUSE}, basis=[]))
        got = self.put(req)
        self.assertEqual(dict(got.refused).get(bad["id"]), ("REVIEW_BASIS_MINIMUM",), got)
        self.assertEqual(self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})[0].decision, "ACCEPT")
        self.assertEqual(self.put(self.integrating(issued, cand)).decision, "ACCEPT")
