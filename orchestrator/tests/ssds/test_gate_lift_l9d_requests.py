"""Gate-lift plan §4.11, L9d slice 2 (Requests): L9d-R5, R12 (a) and (b), and R14, at the real Admission on scratch
ledgers (detailing draft revision 2, ``workplans/active/SSDS-8.0-G2-L9D-DETAILING-DRAFT.md``; tests T4, T5, T7).

- T4 (L9d-R5, A9-G20): S5 §8's whole request ``tr, pass, rep, fail, adv (, bad)`` in one reviewer-bound request on
  ``test_phase_f_step9d_iii.EvidenceClaims`` with the Dispatcher's issue key: the three model sets of
  ``qualification/ssds80/models/cases_s5_8_13.py:14-25``.
- T5 (L9d-R12, Q1): R196's ``NEWER_EXTERNAL`` held decision and L8n's direct-human ``AMEND`` carrier on ``/3``, with
  a standing plan (the decision the principal's) and without one (the decision the human's): the carrier pair is
  refused at its obligation guard (``derivation/human_carrier.py:76-79``) both ways, so R196's positive case has no
  instance under SD-189's scope. Built per Q1's recommended answer (a); the alternative (b), widening the carrier,
  would invert only the with-plan test.
- T7 (L9d-R14): S-4's owed tokens on ``test_gate_lift_l8l_admission.SignedOffer`` (``/3``, ``fixture_offers``):
  ``REF_TARGET`` three ways, ``REF_OUTCOME`` for each forbidden outcome, ``BASIS_MINIMUM`` two ways, and an admitted
  control per outcome that applies.

Every step passes through ``Admission.admit`` on a scratch or fixture ledger (L9d-R1); derivation is read from the
ledger Admission wrote. Expected values come from the owner each test cites, never from the code under test. No
real ledger is touched (F1).
"""

from __future__ import annotations

import unittest
from functools import partial
from unittest import mock

from ssds.admission.genesis import admit_genesis
from ssds.admission.request import request_message
from ssds.derivation import Workflow
from ssds.derivation.human_carrier import carrier_pair, carrier_task
from ssds.ledger.read import L8KN_RULESET, transformation_id, with_id

from . import test_admission_requests as requests
from . import test_gate_lift_l8h as l8h
from . import test_gate_lift_l8l_admission as l8l
from . import test_gate_lift_l8m_admission as l8m  # a module, so its NewerExternal3 is not collected here
from ._fixtures import commit, git, record, sshsig
from ._scenario import attested, on_record
from .test_admission_requests import RequestFixture, finding
from .test_gate_lift_l3b import CLEAN_SLOTS
from .test_gate_lift_l7f import CLAIMS
from .test_gate_lift_l7f_contract import UNCERTAIN
from .test_phase_f_step9d_iii import BAD, GOOD, OBL, EvidenceClaims

#: a digest no admitted record carries (S-4: "no offer record, no intake object")
GHOST = "sha256:" + "e" * 64


# -- T4: S5 §8's whole request (L9d-R5; A9-G20) -------------------------------------------------------------------


