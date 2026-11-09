"""Gate-lift plan §4.9, L7f: the principal's candidate, its ``CONTRACT`` half (readings R118-R125, R127, R129; SD-179
to SD-181; the integration design I12 and I1).

The scenarios run the real ``Admission`` with a real ``Publisher`` over a scratch ledger and product repository below
TMPDIR (``test_gate_lift_l7f.Principal``), on a plan whose item has no contract, so that, once accepted, the plan
derives ``CONTRACT`` for its principal (catalogue §10.2: "an accepted item revision lacking a lint-clean contract").
The PEM reader is ``UNREADABLE`` until published (L3d's ``MemoryLedger``), so a result carrying a memory slot
``NONE``/``PEM_UNAVAILABLE`` states a route-1 uncertainty (case C). A revoked result and a freeze run at their
derivation owners on scenario ledgers. No real ledger, SSDS home or governed product repository is touched (F1).
Expected values come from the texts each test cites, never from the code under test or the design models.
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.content.git import commit_parents
from ssds.derivation import derive, transformation_of
from ssds.derivation.frames import frame_of
from ssds.dispatcher.requests import integration_due, integration_request
from ssds.ledger.read import read_chain, with_id

from . import test_gate_lift_l3c as l3c
from ._fixtures import record, sshsig
from ._scenario import content
from .test_gate_lift_l3c import PLAIN, PlanLedger
from .test_gate_lift_l3d import CAUSE, REVIEWER_SLOTS
from .test_gate_lift_l7f import CLAIMS, UNCERTAIN, Principal
from .test_lint import item_block, plan_text

#: an item whose part carries no contract: covered once accepted, it derives CONTRACT (§10.2)
NOCONTRACT = 'item = "work"\nkind = "DOCUMENT"\nobjective = { ref = "#item" }\naffected = ["records.md"]\n'
#: a contract whose write scope also holds a D3 unit: lint's DOMAIN and SCOPE findings (§11.3), repaired by an R1
#: tightening of the write scope to ``records.md`` (§13.4: ``write_scope`` tightens by subset)
LINTING = item_block(kind="DOCUMENT", write_scope='["records.md", "design.md"]', affected='["records.md"]',
                     o1_verifier='"REVIEW"', secondary="[]", dependencies="{}")


class ContractLedger(Principal):
    """``Principal`` on a plan whose item lacks a contract: the plan accepted, its ``CONTRACT`` obligation derived."""

    PLAN = plan_text(NOCONTRACT)

    def setUp(self) -> None:
        with mock.patch.object(l3c, "plan_text", lambda block: self.PLAN):
            PlanLedger.setUp(self)
        self.accept_plan()
        self.compose()
        self.o = self.contract()

    def contract(self):
        (o,) = [o for o in self.wf().obligations if o.kind == "CONTRACT"]
        self.assertEqual((o.holder, o.plan, o.target["item"]), ("PRINCIPAL", "plan.work", "plan.work.item"))
        return o

    def contracts(self) -> list:
        return [o for o in self.wf().obligations if o.kind == "CONTRACT"]

    def contracted(self, block: str = PLAIN, title: str = "# Work") -> dict[str, str]:
        text = self.text("plans/work.md")
        head, sep, _ = text.partition("```ssds-item\n")
        self.assertTrue(sep)
        return {"plans/work.md": (head + sep + block + "```\n").replace("# Work\n", title + "\n", 1)}

    def first(self, files=None, slots=UNCERTAIN, candidates=False, **kw):
        """The CONTRACT task's request with no decision."""

        req, result, _, x, cand, issued = self.principal(self.o, files=files or self.contracted(), slots=slots,
                                                         decision=None, candidates=candidates, **kw)
        return self.put(req), result, x, cand, issued

    def pending_x(self, candidates: bool = False):
        """Case C's first request: the result stating a route-1 uncertainty, admitted alone (with ``candidates``,
        records-only, R121's second step)."""

        got, result, x, cand, issued = self.first(candidates=candidates)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertIsNone(self.section()["integrates"])
        return result, x, cand, issued

    def ready(self) -> set[str]:
        """The obligations the Dispatcher would issue a task for now (``schedule.ready``: ``READY`` and agent-held)."""

        from ssds.dispatcher.schedule import ready

        chain = read_chain(self.ledger, "demo")
        held = self.composed(set_ref=False).qualification(chain)
        return {t.obligation_id for t in ready(chain, self.trees, held, ancestry=self.graph,
                                            parents=commit_parents(self.product))}

    def candidate_reading(self, o=None):
        return self.wf().contract_candidates.get((o or self.o).id)

    def review(self, x: str, uncertainty=None, outcome="PASS", extra_basis=()):
        """An independent reviewer's ``REVIEW(X)`` with its own result, covering ``X``'s outputs (§5.10 (b));
        ``memory_uncertainty`` as given (template 5, R28)."""

        s = derive(read_chain(self.ledger, "demo"), self.trees).s
        frame = frame_of(s, transformation_of(s, x))
        basis = [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)] + list(extra_basis)
        req, verdict, _ = self.reviewer_request(x, self.verdict(x, outcome, uncertainty=uncertainty, basis=basis),
                                                slots=REVIEWER_SLOTS)
        self.last_review = (self.put(req), verdict)
        return self.last_review

    def integrating(self, issued, cand):
        return integration_request(issued, cand, len(self.entries()) - 1, self.head())

    def assert_ready_again(self, o=None) -> None:
        """R124: "At an end other than integration or end 6, it is READY again", and its next task is admissible: a
        clean one-request CONTRACT integration (SD-179)."""

        o = o or self.o
        w = self.wf()
        self.assertIn(o.id, {c.id for c in w.obligations}, "the obligation is still derived")
        self.assertIsNone(w.contract_candidates[o.id].pending, "X has ended")
        self.assertEqual(w.readiness(o).state, "READY", w.readiness(o))
        self.assertIn(o.id, self.ready(), "dispatchable again")
        req, result, _, x, cand, _ = self.principal(o, files=self.contracted(title="# Work (next)"), slots=CLAIMS,
                                                    decision=None)
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.section()["integrates"], x)


