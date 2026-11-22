"""Gate-lift plan L4e: re-attestation and the review's route (plan §4.6, "L4 detailed"; the integration design I3,
I4; SD-166; readings R40, R41, R44, R46, R47).

* A pending candidate's current result going stale derives ``REVALIDATE(x)``, held by the implementer and not a
  judgment (R44), waiting on ``PLAN_ACCEPT`` for an uncovered loosening (SD-52) and on the restoring route where
  re-attestation cannot restore (design N3).
* Its answer ``x2`` re-submits exactly ``X``, joins the enactment, becomes the current result (R46) and is no
  iteration; its contract is the item's current, covered revision at the envelope's issue position, restricted to a
  part's share (§13.7; check B3). A non-``COMPLETE`` one ends ``X`` (I1 end 4); an investigator's stale result ends
  ``X`` (I3's interim).
* I4: the review waits on ``REVALIDATE(x)``; once ``x2`` is admitted, ``REVALIDATE(review)``; a context move that
  stales only the review derives it directly.
* Admission (a real ledger): a re-attestation under a narrowed scope is admitted (R41's key-only context); a
  non-re-attestation with a different scope is still refused; a record-authored ``item_key`` that differs is refused;
  a content-changing re-attestation is refused ``REF_TRANSFORMATION`` with its never-lost records salvaged; ``x3``
  bound to ``REVALIDATE(x2)`` derives ``X``'s key.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import json
import unittest

from ssds.admission.checks import producing_context
from ssds.derivation import current_result, is_reattestation
from ssds.derivation.reattest import revalidate_id
from ssds.derivation.workflow import IMPLEMENTER, READY, REVIEWER, WAITING
from ssds.ledger.read import with_id

from ._fixtures import commit, record
from ._scenario import Scenario, agent, content, fresh, judgment, store
from .test_gate_lift_l3c import PLAIN, PlanLedger
from .test_gate_lift_l4e_r41 import fixture_key
from .test_lint import FILES, MANIFEST, item_block, plan_text
from .test_routes import SLOTS, Flow, document_item


def item_plan(budget: int = 3, write_scope: str = '["records.md"]') -> str:
    return document_item(budget=budget, write_scope=write_scope)


class Reattesting(Flow):
    """The Flow item, its results carrying a ``content`` entry on the item revision they bind, so an amendment of
    the item makes them stale (the design I3's "an R1 tightening changed the item revision")."""

    def __init__(self, budget: int = 3, write_scope: str = '["records.md"]') -> None:
        self.sc = Scenario(MANIFEST, {**FILES, "plans/work.md": item_plan(budget, write_scope)})
        self.accept_plan()
        self.counter = 0

    def submit_x(self, files: dict[str, str] | None = None, role: str = "IMPLEMENTER", extra_basis=()) -> tuple:
        self.counter += 1
        task = f"task-{self.counter}"
        base, cand, x, _ = self._candidate(files or {"records.md": "# Records\nThe solver adapts.\n"})
        item = self.item()
        rev = self.sc.rev("plan.work.item")
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": SLOTS}, basis=[content("plan.work.item", rev), *extra_basis])
        result["binding"] = dict(fresh(agent("maker"), task), obligation=item.obligation.id, role=role,
                                 item={"unit": "plan.work.item", "rev": rev})
        result = with_id(result)
        self.sc.admit(result)
        return x, cand, result

    def reattest(self, x_record: dict, revalidate, outcome: str = "COMPLETE", candidate: str | None = None) -> dict:
        """A re-attestation: a new task bound to ``revalidate``, its envelope issued at the head before it."""

        self.counter += 1
        task = f"task-{self.counter}"
        envelope = store(self.sc, {"envelope": {"issued_at_position": self.sc.position - 1}})
        target = dict(x_record["target"], task=task)
        if candidate is not None:
            from ssds.ledger.read import transformation_id

            target.update(candidate=candidate, transformation=transformation_id(target["base"], candidate))
        result = record("TASK_RESULT", target=target, outcome=outcome, actor=agent("maker"), actor_class="AGENT",
                        frame={"transformation": target["transformation"]}, fields={"slots": SLOTS},
                        basis=[content("plan.work.item", self.sc.rev("plan.work.item"))])
        result["binding"] = dict(fresh(agent("maker"), task), obligation=revalidate.id, envelope=envelope)
        result = with_id(result)
        self.sc.admit(result)
        return result

    def tighten(self, **kwargs) -> None:
        self.sc.absorb({"plans/work.md": item_plan(**kwargs)})

    def revalidations(self, kind: str = "TASK_RESULT") -> list:
        w = self.w()
        return [o for o in w.obligations if o.kind == "REVALIDATE"
                and w.s.record(o.target["record"])["kind"] == kind]

    def review_of(self, x: str):
        (o,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        return o


class Revalidation(unittest.TestCase):
    """The design I3: ``REVALIDATE(x)`` and its answer."""

    def test_a_tightening_derives_revalidate_held_by_the_implementer(self) -> None:
        f = Reattesting()
        x, _, result = f.submit_x()
        self.assertEqual(f.revalidations(), [], "a current result derives none")
        f.tighten(budget=2)  # R1: the budget is tightenable, the prose and fixed fields unchanged (§13.4)
        (o,) = f.revalidations()
        w = f.w()
        item = f.item()
        self.assertEqual((o.holder, o.target, o.params), (IMPLEMENTER, {"record": result["id"]},
                                                          {"for": item.obligation.id}), "R44: its own result")
        self.assertEqual(o.id, revalidate_id(result["id"], item.obligation.id))
        self.assertEqual(w.readiness(o).state, READY)
        self.assertFalse(w.judged(o), "R44: not a judged kind, so independence does not apply")
        self.assertFalse(w.briefing.r3(o), "an implementer's task, not a human decision")
        self.assertEqual(f.route(), "pending-candidate", "X stays pending")
        review = w.readiness(f.review_of(x))
        self.assertEqual(review.state, WAITING)
        self.assertIn(f"REVALIDATE: {o.id}", " ".join(review.waiting_on), "I4: the review waits on REVALIDATE(x)")

    def test_x2_becomes_current_without_an_iteration(self) -> None:
        """R46; §10.3 counts results bound to the item obligation; the budget is not spent (the design's budget
        rule); the tightened contract's checks are run (§4.1)."""

        f = Reattesting()
        x, _, result = f.submit_x()
        f.tighten(budget=2)
        (o,) = f.revalidations()
        x2 = f.reattest(result, o)
        w = f.w()
        item = f.item()
        self.assertTrue(is_reattestation(w.s, x2))
        self.assertEqual(current_result(w.s, x), x2["id"])
        self.assertEqual(item.iterations, 1, "x2 is no iteration")
        self.assertFalse(item.budget_spent)
        self.assertEqual(f.revalidations(), [], "x is no longer depended on: REVALIDATE(x) ends (§10.2)")
        self.assertEqual(f.route(), "pending-candidate")
        contract, _, why = w.conformance(x2["id"]).contract
        self.assertEqual((contract.budget, why), (2, ""), "the item's current revision at the envelope's issue")
        self.assertTrue(w.conformance(x2["id"]).clean)
        self.assertEqual(w.readiness(f.review_of(x)).state, READY, "the review no longer waits")

    def test_x3_follows_by_the_same_rule(self) -> None:
        f = Reattesting(budget=5)
        x, _, result = f.submit_x()
        f.tighten(budget=4)
        x2 = f.reattest(result, f.revalidations()[0])
        f.tighten(budget=3)
        (o,) = f.revalidations()
        self.assertEqual(o.target, {"record": x2["id"]}, "REVALIDATE(x2), x2 the current result")
        self.assertEqual(o.id, revalidate_id(x2["id"], f.item().obligation.id))
        x3 = f.reattest(x2, o)
        self.assertEqual(current_result(f.w().s, x), x3["id"])
        self.assertEqual(f.item().iterations, 1)

    def test_an_uncovered_loosening_waits_on_plan_accept_and_a_covered_one_dispatches(self) -> None:
        """The design I3 (check B6), SD-52: a loosened revision is not issuable until a plan acceptance covers it."""

        f = Reattesting(budget=3)
        f.submit_x()
        f.tighten(budget=5)  # a loosening of a tightenable field: the obligation keeps its identity (SD-52)
        (o,) = f.revalidations()
        readiness = f.w().readiness(o)
        self.assertEqual(readiness.state, WAITING)
        self.assertTrue(any(w.startswith("PLAN_ACCEPT") for w in readiness.waiting_on), readiness)
        f.accept_plan()
        (o,) = f.revalidations()
        self.assertEqual(f.w().readiness(o).state, READY)

    def test_a_non_complete_reattestation_ends_x(self) -> None:
        """The design I3: "if x2's outcome is not COMPLETE ... I1's end 4 applies"."""

        f = Reattesting()
        _, _, result = f.submit_x()
        f.tighten(budget=2)
        f.reattest(result, f.revalidations()[0], outcome="PARTIAL")
        item = f.item()
        self.assertEqual(item.candidate_end[0], "4 re-attestation not COMPLETE")
        self.assertEqual(f.route(), "re-dispatch")
        self.assertEqual(f.revalidations(), [], "R47: nothing about an ended X")

    def test_an_investigator_result_stale_ends_x(self) -> None:
        """I3's interim: §12.3's investigator row lists no REVALIDATE, so its stale result ends X (I1 end 4)."""

        f = Reattesting()
        f.submit_x(role="INVESTIGATOR")
        f.tighten(budget=2)
        self.assertEqual(f.item().candidate_end[0], "4 investigator result stale")
        self.assertEqual(f.revalidations(), [])

    def test_a_narrowing_the_write_set_leaves_is_end_5_not_revalidate(self) -> None:
        """R40: end 5 is derived before REVALIDATE(x) is ready, so no REVALIDATE is ready whose answer step 3
        must refuse."""

        f = Reattesting(write_scope='["records.md", "loose.txt"]')
        f.submit_x({"records.md": "# Records\nmine\n", "loose.txt": "mine\n"})
        self.assertIsNone(f.item().candidate_end, "clean and within scope at its admission")
        admitted = f.sc.position - 1
        f.tighten(write_scope='["records.md"]')
        self.assertEqual(f.item().candidate_end[1], admitted + 1, "at the narrowing, never backdated (check K1)")
        self.assertEqual(f.item().candidate_end[0], "5 out of scope")
        self.assertEqual(f.revalidations(), [])

    def test_a_content_changing_answer_is_no_reattestation(self) -> None:
        """The design I3: a different candidate is a content change, never X's current result."""

        f = Reattesting()
        x, _, result = f.submit_x()
        f.tighten(budget=2)
        _, other, _, _ = f._candidate({"records.md": "# Records\nchanged\n"})
        changed = f.reattest(result, f.revalidations()[0], candidate=other)
        w = f.w()
        self.assertFalse(is_reattestation(w.s, changed))
        self.assertEqual(current_result(w.s, x), result["id"])


class TheReview(unittest.TestCase):
    """The design I4."""

    def test_the_review_waits_then_revalidate_review_names_x2(self) -> None:
        f = Reattesting()
        x, cand, result = f.submit_x()
        review = f.review(x, cand, "PASS")  # its basis names the item revision too (test_routes.Flow.review)
        f.tighten(budget=2)
        (rx,) = f.revalidations()
        (rr,) = f.revalidations("REVIEW")
        w = f.w()
        self.assertEqual((rr.holder, rr.target), (REVIEWER, {"record": review["id"]}))
        self.assertTrue(w.judged(rr), "REVALIDATE of a review stays a reviewer's, judged (R44)")
        self.assertIn(f"REVALIDATE: {rx.id}", " ".join(w.readiness(rr).waiting_on), "the task result's first")
        x2 = f.reattest(result, rx)
        (rr,) = f.revalidations("REVIEW")
        self.assertEqual(f.w().readiness(rr).state, READY, "once x2 is admitted, REVALIDATE(review)")
        view = f.sc.view(cand)
        again = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("checker"), actor_class="AGENT",
                         basis=[content("records", view.rev("records")),
                                content("plan.work.item", f.sc.rev("plan.work.item")),
                                {"mode": "record", "target": {"record": x2["id"]}, "class": "EXACT"}],
                         frame={"transformation": x}, binding=dict(fresh(agent("checker"), "re-review"),
                                                                   obligation=rr.id))
        f.sc.admit(again)
        self.assertEqual(f.revalidations("REVIEW"), [], "a current passing review of X: nothing depends on the old")

    def test_a_context_move_that_stales_only_the_review(self) -> None:
        f = Reattesting()
        x, cand, _ = f.submit_x()
        view = f.sc.view(cand)
        review = judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("checker"), actor_class="AGENT",
                          basis=[content("records", view.rev("records")), content("design", view.rev("design")),
                                 content("plan.work.item", f.sc.rev("plan.work.item"))],
                          frame={"transformation": x}, binding=fresh(agent("checker"), "review"))
        f.sc.admit(review)
        f.sc.absorb({"design.md": "# Design\nmoved\n"})  # the review's context, not the result's
        self.assertEqual(f.revalidations(), [], "the result is current")
        (rr,) = f.revalidations("REVIEW")
        self.assertEqual((rr.target, f.w().readiness(rr).state), ({"record": review["id"]}, READY))

    def test_an_ended_x_derives_no_revalidation(self) -> None:
        """R47: after X ends (here end 3, the own-unit move), none of these is derived."""

        f = Reattesting()
        x, cand, _ = f.submit_x()
        f.review(x, cand, "PASS")
        f.sc.absorb({"records.md": "# Records\nThe solver adapts.\n", "plans/work.md": item_plan(budget=2)})
        self.assertEqual(f.item().candidate_end[0], "3 own-unit move")
        self.assertEqual((f.revalidations(), f.revalidations("REVIEW")), ([], []))


