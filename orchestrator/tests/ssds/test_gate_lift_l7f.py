"""Gate-lift plan §4.9, L7f: the principal's candidate, its ``AMEND`` half (readings R118-R121, R126, R128; the
integration design I12 at revision 16; SD-179 to SD-181).

Every scenario runs the real ``Admission`` over a scratch ledger and a scratch product repository below TMPDIR: L3d's
``MemoryLedger`` (L3c's ``PlanLedger`` with a PEM subject whose reader is ``UNREADABLE`` until published), composed
with a real ``Publisher`` over the scratch repository's integration ref, the ledger repository's graph and the
product's parent reader, as an explicit scratch composition does (R109). The principal's ``COORDINATE(plan)`` is the
record-keyed decision an out-of-item ``NO_PASS`` derives (L3d's ``PrincipalDecision``), every record admitted by
Admission itself. No ``gated`` seam is used. No real ledger, SSDS home or governed product repository is touched (F1).
Expected values come from the texts each test cites (the readings, catalogue §8.3, §11.3, §13.6, §15.5, Manual
§16.11 (g), SD-179 to SD-181), never from the code under test or the design models.

The ``CONTRACT`` half (R122-R125, R127, R129) is ``test_gate_lift_l7f_contract``.
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.admission.engine import Admission, gated, integration_codes
from ssds.admission.publish import Publisher
from ssds.admission.request import PublicationWaiting, request_message
from ssds.content import ancestry as graph_of
from ssds.content.git import commit_parents
from ssds.core.api.v1 import canonical_json
from ssds.derivation import Workflow, derive, icommit_spec, publication_effect, transformation_of
from ssds.derivation.conformance import Conformance
from ssds.derivation.reports import Reports
from ssds.derivation.workflow import make
from ssds.ledger.read import read_chain, transformation_id, with_id

from ._fixtures import commit, git, init_repo, record, sshsig
from .test_admission_requests import finding
from .test_gate_lift_l3c import REF
from .test_gate_lift_l3d import CAUSE, FINDING_OUT, ITEM_SLOTS, NONE, MemoryLedger, standing
from .test_gate_lift_l7d import INTEGRATION_REF

CLAIMS = {"claims": [{"claim": REF}]}
#: a principal's result stating a memory uncertainty: a memory slot ``NONE``/``PEM_UNAVAILABLE`` while the reader is
#: ``UNREADABLE`` (Manual §16.11 (g); template 4 corroborates it)
UNCERTAIN = {**CLAIMS, "pem_activation": NONE}


class Principal(MemoryLedger):
    """``MemoryLedger`` (an accepted plan ``plan.work``, its item obligation) with a publisher composition, and the
    principal's requests: a result bound to its task submitting a candidate on the head, with its decision."""

    def setUp(self) -> None:
        super().setUp()
        self.compose()

    def compose(self) -> None:
        self.governed = init_repo(self.root / "governed")
        self.ledger = self.home.ledger_repository("demo")
        self.graph = graph_of(self.ledger)
        self.now = 0.0
        self.notes = 0

    # -- the composition (R109: an explicit scratch composition) ---------------------------------------------------

    def composed(self, set_ref: bool = True) -> Admission:
        if set_ref:
            git(self.product, "update-ref", INTEGRATION_REF, self.head())
        return Admission(self.home, "demo", self.trees, ancestry=self.graph, parents=commit_parents(self.product),
                         publisher=Publisher(self.product, INTEGRATION_REF, governed_product=self.governed,
                                             clock=lambda: self.now))

    def put(self, request, set_ref: bool = True):
        return self.composed(set_ref).admit(request)

    def ref(self) -> str:
        return git(self.product, "rev-parse", INTEGRATION_REF)

    def state(self):
        return derive(read_chain(self.ledger, "demo"), self.trees, ancestry=self.graph,
                      parents=commit_parents(self.product)).s

    def wf(self) -> Workflow:
        return Workflow(derive(read_chain(self.ledger, "demo"), self.trees, ancestry=self.graph,
                               parents=commit_parents(self.product)))

    def section(self, position: int = -1) -> dict:
        return self.entries()[position].entry["admission"]

    # -- the product -------------------------------------------------------------------------------------------------

    def text(self, path: str, at: str | None = None) -> str:
        return git(self.product, "show", f"{at or self.head()}:{path}") + "\n"

    def candidate_on(self, base: str, files: dict[str, str]) -> str:
        self.branches += 1
        git(self.product, "checkout", "-q", "-b", f"principal-{self.branches}", base)
        for path, text in files.items():
            (self.product / path).parent.mkdir(parents=True, exist_ok=True)
            (self.product / path).write_text(text)
        cand = commit(self.product, f"principal candidate {self.branches}")
        git(self.product, "checkout", "-q", "-")
        return cand

    def foreign(self, files: dict[str, str]) -> str:
        """A foreign push on the head, left for the publisher's procedure to absorb (§22.3: anything else -> an
        absorption of L)."""

        moved = self.candidate_on(self.head(), files)
        git(self.product, "update-ref", INTEGRATION_REF, moved)
        return moved

    def amended(self, line: str = "Amended.") -> dict[str, str]:
        return {"plans/work.md": self.text("plans/work.md") + f"\n{line}\n"}

    def budget(self, budget: int) -> dict[str, str]:
        """An R1 tightening of the item's budget (§13.4: it keeps the item's work key, so its coordination stays)."""

        text = self.text("plans/work.md")
        self.assertIn("budget = 3\n", text)
        return {"plans/work.md": text.replace("budget = 3\n", f"budget = {budget}\n")}

    def conflicting(self) -> dict[str, str]:
        """A foreign R1 tightening of the same line the principal's change rewrites: the merge conflicts at the head
        (§7.4), while the item keeps its work key and the coordination stays derived."""

        self.foreign(self.budget(2))
        return self.budget(1)

    # -- the principal's coordination and its requests ----------------------------------------------------------------

    def coordinate(self):
        """L3d's ``PrincipalDecision``: an out-of-item ``NO_PASS`` finding derives the plan's record-keyed
        ``COORDINATE(plan)`` for its principal (§15.5; RR-8)."""

        result, x = self.submitted(ITEM_SLOTS)
        self.item_candidate = result["target"]["candidate"]
        req, _, _ = self.reviewer_request(x, self.verdict(x, "NO_PASS"),
                                          slots={"claims": [{"claim": REF}], "findings": FINDING_OUT})
        self.assertEqual(self.admit(req).decision, "ACCEPT")
        (o,) = [o for o in self.w().obligations if o.kind == "COORDINATE"]
        self.assertEqual((o.holder, o.plan), ("PRINCIPAL", "plan.work"))
        return o

    def principal(self, o, files=None, slots=CLAIMS, outcome="COMPLETE", decision="AMEND", candidates=True,
                  basis=(), decision_basis=(), extra=(), base=None, cand=None, issued=None):
        """(request, result, decision record or None, x, candidate, envelope): the principal's task for ``o`` ending
        with its result submitting a candidate on ``base`` (default the head), with ``decision`` naming ``o`` and
        ``candidates: [C]`` (§15.5: "in the same coordination request"), each optional."""

        issued = issued or self.issue_for(o)
        base = base or self.head()
        cand = cand or self.candidate_on(base, files if files is not None else self.amended())
        x = transformation_id(base, cand)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand,
                                                         "base": base, "transformation": x},
                                  outcome=outcome, frame={"transformation": x}, fields={"slots": dict(slots)},
                                  basis=list(basis)), issued)
        records = [result]
        dec = None
        if decision is not None:
            dec = self.bind(record("COORDINATION_DECISION", target={"records": [o.id]}, outcome=decision,
                                   fields={"tasks": []}, basis=list(decision_basis)), issued)
            records.append(dec)
        records += [self.bind(e, issued) for e in extra]
        req = self.signed(issued, records, extra={"candidates": [cand]} if candidates else None)
        return req, result, dec, x, cand, issued

    def report(self) -> dict:
        """A never-lost record the principal's request carries (§8.3 step 6: salvaged on a rejection)."""

        self.notes += 1
        return record("FINDING", target={"units": ["records"]}, outcome=None,
                      fields=finding(note=f"l7f {self.notes}")["fields"])

    def human_note(self) -> dict:
        """A human's signed records-only request at the head (the procedure absorbs a foreign push before it)."""

        req = self.request([self.report() | {"actor": self.human()}], base_position=len(self.entries()) - 1)
        req["records"] = [with_id({k: v for k, v in r.items() if k != "id"}) for r in req["records"]]
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def key_lifecycle(self, action: str, key: dict) -> int:
        rec = record("KEY_LIFECYCLE", target=None, actor=self.human(), fields={"action": action, "key": key})
        admission = self.composed()
        return admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), self.head())

    def assert_records_only(self, decision, result, amend) -> None:
        """R121's second step: ``ACCEPT``, ``admitted_commit = base_commit``, ``integrates`` null, no ``C_n``; the
        ``AMEND`` refused alone with its bytes kept (R31, R128); the result admitted."""

        section = self.section()
        self.assertEqual(decision.decision, "ACCEPT", decision)
        self.assertEqual((section["integrates"], section["admitted_commit"]), (None, section["base_commit"]))
        self.assertIn(result["id"], decision.admitted)
        refusal = next(r for r in section["refused"] if r["record_id"] == amend["id"])
        self.assertEqual(refusal["reasons"], ["CONFORMANCE_RESULT"])
        self.assertEqual(refusal.get("object"), amend["id"], "R128: its bytes kept, named by refused[].object")
        stored = self.entries()[-1].objects[amend["id"]]
        self.assertEqual(stored, canonical_json({k: v for k, v in amend.items() if k != "id"}))
        s = self.state()
        self.assertEqual(s.integrated, {}, "nothing integrates")
        self.assertIn(result["id"], s.records, "the result is admitted: its iteration counts")
        self.assertNotIn(amend["id"], s.records)
        n = self.entries()[-1].position
        self.assertIsNone(publication_effect(s.h, n), "a records-only entry has no publication effect")
        self.assertIsNone(s.h.rebased(result["target"]["transformation"], s.n), "no X' is read back")