# -- R118, R120, R121, R127: the one-request integration ---------------------------------------------------------------


class OneRequestContract(ContractLedger):
    """SD-179, C33 (i)(a): "a CONTRACT task's candidate, its result stating no unaccepted memory uncertainty,
    integrates in one request with its result, claiming nothing"."""

    def test_a_clean_contract_integrates_in_one_entry(self) -> None:
        """R118 (§13.6's write scope, the plan's units), R120, R121's third step; then "The CONTRACT obligation ends
        when its trigger stops holding" and R127: adding a contract changes the work key, so ``PLAN_ACCEPT`` is owed
        and the item is not issuable until it is accepted (§13.1, §13.4)."""

        req, result, _, x, cand, issued = self.principal(self.o, files=self.contracted(), slots=CLAIMS, decision=None)
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual((self.section()["integrates"], self.section()["admitted_commit"]), (x, cand))
        w = self.wf()
        self.assertEqual(w.s.integrated, {issued.envelope["task_id"]: got.position})
        self.assertEqual(w.conformance(result["id"]).contract[0].write_scope, ("plan.work",))
        self.assertNotIn(self.o.id, {o.id for o in w.obligations}, "CONTRACT ends: its trigger stops holding")
        self.assertEqual(self.contracts(), [])
        (accept,) = [o for o in w.obligations if o.kind == "PLAN_ACCEPT"]
        self.assertEqual(accept.target["items"], [{"unit": "plan.work.item", "rev": w.s.view.rev("plan.work.item")}])
        self.assertFalse(w.issuable("plan.work.item"), "R127: not issuable until accepted")
        self.assertEqual(w.s.plans.amendment_class("plan.work.item", self.o.target["rev"]), "R2")

    def test_a_result_caused_refusal_is_records_only_and_ends_x_at_once(self) -> None:
        """R121's second step on a ``CONTRACT`` (a ``slots_filled`` ``INCOMPLETE`` and its ``DISCREPANCY``; a
        ``BLOCKED`` outcome): records-only, nothing integrated, the result admitted and its iteration counted; "A
        CONTRACT X is R124's pending candidate. If R124 ends it at once, CONTRACT is ready again" (end 4)."""

        for slots, outcome, end in (({}, "COMPLETE", "4 conformance"),  # its DISCREPANCY, read first (I1 end 4)
                                    (CLAIMS, "BLOCKED", None)):
            with self.subTest(outcome=outcome):
                if outcome == "BLOCKED":
                    self.doCleanups()
                    self.setUp()
                req, result, _, x, cand, issued = self.principal(self.o, files=self.contracted(), slots=slots,
                                                                 decision=None, outcome=outcome)
                got = self.put(req)
                self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
                self.assertEqual((self.section()["integrates"], self.section()["admitted_commit"]),
                                 (None, self.section()["base_commit"]))
                reading = self.candidate_reading()
                self.assertEqual([e.result for e in reading.enactments], [result["id"]], "its iteration counts")
                self.assertIsNone(reading.pending)
                if end is not None:
                    self.assertEqual(reading.candidate_end[0], end)
                self.assert_ready_again()

    def test_a_contract_request_carrying_a_decision(self) -> None:
        """R119: "a CONTRACT-bound request that carries a COORDINATION_DECISION" is ``AUTH_WRITE_SCOPE``, the whole
        request (G13), with or without ``candidates``."""

        for candidates in (True, False):
            with self.subTest(candidates=candidates):
                req, result, *_ = self.principal(self.o, files=self.contracted(), slots=CLAIMS, decision="AMEND",
                                                 candidates=candidates)
                got = self.put(req)
                self.assertEqual(got.decision, "REJECT", got)
                self.assertIn("AUTH_WRITE_SCOPE", got.reasons)
                self.assertNotIn(result["id"], self.wf().s.records)

    def test_case_a_without_candidates_and_case_c(self) -> None:
        """R124 (re-check M7): identical request shapes without ``candidates``: a clean ``COMPLETE`` result stating no
        memory uncertainty (case A) is ``SCHEMA_UNSUPPORTED``, the whole request (SD-179 chose the one-request path;
        C33 (i)(b) was not chosen); one stating a route-1 uncertainty (case C) is admitted, its ``X`` pending, and
        ``CONTRACT`` waits "awaiting the integration of X" (no second task: ``schedule.issuable``)."""

        got, result, x, cand, issued = self.first(slots=CLAIMS)
        self.assertEqual((got.decision, got.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)), got)
        self.assertNotIn(result["id"], self.wf().s.records)
        got, result, x, cand, issued = self.first(slots=UNCERTAIN)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.wf()
        self.assertEqual(w.contract_candidates[self.o.id].pending.transformation, x)
        readiness = w.readiness(self.o)
        self.assertEqual(readiness.state, "WAITING")
        self.assertIn(f"awaiting the integration of {x}", readiness.waiting_on)
        self.assertNotIn(self.o.id, self.ready())