class Partitioned(unittest.TestCase):
    def test_a_part_reattests_under_its_share(self) -> None:
        """Check B3, §13.7: the part's contract is the item's restricted mechanically to its share, at the
        envelope's issue (``Conformance._reattestation_contract``)."""

        from .test_partition import PartFlow

        f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        part = f.item().parts[0]
        rev = f.sc.rev("plan.work.item")
        f.counter += 1
        base, cand, x, _ = f._candidate({"records.md": "# Records done\n"})
        result = record("TASK_RESULT", target={"task": "part", "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": SLOTS}, basis=[content("plan.work.item", rev),
                                                        content("design", f.sc.rev("design"))])
        result["binding"] = dict(fresh(agent("maker"), "part"), obligation=part.obligation.id,
                                 item={"unit": "plan.work.item", "rev": rev})
        result = with_id(result)
        f.sc.admit(result)
        # a context move, not an amendment: the budget-spent decision is keyed on the item revision, so an
        # amendment asks for a new decision and the parts go with the old one (recorded at L4e, outside its scope)
        f.sc.absorb({"design.md": "# Design\nmoved\n"})
        w = f.w()
        (o,) = [o for o in w.obligations if o.kind == "REVALIDATE"]
        self.assertEqual(o.params, {"for": part.obligation.id})
        x2 = Reattesting.reattest(f, result, o)  # the same helper over the PartFlow scenario
        contract, _, why = f.w().conformance(x2["id"]).contract
        self.assertEqual(why, "")
        self.assertEqual((contract.write_scope, tuple(c.id for c in contract.obligations)), (("records",), ("o1",)))


