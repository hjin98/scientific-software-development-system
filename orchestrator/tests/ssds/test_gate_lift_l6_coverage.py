"""Gate-lift plan L6: tests owed that its parts' suites left out (plan §4.8 "Tests owed", readings R81-R92 at revision
84; SD-176 to SD-178; catalogue §10.2, §15.5, §22.3, §31.4).

Each test names the reading it covers. Ledgers are hand-built, as L6a-L6d's (integrations stay gated until L7), and
reuse their fixtures: ``test_gate_lift_l6a.integrated``, ``test_gate_lift_l6d.Fenced``/``NonItem``/``human`` and
``test_routes.Flow``.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.admission.legality import Legality
from ssds.derivation import Workflow
from ssds.derivation.reports import Reports

from . import test_gate_lift_l6d as l6d
from ._fixtures import lifecycle_body, record
from ._scenario import HUMAN, OWNER, Scenario, agent, judgment, on_record
from .test_gate_lift_l6a import integrated
from .test_routes import PRINCIPAL, document_item

human = l6d.human

L7_WAIT = "admitted from L7"  # K4's wait, removed by L7f (gate-lift plan R126): asserted absent
L8_WAIT = "admitted from L8"
AWAITING = "awaiting the plan change"


def loss(sc: Scenario, retained: int) -> None:
    """A loss boundary (§22.1): a ``LEDGER_LOSS`` retaining every entry up to ``retained``, as L6b's."""

    rec = record("LEDGER_LOSS", target=None, actor="human:SHA256:owner", fields={
        "retained": {"position": retained}, "abandoned": [], "report": "sha256:" + "b" * 64, "controls": {}})
    sc.entries.append(lifecycle_body(sc.position, rec, obs=None))


class Late:
    """A hand-built late publication (L6b's): ``n`` integrated, fenced, settled on ``F_k`` (``OVERTAKEN``), then a
    later absorption observes ``C_n`` (§22.2: ``late(n)``)."""

    def __init__(self, land: bool = True) -> None:
        self.sc, self.n = integrated()
        self.base = self.sc.entries[self.n]["admission"]["base_commit"]
        self.candidate = self.sc.entries[self.n]["admission"]["admitted_commit"]
        self.fence_commit = self.sc.fence(self.n)
        self.sc.refused()  # observes F_k: settles n, OVERTAKEN
        if land:
            self.land()

    def land(self) -> None:
        self.sc.absorb({})
        self.sc.entries[-1]["obs"] = self.candidate
        # the head moves with obs, as the other fixtures do, so the next entry observes C_n, not a stale head (gate-lift
        # plan §4.9, R116: L6's fixture repaired at L7b)
        self.sc.head = self.candidate

    def ancestry(self, a: str, b: str) -> bool:
        return a == b or (a == self.base and b in (self.candidate, self.fence_commit))

    def head(self):
        return self.sc.derive(ancestry=self.ancestry)

    def legality(self) -> Legality:
        return Legality(self.head())

    def attention(self) -> str:
        return Reports(Workflow(self.head())).late_attention(self.n).id


class LateAttentionOneAnswer(unittest.TestCase):
    """R81 for the late attention: "One request, one answer" (revision 81, check D5) on "the same fence or late
    attention", in every order; the first that counts answers it, so a second request's answer is
    ``OBLIGATION_NOT_DERIVED``; "a loss boundary that takes the first out of force reopens it"."""

    def test_two_answers_in_one_request_refused_in_both_orders(self) -> None:
        late = Late()
        legality = late.legality()
        attention = late.attention()
        accept, reject = human(attention, "ACCEPT"), human(attention, "REJECT")
        for records in ([accept, reject], [reject, accept]):
            with self.subTest(order=[r["outcome"] for r in records]):
                self.assertIn("OBLIGATION_RESULT_DUPLICATE", legality.request_codes({}, records))
        self.assertNotIn("OBLIGATION_RESULT_DUPLICATE", legality.request_codes({}, [reject]), "one answer is one")

    def test_a_second_request_finds_it_answered(self) -> None:
        late = Late()
        attention = late.attention()
        late.sc.admit(human(attention, "ACCEPT"))
        self.assertEqual(late.legality().codes(human(attention, "REJECT")), {"OBLIGATION_NOT_DERIVED"})

    def test_a_loss_boundary_reopens_it(self) -> None:
        late = Late()
        attention = late.attention()
        late.sc.admit(human(attention, "REJECT"))
        decided = late.sc.position - 1
        self.assertEqual(Reports(Workflow(late.head())).late_answer(late.n), "REJECT")
        loss(late.sc, decided - 1)
        w = Workflow(late.head())
        self.assertIsNone(Reports(w).late_answer(late.n), "the decision is no longer in force")
        self.assertIn(attention, {o.id for o in w.obligations}, "the late attention is derived again")
        self.assertEqual(late.legality().codes(human(attention, "ACCEPT")), set(), "and answerable again")


