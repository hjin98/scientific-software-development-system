"""Gate-lift plan §4.11, L9d slice 3 (the L9d detailing, revision 2, L9d-R15): group 4 on the real publisher (L9d-R9;
A9-G15 to A9-G17, A9-G19; ``NOT_SETTLED``; 8a75346 N2) and the kept-fence routes and the no-second-task trajectory
(L9d-R10; A9-G21, A9-G22). Tests owed T8 to T14.

A real-owner rerun (L9d-R1, A9-G1): every step runs through the real ``Admission.admit``, the real ``Publisher``
composed by L7d's ``Integrating.composed`` (L7e's ``Hooked`` only pausing it, crashing it or acting between its calls
at the points its hooks name), the Dispatcher's ``integration_request``, ``integration_due``, ``schedule.ready`` and
``issuable``, and derivation read from the ledger the run wrote. The fixtures are imported unchanged: L7e's
``Lifted`` (L3c's ``PlanLedger``: an accepted plan, its item obligation, its task's result, each admitted by
Admission itself), L8b's ``FenceAndOrphanAtAdmission`` and L7f's ``Reapply``, each over a scratch ledger and a
scratch product repository below TMPDIR. No real ledger, SSDS home or governed product repository is touched (F1);
every case is unexecuted on a real ledger (F1, C3, R109; L9a's index header).

Expected values come from the owner texts each test cites (the model cases in ``cases_gl_l6.py`` and ``cases_s3.py``,
the catalogue §22.2-§22.3, §31.4, the integration design I9-I10, the gate-lift readings R78, R80-R86, R98), never
from the code under test. Where Admission returns a set of codes where a model gives one token, the exact set is
asserted and each code beyond the case's own is cited (L9d-R1, "Code sets").

Build-entry checks (L9d's checks 3 and 4), run before these tests were fixed:
- check 3, the ``GATE_DECISION`` and ``COORDINATION_DECISION`` naming forms for ``NOT_SETTLED``: both exist and are
  schema-valid, naming the enactment's result record by a basis entry (``_named`` reads target strings and basis
  records, ``admission/legality.py:56-73``). A ``COORDINATION_DECISION`` naming the result in ``target.records``
  also meets ``REF_RECORD`` (a decision's target is "report(s) or item", catalogue §3.4; ``legality.py:251-252``),
  so the test uses the basis form;
- check 3, the earlier run's records before ``n`` (T9): its revising review's result and a human ``ACCEPTANCE`` are
  admitted; a human ``GATE_DECISION`` is refused ``SCHEMA_UNSUPPORTED`` on its own (``GATE_DECISION`` is outside
  ``_ACCEPTED``, ``admission/engine.py:1972-2010``, ``gated`` at ``:2263``; the plan keeps it so, gate-lift plan
  §L8l's note on a refused human ``GATE_DECISION REJECT``). That half stops: T9 does not claim that an earlier
  run's gate decision answers nothing, and the stop is reported (L9d-R9: "If either human record is refused at an
  unrelated step, that is a build-entry stop");
- check 4, the fence-``ACCEPT`` variant on ``m``: run, and it reads ``pending`` as L9d-R10 says (T14's fifth row).
"""

from __future__ import annotations

import unittest

from ssds.admission.engine import pending_effect
from ssds.admission.request import PublicationWaiting, request_message
from ssds.content.git import commit_parents
from ssds.derivation import icommit_spec, transformation_of
from ssds.derivation.publication import OVERTAKEN, PENDING, PUBLISHED, Publication
from ssds.derivation.reports import Reports
from ssds.dispatcher.requests import integration_request
from ssds.dispatcher.schedule import issuable, ready
from ssds.ledger.read import read_chain, transformation_id, with_id

from . import test_gate_lift_l3c as l3c
from . import test_gate_lift_l7e as l7e
from . import test_gate_lift_l8b as l8b
from ._fixtures import record, sshsig
from ._scenario import content, on_record
from .test_gate_lift_l7e import PAUSED, WAIT
from . import test_gate_lift_l7f as l7f
from .test_lint import item_block, plan_text


def standing(rid: str) -> dict:
    return {"mode": "standing", "target": {"record": rid}, "class": "EXACT"}


class Group4(l7e.Lifted):
    """``Lifted`` with a principal's head-based candidate (L7f's ``candidate_on``), a human's signed request carrying
    several decision-kind records, and the takeover point: ``n`` integrated by an incarnation paused before its swap,
    another incarnation past the wait, its next admission fencing ``n`` (§22.3's "Crash before the
    compare-and-swap")."""

    candidate_on = l7f.Principal.candidate_on

    def human_records(self, records: list) -> dict:
        out = []
        for rec in records:
            self.notes += 1
            out.append(with_id({**rec, "actor": self.human(), "actor_class": "HUMAN",
                                "provenance": {"attempt": self.notes}}))
        req = self.request_at_head(out)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def takeover(self, paused_first: bool = True):
        """``(first, other, n, B_n, C_n)``: ``other`` has waited §22.3's takeover wait, so its next admission fences
        ``n`` and then validates its request at the fence's head (R78: the request's own entry settles ``n``)."""

        first, n, b, c = self.integrated(paused=paused_first)
        other = self.incarnation()
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_request())
        self.now += WAIT
        return first, other, n, b, c

    def refused_of(self, decision, request) -> dict:
        refused = dict(decision.refused)
        return {r["id"]: refused.get(r["id"]) for r in request["records"]}