# -- R122, C34, R127, R129: lint, the Objective and the adverse plan acceptance ------------------------------------------


class LintRoute(ContractLedger):
    """R122: "A plan that fails is admitted as content ... but its changed items are not issuable" (§11.3);
    ``PLAN_ACCEPT``'s wait on lint removed, its brief carrying the findings, so the accepted triggers restore."""

    def integrate_contract(self, block: str, o=None) -> None:
        req, result, _, x, *_ = self.principal(o or self.o, files=self.contracted(block), slots=CLAIMS, decision=None)
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.section()["integrates"], x)

    def accept(self, outcome: str = "ACCEPTED") -> None:
        decision = self.by_human(self.plan_acceptance(outcome))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)

    def test_an_r2_change_leaving_a_finding_integrates_then_accepted_and_repaired(self) -> None:
        """Lint refuses nothing (R122): the R2 change integrates; its item is not issuable; ``PLAN_ACCEPT`` is owed
        and does not wait on lint, its brief listing the findings. ``ACCEPTED`` covers the item, which still fails
        lint, so ``CONTRACT`` is derived (§10.2); the principal's R1 tightening repair stays covered and makes the
        item issuable (R127: "An R1 tightening repair of an accepted contract stays covered, issuable and
        challengeable", §13.4)."""

        from .test_briefs import renderer

        self.integrate_contract(LINTING)
        w = self.wf()
        self.assertTrue(w.s.plans.item_lint("plan.work.item"))
        self.assertFalse(w.issuable("plan.work.item"))
        (accept,) = [o for o in w.obligations if o.kind == "PLAN_ACCEPT"]
        self.assertFalse([why for why in w.readiness(accept).waiting_on if why.startswith("lint")],
                         w.readiness(accept))
        brief = renderer(w).brief(accept)
        lint = dict(brief.sections)["Plan lint findings (§11.3: a failing item is not issuable)"]
        self.assertIn("DOMAIN on plan.work.item", lint)
        self.accept()
        (repair,) = self.contracts()
        self.assertEqual(self.wf().readiness(repair).state, "READY")
        self.integrate_contract(item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]',
                                           o1_verifier='"REVIEW"', secondary="[]", dependencies="{}"), repair)
        w = self.wf()
        self.assertEqual(w.s.plans.amendment_class("plan.work.item", repair.target["rev"]), "R1")
        self.assertIsNotNone(w.covered("plan.work.item"), "R1: still covered")
        self.assertTrue(w.issuable("plan.work.item"))
        self.assertEqual(self.contracts(), [])
        self.assertTrue(w.items.all, "the item obligation is derived")

    def test_a_rejected_plan_acceptance_waits_on_its_coordination(self) -> None:
        """R129, re-expressed by R138 (SD-183; R135, R137): after a ``REJECTED`` answer, ``PLAN_ACCEPT`` "is
        ``WAITING`` and names" the adverse plan-acceptance coordination, which is derived for the plan's principal; no
        judge is dispatched for the plan, the coordination is the principal's, and the item is not issuable."""

        self.integrate_contract(LINTING)
        self.accept("REJECTED")
        w = self.wf()
        (accept,) = [o for o in w.obligations if o.kind == "PLAN_ACCEPT"]
        (coordinate,) = [o for o in w.obligations if o.kind == "COORDINATE" and "rejection" in o.target]
        readiness = w.readiness(accept)
        self.assertEqual(readiness.state, "WAITING")
        self.assertTrue(readiness.waiting_on[0].startswith("an adverse plan acceptance"), readiness)
        self.assertIn(f"COORDINATE {coordinate.id}", readiness.waiting_on[0])
        self.assertIn("plan.work.item", readiness.waiting_on[0])
        self.assertEqual((coordinate.holder, coordinate.plan), ("PRINCIPAL", "plan.work"))
        self.assertEqual(sorted(self.ready() - {o.id for o in w.obligations if o.plan != "plan.work"}),
                         [coordinate.id], "nothing but the principal's coordination is dispatched for them")
        self.assertFalse(w.issuable("plan.work.item"))

    def test_a_plan_left_without_its_objective_is_unsupported(self) -> None:
        """C34's interim refusal (R122; R121's third step): a principal plan change after which ``o.plan`` has no
        single part headed Objective, or no longer parses as a plan, is ``SCHEMA_UNSUPPORTED``, the whole request."""

        text = self.contracted()["plans/work.md"]
        for files in ({"plans/work.md": text.replace("## Objective", "## Aim")},
                      {"plans/work.md": "\x00\x01 not a plan \xff\n"}):
            with self.subTest(files=next(iter(files.values()))[:20]):
                req, result, *_ = self.principal(self.o, files=files, slots=CLAIMS, decision=None)
                got = self.put(req)
                self.assertEqual(got.decision, "REJECT", got)
                self.assertIn("SCHEMA_UNSUPPORTED", got.reasons)
                self.assertIsNone(self.section()["integrates"])
                self.assertNotIn(result["id"], self.wf().s.records)