# -- R120-R121: the one-request integration -----------------------------------------------------------------------------


class OneRequest(Principal):
    """I12: "the request carries the COORDINATION_DECISION AMEND, the same task's TASK_RESULT submitting X, and
    candidates: [C], with claims: []. Admission checks binding and role, and C8 ... integrates Y by I5, I6, I8 and
    I9"; R120's pre-trial; E31: the coordination settles."""

    def setUp(self) -> None:
        super().setUp()
        self.o = self.coordinate()

    def test_an_amend_with_its_plan_change_integrates_in_one_entry(self) -> None:
        """R120, R121's third step and I5's unmoved branch (``C_n = C``, ``Y = X``): one entry admits the result and
        the ``AMEND`` and integrates ``X``; ``X`` read back from that entry (R97); published (§22.3); the
        record-keyed coordination is answered by the ``AMEND`` (§15.5; ``Items.counts_for``). Flips L3d's
        ``PrincipalDecision`` (C8's admitted case, unreachable before L7f)."""

        b = self.head()
        req, result, amend, x, cand, issued = self.principal(self.o)
        decision = self.put(req)
        self.assertEqual((decision.decision, decision.reasons, decision.refused), ("ACCEPT", (), ()), decision)
        self.assertEqual(set(decision.admitted), {result["id"], amend["id"]})
        section = self.section()
        self.assertEqual((section["base_commit"], section["admitted_commit"], section["integrates"]), (b, cand, x))
        s = self.state()
        self.assertEqual(s.integrated, {issued.envelope["task_id"]: decision.position})
        self.assertEqual(self.ref(), cand, "§22.3: compare-and-swap B_n -> C_n")
        w = self.wf()
        self.assertEqual(w.conformance(result["id"]).contract[0].write_scope, ("plan.work",),
                         "R118: §13.6's write scope, the plan's units")
        self.assertNotIn(self.o.id, {o.id for o in w.obligations}, "the coordination is answered by its AMEND")

    def test_the_merge_branch(self) -> None:
        """I5's merge branch on the one-request path: a foreign change at the head is absorbed by the procedure
        (§22.3), and ``Y = X'_{B_n}`` with ``rebases = id(X)``, read back from the entry that admits ``X``'s result
        (R97; R120)."""

        b = self.head()
        req, result, amend, x, cand, issued = self.principal(self.o)
        moved = self.foreign({"notes.md": "# Notes\nmoved\n"})
        decision = self.put(req, set_ref=False)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        s = self.state()
        spec = icommit_spec(transformation_of(s, x), moved, self.trees, ".ssds/manifest.toml", "demo")
        y = transformation_id(moved, spec.commit)
        self.assertEqual(spec.branch, "merge")
        section = self.section()
        self.assertEqual((section["base_commit"], section["admitted_commit"], section["integrates"]),
                         (moved, spec.commit, y))
        self.assertEqual(s.h.rebased(y, s.n), x, "X' read back from the entry admitting its result")
        self.assertEqual(s.integrated, {issued.envelope["task_id"]: decision.position})
        self.assertNotEqual(b, moved)

    def test_a_conflict_at_the_head_rejects_the_whole_request(self) -> None:
        """R121's third step: for a result with an empty basis (``currency.locate`` passes it early) the existence of
        ``Y``'s frame is decided with the integration: a conflict there rejects the whole request
        (``STRUCT_MERGE_CONFLICT``), ``integrates`` null since ``X`` was never admitted (N3), nothing admitted but
        never-lost records, nothing published."""

        req, result, amend, x, cand, issued = self.principal(self.o, files=self.budget(1), extra=(self.report(),))
        self.foreign(self.budget(2))
        moved = self.ref()
        decision = self.put(req, set_ref=False)
        self.assertEqual(decision.decision, "REJECT", decision)
        self.assertIn("STRUCT_MERGE_CONFLICT", decision.reasons)
        self.assertIsNone(self.section()["integrates"])
        self.assertEqual(len(decision.admitted), 1, "only the never-lost report is salvaged")
        self.assertNotIn(result["id"], self.state().records)
        self.assertEqual(self.ref(), moved, "nothing published: the procedure only absorbed the foreign push")