# -- T8: re-application (362af9f N6), fence and OVERTAKEN forms -----------------------------------------------------


class Reapplication(Group4):
    """``reapplication_is_a_new_enactment`` (``cases_gl_l6.py:659-664``): ``("OBLIGATION_REENACTED", True,
    "INTEGRATES")``. 362af9f N6, SD-26 ("one enactment, one integration"), §22.3, R12, R85: re-application after a
    fence ``ACCEPT`` is a new task and enactment, which may integrate; the old enactment's second integration is
    ``OBLIGATION_REENACTED``. The old request's second code is R98's ``OBLIGATION_PREDICATE_UNMET`` (design N14:
    ``X`` has ended, so no pending candidate meets the claimed item obligation's predicate).

    The old request is submitted twice: before the new task, where its set is exactly those two (the draft's probed
    set), and after the new integration (L9d-R9's step 4), where the item obligation it claims is discharged by the
    new integration, so it also meets §8.3 step 7's ``OBLIGATION_DISCHARGED`` ("a claimed obligation is undischarged
    at the head: a duplicate discharge is rejected and recorded", ``admission/legality.py`` module docstring; Phase F
    step 5b, F31)."""

    def old_request(self, task, cand) -> dict:
        return integration_request(task, cand, len(self.entries()) - 1, self.head())

    def reapply(self, admission) -> None:
        old_task, old_cand, old_x = self.task, self.cand, self.x
        self.assertEqual(self.route(), "re-dispatch", "R85: answered ACCEPT (or no fence) -> re-dispatch")
        old = admission.admit(self.old_request(old_task, old_cand))
        self.assertEqual((old.decision, set(old.reasons)), ("REJECT", {"OBLIGATION_REENACTED",
                                                                       "OBLIGATION_PREDICATE_UNMET"}), old)
        self.task = self.issue_for(self.o)  # a new task and enactment (§22.3, R12)
        base = self.head()
        self.cand = self.candidate_on(base, {"records.md": "# Records\nRe-applied.\n"})
        self.x = transformation_id(base, self.cand)
        result = self.bind(record("TASK_RESULT", target={"task": self.task.envelope["task_id"], "candidate": self.cand,
                                                         "base": base, "transformation": self.x},
                                  outcome="COMPLETE", frame={"transformation": self.x},
                                  fields={"slots": dict(l3c.ITEM_SLOTS)}), self.task)
        self.assertEqual(self.admit(self.signed(self.task, [result])).decision, "ACCEPT")
        self.review()
        self.assertTrue(self.due().due, self.due())
        got = admission.admit(self.integrating_request())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        section = self.bodies()[got.position]["admission"]
        self.assertEqual((section["integrates"], section["base_commit"]), (self.x, base),
                         "INTEGRATES: the new enactment lands onto the held head")
        self.assertNotEqual(self.x, old_x)
        self.assertEqual(self.state().integrated[self.task.envelope["task_id"]], got.position)
        old = admission.admit(self.old_request(old_task, old_cand))
        self.assertEqual((old.decision, set(old.reasons)), ("REJECT", {
            "OBLIGATION_REENACTED", "OBLIGATION_PREDICATE_UNMET", "OBLIGATION_DISCHARGED"}), old)

    def test_the_fence_form(self) -> None:
        first, other, n, b, c, k, fence = self.fenced()
        got = other.admit(self.decision_request(self.fence_attention(n), "ACCEPT"))
        self.assertEqual(got.refused, (), got)
        self.assertEqual(self.head(), fence, "the held head is F_k")
        self.reapply(other)

    def test_the_overtaken_form(self) -> None:
        """The same steps after a foreign push lands before ``n``'s swap (§22.3: "Compare-and-swap loses to a foreign
        push: the successor is an absorption, OVERTAKEN"); no fence; the new candidate branches from the held head
        (L9d-R9: the default ``PlanLedger.candidate`` would branch from the product's checkout, a fixture error)."""

        self.review()
        b = self.head()
        pub = self.publisher()
        admission = self.composed(pub)
        pub.before_swap = lambda: self.set_ref(self.foreign_on(b))
        n = self.submit(admission).position
        admission.admit(self.human_request())
        self.assertEqual((self.classes()[n], self.fences()), (OVERTAKEN, []))
        self.reapply(admission)


# -- T9: D1/D2 re-gating (61cd09b N6) ---------------------------------------------------------------------------------

D2_BLOCK = item_block(kind="AUTHOR", extra_item='authority = "D2"', write_scope='["numerics.md"]',
                      affected='["numerics.md"]', o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                      slots='["claims", "unverified_assumptions", "deviations", "revision_assessments", "o1_content"]')


