"""Gate-lift plan §4.10, L8m: human answers to human attention through real signed Admission on ``ssds-rules/3``
(the detailing's readings R181-R192; SD-210 to SD-218).

Every answer here is a human's signed request admitted by the real ``Admission`` on a ``/3`` fixture ledger
(``test_gate_lift_l3c.PlanLedger`` with an ``ssds-rules/3`` genesis, which only a signed fixture genesis carries), and
every expectation is read from the detailing's text and the Stage S round's batch 8 (S-19's table, SD-210's counting,
SD-211's content member, R186's codes), never from the code under test. The ``/1`` twin is the same ledger on
``ssds-rules/1``, where R30, R82 and R92 stay in force (T12). Derivation-only cases are in
``test_gate_lift_l8m_derivation``.
"""

from __future__ import annotations

import hashlib
from functools import partial
from unittest import mock

from ssds.admission.genesis import admit_genesis
from ssds.admission.request import request_message
from ssds.core.api.v1 import canonical_json
from ssds.derivation import Attentions
from ssds.derivation.workflow import READY, WAITING
from ssds.ledger.read import L8KN_RULESET, with_id

from ._fixtures import record, sshsig
from .test_gate_lift_l3c import PlanLedger


def stored(value) -> tuple[str, dict[str, str]]:
    """One ``LEDGER``-store content object: its digest and the request ``objects`` carrying it."""

    text = canonical_json(value).decode("utf-8")
    digest = "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()
    return digest, {digest: text}


class Ledger(PlanLedger):
    """A real Admission ledger (the plan fixture, every subject ``NATIVE``) and a human who raises reports and answers
    their attention by signed records-only requests."""

    RULES = "ssds-rules/1"

    def setUp(self) -> None:
        super().setUp()
        self.notes = 0
        self.assertEqual(self.derive().s.h.ruleset(0)["system"], self.RULES)

    # -- the human's requests --------------------------------------------------------------------------------------

    def human_signed(self, records, objects=None):
        """A human's signed records-only request at the head."""

        req = self.request(list(records), base_position=len(self.entries()) - 1, objects=dict(objects or {}))
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def by(self, *records, objects=None):
        return self.admit(self.human_signed(records, objects))

    def report(self, kind="HUMAN_QUESTION", units=("records",), materiality="ROUTINE", reason=(), **fields) -> dict:
        """A human's report, made distinct by its typed provenance."""

        self.notes += 1
        rec = record(kind, target={"units": list(units)}, actor=self.human(), reason=reason,
                     fields={"materiality": materiality, **fields})
        return with_id({**rec, "provenance": {"attempt": self.notes}})

    def raised(self, *args, **kwargs) -> dict:
        rec = self.report(*args, **kwargs)
        got = self.by(rec)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return rec

    def decision(self, attention: str, outcome: str, *, text=None, supersedes=(), content=True, actor=None) -> tuple:
        """A human's ``HUMAN_DECISION`` on ``attention`` and the objects it needs: ``ANSWER`` carries its content object
        (SD-211) unless ``content`` is False; ``text`` makes the content, so the record, distinct."""

        fields, objects = {}, {}
        if outcome == "ANSWER" and content or content == "always":
            self.notes += 1
            digest, objects = stored({"answer": text or f"the human's answer {self.notes}"})
            fields["content_ref"] = {"digest": digest}
        rec = record("HUMAN_DECISION", target={"obligation": attention}, outcome=outcome, actor=actor or self.human(),
                     fields=fields, supersedes=supersedes)
        if outcome != "ANSWER" and text is not None:
            rec = with_id({**rec, "provenance": {"attempt": int(hashlib.sha256(text.encode()).hexdigest()[:7], 16)}})
        return rec, objects

    def answer(self, attention: str, outcome: str, **kwargs):
        rec, objects = self.decision(attention, outcome, **kwargs)
        return rec, self.by(rec, objects=objects)

    # -- the derived state -----------------------------------------------------------------------------------------

    def attentions(self, w=None):
        w = w or self.w()
        return [o for o in w.obligations if o.kind == "HUMAN_ATTENTION"]

    def attention_of(self, target: dict, w=None):
        found = [o for o in self.attentions(w) if o.target == target]
        return found[0] if found else None

    def codes(self, got) -> set[str]:
        return {c for _, why in got.refused for c in why} | set(got.reasons)

    def states(self, but: str) -> dict:
        """Every obligation but ``but``, with its readiness: what an answer to ``but`` must leave unchanged."""

        w = self.w()
        return {o.id: w.readiness(o) for o in w.obligations if o.id != but}

    def closes_only(self, attention, outcome: str, **kwargs):
        """A first answer admitted through signed Admission: the notification leaves the derived set, and every other
        obligation and its readiness is unchanged (S-19's A, Q and M cells; R187)."""

        before = self.states(attention.id)
        rec, got = self.answer(attention.id, outcome, **kwargs)
        self.assertEqual((got.decision, got.refused, got.reasons), ("ACCEPT", (), ()), got)
        self.assertNotIn(attention.id, {o.id for o in self.w().obligations}, "the counted answer closes it")
        self.assertEqual(self.states(attention.id), before, "and changes nothing else")
        return rec


class Rules3:
    """The mixin that gives a fixture an ``ssds-rules/3`` genesis (a signed fixture genesis, R181)."""

    RULES = L8KN_RULESET

    def spec(self, **overrides):
        return super().spec(**{"system": L8KN_RULESET, **overrides})

    def setUp(self) -> None:
        with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()


class Ledger3(Rules3, Ledger):
    MODES = {"*": {"mode": "NATIVE", "ruleset": L8KN_RULESET}}
    GOVERNS = {"mode": "NATIVE", "ruleset": L8KN_RULESET}

    def spec(self, **overrides):
        """With a second human key, for another human's records (T3)."""

        from ._fixtures import human_key

        if not hasattr(self, "public_b"):
            self.private_b, self.public_b = human_key(self.root, "second")
        return super().spec(**{"human_keys": (self.public, self.public_b), **overrides})

    def human_b(self) -> str:
        from ssds.ledger.read import human_key_id

        return human_key_id(self.public_b)

    def by_b(self, *records, objects=None):
        """The second human's signed records-only request at the head."""

        req = self.request(list(records), base_position=len(self.entries()) - 1, objects=dict(objects or {}))
        req["binding"] = {"human": {"actor": self.human_b(), "signature": sshsig(self.private_b, request_message(req))}}
        return self.admit(req)

    def issue_for(self, o, contract=None, route="HARNESS"):
        head = len(self.entries()) - 1
        self.branches += 1
        return self.issuer.issue(task_id=f"t-{self.branches}-{o.kind}", obligation_id=o.id, role=o.holder,
                                 contract_revision=contract or self.w().contract_revision(o), governs=self.GOVERNS,
                                 route=route, issued_at_position=head)

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        from .test_admission_requests import RequestFixture

        return RequestFixture.bind(self, with_id({**rec, "governs": issued.envelope["governs"]}), issued, keep_id,
                                   keep_actor)