class LateAttentionAdmitted(unittest.TestCase):
    """R82: R30's target set widened by "the derived ``LATE_PUBLICATION`` floor attentions"; "Outcomes stay
    ``ACCEPT``/``REJECT`` (``authorize.py:161-168``); ``ACKNOWLEDGE``, ``ANSWER``, ``REDIRECT`` and ``MOOT`` stay
    ``SCHEMA_UNSUPPORTED``"."""

    def test_admitted_once_derived_and_not_before(self) -> None:
        late = Late(land=False)
        attention = late.attention()  # the id of n's late attention, before C_n has landed
        self.assertNotIn(late.n, Reports(Workflow(late.head()))._late)
        self.assertEqual(late.legality().codes(human(attention, "ACCEPT")), {"OBLIGATION_NOT_DERIVED"},
                         "not late: no late attention to answer")
        late.land()
        legality = late.legality()
        for outcome in ("ACCEPT", "REJECT"):
            with self.subTest(outcome=outcome):
                self.assertEqual(legality.codes(human(attention, outcome)), set())

    def test_other_outcomes_are_refused_at_authorization(self) -> None:
        """Through the authorization owner (``admission/authorize.authorize``), on the trial state."""

        from ssds.admission.authorize import authorize

        late = Late()
        d = late.head()
        attention = late.attention()
        fence = Reports(Workflow(d)).fence_attention(late.n).id
        for target in (attention, fence):
            for outcome in ("ACKNOWLEDGE", "ANSWER", "REDIRECT", "MOOT"):
                with self.subTest(target=target[:15], outcome=outcome):
                    auth = authorize({}, [human(target, outcome)], d, None)
                    self.assertTrue(any("SCHEMA_UNSUPPORTED" in codes for _, codes in auth.refused), auth.refused)
            for outcome in ("ACCEPT", "REJECT"):
                with self.subTest(target=target[:15], outcome=outcome):
                    auth = authorize({}, [human(target, outcome)], d, None)
                    self.assertEqual(auth.refused, (), "ACCEPT and REJECT pass authorization")


class FenceAcceptAcrossLate(unittest.TestCase):
    """R85 and R81 (re-check N-e): "an earlier decision stands" — a fence ``ACCEPT`` admitted before an ABA return
    reaches ``C_n`` keeps its consequences, and "The late publication is a new event with its own decision" (I10).
    ``ACCEPT`` takes routes 2 and on; with ``C_n`` landed, §22.3: the item obligation stays open "unless the absorbed
    history already carries its outputs and the predicate holds, when a re-application is a duplicate discharge"."""

    def test_an_accepted_fence_then_late_takes_routes_two_and_on(self) -> None:
        t = l6d.Fenced()
        t.settle()
        t.decide_fence("ACCEPT")
        self.assertEqual(t.route(), "re-dispatch", "before late: the fence moved the outputs (R12)")
        t.go_late()
        self.assertEqual(t.reports().fence_answer(t.n), "ACCEPT", "the decision record stands")
        self.assertEqual(t.route(), "discharged", "C_n carries the reviewed outputs: no route 1, no re-application")
        self.assertIn(t.reports().late_attention(t.n).id, {o.id for o in t.w().obligations},
                      "the late publication is a new event with its own decision")


