"""Gate-lift plan §4.10, L8b: A16, a ``DECLINE`` on an item obligation's decision other than a kept fence's is refused
(reading R140).

R140: catalogue §31.4 lists "a ``DECLINE`` is refused for any other decision on an item obligation"; §15.5's decision
table allows ``DECLINE`` on an item route only "for a kept fence also ``DECLINE``". At step 7 a ``COORDINATION_
DECISION`` with outcome ``DECLINE`` is refused ``OBLIGATION_OUTCOME_INVALID`` when it names, in ``target.records`` or
by ``binding.obligation``, an item decision that is not a kept fence's route decision. Item decisions are resolved
from the decision itself (every route-chain decision a walk passes, open or answered; the record-keyed conformance,
finding, R39 acceptance and R54 revalidation decisions; RR-8 orphans), and one derivation predicate decides from the
decision's key whether ``DECLINE`` can answer it, read by ``_counts``, ``counts_for`` and Admission. It falls in R121's
first step, so the whole request is rejected, a co-submitted ``TASK_RESULT`` included. Recurrence decisions, the
``REFUSED`` reviews and reports' decisions, and the event-keyed late-revert and re-apply coordinations are not item
decisions (§15.5; R86, R91).

Tests 1 and 2 run the real ``Admission`` over a scratch ledger and product repository below TMPDIR (``test_gate_lift_
l7f.Principal``); the others assert the step-7 code at ``Legality`` on the trial of a request carrying the record
(the step-7 harness of ``test_phase_f_step5b_iii``), on scenario ledgers. Expected values come from the texts each test
cites, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.admission.authorize import _record_codes
from ssds.admission.currency import Currency
from ssds.admission.legality import Legality
from ssds.derivation import trial
from ssds.derivation.items import declinable
from ssds.ledger.read import with_id

from ._fixtures import admission_body, chain_of, record
from ._scenario import OWNER, agent, content, fresh, judgment
from .test_gate_lift_l2b import UNCITED, PemFlow, recurrences
from .test_gate_lift_l3c import REF
from .test_gate_lift_l4e import Reattesting
from .test_gate_lift_l6e import kept, kept_decision, objective_change as kept_change
from .test_gate_lift_l7f import CLAIMS, Principal
from .test_lint import item_block
from .test_partition import PartFlow, partitioned_and_worked
from .test_phase_f_step5b_iii import own_result, partition
from .test_routes import PRINCIPAL, SLOTS, Flow, document_item, objective_change
from .test_step5_review import finding_decision, integrated_then_objected

INVALID = {"OBLIGATION_OUTCOME_INVALID"}


def decline(decision_id: str | None, actor: str = PRINCIPAL, *, bound: bool = True, supersedes=(),
            target: dict | None = None) -> dict:
    """A ``DECLINE`` naming ``decision_id`` in ``target.records``; a principal's is bound to its coordination task and
    obligation (the production form), a human's carries no binding (a held decision, §12.5)."""

    human = actor.startswith("human:")
    rec = record("COORDINATION_DECISION", target=target or {"records": [decision_id]}, outcome="DECLINE", actor=actor,
                 actor_class="HUMAN" if human else "AGENT", fields={"tasks": []}, supersedes=list(supersedes))
    if bound and not human:
        rec["binding"] = fresh(actor, "coord-decline", obligation=decision_id)
    return with_id(rec)


def step7(sc, rec: dict, ancestry=None) -> set[str]:
    """Step 7's codes for ``rec`` in a request at the head; a principal's carries its task's result (C11)."""

    head = sc.derive(ancestry=ancestry)
    records = [rec] + ([own_result(rec)] if rec.get("binding") else [])
    entry = admission_body(sc.position, sc.head, sc.head, records=records)
    tried = trial(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__, entry, None, None, ancestry)
    return Legality(head, Currency(head).locate).codes(rec, tried)


def spent(budget: int = 1) -> Flow:
    f = Flow(budget=budget)
    f.iterate_adverse()
    return f


def budget_decision(holder):
    (d,) = [o for o in holder.route.decisions if o.target.get("condition") == "budget-spent"]
    return d


# -- tests 1 and 2: the real Admission --------------------------------------------------------------------------------

SPENDABLE = item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', o1_verifier='"REVIEW"',
                       secondary="[]", dependencies="{}", budget=1)
FINDING_IN = [{"finding": REF, "materiality": "ROUTINE", "units": ["records"]}]