class Regating(Group4):
    """``a_kept_fence_regates_the_d1_d2_subject`` (``cases_gl_l6.py:653-658``): ``("r1", "k", {REVIEW(s, r1), ACCEPT,
    GATE})``: "the earlier revision in a new run identified by the fencing absorption, owing a new revising review,
    acceptance and gate even if the fence is kept" (61cd09b N6/N2, §22.3; S5 §10 ``revert_starts_a_new_run``; §10.2:
    the run of ``s`` is the event at which ``cur(s)`` took its value). The fixture: an ``AUTHOR`` item of authority D2
    on ``numerics`` (``test_runs.py:49-52``), ``[domains.D2] gates = ["d2-gate"]``.

    Build-entry check 3 (this module's docstring): the earlier run's revising-review result and human ``ACCEPTANCE``
    are admitted before ``n``; its human ``GATE_DECISION`` is refused ``SCHEMA_UNSUPPORTED`` alone (outside
    ``_ACCEPTED``), so the gate half of "neither answers the new run's obligations" stops and is reported."""

    BLOCK = D2_BLOCK
    FILES_X = {"numerics.md": "# Numerics\nv1\n"}

    def extra_policy(self) -> str:
        h = self.human()
        return f'[domains.D2]\ngates = ["d2-gate"]\ngate_holders = ["{h}"]\nowner = "{h}"\n'

    def submission(self, issued, files=None, slots=None):
        from ssds.content import TreeView

        cand = self.candidate(files or {"numerics.md": "# Numerics\nv1\n"})
        head = self.head()
        x = transformation_id(head, cand)
        rev = TreeView(self.trees(cand), self.derive().s.view.structure).rev("numerics")
        slots = {**l3c.ITEM_SLOTS, "o1_content": {"none": "NONE_MADE"},
                 "revision_assessments": [{"subject": "numerics", "rev": rev, "assessment": l3c.REF}]}
        rec = record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand, "base": head,
                                            "transformation": x},
                     outcome="COMPLETE", frame={"transformation": x}, fields={"slots": slots})
        return self.bind(with_id({**rec, "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"}}), issued), x

    def numerics(self, w) -> dict:
        def subject(o):
            named = o.target.get("subject")
            return named.get("subject") if isinstance(named, dict) else named

        return {o.kind: o for o in w.obligations
                if o.kind in ("REVIEW_REVISION", "ACCEPT", "GATE") and subject(o) == "numerics"}

    def test_a_kept_fence_regates_numerics_in_a_new_run(self) -> None:
        r1 = self.derive().s.view.rev("numerics")  # the earlier revision: the baseline's, before X
        earlier = self.numerics(self.workflow())
        self.assertEqual(set(earlier), {"REVIEW_REVISION", "ACCEPT", "GATE"})
        # the earlier run's records, admitted before n: the revising review's result (§10.2's revision-assessment
        # record) and a human acceptance carrying its standing entry (revision assessments first)
        issued = self.issue_for(earlier["REVIEW_REVISION"])
        slots = {"claims": [{"claim": l3c.REF}], "findings": {"none": "NONE_FOUND"},
                 "revision_assessments": [{"subject": "numerics", "rev": r1, "assessment": l3c.REF}]}
        assessed = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                    fields={"slots": slots}), issued)
        self.assertEqual(self.admit(self.signed(issued, [assessed])).refused, ())
        acceptance = with_id({**record("ACCEPTANCE", target=earlier["ACCEPT"].target, outcome="PASS",
                                       actor=self.human(), frame="ADMITTED",
                                       basis=[content("numerics", r1), standing(assessed["id"])]),
                              "actor_class": "HUMAN"})
        attested = record("NON_AUTHORSHIP_ATTESTATION", target={"record": acceptance["id"]}, outcome="NOT_AUTHOR",
                          actor=self.human())  # §5.10 (f): a human judging content of unknown authorship
        got = self.by_human(acceptance, attested, attest=False)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        derived = {o.id for o in self.workflow().obligations}
        self.assertNotIn(earlier["REVIEW_REVISION"].id, derived, "the earlier run's revising review is answered")
        self.assertNotIn(earlier["ACCEPT"].id, derived, "the earlier run's acceptance is answered")

        first, other, n, b, c, k, fence = self.fenced()
        self.assertEqual(other.admit(self.decision_request(self.fence_attention(n), "REJECT")).refused, ())
        self.assertEqual(self.route(), "COORDINATE:kept-fence", "the fence is kept")
        w = self.workflow()
        self.assertEqual(w.s.cur("numerics"), r1, "tree(F_k) = tree(B_n): the earlier revision r1")
        run = ["numerics", f"entry:{self.entries()[k].digest}"]  # "k": the fencing absorption identifies the run
        now = self.numerics(w)
        self.assertEqual(set(now), {"REVIEW_REVISION", "ACCEPT", "GATE"}, "{REVIEW(s, r1), ACCEPT, GATE}")
        for kind, o in now.items():
            with self.subTest(kind=kind):
                self.assertEqual(o.params, {"run": run})
                self.assertNotEqual(o.id, earlier[kind].id)
                self.assertIsNone(w.answer(o), "the earlier run's records answer nothing in the new run")
        self.assertEqual(now["REVIEW_REVISION"].target, {"subject": "numerics", "rev": r1})
        self.assertEqual(now["ACCEPT"].target, earlier["ACCEPT"].target, "the same bytes, the same triple")
        self.assertEqual(now["GATE"].target, {"gate": "d2-gate", "subject": earlier["ACCEPT"].target})


# -- T10: a foreign return to the base after a fence (730490d N2, fence form) ---------------------------------------