class RejectionReach(unittest.TestCase):
    """Codex K2, R129, re-expressed by R138: the wait (now on SD-183's coordination, R137) is read from the veto
    owner's reach and per-target relief (``judgment.py``, §5.10 (c)-(d); R130, R131), not only from an adverse answer
    to the exact target. On a scenario ledger whose plan another human (not the owner) accepted: a rejection, then an
    R1 tightening deriving a ``PLAN_ACCEPT`` on new revisions that no answer names, which the standing rejection still
    reaches; relief is per rejection (route 3: its own author's later passing judgment on the target), so with two
    rejecters one relief leaves the other standing."""

    def flow(self):
        from ._scenario import HUMAN_B, Scenario
        from .test_lint import FILES, MANIFEST
        from .test_routes import Flow

        f = Flow.__new__(Flow)
        f.sc = Scenario(MANIFEST, {**FILES, "plans/work.md": plan_text(PLAIN)})
        self.answer(f, HUMAN_B, "ACCEPTED")
        return f

    @staticmethod
    def answer(f, actor: str, outcome: str) -> None:
        from ._scenario import attested, judgment

        sc = f.sc
        objective, item = sc.rev("plan.work.objective"), sc.rev("plan.work.item")
        sc.admit(*attested(judgment(
            "PLAN_ACCEPTANCE", {"units": ["plan.work"]}, outcome, actor=actor,
            basis=[content("plan.work.objective", objective), content("plan.work.item", item, "PLAN_CONTROL")],
            fields={"objective": {"unit": "plan.work.objective", "rev": objective},
                    "items": [{"unit": "plan.work.item", "rev": item}]})))

    @staticmethod
    def waits(f) -> list[tuple[str, bool]]:
        """Each ``PLAN_ACCEPT`` waiting on an adverse plan-acceptance coordination (R137), with whether it is
        unanswered."""

        from ssds.derivation import Workflow

        w = Workflow(f.sc.derive())
        return [(o.id, w.answer(o) is None) for o in w.obligations if o.kind == "PLAN_ACCEPT"
                for why in w.readiness(o).waiting_on
                if why.startswith("an adverse plan acceptance") and "COORDINATE" in why]

    def tighten(self, f) -> None:
        f.sc.absorb({"plans/work.md": plan_text(PLAIN).replace("budget = 3", "budget = 2")})

    def test_a_tightening_after_a_rejection_still_waits(self) -> None:
        from ._scenario import HUMAN

        f = self.flow()
        self.answer(f, HUMAN, "REJECTED")
        self.assertTrue(self.waits(f))
        self.tighten(f)
        waits = self.waits(f)
        self.assertTrue(waits, "the rejection still reaches the tightened revision")
        self.assertTrue(all(unanswered for _, unanswered in waits), "no answer names its new target")
        self.answer(f, HUMAN, "ACCEPTED")  # the rejecter's own passing judgment relieves it (route 3)
        self.assertEqual(self.waits(f), [])
        f.sc.absorb({"plans/work.md": plan_text(PLAIN, prose="Make the solver adaptive, again.\n")})  # R2
        from ssds.derivation import Workflow

        w = Workflow(f.sc.derive())
        self.assertTrue([o for o in w.obligations if o.kind == "PLAN_ACCEPT" and w.answer(o) is None],
                        "a new, unanswered PLAN_ACCEPT the relieved rejection still reaches")
        self.assertEqual(self.waits(f), [], "an R2 change outside the meet: no wait, though no answer names the new "
                                            "target")

    def test_partial_relief(self) -> None:
        from ._scenario import HUMAN, OWNER

        f = self.flow()
        self.answer(f, HUMAN, "REJECTED")
        self.answer(f, OWNER, "REJECTED")
        self.tighten(f)
        self.answer(f, HUMAN, "ACCEPTED")  # relieves HUMAN's rejection only
        self.assertTrue(self.waits(f), "OWNER's rejection stands, unrelieved")
        self.answer(f, OWNER, "ACCEPTED")
        self.assertEqual(self.waits(f), [], "both relieved")