class AmendRefusals(Principal):
    """R119 by enumerated request shapes, and R118's write scope."""

    def setUp(self) -> None:
        super().setUp()
        self.o = self.coordinate()

    def assert_rejected(self, decision, result, code: str) -> None:
        self.assertEqual(decision.decision, "REJECT", decision)
        self.assertTrue(code in decision.reasons or any(code in why for _, why in decision.refused), decision)
        s = self.state()
        self.assertNotIn(result["id"], s.records, "the result is not admitted")
        self.assertEqual(s.integrated.get(result["target"]["task"]), None)
        self.assertIsNone(self.section()["integrates"])

    def test_an_amend_without_candidates_or_with_another_tasks(self) -> None:
        """R119, C8 tightened: "An AMEND passes C8 only when the request's candidates is exactly [C], where C is the
        candidate of the same task's TASK_RESULT in the same request ... Otherwise it is
        OBLIGATION_PLAN_CHANGE_MISSING" (so R86's "pending" AMEND is never written, N6)."""

        req, result, amend, *_ = self.principal(self.o, candidates=False)
        self.assert_rejected(self.put(req), result, "OBLIGATION_PLAN_CHANGE_MISSING")
        req, result, amend, *_ = self.principal(self.o)
        req = {**req, "candidates": [self.item_candidate]}
        req["binding"] = self.issued[-1].binding(req)
        self.assert_rejected(self.put(req), result, "OBLIGATION_PLAN_CHANGE_MISSING")

    def test_a_coordinate_candidate_under_another_decision_or_none(self) -> None:
        """R119's coupling: "a COORDINATE-bound result submitting a candidate in a request that carries no AMEND of
        its task, with or without candidates, under another decision or none" is ``AUTH_WRITE_SCOPE``, the whole
        request, the result not admitted (N7); C33's "not a case"."""

        for decision in ("DECLINE", "RESOLVE_LOCAL", None):
            for candidates in (True, False):
                with self.subTest(decision=decision, candidates=candidates):
                    req, result, *_ = self.principal(self.o, decision=decision, candidates=candidates)
                    got = self.put(req)
                    self.assert_rejected(got, result, "AUTH_WRITE_SCOPE")
                    self.assertIn("AUTH_WRITE_SCOPE", got.reasons)

    def test_writing_outside_the_plan(self) -> None:
        """R118: the write scope is "the bound obligation's plan subject, (o.plan,), resolved by writescope.scope_on
        on both sides"; a write outside it is ``AUTH_WRITE_SCOPE``, the whole request (R121's third step)."""

        files = {**self.amended(), "records.md": "# Records\nBy the principal.\n"}
        req, result, *_ = self.principal(self.o, files=files)
        got = self.put(req)
        self.assert_rejected(got, result, "AUTH_WRITE_SCOPE")
        self.assertIn("AUTH_WRITE_SCOPE", got.reasons)

    def add_item(self, unit: str, part_of: str) -> dict[str, str]:
        manifest = self.text(".ssds/manifest.toml")
        manifest += f'[[unit]]\nid = "{unit}"\npart_of = "{part_of}"\nsubject = false\n' \
                    f'scope = [{{ file = "plans/work.md", heading = ["Item two"] }}]\n'
        return {".ssds/manifest.toml": manifest,
                "plans/work.md": self.text("plans/work.md") + "\n## Item two\n\nA second item, to be contracted.\n"}

    def test_an_amend_adding_an_item_integrates(self) -> None:
        """R118's manifest reading: "ssds.manifest in the write set is inside the scope only when every declaration
        key the change makes or changes belongs to a unit whose part_of is o.plan" (§11.4: an AMEND may add an item);
        a non-plan declaration beside it is ``AUTH_WRITE_SCOPE``."""

        req, result, amend, x, cand, issued = self.principal(self.o, files=self.add_item("plan.work.two", "plan.work"))
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        self.assertIn("plan.work.two", self.state().view.structure.units)

    def test_an_amend_also_declaring_a_non_plan_unit(self) -> None:
        """R118: "Otherwise the result is AUTH_WRITE_SCOPE, and so is any non-plan declaration"."""

        files = self.add_item("plan.work.two", "plan.work")
        files[".ssds/manifest.toml"] += '[[unit]]\nid = "notes"\nkind = "D4"\nscope = [{ path = "notes.md" }]\n'
        files["notes.md"] = "# Notes\n"
        req, result, *_ = self.principal(self.o, files=files)
        got = self.put(req)
        self.assert_rejected(got, result, "AUTH_WRITE_SCOPE")

    def test_a_no_plan_coordinations_candidate(self) -> None:
        """R118: "a result with no plan (o.plan is None, N2's human fallback) resolves no contract. Its candidate is
        refused AUTH_WRITE_SCOPE, as today." At its owners: the resolved obligation's plan is None."""

        req, result, amend, x, cand, issued = self.principal(self.o)
        self.assertEqual(self.put(req).decision, "ACCEPT")
        fallback = make("COORDINATE", {"plan": None, "item": "plan.work.item", "finding": "f"}, holder="HUMAN")
        with mock.patch.object(Conformance, "bound", new_callable=mock.PropertyMock, return_value=fallback):
            w = self.wf()
            contract, item, why = w.conformance(result["id"]).contract
            self.assertIsNone(contract, why)