# -- T1, T2: the table and the content member --------------------------------------------------------------------------

class Table(Ledger3):
    """T1: S-19's cells for the report kinds through Admission; an admitted cell changes only the attention."""

    def test_question_cells(self) -> None:
        question = self.raised("HUMAN_QUESTION", reason=["DECISION_NEEDED"])
        a = self.attention_of({"report": question["id"]})
        self.assertIsNotNone(a)
        self.assertEqual(a.params, {}, "keyed on its typed target with empty params (R183)")
        self.assertEqual(self.w().readiness(a).state, READY)
        for outcome in ("ACKNOWLEDGE", "ACCEPT", "REJECT", "REDIRECT"):
            with self.subTest(outcome=outcome):
                rec, got = self.answer(a.id, outcome)
                self.assertEqual(got.decision, "REJECT", got)
                self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_OUTCOME_INVALID",), got)
        self.closes_only(a, "ANSWER")
        other = self.raised("HUMAN_QUESTION", reason=["DECISION_NEEDED"])
        self.closes_only(self.attention_of({"report": other["id"]}), "MOOT")

    def test_notification_cells(self) -> None:
        for outcome in ("ACKNOWLEDGE", "ANSWER", "MOOT"):
            with self.subTest(outcome=outcome):
                finding = self.raised("FINDING", materiality="MATERIAL")
                a = self.attention_of({"report": finding["id"]})
                self.assertIsNotNone(a)
                self.closes_only(a, outcome)
        finding = self.raised("FINDING", materiality="MATERIAL")
        a = self.attention_of({"report": finding["id"]})
        for outcome in ("ACCEPT", "REJECT", "REDIRECT"):
            with self.subTest(outcome=outcome):
                rec, got = self.answer(a.id, outcome)
                self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_OUTCOME_INVALID",), got)


class SignedCells(Ledger3):
    """T1 through Admission for an escalation attention and a no-eligible-judge condition (S-19's rows)."""

    def escalation(self):
        blocker = self.raised("BLOCKER", reason=["ENVIRONMENT"])
        coordinate = next(o for o in self.w().obligations if o.kind == "COORDINATE" and o.target == {"report": blocker["id"]})
        escalate = record("COORDINATION_DECISION", target={"records": [blocker["id"]]}, outcome="ESCALATE",
                          actor=self.human(), fields={"tasks": []})
        got = self.by(escalate)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertNotIn(coordinate.id, {o.id for o in self.w().obligations}, "ESCALATE answers the report's COORDINATE")
        a = self.attention_of({"escalated": escalate["id"]})
        self.assertIsNotNone(a)
        self.assertEqual(self.w().readiness(a).state, READY, "R92's wait is not derived on /3")
        return a

    def test_escalation_cells(self) -> None:
        a = self.escalation()
        for outcome in ("ACCEPT", "REJECT", "REDIRECT"):
            with self.subTest(outcome=outcome):
                rec, got = self.answer(a.id, outcome)
                self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_OUTCOME_INVALID",), got)
        for outcome in ("ACKNOWLEDGE", "ANSWER", "MOOT"):
            with self.subTest(outcome=outcome):
                a = self.escalation()
                self.closes_only(a, outcome)

    def test_no_eligible_judge_cells(self) -> None:
        conditions = [o for o in self.attentions() if "waiting" in o.target]
        self.assertGreaterEqual(len(conditions), 3)
        a = conditions[0]
        self.assertEqual(a.params, {"onset": 0}, "holding since genesis")
        for outcome in ("ACCEPT", "REJECT", "REDIRECT", "MOOT"):
            with self.subTest(outcome=outcome):
                rec, got = self.answer(a.id, outcome)
                self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_OUTCOME_INVALID",), got)
        for outcome, target in (("ACKNOWLEDGE", conditions[1]), ("ANSWER", conditions[2])):
            with self.subTest(outcome=outcome):
                before = self.states(target.id)
                rec, got = self.answer(target.id, outcome)
                self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
                w = self.w()
                still = self.attention_of(target.target, w)
                self.assertEqual(still.id, target.id, "it stays derived (SD-213)")
                self.assertEqual(w.readiness(still).state, WAITING)
                self.assertEqual(Attentions.of(w).answer(still).counted, rec["id"], "the answer counts")
                self.assertEqual(self.states(target.id), before, "the underlying waits and the rest unchanged")
                rec, got = self.answer(target.id, "ANSWER", text=f"again {outcome}")
                self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_ANSWERED",), got)


class AnsweredThenGone(Ledger3):
    """R186: an answered notification is enumerated historically from its retained source event, so a non-floor
    report's attention answered and then withdrawn by its raiser stays answered: a second answer is
    ``OBLIGATION_ANSWERED`` and its author's correction is admitted (S-19's exception)."""

    def test_answered_then_withdrawn(self) -> None:
        finding = self.raised("FINDING", materiality="MATERIAL")
        a = self.attention_of({"report": finding["id"]})
        first, got = self.answer(a.id, "ACKNOWLEDGE")
        self.assertEqual(got.decision, "ACCEPT", got)
        got = self.by(record("WITHDRAWAL", target={"record": finding["id"]}, actor=self.human()))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        rec, got = self.answer(a.id, "ANSWER", text="second")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_ANSWERED",), got)
        rec, got = self.answer(a.id, "MOOT", supersedes=[first["id"]])
        self.assertEqual((got.decision, got.refused, got.reasons), ("ACCEPT", (), ()), got)


