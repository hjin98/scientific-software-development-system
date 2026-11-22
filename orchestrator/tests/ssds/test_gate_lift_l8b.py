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

import hashlib
import json
import unittest

from ssds.admission.authorize import _record_codes
from ssds.admission.currency import Currency
from ssds.admission.legality import Legality
from ssds.admission.request import PublicationWaiting
from ssds.derivation import trial
from ssds.derivation.items import declinable
from ssds.ledger.read import with_id

from ._fixtures import admission_body, chain_of, commit, record
from ._scenario import OWNER, agent, content, fresh, judgment
from .test_gate_lift_l2b import UNCITED, PemFlow, recurrences
from .test_gate_lift_l3c import PLAIN, REF, PlanLedger
from .test_gate_lift_l3d import UNCITED as UNCITED_AT_ADMISSION
from .test_gate_lift_l4e import Reattesting
from .test_gate_lift_l6e import kept, kept_decision, objective_change as kept_change
from .test_gate_lift_l7e import WAIT, Lifted
from .test_gate_lift_l7f import CLAIMS, Principal
from .test_lint import item_block, plan_text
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


class SpentAtAdmission(Principal):
    """``Principal`` with a budget of one: an in-scope ``NO_PASS`` ends the one iteration, so the item routes
    ``COORDINATE:budget-spent`` to its principal (§10.4). A fixture: its tests are in the subclasses."""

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


class AtAdmission(SpentAtAdmission):
    """Tests 1 and 2 through the real Admission."""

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


def principal_decline(t, o, admission=None):
    """The principal's signed request on its issued task for ``o``: its records-only ``TASK_RESULT`` (C11) and a
    ``DECLINE`` naming ``o`` in ``target.records``, bound to ``o``. Returns (decision, result, decline)."""

    issued = t.issue_for(o)
    result = t.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                           fields={"slots": dict(CLAIMS)}), issued)
    dec = t.bind(record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="DECLINE", fields={"tasks": []}),
                 issued)
    request = t.signed(issued, [result, dec])
    return (admission.admit(request) if admission is not None else t.admit(request)), result, dec


def human_decline(t, o) -> tuple:
    """An authenticated human's signed records-only request carrying a ``DECLINE`` naming ``o`` (§12.5: a held
    decision is answered only by an authenticated human). Returns (decision, decline)."""

    dec = record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="DECLINE", actor=t.human(),
                 actor_class="HUMAN", fields={"tasks": []})
    return t.by_human(dec), dec


def assert_only_invalid(t, got, *records) -> None:
    """R140 at the real Admission: the request passes steps 1-6, and its one refusal is the ``DECLINE``'s step-7
    ``OBLIGATION_OUTCOME_INVALID``; the whole request is rejected and nothing it carries is retained."""

    dec = records[-1]
    t.assertEqual(got.decision, "REJECT", got)
    t.assertEqual((got.reasons, got.refused), ((), ((dec["id"], tuple(INVALID)),)), got)
    t.assertEqual(got.admitted, ())
    retained = t.derive().s.records
    for rec in records:
        t.assertNotIn(rec["id"], retained)


def partition_spent(t, part0_scope=None) -> dict:
    """The principal's valid ``PARTITION`` of ``t.o`` (the spent-budget decision) into ``o1`` on ``records.md`` and
    ``o2`` writing nothing, with its result, admitted through the real Admission (E32)."""

    issued = t.issue_for(t.o)
    spec = json.dumps({"parts": [{"obligations": ["o1"], "write_scope": part0_scope or ["records.md"]},
                                 {"obligations": ["o2"], "write_scope": []}], "order": []},
                      sort_keys=True, separators=(",", ":"))  # a request carries an object as text
    digest = "sha256:" + hashlib.sha256(spec.encode()).hexdigest()
    answer = t.bind(with_id({**record("COORDINATION_DECISION", target={"records": [t.o.id]}, outcome="PARTITION",
                                      fields={"tasks": []}),
                             "refs": [{"store": "LEDGER", "digest": digest, "media_type": "application/json"}]}),
                    issued)
    result = t.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                           fields={"slots": dict(CLAIMS)}), issued)
    got = t.put(t.signed(issued, [answer, result], objects={digest: spec}))
    t.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
    return answer