class ItemCandidateKept(Principal):
    """R118: "Every other binding keeps refusal 3 unchanged: an implementer's scope never holds plan units" (§12.3)."""

    def test_an_item_candidate_writing_a_plan_unit(self) -> None:
        """L3's refusal 3 for an item binding: its integration writing ``plans/work.md`` is ``AUTH_WRITE_SCOPE``;
        the item's write scope is the item contract's (``records.md``), not the plan's units."""

        issued = self.issue_for(self.item)
        result, x = self.submission(issued, {"records.md": "# Records\nDone.\n",
                                             "plans/work.md": self.text("plans/work.md") + "\nBy the implementer.\n"},
                                    slots=ITEM_SLOTS)
        self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        cand = result["target"]["candidate"]
        codes = integration_codes(cand, derive(read_chain(self.ledger, "demo"), self.trees), issued.binding({}),
                                  self.head())
        self.assertIn("AUTH_WRITE_SCOPE", codes)


# -- R121's order of refusals ------------------------------------------------------------------------------------------


class ResultCaused(Principal):
    """R121's second step: "Step 7's result-caused refusals: the request is decided records-only", for each of a
    ``slots_filled`` ``INCOMPLETE``, a ``DISCREPANCY``, a ``BLOCKED`` outcome and a memory uncertainty (catalogue
    §8.3 step 7; F30; same-family B1, B6; Codex M3)."""

    def setUp(self) -> None:
        super().setUp()
        self.o = self.coordinate()

    def test_a_slots_filled_incomplete_and_its_discrepancy(self) -> None:
        """A result missing its required ``claims`` slot (§13.6): ``OBLIGATION.slots_filled`` ``INCOMPLETE`` and,
        ``COMPLETE`` with an unmet obligation, ``outcome_consistent``'s ``DISCREPANCY``; step 7 refuses the
        ``AMEND`` alone (``CONFORMANCE_RESULT``) and admits the result, so the discrepancy is not erased (B1's
        point; a principal's result feeds no ``recurrence.discrepancy``, whose owner reads item results, SD-150)."""

        req, result, amend, *_ = self.principal(self.o, slots={})
        decision = self.put(req)
        self.assert_records_only(decision, result, amend)
        c = self.wf().conformance(result["id"])
        self.assertEqual({(h.template, h.cls) for h in c.result_only if h.cls != "CLEAN"},
                         {("OBLIGATION.slots_filled", "INCOMPLETE"), ("FAITHFULNESS.outcome_consistent", "DISCREPANCY")})
        self.assertIn(self.o.id, {o.id for o in self.wf().obligations}, "the coordination stays owed")

    def test_a_blocked_outcome(self) -> None:
        """R121: "a non-COMPLETE result outcome (a reading: an AMEND has no integrable plan change then). It is
        refused CONFORMANCE_RESULT, step 7's code" (re-check N11), records-only."""

        req, result, amend, *_ = self.principal(self.o, outcome="BLOCKED")
        self.assert_records_only(self.put(req), result, amend)

    def test_a_memory_uncertainty(self) -> None:
        """Case B (SD-180): "§8.3 step 7 admits the result X and refuses the decision", records-only."""

        req, result, amend, *_ = self.principal(self.o, slots=UNCERTAIN)
        self.assert_records_only(self.put(req), result, amend)