class ForeignSupersession(Ledger3):
    """T3: only the counted answer's author corrects it (SD-210): another human's supersession, or a supersession of
    an answer that does not count, is ``AUTH_SUPERSEDES``; another human's fresh answer is ``OBLIGATION_ANSWERED``."""

    def setUp(self) -> None:
        super().setUp()
        question = self.raised("HUMAN_QUESTION")
        self.a = self.attention_of({"report": question["id"]})
        self.first, got = self.answer(self.a.id, "ANSWER", text="first")
        self.assertEqual(got.decision, "ACCEPT", got)

    def test_another_humans_supersession(self) -> None:
        rec = record("HUMAN_DECISION", target={"obligation": self.a.id}, outcome="MOOT", actor=self.human_b(),
                     supersedes=[self.first["id"]])
        got = self.by_b(rec)
        self.assertEqual(dict(got.refused).get(rec["id"]), ("AUTH_SUPERSEDES", "OBLIGATION_ANSWERED"), got)

    def test_another_humans_fresh_answer(self) -> None:
        rec = record("HUMAN_DECISION", target={"obligation": self.a.id}, outcome="MOOT", actor=self.human_b())
        got = self.by_b(rec)
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_ANSWERED",), got)

    def test_a_supersession_of_an_answer_that_no_longer_counts(self) -> None:
        second, got = self.answer(self.a.id, "MOOT", supersedes=[self.first["id"]])
        self.assertEqual(got.decision, "ACCEPT", got)
        rec, got = self.answer(self.a.id, "ANSWER", text="third", supersedes=[self.first["id"]])
        self.assertEqual(dict(got.refused).get(rec["id"]), ("AUTH_SUPERSEDES", "OBLIGATION_ANSWERED"), got)


class Content(Ledger3):
    """T2: SD-211's member, as step-1 (schema) refusals, and its object."""

    def setUp(self) -> None:
        super().setUp()
        self.question = self.raised("HUMAN_QUESTION")
        self.a = self.attention_of({"report": self.question["id"]})

    def test_answer_without_content_is_a_schema_refusal(self) -> None:
        rec, got = self.answer(self.a.id, "ANSWER", content=False)
        self.assertEqual(dict(got.refused).get(rec["id"]), ("SCHEMA_RECORD",), got)

    def test_other_outcomes_with_content_are_schema_refusals(self) -> None:
        for outcome in ("MOOT", "ACKNOWLEDGE"):
            with self.subTest(outcome=outcome):
                rec, got = self.answer(self.a.id, outcome, content="always")
                self.assertEqual(dict(got.refused).get(rec["id"]), ("SCHEMA_RECORD",), got)

    def test_a_missing_object_is_ref_object(self) -> None:
        rec, objects = self.decision(self.a.id, "ANSWER")
        got = self.by(rec)  # the object not supplied, nor retained
        self.assertEqual(dict(got.refused).get(rec["id"]), ("REF_OBJECT",), got)

    def test_a_secret_in_the_content_is_refused(self) -> None:
        digest, objects = stored({"answer": "token ghp_" + "a1B2" * 9})
        rec = record("HUMAN_DECISION", target={"obligation": self.a.id}, outcome="ANSWER", actor=self.human(),
                     fields={"content_ref": {"digest": digest}})
        got = self.by(rec, objects=objects)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("SECRET_DETECTED", self.codes(got), got)

    def test_a_redirect_member_is_a_schema_refusal(self) -> None:
        rec = record("HUMAN_DECISION", target={"obligation": self.a.id}, outcome="MOOT", actor=self.human(),
                     fields={"redirect": {"obligation": self.a.id}})
        got = self.by(rec)
        self.assertEqual(dict(got.refused).get(rec["id"]), ("SCHEMA_RECORD",), got)

    def test_the_content_object_is_retained_and_shown(self) -> None:
        rec, got = self.answer(self.a.id, "ANSWER", text="the human's answer, shown by reference")
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        digest = rec["fields"]["content_ref"]["digest"]
        self.assertIn(digest, self.entries()[-1].objects, "kept with its entry")
        view = Attentions.of(self.w()).view(self.a)
        self.assertEqual(view["answer"]["content"], {"digest": digest, "retained": True}, "shown by reference only")


class Content1(Ledger):
    """T2 under ``/1``: the member is refused ``SCHEMA_RECORD`` at step 1, exactly, and reaches no later step."""

    def test_content_ref_is_exactly_schema_record(self) -> None:
        question = self.raised("HUMAN_QUESTION")
        a = self.attention_of({"report": question["id"]}, self.w())
        for outcome in ("ANSWER", "ACCEPT", "MOOT"):
            with self.subTest(outcome=outcome):
                rec, got = self.answer(a.id, outcome, content="always")
                self.assertEqual(dict(got.refused).get(rec["id"]), ("SCHEMA_RECORD",), got)
                self.assertEqual(got.reasons, (), "refused at step 1, before every later step")


class Content2(Ledger):
    """T2 under ``/2`` (a signed fixture genesis on ``ssds-rules/2``): exactly ``{SCHEMA_RECORD}`` at step 1."""

    RULES = "ssds-rules/2"
    MODES = {"*": {"mode": "NATIVE", "ruleset": "ssds-rules/2"}}

    def spec(self, **overrides):
        return super().spec(**{"system": "ssds-rules/2", **overrides})

    def setUp(self) -> None:
        with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def test_content_ref_is_exactly_schema_record(self) -> None:
        Content1.test_content_ref_is_exactly_schema_record(self)


# -- T3: counting, correction and the exact code sets ----------------------------------------------------------------

class Counting(Ledger3):
    def setUp(self) -> None:
        super().setUp()
        self.question = self.raised("HUMAN_QUESTION")
        self.a = self.attention_of({"report": self.question["id"]})
        self.first, got = self.answer(self.a.id, "ANSWER", text="first")
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)

    def test_the_first_counts(self) -> None:
        state = Attentions.of(self.w()).count(self.a.id, "REPORT_QUESTION")
        self.assertEqual(state.counted, self.first["id"])

    def test_a_second_answer_to_an_answered_notification_is_exactly_answered(self) -> None:
        rec, got = self.answer(self.a.id, "MOOT", text="second")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_ANSWERED",), got)

    def test_the_authors_correction_is_admitted_and_counts(self) -> None:
        rec, got = self.answer(self.a.id, "MOOT", supersedes=[self.first["id"]])
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        state = Attentions.of(self.w()).count(self.a.id, "REPORT_QUESTION")
        self.assertEqual(state.counted, rec["id"])

    def test_a_correction_chain_leaves_only_the_last(self) -> None:
        second, got = self.answer(self.a.id, "MOOT", supersedes=[self.first["id"]])
        self.assertEqual(got.decision, "ACCEPT", got)
        third, got = self.answer(self.a.id, "ANSWER", text="third", supersedes=[second["id"]])
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(Attentions.of(self.w()).count(self.a.id, "REPORT_QUESTION").counted, third["id"])

    def test_a_supersession_of_a_non_counted_record_is_auth_supersedes(self) -> None:
        other = self.raised("FINDING", materiality="MATERIAL")
        rec, got = self.answer(self.a.id, "MOOT", supersedes=[other["id"]])
        self.assertIn("AUTH_SUPERSEDES", dict(got.refused).get(rec["id"]) or (), got)

    def test_a_supersedes_naming_no_record_is_ref_record(self) -> None:
        rec, got = self.answer(self.a.id, "MOOT", supersedes=["sha256:" + "9" * 64])
        self.assertEqual(dict(got.refused).get(rec["id"]), ("REF_RECORD",), got)

    def test_identical_bytes_are_ref_duplicate(self) -> None:
        got = self.by(self.first)
        self.assertIn("REF_DUPLICATE", dict(got.refused).get(self.first["id"]) or (), got)


