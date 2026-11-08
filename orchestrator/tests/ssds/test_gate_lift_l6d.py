"""Gate-lift plan L6d: the routes a fence or late publication takes (plan §4.8, R83, R85-R88, R91, R92; catalogue
§10.2, §10.4 route 1, §15.5, §22.3; SD-176 to SD-178).

An accepted plan with one DOCUMENT item (``test_routes.Flow``), its candidate integrated by hand at ``n`` and then
fenced (integrations stay gated until L7).

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation import Workflow
from ssds.derivation.reports import Reports
from ssds.ledger.read import with_id

from ._scenario import judgment
from .test_routes import Flow, document_item


def human(attention: str, outcome: str) -> dict:
    return with_id(judgment("HUMAN_DECISION", {"obligation": attention}, outcome))


class Fenced:
    """An integrated, fenced item: ``n`` its integration, ``base``/``candidate`` its ``B_n``/``C_n``."""

    def __init__(self, budget: int = 3) -> None:
        self.f = Flow(budget)
        x, cand = self.f.submit("# Records\nThe solver adapts.\n")
        self.f.review(x, cand, "PASS")
        self.base = self.f.sc.head
        self.f.integrate(x, cand)
        self.candidate = cand
        self.n = self.f.sc.position - 1
        self.f.sc.fence(self.n)
        self.fence_commit = self.f.sc.head
        self.digest = None

    def ancestry(self, a: str, b: str) -> bool:
        return a == b or (a == self.base and b in (self.candidate, self.fence_commit))

    def w(self) -> Workflow:
        return Workflow(self.f.sc.derive(ancestry=self.ancestry))

    def route(self) -> str:
        (item,) = self.w().items.all
        return item.route.route

    def reports(self) -> Reports:
        return Reports(self.w())

    def settle(self) -> None:
        self.f.sc.refused()  # observes F_k

    def decide_fence(self, outcome: str) -> None:
        self.f.sc.admit(human(self.reports().fence_attention(self.n).id, outcome))

    def go_late(self) -> None:
        """``C_n`` lands after the fence: a later absorption observes it (§22.3's paused publisher)."""

        self.f.sc.absorb({})
        self.f.sc.entries[-1]["obs"] = self.candidate
        self.f.sc.head = self.candidate
        self.f.sc.files = {p: e.data.decode() for p, e in self.f.sc.trees[self.candidate].items()
                           if p != ".ssds/manifest.toml"}

    def decide_late(self, outcome: str) -> None:
        self.f.sc.admit(human(self.reports().late_attention(self.n).id, outcome))

    def coordination(self, key: str):
        return next((o for o in self.w().obligations if o.kind == "COORDINATE" and key in o.target), None)


class RouteOne(unittest.TestCase):
    """§10.4 route 1 (R85)."""

    def test_an_unanswered_fence_waits_on_the_human(self) -> None:
        t = Fenced()
        self.assertEqual(t.route(), "human-decision:fence")
        t.settle()
        self.assertEqual(t.route(), "human-decision:fence", "before and after settlement")

    def test_a_kept_fence_goes_to_the_principal_keyed_per_fence_and_declining_resumes(self) -> None:
        t = Fenced()
        t.settle()
        t.decide_fence("REJECT")
        self.assertEqual(t.route(), "COORDINATE:kept-fence")
        (item,) = t.w().items.all
        (decision,) = [o for o in item.route.decisions if o.target.get("condition") == "kept-fence"]
        self.assertEqual(decision.target["fence"], t.w().s.h.chain.entries[t.n].digest, "keyed per fence (A6)")
        self.assertIn("DECLINE", t.w().briefing.decision_outcomes(decision))
        t.f.decide(decision, "DECLINE")
        self.assertNotIn(t.route(), ("human-decision:fence", "COORDINATE:kept-fence"), "DECLINE resumes")

    def test_a_reapplied_fence_re_dispatches(self) -> None:
        """§22.3, R12: re-application is a new task and enactment; the fence moved the item's outputs."""

        t = Fenced()
        t.settle()
        t.decide_fence("ACCEPT")
        self.assertEqual(t.route(), "re-dispatch")

    def test_late_with_no_fence_decision_leaves_route_one(self) -> None:
        """Revision 81 (checks D2, B3): §31.4's "compare-and-swap released before the fence"."""

        t = Fenced()
        t.settle()
        t.go_late()
        self.assertNotIn(t.route(), ("human-decision:fence", "COORDINATE:kept-fence"))
        late = t.reports().late_attention(t.n).id
        self.assertIn(late, {o.id for o in t.w().obligations}, "the late attention is the event's one decision")

    def test_a_kept_fence_stays_routed_after_late(self) -> None:
        """A11: an earlier decision stands (re-check N-e)."""

        t = Fenced()
        t.settle()
        t.decide_fence("REJECT")
        t.go_late()
        self.assertEqual(t.route(), "COORDINATE:kept-fence")


class LateRevert(unittest.TestCase):
    """R86 under SD-176: only an integrated AMEND that ends ``n``'s item obligation answers the late revert."""

    def late_rejected(self) -> Fenced:
        t = Fenced()
        t.settle()
        t.go_late()
        t.decide_late("REJECT")
        return t

    def test_derived_answered_only_by_amend(self) -> None:
        t = self.late_rejected()
        o = t.coordination("late")
        self.assertIsNotNone(o)
        self.assertEqual(o.target["late"], t.w().s.h.chain.entries[t.n].digest)
        self.assertEqual(t.w().briefing.decision_outcomes(o), ["AMEND"])
        for outcome in ("DECLINE", "ESCALATE"):
            t.f.decide(o, outcome)
            self.assertIsNotNone(t.coordination("late"), f"{outcome} does not answer it")

    def test_an_escalation_attention_waits(self) -> None:
        """R92: answerable only from L8; the coordination stays derived beside it."""

        t = self.late_rejected()
        t.f.decide(t.coordination("late"), "ESCALATE")
        w = t.w()
        (escalated,) = [o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and "escalated" in o.target]
        self.assertEqual(w.readiness(escalated).state, "WAITING")

    def test_pending_then_an_r1_amend_is_not_enough_then_an_r2_answers(self) -> None:
        t = self.late_rejected()
        o = t.coordination("late")
        _, change = t.f.decide(o, "AMEND", plan_change={"plans/work.md": document_item(budget=2)})  # R1
        w = t.w()
        self.assertEqual(w.readiness(t.coordination("late")).state, "WAITING", "its plan change is pending")
        self.assertIn("awaiting the plan change", w.readiness(t.coordination("late")).waiting_on[0])
        t.f.integrate(*change)
        o = t.coordination("late")
        self.assertIsNotNone(o, "an R1 keeps the obligation and its drift route (re-check B1)")
        readiness = t.w().readiness(o)  # amend again: no longer pending; its AMEND waits on L7 (Codex check K4)
        self.assertEqual(readiness.state, "WAITING")
        self.assertTrue(all("awaiting the plan change" not in why for why in readiness.waiting_on), "the principal amends again")
        self.assertTrue(any("admitted from L7" in why for why in readiness.waiting_on))
        _, change = t.f.decide(o, "AMEND", plan_change={
            "plans/work.md": document_item(budget=2, prose="Revert the solver notes.\n")})  # R2
        t.f.integrate(*change)
        self.assertIsNone(t.coordination("late"), "n's item obligation is no longer derived")

    def test_a_loosening_amend_is_not_enough_and_the_route_is_held(self) -> None:
        """Revision 84 (re-check N1, N2): a loosening keeps the obligation (SD-52); the item's route is held
        ``COORDINATE:late-revert`` while the revert is owed, so drift does not re-dispatch it."""

        t = self.late_rejected()
        self.assertEqual(t.route(), "COORDINATE:late-revert")
        _, change = t.f.decide(t.coordination("late"), "AMEND", plan_change={"plans/work.md": document_item(budget=9)})
        t.f.integrate(*change)
        self.assertIsNotNone(t.coordination("late"), "a loosening keeps the obligation and its drift route")
        self.assertEqual(t.route(), "COORDINATE:late-revert")

    def test_a_fenced_plan_change_keeps_the_wait_until_its_fence_is_kept(self) -> None:
        """Revision 84 (re-check N3): fenced and not kept is still pending; a kept fence makes it ready again."""

        t = self.late_rejected()
        o = t.coordination("late")
        _, change = t.f.decide(o, "AMEND", plan_change={
            "plans/work.md": document_item(budget=2, prose="Revert the solver notes.\n")})
        t.f.integrate(*change)
        m = t.f.sc.position - 1
        t.f.sc.fence(m)
        self.assertEqual(t.w().readiness(t.coordination("late")).state, "WAITING", "its fence is not decided")
        t.f.sc.refused()
        t.f.sc.admit(human(t.reports().fence_attention(m).id, "REJECT"))
        o = t.coordination("late")
        self.assertIsNotNone(o)
        readiness = t.w().readiness(o)  # amend again: no longer pending; its AMEND waits on L7 (Codex check K4)
        self.assertEqual(readiness.state, "WAITING")
        self.assertTrue(all("awaiting the plan change" not in why for why in readiness.waiting_on), "a kept fence on it: amend again")
        self.assertTrue(any("admitted from L7" in why for why in readiness.waiting_on))

    def test_integrity_is_answered_by_the_late_decision(self) -> None:
        """R83: S3 no longer lists INTEGRITY(LATE_PUBLICATION) once the late decision counts."""

        from ssds.derivation.s3 import Consequences

        t = Fenced()
        t.settle()
        t.go_late()
        listed = lambda: [o for o in Consequences(t.w().d).obligations if "LATE_PUBLICATION" in o.detail]  # noqa: E731
        self.assertTrue(listed())
        t.decide_late("ACCEPT")
        self.assertEqual(listed(), [])


class NonItem(unittest.TestCase):
    """R91 (SD-177) and SD-178: a fenced or late admission that is not an item's integration, here a principal's plan
    change (C8) bound to its coordination obligation."""

    def fenced_plan_change(self) -> tuple[Flow, int, str, str]:
        from ._fixtures import record
        from ._scenario import fresh
        from .test_routes import PRINCIPAL

        f = Flow(budget=1)
        f.iterate_adverse()  # the budget is spent: a budget-spent decision is owed
        (item,) = f.w().items.all
        (decision,) = [o for o in item.route.decisions if o.target.get("condition") == "budget-spent"]
        base, cand, x, _ = f._candidate({"notes.txt": "a plan-side change\n"})
        result = record("TASK_RESULT", target={"task": "coord-x", "candidate": cand, "transformation": x,
                                               "base": base}, outcome="COMPLETE", actor=PRINCIPAL,
                        actor_class="AGENT", frame={"transformation": x})
        result["binding"] = dict(fresh(PRINCIPAL, "coord-x"), obligation=decision.id)
        f.sc.admit(with_id(result))
        f.integrate(x, cand)
        n = f.sc.position - 1
        f.sc.fence(n)
        f.sc.refused()
        return f, n, base, cand

    def test_a_fence_accept_derives_the_reapply_answered_only_by_amend(self) -> None:
        f, n, _, _ = self.fenced_plan_change()
        reports = Reports(f.w())
        self.assertIsNone(reports._integrated_item(n), "not an item's integration")
        f.sc.admit(human(reports.fence_attention(n).id, "ACCEPT"))
        (o,) = [o for o in f.w().obligations if o.kind == "COORDINATE" and "reapply" in o.target]
        self.assertEqual(o.plan, "plan.work", "the bound obligation's plan")
        self.assertEqual(f.w().briefing.decision_outcomes(o), ["AMEND"])
        f.decide(o, "DECLINE")
        self.assertTrue([o for o in f.w().obligations if o.kind == "COORDINATE" and "reapply" in o.target])

    def test_a_late_reject_is_answered_once_the_amend_reverts_the_change(self) -> None:
        """SD-178: the coordination on the admission's own plan, answered only by an integrated AMEND whose change
        puts each unit ``n`` changed at another revision."""

        f, n, base, cand = self.fenced_plan_change()
        f.sc.absorb({})
        f.sc.entries[-1]["obs"] = cand  # C_n lands late
        f.sc.head = cand
        f.sc.files = {p: e.data.decode() for p, e in f.sc.trees[cand].items() if p != ".ssds/manifest.toml"}
        fence = f.sc.entries[n + 1]["absorption"]["fence"]["fence_commit"]
        ancestry = lambda a, b: a == b or (a == base and b in (cand, fence))  # noqa: E731
        w = lambda: Workflow(f.sc.derive(ancestry=ancestry))  # noqa: E731
        f.sc.admit(human(Reports(w()).late_attention(n).id, "REJECT"))
        late = lambda: [o for o in w().obligations if o.kind == "COORDINATE" and "late" in o.target]  # noqa: E731
        (o,) = late()
        self.assertEqual(o.plan, "plan.work")
        _, change = f.decide(o, "AMEND", plan_change={"notes.txt": "reverted\n"})
        self.assertEqual(w().readiness(late()[0]).state, "WAITING", "its change is pending")
        f.integrate(*change)
        self.assertEqual(late(), [], "the change n made is undone")

    def test_an_unrelated_change_does_not_answer_the_non_item_revert(self) -> None:
        """Revision 84 (re-check N4): the AMEND's own change must change each unit ``n`` changed."""

        f, n, base, cand = self.fenced_plan_change()
        f.sc.absorb({})
        f.sc.entries[-1]["obs"] = cand
        f.sc.head = cand
        f.sc.files = {p: e.data.decode() for p, e in f.sc.trees[cand].items() if p != ".ssds/manifest.toml"}
        fence = f.sc.entries[n + 1]["absorption"]["fence"]["fence_commit"]
        ancestry = lambda a, b: a == b or (a == base and b in (cand, fence))  # noqa: E731
        w = lambda: Workflow(f.sc.derive(ancestry=ancestry))  # noqa: E731
        f.sc.admit(human(Reports(w()).late_attention(n).id, "REJECT"))
        f.sc.absorb({"notes.txt": "someone else edited it\n"})  # the unit n changed is now elsewhere
        late = lambda: [o for o in w().obligations if o.kind == "COORDINATE" and "late" in o.target]  # noqa: E731
        _, change = f.decide(late()[0], "AMEND", plan_change={"records.md": "# Records\nunrelated\n"})
        f.integrate(*change)
        self.assertEqual(len(late()), 1, "the AMEND's own change did not touch what n changed")

    def test_a_fence_reject_derives_nothing_further(self) -> None:
        f, n, _, _ = self.fenced_plan_change()
        f.sc.admit(human(Reports(f.w()).fence_attention(n).id, "REJECT"))
        self.assertEqual([o for o in f.w().obligations if o.kind == "COORDINATE"
                          and ("reapply" in o.target or "late" in o.target)], [])


class JointInvariant(unittest.TestCase):
    """R87, catalogue §10.2's row: no ``JOINT_INVARIANT`` for a fenced admission's change or a fencing absorption;
    a late publication's reaching absorption derives one only once the human's ``ACCEPT`` counts."""

    def test_fenced_then_late(self) -> None:
        from ._scenario import Scenario, agent
        from .test_obligations import HUMANS, TWO

        sc = Scenario(TWO, {"arch.md": "a\n", "impl.md": "i\n", "spec.toml": "s\n"}, policy=HUMANS)
        base = sc.head
        sc.integrate({"impl.md": "i2\n"}, agent("maker"), "t-n")
        n, cand = sc.position - 1, sc.head
        invariants = lambda anc=None: Workflow(sc.derive(ancestry=anc)).of_kind("JOINT_INVARIANT")  # noqa: E731
        self.assertEqual(len(invariants()), 1, "the integration changes the invariant's scope")
        fence = sc.fence(n)
        self.assertEqual(invariants(), [], "neither the fenced admission nor the fencing absorption derives one")
        sc.refused()
        sc.absorb({})
        sc.entries[-1]["obs"] = cand  # C_n lands late
        sc.head = cand
        ancestry = lambda a, b: a == b or (a == base and b in (cand, fence))  # noqa: E731
        self.assertEqual(invariants(ancestry), [], "not before the human's ACCEPT")
        sc.admit(human(Reports(Workflow(sc.derive(ancestry=ancestry))).late_attention(n).id, "ACCEPT"))
        (o,) = invariants(ancestry)
        self.assertEqual(o.target["change"], sc.derive(ancestry=ancestry).s.h.chain.entries[n + 3].digest,
                         "the absorption reaching C_n")


class Briefs(unittest.TestCase):
    def test_the_fence_attention_states_its_outcomes(self) -> None:
        """R88: C22's cost, "the outcome names carry the meaning ... which no text states"."""

        from ssds.interface.render import Renderer

        t = Fenced()
        o = next(o for o in t.w().obligations if o.kind == "HUMAN_ATTENTION" and "fence" in o.target)
        text = Renderer._r3_outcomes(type("R", (), {"w": t.w()})(), o)
        self.assertIn("ACCEPT re-applies", text)
        self.assertIn("REJECT keeps the fence", text)


if __name__ == "__main__":
    unittest.main()