class Order(Principal):
    """R121's order (re-checks M6, N9; last re-checks B9 = M8): the request's own checks first, a refusal there
    rejecting the whole request; then step 7's result-caused refusals, records-only; then the integration."""

    def setUp(self) -> None:
        super().setUp()
        self.o = self.coordinate()

    def test_an_uncertainty_and_a_conflict_with_a_basis(self) -> None:
        """"currency.locate builds D_n[X] at the current admitted head, so a conflict ... there is STALE_BASIS for a
        result with a non-empty basis": the whole request, never-lost records salvaged."""

        from ._scenario import content

        basis = [content("plan.work.item", self.state().view.rev("plan.work.item"))]
        req, result, amend, *_ = self.principal(self.o, files=self.budget(1), slots=UNCERTAIN, basis=basis,
                                                extra=(self.report(),))
        self.foreign(self.budget(2))
        got = self.put(req, set_ref=False)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn(("STALE_BASIS",), [why for rid, why in got.refused if rid == result["id"]])
        self.assertEqual(len(got.admitted), 1, "the never-lost report is salvaged")
        self.assertNotIn(result["id"], self.state().records)

    def test_an_uncertainty_and_a_conflict_with_an_empty_basis(self) -> None:
        """R121's third step decides the frame's existence for a result with an empty basis. FINDING (reported to
        the plan's author): the plan's oracle "the same for a result with an empty basis is records-only" is not
        reached. A memory uncertainty is a fact of the result's evaluated state, ``D_n[X]`` (§14.1; §16.11 (g):
        template 4 corroborates it "in the evaluated state"; ``Conformance.uncertainty``), and a conflict at the head
        destroys that frame, so the result states no uncertainty there and no step-7 refusal decides first: the
        request reaches the integration and is rejected whole (``STRUCT_MERGE_CONFLICT``; C8 finds no plan unit in a
        frame that does not exist), fail closed, nothing integrated, never-lost records salvaged. Changing where the
        uncertainty is evaluated is S-10 item 8's, not this build's."""

        req, result, amend, *_ = self.principal(self.o, files=self.budget(1), slots=UNCERTAIN, extra=(self.report(),))
        self.foreign(self.budget(2))
        got = self.put(req, set_ref=False)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("STRUCT_MERGE_CONFLICT", got.reasons)
        self.assertEqual(len(got.admitted), 1, "the never-lost report is salvaged")
        self.assertIsNone(self.section()["integrates"])
        self.assertNotIn(result["id"], self.state().records)

    def test_an_uncertainty_and_a_second_result_for_the_task(self) -> None:
        """Step 7's request legality is the first step's: "one TASK_RESULT per task" (``OBLIGATION_RESULT_DUPLICATE``)
        rejects the whole request, whatever the uncertainty."""

        issued = self.issue_for(self.o)
        second = record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                        fields={"slots": dict(CLAIMS)})
        req, result, *_ = self.principal(self.o, slots=UNCERTAIN, issued=issued, extra=(second,))
        got = self.put(req)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("OBLIGATION_RESULT_DUPLICATE", got.reasons)
        self.assertNotIn(result["id"], self.state().records)


class Protected(Principal):
    """R121: "a step-2 cause together with an AUTH_PROTECTED or REGRESSION on Y is records-only": ``AUTH_PROTECTED``
    is an integration-only check (step 3), so the second step decides first."""

    def extra_policy(self) -> str:
        return super().extra_policy() + '[workflow]\nprotected_surfaces = ["plans/work.md"]\n'

    def setUp(self) -> None:
        super().setUp()
        self.o = self.coordinate()

    def test_with_and_without_a_step_two_cause(self) -> None:
        req, result, amend, *_ = self.principal(self.o, slots=UNCERTAIN)
        self.assert_records_only(self.put(req), result, amend)
        o = self.coordinate()
        req, result, *_ = self.principal(o)
        got = self.put(req)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("AUTH_PROTECTED", got.reasons)
        self.assertIsNone(self.section()["integrates"])