class ExactCodes(Ledger3):
    """T3's exact code sets on ``/3``."""

    def test_unknown_target(self) -> None:
        rec, got = self.answer("sha256:" + "7" * 64, "ACKNOWLEDGE")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED",), got)

    def test_a_non_attention_obligation(self) -> None:
        o = next(o for o in self.w().obligations if o.kind != "HUMAN_ATTENTION")
        rec, got = self.answer(o.id, "ACKNOWLEDGE")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED",), got)

    def test_an_unanswered_withdrawn_notification(self) -> None:
        finding = self.raised("FINDING", materiality="MATERIAL")
        a = self.attention_of({"report": finding["id"]})
        withdrawal = record("WITHDRAWAL", target={"record": finding["id"]}, actor=self.human())
        got = self.by(withdrawal)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertIsNone(self.attention_of({"report": finding["id"]}), "a non-floor report withdrawn by its raiser")
        rec, got = self.answer(a.id, "ACKNOWLEDGE")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED",), got)

    def test_a_correction_after_the_notification_left_the_open_list(self) -> None:
        question = self.raised("HUMAN_QUESTION")
        a = self.attention_of({"report": question["id"]})
        first, got = self.answer(a.id, "ANSWER")
        self.assertIsNone(self.attention_of({"report": question["id"]}))
        rec, got = self.answer(a.id, "MOOT", supersedes=[first["id"]])
        self.assertEqual((got.decision, got.refused, got.reasons), ("ACCEPT", (), ()), got)


# -- T4: duplicates and atomicity -------------------------------------------------------------------------------------

class Duplicates(Ledger3):
    def test_two_answers_to_one_attention_in_both_orders(self) -> None:
        question = self.raised("HUMAN_QUESTION")
        a = self.attention_of({"report": question["id"]})
        one, o1 = self.decision(a.id, "ANSWER", text="one")
        two, o2 = self.decision(a.id, "MOOT", text="two")
        for records in ([one, two], [two, one]):
            with self.subTest(order=[r["outcome"] for r in records]):
                got = self.by(*records, objects={**o1, **o2})
                self.assertEqual(got.decision, "REJECT", got)
                self.assertIn("OBLIGATION_RESULT_DUPLICATE", got.reasons, got)
        self.assertIsNotNone(self.attention_of({"report": question["id"]}), "no answer was admitted")

    def test_a_refused_member_refuses_every_human_decision(self) -> None:
        q1, q2 = self.raised("HUMAN_QUESTION"), self.raised("HUMAN_QUESTION")
        a1, a2 = self.attention_of({"report": q1["id"]}), self.attention_of({"report": q2["id"]})
        good, objects = self.decision(a1.id, "ANSWER")
        bad, _ = self.decision(a2.id, "ACKNOWLEDGE")  # a question's X cell
        note = self.report("FINDING")
        got = self.by(good, bad, note, objects=objects)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertNotIn(good["id"], self.derive().s.records)
        self.assertIsNotNone(self.attention_of({"report": q1["id"]}), "the valid member is not admitted alone")
        self.assertEqual(got.refused, ((bad["id"], ("OBLIGATION_OUTCOME_INVALID",)),), "no sibling refusal entry")
        self.assertIn(note["id"], self.derive().s.records, "the never-lost report is salvaged")

    def test_one_of_two_failing_an_earlier_step(self) -> None:
        question = self.raised("HUMAN_QUESTION")
        a = self.attention_of({"report": question["id"]})
        good, objects = self.decision(a.id, "ANSWER", text="kept")
        contentless, _ = self.decision(a.id, "ANSWER", content=False)
        got = self.by(good, contentless, objects=objects)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertEqual(dict(got.refused).get(contentless["id"]), ("SCHEMA_RECORD",), got)
        self.assertNotIn("OBLIGATION_RESULT_DUPLICATE", got.reasons, "rejected by that refusal instead")
        self.assertNotIn(good["id"], self.derive().s.records)

    def test_a_valid_multi_member_request_is_admitted(self) -> None:
        q1, q2 = self.raised("HUMAN_QUESTION"), self.raised("HUMAN_QUESTION")
        a1, a2 = self.attention_of({"report": q1["id"]}), self.attention_of({"report": q2["id"]})
        one, o1 = self.decision(a1.id, "ANSWER")
        two, _ = self.decision(a2.id, "MOOT")
        got = self.by(one, two, objects=o1)
        self.assertEqual((got.decision, got.refused, got.reasons), ("ACCEPT", (), ()), got)
        self.assertIsNone(self.attention_of({"report": q1["id"]}))
        self.assertIsNone(self.attention_of({"report": q2["id"]}))


# -- T5, T12: identity and the /1 twin -------------------------------------------------------------------------------

class Identity(Ledger3):
    def test_a_materiality_upgrade_keeps_the_id_and_the_answer(self) -> None:
        finding = self.raised("FINDING", materiality="MATERIAL")
        a = self.attention_of({"report": finding["id"]})
        self.assertEqual(Attentions.of(self.w()).materiality(a), "MATERIAL")
        # the same report, upgraded by the policy's floors, keeps its identity: params carry no materiality
        self.assertEqual(a.params, {})
        rec, got = self.answer(a.id, "ACKNOWLEDGE")
        self.assertEqual(got.decision, "ACCEPT", got)
        self.assertIsNone(self.attention_of({"report": finding["id"]}))


class Unchanged1(Ledger):
    """T12: on ``/1`` R30's and R82's codes stand for every target."""

    def test_an_answer_to_a_report_attention_is_refused_as_today(self) -> None:
        question = self.raised("HUMAN_QUESTION")
        a = self.attention_of({"report": question["id"]})
        self.assertEqual(a.params, {"materiality": "CRITICAL"}, "the baseline identity")
        rec, got = self.answer(a.id, "ACCEPT")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED",), got)
        rec, got = self.answer(a.id, "MOOT")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED", "SCHEMA_UNSUPPORTED"), got)


# -- T9: a plan-bound blocking question (R189) -------------------------------------------------------------------------