class LateAfterFence(Group4):
    """``a_foreign_return_to_the_base_after_a_fence`` (``cases_gl_l6.py:639-645``): ``(True, True, [("late",
    "READY")], "OBLIGATION_NOT_DERIVED")``, not kept and kept. §22.3's ABA residual, §31.4, 730490D N2: the stale
    publisher's compare-and-swap succeeds, detected as ``LATE_PUBLICATION`` with its ``CRITICAL`` attention, never
    prevented, also after a kept fence; the fence attention is gone (I10: one event, one decision; R80), so a fence
    decision is ``OBLIGATION_NOT_DERIVED`` (R81, R82). Attentions are read for ``n``'s late and fence attentions only
    (L9d-R9: the workflow also derives unrelated ``HUMAN_ATTENTION {waiting: ...}`` obligations)."""

    def run_case(self, kept: bool):
        first, other, n, b, c, k, fence = self.fenced()
        attention = self.fence_attention(n)
        if kept:
            self.assertEqual(other.admit(self.decision_request(attention, "REJECT")).refused, ())
        self.set_ref(b)  # a foreign writer returns the ref to exactly B_n
        resumed = first.publisher.compare_and_swap(n, b, c)  # the stale publisher resumes
        third = self.incarnation()
        third.admit(self.human_request())
        w = self.workflow()
        late = Reports(w).late_attention(n)
        attentions = [("late" if o.id == late.id else "fence", w.readiness(o).state) for o in w.obligations
                      if o.id in (late.id, attention)]
        decided = third.admit(self.decision_request(attention, "ACCEPT"))
        refused = dict(decided.refused)
        (rid,) = refused
        return resumed, n in Publication(self.state().h).late, attentions, refused[rid]

    def test_not_kept(self) -> None:
        self.assertEqual(self.run_case(False), (True, True, [("late", "READY")], ("OBLIGATION_NOT_DERIVED",)))

    def test_kept(self) -> None:
        self.assertEqual(self.run_case(True), (True, True, [("late", "READY")], ("OBLIGATION_NOT_DERIVED",)))


# -- T11: a crash after the compare-and-swap (8a75346 N2) ----------------------------------------------------------


class CrashAfterSwap(Group4):
    """``the_compare_and_swap_succeeds_then_a_crash`` (``cases_gl_l6.py:601-605``): ``((PENDING, "RECORD",
    PUBLISHED), (PENDING, "ABSORB", PUBLISHED), (PENDING, "ABSORB", OVERTAKEN))``. §22.3, §31.4, 8a75346 N2:
    "ledger-only replay gives PENDING before restart"; after it, ``C_n`` gives a consistent successor, later foreign
    movement an absorption classified by reachability. ``PENDING`` is read from the ledger alone, twice: the class
    (``Publication``, §22.2) and the pending effect naming ``n``, ``B_n`` and ``C_n`` (R101, I9). L7e's
    ``test_compare_and_swap_succeeds_then_crash`` holds the after-restart half; this repeats its flow with the
    ``PENDING`` assertions (L9d-R9)."""

    def test_pending_before_each_restart_then_the_three_outcomes(self) -> None:
        for later, kind, outcome in ((None, "ADMISSION", PUBLISHED), ("above C_n", "ABSORPTION", PUBLISHED),
                                     ("from B_n", "ABSORPTION", OVERTAKEN)):
            with self.subTest(later=later):
                if later is not None:
                    self.doCleanups()
                    self.setUp()
                _, n, b, c = self.integrated()
                self.assertEqual(self.ref(), c, "the compare-and-swap succeeded")
                if later is not None:
                    self.set_ref(self.foreign_on(c if later == "above C_n" else b))
                # the crash: nothing after n is appended; the ledger alone says n's effect is pending
                self.assertEqual(self.classes()[n], PENDING)
                effect = pending_effect(self.state().h)
                self.assertEqual((effect.position, effect.admission, effect.base, effect.target, effect.fence),
                                 (n, n, b, c, False))
                restarted = self.incarnation()  # a restarted process is a new incarnation (§22.3)
                self.assertEqual(restarted.admit(self.human_request()).decision, "ACCEPT")
                self.assertEqual(self.bodies()[n + 1]["entry_kind"], kind, "RECORD or ABSORB")
                self.assertEqual(self.classes()[n], outcome)
                self.assertIsNone(pending_effect(self.state().h))


# -- T12: NOT_SETTLED's full set (R84) ------------------------------------------------------------------------------