class WholeRequest(EvidenceClaims):
    """``cases_s5_8_13.py:14-25`` over ``REQ = tr, pass, rep, fail, adv (, bad)``, every record bound to one reviewer
    task issued for ``ACCEPT(code)`` (L9d-R5's harness; probe ``g5/probe_group5.py``):

    - ``clean_request_admits_all``: ``{tr, pass, rep, fail, adv}``;
    - ``unclean_result_refuses_passing_judgments``: ``{tr, rep, fail, adv}``, ``pass`` refused ``CONFORMANCE_RESULT``
      (R9: "a passing judgment submitted with a non-clean result is refused", catalogue §8.3 step 7);
    - ``rejected_request_salvages_never_lost``: ``{rep, fail, adv}``, ``bad`` refused ``SECRET_DETECTED`` (Manual §8.3
      step 1, bounded secret checks, §24.1; step 6: never-lost records "are admitted whatever the request's fate").

    l3b's ``GroupFive`` left ``fail`` out and step 12's ``RejectedRequestSalvage`` left ``tr`` out; both stay."""

    # ``EvidenceClaims.fail(realization)`` shadows ``TestCase.fail``, which every ``assert*`` reports through; this
    # class uses no fixture ``fail``, so a mismatch is reported as a failure, not a ``TypeError``
    fail = unittest.TestCase.fail

    def setUp(self) -> None:
        super().setUp()
        self.issuer = RequestFixture.register_issue_key(self)
        t0 = self.tree("T0")
        self.good, self.bad = self.realize(t0, GOOD), self.realize(t0, BAD)

    def reviewer_task(self):
        w = Workflow(self.derive())
        (o,) = [o for o in w.obligations if o.kind == "ACCEPT" and o.target.get("subject") == "code"]
        self.assertEqual(o.holder, "REVIEWER")
        head = len(self.entries()) - 1
        return self.issuer.issue(task_id=f"task-{head}-{o.kind}", obligation_id=o.id, role="REVIEWER",
                                 contract_revision=w.contract_revision(o), governs={"mode": "LEGACY", "protocol": "7.2.1"},
                                 route="HARNESS", issued_at_position=head)

    def assessment(self, realization: dict, outcome: str) -> dict:
        fields = {"mode": "ORDINARY", "reading": realization["target"]["spec"]}
        if outcome == "FAIL":
            fields["failing_outputs"] = ["x"]
        return record("EVIDENCE_ASSESSMENT", target={"realization": realization["id"], "obligation": OBL},
                      outcome=outcome, fields=fields,
                      basis=[{"mode": "record", "target": {"record": realization["id"]}, "class": "EXACT"}])

    def run_request(self, clean: bool, bad: bool):
        issued = self.reviewer_task()
        subject, scope, rev = self.derive().s.subject_triple("code")
        slots = CLEAN_SLOTS if clean else {"claims": [], "findings": {"none": "NONE_FOUND"}}  # claims emptied
        raw = {"tr": record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                            fields={"slots": dict(slots)}),
               "pass": self.assessment(self.good, "PASS"),
               "rep": finding(units=("code",), note="l9d rep"),
               "fail": self.assessment(self.bad, "FAIL"),
               "adv": record("REVIEW", target={"subject": subject, "scope_id": scope, "rev": rev}, outcome="NO_PASS",
                             basis=[{"mode": "content", "target": {"unit": "code", "rev": rev}, "class": "EXACT"}])}
        if bad:
            raw["bad"] = finding(units=("code",), note="l9d bad", carrying="ghp_" + "a1B2" * 9)
        recs = {name: RequestFixture.bind(self, rec, issued) for name, rec in raw.items()}
        req = self.request(list(recs.values()))
        req["binding"] = issued.binding(req)
        decision = self.admission.admit(req, self.head())
        admitted = {name for name, rec in recs.items() if rec["id"] in decision.admitted}
        refused = {name: dict(decision.refused)[rec["id"]] for name, rec in recs.items()
                   if rec["id"] in dict(decision.refused)}
        return decision, admitted, refused

    def test_clean_request_admits_all(self) -> None:
        decision, admitted, refused = self.run_request(clean=True, bad=False)
        self.assertEqual(decision.decision, "ACCEPT", decision)
        self.assertEqual(admitted, {"tr", "pass", "rep", "fail", "adv"})
        self.assertEqual(refused, {})

    def test_unclean_result_refuses_passing_judgments(self) -> None:
        decision, admitted, refused = self.run_request(clean=False, bad=False)
        self.assertEqual(admitted, {"tr", "rep", "fail", "adv"}, decision)
        self.assertEqual(refused, {"pass": ("CONFORMANCE_RESULT",)})

    def test_rejected_request_salvages_never_lost(self) -> None:
        decision, admitted, refused = self.run_request(clean=True, bad=True)
        self.assertEqual(decision.decision, "REJECT", decision)
        self.assertEqual(admitted, {"rep", "fail", "adv"})
        self.assertEqual(refused, {"bad": ("SECRET_DETECTED",)})


# -- T5: R196's NEWER_EXTERNAL family and L8n's human carrier on /3 (L9d-R12; Q1) ------------------------------------