class AtAdmission(Principal):
    """``Principal`` with a budget of one: an in-scope ``NO_PASS`` ends the one iteration, so the item routes
    ``COORDINATE:budget-spent`` to its principal (§10.4)."""

    BLOCK = SPENDABLE

    def setUp(self) -> None:
        super().setUp()
        _, x = self.submitted()
        req, _, _ = self.reviewer_request(x, self.verdict(x, "NO_PASS"),
                                          slots={"claims": [{"claim": REF}], "findings": FINDING_IN})
        self.assertEqual(self.admit(req).decision, "ACCEPT")
        (item,) = self.w().items.all
        self.assertEqual(item.route.route, "COORDINATE:budget-spent")
        self.o = budget_decision(item)

    def records_only(self, target: dict):
        issued = self.issue_for(self.o)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                  fields={"slots": dict(CLAIMS)}), issued)
        dec = self.bind(record("COORDINATION_DECISION", target=target, outcome="DECLINE", fields={"tasks": []}), issued)
        return self.put(self.signed(issued, [result, dec])), result, dec

    def assert_refused(self, got, result, dec) -> None:
        self.assertEqual(got.decision, "REJECT", got)
        self.assertEqual(dict(got.refused).get(dec["id"]), tuple(INVALID), got)
        self.assertEqual(got.admitted, (), "the whole request, its TASK_RESULT included (R121's first step)")
        records = self.state().records
        self.assertNotIn(result["id"], records)
        self.assertNotIn(dec["id"], records)
        self.assertEqual(self.w().items.all[0].route.route, "COORDINATE:budget-spent", "nothing answered")

    def test_1_a_decline_naming_the_spent_budget_decision_in_target_records(self) -> None:
        """R140 (catalogue §31.4, §15.5): a principal's ``DECLINE`` naming the spent-budget route decision in
        ``target.records``, on its issued ``COORDINATE`` task, is refused ``OBLIGATION_OUTCOME_INVALID`` at step 7,
        the only code of a request that passes steps 1-6."""

        got, result, dec = self.records_only({"records": [self.o.id]})
        self.assert_refused(got, result, dec)
        self.assertEqual(got.reasons, ())

    def test_2_the_same_decision_named_only_by_binding_obligation(self) -> None:
        """R140 (same-family B3): "It names one when the decision is in its ``target.records`` or is its
        ``binding.obligation``. That is the production form". On the principal's one-request path (``candidates``) the
        co-submitted ``TASK_RESULT`` is rejected with it."""

        got, result, dec = self.records_only({"units": ["plan.work"]})
        self.assertEqual(dec["binding"]["obligation"], self.o.id)
        self.assert_refused(got, result, dec)
        req, result, dec, *_ = self.principal(self.o, decision="DECLINE")
        got = self.put(req)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertEqual(dict(got.refused).get(dec["id"]), tuple(INVALID), got)
        self.assertEqual(got.admitted, ())
        self.assertNotIn(result["id"], self.state().records)


# -- tests 3-10: the step-7 harness on scenario ledgers ---------------------------------------------------------------