class NotSettled(Group4):
    """R84 (F41; §8.3 step 7; §22.3: "a human decision on it is admissible only once n is settled"; §31.4: "Human
    decision while a fence is pending: rejected (NOT_SETTLED)"): a human record of a decision kind (a
    ``HUMAN_DECISION``, a support-tier judgment, a ``GATE_DECISION``, a coordination decision) is refused
    ``NOT_SETTLED`` while ``n`` is fenced and not settled at the held head, when it answers ``n``'s fence attention,
    names a record of ``n``'s integrated enactment (its task results and its frame ``X`` and ``X'`` records), or
    targets ``id(X)`` or ``id(X')``; never-lost records are exempt (F41; ``legality.py:161``). R78: one fence per
    refusal on the real path (each refused request's entry observes ``F_k`` and settles ``n``), so the namings go in
    one request at the takeover, each asserted on its own record (L9d-R9's table)."""

    def test_each_naming_in_one_request(self) -> None:
        current = {"subject": "records", "scope_id": self.derive().s.view.scope_id("records"),
                   "rev": self.derive().s.view.rev("records")}  # records at B_n: current again at F_k
        first, other, n, b, c = self.takeover()
        s = self.derive().s
        (review,) = [r for r in s.of_kind("REVIEW") if s.record(r)["target"] == {"transformation": self.x}]
        rows = {
            "fence attention": record("HUMAN_DECISION", target={"obligation": self.fence_attention(n)},
                                      outcome="REJECT"),
            "id(X)": record("HUMAN_DECISION", target={"obligation": self.x}, outcome="ACCEPT"),
            # the two ACCEPTANCE rows: each target current at the held head, so NOT_SETTLED alone (L9d-R9's note);
            # the review is named by a standing entry, which its fenced content leaves satisfied (§8.3 step 6)
            "acceptance naming X's result": record(
                "ACCEPTANCE", target=current, outcome="PASS", frame="ADMITTED",
                basis=[content("records", current["rev"]), on_record(self.result["id"])]),
            "acceptance naming X's review": record(
                "ACCEPTANCE", target=current, outcome="PASS", frame="ADMITTED",
                basis=[content("records", current["rev"]), standing(review)]),
            "a human NO_PASS (never-lost)": record("REVIEW", target={"transformation": self.x}, outcome="NO_PASS",
                                                    frame={"transformation": self.x}),
            # build-entry check 3: the schema-valid naming forms, by a basis entry on the enactment's result
            "GATE_DECISION naming the enactment's record": record(
                "GATE_DECISION", target={"gate": "records-gate", "subject": current, "core": "sha256:" + "c" * 64},
                outcome="ACCEPT", frame="ADMITTED", basis=[content("records", current["rev"]),
                                                           on_record(self.result["id"])],
                fields={"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"}),
            "COORDINATION_DECISION naming the enactment's record": record(
                "COORDINATION_DECISION", target={"units": ["records"]}, outcome="ESCALATE", fields={"tasks": []},
                basis=[on_record(self.result["id"])]),
        }
        req = self.human_records(list(rows.values()))
        got = other.admit(req)
        (k,) = self.fences()
        fence = self.assert_fence(k, n, b)
        self.assertEqual((got.position, self.bodies()[k + 1]["obs"]), (k + 1, fence),
                         "R78: the refusing entry observes F_k")
        codes = dict(zip(rows, self.refused_of(got, req).values()))
        expected = {label: ("NOT_SETTLED",) for label in rows}
        expected["a human NO_PASS (never-lost)"] = None
        self.assertEqual(codes, expected)
        self.assertEqual(got.admitted, (req["records"][4]["id"],), "the never-lost exemption (F41)")

    def test_decision_codes(self) -> None:
        """``decision_codes`` (``cases_gl_l6.py:570-575``): ``("ADMIT", "NOT_SETTLED", "SCHEMA_UNSUPPORTED",
        "OBLIGATION_NOT_DERIVED", "ADMIT", "OBLIGATION_NOT_DERIVED")``: F41, a never-lost record admitted while
        unsettled (``legality.py:161``); R84, ``NOT_SETTLED`` while unsettled; after settlement R82's widened target
        admits ``ACCEPT``/``REJECT`` once (R81: the first that counts), other outcomes ``SCHEMA_UNSUPPORTED`` (R82:
        "``ACKNOWLEDGE``, ``ANSWER``, ``REDIRECT`` and ``MOOT`` stay ``SCHEMA_UNSUPPORTED``"), the late attention not
        derived without ``late(n)``. At the idle landed fence on ``/1``; each the exact code set of its record."""

        first, other, n, b, c = self.takeover()
        reviewed = self.human_records([record("REVIEW", target={"transformation": self.x}, outcome="NO_PASS",
                                              frame={"transformation": self.x})])
        got = other.admit(reviewed)  # (1): its own request while unsettled; the admission fences first
        self.assertEqual(len(self.fences()), 1)
        self.assertEqual((got.refused, got.admitted), ((), (reviewed["records"][0]["id"],)), "(1) ADMIT")
        self.doCleanups()
        self.setUp()
        first, other, n, b, c = self.takeover()
        attention = self.fence_attention(n)
        late = obligation_late(self, n)

        def codes(target: str, outcome: str):
            req = self.decision_request(target, outcome)
            got = other.admit(req)
            return dict(got.refused).get(req["records"][0]["id"])

        self.assertEqual(codes(attention, "ACCEPT"), ("NOT_SETTLED",), "(2)")
        self.assertEqual(len(self.fences()), 1)
        self.assertEqual(codes(attention, "ACKNOWLEDGE"), ("SCHEMA_UNSUPPORTED",), "(3)")
        self.assertEqual(codes(late, "ACCEPT"), ("OBLIGATION_NOT_DERIVED",), "(4)")
        self.assertIsNone(codes(attention, "REJECT"), "(5) ADMIT")
        self.assertEqual(codes(attention, "ACCEPT"), ("OBLIGATION_NOT_DERIVED",), "(6)")

    def test_a_successor_admitted_and_its_response_lost(self) -> None:
        """``a_successor_admitted_and_its_response_lost`` (``cases_gl_l6.py:611-616``): ``("NOT_SETTLED",
        "NOT_SETTLED", 0, "ADMIT")``. §22.3: "submit by request identity returns the recorded decision"; R78: a refusal
        ``NOT_SETTLED`` replayed stays refused and appends nothing, while its own entry observed ``F_k``, so a fresh
        request (a distinct ``provenance.attempt``) is admitted."""

        first, other, n, b, c = self.takeover()
        attention = self.fence_attention(n)
        r1 = self.decision_request(attention, "REJECT")
        got = other.admit(r1)
        (k,) = self.fences()
        self.assertEqual((dict(got.refused).get(r1["records"][0]["id"]), got.appended, got.position),
                         (("NOT_SETTLED",), True, k + 1))
        before = len(self.entries())
        again = other.admit(r1)
        self.assertEqual((dict(again.refused).get(r1["records"][0]["id"]), again.appended, again.position),
                         (("NOT_SETTLED",), False, k + 1))
        self.assertEqual(len(self.entries()) - before, 0)
        r2 = self.decision_request(attention, "REJECT")
        fresh = other.admit(r2)
        self.assertEqual((fresh.refused, fresh.admitted), ((), (r2["records"][0]["id"],)), "ADMIT")

    def test_fence_publisher_paused(self) -> None:
        """``fence_publisher_paused`` (``cases_gl_l6.py:627-638``): ``("FENCE", True, True, "NOT_SETTLED", False,
        False, False)``. §22.3: another incarnation fences again with a new fence commit; I9: a fence effect is pending
        until ``F_k`` is reached; §31.4, 730490D N3: the second fence classifies the first ``OVERTAKEN`` while the ref
        shows ``B_n`` and the decision stays ``NOT_SETTLED``; both paused compare-and-swaps then fail, no late
        publication. On the real path the decision is validated at head ``k2``, after ``k2``'s own swap, in the same
        ``admit``: "the ref still shows ``B_n``" is a ledger fact, no entry after ``n`` before ``k2`` observing
        anything else (L9d-R9)."""

        first, other, n, b, c, k, fence = self.fenced(paused_fence=True)
        third = self.incarnation()
        attention = self.fence_attention(n)
        with self.assertRaises(PublicationWaiting):
            third.admit(self.decision_request(attention, "REJECT"))
        self.now += WAIT
        req = self.decision_request(attention, "REJECT")
        got = third.admit(req)
        k2 = self.fences()[-1]
        self.assertGreater(k2, k)
        second = self.assert_fence(k2, n, b)  # FENCE: a new fence commit
        self.assertNotEqual(second, fence)
        self.assertEqual(self.classes()[k], OVERTAKEN, "the second fence classifies the first OVERTAKEN")
        self.assertEqual({self.bodies()[j]["obs"] for j in range(n + 1, k2 + 1)}, {b}, "the ledger shows B_n")
        self.assertEqual(dict(got.refused).get(req["records"][0]["id"]), ("NOT_SETTLED",))
        self.assertEqual(self.bodies()[got.position]["obs"], second)
        p = first.publisher.compare_and_swap(n, b, c)
        q = other.publisher.compare_and_swap(k, b, fence)
        third.admit(self.human_request())
        self.assertEqual((p, q, n in Publication(self.state().h).late), (False, False, False))

    def test_x_prime(self) -> None:
        """A9-G19 (R84: "targets ``id(X)`` or ``id(X')``"): I5's merge branch with no declaring record (L7e's
        ``Branches.test_merge_with_no_declaring_record``), integrated under ``PAUSED`` and fenced by a takeover: a
        human ``HUMAN_DECISION`` targeting ``id(X')`` in the takeover's request is refused ``NOT_SETTLED``; after
        settlement the same decision is ``OBLIGATION_NOT_DERIVED`` (R30, R82: ``id(X')`` is no derived attention)."""

        self.review()
        b = self.move_head()
        x = transformation_of(self.derive().s, self.x)
        spec = icommit_spec(x, b, self.trees, ".ssds/manifest.toml", "demo")
        y = transformation_id(b, spec.commit)
        self.assertEqual(spec.branch, "merge")
        self.assertIsNone(transformation_of(self.derive().s, y), "no record declares X'")
        admission = self.composed()
        with PAUSED:
            n = self.submit(admission).position
        self.assertEqual(self.bodies()[n]["admission"]["integrates"], y)
        other = self.incarnation()
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_request())
        self.now += WAIT
        req = self.decision_request(y, "ACCEPT")
        got = other.admit(req)
        self.assertEqual(len(self.fences()), 1)
        self.assertEqual(dict(got.refused).get(req["records"][0]["id"]), ("NOT_SETTLED",))
        after = self.decision_request(y, "ACCEPT")
        self.assertEqual(dict(other.admit(after).refused).get(after["records"][0]["id"]),
                         ("OBLIGATION_NOT_DERIVED",))