class PlanBoundQuestion(Ledger3):
    """A mid-task blocking ``HUMAN_QUESTION`` of an item's task bears on its plan, so it is routed a ``COORDINATE``
    beside its attention (§15.3): the task waits for both (S-20, SD-212). Through the real signed Admission."""

    def test_waits_for_its_attention_and_its_coordinate(self) -> None:
        from ssds.derivation import resumption_blockers

        self.accept_plan()
        issued = self.issue_for(self.item_obligation())
        task = issued.envelope["task_id"]
        question = self.bind(record("HUMAN_QUESTION", target={"units": ["records"]}, reason=["DECISION_NEEDED"],
                                    fields={"materiality": "ROUTINE", "blocking": True}), issued)
        got = self.admit(self.signed(issued, [question]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        blockers = resumption_blockers(w, task)
        kinds = sorted(o.kind for o in w.obligations if o.id in blockers)
        self.assertEqual(kinds, ["COORDINATE", "HUMAN_ATTENTION"])
        attention = next(o for o in w.obligations if o.id in blockers and o.kind == "HUMAN_ATTENTION")
        rec, got = self.answer(attention.id, "ANSWER")
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertEqual([o.kind for o in w.obligations if o.id in resumption_blockers(w, task)], ["COORDINATE"],
                         "the human's answer alone never resumes it")


# -- T11, T2: a control family on /3 through signed Admission (PEM's latest-counts) ------------------------------------

from . import test_gate_lift_l3d as l3d  # noqa: E402


class PEMDecision3(l3d.HumanDecision):
    """L3d's R30 cases rerun on ``/3`` (its ``test_each_refusal`` and ``test_the_latest_answer_counts``): the
    ``pem.unavailable`` attention keeps R30's outcomes, its refusal of supersession and the latest answer counting,
    an answered one included (its membership from the owner, R186). And R185 on a control family: ``content_ref`` on
    any outcome but ``ANSWER`` is ``SCHEMA_RECORD``."""

    G3 = {"mode": "NATIVE", "ruleset": L8KN_RULESET}
    MODES = {"pem": {"mode": "UNGOVERNED"}, "*": G3}

    def spec(self, **overrides):
        return super().spec(**{"system": L8KN_RULESET, **overrides})

    def setUp(self) -> None:
        from .test_admission_requests import RequestFixture

        def bind(case, rec, issued, keep_id=False, keep_actor=False):
            return RequestFixture.bind(case, with_id({**rec, "governs": issued.envelope["governs"]}), issued, keep_id,
                                       keep_actor)

        with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)), \
                mock.patch("tests.ssds.test_gate_lift_l3c.PlanLedger.bind", bind):
            super().setUp()
        self.assertEqual(self.derive().s.h.ruleset(0)["system"], L8KN_RULESET)

    def issue_for(self, o, contract=None, route="HARNESS"):
        head = len(self.entries()) - 1
        self.branches += 1
        return self.issuer.issue(task_id=f"t-{self.branches}-{o.kind}", obligation_id=o.id, role=o.holder,
                                 contract_revision=contract or self.w().contract_revision(o), governs=self.G3,
                                 route=route, issued_at_position=head)

    def mixed(self, failing: dict, objects: dict, *, sign=True):
        """A request carrying the control family's answer, a nine-kind answer and a never-lost report, one failing."""

        self.notes = getattr(self, "notes", 100) + 1
        accept = with_id({**record("HUMAN_DECISION", target={"obligation": self.a.id}, outcome="ACCEPT",
                                   actor=self.human()), "provenance": {"attempt": self.notes}})
        note = with_id({**record("FINDING", target={"units": ["records"]}, actor=self.human(),
                                 fields={"materiality": "ROUTINE"}), "provenance": {"attempt": self.notes}})
        req = self.request([accept, failing, note], base_position=len(self.entries()) - 1, objects=objects)
        signature = sshsig(self.private, request_message(req)) if sign else "sshsig-not-a-signature"
        req["binding"] = {"human": {"actor": self.human(), "signature": signature}}
        return accept, note, self.admit(req)

    def question(self):
        self.notes = getattr(self, "notes", 100) + 1
        q = with_id({**record("HUMAN_QUESTION", target={"units": ["records"]}, actor=self.human(),
                              fields={"materiality": "ROUTINE"}), "provenance": {"attempt": self.notes}})
        got = self.by_human(q)
        self.assertEqual(got.refused, (), got)
        return next(o for o in self.w().obligations if o.target == {"report": q["id"]})

    def test_a_mixed_request_failing_at_each_step_admits_no_human_decision(self) -> None:
        """T4: schema, authentication, reference and legality in turn; the request's never-lost report is salvaged
        wherever the request is authenticated."""

        q = self.question()
        digest, objects = stored({"answer": "mixed"})
        cases = {
            "schema": (record("HUMAN_DECISION", target={"obligation": q.id}, outcome="ANSWER", actor=self.human()),
                       {}, True),
            "reference": (record("HUMAN_DECISION", target={"obligation": q.id}, outcome="ANSWER", actor=self.human(),
                                 fields={"content_ref": {"digest": digest}}), {}, True),
            "legality": (record("HUMAN_DECISION", target={"obligation": q.id}, outcome="ACKNOWLEDGE",
                                actor=self.human()), {}, True),
            "authentication": (record("HUMAN_DECISION", target={"obligation": q.id}, outcome="ANSWER",
                                      actor=self.human(), fields={"content_ref": {"digest": digest}}), objects, False),
        }
        for name, (failing, objs, sign) in cases.items():
            with self.subTest(name):
                accept, note, got = self.mixed(failing, objs, sign=sign)
                records = self.derive().s.records
                self.assertEqual(got.decision, "REJECT", got)
                self.assertNotIn(accept["id"], records, "the control family's answer is not admitted alone")
                self.assertNotIn(failing["id"], records)
                if sign:
                    self.assertIn(note["id"], records, "the never-lost report is salvaged")
        self.assertIsNotNone(next((o for o in self.w().obligations if o.id == q.id), None))

    def test_an_ended_pem_attention_keeps_r30s_codes(self) -> None:
        """T3/T11: once the reader reads (the PEM publication), the unanswered ``pem.unavailable`` attention ends; a
        human decision naming it keeps R30's exact codes on ``/3`` (its membership from the owner, never the derived
        set: R186)."""

        self.publish()
        self.assertNotIn(self.a.id, {o.id for o in self.w().obligations}, "ended, unanswered")
        rec, got = self.decide(self.a.id, "ACKNOWLEDGE")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED", "SCHEMA_UNSUPPORTED"), got)

    def test_a_control_familys_inspector_reading_is_kept(self) -> None:
        """R182: on ``/3`` a ``pem.unavailable`` attention keeps its baseline readers (its params carry no materiality:
        the evidence core shows none and the ordering key the inspector's CRITICAL default)."""

        from .test_briefs import renderer

        w = self.w()
        r = renderer(w)
        self.assertIsNone(r._attention_core(self.a)["materiality"])
        self.assertNotIn("answer_state", r._attention_core(self.a))
        self.assertEqual(r.consequence(self.a), "CRITICAL")
        self.assertEqual(r._attention_line(self.a), f"- {self.a.id}: {self.a.target_json} (None)")

    def test_content_ref_on_a_control_family_is_a_schema_refusal(self) -> None:
        digest, objects = stored({"answer": "accepted"})
        rec = record("HUMAN_DECISION", target={"obligation": self.a.id}, outcome="ACCEPT", actor=self.human(),
                     fields={"content_ref": {"digest": digest}})
        req = self.request([rec], base_position=len(self.entries()) - 1, objects=objects)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admit(req)
        self.assertEqual(dict(got.refused).get(rec["id"]), ("SCHEMA_RECORD",), got)


