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

    def signed(self, records, objects=None):
        """A human's signed records-only request at the head."""

        req = self.request(list(records), base_position=len(self.entries()) - 1, objects=dict(objects or {}))
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def by(self, *records, objects=None):
        return self.admit(self.signed(records, objects))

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
        before = {o.id for o in self.w().obligations} - {a.id}
        rec, got = self.answer(a.id, "ANSWER")
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        after = {o.id for o in self.w().obligations}
        self.assertNotIn(a.id, after, "a counted answer closes the notification")
        self.assertEqual(after, before, "and changes nothing else (R187)")

    def test_notification_cells(self) -> None:
        for outcome in ("ACKNOWLEDGE", "ANSWER", "MOOT"):
            with self.subTest(outcome=outcome):
                finding = self.raised("FINDING", materiality="MATERIAL")
                a = self.attention_of({"report": finding["id"]})
                self.assertIsNotNone(a)
                rec, got = self.answer(a.id, outcome)
                self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
                self.assertIsNone(self.attention_of({"report": finding["id"]}))
        finding = self.raised("FINDING", materiality="MATERIAL")
        a = self.attention_of({"report": finding["id"]})
        for outcome in ("ACCEPT", "REJECT", "REDIRECT"):
            with self.subTest(outcome=outcome):
                rec, got = self.answer(a.id, outcome)
                self.assertEqual(dict(got.refused).get(rec["id"]), ("OBLIGATION_OUTCOME_INVALID",), got)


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


if __name__ == "__main__":
    import unittest

    unittest.main()