class HumansAndPartsAtAdmission(SpentAtAdmission):
    """Tests 5 and 10 through the real Admission, on ``AtAdmission``'s spent budget (Codex build check B1)."""

    def test_5_an_authenticated_humans_decline_of_the_spent_budget_decision(self) -> None:
        """R140: a human's ``DECLINE`` is refused as a principal's is: the rule names no actor (catalogue §31.4)."""

        got, dec = human_decline(self, self.o)
        assert_only_invalid(self, got, dec)

    def test_5_a_held_decision_answered_by_an_authenticated_humans_decline(self) -> None:
        """R140, SD-55: three counted ``AMEND`` answers, each integrating its plan change (an Objective change, so the
        item keeps its identity) in one request through the real Admission, hold the chain's fourth decision for human
        attention; an authenticated human's signed ``DECLINE`` of it is refused ``OBLIGATION_OUTCOME_INVALID``, and the
        decision stays held."""

        for n in range(3):
            req, *_ = self.principal(self.o, files={
                "plans/work.md": plan_text(self.BLOCK, objective=f"Adaptive solver, round {n}.\n")})
            got = self.put(req)
            self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
            self.o = budget_decision(self.w().items.all[0])
        self.assertEqual((self.o.holder, self.w().items.all[0].route.route),
                         ("HUMAN", "human-attention:budget-spent"))
        got, dec = human_decline(self, self.o)
        assert_only_invalid(self, got, dec)
        self.assertEqual(self.w().items.all[0].route.route, "human-attention:budget-spent", "still held")

    def test_10_an_active_parts_route_decision(self) -> None:
        """R140 (Codex re-check B2): after a valid ``PARTITION``, a part whose one iteration ends on an in-scope
        ``NO_PASS`` routes its own ``COORDINATE:budget-spent`` (§13.7, §10.4); the principal's ``DECLINE`` of that part
        decision is refused as the item's is."""

        partition_spent(self)
        part = self.w().items.all[0].parts[0]
        issued = self.issue_for(part.obligation)
        result, x = self.submission(issued, files={"records.md": "# Records\nThe part.\n"})
        self.assertEqual(self.put(self.signed(issued, [result])).decision, "ACCEPT")
        req, _, _ = self.reviewer_request(x, self.verdict(x, "NO_PASS"),
                                          slots={"claims": [{"claim": REF}], "findings": FINDING_IN})
        self.assertEqual(self.put(req).decision, "ACCEPT")
        part = self.w().items.all[0].parts[0]
        self.assertEqual(part.route.route, "COORDINATE:budget-spent")
        o = budget_decision(part)
        self.assertIn("part", o.target)
        got, result, dec = principal_decline(self, o)
        assert_only_invalid(self, got, result, dec)

    def test_10_an_active_parts_record_keyed_decision(self) -> None:
        """R140: an active part's record-keyed ``DISCREPANCY`` decision (§10.4), through the real Admission."""

        partition_spent(self)
        part = self.w().items.all[0].parts[0]
        issued = self.issue_for(part.obligation)
        result, _ = self.submission(issued, slots=UNCITED_AT_ADMISSION)
        self.assertEqual(self.put(self.signed(issued, [result])).decision, "ACCEPT")
        (o,) = [o for o in self.w().items.all[0].parts[0].route.decisions if "conformance" in o.target]
        got, result, dec = principal_decline(self, o)
        assert_only_invalid(self, got, result, dec)