# -- R123-R125: case C's reviewed two-request path and its ends -----------------------------------------------------------


class CaseC(ContractLedger):
    """SD-181, C33 (iii)(a): "a CONTRACT result stating a route-1 memory uncertainty takes the reviewed two-request
    path: the result admitted alone, REVIEW(X) carrying memory_uncertainty (template 5), then the Dispatcher's
    integrating request, with a pending reading"."""

    def test_end_to_end_both_first_request_shapes(self) -> None:
        """R124's "on case C's path (a route-1 uncertainty), the first request may carry candidates or not"; N4: the
        route-1 uncertainty result's conformance is clean; R123: ``REVIEW(X)`` derived; Admission refuses the
        integrating request before the review and after a review missing ``memory_uncertainty`` (R125, M5); R125:
        ``integration_due`` true and ``integration_request`` with ``claims: []`` integrates ``X``; ``CONTRACT``
        then ends and ``PLAN_ACCEPT`` is owed (R127)."""

        for candidates in (True, False):
            with self.subTest(candidates=candidates):
                if not candidates:
                    self.doCleanups()
                    self.setUp()
                result, x, cand, issued = self.pending_x(candidates)
                w = self.wf()
                c = w.conformance(result["id"])
                self.assertEqual((c.clean, c.route, c.uncertainty), (True, 1, (self.o.id, CAUSE)))
                (review,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}]
                self.assertIn("review", integration_due(w, x).unmet)
                req = self.integrating(issued, cand)
                self.assertEqual(req["claims"], [], "R125: a CONTRACT-bound producer claims nothing")
                got = self.put(req)
                self.assertEqual((got.decision, got.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)), got)
                got, verdict = self.review(x)  # no memory_uncertainty: template 5 refuses it
                self.assertEqual(dict(got.refused).get(verdict["id"]), ("CONFORMANCE_RESULT",), got)
                got = self.put(self.integrating(issued, cand))
                self.assertEqual(got.decision, "REJECT", got)
                self.assertEqual(self.wf().s.integrated, {})
                got, verdict = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})
                self.assertEqual(got.refused, (), got)
                due = integration_due(self.wf(), x)
                self.assertEqual((due.unmet, due.obligation), ((), self.o.id), due)
                got = self.put(self.integrating(issued, cand))
                self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
                self.assertEqual(self.section()["integrates"], x)
                w = self.wf()
                self.assertEqual(w.s.integrated, {issued.envelope["task_id"]: got.position})
                self.assertEqual(self.contracts(), [], "the trigger stops holding")
                self.assertTrue([o for o in w.obligations if o.kind == "PLAN_ACCEPT"], "R127")

    def test_a_wrong_memory_uncertainty_refuses_the_review(self) -> None:
        """Template 5 (R28): a passing review carrying another cause is refused, so the integrating request stays
        refused (R125: "review_codes and template 5 are read as for an item")."""

        result, x, cand, issued = self.pending_x()
        got, verdict = self.review(x, uncertainty={"obligation": self.o.id, "cause": "UNPARSEABLE"})
        self.assertEqual(dict(got.refused).get(verdict["id"]), ("CONFORMANCE_RESULT",), got)
        got = self.put(self.integrating(issued, cand))
        self.assertEqual((got.decision, got.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)), got)

    def test_the_obligation_waits_while_x_is_pending(self) -> None:
        """R124's readiness: "while its X is pending, the CONTRACT obligation waits 'awaiting the integration of
        X', so no second CONTRACT task is issued"."""

        result, x, cand, issued = self.pending_x()
        w = self.wf()
        self.assertEqual(w.readiness(self.o).waiting_on, (f"awaiting the integration of {x}",))
        self.assertNotIn(self.o.id, self.ready())