# -- case B (SD-180) and R128 ------------------------------------------------------------------------------------------


class CaseB(Principal):
    """C33 case B, SD-180: an ``AMEND`` whose result states a memory uncertainty the request does not validly cite;
    its earlier candidate never integrates and no ``REVIEW(X)`` is derived for it; once a human's ``ACCEPT`` stands,
    the next principal task submits its own result citing it, its ``AMEND`` and a new candidate in one request."""

    def setUp(self) -> None:
        super().setUp()
        self.o = self.coordinate()

    def first(self):
        req, result, amend, x, cand, issued = self.principal(self.o, slots=UNCERTAIN)
        self.assert_records_only(self.put(req), result, amend)
        return result, x, cand

    def accept(self) -> dict:
        attention = self.attention(self.o.id)
        self.assertIsNotNone(attention, "R121: in case B the pem.unavailable attention is derived")
        rec, decision = self.decide(attention.id)
        self.assertEqual(decision.refused, (), decision)
        return rec

    def test_the_attention_no_review_then_the_next_task_integrates(self) -> None:
        """Case B end to end: the attention, no ``REVIEW(X)`` (R123), the coordination waiting on the human; after
        ``ACCEPT`` it is ready, and the next task's own result, ``AMEND`` and new candidate, each citing the standing
        ``ACCEPT`` (§16.11 (g)(2)), integrate in one entry (C33 (ii)(a))."""

        result, x, cand = self.first()
        w = self.wf()
        self.assertEqual(w.conformance(result["id"]).route, 2, "R128: the request as submitted")
        self.assertNotIn(x, {o.target.get("transformation") for o in w.obligations if o.kind == "REVIEW"})
        self.assertEqual(w.readiness(self.o).state, "WAITING")
        accept = self.accept()
        self.assertEqual(self.wf().readiness(self.o).state, "READY")
        cite = [standing(accept["id"])]
        req, result2, amend2, x2, cand2, issued = self.principal(self.o, files=self.amended("Amended again."),
                                                                 slots=UNCERTAIN, basis=cite, decision_basis=cite)
        self.assertNotEqual(x2, x, "a new candidate of its own identity")
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.section()["integrates"], x2)
        self.assertNotIn(x, {self.state().h.integrations[n].transformation for n in self.state().h.integrations})

    def test_re_submitting_the_earlier_x_is_refused(self) -> None:
        """SD-180's "new candidate of its own identity" (R123, G15): a next principal task re-submitting the earlier
        ``X`` is refused, the whole request, and ``X`` never integrates. FINDING (reported to the plan's author): the
        plan's "refused REF_PRODUCING_CONTEXT, as built" does not hold: a system binding's producing context is its
        authored ``(None, None)`` for every principal task (``checks.producing_context``, R41, SD-247), so no second context
        differs; the refusal is I12's refusal 1, ``AUTH_ENVELOPE``: derivation takes ``X``'s first submitter as its
        enactment, so the request is not bound to ``X``'s producing task (C33 (ii)(b)'s stated cost)."""

        result, x, cand = self.first()
        accept = self.accept()
        cite = [standing(accept["id"])]
        req, result2, *_ = self.principal(self.o, cand=cand, base=result["target"]["base"], slots=UNCERTAIN,
                                          basis=cite, decision_basis=cite)
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.admitted), ("REJECT", ("AUTH_ENVELOPE",), ()), got)
        self.assertIsNone(self.section()["integrates"])
        self.assertEqual(self.state().integrated, {})

    def test_an_acceptance_already_standing_needs_no_second_answer(self) -> None:
        """N1, SD-180: "An acceptance already standing needs no second answer": an uncited request under a standing
        ``ACCEPT`` is records-only, and the next principal task is ready with no new human answer."""

        self.first()
        self.accept()
        req, result, amend, *_ = self.principal(self.o, files=self.amended("Uncited."), slots=UNCERTAIN)
        self.assert_records_only(self.put(req), result, amend)
        w = self.wf()
        self.assertEqual(w.readiness(self.o).state, "READY", w.readiness(self.o))
        self.assertFalse([o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and o.target.get("pem")
                          and w.answer(o) is None], "no open pem.unavailable attention")

    def test_the_route_across_replay_and_reload(self) -> None:
        """R128: "the predicate reads the request as submitted: the admitted records, and those refused alone at step
        7 ... Replay and reload give the same route": a fresh derivation from the ledger alone, with caches gone, reads
        route 2 and derives the attention; without the retained refusal it would read route 1."""

        result, x, cand = self.first()
        fresh = Workflow(derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees))
        c = fresh.conformance(result["id"])
        self.assertEqual((c.route, c.uncertainty), (2, (self.o.id, CAUSE)))
        self.assertIsNotNone(self.attention(self.o.id))

    def test_a_cited_standing_acceptance_integrates_in_one_request(self) -> None:
        """Case A's route-2 form: "a route-2 one that a standing human decision accepts and the result cites
        (§16.11 (g)(2))" takes I12's one request."""

        self.first()
        accept = self.accept()
        cite = [standing(accept["id"])]
        req, result, amend, x, *_ = self.principal(self.o, files=self.amended("Cited."), slots=UNCERTAIN, basis=cite,
                                                   decision_basis=cite)
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.section()["integrates"], x)