# -- R186's third caller: the final one-request round ------------------------------------------------------------------

from .test_gate_lift_l8n_human_carrier import HumanCarrierFixture  # noqa: E402


class FinalRound(HumanCarrierFixture):
    """A signed human carrier request (L8n's, ``/3``) also answering a question's attention: its human decision is
    authorized in the final one-request round with the held head's classification (R186), so it is admitted with
    the integration; R30's branch would refuse its ``ANSWER``."""

    def test_an_answer_rides_the_integration(self) -> None:
        held, _ = self.escalated()
        question = with_id({**record("HUMAN_QUESTION", target={"units": ["records"]}, actor=self.human(),
                                     fields={"materiality": "ROUTINE"}), "provenance": {"attempt": 77}})
        req = self.request([question], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        a = next(o for o in self.wf().obligations if o.target == {"report": question["id"]})
        request, result, amend = self.human_carrier(held)
        digest, objects = stored({"answer": "answered with the integration"})
        answer = record("HUMAN_DECISION", target={"obligation": a.id}, outcome="ANSWER", actor=self.human(),
                        fields={"content_ref": {"digest": digest}})
        request["records"].append(answer)
        request["objects"].update(objects)
        request["binding"] = {"human": {"actor": self.human(),
                                        "signature": sshsig(self.private, request_message(request))}}
        got = self.put(request)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertTrue({result["id"], amend["id"], answer["id"]} <= set(got.admitted))
        self.assertIsNotNone(self.section()["integrates"])
        self.assertIsNone(next((o for o in self.wf().obligations if o.id == a.id), None))


class SeriousChallengeBlocks(Ledger3):
    """SD-219 (SC1, Codex's counterexample): a Serious Challenge always blocks (Manual §15.1), so a ``serious: true,
    blocking: false`` challenge bound to a suspended task, admitted through signed Admission, keeps the journal from
    resuming while its ``ADJUDICATE`` or attention is open."""

    def test_the_journal_refuses_until_its_decisions_are_in_force(self) -> None:
        from ssds.derivation import resumption_blockers
        from ssds.dispatcher.journal import Journal
        from ssds.ledger.read import record_violations

        self.accept_plan()
        o = self.item_obligation()
        issued = self.issue_for(o)
        anchor = self.raised("FINDING", materiality="ROUTINE")
        challenge = self.bind(record("CHALLENGE", target={"record": anchor["id"]},
                                     fields={"blocking": False, "serious": True, "inquiry": "CONFIRMATORY"},
                                     reason=["AUTHORITY_DEFECT"]), issued)
        self.assertEqual(record_violations(challenge), [], "the schema admits the flag combination (pre-existing)")
        got = self.admit(self.signed(issued, [challenge]))
        self.assertEqual((got.decision, got.refused, got.reasons), ("ACCEPT", (), ()), got)
        w = self.w()
        task = issued.envelope["task_id"]
        owed = {x.kind: x for x in w.obligations if x.target in ({"record": challenge["id"]}, {"report": challenge["id"]})}
        self.assertEqual(set(owed), {"ADJUDICATE", "HUMAN_ATTENTION"})
        self.assertEqual(set(resumption_blockers(w, task)), {owed["ADJUDICATE"].id, owed["HUMAN_ATTENTION"].id})
        journal = Journal(self.home, "demo")
        journal.intent(task, o.id, w.s.n, w.s.h.chain.entries[w.s.n].digest)
        journal.issued(task, issued.binding())
        journal.handed(task)
        journal.suspend(task, "Serious Challenge")
        with self.assertRaises(ValueError):
            journal.resume(task, w)
        rec, got = self.answer(owed["HUMAN_ATTENTION"].id, "ACKNOWLEDGE")
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        with self.assertRaises(ValueError):
            journal.resume(task, self.w())  # its ADJUDICATE is still open
        self.assertEqual(journal.suspended(), {task})


class SignedKinds(HumanCarrierFixture):
    """T1 through real signed Admission for kinds that need absorbed foreign work (L8n's ``/3`` fixture, the standing
    plan accepted): F-e (a pushed manifest that no longer parses), the plan-amendment floor (a pushed objective change)
    and a spent ``INTAKE`` budget (signed investigator results). Every ``X`` cell is ``OBLIGATION_OUTCOME_INVALID``;
    each admitted cell is admitted as a first answer on its own fresh target, with S-19's effect; a second answer is
    ``OBLIGATION_ANSWERED``."""

    notes = 0

    def human_answer(self, attention: str, outcome: str):
        type(self).notes += 1
        fields, objects = {}, {}
        if outcome == "ANSWER":
            digest, objects = stored({"answer": f"signed answer {self.notes}"})
            fields["content_ref"] = {"digest": digest}
        rec = with_id({**record("HUMAN_DECISION", target={"obligation": attention}, outcome=outcome,
                                actor=self.human(), fields=fields), "provenance": {"attempt": self.notes}})
        req = self.request([rec], base_position=len(self.entries()) - 1, objects=objects)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return rec, self.put(req, set_ref=False)

    def absorbed(self, files: dict) -> None:
        self.foreign(files)
        got = self.put(self.human_note(), set_ref=False)
        self.assertEqual(got.decision, "ACCEPT", got)

    def x_cells(self, attention, outcomes) -> None:
        for outcome in outcomes:
            with self.subTest(outcome=outcome):
                rec, got = self.human_answer(attention.id, outcome)
                self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_OUTCOME_INVALID",), got)

    def condition(self, first, second, kind: str) -> None:
        """S-19's condition row through signed Admission: the four ``X`` cells refused on ``first``; ``ACKNOWLEDGE`` on
        ``first`` and ``ANSWER`` (with its content object) on the fresh ``second``, each a first answer, admitted with
        its effect (``admitted_condition``); then a second answer to ``first`` is ``OBLIGATION_ANSWERED``."""

        self.assertNotEqual(first.id, second.id)
        for a in (first, second):
            self.assertEqual(Attentions.of(self.wf()).kind(a), kind)
        self.x_cells(first, ("ACCEPT", "REJECT", "REDIRECT", "MOOT"))
        self.admitted_condition(first, "ACKNOWLEDGE")
        self.admitted_condition(second, "ANSWER")
        rec, got = self.human_answer(first.id, "ANSWER")
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_ANSWERED",), got)

    def admitted_condition(self, attention, outcome: str) -> None:
        """A first answer to an unanswered condition: admitted, counted, the condition still derived and ``WAITING`` on
        its remedy, every other obligation's identity and readiness unchanged (SD-213; R188)."""

        w = self.wf()
        self.assertIsNone(Attentions.of(w).answer(attention).counted, "a fresh, unanswered target")
        others = {o.id: w.readiness(o) for o in w.obligations if o.id != attention.id}
        rec, got = self.human_answer(attention.id, outcome)
        self.assertEqual((got.decision, got.refused, got.reasons), ("ACCEPT", (), ()), got)
        w = self.wf()
        still = next((o for o in w.obligations if o.id == attention.id), None)
        self.assertIsNotNone(still, "it stays visible")
        self.assertEqual(Attentions.of(w).answer(still).counted, rec["id"], "the answer counts")
        self.assertEqual(w.readiness(still).state, WAITING, "waiting on its remedy (SD-213)")
        if outcome == "ANSWER":
            self.assertIn(rec["fields"]["content_ref"]["digest"], self.entries()[-1].objects, "its content retained")
        self.assertEqual({o.id: w.readiness(o) for o in w.obligations if o.id != attention.id}, others,
                         "every other obligation and readiness unchanged")

    def test_fe(self) -> None:
        self.absorbed({".ssds/manifest.toml": "schema = [\n"})
        fe = sorted((o for o in self.wf().obligations if o.kind == "HUMAN_ATTENTION" and o.params.get("reason") == "F-e"),
                    key=lambda o: o.id)
        self.assertGreaterEqual(len(fe), 2, "one F-e attention per delta the broken manifest leaves")
        self.condition(fe[0], fe[1], "F_E")

    def test_a_spent_budget(self) -> None:
        from .test_gate_lift_l7f import CLAIMS

        w = self.wf()
        steps = sorted((o for o in w.obligations if o.kind == "INTAKE" and "change" in o.target and not o.params),
                       key=lambda o: o.id)[:2]
        self.assertEqual(len(steps), 2, "two investigator steps, for two fresh conditions")
        for step in steps:
            for n in range(w.s.policy.flow("budget")):
                issued = self.issue_for(step)
                result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]},
                                          outcome="INCONCLUSIVE", fields={"slots": dict(CLAIMS)}), issued)
                got = self.put(self.signed(issued, [result]), set_ref=False)
                self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        spent = [next(o for o in self.wf().obligations if o.kind == "HUMAN_ATTENTION" and o.target == {"intake": s.id})
                 for s in steps]
        self.assertEqual({a.params["reason"] for a in spent}, {"budget"})
        self.condition(spent[0], spent[1], "SPENT_BUDGET")

    def test_the_plan_amendment_floor(self) -> None:
        floors = []
        for n, goal in enumerate(("A different goal.", "Another goal.", "A third goal.")):
            text = self.text("plans/work.md")
            previous = "Adaptive solver." if n == 0 else ("A different goal.", "Another goal.")[n - 1]
            self.absorbed({"plans/work.md": text.replace(previous, goal)})
            new = [o for o in self.wf().obligations if o.kind == "HUMAN_ATTENTION"
                   and str(o.target.get("floor", "")).startswith("objective:") and o.id not in {f.id for f in floors}]
            self.assertEqual(len(new), 1)
            floors.append(new[0])
        self.assertEqual(Attentions.of(self.wf()).kind(floors[0]), "PLAN_AMENDMENT")
        self.x_cells(floors[0], ("ACCEPT", "REJECT", "REDIRECT"))
        for floor, outcome in zip(floors, ("ACKNOWLEDGE", "ANSWER", "MOOT")):
            with self.subTest(outcome=outcome):
                w = self.wf()
                before = {o.id: w.readiness(o) for o in w.obligations if o.id != floor.id}
                rec, got = self.human_answer(floor.id, outcome)
                self.assertEqual((got.decision, got.refused, got.reasons), ("ACCEPT", (), ()), got)
                w = self.wf()
                self.assertNotIn(floor.id, {o.id for o in w.obligations})
                self.assertEqual({o.id: w.readiness(o) for o in w.obligations if o.id != floor.id}, before,
                                 "it closes only its attention: PLAN_ACCEPT and issuability remain")