class _Watched:
    """A read-only view of a ``Workflow`` that records which attributes ``carrier_pair`` reads. ``carrier_pair``
    reads ``s`` first and ``obligations`` only at its obligation guard (``human_carrier.py:76``), then ``readiness``
    and ``plan_acceptances`` only past it: the names read show where it returned. A tripwire on the production
    function's own reads, not a substitute oracle."""

    def __init__(self, workflow: Workflow) -> None:
        self._w = workflow
        self.read: list[str] = []

    def __getattr__(self, name: str):
        self.read.append(name)
        return getattr(self._w, name)


class _CarrierCase:
    """The human carrier's request for the held ``NEWER_EXTERNAL`` decision ``o``: a human's signed request carrying
    the ``AMEND`` of ``o`` and an unbound human ``TASK_RESULT`` submitting a candidate, its task computed with
    production's ``carrier_task`` (``human_carrier.py:26``), so the pair is well formed up to the obligation guard
    (L9d-R12, T5; the recheck's note on T5's task)."""

    def carrier_request(self, o, base: str, files: dict[str, str]):
        head = self.entries()[-1]
        git(self.product, "checkout", "-q", "-b", f"l9d-carrier-{len(self.entries())}", base)
        for path, text in files.items():
            (self.product / path).parent.mkdir(parents=True, exist_ok=True)
            (self.product / path).write_text(text)
        candidate = commit(self.product, "the human carrier candidate")
        git(self.product, "checkout", "-q", "-")
        x = transformation_id(base, candidate)
        actor = self.human()
        amend = record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="AMEND", actor=actor,
                       fields={"tasks": []})
        task = carrier_task(head.entry["ledger_id"], actor, o.id, amend["id"], x, head.digest)
        result = record("TASK_RESULT", target={"task": task, "base": base, "candidate": candidate, "transformation": x},
                        outcome="COMPLETE", actor=actor, fields={"slots": dict(CLAIMS)}, frame={"transformation": x})
        req = self.request([result, amend], base_position=head.position, candidates=[candidate])
        req["binding"] = {"human": {"actor": actor, "signature": sshsig(self.private, request_message(req))}}
        return req, result, amend

    def assert_refused_at_the_obligation_guard(self, workflow: Workflow, req: dict, o, holder_plan) -> None:
        """``carrier_pair`` is ``None``, returned at ``holder == "HUMAN" and plan is not None`` (``:76-79``): every
        earlier guard passed (it read ``obligations``), no later one ran (it read neither ``readiness`` nor
        ``plan_acceptances``), and the decision ``o`` it found no match for is ``holder_plan``."""

        watched = _Watched(workflow)
        self.assertIsNone(carrier_pair(watched, req["records"], req["candidates"][0], self.human()))
        self.assertEqual(watched.read, ["s", "obligations"], "returned at the obligation guard, not earlier")
        self.assertEqual((o.holder, o.plan), holder_plan)

    def assert_refused_exactly(self, decision, result: dict, amend: dict) -> None:
        """Check 6's exact set (L9d-R12, each code's owner): the request's reasons exactly ``REF_TRANSFORMATION``,
        the frame reference check (Manual §8.3 step 2) for a result whose transformation no admitted submission
        fixes, which a pair the carrier does not take leaves unfixed (the L8n detailing's baseline probe records the
        same refusal); the ``AMEND`` refused exactly ``OBLIGATION_PLAN_CHANGE_MISSING``, C8 and R119's coupling, an
        ``AMEND`` without its carried plan change (R178). The unbound human ``TASK_RESULT`` is the request's, not a
        separately refused record (R23 and SD-158 as SD-189 narrows them). Nothing is admitted."""

        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("REF_TRANSFORMATION",)), decision)
        self.assertEqual(decision.refused, ((amend["id"], ("OBLIGATION_PLAN_CHANGE_MISSING",)),))
        self.assertEqual(decision.admitted, ())
        self.assertTrue(decision.appended, "one refusal entry")


