"""Gate-lift plan §4.9, L7h: the adverse plan-acceptance coordination (readings R135-R138; SD-183; catalogue §10.2's
``COORDINATE(plan)``, §15.5, §5.10 (b)-(d); the veto owner as L7g repairs it, SD-184, SD-185).

Every scenario runs the real ``Admission`` with a real ``Publisher`` over a scratch ledger and a scratch product
repository below TMPDIR (``test_gate_lift_l7f.Principal``: an accepted plan ``plan.work``), every record admitted by
Admission itself. The plan's human acceptor then rejects it, which vetoes its own earlier acceptance (SD-185), so the
plan's ``PLAN_ACCEPT`` is derived again and the rejection, standing and unrelieved there, derives the coordination
``COORDINATE {plan, rejection, reached}`` for the plan's principal (R135), answered only by an ``AMEND`` whose plan
change alters a reached revision, integrated in its own request (R136, R119-R121), while ``PLAN_ACCEPT`` waits on it,
named (R137). No ``gated`` seam is used. No real ledger, SSDS home or governed product repository is touched (F1).
Expected values come from the texts each test cites, never from the code under test or the design models.
"""

from __future__ import annotations

import unittest
from unittest import mock

from . import test_gate_lift_l3c as l3c
from ._fixtures import record
from .test_gate_lift_l3c import PLAIN, PlanLedger
from .test_gate_lift_l3d import MemoryLedger
from .test_gate_lift_l7f import CLAIMS, Principal
from .test_gate_lift_l7g import REQUIREMENT, REQUIRING, reordered
from .test_lint import item_block, plan_text


class Adverse(Principal):
    """``Principal`` whose plan domain names the human as a judge (§10.3: an eligible judge for ``PLAN_ACCEPT``), with
    the human's rejection of the plan's current target."""

    def extra_policy(self) -> str:
        return super().extra_policy() + f'[domains.plan]\nhumans = ["{self.human()}"]\n'

    def reject(self, **kw) -> dict:
        rejection = self.plan_acceptance("REJECTED", **kw)
        decision = self.by_human(rejection)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        return rejection

    def relieve(self) -> dict:
        """The rejecter's later acceptance of the plan's current target (route 3; SD-185)."""

        relief = self.plan_acceptance("ACCEPTED")
        decision = self.by_human(relief)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        return relief

    def coordinations(self, plan: str = "plan.work") -> list:
        return [o for o in self.wf().obligations if o.kind == "COORDINATE" and "rejection" in o.target
                and o.plan == plan]

    def coordination(self):
        (o,) = self.coordinations()
        return o

    def accept_of(self, plan: str = "plan.work"):
        (o,) = [o for o in self.wf().obligations if o.kind == "PLAN_ACCEPT" and o.plan == plan]
        return o

    def amend(self, o, files: dict[str, str]):
        """The principal's ``AMEND`` of ``o`` carrying its plan change ``files`` in the same request (R119)."""

        req, result, amend, x, cand, issued = self.principal(o, files=files)
        return self.put(req), result, amend, x

    def assert_integrated(self, got, result, amend, x) -> None:
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(set(got.admitted), {result["id"], amend["id"]})
        self.assertEqual(self.section()["integrates"], x, "R119: the AMEND integrates its plan change in one request")

    def assert_refused(self, got, result, code: str) -> None:
        self.assertEqual(got.decision, "REJECT", got)
        self.assertTrue(code in got.reasons or any(code in why for _, why in got.refused), got)
        self.assertNotIn(result["id"], self.state().records, "the result is not admitted")
        self.assertIsNone(self.section()["integrates"])

    def edit(self, old: str, new: str) -> dict[str, str]:
        text = self.text("plans/work.md")
        self.assertIn(old, text)
        return {"plans/work.md": text.replace(old, new)}