class RecordKeyed(unittest.TestCase):
    def test_3_a_discrepancy_decision(self) -> None:
        """R140: a record-keyed ``DISCREPANCY`` decision (§10.4: a ``DISCREPANCY`` of the latest unintegrated
        result goes to the principal) is an item decision, so a ``DECLINE`` naming it is refused."""

        f = Flow()
        f.submit("# Records\nCited.\n", slots=UNCITED)
        (o,) = [o for o in f.item().route.decisions if "conformance" in o.target]
        self.assertEqual(step7(f.sc, decline(o.id)), INVALID)
        self.assertEqual(step7(f.sc, decline(o.id, bound=False)), INVALID, "named in target.records alone")

    def test_3_an_out_of_scope_no_pass_decision(self) -> None:
        """R140: the RR-8 finding decision of an out-of-scope ``NO_PASS`` is an item decision."""

        f = Flow()
        x, cand = f.submit("# Records\nDocumented.\n")
        review = f.review(x, cand, "NO_PASS", findings=[{"units": ["design"]}])
        o = finding_decision(f.item(), review)
        self.assertEqual(step7(f.sc, decline(o.id)), INVALID)

    def test_3_the_item_level_no_part_chains_decision(self) -> None:
        """R140: the item-level-no-part chain's route decision (§10.4 route 4, reading E32) is not a kept fence's."""

        f = partitioned_and_worked()
        f.item_level("NO_PASS")
        (o,) = [o for o in f.item().route.decisions if o.target.get("condition") == "item-level-no-part"]
        self.assertEqual(step7(f.sc, decline(o.id)), INVALID)

    def test_4_an_rr8_orphan_decision_after_a_prose_amendment(self) -> None:
        """R140: an RR-8 orphan decision (``Items.orphan_decisions``; Phase E's B10 fixture) is an item decision."""

        f = Flow()
        objection = integrated_then_objected(f)
        o = finding_decision(f.item(), objection)
        f.sc.absorb({"plans/work.md": document_item(prose="Document the solver fully.\n")})
        f.accept_plan()
        w = f.w()
        self.assertIn(o.id, {d.id for d in w.items.orphan_decisions})
        self.assertEqual(step7(f.sc, decline(o.id)), INVALID)

    def test_8_acceptance_and_revalidation_decisions(self) -> None:
        """R140 (Codex re-check B2): R39's record-keyed adverse prospective acceptance decision and R54's spent
        ``REVALIDATE`` budget decision are item decisions: a ``DECLINE`` naming either is refused."""

        f = Flow()
        x, cand = f.submit("# Records\nThe solver adapts.\n")
        v = f.sc.view(cand)
        f.sc.admit(judgment("ACCEPTANCE", {"subject": "records", "scope_id": v.scope_id("records"),
                                           "rev": v.rev("records")}, "FAIL", actor=OWNER, frame={"transformation": x},
                            basis=[content("records", v.rev("records"))]))
        (o,) = [o for o in f.item().route.decisions if "acceptance" in o.target]
        self.assertEqual(step7(f.sc, decline(o.id, OWNER)), INVALID)

        r = Reattesting(budget=3)
        r.submit_x()
        r.tighten(budget=2)
        (reval,) = r.revalidations()
        for n in range(2):
            answer = record("TASK_RESULT", target={"task": f"answer-{n}"}, outcome="COMPLETE", actor=agent("maker"),
                            actor_class="AGENT", fields={"slots": SLOTS})
            answer["binding"] = dict(fresh(agent("maker"), f"answer-{n}"), obligation=reval.id)
            r.sc.admit(with_id(answer))
        (o,) = [o for o in r.item().route.decisions if "revalidation" in o.target]
        self.assertEqual(step7(r.sc, decline(o.id, OWNER)), INVALID)


class Chains(unittest.TestCase):
    def test_5_a_held_spent_budget_decision_answered_by_a_humans_decline(self) -> None:
        """R140, SD-55: the spent-budget chain's fourth decision, held for human attention after three counted
        ``AMEND`` answers, is still not a kept fence's: an authenticated human's ``DECLINE`` is refused."""

        f = spent()
        for n in (1, 2, 3):
            _, change = f.decide(budget_decision(f.item()), "AMEND", plan_change=objective_change(n))
            f.integrate(*change)
        held = budget_decision(f.item())
        self.assertEqual((held.holder, f.route()), ("HUMAN", "human-attention:budget-spent"))
        self.assertEqual(step7(f.sc, decline(held.id, OWNER)), INVALID)

    def test_6_a_kept_fences_coordination_is_declinable(self) -> None:
        """§15.5: "for a kept fence also ``DECLINE``": a principal's ``DECLINE`` of a kept fence's coordination, and an
        authenticated human's on its held decision, pass step 7, and the route resumes (S3's cases), as today."""

        t = kept()
        o = kept_decision(t)
        self.assertEqual(step7(t.f.sc, decline(o.id), t.ancestry), set())
        t.f.decide(o, "DECLINE")
        self.assertEqual(t.route(), "re-dispatch")

        t = kept()
        for n in (1, 2, 3):
            _, change = t.f.decide(kept_decision(t), "AMEND", plan_change=kept_change(n))
            t.f.integrate(*change)
        held = kept_decision(t)
        self.assertEqual((held.holder, t.route()), ("HUMAN", "human-attention:kept-fence"))
        self.assertEqual(step7(t.f.sc, decline(held.id, OWNER), t.ancestry), set())
        t.f.decide(held, "DECLINE", actor=OWNER)
        self.assertEqual(t.route(), "re-dispatch")

    def test_7_a_recurrence_decision_is_declinable(self) -> None:
        """§15.5's recurrence rows allow ``DECLINE`` with a reason; a recurrence decision is not an item route's
        (``recurrence.template``, SD-133): admitted at step 7, as today."""

        f = PemFlow(budget=5)
        for n in (1, 2):
            f.submit(f"# Records {n}\n", outcome="PARTIAL", slots={"claims": []})
        (o,) = recurrences(f.w(), "template")
        self.assertEqual(step7(f.sc, decline(o.id)), set())