class Gated(Principal):
    """R125: ``gated``'s ``candidates`` term "lifted for a principal-bound request ... kept, fail closed, for every
    other candidate request claiming no item obligation"."""

    def test_lifted_for_the_one_request_path_kept_otherwise(self) -> None:
        o = self.coordinate()
        req, result, *_ = self.principal(o)
        support = derive(read_chain(self.ledger, "demo"), self.trees)
        self.assertFalse(gated(req, req["records"], support, None))
        plain = {**req, "records": []}
        self.assertTrue(gated(plain, [], support, None), "a candidate request with no principal's result")
        item_result = {**result, "binding": {**result["binding"], "item": {"unit": "plan.work.item", "rev": "r"}}}
        self.assertTrue(gated({**req, "records": [item_result]}, [item_result], support, None))


class Repairs(Principal):
    """The build checks' repairs on the AMEND side (plan revision 114's checks): Codex K3 (the manifest guard on its
    own), same-family B1's item analogue (P8), ``binding_index``'s ``REVIEW`` exclusion for a ``COORDINATE`` ``X``
    (R123) and the one-request path's final trial refusing (R121's third step)."""

    def test_a_declaration_only_change_outside_the_plan(self) -> None:
        """Codex K3, R118: "ssds.manifest in the write set is inside the scope only when every declaration key the
        change makes or changes belongs to a unit whose part_of is o.plan". Plan prose plus only the governed
        boundary's ``ignore`` (no other byte outside the plan) is ``AUTH_WRITE_SCOPE``, nothing integrated."""

        o = self.coordinate()
        files = self.amended()
        files[".ssds/manifest.toml"] = self.text(".ssds/manifest.toml") + '\n[governed]\nignore = ["unused/**"]\n'
        req, result, *_ = self.principal(o, files=files)
        got = self.put(req)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("AUTH_WRITE_SCOPE", got.reasons)
        self.assertIsNone(self.section()["integrates"])
        self.assertEqual(self.state().integrated, {})

    def test_an_item_re_submission_after_end_8(self) -> None:
        """Same-family B1 (P8), the pre-existing item analogue at the shared owner: end 8 reads ``X``'s first
        submitter's envelope (I1 end 8: "the producing task's envelope"), so an identical re-submission by a task
        issued under the successor key leaves ``X`` ended and the item ready to dispatch again."""

        result, x = self.submitted(ITEM_SLOTS)
        cand, base = result["target"]["candidate"], result["target"]["base"]
        old = self.issuer
        self.issuer = self.issuer_at("successor")
        self.key_lifecycle("REGISTER", self.issuer.trust_root())
        self.key_lifecycle("RETIRE", old.trust_root())
        self.assertEqual(self.wf().items.of(self.item.id).candidate_end[0], "8 unbindable")
        issued = self.issue_for(self.item)
        again = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand,
                                                        "base": base, "transformation": x}, outcome="COMPLETE",
                                 frame={"transformation": x}, fields={"slots": dict(ITEM_SLOTS)}), issued)
        got = self.put(self.signed(issued, [again]), set_ref=False)
        self.assertEqual(got.decision, "ACCEPT", got)
        item = self.wf().items.of(self.item.id)
        self.assertIsNone(item.pending, "the re-submission's task is not X's enactment")
        self.assertEqual(item.candidate_end[0], "8 unbindable")
        self.assertEqual(self.wf().readiness(self.item).state, "READY")

    def test_no_review_of_a_coordinate_x_in_the_binding_index(self) -> None:
        """R123: "_review_obligations and binding_index's REVIEW list derive none" for a COORDINATE-bound X (case B's
        earlier candidate)."""

        o = self.coordinate()
        req, result, amend, x, *_ = self.principal(o, slots=UNCERTAIN)
        self.assertEqual(self.put(req).decision, "ACCEPT")
        w = self.wf()
        self.assertIn(x, w.s.submissions)
        review = make("REVIEW", {"transformation": x})
        self.assertNotIn(review.id, w.binding_index())
        self.assertNotIn(review.id, {c.id for c in w.obligations})

    def test_the_final_trial_refuses_the_whole_request(self) -> None:
        """R121's third step: "then the final trial with the integration, as built"; a record that passes the
        records-only round but is refused once ``Y`` integrates rejects the whole request, ``integrates`` null. A
        ``PARTITION`` of the item, valid at the head, names a split of an item obligation the ``AMEND``'s R2 prose
        change no longer derives (``OBLIGATION_PARTITION_INVALID``, reading E32), so nothing integrates."""

        import hashlib

        o = self.coordinate()
        issued = self.issue_for(o)
        spec = canonical_json({"parts": [{"obligations": ["o1"], "write_scope": ["records.md"]},
                                         {"obligations": ["o2"], "write_scope": []}], "order": []})
        digest = "sha256:" + hashlib.sha256(spec).hexdigest()
        split = self.bind(with_id({**record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="PARTITION",
                                            fields={"tasks": []}),
                                   "refs": [{"store": "LEDGER", "digest": digest, "media_type": "application/json"}]}),
                          issued)
        req, result, amend, x, cand, _ = self.principal(o, issued=issued, extra=(split,))
        req["objects"] = {digest: spec.decode()}
        req["binding"] = issued.binding(req)
        got = self.put(req)
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn((split["id"], ("OBLIGATION_PARTITION_INVALID",)), got.refused)
        self.assertIsNone(self.section()["integrates"])
        self.assertEqual(self.state().integrated, {})


# -- R126: K4 removed; the late and re-apply AMEND routes through a real one-request integration --------------------------