class EscalationsWait(unittest.TestCase):
    """R85 and R92: "``ESCALATE`` does not answer it (§15.5), so the coordination stays derived"; every
    ``HUMAN_ATTENTION({escalated})`` waits, "a human decision on an escalation is admitted from L8"; "Elsewhere
    ``ESCALATE`` does answer the coordination (a report's ``COORDINATE`` ...), and the escalation attention is the
    matter's only remaining obligation: it waits"."""

    def test_a_kept_fences_escalation(self) -> None:
        t = l6d.Fenced()
        t.settle()
        t.decide_fence("REJECT")
        (item,) = t.w().items.all
        (kept,) = [o for o in item.route.decisions if o.target.get("condition") == "kept-fence"]
        escalate, _ = t.f.decide(kept, "ESCALATE")
        w = t.w()
        self.assertEqual(t.route(), "COORDINATE:kept-fence")
        self.assertIn(kept.id, {o.id for o in w.obligations}, "the kept fence's coordination stays derived")
        (escalated,) = [o for o in w.obligations if o.kind == "HUMAN_ATTENTION"
                        and o.target.get("escalated") == escalate["id"]]
        readiness = w.readiness(escalated)
        self.assertEqual(readiness.state, "WAITING")
        self.assertTrue(any(L8_WAIT in why for why in readiness.waiting_on))

    def test_a_reports_escalation(self) -> None:
        from .test_reports import FILES, MANIFEST, coordinate, report

        sc = Scenario(MANIFEST, FILES, policy='schema = 1\n[workflow]\nstanding_plan = "plan.standing"\n')
        blocker = report("BLOCKER", ["arch"], reasons=("ENVIRONMENT",))
        sc.admit(blocker)
        self.assertIn(blocker["id"], coordinate(Workflow(sc.derive())))
        escalate = judgment("COORDINATION_DECISION", {"records": [blocker["id"]]}, "ESCALATE", actor=PRINCIPAL,
                            actor_class="AGENT", fields={"tasks": []})
        sc.admit(escalate)
        w = Workflow(sc.derive())
        self.assertNotIn(blocker["id"], coordinate(w), "ESCALATE answers a report's COORDINATE")
        (escalated,) = [o for o in w.obligations if o.kind == "HUMAN_ATTENTION"
                        and o.target.get("escalated") == escalate["id"]]
        readiness = w.readiness(escalated)
        self.assertEqual(readiness.state, "WAITING")
        self.assertTrue(any(L8_WAIT in why for why in readiness.waiting_on))


class LateRevertAfterR2(unittest.TestCase):
    """R86 (revision 84, consolidated): answered "once some in-force principal ``AMEND`` names it and ``n``'s item
    obligation ... is no longer derived ... The rule reads the state ... an R2 before the late ``REJECT`` satisfies
    it once an ``AMEND`` names the coordination"; keyed on ``n``'s entry digest "whether or not ``n``'s item obligation
    is still derived"; "A refused plan change ... makes it ready again" (no longer pending)."""

    def test_an_r2_before_the_late_reject_counts_once_an_amend_names_it(self) -> None:
        t = l6d.Fenced()
        t.settle()
        t.go_late()
        (item,) = t.w().items.all
        t.f.sc.integrate({"plans/work.md": document_item(prose="Revert the solver notes.\n")}, PRINCIPAL, "p-r2")
        self.assertNotIn((item.unit, item.key), [(i.unit, i.key) for i in t.w().items.all],
                         "the R2 ended n's item obligation")
        t.decide_late("REJECT")
        o = t.coordination("late")
        self.assertIsNotNone(o, "derived although n's item obligation is no longer derived")
        self.assertEqual(o.target["late"], t.w().s.h.chain.entries[t.n].digest)
        t.f.decide(o, "AMEND")
        self.assertIsNone(t.coordination("late"), "an AMEND names it and the obligation is gone")

    def test_a_refused_plan_change_is_no_longer_pending(self) -> None:
        t = l6d.Fenced()
        t.settle()
        t.go_late()
        t.decide_late("REJECT")
        _, (x, _) = t.f.decide(t.coordination("late"), "AMEND", plan_change={
            "plans/work.md": document_item(budget=2, prose="Revert the solver notes.\n")})
        readiness = t.w().readiness(t.coordination("late"))
        self.assertTrue(any(AWAITING in why for why in readiness.waiting_on), "pending")
        sc = t.f.sc
        from ._fixtures import admission_body

        sc.entries.append(admission_body(sc.position, sc.head, sc.head, decision="REJECT", integrates=x))
        o = t.coordination("late")
        self.assertIsNotNone(o, "a refused plan change answers nothing")
        readiness = t.w().readiness(o)
        self.assertTrue(all(AWAITING not in why for why in readiness.waiting_on), "no longer pending: amend again")
        self.assertFalse(any(L7_WAIT in why for why in readiness.waiting_on), "R126: K4 removed")
        self.assertEqual(readiness.state, "READY", "the principal amends again, its AMEND admissible since L7f")


