"""F-W1: register §4.3 (SD-46) requires every unit of W; Manual §5.10 (b) retains work
across an empty or partial re-dispatch. Signed Admission and real scratch publisher, never a real ledger (F1).
The oracle is explicit retained bytes and their producing integrations, not judged_content.
"""
from __future__ import annotations

from ssds.derivation.frames import frame_of, transformation_of
from ssds.derivation import Workflow, trial
from ssds.dispatcher.requests import integration_request
from ssds.ledger.read import read_chain
from ._fixtures import admission_body, record
from ._scenario import content
from .test_gate_lift_l9c import ItemLevelBuild, NONE_FOUND
from .test_gate_lift_l8b import partition_spent


class RetainedWork(ItemLevelBuild):
    EXTRA_FILES = {**ItemLevelBuild.EXTRA_FILES, "notes/a.md": "Legacy.\n"}
    BLOCK = ItemLevelBuild.BLOCK.replace('["records.md"]', '["records.md", "notes/"]')
    EXTRA_UNITS = ItemLevelBuild.EXTRA_UNITS + '''
[[unit]]
id = "notes"
kind = "EVIDENCE_RECORD"
role = "composite"
scope = [{ prefix = "notes/" }]
[[unit]]
id = "notes.a"
subject = false
part_of = "notes"
scope = [{ path = "notes/a.md" }]
'''

    def reopened(self):
        partition_spent(self, ["records.md", "notes/"])
        _, x = self.work_part(0, {"records.md": "# Records\nRetained.\n", "notes/a.md": "First.\n"})
        review = next(r for r in self.derive().s.of_kind("REVIEW")
                      if self.derive().s.record(r)["target"].get("transformation") == x)
        challenge = record("CHALLENGE", target={"record": review}, actor=self.human(),
                           fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"})
        self.assertEqual(self.by_human(challenge).decision, "ACCEPT")
        upheld = record("ADJUDICATION", target={"record": challenge["id"]}, outcome="UPHELD", actor=self.human())
        attested = record("NON_AUTHORSHIP_ATTESTATION", target={"record": upheld["id"]}, outcome="NOT_AUTHOR",
                          actor=self.human())
        self.assertEqual(self.by_human(upheld, attested).decision, "ACCEPT")
        self.assertEqual(self.w().s.status1(review), "REVOKED")
        self.assertEqual(self.w().items.all[0].parts[0].discharge(), "OPEN")
        return self.derive().s.view.rev("records")

    def redispatched(self, files, complete, contained=False, pending_move=False):
        retained = self.reopened()
        issued = self.issue_for(self.w().items.all[0].parts[0].obligation)
        result, x = self.part_result(issued, files)
        self.assertEqual(self.put(self.signed(issued, [result])).decision, "ACCEPT")
        s = self.derive().s
        frame = frame_of(s, transformation_of(s, x))
        expected = frozenset({("records", retained), ("notes", frame.view.rev("notes")),
                              ("notes.a", frame.view.rev("notes.a"))})
        basis = [content("plan.work.item", s.view.rev("plan.work.item"))]
        if files:
            basis += [content(u, frame.view.rev(u)) for u in ("notes", "notes.a")]
        if complete:
            basis += [content(u, r) for u, r in sorted(expected) if not contained or u != "notes.a"]
        req, review, _ = self.reviewer_request(x, self.verdict(x, basis=basis), slots=NONE_FOUND)
        got = self.put(req)
        if not complete:
            # SD-244, revision 11 row 3: RN9 is now refused at Admission, retained W included.
            self.assertEqual(dict(got.refused).get(review["id"]), ("REVIEW_BASIS_MINIMUM",), got)
            self.assertNotIn(review["id"], self.state().records)
            self.assertIsNone(self.w().answer(self.review_obligation(x)))
            # SD-244/SD-46: restore F-W1's direct part-consumer check, removed
            # when C started refusing this review. A pre-C partial-basis history
            # must still read the full retained W, independently of Admission.
            chain = read_chain(self.ledger, "demo")
            entry = admission_body(len(chain.entries), self.head(), result["target"]["candidate"],
                                   records=[review], integrates=x)
            historical = Workflow(trial(chain, self.trees, entry, None, None, self.graph))
            p = historical.items.all[0].parts[0]
            self.assertEqual(historical.d.j.judged_content(review["id"]), expected)
            self.assertFalse(historical.covers_outputs(review["id"], x))
            self.assertEqual(p.predicate_terms["review"], 0, "SD-244: retained W at the part consumer")
            self.assertEqual(p.discharge(), "OPEN")
            req, _, _ = self.reviewer_request(x, self.verdict(x, basis=basis +
                [content(u, r) for u, r in sorted(expected)]), slots=NONE_FOUND)
            self.assertEqual(self.put(req).decision, "ACCEPT")
            got = self.put(integration_request(issued, result["target"]["candidate"], len(self.entries()) - 1, self.head()))
            self.assertEqual(got.decision, "ACCEPT", got)
            return x, review["id"]
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertEqual(w.s.view.rev("records"), retained, "the explicitly integrated retained bytes")
        self.assertEqual(w.d.j.judged_content(review["id"]), expected)
        o = self.review_obligation(x)
        self.assertEqual(w.covers_outputs(review["id"], x), complete)
        self.assertEqual(w._qualifies(o, review["id"]), complete, "the REVIEW(X) consumer itself")
        self.assertEqual(w.discharge(o), "DISCHARGED" if complete else "OPEN")
        if pending_move:
            # SD-244, invariant (v): an admitted head cannot re-read coverage in its new frame.
            self.foreign({"notes/a.md": "Moved container while X is pending.\n"})
            self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
            self.assertTrue(self.w().covers_outputs(review["id"], x))
            return x, review["id"]
        got = self.put(integration_request(issued, result["target"]["candidate"], len(self.entries()) - 1, self.head()))
        self.assertEqual(got.decision, "ACCEPT" if complete else "REJECT", got)
        self.assertEqual(self.w().items.all[0].parts[0].discharge(), "DISCHARGED")
        return x, review["id"]

    def test_empty_redispatch_missing_retained_content_cannot_discharge(self):
        self.redispatched({}, False)

    def test_empty_redispatch_with_full_minimum_discharges(self):
        self.redispatched({}, True)

    def test_partial_redispatch_missing_retained_content_cannot_discharge(self):
        self.redispatched({"notes/a.md": "Second.\n"}, False)

    def test_partial_redispatch_with_full_minimum_discharges(self):
        self.redispatched({"notes/a.md": "Second.\n"}, True)

    def test_retained_content_is_covered_by_its_container_at_X(self):
        # I2: the notes entry covers retained notes.a; it is not individually listed in the review.
        x, review = self.redispatched({}, True, contained=True)
        # Manual §5.10 (b): id(X) fixes W and its containment reading. A later moved container
        # makes support stale, but cannot retroactively change this review's coverage minimum.
        self.foreign({"notes/a.md": "Later foreign content.\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        self.assertTrue(self.w().covers_outputs(review, x))
        self.assertEqual(self.w().items.all[0].parts[0].discharge(), "OPEN")

    def test_pending_review_coverage_does_not_flip_at_a_later_admitted_head(self):
        self.redispatched({}, True, contained=True, pending_move=True)