class Reapply(Principal):
    """R126: "workflow.py's else-branch for the late and reapply coordinations ('admitted from L7f') is deleted":
    a fence ``ACCEPT`` of a non-item admission derives the re-apply's ``COORDINATE(plan)`` (R91, SD-177), answered
    only by an ``AMEND``; it is ready, and the principal's ``AMEND`` with its plan change settles it through a real
    one-request integration. Its result resolves §13.6's contract through the historical fallback at the envelope's
    issue, its plan R91's (R118: the event-keyed coordination is outside ``binding_index``)."""

    def test_the_reapply_route_settles(self) -> None:
        from .test_gate_lift_l7e import PAUSED, WAIT

        o = self.coordinate()
        req, result, amend, x, cand, issued = self.principal(o)
        first = self.composed()
        with PAUSED:  # a crash before its publisher's compare-and-swap (§22.3)
            got = first.admit(req)
        self.assertEqual((got.decision, self.section()["integrates"]), ("ACCEPT", x), got)
        n = got.position
        other = self.composed(set_ref=False)
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_note())
        self.now += WAIT
        other.admit(self.human_note())  # the takeover fences n
        self.assertEqual(self.entries()[-2].entry["entry_kind"], "ABSORPTION")
        attention = Reports(self.wf()).fence_attention(n).id
        decided = other.admit(self.fence_decision(attention, "ACCEPT"))
        if decided.refused:  # refused NOT_SETTLED, its own entry settling n (R78): decided again
            self.assertEqual(decided.refused[0][1], ("NOT_SETTLED",), decided)
            decided = other.admit(self.fence_decision(attention, "ACCEPT"))
        self.assertEqual(decided.refused, (), decided)
        w = self.wf()
        (reapply,) = [c for c in w.obligations if c.kind == "COORDINATE" and "reapply" in c.target]
        self.assertEqual((reapply.plan, reapply.holder), ("plan.work", "PRINCIPAL"))
        self.assertEqual(w.readiness(reapply).state, "READY", "R126: K4 removed")
        req, result2, amend2, x2, cand2, issued2 = self.principal(reapply, files=self.amended("Re-applied."))
        got = self.composed(set_ref=False).admit(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.section()["integrates"], x2)
        w = self.wf()
        self.assertEqual(w.conformance(result2["id"]).contract[0].write_scope, ("plan.work",), "R118 at issue")
        self.assertNotIn(reapply.id, w.binding_index(), "event-keyed: outside the binding index (K3)")
        self.assertEqual(Reports(w).fence_coordination_state(reapply)[0], "answered")
        self.assertNotIn(reapply.id, {c.id for c in w.obligations}, "settled")

    def fence_decision(self, attention: str, outcome: str) -> dict:
        self.notes += 1
        rec = with_id({**record("HUMAN_DECISION", target={"obligation": attention}, outcome=outcome),
                       "actor": self.human(), "provenance": {"attempt": self.notes}})
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req


class LateRevert(unittest.TestCase):
    """R126 for the late ``REJECT``'s revert (SD-176, SD-178), on L7e's real fence (``FenceRoutes``): the revert is
    ready, and the principal's ``AMEND`` ending ``n``'s item obligation (an R2 prose change, I10's table) integrates
    in one request and answers it."""

    def test_the_late_revert_route_settles(self) -> None:
        from . import test_gate_lift_l7e as l7e

        class Flow(l7e.FenceRoutes):
            candidate_on = Principal.candidate_on
            text = Principal.text
            principal = Principal.principal
            section = Principal.section

            def runTest(self) -> None:  # pragma: no cover - driven below
                pass

        t = Flow()
        t.setUp()
        self.addCleanup(t.doCleanups)
        first, other, n, b, c, k, fence = t.fenced(paused_fence=True)
        self.assertTrue(first.publisher.compare_and_swap(n, b, c), "C_n lands first: late")
        third = t.incarnation()
        third.admit(t.human_request())
        late = Reports(t.workflow()).late_attention(n)
        self.assertEqual(third.admit(t.decision_request(late.id, "REJECT")).refused, ())
        w = t.workflow()
        (revert,) = [o for o in w.obligations if o.kind == "COORDINATE" and "late" in o.target]
        self.assertEqual(w.readiness(revert).state, "READY", "R126: K4 removed")
        text = t.text("plans/work.md")
        files = {"plans/work.md": text.replace("Make the solver adaptive.", "Revert the solver notes.")}
        req, result, amend, *_ = t.principal(revert, files=files, slots=CLAIMS, candidates=False)
        refused = third.admit(req)  # R119 (N6): without candidates C8 refuses it, so it never reads "pending"
        self.assertIn((amend["id"], ("OBLIGATION_PLAN_CHANGE_MISSING",)), refused.refused)
        self.assertNotEqual(Reports(t.workflow()).fence_coordination_state(revert)[0], "pending")
        req, result, amend, x, cand, issued = t.principal(revert, files=files, slots=CLAIMS)
        got = third.admit(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(t.section()["integrates"], x)
        w = t.workflow()
        self.assertEqual(w.conformance(result["id"]).contract[0].write_scope, (revert.plan,),
                         "R118: the late coordination resolves R91's plan at the envelope's issue")
        self.assertEqual(Reports(w).fence_coordination_state(revert)[0], "answered")
        self.assertNotIn(revert.id, {o.id for o in w.obligations})


if __name__ == "__main__":
    unittest.main()