class Derived(Adverse):
    """R135-R137 on the plan's own rejection."""

    def test_a_rejection_derives_the_coordination_ready_for_the_principal(self) -> None:
        """R135: "for each derived ``PLAN_ACCEPT(o)`` and each rejection ``j⁻`` in ``standing_rejections(o)``,
        derivation derives ``COORDINATE`` with target ``{plan, rejection: j⁻, reached: [the current item revisions j⁻
        reaches]}``", held by ``principal(plan)``; R137: "``PLAN_ACCEPT(o)`` is ``WAITING`` and names it"; R136: "Only
        an ``AMEND`` answers it ... ``DECLINE`` is not offered"."""

        rejection = self.reject()
        w = self.wf()
        o = self.coordination()
        self.assertEqual(o.target, {"plan": "plan.work", "rejection": rejection["id"],
                                    "reached": [{"unit": "plan.work.item", "rev": w.s.cur("plan.work.item")}]})
        self.assertEqual((o.holder, o.plan), ("PRINCIPAL", "plan.work"))
        self.assertEqual(w.readiness(o).state, "READY")
        self.assertEqual(w.briefing.decision_outcomes(o), ["AMEND"])
        accept = self.accept_of()
        readiness = w.readiness(accept)
        self.assertEqual(readiness.state, "WAITING")
        self.assertIn(f"COORDINATE {o.id}", readiness.waiting_on[0])
        self.assertIn("upheld challenge of the rejection", readiness.waiting_on[0], "same-family N5, N6")
        self.assertFalse(w.issuable("plan.work.item"))

    def test_an_amend_changing_a_reached_revision_integrates_and_ends_it(self) -> None:
        """R136, R137: the ``AMEND`` "integrates in its own request, and the next derivation re-keys or ends the
        coordination"; an R2 prose change is outside the meet (R130), so it ends, and the new revision's
        ``PLAN_ACCEPT`` is ready."""

        self.reject()
        o = self.coordination()
        got, result, amend, x = self.amend(o, self.amended("A different purpose."))
        self.assert_integrated(got, result, amend, x)
        self.assertEqual(self.coordinations(), [])
        w = self.wf()
        accept = self.accept_of()
        self.assertEqual(accept.target["items"], [{"unit": "plan.work.item", "rev": w.s.cur("plan.work.item")}])
        self.assertEqual(w.readiness(accept).state, "READY", w.readiness(accept))

    def test_an_amend_leaving_every_reached_revision_unchanged_is_refused(self) -> None:
        """R136: "The coordination's condition must differ after the change: its ``reached`` set changes, or the
        rejection no longer reaches ... Otherwise the ``AMEND`` is refused ``OBLIGATION_PLAN_CHANGE_MISSING``" (SD-183:
        "Any other ``AMEND`` is refused"). An Objective change no ``ref`` names leaves the item revision and its reach."""

        self.reject()
        o = self.coordination()
        b = self.head()
        got, result, amend, x = self.amend(o, self.edit("Adaptive solver.", "An adaptive solver."))
        self.assert_refused(got, result, "OBLIGATION_PLAN_CHANGE_MISSING")
        self.assertEqual(self.ref(), b, "nothing published")
        self.assertEqual([c.id for c in self.coordinations()], [o.id])

    def test_a_tightening_amend_re_keys_it(self) -> None:
        """R135: "A tightening that keeps the reach re-keys it, since ``reached`` changes" (SD-183: "derived again on
        its new key while the rejection still reaches (a tightening keeps the veto)"); R137: no new budget."""

        rejection = self.reject()
        o = self.coordination()
        got, result, amend, x = self.amend(o, self.budget(2))
        self.assert_integrated(got, result, amend, x)
        again = self.coordination()
        self.assertNotEqual(again.id, o.id)
        self.assertEqual(again.target["rejection"], rejection["id"])
        self.assertEqual(again.target["reached"], [{"unit": "plan.work.item", "rev": self.wf().s.cur("plan.work.item")}])
        self.assertEqual(self.wf().readiness(again).state, "READY")
        got, result, amend, x = self.amend(again, self.budget_to(2, 1))
        self.assert_integrated(got, result, amend, x)
        third = self.coordination()
        self.assertNotIn(third.id, (o.id, again.id), "each tightening re-keys it; the holder answers each")

    def budget_to(self, old: int, new: int) -> dict[str, str]:
        return self.edit(f"budget = {old}\n", f"budget = {new}\n")

    def test_relief_by_the_rejecter_ends_it(self) -> None:
        """R135: "a later relief (SD-185) ... ends it"; route 3, the rejecter's passing judgment on the target."""

        self.reject()
        got, result, amend, x = self.amend(self.coordination(), self.budget(2))
        self.assert_integrated(got, result, amend, x)
        self.assertTrue(self.coordinations())
        self.relieve()
        self.assertEqual(self.coordinations(), [])
        w = self.wf()
        self.assertIsNotNone(w.covered("plan.work.item"))
        self.assertTrue(w.issuable("plan.work.item"))

    def test_a_revert_does_not_count_an_earlier_amend(self) -> None:
        """R135 (survey G10): "The key is condition-only, so a revert recreates the same identity, and an earlier
        ``AMEND`` must not answer it"."""

        self.reject()
        first = self.coordination()
        got, result, amend, x = self.amend(first, self.budget(2))
        self.assert_integrated(got, result, amend, x)
        second = self.coordination()
        got, result, amend, x = self.amend(second, self.budget_to(2, 3))
        self.assert_integrated(got, result, amend, x)
        back = self.coordination()
        self.assertEqual(back.id, first.id, "the reverted condition, the same identity")
        self.assertEqual(self.wf().readiness(back).state, "READY", "not answered by the AMEND that named it before")

    def test_decline_and_escalate_answer_nothing(self) -> None:
        """R136: "The other outcomes answer nothing, as under SD-176 and SD-178: ``ESCALATE`` does not answer it, and
        ``DECLINE`` is not offered". A records-only principal request with either decision leaves it derived, and one
        carrying a candidate is R119's ``AUTH_WRITE_SCOPE``."""

        self.reject()
        o = self.coordination()
        for outcome in ("DECLINE", "ESCALATE"):
            with self.subTest(outcome=outcome):
                issued = self.issue_for(o)
                result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]},
                                          outcome="COMPLETE", fields={"slots": dict(CLAIMS)}), issued)
                decision = self.bind(record("COORDINATION_DECISION", target={"records": [o.id]}, outcome=outcome,
                                            fields={"tasks": []}), issued)
                self.put(self.signed(issued, [result, decision]))
                self.assertEqual([c.id for c in self.coordinations()], [o.id], f"{outcome} answers nothing")
                req, result, *_ = self.principal(o, decision=outcome)
                got = self.put(req)
                self.assert_refused(got, result, "AUTH_WRITE_SCOPE")
                self.assertEqual([c.id for c in self.coordinations()], [o.id])

    def test_an_amend_racing_a_relief_is_not_derived(self) -> None:
        """R136: "an ``AMEND`` that races a relief or a re-key is refused whole, ``OBLIGATION_NOT_DERIVED``, fail
        closed"."""

        self.reject()
        got, result, amend, x = self.amend(self.coordination(), self.budget(2))
        self.assert_integrated(got, result, amend, x)
        o = self.coordination()
        req, result, amend, *_ = self.principal(o, files=self.budget_to(2, 1))
        self.relieve()
        got = self.put(req)
        self.assert_refused(got, result, "OBLIGATION_NOT_DERIVED")
        self.assertIn("OBLIGATION_NOT_DERIVED", got.reasons, "the whole request")