class ThePredicate(unittest.TestCase):
    def test_9_answered_route_decisions_at_the_predicate(self) -> None:
        """R140 (Codex re-check B2, N2): item decisions are resolved from the decisions themselves, answered ones
        included: an answered spent-budget route decision is refused by the one predicate, and an answered kept-fence
        route decision is permitted. The ``earlier`` supersession set is resolved by the same identity, and stays
        latent: authorization refuses a coordination decision's supersession ``SCHEMA_UNSUPPORTED``, kept."""

        f = spent()
        d = budget_decision(f.item())
        answer, change = f.decide(d, "AMEND", plan_change=objective_change(1))
        f.integrate(*change)
        w = f.w()
        self.assertNotIn(d.id, {o.id for o in w.obligations}, "answered: no longer derived")
        self.assertEqual(w.items.decisions[d.id].id, d.id)
        self.assertFalse(declinable(w.items.decisions[d.id]))
        self.assertTrue(w.items.decline_refused(d.id))
        correction = decline(d.id, supersedes=[answer["id"]])
        self.assertEqual(step7(f.sc, correction), INVALID, "named through the earlier set")
        d_ = f.sc.derive()
        self.assertIn("SCHEMA_UNSUPPORTED", _record_codes(correction, None, d_, None, None))

        t = kept()
        o = kept_decision(t)
        t.f.decide(o, "DECLINE")
        w = t.w()
        self.assertNotIn(o.id, {x.id for x in w.obligations})
        self.assertTrue(declinable(w.items.decisions[o.id]))
        self.assertFalse(w.items.decline_refused(o.id))

    def test_9_the_one_predicate_reads_the_key(self) -> None:
        """R140's one predicate, from the decision's key: a route decision whose condition is ``kept-fence``, and
        nothing else; a decision no derivation keys on an item is not refused by it."""

        f = spent()
        w = f.w()
        self.assertFalse(declinable(budget_decision(f.item())))
        self.assertFalse(w.items.decline_refused("sha256:" + "9" * 64), "not an item decision")


class Parts(unittest.TestCase):
    def test_10_a_parts_route_decision_and_a_replaced_parts(self) -> None:
        """R140 (Codex re-check B2): a part's spent-budget route decision is refused as the item's is; once a valid
        re-partition replaces that part (§13.7), its answered decision is still resolved, from the decision itself,
        and refused by the predicate, through the latent ``earlier`` set as the item's (test 9)."""

        f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        f.work_part(f.item().parts[0], {"records.md": "# Records done\n"})
        f.spend(f.item().parts[1].obligation, "notes/a.md")
        part = f.item().parts[1]
        o = f.budget_decision(part)
        self.assertIn(o.id, {x.id for x in f.w().obligations})
        self.assertEqual(step7(f.sc, decline(o.id)), INVALID)

        good, objects = partition(f, o.id, [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
        f.sc.objects[f.sc.position] = objects
        f.sc.admit(good)
        w = f.w()
        self.assertNotIn(part.obligation.id, {p.obligation.id for p in w.items.all[0].parts}, "replaced")
        self.assertTrue(w.items.decline_refused(o.id))
        self.assertEqual(step7(f.sc, decline(o.id, supersedes=[good["id"]])), INVALID)

    def test_10_a_parts_record_keyed_decision(self) -> None:
        """R140: "every decision derivation keys on an item or part", so a part's record-keyed ``DISCREPANCY``
        decision (its latest unintegrated result's, §10.4) is resolved on the part, not only through a chain walk."""

        f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        part = f.item().parts[1]
        f.counter += 1
        task = f"part-{f.counter}"
        base, cand, x, _ = f._candidate({"notes/a.md": "a cited\n"})
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": UNCITED})
        result["binding"] = dict(fresh(agent("maker"), task), obligation=part.obligation.id, item_key=part.key,
                                 write_scope=list(part.share[3]),
                                 item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
        f.sc.admit(with_id(result))
        (o,) = [o for o in f.item().parts[1].route.decisions if "conformance" in o.target]
        self.assertEqual(step7(f.sc, decline(o.id)), INVALID)


if __name__ == "__main__":
    unittest.main()