class _WithPlan3(_CarrierCase, l8h._PrincipalFixture):
    """L9d-R12 (a), build-entry check 6: l8h's ``_PrincipalFixture`` (L7f's principal composition with the external
    unit and ``standing_plan = "plan.work"``) on a ``/3`` fixture genesis, as l8n's ``HumanCarrierFixture`` composes
    ``/3`` (its ``spec``, ``MODES`` and ``setUp``): a standing plan, the external unit and L8n's carrier."""

    MODES = {**l8h._PrincipalFixture.MODES, "*": {"mode": "NATIVE", "ruleset": L8KN_RULESET}}

    def spec(self, **overrides):
        return super().spec(**{"system": L8KN_RULESET, **overrides})

    def setUp(self) -> None:
        with mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()
        self.assertEqual(self.state().h.ruleset(0)["system"], L8KN_RULESET)

    def issue_for(self, obligation, contract=None, route="HARNESS"):
        self.branches += 1
        return self.issuer.issue(task_id=f"t-{self.branches}-{obligation.kind}", obligation_id=obligation.id,
                                 role=obligation.holder, contract_revision=contract or self.w().contract_revision(obligation),
                                 governs={"mode": "NATIVE", "ruleset": L8KN_RULESET}, route=route,
                                 issued_at_position=len(self.entries()) - 1)

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        return requests.RequestFixture.bind(self, with_id({**rec, "governs": issued.envelope["governs"]}), issued,
                                            keep_id, keep_actor)


class WithPlanHumanCarrier(_WithPlan3):
    """R196's with-plan half (L9d-R12 (a)): with a standing plan the ``NEWER_EXTERNAL`` decision is held by the
    standing plan's principal (``reports.py:247-250``, ``:355``; ``test_gate_lift_l8h.py:250``), and SD-189's carrier
    serves "that human's own ``AMEND`` on a human-held coordination" only (``human_carrier.py:76-77``). So the
    human's carrier request is refused, nothing integrated and the decision open; R178 lets the human answer with
    ``DECLINE`` or ``ESCALATE``. Q1 is open: this is its recommended answer (a); under (b) the carrier would take the
    pair and this test's refusal would invert."""

    def test_the_human_carrier_is_refused_on_a_principal_held_decision(self) -> None:
        o = self.offer_newer()
        self.assertEqual(self.w().readiness(o).state, "READY")
        base = self.head()
        req, result, amend = self.carrier_request(
            o, base, {"plans/work.md": self.text("plans/work.md", base) + "\nHuman plan amendment.\n"})
        self.assert_refused_at_the_obligation_guard(self.wf(), req, o, ("PRINCIPAL", "plan.work"))
        decision = self.put(req)
        self.assert_refused_exactly(decision, result, amend)
        self.assertIsNone(self.section()["integrates"], "nothing integrated")
        self.assertEqual((self.head(), self.ref()), (base, base))
        self.assertNotIn(result["id"], self.state().records)
        self.assertEqual([x.id for x in l8h.updates(self.w())], [o.id], "the decision stays open")

    def test_the_human_may_decline(self) -> None:
        """R178: ``DECLINE`` answers the family, and an authenticated human may answer."""

        o = self.offer_newer()
        dec = record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="DECLINE", reason=["NOT_NEEDED"],
                     fields={"tasks": []}, actor=self.human())
        decision = self.by_human(dec, attest=False)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertIn(dec["id"], decision.admitted)
        self.assertEqual(l8h.updates(self.w()), [])

    def test_the_human_may_escalate(self) -> None:
        """R178: ``ESCALATE`` answers the family; its escalation attention is derived (L8h, R177)."""

        o = self.offer_newer()
        dec = record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="ESCALATE", fields={"tasks": []},
                     actor=self.human())
        decision = self.by_human(dec, attest=False)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertIn(dec["id"], decision.admitted)
        w = self.w()
        self.assertEqual(l8h.updates(w), [])
        self.assertEqual(len([x for x in w.obligations if x.kind == "HUMAN_ATTENTION"
                              and x.target == {"escalated": dec["id"]}]), 1)