class Ends(ContractLedger):
    """R124's ends of a pending ``CONTRACT`` ``X`` (SD-181 read through I1): each makes ``CONTRACT`` ``READY`` with its
    next task admissible; a request racing an end is refused at step 7, without integrating (R125, N8)."""

    def race(self, issued, cand) -> None:
        got = self.put(self.integrating(issued, cand), set_ref=False)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertNotIn(cand, [self.state().h.integrations[n].transformation
                                for n in self.state().h.integrations])
        self.assertEqual(self.state().integrated, {})

    def reviewed(self, extra_basis=(), files=None, **kw):
        got, result, x, cand, issued = self.first(files=files, **kw)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        got, _ = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE}, extra_basis=extra_basis)
        self.assertEqual(got.refused, (), got)
        self.assertEqual(integration_due(self.wf(), x).unmet, ())
        return result, x, cand, issued

    def test_end_5_out_of_the_plans_units(self) -> None:
        """"end 5, out of scope, here meaning outside the plan's units": a pending candidate writing ``records.md``
        ends at once."""

        got, result, x, cand, issued = self.first(files={**self.contracted(), "records.md": "# Records\nOut.\n"})
        self.assertEqual(got.decision, "ACCEPT", got)
        self.assertEqual(self.candidate_reading().candidate_end[0], "5 out of scope")
        self.assert_ready_again()

    def test_end_3a_a_conflict_at_the_head(self) -> None:
        """"its merge conflicts at the head": I1 end 3a in full (a latch); the racing integrating request is
        refused."""

        result, x, cand, issued = self.reviewed(files=self.contracted(title="# Work (ours)"))
        self.foreign({"plans/work.md": self.text("plans/work.md").replace("# Work\n", "# Work (theirs)\n", 1)})
        self.put(self.human_note(), set_ref=False)  # the procedure absorbs the foreign push
        self.assertEqual(self.candidate_reading().candidate_end[0], "3a no frame (conflict)")
        self.race(issued, cand)

    def test_end_3a_then_ready(self) -> None:
        self.first(files=self.contracted(title="# Work (ours)"))
        self.foreign({"plans/work.md": self.text("plans/work.md").replace("# Work\n", "# Work (theirs)\n", 1)})
        self.put(self.human_note(), set_ref=False)
        self.assertEqual(self.candidate_reading().candidate_end[0], "3a no frame (conflict)")
        self.assert_ready_again()

    def test_end_3_an_own_unit_move(self) -> None:
        """End 3 (I2): the head changed a unit of ``Δ(X)`` without a conflict (the plan composite's title line)."""

        self.first()
        self.foreign({"plans/work.md": self.text("plans/work.md").replace("# Work\n", "# Work (theirs)\n", 1)})
        self.put(self.human_note(), set_ref=False)
        self.assertEqual(self.candidate_reading().candidate_end[0], "3 own-unit move")
        self.assert_ready_again()

    def test_end_4_a_standing_adverse_review(self) -> None:
        """End 4: "a standing adverse REVIEW(X)"."""

        result, x, cand, issued = self.pending_x()
        got, _ = self.review(x, outcome="NO_PASS")
        self.assertEqual(got.decision, "ACCEPT", got)
        self.assertEqual(self.candidate_reading().candidate_end[0], "4 adverse review")
        self.race(issued, cand)
        self.assert_ready_again()

    def test_end_2_a_merit_refusal(self) -> None:
        """End 2: "F35's admitted merit refusal": an integrating request refused on its merits names ``X``
        (``integrates``), which ends it (step 8's ``REGRESSION``, forced at its owner)."""

        result, x, cand, issued = self.reviewed()
        with mock.patch("ssds.admission.engine.step8_codes", return_value={"REGRESSION"}):
            got = self.put(self.integrating(issued, cand))
        self.assertEqual((got.decision, got.reasons), ("REJECT", ("REGRESSION",)), got)
        self.assertEqual(self.section()["integrates"], x, "a merit REJECT names X (F35)")
        self.assertIsNone(self.candidate_reading().pending)
        self.assert_ready_again()

    def test_end_8_unbindable(self) -> None:
        """End 8: "the producing task's envelope no longer verifies under an issue key in force" (its key retired):
        no integrating request bound to it can authenticate."""

        from ssds.dispatcher.issue import Issuer

        result, x, cand, issued = self.reviewed()
        old = self.issuer
        self.issuer = self.issuer_at("successor")
        self.key_lifecycle("REGISTER", self.issuer.trust_root())
        self.key_lifecycle("RETIRE", old.trust_root())
        self.assertIsInstance(self.issuer, Issuer)
        self.assertEqual(self.candidate_reading().candidate_end[0], "8 unbindable")
        self.race(issued, cand)
        self.assert_ready_again()

    def test_staleness_of_the_result(self) -> None:
        """R124's staleness (a reading): "For an item, I1 restores by REVALIDATE ... a stale result basis. §10.3
        limits REVALIDATE to 'an item obligation's review or task result'. So for a CONTRACT X these are ends"."""

        result, x, cand, issued = self.reviewed(basis=[content("design", self.state().view.rev("design"))])
        self.assertIsNotNone(self.candidate_reading().pending)
        self.foreign({"design.md": "# Design\nmoved\n"})
        self.put(self.human_note(), set_ref=False)
        self.assertTrue(self.candidate_reading().candidate_end[0].startswith("4 result stale"))
        self.race(issued, cand)  # only R125's pending reading refuses it now (same-family P9b)
        self.assert_ready_again()

    def test_a_state_incomplete_concerning_the_result(self) -> None:
        """R124's staleness: "any state-dependent INCOMPLETE that concerns the result" no listed wait restores is an
        end for a CONTRACT X: the reader recovers (a publication, R13), so the result's ``NONE``/``PEM_UNAVAILABLE``
        slot is no longer corroborated (template 4, §16.11 (g)); the racing request is refused."""

        result, x, cand, issued = self.reviewed()
        self.publish()
        end = self.candidate_reading().candidate_end
        self.assertIsNotNone(end)
        self.assertTrue(end[0].startswith("4 state INCOMPLETE concerning the result"), end)
        self.race(issued, cand)
        self.assert_ready_again()

    def test_a_revoked_review_ends_x(self) -> None:
        """Codex K1, R124: "a passing REVIEW(X) that stops being current" read through the judgment status owner: an
        upheld challenge revokes the passing review, so ``X`` ends (a latch), ``CONTRACT`` is ``READY``, the ended
        candidate's ``REVIEW(X)`` is no longer derived, and the racing integrating request is refused. While the
        challenge is open (its adjudication pending) ``X`` stays pending: a wait. No principal ``REVALIDATE``."""

        result, x, cand, issued = self.reviewed()
        _, review = self.last_review
        challenge = record("CHALLENGE", target={"record": review["id"]}, actor=self.human(),
                           fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"})
        got = self.by_human(challenge)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertIsNotNone(self.candidate_reading().pending, "a pending adjudication waits")
        adjudication = record("ADJUDICATION", target={"record": challenge["id"]}, outcome="UPHELD", actor=self.human())
        attest = record("NON_AUTHORSHIP_ATTESTATION", target={"record": adjudication["id"]}, outcome="NOT_AUTHOR",
                        actor=self.human())
        got = self.by_human(adjudication, attest)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.wf()
        self.assertEqual(w.s.status1(review["id"]), "REVOKED")
        end = self.candidate_reading().candidate_end
        self.assertIsNotNone(end, "a revoked passing review ends X (else it strands, Codex K1)")
        self.assertTrue(end[0].startswith("4 review lost"), end)
        self.assertFalse([o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}],
                         "the ended candidate's review is suppressed")
        self.assertFalse([o for o in w.obligations if o.kind == "REVALIDATE"], "no principal REVALIDATE")
        self.race(issued, cand)
        self.assert_ready_again()

    def test_a_re_submission_after_end_8(self) -> None:
        """Same-family B1 (P6): end 8 reads the envelope of ``X``'s first submitter, the task an integrating request
        must be bound to (``s.enactment(x)``; §11.5 (3)). A later task re-submitting the identical ``X`` (route 1, no
        ``candidates``) after the first task's key retired cannot revive it: ``X`` stays ended, ``CONTRACT`` ready."""

        got, result, x, cand, issued = self.first()
        old = self.issuer
        self.issuer = self.issuer_at("successor")
        self.key_lifecycle("REGISTER", self.issuer.trust_root())
        self.key_lifecycle("RETIRE", old.trust_root())
        self.assertEqual(self.candidate_reading().candidate_end[0], "8 unbindable")
        req, result2, _, x2, cand2, issued2 = self.principal(self.o, cand=cand, base=result["target"]["base"],
                                                             slots=UNCERTAIN, decision=None, candidates=False)
        self.assertEqual(x2, x)
        got = self.put(req, set_ref=False)
        self.assertEqual(got.decision, "ACCEPT", got)
        reading = self.candidate_reading()
        self.assertIsNone(reading.pending, "the re-submission is not X's enactment: still unbindable")
        self.assertEqual(reading.candidate_end[0], "8 unbindable")
        self.assertEqual(self.wf().readiness(self.o).state, "READY")

    def test_staleness_of_the_review(self) -> None:
        """R124: "and so is a passing REVIEW(X) that stops being current"."""

        result, x, cand, issued = self.reviewed(extra_basis=[content("numerics",
                                                                     self.state().view.rev("numerics"))])
        self.foreign({"numerics.md": "# Numerics\nmoved\n"})
        self.put(self.human_note(), set_ref=False)
        self.assertTrue(self.candidate_reading().candidate_end[0].startswith("4 review lost"))
        self.race(issued, cand)
        self.assert_ready_again()

    def test_end_6_the_trigger_stops_holding(self) -> None:
        """End 6: "The (item, rev)-keyed obligation is no longer derived, and the old obligation is gone, not
        ready" (M5); its successor, keyed on the new revision, is the applicable route; a racing request is
        refused."""

        result, x, cand, issued = self.reviewed()
        text = self.text("plans/work.md")
        self.foreign({"plans/work.md": text.replace("Make the solver adaptive.", "Make the solver adaptive, twice.")})
        self.put(self.human_note(), set_ref=False)
        w = self.wf()
        self.assertNotIn(self.o.id, {o.id for o in w.obligations}, "the old obligation is gone")
        self.race(issued, cand)