class CrossPlan(Adverse):
    """R135 (survey G13): "A rejection recorded in another plan that reaches this plan's items keys a coordination
    here, held by this plan's principal"; the row: "in any item or plan" (SD-32, SD-33)."""

    EXTRA_UNITS = MemoryLedger.EXTRA_UNITS + "".join(
        f'[[unit]]\nid = "{u}"\n' + (f'part_of = "plan.other"\nsubject = false\nscope = [{{ file = "plans/other.md", '
                                     f'heading = ["{h}"] }}]\n' if h else
                                     'kind = "PLAN"\nrole = "composite"\nscope = [{ file = "plans/other.md" }]\n')
        for u, h in (("plan.other", None), ("plan.other.objective", "Objective"), ("plan.other.item", "Item")))
    EXTRA_FILES = {**MemoryLedger.EXTRA_FILES, "plans/other.md": plan_text(PLAIN)}

    def test_a_cross_plan_rejection_keys_it_in_the_reached_plan(self) -> None:
        s = self.state()
        other = {"objective": {"unit": "plan.other.objective", "rev": s.view.rev("plan.other.objective")},
                 "items": [{"unit": "plan.other.item", "rev": s.view.rev("plan.other.item")}], "units": ("plan.other",)}
        rejection = self.reject(**other)
        w = self.wf()
        o = self.coordination()
        self.assertEqual(o.target, {"plan": "plan.work", "rejection": rejection["id"],
                                    "reached": [{"unit": "plan.work.item", "rev": w.s.cur("plan.work.item")}]})
        self.assertEqual((o.holder, o.plan), ("PRINCIPAL", "plan.work"))
        self.assertIsNone(w.covered("plan.work.item"), "the plan's earlier acceptance is vetoed")
        self.assertIn(f"COORDINATE {o.id}", w.readiness(self.accept_of()).waiting_on[0])
        got, result, amend, x = self.amend(o, self.amended("A different purpose."))
        self.assert_integrated(got, result, amend, x)
        self.assertEqual(self.coordinations(), [], "an R2 change outside the meet ends it")