class NoPlanHumanCarrier3(_CarrierCase, l8m.NewerExternal3):
    """R196's no-plan half on ``/3`` (L9d-R12 (b); revision 1's B2): on ``NewerExternal3`` (L8h's external fixture on
    a signed ``/3`` fixture genesis, ``test_gate_lift_l8m_admission.py:986``) no plan stands, so the decision is the
    human's (``(HUMAN, None)``, ``reports.py:247-250``), and the carrier refuses a human-held decision with no plan
    (``human_carrier.py:76-77``). Probe ``r196/probe_r196_noplan.py``. The R196 text: "A no-plan human ``AMEND`` stays
    refused ... and is disclosed at L10"."""

    test_the_escalation_attention_is_answered_end_to_end = None  # L8m's own case, not rerun here

    def test_the_human_carrier_is_refused_without_a_plan(self) -> None:
        self.assertEqual(self.dispatch(self.newer()), (True, ()))
        (o,) = l8h.updates(Workflow(self.state()))
        self.assertIsNone(self.state().s.policy.flow("standing_plan"))
        base = self.baseline
        req, result, amend = self.carrier_request(o, base, {"carrier.md": "human change\n"})
        self.assert_refused_at_the_obligation_guard(Workflow(self.state()), req, o, ("HUMAN", None))
        before = len(self.entries())
        decision = self.admission.admit(req, base)
        self.assert_refused_exactly(decision, result, amend)
        self.assertEqual(len(self.entries()), before + 1, "one refusal entry appended")
        self.assertNotIn(result["id"], self.state().s.records)
        self.assertEqual([x.id for x in l8h.updates(Workflow(self.state()))], [o.id], "the decision stays open")


# -- T7: S-4's owed tokens (L9d-R14) --------------------------------------------------------------------------------