class XPrimeFramed(Group4):
    """A9-G19 (R84: "names a record of ``n``'s integrated enactment (its task results and its frame ``X`` and ``X'``
    records)"; L9b's ``SiblingRebaseFrames`` holds the same mechanism at derivation): the merge branch with a
    declaring record, L7d's ``RerunCommits`` flow on the real Admission. A designated runner's check executions in
    frame ``X`` precede the review; after the head moves, the Dispatcher's rerun writer (``IntegrationCommitWriter``)
    writes ``C'_n`` and the runner's check executions in the declared rebase frame ``X'_n`` are admitted (records
    framed in ``X'``); ``n`` integrates ``X'_n`` under ``PAUSED`` and a takeover fences it. In the takeover's one
    request, a human ``HUMAN_DECISION`` targeting ``id(X')`` and a human ``ACCEPTANCE`` whose basis names an
    ``X'``-framed record are each refused ``NOT_SETTLED`` alone (L9d-R9: asserted once, in the same request)."""

    BLOCK = l3c.BLOCK  # o1 names a runner check, so conformance needs a CHECK_EXECUTION (§14.3)

    def test_a_decision_naming_an_x_prime_framed_record(self) -> None:
        from ssds.dispatcher.effects import IntegrationCommitWriter

        from .test_gate_lift_l7d import RerunCommits

        self.assertEqual(self.by_runner(*RerunCommits.checks(self, self.cand, {"transformation": self.x})).decision,
                         "ACCEPT")
        self.review()
        b = self.move_head()
        current = {"subject": "records", "scope_id": self.derive().s.view.scope_id("records"),
                   "rev": self.derive().s.view.rev("records")}  # records at B_n: current again at F_k
        spec = icommit_spec(transformation_of(self.derive().s, self.x), b, self.trees, ".ssds/manifest.toml", "demo")
        y = transformation_id(b, spec.commit)
        rerun = IntegrationCommitWriter(self.product, governed_product=self.governed).write(spec, y)
        framed = RerunCommits.checks(self, rerun, {"transformation": y, "base": b, "candidate": rerun, "adopts": [],
                                                   "rebases": self.x})
        self.assertEqual(self.by_runner(*framed).refused, ())
        admission = self.composed()
        with PAUSED:
            n = self.submit(admission).position
        self.assertEqual(self.bodies()[n]["admission"]["integrates"], y)
        other = self.incarnation()
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_request())
        self.now += WAIT
        req = self.human_records([
            record("HUMAN_DECISION", target={"obligation": y}, outcome="ACCEPT"),
            record("ACCEPTANCE", target=current, outcome="PASS", frame="ADMITTED",
                   basis=[content("records", current["rev"]), standing(framed[0]["id"])]),
        ])
        got = other.admit(req)
        self.assertEqual(len(self.fences()), 1)
        self.assertEqual(list(self.refused_of(got, req).values()), [("NOT_SETTLED",), ("NOT_SETTLED",)])