class ReviewScope(ContractLedger):
    """R123: "A pending CONTRACT X keeps REVIEW(X)" and "None for an ended CONTRACT X, as R47 does for items"."""

    def test_pending_keeps_it_ended_has_none(self) -> None:
        got, result, x, cand, issued = self.first()
        w = self.wf()
        self.assertTrue([o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}])
        got, result, y, *_ = self.first(files={**self.contracted(title="# Work (2)"), "records.md": "# Out\n"})
        self.assertEqual(self.candidate_reading().candidate_end[0], "5 out of scope")
        w = self.wf()
        self.assertFalse([o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": y}],
                         "ended: no REVIEW(X) (R47's analogue)")


# -- at their derivation owners: a revoked result and a freeze ------------------------------------------------------------


class AtTheOwner(unittest.TestCase):
    """R124's revoked-result end (re-check N12: "revoked by an upheld challenge ... as items.py:596-601 holds for
    items") and R123's freeze wait for a pending ``CONTRACT`` ``X``'s ``REVIEW(X)`` (I1's freeze wait, C19), on
    scenario ledgers: the principal's result bound to the ``CONTRACT`` obligation (its binding naming the system
    contract, as an envelope's does)."""

    def flow(self, files=None, manifest=None):
        from ssds.ledger.read import transformation_id

        from ._fixtures import tree
        from ._scenario import Scenario, agent, fresh
        from .test_gate_lift_l4e import Reattesting
        from .test_lint import FILES, MANIFEST

        f = Reattesting.__new__(Reattesting)
        f.sc = Scenario(MANIFEST, {**FILES, "plans/work.md": plan_text(NOCONTRACT)})
        f.counter = 0
        f.accept_plan()
        (o,) = [o for o in f.w().obligations if o.kind == "CONTRACT"]
        base = f.sc.head
        cand = f.sc.add_tree(tree(dict(f.sc.files, **(files or {"plans/work.md": plan_text(PLAIN)})),
                                  manifest or MANIFEST))
        x = transformation_id(base, cand)
        result = record("TASK_RESULT", target={"task": "t-contract", "candidate": cand, "transformation": x,
                                               "base": base}, outcome="COMPLETE", actor=agent("principal"),
                        actor_class="AGENT", frame={"transformation": x}, fields={"slots": dict(CLAIMS)})
        result["binding"] = dict(fresh(agent("principal"), "t-contract"), obligation=o.id, role="PRINCIPAL",
                                 item={"system": "CONTRACT", "version": "ssds-rules/1"})
        result = with_id(result)
        f.sc.admit(result)
        return f, o, x, result

    def test_a_pending_contract_xs_review_takes_the_freeze_wait(self) -> None:
        """R123: a pending ``CONTRACT`` ``X`` derives ``REVIEW(X)``, whose readiness "takes I1's freeze wait (C19)":
        a blocking challenge on the plan subject, whose membership ``Δ_Σ(X)`` grows, freezes the frame; ``X`` stays
        pending and its review waits on the adjudication."""

        from ._scenario import challenge
        from .test_lint import MANIFEST

        grown = MANIFEST + '    [[unit]]\n    id = "plan.work.two"\n    part_of = "plan.work"\n    subject = false\n' \
            '    scope = [{ file = "plans/work.md", heading = ["Item two"] }]\n'
        f, o, x, result = self.flow(manifest=grown, files={
            "plans/work.md": plan_text(PLAIN) + "\n## Item two\n\nA second item, to be contracted.\n"})
        self.assertIsNotNone(f.w().contract_candidates[o.id].pending)
        f.sc.admit(challenge(f.sc.triple("plan.work")))
        w = f.w()
        self.assertEqual(w.contract_candidates[o.id].pending.transformation, x, "a freeze waits (I1, C19)")
        (review,) = [r for r in w.obligations if r.kind == "REVIEW" and r.target == {"transformation": x}]
        readiness = w.readiness(review)
        self.assertEqual(readiness.state, "WAITING")
        self.assertTrue(any(why.startswith("ADJUDICATE(c)") for why in readiness.waiting_on), readiness)

    def test_a_revoked_result_ends_x(self) -> None:
        from ._scenario import adjudication, attested, challenge

        f, o, x, result = self.flow()
        reading = f.w().contract_candidates[o.id]
        self.assertEqual(reading.pending.transformation, x)
        c = challenge({"record": result["id"]})
        f.sc.admit(c)
        self.assertIsNone(f.w().contract_candidates[o.id].candidate_end, "an open challenge waits")
        f.sc.admit(*attested(adjudication(c["id"], "UPHELD")))
        w = f.w()
        self.assertEqual(w.contract_candidates[o.id].candidate_end[0], "4 current result revoked")
        self.assertEqual(w.readiness(o).state, "READY")


if __name__ == "__main__":
    unittest.main()