class OfferTokens(l8l.SignedOffer):
    """S-4's tokens L8e's table sends to L8l (gate-lift plan §4.10, L8e), through ``engine.py:1214-1221``
    (``TASK_RESULT.offers``) and ``offer_intake_code`` (``engine.py:1925-1933``), on ``SignedOffer`` (``/3``,
    ``fixture_offers``). The model cases are ``cases_a11_model.py``: ``naming_an_unknown_offer_refused`` (``:113``)
    and ``unknown_offer_cannot_be_classified`` (``:99-100``), ``REF_TARGET``; ``offer_dispositions_that_apply``
    (``:104-110``), the four forbidden outcomes ``REF_OUTCOME`` and the five others ``ADMIT``. ``BASIS_MINIMUM``'s two
    forms are ``cases_gl_intake.py:194,205``, read through the L8l detailing's "Exact admitted identity is the minimum
    basis". The frame rule (an offer's intake record is framed ``ADMITTED``) is the L8l detailing's, as
    ``offer_intake_code`` reads it."""

    FORBIDDEN = ("ARCHIVE", "MARK_GENERATED", "QUARANTINE", "DISPOSABLE")
    APPLY = ("ABSORB", "RECONCILE", "SPLIT", "RETAIN_AS_EVIDENCE", "REJECT")

    def offer(self, name: str) -> dict:
        offer, got = self.offered({f"{name}.md": f"offered {name}\n"})
        self.assertIn(offer["id"], got.admitted, got)
        return offer

    def intake(self, record_kind: str, offer_id: str, outcome: str, basis=None, frame=None, **fields) -> dict:
        rec = record(record_kind, target={"offer": offer_id}, outcome=outcome, actor=self.human(), fields=fields,
                     basis=[on_record(offer_id, mode="identity")] if basis is None else basis)
        return rec if frame is None else with_id({**rec, "frame": frame})

    def codes(self, rec: dict, attest: bool = False) -> tuple[str, ...] | None:
        """The record's own refusal codes in a human's signed request (``None`` if admitted)."""

        decision = self.put(self.human_request(attested(rec) if attest else [rec]))
        if rec["id"] in decision.admitted:
            return None
        return dict(decision.refused)[rec["id"]]

    def test_a_result_naming_an_unadmitted_offer_is_ref_target(self) -> None:
        """``naming_an_unknown_offer_refused``: "the offers field names admitted offers only", ``REF_TARGET``; the
        control, a result naming an admitted offer, is admitted (pending, as L8l's ``NamedOffer.carry``)."""

        for named, expected in (([GHOST], ("REF_TARGET",)), (None, None)):
            with self.subTest(named=named):
                offers = named or [self.offer("named")["id"]]
                request, result, _, _, _, issued = self.principal(self.o, files=self.contracted(), slots=UNCERTAIN,
                                                                  decision=None, candidates=False)
                result = with_id({**result, "fields": {**result["fields"], "offers": offers}})
                request["records"] = [result]
                request["binding"] = issued.binding(request)
                decision = self.put(request)
                self.assertEqual(dict(decision.refused).get(result["id"]), expected, decision)
                self.assertEqual(result["id"] in decision.admitted, expected is None)

    def test_an_unknown_offer_cannot_be_classified_or_disposed(self) -> None:
        """``unknown_offer_cannot_be_classified`` (and its disposition analogue): ``REF_TARGET``. With the identity
        minimum on that unknown offer, the record's exact set also holds ``REF_RECORD``: Manual §8.3 step 2, "every
        identity ... exists", for the basis entry naming a record the ledger does not hold. The admitted control is
        the same classification of an admitted offer."""

        for kind, outcome, fields in (("INTAKE_CLASSIFICATION", "PROPOSED", {"kind": "D4"}),
                                      ("INTAKE_DISPOSITION", "ABSORB", {})):
            with self.subTest(kind=kind):
                self.assertEqual(self.codes(self.intake(kind, GHOST, outcome, **fields)), ("REF_RECORD", "REF_TARGET"))
        control = self.intake("INTAKE_CLASSIFICATION", self.offer("classified")["id"], "PROPOSED", kind="D4")
        self.assertIsNone(self.codes(control))

    def test_a_disposition_not_framed_admitted_is_ref_target(self) -> None:
        """``offer_intake_code``'s frame term: a disposition framed in a fixed transformation (not ``ADMITTED``) is
        ``REF_TARGET``; the transformation is a pending admitted submission, so no frame reference code arises."""

        offer = self.offer("framed")
        _, x, _, _ = self.pending_x()
        rec = self.intake("INTAKE_DISPOSITION", offer["id"], "ABSORB", frame={"transformation": x})
        self.assertEqual(self.codes(rec, attest=True), ("REF_TARGET",))

    def test_forbidden_outcomes_are_ref_outcome(self) -> None:
        """``offer_dispositions_that_apply``'s four forbidden outcomes; the L8l detailing: "Forbid ARCHIVE,
        MARK_GENERATED, QUARANTINE and DISPOSABLE on offers". ``QUARANTINE`` is given paths, since without them it is
        ``SCHEMA_RECORD`` first (mapping M6)."""

        offer = self.offer("forbidden")
        for outcome in self.FORBIDDEN:
            with self.subTest(outcome=outcome):
                fields = {"paths": ["forbidden.md"]} if outcome == "QUARANTINE" else {}
                self.assertEqual(self.codes(self.intake("INTAKE_DISPOSITION", offer["id"], outcome, **fields)),
                                 ("REF_OUTCOME",))

    def test_basis_minimum_is_the_offer_identity(self) -> None:
        """``BASIS_MINIMUM``'s two forms (``cases_gl_intake.py:194,205``, read through the L8l detailing's identity
        minimum): a disposition whose basis lacks ``{mode: identity, target: {record: offer}}``, and one whose
        identity entry names another (admitted) offer."""

        offer, other = self.offer("minimum"), self.offer("other")
        for name, basis in (("none", []), ("another offer", [on_record(other["id"], mode="identity")])):
            with self.subTest(basis=name):
                self.assertEqual(self.codes(self.intake("INTAKE_DISPOSITION", offer["id"], "ABSORB", basis=basis)),
                                 ("BASIS_MINIMUM",))

    def test_each_outcome_that_applies_is_admitted(self) -> None:
        """``offer_dispositions_that_apply``: the five outcomes ``ADMIT``, each an attested human's disposition of
        its own admitted offer (as L8l's ``NamedOffer.absorb``)."""

        for outcome in self.APPLY:
            with self.subTest(outcome=outcome):
                rec = self.intake("INTAKE_DISPOSITION", self.offer(f"apply-{outcome.lower()}")["id"], outcome)
                self.assertIsNone(self.codes(rec, attest=True))


for _name in [n for n in dir(l8l.SignedOffer) if n.startswith("test")]:
    setattr(OfferTokens, _name, None)  # run only this class's own cases, not L8l's again


if __name__ == "__main__":
    unittest.main()