WIDE = PLAIN.replace('write_scope = ["records.md"]', 'write_scope = ["records.md", "records"]')


class AtAdmission(PlanLedger):
    """A real Admission ledger: the result, an absorbed R1 narrowing, and the re-attestation's request."""

    BLOCK = WIDE

    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.o = self.item_obligation()
        issued = self.issue_for(self.o)
        result, self.x = self.submission(issued)
        self.result = self.with_item_entry(result, issued)
        decision = self.admit(self.signed(issued, [self.result]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)

    def with_item_entry(self, result: dict, issued) -> dict:
        rev = self.derive().s.view.rev("plan.work.item")
        return self.bind(with_id({**result, "basis": [content("plan.work.item", rev)]}), issued)

    def move(self, block: str) -> None:
        (self.product / "plans/work.md").write_text(plan_text(block))
        self.admission.absorb(self.entries(), commit(self.product, "amend the item"))

    def revalidate(self):
        w = self.w()
        (o,) = [o for o in w.obligations if o.kind == "REVALIDATE"]
        self.assertEqual(w.readiness(o).state, READY)
        return o

    def answer(self, of: dict, o, **binding) -> tuple[dict, object]:
        issued = self.issue_for(o)
        target = {**of["target"], "task": issued.envelope["task_id"]}
        rec = self.with_item_entry(with_id({**of, "target": target}), issued)
        if binding:
            rec = with_id({**rec, "binding": {**rec["binding"], **binding}})
        return rec, issued

    def test_a_reattestation_under_a_narrowed_scope_is_admitted(self) -> None:
        """R41: its context is (X, item_key), so the narrowed scope does not refuse it (I3, SD-166)."""

        self.move(PLAIN)
        x2, issued = self.answer(self.result, self.revalidate())
        decision = self.admit(self.signed(issued, [x2]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        s = self.derive().s
        self.assertEqual(current_result(s, self.x), x2["id"])
        self.assertEqual(producing_context(s, x2), ((self.x, ("records.md",), fixture_key()), ()))
        contract = self.w().conformance(x2["id"]).contract[0]
        self.assertEqual(contract.write_scope, ("records.md",), "the narrowed scope is the resolved contract's")

    def test_a_non_reattestation_with_a_different_scope_is_still_refused(self) -> None:
        """R41: every other result keeps (write_scope, item_key) (Phase F 4c-iii; different_scope_refused)."""

        self.move(PLAIN)
        issued = self.issue_for(self.item_obligation())
        ordinary = self.bind(with_id({**self.result, "target": {**self.result["target"],
                                                                 "task": issued.envelope["task_id"]}}), issued)
        decision = self.admit(self.signed(issued, [ordinary]))
        self.assertEqual(dict(decision.refused).get(ordinary["id"]), ("REF_PRODUCING_CONTEXT",), decision)

    def test_an_authored_item_key_that_differs_is_refused(self) -> None:
        self.move(PLAIN)
        x2, issued = self.answer(self.result, self.revalidate(), item_key="sha256:" + "0" * 64)
        decision = self.admit(self.signed(issued, [x2]))
        self.assertEqual(dict(decision.refused).get(x2["id"]), ("REF_PRODUCING_CONTEXT",), decision)

    def test_a_content_changing_reattestation_is_refused_and_its_findings_salvaged(self) -> None:
        """The design I3: refused REF_TRANSFORMATION, its never-lost records salvaged."""

        from .test_admission_requests import finding
        from ssds.ledger.read import transformation_id

        self.move(PLAIN)
        o = self.revalidate()
        issued = self.issue_for(o)
        other = self.candidate({"records.md": "# Records\nChanged.\n"})
        base = self.result["target"]["base"]
        target = {**self.result["target"], "task": issued.envelope["task_id"], "candidate": other,
                  "transformation": transformation_id(base, other)}
        changed = self.with_item_entry(with_id({**self.result, "target": target,
                                                "frame": {"transformation": target["transformation"]}}), issued)
        report = self.bind(finding(units=("records",), note="kept"), issued)
        decision = self.admit(self.signed(issued, [changed, report]))
        self.assertEqual(dict(decision.refused).get(changed["id"]), ("REF_TRANSFORMATION",), decision)
        self.assertIn(report["id"], decision.admitted, "the never-lost records are salvaged")
        self.assertEqual(current_result(self.derive().s, self.x), self.result["id"])

    def test_the_runner_checks_what_x2_s_contract_adds(self) -> None:
        """S2, R46: Admission's R22 check reads X's current contract, so evidence for a check a tightening added is
        admitted in frame X."""

        from .test_gate_lift_l3c import MUTATION

        tight = item_block(kind="DOCUMENT", write_scope='["records.md", "records"]', affected='["records.md"]',
                           o1_verifier='"REVIEW"', secondary=f'[ {{ check = "{MUTATION}", params = {{ threshold = 1 }} }} ]',
                           dependencies="{}")
        self.move(tight)
        x2, issued = self.answer(self.result, self.revalidate())
        self.assertEqual(self.admit(self.signed(issued, [x2])).refused, ())
        check = record("CHECK_EXECUTION", target={"obligation": "o1", "candidate": self.result["target"]["candidate"]},
                       outcome="CLEAN", fields={"template": MUTATION, "params": {"threshold": 1}},
                       frame={"transformation": self.x}, actor=f"machinery:runner-ci@{self.runner.key_id}",
                       actor_class="MACHINERY")
        decision = self.by_runner(check)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)

    def test_an_answer_submitting_an_already_submitted_candidate_is_refused(self) -> None:
        """S3, the design I3: a content change is refused REF_TRANSFORMATION even when the candidate it submits is
        fixed by an earlier result."""

        issued_w = self.issue_for(self.item_obligation())
        earlier, _ = self.submission(issued_w, files={"records.md": "# Records\nFirst.\n"})
        earlier = self.with_item_entry(with_id({**earlier, "outcome": "PARTIAL"}), issued_w)  # W, an iteration
        decision = self.admit(self.signed(issued_w, [earlier]))
        self.assertEqual(decision.refused, ())
        issued = self.issue_for(self.item_obligation())
        again, self.x = self.submission(issued, files={"records.md": "# Records\nSecond.\n"})
        again = self.with_item_entry(again, issued)
        self.assertEqual(self.admit(self.signed(issued, [again])).refused, ())
        self.move(PLAIN)
        o = self.revalidate()
        self.assertEqual(o.target, {"record": again["id"]})
        answer, issued = self.answer(with_id({**earlier, "outcome": "COMPLETE"}), o)
        decision = self.admit(self.signed(issued, [answer]))
        self.assertEqual(dict(decision.refused).get(answer["id"]), ("REF_TRANSFORMATION",), decision)
        self.assertEqual(current_result(self.derive().s, self.x), again["id"])

    def test_a_reattestation_without_an_issue_position_is_refused(self) -> None:
        """R41 (RRB2): its key always resolves through the chain at its issue; with none, it fails closed (the
        ``pc_reattest_open`` survivor)."""

        self.move(PLAIN)
        x2, _ = self.answer(self.result, self.revalidate())
        unissued = with_id({**x2, "binding": {**x2["binding"], "envelope": "sha256:" + "0" * 64}})
        context, codes = producing_context(self.derive().s, unissued)
        # SD-247 / F-S24c: no derivable context is absent, not a derived empty share; refusal unchanged.
        self.assertEqual((context, codes), ((self.x, None, None), ("REF_PRODUCING_CONTEXT",)))

    def records_only(self, o, outcome: str) -> dict:
        answer, issued = self.answer(self.result, o)
        answer = with_id({**answer, "target": {"task": issued.envelope["task_id"]}, "frame": "ADMITTED",
                          "outcome": outcome})
        decision = self.admit(self.signed(issued, [answer]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        return answer

    def test_records_only_answers_spend_the_revalidate_budget(self) -> None:
        """Astra's W2, the design I3's budget rule: an answer that restores nothing spends the resolved contract's
        budget (3 here) while REVALIDATE(x) is unanswered; when it is spent, the route is COORDINATE(plan)."""

        self.move(PLAIN)
        o = self.revalidate()
        for _ in range(2):
            self.records_only(o, "COMPLETE")
            self.assertEqual(self.w().readiness(o).state, READY)
        last = self.records_only(o, "COMPLETE")
        item = self.w().items.all[0]
        self.assertEqual(item.candidate_end[0], "4 revalidation budget spent")
        self.assertEqual(item.route.route, f"COORDINATE:revalidation:{last['id']}")
        self.assertEqual(item.iterations, 1, "no answer is an iteration of the item")

    def test_the_budget_decision_is_answered_and_its_partition_enacted(self) -> None:
        """V1: the record-keyed decision's PARTITION, with the principal's result, is admitted and enacted."""

        import hashlib
        import json

        self.move(PLAIN)
        o = self.revalidate()
        for _ in range(3):
            self.records_only(o, "COMPLETE")
        w = self.w()
        item = w.items.all[0]
        (decision,) = [d for d in item.route.decisions if d.target.get("revalidation")]
        issued = self.issue_for(decision)
        from .test_gate_lift_l3c import REF

        spec = json.dumps({"parts": [{"obligations": ["o1", "o2"], "write_scope": ["records.md"]}], "order": []},
                          sort_keys=True, separators=(",", ":"))  # a request carries an object as text
        digest = "sha256:" + hashlib.sha256(spec.encode()).hexdigest()
        answer = self.bind(record("COORDINATION_DECISION", target={"records": [decision.id]}, outcome="PARTITION",
                                  fields={"tasks": []}), issued)
        answer = self.bind(with_id({**answer, "refs": [{"store": "LEDGER", "digest": digest,
                                                       "media_type": "application/json"}]}), issued)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                  fields={"slots": {"claims": [{"claim": REF}]}}), issued)
        verdict = self.admit(self.signed(issued, [answer, result], objects={digest: spec}))
        self.assertEqual((verdict.decision, verdict.refused), ("ACCEPT", ()), verdict)
        item = self.w().items.all[0]
        self.assertEqual(len(item.parts), 1)
        self.assertEqual(item.route.route, f"partitioned:{answer['id']}")

    def test_a_non_complete_records_only_answer_ends_x(self) -> None:
        """The design I3: "an implementer who finds that X must change returns a non-COMPLETE outcome, so the next
        iteration follows" (I1 end 4)."""

        self.move(PLAIN)
        answer = self.records_only(self.revalidate(), "BLOCKED")
        item = self.w().items.all[0]
        self.assertEqual(item.candidate_end[:3:2], ("4 revalidation not COMPLETE", answer["id"]))
        self.assertIsNone(item.pending)

    def test_a_blocked_result_waits_on_its_restoring_route(self) -> None:
        """Astra's W4: a challenge on x makes it not current with no stale entry; REVIEW(X) waits on its restoring
        route (any answer naming x is refused STALE_BASIS), and no REVALIDATE(x) bypasses the challenge."""

        c = record("CHALLENGE", target={"record": self.result["id"]}, actor=self.human(),
                   fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY", "materiality": "MATERIAL"})
        self.assertEqual(self.by_human(c).refused, ())
        w = self.w()
        (review,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target.get("transformation") == self.x]
        readiness = w.readiness(review)
        self.assertEqual(readiness.state, WAITING)
        self.assertTrue(any("restoring route" in why for why in readiness.waiting_on), readiness)
        self.assertEqual([o for o in w.obligations if o.kind == "REVALIDATE"], [])

    def test_x3_bound_to_revalidate_x2_derives_xs_key(self) -> None:
        """R41: resolved through the REVALIDATE chain to X's obligation, after REVALIDATE(x) has ended."""

        self.move(PLAIN)
        x2, issued = self.answer(self.result, self.revalidate())
        self.assertEqual(self.admit(self.signed(issued, [x2])).refused, ())
        self.move(item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]',
                             o1_verifier='"REVIEW"', secondary="[]", dependencies="{}", budget=2))
        o = self.revalidate()
        self.assertEqual(o.target, {"record": x2["id"]})
        x3, issued = self.answer(x2, o)
        decision = self.admit(self.signed(issued, [x3]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        s = self.derive().s
        self.assertEqual(producing_context(s, x3)[0][2], fixture_key())
        self.assertEqual(current_result(s, self.x), x3["id"])


class SameFamilyChecks(unittest.TestCase):
    """The same-family check of L4e (S1) and its undiscriminated survivors, on the derivation side."""

    def test_a_validity_entry_restorable_by_re_attestation_does_not_wait(self) -> None:
        """S1, the design N3: only a prerequisite not valid now waits on its restoring route; a stale entry whose
        subject is valid at its new revision is restored by a re-attestation citing it."""

        from ._scenario import HUMAN, attested, validity

        f = Reattesting()

        def accept() -> None:
            t = f.sc.triple("design")
            f.sc.admit(*attested(judgment("ACCEPTANCE", t, "PASS", actor=HUMAN, basis=[content("design", t["rev"])])))

        accept()
        f.submit_x(extra_basis=[validity("design", f.sc.rev("design"))])
        f.sc.absorb({"design.md": "# Design\nmoved\n"})
        (o,) = f.revalidations()
        readiness = f.w().readiness(o)
        self.assertTrue(any("design is not valid" in w for w in readiness.waiting_on), readiness)
        accept()  # design valid again at its new revision
        (o,) = f.revalidations()
        self.assertEqual(f.w().readiness(o).state, READY)

    def test_the_contract_is_resolved_at_the_envelope_s_issue(self) -> None:
        """I3: at ``issued_at_position``, never at the head (the ``contract_at_head`` survivor)."""

        f = Reattesting(budget=5)
        _, _, result = f.submit_x()
        f.tighten(budget=4)
        x2 = f.reattest(result, f.revalidations()[0])
        f.tighten(budget=3)  # a later tightening: x2's contract stays the one at its issue
        contract, _, why = f.w().conformance(x2["id"]).contract
        self.assertEqual((contract.budget, why), (4, ""))

    def test_an_uncovered_revision_at_issue_binds_no_contract(self) -> None:
        """I3 (check B6), SD-52: no re-attestation binds an unaccepted contract (the ``contract_no_issuable``
        survivor)."""

        f = Reattesting(budget=3)
        _, _, result = f.submit_x()
        f.tighten(budget=5)  # a loosening, not covered
        x2 = f.reattest(result, f.revalidations()[0])
        contract, _, why = f.w().conformance(x2["id"]).contract
        self.assertIsNone(contract)
        self.assertIn("plan acceptance", why)

    def test_an_adverse_acceptance_of_a_governing_subject_ends_it(self) -> None:
        """R55's governing half: an item's governing unit is a subject X's enactment condition needs."""

        from ._scenario import OWNER

        rev = Scenario(MANIFEST, dict(FILES)).rev("design")
        block = item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]',
                           o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                           extra_item=f'governing = ["design@{rev}"]')
        f = Reattesting()
        f.sc = Scenario(MANIFEST, {**FILES, "plans/work.md": plan_text(block)})
        f.accept_plan()
        x, cand, _ = f.submit_x()
        view = f.sc.view(cand)
        acceptance = judgment("ACCEPTANCE", {"subject": "design", "scope_id": view.scope_id("design"),
                                             "rev": view.rev("design")}, "FAIL", actor=OWNER,
                              frame={"transformation": x}, basis=[content("design", view.rev("design"))])
        f.sc.admit(acceptance)
        self.assertEqual(f.item().candidate_end[0], "4 adverse prospective acceptance")


class ReCheckOfTheRepairs(unittest.TestCase):
    """The repairs' checks (same-family T1-T2, Astra's re-check V1-V4) and their survivors, on the derivation side."""

    def test_an_upheld_challenge_on_the_current_result_ends_x(self) -> None:
        """T1, R56: a revoked current result has no restoring route, and a re-attestation would bypass the ruling;
        it is an iteration route of X's current result (I1 end 4), latched."""

        from ._scenario import adjudication, attested, challenge

        f = Reattesting()
        x, _, result = f.submit_x()
        c = challenge({"record": result["id"]})
        f.sc.admit(c)
        self.assertIsNone(f.item().candidate_end, "an open challenge waits")
        f.sc.admit(*attested(adjudication(c["id"], "UPHELD")))
        self.assertEqual(f.item().candidate_end[0], "4 current result revoked")
        f.tighten(budget=2)
        self.assertEqual(f.revalidations(), [], "nothing about an ended X (R47)")

    def test_a_result_revalidate_s_brief_is_the_implementer_s_task(self) -> None:
        """T2, V4, R44: the task brief, the task outcomes, the item's slots and no judge's duty."""

        from .test_briefs import renderer

        f = Reattesting()
        f.submit_x()
        f.tighten(budget=2)
        (o,) = f.revalidations()
        w = f.w()
        text = renderer(w).brief(o).text
        self.assertTrue(text.startswith("# TASK brief"), text[:40])
        self.assertIn("COMPLETE, PARTIAL, BLOCKED, INFEASIBLE", text)
        self.assertNotIn("PASS, NO_PASS", text)
        self.assertNotIn("Challenge Pass", text)
        self.assertEqual(w.briefing.owed_slots(o), f.item().required_slots)

    def test_a_non_blocking_challenge_does_not_hold_the_re_attestation(self) -> None:
        """V2: only a blocking challenge stops a re-attestation restoring x."""

        from ._scenario import challenge

        for blocking, state in ((False, READY), (True, WAITING)):
            with self.subTest(blocking=blocking):
                f = Reattesting()
                _, _, result = f.submit_x()
                f.sc.admit(challenge({"record": result["id"]}, blocking=blocking))
                f.tighten(budget=2)
                (o,) = f.revalidations()
                self.assertEqual(f.w().readiness(o).state, state)

    def test_an_answer_admitted_under_an_open_blocking_challenge_is_inert(self) -> None:
        """V3: an answer issued before a blocking challenge does not become the current result while the challenge
        is open; once it is adjudicated (dismissed), REVALIDATE(x) is answered afresh."""

        from ._scenario import adjudication, attested, challenge

        f = Reattesting()
        x, _, result = f.submit_x()
        f.tighten(budget=2)
        (o,) = f.revalidations()
        c = challenge({"record": result["id"]})
        f.sc.admit(c)
        early = f.reattest(result, o)
        self.assertEqual(current_result(f.w().s, x), result["id"], "the open blocking cause is kept")
        f.sc.admit(*attested(adjudication(c["id"], "DISMISSED")))
        (o,) = f.revalidations()
        self.assertEqual(f.w().readiness(o).state, READY)
        later = f.reattest(result, o)
        self.assertEqual(current_result(f.w().s, x), later["id"])
        del early

    def test_the_budget_is_the_resolved_contract_s(self) -> None:
        """W2's survivor (a fixed budget): with budget 2 the second answer spends it."""

        f = Reattesting(budget=3)
        _, _, result = f.submit_x()
        f.tighten(budget=2)
        (o,) = f.revalidations()
        for n in range(2):
            f.counter += 1
            answer = record("TASK_RESULT", target={"task": f"answer-{n}"}, outcome="COMPLETE", actor=agent("maker"),
                            actor_class="AGENT", fields={"slots": SLOTS})
            answer["binding"] = dict(fresh(agent("maker"), f"answer-{n}"), obligation=o.id)
            f.sc.admit(with_id(answer))
        self.assertEqual(f.item().candidate_end[0], "4 revalidation budget spent")
        self.assertTrue(f.route().startswith("COORDINATE:revalidation:"))

    def test_a_stale_x_under_an_open_blocking_challenge_waits(self) -> None:
        """W4's survivor: REVALIDATE(x) itself waits on a blocking challenge of x, so no re-attestation bypasses
        it."""

        from ._scenario import challenge

        f = Reattesting()
        _, _, result = f.submit_x()
        f.sc.admit(challenge({"record": result["id"]}))
        f.tighten(budget=2)
        (o,) = f.revalidations()
        readiness = f.w().readiness(o)
        self.assertTrue(any("open challenge" in why for why in readiness.waiting_on), readiness)


class SecondReCheck(unittest.TestCase):
    """The second re-check's U1-U4 (Astra; same-family P1-P3), on the derivation side."""

    def test_a_withdrawn_challenge_no_longer_holds_re_attestations(self) -> None:
        """U1/P1: a withdrawal closes the challenge (S1's ``open``), so a later re-attestation advances the chain."""

        from ._scenario import HUMAN_B, challenge

        f = Reattesting()
        x, _, result = f.submit_x()
        c = challenge({"record": result["id"]})
        f.sc.admit(c)
        f.sc.admit(judgment("WITHDRAWAL", {"record": c["id"]}, None, actor=HUMAN_B))
        f.tighten(budget=2)
        (o,) = f.revalidations()
        self.assertEqual(f.w().readiness(o).state, READY)
        x2 = f.reattest(result, o)
        self.assertEqual(current_result(f.w().s, x), x2["id"])

    def test_a_suspended_dismissal_keeps_the_answer_inert(self) -> None:
        """U2/P2: a blocking challenge of the dismissal reopens the original (S1), so an answer admitted then is not
        the current result."""

        from ._scenario import adjudication, attested, challenge

        f = Reattesting()
        x, _, result = f.submit_x()
        c = challenge({"record": result["id"]})
        f.sc.admit(c)
        f.sc.admit(*attested(adjudication(c["id"], "DISMISSED")))
        f.tighten(budget=2)
        (o,) = f.revalidations()
        s = f.w().s
        dismissal = next(r for r in s.targeting.get(c["id"], []) if s.record(r)["kind"] == "ADJUDICATION")
        f.sc.admit(challenge({"record": dismissal}))
        self.assertTrue(f.w().s.open(c["id"]))
        f.reattest(result, o)
        self.assertEqual(current_result(f.w().s, x), result["id"])

    def test_an_inert_non_complete_answer_still_ends_x(self) -> None:
        """U3: an answer admitted under an open blocking challenge restores nothing, but its non-COMPLETE outcome is
        the implementer's "X must change" (I3, revised R54), so X ends."""

        from ._scenario import challenge

        f = Reattesting()
        _, _, result = f.submit_x()
        f.tighten(budget=2)
        (o,) = f.revalidations()
        f.sc.admit(challenge({"record": result["id"]}))
        answer = f.reattest(result, o, outcome="PARTIAL")
        self.assertEqual(f.item().candidate_end[:3:2], ("4 revalidation not COMPLETE", answer["id"]))

    def test_a_held_complete_re_attestation_spends_nothing(self) -> None:
        """R1 (same-family, third round): with budget 1, a COMPLETE same-X answer held by a blocking challenge
        neither spends the budget nor ends X; after the dismissal REVALIDATE(x) is ready again."""

        from ._scenario import adjudication, attested, challenge

        f = Reattesting(budget=3)
        x, _, result = f.submit_x()
        f.tighten(budget=1)
        (o,) = f.revalidations()
        c = challenge({"record": result["id"]})
        f.sc.admit(c)
        f.reattest(result, o)
        self.assertIsNone(f.item().candidate_end)
        f.sc.admit(*attested(adjudication(c["id"], "DISMISSED")))
        (o,) = f.revalidations()
        self.assertEqual(f.w().readiness(o).state, READY)
        self.assertIn("budget: 0 of 1 answers", __import__("tests.ssds.test_briefs", fromlist=["renderer"])
                      .renderer(f.w()).brief(o).text)

    def test_the_brief_names_the_candidate_and_its_constraint(self) -> None:
        """U4/P3: the existing candidate, the same-candidate constraint, the non-COMPLETE exit, no delegated
        content and the REVALIDATE task's budget."""

        from .test_briefs import renderer

        f = Reattesting()
        _, _, result = f.submit_x()
        f.tighten(budget=2)
        (o,) = f.revalidations()
        text = renderer(f.w()).brief(o).text
        for fact in ("transformation", "base", "candidate"):
            self.assertIn(f"{fact}: {result['target'][fact]}", text)
        self.assertIn(f"adopts: {json.dumps(result['target'].get('adopts') or [])}", text)
        self.assertIn("exactly the same transformation, base, candidate and adoptions", text)
        self.assertIn("basis read at the current state", text)
        self.assertIn("refused REF_TRANSFORMATION", text)
        self.assertIn("return PARTIAL, BLOCKED or INFEASIBLE", text)
        self.assertIn("delegated space: none", text)
        self.assertNotIn("everything inside the write scope", text)
        self.assertIn("answers that restore nothing", text)
        self.assertNotIn("SSDS-Envelope:", text, "a re-attestation makes no new commit")


class Memory(unittest.TestCase):
    """Astra's W5 and W6, on L3b's memory-bearing item (``SD152``): a stale HAS is I3's re-attestation route, and
    a re-attestation with a fresh HAS resolves its recorded brief at its issue and is clean."""

    def flow(self):
        from ._scenario import validity
        from .test_gate_lift_l3b import SD152

        case = SD152()
        case.setUp()
        self.addCleanup(case.doCleanups)
        f = case.flow()
        k = f.at()
        rid = f.submit_issued(k, case.slots(f.has(k, "PC-001", "SP-001", "FF-001")))
        r = f.sc.entries[-1]["records"][0]
        view = f.sc.view(r["target"]["candidate"])
        basis = lambda: [content("plan.work.item", f.sc.rev("plan.work.item")), content("pem", f.sc.rev("pem")),  # noqa: E731
                         content("records", view.rev("records")), validity("design", f.sc.rev("design"))]
        r = with_id({**r, "basis": basis()})
        f.sc.entries[-1]["records"][0] = r
        del rid
        return case, f, r, basis

    def reattest(self, case, f, r, basis):
        from .test_gate_lift_l2e import issued

        w = f.w()
        (o,) = [o for o in w.obligations if o.kind == "REVALIDATE" and o.target.get("record") == r["id"]]
        self.assertEqual(w.readiness(o).state, READY, w.readiness(o))
        now = f.at()
        x2 = {**r, "target": {**r["target"], "task": "reattest"},
              "fields": {"slots": case.slots(f.has(now, "PC-001", "SP-001", "FF-001"))}, "basis": basis()}
        x2["binding"] = issued(f.sc, dict(fresh(agent("maker"), "reattest"), obligation=o.id), now)
        x2 = with_id(x2)
        f.sc.admit(x2)
        w = f.w()
        self.assertEqual(current_result(w.s, r["target"]["transformation"]), x2["id"])
        self.assertEqual(case.classes(w, x2["id"]), {}, "clean: its recorded brief is found at its issue (W6)")
        (review,) = [o for o in w.obligations if o.kind == "REVIEW"]
        self.assertEqual(w.readiness(review).state, READY)

    def test_a_stale_has_routes_to_revalidate(self) -> None:
        """W5, §16.11 (f), the design I3: not the L5 frame-evidence wait."""

        from .test_gate_lift_l2a import family
        from .test_gate_lift_l2e import blocks

        case, f, r, basis = self.flow()
        f.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"))
        w = f.w()
        (review,) = [o for o in w.obligations if o.kind == "REVIEW"]
        waits = " ".join(w.readiness(review).waiting_on)
        self.assertIn("REVALIDATE", waits)
        self.assertNotIn("bounded at L5", waits)
        self.reattest(case, f, r, basis)

    def test_a_memory_bearing_reattestation_after_a_tightening_is_clean(self) -> None:
        """W6: REVALIDATE(x)'s brief carries the original item's memory context, and conformance resolves it."""

        case, f, r, basis = self.flow()
        f.sc.absorb({"plans/work.md": f.text.replace("budget = 3", "budget = 2")})
        self.reattest(case, f, r, basis)


if __name__ == "__main__":
    unittest.main()