class JointInvariantCoverage(unittest.TestCase):
    """R87, catalogue §10.2's row: none "for the scope change of an admission that is fenced or ``OVERTAKEN``"; "an
    ``UNKNOWN`` class (no ancestry reader) of an unfenced admission keeps today's derivation"; "After a late
    ``REJECT`` ... no ``JOINT_INVARIANT`` at all"; R79: a historical view never sees a later record."""

    FILES = {"arch.md": "a\n", "impl.md": "i\n", "spec.toml": "s\n"}

    def scenario(self) -> Scenario:
        from .test_obligations import HUMANS, TWO

        return Scenario(TWO, dict(self.FILES), policy=HUMANS)

    def test_an_unfenced_overtaken_admission_derives_none_unknown_keeps_it(self) -> None:
        from ssds.derivation.publication import OVERTAKEN, UNKNOWN, Publication

        sc = self.scenario()
        base = sc.head
        sc.integrate({"impl.md": "i2\n"}, agent("maker"), "t-n")
        n, cand = sc.position - 1, sc.head
        foreign = sc.absorb({"spec.toml": "s2\n"})  # the first later obs: not C_n, outside the invariant's units
        ancestry = lambda a, b: a == b or (a == base and b in (cand, foreign))  # noqa: E731
        known, unknown = sc.derive(ancestry=ancestry), sc.derive()
        self.assertEqual(Publication(known.s.h).classes[n], OVERTAKEN)
        self.assertEqual(Publication(unknown.s.h).classes[n], UNKNOWN)
        self.assertEqual(known.s.fences, {}, "unfenced")
        self.assertEqual(Workflow(known).of_kind("JOINT_INVARIANT"), [], "OVERTAKEN: none")
        self.assertEqual([o.target["change"] for o in Workflow(unknown).of_kind("JOINT_INVARIANT")],
                         [unknown.s.h.chain.entries[n].digest], "UNKNOWN keeps n's")

    def late(self) -> tuple[Scenario, int, object]:
        sc = self.scenario()
        base = sc.head
        sc.integrate({"impl.md": "i2\n"}, agent("maker"), "t-n")
        n, cand = sc.position - 1, sc.head
        fence = sc.fence(n)
        sc.refused()
        sc.absorb({})
        sc.entries[-1]["obs"] = cand  # C_n lands late
        sc.head = cand
        return sc, n, (lambda a, b: a == b or (a == base and b in (cand, fence)))

    def test_a_late_reject_leaves_the_reaching_absorption_without_one(self) -> None:
        sc, n, ancestry = self.late()
        sc.admit(human(Reports(Workflow(sc.derive(ancestry=ancestry))).late_attention(n).id, "REJECT"))
        self.assertEqual(Reports(Workflow(sc.derive(ancestry=ancestry))).late_answer(n), "REJECT")
        self.assertEqual(Workflow(sc.derive(ancestry=ancestry)).of_kind("JOINT_INVARIANT"), [])

    def test_a_historical_view_does_not_apply_a_later_accept(self) -> None:
        sc, n, ancestry = self.late()
        sc.admit(human(Reports(Workflow(sc.derive(ancestry=ancestry))).late_attention(n).id, "ACCEPT"))
        decided = sc.position - 1
        head = Workflow(sc.derive(ancestry=ancestry))
        self.assertEqual(len(head.of_kind("JOINT_INVARIANT")), 1, "at the head the ACCEPT counts")
        self.assertEqual(Workflow(sc.derive(decided - 1, ancestry=ancestry)).of_kind("JOINT_INVARIANT"), [])
        self.assertEqual(head.at(decided - 1).of_kind("JOINT_INVARIANT"), [], "the shared historical view too")


class LateBrief(unittest.TestCase):
    """R88: "The fence and late attentions' briefs state ``ACCEPT`` and ``REJECT`` and what each does"; §22.3: "the
    human chooses, with the product showing ``C_n``, to accept it or revert by an ordinary admission"; R86: a
    ``REJECT`` has the principal revert it by an ``AMEND`` (SD-176)."""

    def test_the_late_attention_states_its_outcomes(self) -> None:
        from ssds.interface.render import Renderer

        late = Late()
        w = Workflow(late.head())
        o = next(o for o in w.obligations if o.id == Reports(w).late_attention(late.n).id)
        text = Renderer._r3_outcomes(type("R", (), {"w": w})(), o)
        self.assertIn("ACCEPT keeps the late publication", text)
        self.assertIn("REJECT", text)
        self.assertIn("revert", text)
        self.assertIn("AMEND", text)