def obligation_late(t, n: int) -> str:
    """``n``'s ``LATE_PUBLICATION`` attention's identity (R80's form, §15.4), derived only once ``late(n)``."""

    return Reports(t.workflow()).late_attention(n).id


# -- T13: the kept-fence routes (cases_s3.py:121-130) and E15's P7 per fence ---------------------------------------


class KeptFence(l8b.FenceAndOrphanAtAdmission):
    """S3's kept-fence routes through the real Admission on L8b's harness (a real fence of a paused integration,
    kept by the human's ``REJECT``). L8b's own tests run in its module."""

    test_6_a_principals_decline_of_a_kept_fence_is_admitted = None
    test_6_an_authenticated_humans_decline_of_a_held_kept_fence_decision_is_admitted = None
    test_4_an_rr8_orphan_decision_after_a_prose_amendment = None


class KeptFenceBudget(KeptFence):
    BLOCK = l8b.SPENDABLE  # budget 1 (L9d-R10's fixture change)

    def test_kept_fence_decline_then_budget(self) -> None:
        """``kept_fence_decline_then_budget`` (``cases_s3.py:121-126``): ``COORDINATE:budget-spent`` with
        ``{("budget-spent", "r1", None)}``: "the resumed route meets the spent budget: resuming bypasses neither
        budget nor fence". ``r1`` is the item's work key, the kept-fence decision's own (SD-54's key)."""

        other = self.keep_fence()
        d1 = self.kept()
        got, result, dec = l8b.principal_decline(self, d1, other)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.route(), "COORDINATE:budget-spent")
        (item,) = self.workflow().items.all
        self.assertEqual([(o.target["condition"], o.target["key"], o.target["after"]) for o in item.route.decisions],
                         [("budget-spent", d1.target["key"], None)])


class KeptFenceRoutes(KeptFence):
    def test_kept_fence_amend_elsewhere_integrated(self) -> None:
        """``kept_fence_amend_elsewhere_integrated`` (``cases_s3.py:127-130``): ``COORDINATE:kept-fence`` with
        ``{("kept-fence", "r1", "d1")}``: "the fence is still kept after an amendment elsewhere: a new decision naming
        d1", ``d1`` the principal's ``AMEND``, which integrates its plan change in one request (R120)."""

        self.keep_fence()
        d = self.kept()
        req, result, amend, *_ = self.principal(d, files={
            "plans/work.md": plan_text(self.BLOCK, objective="Adaptive solver, round 1.\n")})
        got = self.composed().admit(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.route(), "COORDINATE:kept-fence")
        after = self.kept()
        self.assertEqual((after.target["key"], after.target["after"]), (d.target["key"], amend["id"]))
        self.assertNotEqual(after.id, d.id)

    def test_p7_per_fence(self) -> None:
        """E15's P7 per fence (R85: "The kept-fence decision is keyed per fence: its target gains ``"fence": <n's entry
        digest>`` ... a second kept fence of the same item must not find the first's ``DECLINE``"): a kept fence is
        declined and re-dispatched; a new task integrates and is fenced again; a second ``REJECT`` keeps it: two
        fences, ``COORDINATE:kept-fence`` again, a different decision and a different ``fence`` key."""

        other = self.keep_fence()
        first = self.kept()
        got, *_ = l8b.principal_decline(self, first, other)
        self.assertEqual((got.decision, self.route()), ("ACCEPT", "re-dispatch"))
        self.task = self.issue_for(self.o)
        self.result, self.x = self.submission(self.task)
        self.assertEqual(self.admit(self.signed(self.task, [self.result])).decision, "ACCEPT")
        self.cand = self.result["target"]["candidate"]
        _, n2, _, _ = self.integrated(paused=True)
        again = self.incarnation()
        attention = self.fence_attention(n2)
        with self.assertRaises(PublicationWaiting):
            again.admit(self.decision_request(attention, "REJECT"))
        self.now += WAIT
        again.admit(self.decision_request(attention, "REJECT"))  # refused NOT_SETTLED; its entry settles n2 (R78)
        self.assertEqual(again.admit(self.decision_request(attention, "REJECT")).refused, ())
        self.assertEqual(len(self.fences()), 2)
        self.assertEqual(self.route(), "COORDINATE:kept-fence")
        second = self.kept()
        self.assertNotEqual(second.id, first.id)
        self.assertNotEqual(second.target["fence"], first.target["fence"])
        self.assertEqual(second.target["fence"], self.entries()[n2].digest)