#: a second item, ``plan.work.second``, beside the fixture's
SECOND = item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', o1_verifier='"REVIEW"',
                    secondary="[]", dependencies="{}", objective_ref="#second").replace('item = "work"', 'item = "second"')
TWO = plan_text(PLAIN) + ("\n## Second\n\nKeep the records.\n\n### o1\n\nThe records are kept.\n\n### o2\n\nIt is "
                          f"reviewed.\n\n```ssds-item\n{SECOND}```\n")
#: an Objective span the fixture item's ``objective`` ref names (``#aim``), which §13.4 counts as item prose
AIMED = plan_text(item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]',
                             o1_verifier='"REVIEW"', secondary="[]", dependencies="{}", objective_ref="#aim"),
                  objective="Adaptive solver.\n\n### Aim\n\nConverge in fewer steps.\n")


class Shaped(Adverse):
    """``Adverse`` over another plan text (``PLAN``), its acceptance naming every item at the head (C6)."""

    PLAN = PLAIN
    UNITS = ""

    def setUp(self) -> None:
        with mock.patch.object(l3c, "plan_text", lambda block: self.PLAN):
            PlanLedger.setUp(self)
        self.accept_plan()
        self.compose()

    def plan_acceptance(self, outcome="ACCEPTED", objective=None, items=None, units=("plan.work",), supersedes=()):
        if items is None:
            s = self.derive().s
            items = [{"unit": u, "rev": s.view.rev(u)} for u in sorted(s.plans.plans["plan.work"].items)]
        return super().plan_acceptance(outcome, objective, items, units, supersedes)


class TwoItems(Shaped):
    """R135: "A two-item rejection whose ``AMEND`` changes one item keeps it, re-keyed on the item still reached"
    (Codex's check of revision 118)."""

    PLAN = TWO
    EXTRA_UNITS = MemoryLedger.EXTRA_UNITS + ('[[unit]]\nid = "plan.work.second"\npart_of = "plan.work"\nsubject = false\n'
                                              'scope = [{ file = "plans/work.md", heading = ["Second"] }]\n')

    def test_an_amend_changing_one_item_keeps_it_re_keyed(self) -> None:
        rejection = self.reject()
        o = self.coordination()
        self.assertEqual([e["unit"] for e in o.target["reached"]], ["plan.work.item", "plan.work.second"])
        got, result, amend, x = self.amend(o, self.edit("Make the solver adaptive.", "Make the solver robust."))
        self.assert_integrated(got, result, amend, x)
        again = self.coordination()
        self.assertNotEqual(again.id, o.id)
        self.assertEqual(again.target["rejection"], rejection["id"])
        self.assertEqual(again.target["reached"], [{"unit": "plan.work.second", "rev": self.wf().s.cur("plan.work.second")}],
                         "the unchanged item is still reached (same-family N3)")


class ObjectiveSpan(Shaped):
    """R136: "An Objective-only correction that changes a referenced span qualifies (R130)": the span the item's ``ref``
    names in the Objective is item prose (§13.4), so changing it leaves the rejection's reach."""

    PLAN = AIMED

    def test_an_objective_only_correction_changing_a_referenced_span_answers_it(self) -> None:
        self.reject()
        o = self.coordination()
        rev = self.wf().s.cur("plan.work.item")
        got, result, amend, x = self.amend(o, self.edit("Converge in fewer steps.", "Converge in fewer, larger steps."))
        self.assert_integrated(got, result, amend, x)
        w = self.wf()
        self.assertEqual(w.s.cur("plan.work.item"), rev, "Objective-only: the item revision is unchanged")
        self.assertEqual(self.coordinations(), [])
        self.assertEqual(w.readiness(self.accept_of()).state, "READY")