class SignedDelegateFloor(Ledger3):
    """T1 for the delegate floor through real signed Admission: an accepted scientific item (``scientific =
    APPLIES``) whose signed result carries three material findings raises three delegate floors (§15.4). Each ``X``
    cell is refused; ``ACKNOWLEDGE``, ``ANSWER`` and ``MOOT`` each close only their floor (the finding remains)."""

    from .test_lint import item_block as _block

    BLOCK = _block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', o1_verifier='"REVIEW"',
                   secondary="[]", dependencies="{}", scientific="APPLIES",
                   slots='["claims", "unverified_assumptions", "deviations", "findings", "null_envelope", '
                         '"variant_search", "tension_search", "choices", "retention", "delegate_returns"]')

    def test_delegate_floor_cells(self) -> None:
        from .test_gate_lift_l3c import ITEM_SLOTS

        self.accept_plan()
        issued = self.issue_for(self.item_obligation())
        ref = {"store": "HOME", "digest": "sha256:" + "a" * 64, "media_type": "text/markdown"}
        slots = dict(ITEM_SLOTS, **{k: {"none": "NOT_APPLICABLE"} for k in (
            "null_envelope", "variant_search", "tension_search", "choices", "retention", "delegate_returns")},
            findings=[{"finding": ref, "materiality": "MATERIAL"}] * 3)
        rec, _ = self.submission(issued, slots=slots)
        got = self.admit(self.signed(issued, [rec]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        floors = sorted((o for o in self.attentions() if str(o.target.get("floor", "")).startswith("delegate:")),
                        key=lambda o: o.target["floor"])
        self.assertEqual(len(floors), 3)
        self.assertEqual(Attentions.of(self.w()).kind(floors[0]), "DELEGATE_FLOOR")
        for outcome in ("ACCEPT", "REJECT", "REDIRECT"):
            with self.subTest(outcome=outcome):
                x, got = self.answer(floors[0].id, outcome)
                self.assertEqual(dict(got.refused).get(x["id"]), ("OBLIGATION_OUTCOME_INVALID",), got)
        for floor, outcome in zip(floors, ("ACKNOWLEDGE", "ANSWER", "MOOT")):
            with self.subTest(outcome=outcome):
                self.closes_only(floor, outcome)


from . import test_gate_lift_l8l_admission as l8l  # noqa: E402


class SignedOfferCells(l8l.SignedOffer):
    """T1 for the unowned offer through real signed Admission (L8l's ``/3`` signed offer fixture): a human's offer, an
    attested ``ABSORB`` and an adverse ``REJECT`` stand together; the offer attention's ``X`` cells are refused and its
    ``ACKNOWLEDGE`` keeps it visible, waiting, with the dispositions unchanged (never a disposition)."""

    def disagreed_offer(self, text: str):
        """A human's offer with an attested ``ABSORB`` and an adverse ``REJECT`` standing together: its attention."""

        from ._scenario import attested, on_record

        offer, got = self.offered({"unrelated.md": text})
        self.assertIn(offer["id"], got.admitted, got)
        basis = [on_record(offer["id"], mode="identity")]
        clearance = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                           basis=basis)
        self.assertIn(clearance["id"], self.put(self.human_request(attested(clearance))).admitted)
        adverse = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="REJECT", actor=self.human(),
                         basis=basis)
        self.assertIn(adverse["id"], self.put(self.human_request([adverse])).admitted)
        w = self.wf()
        a = next(o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and o.target.get("offer") == offer["id"])
        self.assertEqual(Attentions.of(w).kind(a), "UNOWNED_OFFER")
        return offer, a

    def test_offer_cells(self) -> None:
        offer, a = self.disagreed_offer("offered content\n")
        second_offer, fresh = self.disagreed_offer("other offered content\n")
        w = self.wf()
        dispositions = {o: w.intake_dispositions({"offer": o}) for o in (offer["id"], second_offer["id"])}

        def answer(outcome: str, note: int, attention=None):
            attention = attention or a
            fields, objects = {}, {}
            if outcome == "ANSWER":
                digest, objects = stored({"answer": f"offer answer {note}"})
                fields["content_ref"] = {"digest": digest}
            rec = with_id({**record("HUMAN_DECISION", target={"obligation": attention.id}, outcome=outcome,
                                    actor=self.human(), fields=fields), "provenance": {"attempt": note}})
            req = self.human_request([rec])
            req["objects"] = objects
            req["binding"] = {"human": {"actor": self.human(),
                                        "signature": sshsig(self.private, request_message(req))}}
            return rec, self.put(req)

        for note, outcome in enumerate(("ACCEPT", "REJECT", "REDIRECT", "MOOT"), 1):
            with self.subTest(outcome=outcome):
                rec, got = answer(outcome, note)
                self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_OUTCOME_INVALID",), got)
        for target, outcome, note in ((a, "ACKNOWLEDGE", 10), (fresh, "ANSWER", 11)):  # each a first answer
            with self.subTest(outcome=outcome):
                w = self.wf()
                self.assertIsNone(Attentions.of(w).answer(target).counted, "a fresh, unanswered target")
                others = {o.id: w.readiness(o) for o in w.obligations if o.id != target.id}
                rec, got = answer(outcome, note, target)
                self.assertEqual((got.decision, got.refused, got.reasons), ("ACCEPT", (), ()), got)
                w = self.wf()
                still = next(o for o in w.obligations if o.id == target.id)
                self.assertEqual(Attentions.of(w).answer(still).counted, rec["id"])
                self.assertEqual(w.readiness(still).state, WAITING)
                self.assertEqual({o.id: w.readiness(o) for o in w.obligations if o.id != target.id}, others)
                self.assertEqual({o: w.intake_dispositions({"offer": o}) for o in dispositions}, dispositions,
                                 "never a disposition")
        rec, got = answer("ANSWER", 12)
        self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_ANSWERED",), got)