class RecordKeyedAtAdmission(Principal):
    """Tests 3 and 8's record-keyed families through the real Admission (Codex build check B1)."""

    def test_3_a_discrepancy_decision(self) -> None:
        """R140: the item's ``DISCREPANCY`` decision (a result citing no record, ``citations_support``; §10.4)."""

        issued = self.issue_for(self.item)
        result, _ = self.submission(issued, slots=UNCITED_AT_ADMISSION)
        self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        (o,) = [o for o in self.w().items.all[0].route.decisions if "conformance" in o.target]
        got, result, dec = principal_decline(self, o)
        assert_only_invalid(self, got, result, dec)

    def test_3_an_out_of_scope_no_pass_decision(self) -> None:
        """R140: the RR-8 finding decision of an out-of-item ``NO_PASS`` (``Principal.coordinate``)."""

        o = self.coordinate()
        self.assertIn("finding", o.target)
        got, result, dec = principal_decline(self, o)
        assert_only_invalid(self, got, result, dec)

    def test_8_an_adverse_prospective_acceptance_decision(self) -> None:
        """R140 with R39: a human's ``FAIL`` acceptance in the pending candidate's frame routes the item to its
        record-keyed ``acceptance`` decision; the principal's ``DECLINE`` of it is refused."""

        from ssds.derivation import transformation_of
        from ssds.derivation.frames import frame_of

        _, x = self.submitted()
        s = self.derive().s
        frame = frame_of(s, transformation_of(s, x))
        rev = frame.candidate_rev("records")
        acceptance = with_id({**record("ACCEPTANCE", target={"subject": "records",
                                                             "scope_id": frame.view.scope_id("records"), "rev": rev},
                                       outcome="FAIL", actor=self.human(), frame={"transformation": x},
                                       basis=[content("records", rev)]),
                              "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}})
        self.assertEqual(self.by_human(acceptance, attest=False).refused, ())
        (o,) = [o for o in self.w().items.all[0].route.decisions if "acceptance" in o.target]
        got, result, dec = principal_decline(self, o)
        assert_only_invalid(self, got, result, dec)


class RevalidationAtAdmission(PlanLedger):
    """Test 8's R54 family through the real Admission: ``test_gate_lift_l4e.AtAdmission``'s trajectory (an absorbed R1
    narrowing derives ``REVALIDATE(x)``; three records-only answers spend its budget)."""

    BLOCK = PLAIN.replace('write_scope = ["records.md"]', 'write_scope = ["records.md", "records"]')

    def test_8_a_spent_revalidation_budget_decision(self) -> None:
        """R140 with R54: the principal's ``DECLINE`` of the record-keyed ``revalidation`` decision is refused."""

        self.accept_plan()
        issued = self.issue_for(self.item_obligation())
        result, _ = self.submission(issued)
        rev = self.derive().s.view.rev("plan.work.item")
        result = self.bind(with_id({**result, "basis": [content("plan.work.item", rev)]}), issued)
        self.assertEqual(self.admit(self.signed(issued, [result])).refused, ())
        (self.product / "plans/work.md").write_text(plan_text(PLAIN))
        self.admission.absorb(self.entries(), commit(self.product, "an R1 narrowing"))
        (o,) = [o for o in self.w().obligations if o.kind == "REVALIDATE"]
        for _ in range(3):
            answer_issue = self.issue_for(o)
            rev = self.derive().s.view.rev("plan.work.item")
            answer = self.bind(with_id({**result, "target": {"task": answer_issue.envelope["task_id"]},
                                        "frame": "ADMITTED", "basis": [content("plan.work.item", rev)]}),
                               answer_issue)
            self.assertEqual(self.admit(self.signed(answer_issue, [answer])).refused, ())
        (d,) = [d for d in self.w().items.all[0].route.decisions if d.target.get("revalidation")]
        got, result, dec = principal_decline(self, d)
        assert_only_invalid(self, got, result, dec)


class FenceAndOrphanAtAdmission(Lifted):
    """L7e's real fence (an integration whose publisher paused; another incarnation fences it after the wait), and an
    RR-8 orphan, through the real Admission (Codex build check B1)."""

    principal = Principal.principal
    candidate_on = Principal.candidate_on

    def keep_fence(self):
        """The fence attention's ``REJECT``, admitted once ``n`` is settled (R78): the fence is kept."""

        _, n, _, _ = self.integrated(paused=True)
        other = self.incarnation()
        attention = self.fence_attention(n)
        with self.assertRaises(PublicationWaiting):
            other.admit(self.decision_request(attention, "REJECT"))
        self.now += WAIT
        other.admit(self.decision_request(attention, "REJECT"))  # refused NOT_SETTLED; its entry settles n
        self.assertEqual(other.admit(self.decision_request(attention, "REJECT")).refused, ())
        self.assertEqual(self.route(), "COORDINATE:kept-fence")
        return other

    def kept(self):
        (o,) = [o for o in self.workflow().items.of(self.o.id).route.decisions
                if o.target.get("condition") == "kept-fence"]
        return o

    def test_6_a_principals_decline_of_a_kept_fence_is_admitted(self) -> None:
        """§15.5: "for a kept fence also ``DECLINE``": the principal's ``DECLINE`` is admitted with its result, the
        record retained, and the item's route resumes (S3's case)."""

        other = self.keep_fence()
        got, result, dec = principal_decline(self, self.kept(), other)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(set(got.admitted), {result["id"], dec["id"]})
        self.assertIn(dec["id"], self.state().records)
        self.assertEqual(self.route(), "re-dispatch")

    def test_6_an_authenticated_humans_decline_of_a_held_kept_fence_decision_is_admitted(self) -> None:
        """§15.5 with SD-55: three counted ``AMEND`` answers integrate their plan changes; the fourth kept-fence
        decision is held for human attention, and an authenticated human's signed ``DECLINE`` of it is admitted,
        retained, and resumes the route."""

        self.keep_fence()
        for n in range(3):
            req, *_ = self.principal(self.kept(), files={
                "plans/work.md": plan_text(self.BLOCK, objective=f"Adaptive solver, round {n}.\n")})
            got = self.composed().admit(req)
            self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        held = self.kept()
        self.assertEqual((held.holder, self.route()), ("HUMAN", "human-attention:kept-fence"))
        got, dec = human_decline(self, held)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertIn(dec["id"], self.state().records)
        self.assertEqual(self.route(), "re-dispatch")

    def test_4_an_rr8_orphan_decision_after_a_prose_amendment(self) -> None:
        """R140 with RR-8 (B10's trajectory): an integrated enactment's standing human ``NO_PASS`` stating no findings
        (out of scope, E30) keys a finding decision; an absorbed prose amendment and its new plan acceptance derive a
        new item obligation, leaving the decision an orphan; the principal's ``DECLINE`` of it is refused."""

        self.integrated()
        s = self.derive().s
        review = with_id({**record("REVIEW", target={"transformation": self.x}, outcome="NO_PASS",
                                   frame={"transformation": self.x}, actor=self.human(),
                                   basis=[content("plan.work.item", s.view.rev("plan.work.item"))]),
                          "actor_class": "HUMAN", "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}})
        self.assertEqual(self.by_human(review, attest=False).refused, ())
        (self.product / "plans/work.md").write_text(plan_text(self.BLOCK, prose="Make the solver adaptive, fully.\n"))
        self.admission.absorb(self.entries(), commit(self.product, "a prose amendment"))
        self.accept_plan()
        (o,) = self.workflow().items.orphan_decisions
        self.assertEqual(o.target.get("finding"), review["id"])
        got, result, dec = principal_decline(self, o)
        assert_only_invalid(self, got, result, dec)


class RecurrenceAtAdmission(PlanLedger):
    """Test 7 through the real Admission: two results failing one template derive ``recurrence.template`` (SD-133)."""

    def test_7_a_principals_decline_of_a_recurrence_decision_is_admitted(self) -> None:
        """§15.5's recurrence rows allow ``DECLINE`` with a reason: the principal's ``DECLINE`` is admitted with its
        result, retained, and answers the decision, which is no longer derived."""

        self.accept_plan()
        item = self.item_obligation()
        for n in range(2):
            issued = self.issue_for(item)
            result, _ = self.submission(issued, files={"records.md": f"# Records {n}\n"}, slots=UNCITED_AT_ADMISSION)
            self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        (d,) = [o for o in self.w().obligations if o.kind == "COORDINATE" and "recurrence" in o.target]
        got, result, dec = principal_decline(self, d)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(set(got.admitted), {result["id"], dec["id"]})
        self.assertIn(dec["id"], self.derive().s.records)
        self.assertNotIn(d.id, {o.id for o in self.w().obligations}, "answered")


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

    def test_9_an_answered_record_keyed_decision_at_the_predicate(self) -> None:
        """R140: item decisions are resolved "open or answered", the record-keyed ones included: a ``DISCREPANCY``
        decision answered by a counting ``AMEND`` is no longer derived, yet it is still resolved and refused by the one
        predicate, so a ``DECLINE`` naming it through the latent ``earlier`` set is refused at step 7 (same-family
        build check N1)."""

        f = Flow()
        f.submit("# Records\nCited.\n", slots=UNCITED)
        (o,) = [o for o in f.item().route.decisions if "conformance" in o.target]
        answer, change = f.decide(o, "AMEND", plan_change=objective_change(1))
        f.integrate(*change)
        w = f.w()
        self.assertNotIn(o.id, {x.id for x in w.obligations}, "answered: no longer derived")
        self.assertIn(o.id, w.items.decisions)
        self.assertTrue(w.items.decline_refused(o.id))
        self.assertEqual(step7(f.sc, decline(o.id, supersedes=[answer["id"]])), INVALID)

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