class ReapplyCoordination(unittest.TestCase):
    """R91 (SD-177): a fence ``ACCEPT`` of a non-item admission derives ``COORDINATE(plan)``, "answered only by an
    ``AMEND`` re-submitting the change as a new request, counted once its plan change has integrated and is not
    fenced ..., with R86's wait; ``ESCALATE``, ``DECLINE`` and ``CHALLENGE`` do not answer it"."""

    def accepted(self):
        f, n, _, _ = l6d.NonItem().fenced_plan_change()
        f.sc.admit(human(Reports(f.w()).fence_attention(n).id, "ACCEPT"))
        def reapply() -> list:
            return [o for o in f.w().obligations if o.kind == "COORDINATE" and "reapply" in o.target]

        return f, reapply

    def test_pending_then_integrated(self) -> None:
        f, reapply = self.accepted()
        (o,) = reapply()
        _, change = f.decide(o, "AMEND", plan_change={"notes.txt": "a plan-side change, again\n"})
        (o,) = reapply()
        readiness = f.w().readiness(o)
        self.assertEqual(readiness.state, "WAITING")
        self.assertTrue(any(AWAITING in why for why in readiness.waiting_on))
        f.integrate(*change)
        self.assertEqual(reapply(), [], "integrated and unfenced: answered")

    def test_escalate_and_challenge_do_not_answer_it(self) -> None:
        for outcome in ("ESCALATE", "CHALLENGE"):
            for carried in (False, True):
                with self.subTest(outcome=outcome, plan_change=carried):
                    f, reapply = self.accepted()
                    (o,) = reapply()
                    _, change = f.decide(o, outcome, plan_change={"notes.txt": "re-applied\n"} if carried else None)
                    if change is not None:
                        f.integrate(*change)
                    self.assertEqual([x.id for x in reapply()], [o.id], f"{outcome} does not answer it")


class NotSettledOtherDecisions(unittest.TestCase):
    """R84 (F41's list): "a support-tier judgment, a ``GATE_DECISION``, a principal or coordination decision" by a
    human that "names a record of ``n``'s integrated enactment ... or targets ``id(X)``" is refused ``NOT_SETTLED``
    while ``n`` is fenced and not settled; after settlement it is not."""

    def records(self, result: dict) -> dict[str, dict]:
        x = result["target"]["transformation"]
        return {
            "GATE_DECISION": judgment("GATE_DECISION", {"subject": {"subject": "records"}, "gate": "D4"}, "ACCEPT",
                                      actor=OWNER, basis=[on_record(result["id"])]),
            "COORDINATION_DECISION": judgment("COORDINATION_DECISION", {"records": [result["id"]]}, "DECLINE",
                                              actor=HUMAN, fields={"tasks": []}),
            "REVIEW": judgment("REVIEW", {"transformation": x}, "PASS", actor=HUMAN),
        }

    def test_before_and_after_settlement(self) -> None:
        sc, n = integrated()
        result = sc.entries[n]["records"][0]  # the integrated enactment's TASK_RESULT
        sc.fence(n)
        legality = Legality(sc.derive())
        for kind, rec in self.records(result).items():
            with self.subTest(kind=kind, settled=False):
                self.assertIn("NOT_SETTLED", legality.codes(rec))
        sc.refused()  # observes F_k: settles n
        legality = Legality(sc.derive())
        for kind, rec in self.records(result).items():
            with self.subTest(kind=kind, settled=True):
                self.assertNotIn("NOT_SETTLED", legality.codes(rec))



class LateAttentionOnlyCountingAnswers(unittest.TestCase):
    """R81: only a counting ``ACCEPT`` or ``REJECT`` answers the late attention; a human ``HUMAN_DECISION`` with
    another outcome (refused at authorization, possible only on a hand-built ledger) does not retire it."""

    def test_another_outcome_leaves_it_derived(self) -> None:
        late = Late()
        attention = late.attention()
        late.sc.admit(human(attention, "ANSWER"))
        w = Workflow(late.head())
        self.assertIn(attention, {o.id for o in w.obligations})
        self.assertIn(attention, w.decision_attentions())


if __name__ == "__main__":
    unittest.main()