for _name in [n for n in dir(l8l.SignedOffer) if n.startswith("test")]:
    setattr(SignedOfferCells, _name, None)  # run only this class's own case, not L8l's again


# -- T7: L8h's NEWER_EXTERNAL answer, end to end (R177/R178; S-20) -----------------------------------------------------

from . import test_gate_lift_l8h as l8h  # noqa: E402


class NewerExternal3(l8h._ExternalFixture):
    """The advisory's ``ESCALATE`` answers it once; its attention is ``READY`` on ``/3`` and an authenticated human's
    signed ``ANSWER`` is admitted and closes only the attention: the same newer triple stays answered
    (``advisory_reopens``). L8h's ``/1`` test keeps the refusal."""

    def spec(self, **overrides):
        return super().spec(**{"system": L8KN_RULESET, **overrides})

    def setUp(self) -> None:
        with mock.patch("tests.ssds.test_admission_requests.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()
        self.assertEqual(self.state().s.h.ruleset(0)["system"], L8KN_RULESET)

    def test_the_escalation_attention_is_answered_end_to_end(self) -> None:
        from ssds.derivation import Workflow

        self.assertEqual(self.dispatch(self.newer()), (True, ()))
        (o,) = l8h.updates(Workflow(self.state()))
        dec = record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="ESCALATE", fields={"tasks": []},
                     actor=self.human())
        self.assertIn(dec["id"], self.as_human(dec).admitted)
        w = Workflow(self.state())
        (a,) = [x for x in w.obligations if x.kind == "HUMAN_ATTENTION" and x.target == {"escalated": dec["id"]}]
        self.assertEqual(w.readiness(a).state, READY)
        digest, objects = stored({"answer": "the newer revision is not needed here"})
        answer = record("HUMAN_DECISION", target={"obligation": a.id}, outcome="ANSWER", actor=self.human(),
                        fields={"content_ref": {"digest": digest}})
        req = self.request([answer], base_position=len(self.entries()) - 1, objects=objects)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admit(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = Workflow(self.state())
        self.assertEqual([x for x in w.obligations if x.target == {"escalated": dec["id"]}], [])
        self.assertEqual(l8h.updates(w), [], "the same newer triple stays answered")


if __name__ == "__main__":
    import unittest

    unittest.main()