if __name__ == "__main__":
    unittest.main()


class ObligationOrder(Shaped):
    """Codex K2 on the build (``order_probe.py``, through real Admission): the principal's ``AMEND`` reordering the same
    obligations, one of whose statements names an Objective span, is a tightening that keeps the reach (R130), so it
    re-keys the coordination and ``PLAN_ACCEPT`` keeps waiting on it (R135, R137)."""

    PLAN = plan_text(REQUIRING, objective=REQUIREMENT)

    def test_a_reorder_re_keys_and_keeps_the_wait(self) -> None:
        rejection = self.reject()
        old = self.coordination()
        got, result, amend, x = self.amend(old, {"plans/work.md": plan_text(reordered(REQUIRING),
                                                                            objective=REQUIREMENT)})
        self.assert_integrated(got, result, amend, x)
        again = self.coordination()
        self.assertNotEqual(again.id, old.id, "the item revision changed: re-keyed")
        self.assertEqual(again.target["rejection"], rejection["id"])
        readiness = self.wf().readiness(self.accept_of())
        self.assertEqual(readiness.state, "WAITING")
        self.assertIn(f"COORDINATE {again.id}", readiness.waiting_on[0])


class ObjectiveAuthorship(Shaped):
    """Codex K3 on the build, at Admission's guard (``authorize``: a non-independent ``ACCEPTED`` plan acceptance is
    ``AUTH_ACTOR``, §11.2, C6): one principal task changes the item's prose, a second changes only the Objective span
    the item's ``objective`` ref names. A reviewer whose lineage holds the second task's session judges the referenced
    Objective content it produced (§5.10 (a), (e); §13.4), so its acceptance is refused, though it is disjoint from
    the items' producer."""

    PLAN = AIMED

    def principal_change(self, files: dict[str, str]) -> str:
        """The plan's rejection, then the principal's ``AMEND`` of its coordination carrying ``files``; the session of
        the principal's task (its lineage, §12.2)."""

        self.reject()
        req, result, amend, x, cand, issued = self.principal(self.coordination(), files=files)
        self.assert_integrated(self.put(req), result, amend, x)
        self.assertEqual(self.coordinations(), [])
        return issued.attestation["session"]

    def test_a_reviewer_holding_the_objective_producers_session_is_refused(self) -> None:
        from ssds.admission.request import binding_digest
        from ssds.ledger.read import with_id

        from .test_gate_lift_l3d import REVIEWER_SLOTS

        items = self.principal_change(self.edit("Make the solver adaptive.", "Make the solver robust."))
        objective = self.principal_change(self.edit("Converge in fewer steps.", "Converge in fewer, larger steps."))
        accept = self.accept_of()
        self.branches += 1
        issued = self.issuer.issue(task_id=f"t-{self.branches}-review", obligation_id=accept.id, role="REVIEWER",
                                   contract_revision=self.wf().contract_revision(accept),
                                   governs={"mode": "NATIVE", "ruleset": "ssds-rules/1"}, route="HARNESS",
                                   issued_at_position=len(self.entries()) - 1, input_sessions=[objective])
        session = issued.attestation["session"]
        envelope = issued.envelope
        binding = {"task": envelope["task_id"], "obligation": envelope["obligation_id"], "role": envelope["role"],
                   "lineage": [session, objective], "lineage_class": "ATTESTED_FRESH",
                   "envelope": binding_digest(issued.binding()), "item": envelope["contract_revision"]}
        agent = {"actor": f"agent:{envelope['task_id']}/1", "actor_class": "AGENT",
                 "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}
        acceptance = with_id({**self.plan_acceptance("ACCEPTED"), **agent, "binding": binding})
        result = with_id({**record("TASK_RESULT", target={"task": envelope["task_id"]}, outcome="COMPLETE",
                                   fields={"slots": dict(REVIEWER_SLOTS)}), **agent, "binding": binding})
        self.assertNotEqual(items, objective)
        got = self.put(self.signed(issued, [acceptance, result]))
        w = self.wf()
        objective_rev = acceptance["fields"]["objective"]
        self.assertIn(objective, w.s.authors(objective_rev["unit"], objective_rev["rev"]))
        self.assertEqual(dict(got.refused).get(acceptance["id"]), ("AUTH_ACTOR",), got)
        self.assertIsNone(w.covered("plan.work.item"))