# -- T14: the no-second-task trajectory (R86) ----------------------------------------------------------------------


class NoSecondTask(l7f.Reapply):
    """R86 (plan §4.8: "no second task while the AMEND's plan change is pending"; L6 closeout: "Untested at their real
    owners ... the Dispatcher's no-second-task trajectory"): L7f's ``Reapply`` up to a ``READY`` reapply coordination;
    the principal's one-request ``AMEND`` integrates under ``PAUSED`` and a takeover fences it as ``m``.
    ``fence_coordination_state`` (``reports.py:1417``), readiness and the Dispatcher's ``schedule.ready`` and
    ``issuable`` are read at each point (L9d-R10's table). "no" means absent from ``ready()``, so ``issuable`` has
    nothing to pass. Finding (L9d-R10, A9-G22's note): ``workflow.py``'s comment calls the pending branch
    "unreachable on ledgers Admission writes"; this run reaches it on an Admission-written ledger. "Neither
    integrated nor refused" stays unreachable, one request by C8 and R119 (disclosed, not tested)."""

    test_the_reapply_route_settles = None  # L7f's own test, run in its module

    def tasks(self) -> list:
        chain = read_chain(self.ledger, "demo")
        held = self.composed(set_ref=False).qualification(chain)
        return ready(chain, self.trees, held, ancestry=self.graph, parents=commit_parents(self.product))

    def fence_last(self) -> tuple:
        """A takeover fencing the last entry (the paused integration): ``(incarnation, m)``."""

        m = len(self.entries()) - 1
        other = self.composed(set_ref=False)
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_note())
        self.now += WAIT
        other.admit(self.human_note())
        body = self.entries()[m + 1].entry
        self.assertEqual(body["entry_kind"], "ABSORPTION")
        self.assertIsNotNone((body.get("absorption") or {}).get("fence"))
        return other, m

    def decide(self, other, attention: str, outcome: str) -> None:
        got = other.admit(self.fence_decision(attention, outcome))
        self.assertEqual(got.refused, (), got)

    def point(self, reapply) -> tuple:
        """(state, readiness or None when not derived, in ``ready()``, ``issuable`` of it)."""

        w = self.wf()
        state = Reports(w).fence_coordination_state(reapply)
        derived = reapply.id in {o.id for o in w.obligations}
        readiness = w.readiness(reapply) if derived else None
        tasks = [t for t in self.tasks() if t.obligation_id == reapply.id]
        return state, readiness, bool(tasks), bool(issuable(tasks, [])[0]) if tasks else None

    def trajectory(self):
        o = self.coordinate()
        req, *_ = self.principal(o)
        with PAUSED:
            n = self.composed().admit(req).position
        other, _ = self.fence_last()
        self.decide(other, Reports(self.wf()).fence_attention(n).id, "ACCEPT")
        (reapply,) = [c for c in self.wf().obligations if c.kind == "COORDINATE" and "reapply" in c.target]
        state, readiness, listed, passes = self.point(reapply)
        self.assertEqual((state, readiness.state, listed, passes), ((None, None), "READY", True, True),
                         "before the AMEND")
        req, result, amend, x, cand, issued = self.principal(reapply, files=self.amended("Re-applied."))
        with PAUSED:
            got = self.composed(set_ref=False).admit(req)
        self.assertEqual((got.decision, got.refused, self.section(got.position)["integrates"]), ("ACCEPT", (), x))
        m = got.position
        state, readiness, listed, passes = self.point(reapply)
        self.assertEqual((state, readiness, listed), (("answered", amend["id"]), None, False),
                         "AMEND integrated, publisher paused: not derived")
        other, fenced = self.fence_last()
        self.assertEqual(fenced, m)
        state, readiness, listed, passes = self.point(reapply)
        self.assertEqual((state, readiness.state, readiness.waiting_on, listed),
                         (("pending", amend["id"]), "WAITING", (f"awaiting the plan change of AMEND {amend['id']}",),
                          False), "m fenced, undecided")
        return reapply, amend, other, m

    def test_the_kept_fence_row(self) -> None:
        reapply, amend, other, m = self.trajectory()
        self.decide(other, Reports(self.wf()).fence_attention(m).id, "REJECT")
        state, readiness, listed, passes = self.point(reapply)
        self.assertEqual((state, readiness.state, listed, passes), ((None, amend["id"]), "READY", True, True),
                         "m's fence kept: the AMEND is dead, the coordination ready again")

    def test_the_fence_accept_row(self) -> None:
        """L9d-R10's fifth row (build-entry check 4): the fence-``ACCEPT`` variant on ``m`` stays ``pending`` through
        ``_fenced_change``'s re-application branch (R86: an ``AMEND`` "integrated and fenced with the fence not kept"
        is pending, "re-applied and pending" too), so still no second task."""

        reapply, amend, other, m = self.trajectory()
        self.decide(other, Reports(self.wf()).fence_attention(m).id, "ACCEPT")
        state, readiness, listed, passes = self.point(reapply)
        self.assertEqual((state, readiness.state, listed), (("pending", amend["id"]), "WAITING", False),
                         "m's fence ACCEPTed: its re-application pending")


if __name__ == "__main__":
    unittest.main()
