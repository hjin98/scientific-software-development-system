"""Gate-lift plan §4.9, L7e: lifting ``gated`` (R108), the end-to-end scratch scenarios on the real publisher (the
parts table's L7e row; catalogue §22.3's failure points), L6's routes reached by a real fence, #17's integration half
(R114), the composition's retained reader (L7c's checks, note N3), the K4 wait (removed by L7f, R126) and the dumps
(R109).

Every scenario runs the real ``Admission`` over a scratch ledger and a scratch product repository below TMPDIR: L7d's
``Integrating`` (L3c's ``PlanLedger``: an accepted plan, an item obligation, its task's result, each admitted by
Admission itself), composed with a real ``Publisher`` over the scratch repository's integration ref, the ledger
repository's graph and the product's parent reader, and a fake clock, as an explicit scratch composition does (R109).
No ``gated`` seam is used: the integrating requests are the Dispatcher's own (``integration_request``, R99), submitted
where ``integration_due`` says so. No real ledger, SSDS home or governed product repository is touched (F1). Expected
values come from the texts each test cites (catalogue §22.1-§22.4, the integration design I5-I10, the plan's
readings), never from the code under test or the design models.
"""

from __future__ import annotations

import hashlib
import json
import unittest
from unittest import mock

from ssds.admission.engine import Admission, gated, pending_effect
from ssds.admission.publish import Publisher
from ssds.admission.request import PublicationWaiting, request_message
from ssds.content.git import commit_parents
from ssds.derivation import Workflow, derive, icommit_spec, transformation_of
from ssds.derivation.icommit import fence_message
from ssds.derivation.obligations import obligation_id
from ssds.derivation.publication import OVERTAKEN, PENDING, PUBLISHED, Publication
from ssds.derivation.reports import Reports
from ssds.dispatcher.requests import integration_request
from ssds.ledger.read import ledger_ref, read_chain, transformation_id, with_id

from . import test_gate_lift_l3c as l3c
from . import test_gate_lift_l3d as l3d
from . import test_gate_lift_l7d as l7d
from ._fixtures import commit, git, record, sshsig

WAIT = 300.0  # the policy's default takeover wait (§22.3: "300 seconds ... policy-configurable"; R103)


class Paused(Exception):
    """The process pauses (or crashes) here: raised by a hook, it leaves ``admit`` as a stopped process would."""


def pause() -> None:
    raise Paused


class Hooked(Publisher):
    """The real publisher, with hooks a test uses to act between its calls: a callable run before the ``i``-th read
    of the live ref (``on_read``), and one run once just before the next compare-and-swap (``before_swap``) or just
    after it (``after_swap``)."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.reads = 0
        self.on_read: dict[int, object] = {}
        self.before_swap = None
        self.after_swap = None
        self.swaps: list[tuple[int, str, str, bool]] = []

    def read_ref(self) -> str:
        self.reads += 1
        hook = self.on_read.pop(self.reads, None)
        if hook is not None:
            hook()
        return super().read_ref()

    def compare_and_swap(self, position: int, old: str, new: str) -> bool:
        hook, self.before_swap = self.before_swap, None
        if hook is not None:
            hook()
        moved = super().compare_and_swap(position, old, new)
        self.swaps.append((position, old, new, moved))
        hook, self.after_swap = self.after_swap, None
        if hook is not None:
            hook()
        return moved


#: a crash (or a pause) straight after Admission's own entry is admitted, before its publisher's compare-and-swap
#: (§22.3's "Crash before the compare-and-swap"; R101's "immediately after Admission's own entry n is admitted")
PAUSED = mock.patch.object(Admission, "_published", lambda *a: None)


class Lifted(l7d.DueReader, l7d.Integrating):
    """L7d's ``Integrating`` with a hooked publisher, the Dispatcher's own integrating request and the derived views
    over the ledger repository's graph and the product's parent reader."""

    def publisher(self) -> Hooked:
        return Hooked(self.product, l7d.INTEGRATION_REF, governed_product=self.governed, clock=lambda: self.now)

    def human_request(self) -> dict:
        """A human's signed records-only request carrying one distinct report, at the head."""

        from .test_admission_requests import finding

        self.notes += 1
        rec = with_id({**finding(units=("records",), note=f"l7e {self.notes}"), "actor": self.human()})
        req = self.request_at_head([rec])
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def incarnation(self) -> Admission:
        """Another Admission incarnation over the same ledger and ref (§22.3: "a different process or host is never
        the publisher"), its publisher its own."""

        return self.composed(set_ref=False)

    def integrating_request(self, issued=None) -> dict:
        """R99: the Dispatcher's integrating request at the head it read."""

        return integration_request(issued or self.task, self.cand, len(self.entries()) - 1, self.head())

    def submit(self, admission: Admission):
        """I6: "It submits once the discharge predicate would hold" (``integration_due``, R99), then Admission
        decides the request; no ``gated`` seam (R108)."""

        due = self.due()
        self.assertTrue(due.due, due)
        return admission.admit(self.integrating_request())

    def workflow(self) -> Workflow:
        return Workflow(derive(read_chain(self.ledger, "demo"), self.trees, ancestry=self.graph,
                               parents=commit_parents(self.product)))

    def classes(self) -> dict[int, str]:
        return Publication(self.state().h).classes

    def bodies(self) -> list[dict]:
        return [e.entry for e in self.entries()]

    def fences(self) -> list[int]:
        return [i for i, b in enumerate(self.bodies()) if b["entry_kind"] == "ABSORPTION"
                and (b["absorption"] or {}).get("fence")]

    def assert_fence(self, k: int, n: int, base: str) -> str:
        """I10: ``obs_k = B_n``, fence section ``{base: B_n, fence_commit: F_k}``; §22.3: ``F_k`` has ``tree(B_n)``,
        parent ``B_n`` and message ``ssds fence <ledger_id> #<n> by #<k>``; R95: retained in the ledger
        repository."""

        body = self.bodies()[k]
        self.assertEqual((body["entry_kind"], body["obs"], body["absorption"]["fence"]["base"]),
                         ("ABSORPTION", base, base))
        fence = body["absorption"]["fence"]["fence_commit"]
        self.assertEqual(git(self.product, "rev-parse", f"{fence}^{{tree}}"), git(self.product, "rev-parse",
                                                                                   f"{base}^{{tree}}"))
        self.assertEqual(git(self.product, "rev-parse", f"{fence}^"), base)
        self.assertEqual(git(self.product, "cat-file", "commit", fence).split("\n\n", 1)[1] + "\n",
                         fence_message("demo", n, k))
        self.assertTrue(self.reachable_in_ledger(fence), "F_k retained (R95)")
        return fence

    def integrated(self, paused: bool = False):
        """The item's integration ``n`` by a composed incarnation (with its publisher paused, when asked): returns
        ``(admission, n, B_n, C_n)``. Its review is admitted first."""

        self.review()
        b = self.head()
        admission = self.composed()
        if paused:
            with PAUSED:
                decision = self.submit(admission)
        else:
            decision = self.submit(admission)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        n = self.last().position
        return admission, n, b, self.last().entry["admission"]["admitted_commit"]

    def fenced(self, paused_fence: bool = False):
        """``n`` integrated by an incarnation paused before its swap; another incarnation fences it after the wait
        (its own swap paused when asked). Returns ``(first, other, n, B_n, C_n, k, F_k)``."""

        first, n, b, c = self.integrated(paused=True)
        other = self.incarnation()
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_request())
        self.now += WAIT
        if paused_fence:  # k is admitted, and its publisher pauses before its compare-and-swap
            other.publisher.before_swap = pause
            with self.assertRaises(Paused):
                other.admit(self.human_request())
            self.assertEqual(other.publisher.swaps, [])
        else:
            other.admit(self.human_request())
        (k,) = self.fences()
        return first, other, n, b, c, k, self.assert_fence(k, n, b)

    def decision_request(self, attention: str, outcome: str) -> dict:
        """A human's signed request carrying one ``HUMAN_DECISION`` naming ``attention``, at the head."""

        self.notes += 1
        rec = with_id({**record("HUMAN_DECISION", target={"obligation": attention}, outcome=outcome),
                       "actor": self.human(), "provenance": {"attempt": self.notes}})
        req = self.request_at_head([rec])
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def request_at_head(self, records: list) -> dict:
        return l3c.PlanLedger.request(self, records, base_position=len(self.entries()) - 1)

    def fence_attention(self, n: int) -> str:
        """R80: ``HUMAN_ATTENTION({"fence": <n's entry digest>})``, ``CRITICAL`` (§15.4), its identity from the text."""

        return obligation_id("HUMAN_ATTENTION", {"fence": self.entries()[n].digest}, {"materiality": "CRITICAL"})

    def route(self) -> str:
        return self.workflow().items.of(self.o.id).route.route

    def foreign_on(self, parent: str, path: str = "foreign.md", text: str = "# Foreign\n") -> str:
        git(self.product, "checkout", "-q", "--detach", parent)
        (self.product / path).write_text(text)
        pushed = commit(self.product, "a foreign push")
        git(self.product, "checkout", "-q", "-")
        return pushed


# -- R108: lifting gated ----------------------------------------------------------------------------------------------


class OpenedCases(Lifted):
    """R108: "What this opens, each tested"."""

    def test_a_candidate_request_claiming_its_item_obligation_integrates(self) -> None:
        """R108: "a candidate request claiming its producing task's item obligation"; I6 and R99: the request claims
        ``[o]``; the entry is I8's; ``State.integrated`` maps ``X``'s enactment (SD-26). On the parent ``gated``
        refused it ``SCHEMA_UNSUPPORTED``."""

        _, n, b, c = self.integrated()
        self.assertEqual(c, self.cand, "the unmoved branch: C_n = C (I5)")
        section = self.bodies()[n]["admission"]
        self.assertEqual((section["decision"], section["integrates"], section["base_commit"]), ("ACCEPT", self.x, b))
        self.assertEqual(self.state().integrated, {self.task.envelope["task_id"]: n})

    def test_gated_no_longer_refuses_an_item_claim_with_a_candidate(self) -> None:
        """R108 at its owner: the ``candidates`` term and the item-claim term are lifted together for a request
        claiming an item obligation, and kept for a candidate claiming none and carrying no principal's result (L7f's
        R125 lifts it only for a principal-bound request)."""

        support = self.derive()
        req = self.integrating_request()
        self.assertFalse(gated(req, [], support, None), "an item claim with a candidate")
        self.assertFalse(gated({**req, "candidates": []}, [], support, None), "an item claim with no candidate")
        self.assertTrue(gated({**req, "claims": []}, [], support, None), "a candidate with no item claim")
        review_o = self.review()
        self.assertTrue(gated({**req, "claims": [review_o.id]}, [], self.derive(), None),
                        "a candidate claiming another (non-item) obligation")

    def test_empty_claims_or_another_obligation_are_refused(self) -> None:
        """R108: "a candidate request whose claims is empty, or names another obligation: refused by R98
        (non-merit) or AUTH_ENVELOPE (refusal 1)"."""

        review_o = self.review()
        a = self.composed()
        for claims in ([], [review_o.id]):
            with self.subTest(claims=claims):
                req = {**self.integrating_request(), "claims": claims}
                req["binding"] = self.task.binding(req)
                decision = a.admit(req)
                self.assertEqual(decision.decision, "REJECT")
                self.assertIn("OBLIGATION_PREDICATE_UNMET", decision.reasons, "R98")
                self.assertTrue(all(r.startswith("OBLIGATION_") for r in decision.reasons), "non-merit (F35)")
                self.assertIsNone(self.last().entry["admission"]["integrates"], "non-merit: X is not named (F35)")
        other = self.issue_for(self.o)
        decision = a.admit(integration_request(other, self.cand, len(self.entries()) - 1, self.head()))
        self.assertEqual(decision.decision, "REJECT")
        self.assertIn("AUTH_ENVELOPE", decision.reasons, "refusal 1: bound to another task (§11.5 (3))")
        self.assertEqual(self.state().integrated, {})

    def test_an_item_claim_with_no_candidate_is_refused_at_step_seven(self) -> None:
        """R108: "an item claim with no candidate (a records-only request claiming an item obligation): refused at
        step 7, since an item obligation's predicate needs an integration"."""

        self.review()
        req = {**self.integrating_request(), "candidates": []}
        req["binding"] = self.task.binding(req)
        decision = self.composed().admit(req)
        self.assertEqual(decision.decision, "REJECT")
        self.assertIn("OBLIGATION_PREDICATE_UNMET", decision.reasons)
        self.assertTrue(all(r.startswith("OBLIGATION_") for r in decision.reasons), "step 7's family (§8.4)")
        self.assertNotIn("SCHEMA_UNSUPPORTED", decision.reasons)
        self.assertEqual(self.state().integrated, {})


class KeptRefused(Lifted):
    """R108's "Kept": the adoption-with-candidate term until A12, more than one candidate for good, the
    human-produced candidate until L8; and a candidate with no item claim, by refusal 3 and conformance (kept for every
    request but a principal's, L7f's R118 and R125)."""

    def test_an_adopting_integration_until_a12(self) -> None:
        self.review()
        delta = {"absorption": "sha256:" + "1" * 64, "key": ["records", "kind"], "value": "EVIDENCE_RECORD"}
        req = {**self.integrating_request(), "adopted_deltas": [delta]}
        req["binding"] = self.task.binding(req)
        decision = self.composed().admit(req)
        self.assertIn("SCHEMA_UNSUPPORTED", decision.reasons, "I11: the adoption-with-candidate term (validate)")
        self.assertEqual(self.state().integrated, {})

    def test_more_than_one_candidate_for_good(self) -> None:
        self.review()
        req = {**self.integrating_request(), "candidates": [self.cand, self.cand]}
        req["binding"] = self.task.binding(req)
        self.assertEqual(self.composed().admit(req).reasons, ("SCHEMA_UNSUPPORTED",), "Phase F §6's refusal 4")

    def test_a_human_produced_candidate_until_l8(self) -> None:
        """R23 and refusal 2: a human's unbound result submitting a candidate is refused ``SCHEMA_UNSUPPORTED``
        (``gated``'s unbound-result term, kept), so no human-produced ``X`` is ever submitted; an integrating
        request for its candidate names no admitted transformation."""

        cand = self.candidate({"records.md": "# Records\nBy hand.\n"})
        head = self.head()
        x = transformation_id(head, cand)
        result = with_id(record("TASK_RESULT", target={"task": "t-human", "candidate": cand, "base": head,
                                                       "transformation": x}, outcome="COMPLETE", actor=self.human(),
                                frame={"transformation": x}, fields={"slots": {}}))
        decision = self.by_human(result)
        self.assertEqual(decision.reasons, ("SCHEMA_UNSUPPORTED",))
        req = self.request_at_head([])
        req.update(candidates=[cand], claims=[self.o.id])
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        refused = self.composed().admit(req)
        self.assertEqual(refused.decision, "REJECT")
        self.assertIn("REF_TRANSFORMATION", refused.reasons)
        self.assertEqual(self.state().integrated, {})

    def test_a_candidate_with_no_item_claim_stays_refused(self) -> None:
        """R108: "a candidate with no item claim stays refused"; an item producer's candidate claiming nothing is no
        principal's, so it stays refused after L7f (R125: ``gated`` kept for every non-principal candidate request
        claiming nothing): R98 refuses it first (no CONTRACT candidate is pending for it), and ``gated`` keeps it too
        (at its owner, as in ``OpenedCases``)."""

        self.review()
        req = {**self.integrating_request(), "claims": []}
        req["binding"] = self.task.binding(req)
        self.assertTrue(gated(req, [], self.derive(), None))
        decision = self.composed().admit(req)
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)))


class K4WaitKept(unittest.TestCase):
    """Plan §4.9: "L6's staged wait on the AMEND-only coordinations (K4) stays. L7e's lifting of gated does not lift
    it"; "Fail closed while L7 is built: K4's staged wait until L7f". Flipped by L7f (gate-lift plan R126: "K4
    removed"): the late ``REJECT``'s ``COORDINATE(plan)``, answered only by an ``AMEND`` carrying a principal's
    plan-change candidate (I10's table), is ready; its result resolves §13.6's system contract through the historical
    fallback at the envelope's issue, the plan R91's (R118); C8 passes with ``candidates: [C]`` (R119); and ``gated``
    is kept for a candidate request with no principal's result (R125). This fixture's bindings carry no stored
    envelope, so the contract's historical resolution, ``gated``'s lifting and the real one-request integration of
    these routes are ``test_gate_lift_l7f``'s, on a real ledger."""

    def test_the_amend_only_coordination_still_waits(self) -> None:
        from ssds.admission.currency import Currency
        from ssds.admission.legality import Legality
        from ssds.derivation import trial

        from . import test_gate_lift_l6_review_findings as l6r
        from ._fixtures import admission_body, chain_of
        from .test_routes import document_item

        t = l6r.l6.Fenced()
        t.settle()
        t.go_late()
        t.decide_late("REJECT")
        f, sc, w = t.f, t.f.sc, t.w()
        o = t.coordination("late")
        self.assertEqual(w.briefing.decision_outcomes(o), ["AMEND"])
        state = w.readiness(o)
        self.assertEqual(state.state, "READY", state)
        self.assertFalse(any("L7f" in why for why in state.waiting_on), state)
        records, (_, cand) = l6r.amend_records(f, o, {"plans/work.md": document_item(prose="Revert solver notes.\n")},
                                               "bound-late")
        body = admission_body(sc.position, sc.head, sc.head, records=records)
        tried = trial(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__, body, None, ancestry=t.ancestry)
        legality = Legality(w.d, Currency(w.d).locate)
        legality.candidates = (cand,)
        self.assertEqual(legality.codes(records[0], tried), set(), "C8 with candidates: [C] (R119)")
        legality.candidates = None
        self.assertEqual(legality.codes(records[0], tried), {"OBLIGATION_PLAN_CHANGE_MISSING"}, "R119: none")
        self.assertTrue(gated({"candidates": ["c" * 40], "claims": [o.id]}, [], w.d, None),
                        "a candidate request with no principal's result claiming a coordination: kept (R125)")


# -- end to end ---------------------------------------------------------------------------------------------------


class EndToEnd(Lifted):
    """The parts table's L7e row and its tests owed: "a task's result, review, frame evidence, integration,
    publication and drift's readback, on a scratch ledger and product repository". The runner's check executions on
    ``C`` in frame ``X`` are the frame evidence (§7.5, I7: a realization made at head ``m`` counts at a later head
    where its execution entries hold in their roles); the head then moves, so the integration is I5's merge branch
    with no declaring record of ``X'`` (R97's readback), published by the composed publisher (§22.3's first branch),
    and a later foreign change to the item's output is drift (§10.4, §16.3) read against the read-back
    integration."""

    BLOCK = l3c.BLOCK  # o1 names a runner check, so conformance needs a CHECK_EXECUTION (§14.3)

    def test_result_review_frame_evidence_integration_publication_and_drift(self) -> None:
        from ssds.dispatcher.requests import DUE_CONDITIONS

        self.assertIn("conformance", self.due().unmet, "no check execution yet (§14.3)")
        checks = l7d.RerunCommits.checks(self, self.cand, {"transformation": self.x})
        self.assertEqual(self.by_runner(*checks).decision, "ACCEPT")
        self.assertEqual(self.due().unmet, ("review",), "I6: current review judgments")
        self.review()
        b = self.move_head()
        due = self.due()
        self.assertEqual(due.unmet, (), f"every condition of {DUE_CONDITIONS} holds")
        x = transformation_of(self.derive().s, self.x)
        spec = icommit_spec(x, b, self.trees, ".ssds/manifest.toml", "demo")
        y = transformation_id(b, spec.commit)
        self.assertEqual((spec.branch, due.integrates), ("merge", y), "I5: Y = X'_{B_n}")
        admission = self.composed()
        decision = admission.admit(self.integrating_request())
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        n = decision.position
        body = self.bodies()[n]
        self.assertEqual((body["obs"], body["admission"]["base_commit"], body["admission"]["admitted_commit"],
                          body["admission"]["integrates"]), (b, b, spec.commit, y), "I8's entry")
        self.assertEqual(self.ref(), spec.commit, "§22.3: compare-and-swap B_n -> C_n by n's publisher")
        self.assertEqual([s[:3] for s in admission.publisher.swaps], [(n, b, spec.commit)])
        s = self.state()
        self.assertEqual(s.h.rebased(y, s.n), self.x, "R97: X' read back from the entry, rebases = id(X)")
        self.assertEqual(s.integrated, {self.task.envelope["task_id"]: n})
        self.assertEqual(admission.admit(self.human_request()).decision, "ACCEPT")
        self.assertEqual(self.bodies()[n + 1]["obs"], spec.commit, "§22.3: L = C_n -> the next entry has obs = L")
        self.assertEqual(self.classes()[n], PUBLISHED, "§22.2's second row")
        # drift: a foreign change to the item's output, absorbed (§10.4: out(o) moved since its latest integration)
        moved = self.foreign_on(spec.commit, "records.md", "# Records\nchanged by someone else\n")
        self.set_ref(moved)
        admission.admit(self.human_request())
        absorbed = next(i for i, e in enumerate(self.bodies()) if i > n + 1 and e["entry_kind"] == "ABSORPTION")
        self.assertEqual(self.bodies()[absorbed]["obs"], moved, "§22.3: anything else -> an absorption of L")
        w = self.workflow()
        item = w.items.of(self.o.id)
        self.assertEqual(item.latest_integrated.integrated, n, "the read-back integration is the item's latest")
        self.assertTrue(item.moved)
        (change,) = item.drift_changes()
        self.assertEqual((change["unit"], change["position"], change["made_by"]), ("records", absorbed, "absorption"))
        self.assertEqual(w.readiness(item.obligation).state, "READY", "§10.4: drift re-dispatches the item")


class Branches(Lifted):
    """I5's three branches end to end, each through ``integration_due``, ``integration_request``, the real
    Admission, publication and derivation's readback (I8), with no ``gated`` seam."""

    def test_unmoved(self) -> None:
        """I5: "unmoved (icommit(X, H) = C, so H = B): Y = X, with C_n = C"; I8: ``integrates = id(X)``, read
        directly; §22.3: ``B_n -> C`` lands."""

        admission, n, b, c = self.integrated()
        self.assertEqual((c, self.bodies()[n]["admission"]["integrates"]), (self.cand, self.x))
        self.assertEqual(self.ref(), self.cand)
        admission.admit(self.human_request())
        self.assertEqual((self.classes()[n], self.bodies()[n + 1]["obs"]), (PUBLISHED, self.cand))
        self.assertEqual(self.state().integrated, {self.task.envelope["task_id"]: n})

    def test_merge_with_no_declaring_record(self) -> None:
        """I5: "merge (otherwise): Y = X'_H"; R97: "An accepted admission whose integrates names no submitted
        transformation and no declared rebase is read back"; the design's models owed: "the merge branch with no
        declaring record"."""

        self.review()
        b = self.move_head()
        s = self.derive().s
        x = transformation_of(s, self.x)
        spec = icommit_spec(x, b, self.trees, ".ssds/manifest.toml", "demo")
        y = transformation_id(b, spec.commit)
        self.assertIsNone(transformation_of(s, y), "no record declares X'")
        admission = self.composed()
        decision = self.submit(admission)
        self.assertEqual(decision.decision, "ACCEPT", decision)
        n = decision.position
        self.assertEqual(self.bodies()[n]["admission"]["integrates"], y)
        self.assertEqual(self.ref(), spec.commit)
        s = self.state()
        self.assertEqual((s.h.rebased(y, s.n), s.integrated, s.h.corrupt),
                         (self.x, {self.task.envelope["task_id"]: n}, ()))
        admission.admit(self.human_request())
        self.assertEqual(self.classes()[n], PUBLISHED)


class EmptyBranch(l7d.DueReader, l7d.EmptyBranch):
    """I5: "empty (icommit(X, H) = H): the integration is of Y = X itself, with C_n = B_n"; §22.2: "A records-only
    request has C_n = B_n and no effect", so nothing is published and nothing is pending."""

    test_empty = None  # L7d's own test, run in its module

    def test_empty_end_to_end(self) -> None:
        self.review()
        b = self.head()
        self.assertTrue(self.due().due)
        admission = self.composed()
        decision = admission.admit(integration_request(self.task, self.cand, len(self.entries()) - 1, b))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        n = decision.position
        section = self.last().entry["admission"]
        self.assertEqual((section["base_commit"], section["admitted_commit"], section["integrates"]), (b, b, self.x))
        self.assertEqual(admission.publisher.attempted, set(), "no effect: nothing to compare-and-swap")
        self.assertIsNone(pending_effect(self.state().h))
        self.assertEqual(self.ref(), b)
        self.assertEqual(admission.admit(self.human_request()).decision, "ACCEPT")
        self.assertEqual(self.last().entry["obs"], b)
        self.assertIn(self.task.envelope["task_id"], self.state().integrated)
        self.assertEqual(n + 1, self.last().position)


# -- §22.3's eight failure points on the real publisher -------------------------------------------------------------


class FailurePoints(Lifted):
    """Catalogue §22.3, "Every failure point", each on a real integration and the real publisher; the expected
    outcome is the text's, quoted in each test."""

    def test_crash_before_the_compare_and_swap(self) -> None:
        """"Crash before the compare-and-swap: the publisher is gone; a takeover fences." And §22.2: the fence's
        ``obs_k = B_n`` classifies ``n`` ``OVERTAKEN``; §5.2, SD-26: an integration is permanent."""

        first, other, n, b, c, k, fence = self.fenced()
        self.assertEqual(k, n + 1)
        self.assertEqual(self.ref(), fence, "k's own publisher compare-and-swapped B_n -> F_k")
        self.assertEqual(self.classes()[n], OVERTAKEN)
        self.assertEqual(self.state().integrated, {self.task.envelope["task_id"]: n}, "OVERTAKEN still integrated")
        self.assertNotIn(n, first.publisher.attempted, "the crashed publisher never attempted n")

    def test_compare_and_swap_loses_to_a_foreign_push(self) -> None:
        """"Compare-and-swap loses to a foreign push: the successor is an absorption, OVERTAKEN unless the foreign
        history contains C_n"."""

        for contains in (False, True):
            with self.subTest(contains=contains):
                if contains:
                    self.doCleanups()
                    self.setUp()
                self.review()
                b = self.head()
                pub = self.publisher()
                admission = self.composed(pub)
                pushed = []

                def push() -> None:  # a foreign push lands between n's admission and its publisher's swap
                    pushed.append(self.foreign_on(self.cand if contains else b))
                    self.set_ref(pushed[-1])

                pub.before_swap = push
                decision = self.submit(admission)
                self.assertEqual(decision.decision, "ACCEPT")
                n = decision.position
                self.assertEqual(pub.swaps, [(n, b, self.cand, False)], "the compare-and-swap lost")
                self.assertIn(n, pub.attempted, "a lost compare-and-swap is still an attempt (R101)")
                admission.admit(self.human_request())
                body = self.bodies()[n + 1]
                self.assertEqual((body["entry_kind"], body["obs"], body["absorption"]),
                                 ("ABSORPTION", pushed[-1], {"fence": None}))
                self.assertEqual(self.classes()[n], PUBLISHED if contains else OVERTAKEN)
                self.assertEqual(self.fences(), [])

    def test_compare_and_swap_succeeds_then_crash(self) -> None:
        """"Compare-and-swap succeeds, then crash: restart reads L; C_n gives a consistent successor; later foreign
        movement gives an absorption classified by reachability"."""

        for later in (None, "above C_n", "from B_n"):
            with self.subTest(later=later):
                if later is not None:
                    self.doCleanups()
                    self.setUp()
                _, n, b, c = self.integrated()
                self.assertEqual(self.ref(), c)
                if later is not None:
                    self.set_ref(self.foreign_on(c if later == "above C_n" else b))
                restarted = self.incarnation()  # a restarted process is a new incarnation (§22.3)
                observed = self.ref()
                self.assertEqual(restarted.admit(self.human_request()).decision, "ACCEPT")
                body = self.bodies()[n + 1]
                if later is None:
                    self.assertEqual((body["entry_kind"], body["obs"]), ("ADMISSION", c), "a consistent successor")
                    self.assertEqual(self.classes()[n], PUBLISHED)
                else:
                    self.assertEqual((body["entry_kind"], body["obs"]), ("ABSORPTION", observed))
                    self.assertEqual(self.classes()[n], PUBLISHED if later == "above C_n" else OVERTAKEN,
                                     "classified by reachability")
                self.assertEqual(self.fences(), [], "nothing is fenced: L is not B_n")

    def test_successor_appended_but_not_admitted(self) -> None:
        """"Successor appended but not admitted: it is the single provisional entry; restart completes its
        anchoring; if it vanished and is proved never admitted, read L again and append a new successor"; §22.4:
        "a provisional entry carries it -> complete checkpoint distribution"; "no entry carries it -> retry"."""

        from ssds.admission.request import AdmissionHalted, request_id

        for vanished in (False, True):
            with self.subTest(vanished=vanished):
                if vanished:
                    self.doCleanups()
                    self.setUp()
                admission, n, b, c = self.integrated()
                successor = self.human_request()
                with mock.patch.object(Admission, "distribute", lambda *a, **k: None), \
                        self.assertRaises(AdmissionHalted):
                    admission.admit(successor)  # appended, its checkpoint never distributed: a crash
                self.assertEqual(admission.qualification(admission.chain()).provisional, n + 1)
                if vanished:  # every copy lost: no witness holds it, so it was never admitted (§23.6)
                    git(self.ledger, "update-ref", ledger_ref("demo"), self.entries()[n].commit)
                    self.assertEqual(len(self.entries()), n + 1)
                restarted = self.incarnation()
                decision = restarted.admit(successor)
                self.assertEqual((decision.decision, decision.position), ("ACCEPT", n + 1))
                self.assertEqual(decision.appended, vanished, "found by identity, or appended anew")
                self.assertIsNone(restarted.qualification(restarted.chain()).provisional)
                self.assertEqual(self.bodies()[n + 1]["obs"], c, "L read again: C_n")
                self.assertEqual(self.bodies()[n + 1]["admission"]["request_id"], request_id(successor))
                self.assertEqual(self.classes()[n], PUBLISHED)

    def test_successor_admitted_response_lost(self) -> None:
        """"Successor admitted, response lost: submit by request identity returns the recorded decision": ``n``'s
        successor at ``n + 1`` is admitted and its response lost; the restarted process (a new incarnation, §22.3)
        resubmits it by identity and gets the recorded decision, appending and publishing nothing (Codex's check
        of L7e, note N1)."""

        admission, n, b, c = self.integrated()
        successor = self.human_request()
        first = admission.admit(successor)
        self.assertEqual((first.decision, first.position, first.appended), ("ACCEPT", n + 1, True))
        before = len(self.entries())
        restarted = self.incarnation()
        replay = restarted.admit(successor)
        self.assertEqual((replay.decision, replay.position, replay.appended), ("ACCEPT", n + 1, False))
        self.assertEqual(len(self.entries()), before)
        self.assertEqual(restarted.publisher.swaps, [], "n is reconciled: nothing to publish")

    def test_the_integrating_requests_own_response_lost(self) -> None:
        """The same failure point at ``n`` itself: the integrating request, retried by identity, returns its recorded
        decision, and ``n`` is published once (§22.4: "an admitted entry carries it -> proceed to publication")."""

        self.review()
        pub = self.publisher()
        admission = self.composed(pub)
        request = self.integrating_request()
        first = self.submit(admission)
        again = admission.admit(request)
        self.assertEqual((again.decision, again.position, again.appended), ("ACCEPT", first.position, False))
        self.assertEqual(len(pub.swaps), 1, "published once")
        restarted = self.incarnation()
        replay = restarted.admit(request)
        self.assertEqual((replay.decision, replay.position, replay.appended), ("ACCEPT", first.position, False))
        self.assertEqual(len(self.entries()), first.position + 1)

    def test_two_hosts_racing_to_reconcile(self) -> None:
        """"Two hosts racing to reconcile: the ledger compare-and-swap admits one; the loser re-derives from the
        winner's obs"."""

        admission, n, b, c = self.integrated()
        racer = self.incarnation()
        won, real = [], admission.commit

        def commit_second(*args, **kwargs):  # decided, but not yet holding the writer's lock (Phase H HR6)
            if not won:
                won.append(racer.admit(self.human_request()))
            return real(*args, **kwargs)

        mine = self.human_request()
        with mock.patch.object(admission, "commit", commit_second):
            decision = admission.admit(mine)
        (winner,) = won
        self.assertEqual((winner.decision, winner.position), ("ACCEPT", n + 1))
        self.assertEqual((decision.decision, decision.position), ("ACCEPT", n + 2), "the loser re-derived")
        self.assertEqual((self.bodies()[n + 1]["obs"], self.bodies()[n + 2]["obs"]), (c, c), "from the winner's obs")
        self.assertEqual(self.classes()[n], PUBLISHED)

    def test_publisher_paused_takeover_fences_human_decides_publisher_resumes(self) -> None:
        """"Publisher paused, takeover fences, human decides, publisher resumes: its compare-and-swap from B_n fails
        against F_k"; "Exactly one compare-and-swap from B_n can succeed"."""

        first, other, n, b, c, k, fence = self.fenced()
        self.assertEqual(self.bodies()[k + 1]["obs"], fence, "settled: an observation away from B_n")
        decision = other.admit(self.decision_request(self.fence_attention(n), "REJECT"))
        self.assertEqual(decision.refused, (), decision)
        self.assertEqual(self.route(), "COORDINATE:kept-fence")
        self.assertFalse(first.publisher.compare_and_swap(n, b, c), "B_n -> C_n fails against F_k")
        self.assertEqual(self.ref(), fence)
        before = len(self.entries())
        first.admit(self.human_request())  # resumed: n is no longer pending, so it is never swapped again
        self.assertEqual([s[3] for s in first.publisher.swaps], [False])
        self.assertEqual((self.ref(), self.bodies()[before]["obs"]), (fence, fence))

    def test_fence_publisher_paused(self) -> None:
        """"Fence publisher paused: another incarnation fences again with a new fence commit"; I9: "a paused fence
        publisher thus leaves k's effect PENDING"; R104: ``pub(k) = PUBLISHED`` iff some later ``obs`` reaches
        ``F_k``."""

        first, other, n, b, c, k, fence = self.fenced(paused_fence=True)
        self.assertEqual(self.ref(), b, "k's publisher paused: the ref stays at B_n")
        self.assertEqual(self.classes()[k], PENDING, "I9: a paused fence publisher leaves k's effect PENDING")
        third = self.incarnation()
        with self.assertRaises(PublicationWaiting):
            third.admit(self.human_request())
        self.now += WAIT
        third.admit(self.human_request())
        k2 = self.fences()[-1]
        second = self.assert_fence(k2, n, b)
        self.assertNotEqual(second, fence, "distinct fences have distinct identities (§22.3)")
        self.assertEqual(self.ref(), second)
        classes = self.classes()
        self.assertEqual((classes[n], classes[k], classes[k2]), (OVERTAKEN, OVERTAKEN, PUBLISHED))
        self.assertEqual(self.state().fenced_by(k2), n, "a fence of a fence's base still fences n (L6's R77)")


# -- L6's routes reached by a real fence ------------------------------------------------------------------------------


class FenceRoutes(Lifted):
    """I10's routes and §8.3 step 7's ``NOT_SETTLED``, reached by a real fence: Admission's own fencing absorption of
    a real integration whose publisher crashed (§22.3)."""

    def test_not_settled_on_a_real_request_then_each_fence_decision(self) -> None:
        """§31.4: "Human decision while a fence is pending: rejected (NOT_SETTLED)"; §22.3: "a human decision on it is
        admissible only once n is settled", settled iff "some later admitted entry's obs is not B_n"; R78: the
        request's own entry does not count, and the refusing entry, observing ``F_k``, settles ``n``. Then I10's
        table: ``ACCEPT`` re-applies ``n`` (re-dispatch), ``REJECT`` keeps the fence (``COORDINATE:kept-fence``)."""

        for outcome, route in (("ACCEPT", "re-dispatch"), ("REJECT", "COORDINATE:kept-fence")):
            with self.subTest(outcome=outcome):
                if outcome == "REJECT":
                    self.doCleanups()
                    self.setUp()
                first, n, b, c = self.integrated(paused=True)
                other = self.incarnation()
                attention = self.fence_attention(n)
                with self.assertRaises(PublicationWaiting):
                    other.admit(self.decision_request(attention, outcome))
                self.now += WAIT
                early = self.decision_request(attention, outcome)
                refused = other.admit(early)  # the procedure fences first; the request is validated at head k
                (k,) = self.fences()
                fence = self.assert_fence(k, n, b)
                self.assertEqual(dict(refused.refused), {early["records"][0]["id"]: ("NOT_SETTLED",)}, refused)
                self.assertEqual((refused.position, self.bodies()[k + 1]["obs"]), (k + 1, fence),
                                 "the refusing entry observes F_k and settles n")
                self.assertEqual(self.route(), "human-decision:fence")
                fresh = other.admit(self.decision_request(attention, outcome))
                self.assertEqual(fresh.refused, (), fresh)
                self.assertEqual(len(fresh.admitted), 1)
                self.assertEqual(self.route(), route)

    def test_a_late_publication_after_a_real_fence(self) -> None:
        """§22.3: "Exactly one compare-and-swap from B_n can succeed ... if C_n lands first, the next entry observes
        it"; §22.2: ``late(n)`` "when pub(n) = OVERTAKEN and a later obs newly reaches C_n": a ``LATE_PUBLICATION``
        integrity finding with ``CRITICAL`` attention; I10: the fence attention is no longer derived once ``late(n)``
        holds; its ``REJECT`` derives ``COORDINATE(plan)``, answered only by an ``AMEND``, ready since L7f (R126)."""

        first, other, n, b, c, k, fence = self.fenced(paused_fence=True)
        self.assertTrue(first.publisher.compare_and_swap(n, b, c), "n's paused publisher resumes: C_n lands first")
        third = self.incarnation()
        third.admit(self.human_request())
        body = self.bodies()[k + 1]
        self.assertEqual((body["entry_kind"], body["obs"]), ("ABSORPTION", c))
        self.assertEqual(self.classes()[n], OVERTAKEN, "the fence's obs = B_n reconciled n first")
        w = self.workflow()
        late = Reports(w).late_attention(n)
        ids = {o.id for o in w.obligations}
        self.assertIn(late.id, ids, "LATE_PUBLICATION's CRITICAL attention")
        self.assertEqual(late.params, {"materiality": "CRITICAL"})
        self.assertNotIn(self.fence_attention(n), ids, "one event, one decision (N12)")
        decision = third.admit(self.decision_request(late.id, "REJECT"))
        self.assertEqual(decision.refused, (), decision)
        w = self.workflow()
        (revert,) = [o for o in w.obligations if o.kind == "COORDINATE" and "late" in o.target]
        self.assertEqual(w.briefing.decision_outcomes(revert), ["AMEND"])
        self.assertEqual(w.readiness(revert).state, "READY", "K4 removed at L7f (R126); its real AMEND: test_gate_lift_l7f")

    def test_aba_a_foreign_reset_to_B_n_after_the_swap_is_fenced(self) -> None:
        """§22.3's ABA policy: "A foreign reset of the integration ref to exactly B_n after a successful
        compare-and-swap is indistinguishable from a publication not yet applied. Every L = B_n that is not the
        publisher's first attempt is fenced, and the human decides after settlement"."""

        self.review()
        b = self.head()
        pub = self.publisher()
        admission = self.composed(pub)
        pub.after_swap = lambda: self.set_ref(b)
        decision = self.submit(admission)
        n = decision.position
        self.assertEqual(pub.swaps, [(n, b, self.cand, True)])
        self.assertEqual(self.ref(), b, "reset to exactly B_n")
        with self.assertRaises(PublicationWaiting):
            admission.admit(self.human_request())
        self.now += WAIT
        admission.admit(self.human_request())
        (k,) = self.fences()
        fence = self.assert_fence(k, n, b)
        self.assertEqual(pub.swaps, [(n, b, self.cand, True), (k, b, fence, True)], "n swapped once only")
        self.assertEqual(self.classes()[n], OVERTAKEN)
        self.assertEqual(self.route(), "human-decision:fence", "the human decides after settlement")


# -- R114: #17's integration half -------------------------------------------------------------------------------------


class Seventeen(l3d.MemoryLedger):
    """R114 (A10 §7 #17: "an implementer result with the same reason integrates only after a passing review that
    records its acceptance of the uncertainty"), through the real Admission: "a passing review lacking the matching
    memory_uncertainty is refused, so X does not integrate; one carrying it is admitted, and X integrates" (R28's
    template 5; I6's "current review judgments"). The result states ``PEM_UNAVAILABLE`` on route 1."""

    def judged(self, x: str) -> list:
        """The review's judged content (§5.10 (b)): the item's plan revision and the candidate's changed units."""

        from ssds.derivation.frames import frame_of

        from ._scenario import content

        s = self.derive().s
        frame = frame_of(s, transformation_of(s, x))
        return [content("plan.work.item", s.view.rev("plan.work.item"))] + \
            [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]

    def test_route_one(self) -> None:
        from ssds.content import ancestry as graph_of

        result, x = self.submitted()
        c = self.w().conformance(result["id"])
        self.assertEqual((c.route, c.uncertainty), (1, (self.item.id, l3d.CAUSE)))
        issued = next(i for i in self.issued if i.envelope["task_id"] == result["binding"]["task"])
        governed = l7d.init_repo(self.root / "governed")
        ledger = self.home.ledger_repository("demo")
        git(self.product, "update-ref", l7d.INTEGRATION_REF, self.head())
        admission = Admission(self.home, "demo", self.trees, ancestry=graph_of(ledger),
                              parents=commit_parents(self.product),
                              publisher=Publisher(self.product, l7d.INTEGRATION_REF, governed_product=governed,
                                                  clock=lambda: 0.0))
        cand = result["target"]["candidate"]

        def integrate():
            return admission.admit(integration_request(issued, cand, len(self.entries()) - 1, self.head()))

        req, bound, own = self.reviewer_request(x, self.verdict(x, basis=self.judged(x)))
        decision = admission.admit(req)
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",), "lacking it: refused")
        refused = integrate()
        self.assertEqual((refused.decision, refused.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)))
        self.assertEqual(Workflow(self.derive()).s.integrated, {}, "X does not integrate")
        u = {"obligation": self.item.id, "cause": l3d.CAUSE}
        req, bound, own = self.reviewer_request(x, self.verdict(x, uncertainty=u, basis=self.judged(x)))
        decision = admission.admit(req)
        self.assertIn(bound["id"], decision.admitted, "carrying it: admitted")
        accepted = integrate()
        self.assertEqual((accepted.decision, accepted.reasons), ("ACCEPT", ()), accepted)
        self.assertEqual(self.derive().s.integrated, {issued.envelope["task_id"]: accepted.position}, "X integrates")
        self.assertEqual(git(self.product, "rev-parse", l7d.INTEGRATION_REF), cand, "and is published")


# -- L7c's note N3: the composition root's retained reader ----------------------------------------------------------


class CompositionRetainedTrees(l7d.Integrating):
    """L7c's checks, K1 and the re-check's note N3: ``cli.Composition.retained_trees`` is set on the composed
    Admission and read only by a null-``obs`` recovery entry's corrupt check, so recovery needs only the replica and
    witnesses (§22.1, §22.4: "recovery lifecycle entries need only the replica and witnesses"); the composition wires
    no publisher (R109). Driven over a scratch home, as ``test_phase_f_step10b`` drives ``cli.Composition``."""

    def setUp(self) -> None:
        super().setUp()
        patch = mock.patch("ssds.cli.ssds_home", return_value=self.home.root)
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_recovery_entry_reads_the_ledger_repositorys_retained_tree(self) -> None:
        from ssds.cli import Composition

        from .test_gate_lift_l7c import RETIREMENT_FIELDS

        self.review()
        admission = self.composed()
        decision = admission.admit(self.request_for_integration())
        self.assertEqual(decision.decision, "ACCEPT", decision)
        n = decision.position
        # an accepted equivalent publication of C_n (§22.1), so the recovery's corrupt check needs trees (R100)
        equivalent = git(self.product, "commit-tree", f"{self.cand}^{{tree}}", "-p", self.head_at(n), "-m", "elsewhere")
        composition = Composition("demo", self.product)
        composed = composition.admission()
        self.assertIsNone(composed.publisher, "R109: no publisher, ref reader or clock")
        self.assertEqual(composed.retained_trees, composition.retained_trees)
        self.assertEqual(composition.retained_trees(self.cand).items(), self.trees(self.cand).items())
        other = Admission(self.home, "demo", self.trees, ancestry=self.graph, product=self.product)
        git(self.product, "update-ref", l7d.INTEGRATION_REF, equivalent)
        other.admit(self.human_request(), equivalent)
        self.assertEqual(self.last().entry["obs"], equivalent, "E becomes obs (§22.2)")
        rec = record("LINEAGE_RETIREMENT", target=None, actor=self.human(), fields=RETIREMENT_FIELDS)
        signature = sshsig(self.private, composed.lifecycle_message(rec))
        self.product.rename(self.root / "product-offline")  # the integration host is gone
        position = composed.admit_lifecycle(rec, signature, None)
        self.assertEqual((self.last().entry["obs"], composed.qualification(composed.chain()).state),
                         (None, "RETIRED"))
        self.assertEqual(position, len(self.entries()) - 1)

    def request_for_integration(self) -> dict:
        return integration_request(self.task, self.cand, len(self.entries()) - 1, self.head())

    def head_at(self, n: int) -> str:
        return self.entries()[n].entry["admission"]["base_commit"]


# -- L7e's check, B1 and N1: an adopting X stays unsupported on every branch until A12 -----------------------------


class AdoptingX(Lifted):
    """L7e's same-family check, B1: an integration of an ``X`` whose own ``A`` is not empty. I11: "An integration with
    A != {} stays SCHEMA_UNSUPPORTED ... until A12 is accepted (SD-161)"; I6's bound before A12: such a candidate
    "meets SCHEMA_UNSUPPORTED on every integration ... It is not ended ... Its item is shown waiting on 'an adopting
    integration: unsupported until A12' and is not dispatched". The fixture: a foreign widening of ``records``'
    scope, absorbed, then the item task's result adopting that delta (R32 admits it)."""

    BLOCK = l7d.item_block(kind="DOCUMENT", write_scope='["records.md", "notes.md"]', affected='["records.md"]',
                           o1_verifier='"REVIEW"', secondary="[]", dependencies="{}")

    def setUp(self) -> None:
        from ssds.content import ancestry as graph_of
        from ssds.content import decl_to_json

        l3c.PlanLedger.setUp(self)
        self.accept_plan()
        self.o = self.item_obligation()
        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('scope = [{ path = "records.md" }]',
                                                         'scope = [{ path = "records.md" }, { path = "notes.md" }]'))
        (self.product / "notes.md").write_text("notes\n")
        self.admission.absorb(self.entries(), commit(self.product, "a foreign widening"))
        key = ("records", "scope")
        absorption, value = self.derive().s.current_delta(key)
        self.element = {"absorption": absorption, "key": list(key),
                        "value": decl_to_json({key: value})["units"]["records"]["scope"]}
        self.governed = l7d.init_repo(self.root / "governed")
        self.ledger = self.home.ledger_repository("demo")
        self.graph = graph_of(self.ledger)
        self.now = 0.0
        self.notes = 0

    def submit_adopting(self, empty: bool = False) -> None:
        """The item task's result submitting ``X = (B, C, A)`` with ``A`` the widening (§7.1)."""

        self.task = self.issue_for(self.o)
        head = self.head()
        self.cand = git(self.product, "commit-tree", f"{head}^{{tree}}", "-p", head, "-m", "an empty candidate") \
            if empty else self.candidate({"records.md": "# Records\nDocumented.\n"})
        self.x = transformation_id(head, self.cand, [self.element])
        rec = record("TASK_RESULT", target={"task": self.task.envelope["task_id"], "candidate": self.cand,
                                            "base": head, "transformation": self.x, "adopts": [self.element]},
                     outcome="COMPLETE", frame={"transformation": self.x}, fields={"slots": dict(l3c.ITEM_SLOTS)})
        self.result = self.bind(rec, self.task)
        decision = self.admit(self.signed(self.task, [self.result]))
        self.assertEqual(decision.decision, "ACCEPT", decision)
        self.assertTrue(transformation_of(self.derive().s, self.x).adopts, "A is not empty")

    def assert_unsupported_and_waiting(self) -> None:
        b = self.head()
        due = self.due()
        decision = self.composed().admit(self.integrating_request())
        self.assertEqual(decision.decision, "REJECT")
        self.assertIn("SCHEMA_UNSUPPORTED", decision.reasons, "I11, SD-161")
        self.assertIsNone(self.last().entry["admission"]["integrates"], "non-merit: X is not ended (I6, F35)")
        self.assertEqual(self.last().entry["admission"]["adopted_deltas"], [])
        self.assertEqual((self.state().integrated, self.ref()), ({}, b), "nothing integrates or is published")
        w = self.workflow()
        item = w.items.of(self.o.id)
        self.assertEqual(item.pending.transformation, self.x, "not ended")
        readiness = w.readiness(item.obligation)
        self.assertEqual(readiness.state, "WAITING")
        self.assertIn("an adopting integration: unsupported until A12", readiness.waiting_on, "I6's words")
        self.assertIn("adoption", due.unmet, "I6: the Dispatcher never submits it")

    def test_the_review_of_an_adopting_x_is_decided(self) -> None:
        """L7e's check, N1: a frame record of an ``X`` whose ``A`` holds a list value (a scope) is decided, never
        raised on (step 6's frame lookup, ``Currency.locate``)."""

        self.submit_adopting()
        review_o = self.review()
        self.assertEqual(self.workflow().discharge(review_o), "DISCHARGED")

    def test_unmoved(self) -> None:
        self.submit_adopting()
        self.review()
        self.assertEqual(icommit_spec(transformation_of(self.derive().s, self.x), self.head(), self.trees,
                                      ".ssds/manifest.toml", "demo").branch, "unmoved")
        self.assert_unsupported_and_waiting()

    def test_empty(self) -> None:
        self.submit_adopting(empty=True)
        s = self.derive().s
        verdict = record("REVIEW", target={"transformation": self.x}, outcome="PASS", actor=self.human(),
                         frame={"transformation": self.x},
                         basis=[l7d.content("plan.work.item", s.view.rev("plan.work.item"))])
        attested = record("NON_AUTHORSHIP_ATTESTATION", target={"record": verdict["id"]}, outcome="NOT_AUTHOR",
                          actor=self.human())
        self.assertEqual(self.by_human(verdict, attested, attest=False).decision, "ACCEPT")
        self.assertEqual(icommit_spec(transformation_of(self.derive().s, self.x), self.head(), self.trees,
                                      ".ssds/manifest.toml", "demo").branch, "empty")
        self.assert_unsupported_and_waiting()

    def test_merge(self) -> None:
        self.submit_adopting()
        self.review()
        self.move_head("design.md", "# Design\nmoved by someone else\n")
        self.assertEqual(icommit_spec(transformation_of(self.derive().s, self.x), self.head(), self.trees,
                                      ".ssds/manifest.toml", "demo").branch, "merge")
        self.assert_unsupported_and_waiting()


class StaleRetained(Lifted):
    """L7e's same-family check, N2: ``STALE_RETAINED`` end to end. §5.10 (b): a judgment of ``X`` supports an
    integration only for the content it judged; I6's "current review judgments" (step 7, ``review_codes``); F35:
    ``STALE_RETAINED`` is a merit code, so the refusal names ``X`` and ends it (I1 end 2). The item's first
    enactment ``X1`` integrates and is published; a foreign push drifts its output, and the item is re-dispatched;
    the second task's ``X2`` (on ``B``, the head before ``X1``, changing ``notes``) is reviewed. Its work key is the
    item's (§13.4, the bound results' ``item_key``), so at the head its judged work includes ``X1``'s ``records``,
    which its review, fixed at ``X2``'s base, never judged."""

    BLOCK = l7d.item_block(kind="DOCUMENT", write_scope='["records.md", "notes.md"]',
                           affected='["records.md", "notes.md"]', o1_verifier='"REVIEW"', secondary="[]",
                           dependencies="{}")
    EXTRA_UNITS = '[[unit]]\nid = "notes"\nkind = "EVIDENCE_RECORD"\nscope = [{ path = "notes.md" }]\n'
    EXTRA_FILES = {"notes.md": "# Notes\n"}

    def keyed(self, result: dict) -> dict:
        """The result's authored work key, the item's (``producing_context`` accepts it only when equal)."""

        return with_id({**result, "binding": {**result["binding"], "item_key": self.w().items.of(self.o.id).key}})

    def submission(self, issued, files=None, slots=None):
        result, x = super().submission(issued, files, slots)
        return self.keyed(result), x

    def test_a_review_of_other_content_refuses_on_its_merits(self) -> None:
        base = self.head()
        admission, n, b, c = self.integrated()
        self.assertEqual(admission.admit(self.human_request()).decision, "ACCEPT")
        self.set_ref(self.foreign_on(c, "records.md", "# Records\ndrifted\n"))
        admission.admit(self.human_request())
        self.assertEqual(self.workflow().readiness(self.o).state, "READY", "§10.4: drift re-dispatches")
        task = self.issue_for(self.o)
        git(self.product, "checkout", "-q", "-b", "work-x2", base)
        (self.product / "notes.md").write_text("# Notes\nby the second task\n")
        cand = commit(self.product, "the second candidate")
        git(self.product, "checkout", "-q", "-")
        x = transformation_id(base, cand)
        rec = record("TASK_RESULT", target={"task": task.envelope["task_id"], "candidate": cand, "base": base,
                                            "transformation": x}, outcome="COMPLETE", frame={"transformation": x},
                     fields={"slots": dict(l3c.ITEM_SLOTS)})
        self.assertEqual(admission.admit(self.signed(task, [self.keyed(self.bind(rec, task))])).decision, "ACCEPT")
        self.task, self.cand, self.x = task, cand, x
        self.review()
        self.assertIn("review", self.due().unmet, "I6: not current review judgments, so not submitted")
        before = self.ref()
        decision = admission.admit(self.integrating_request())
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("STALE_RETAINED",)))
        self.assertEqual(self.last().entry["admission"]["integrates"], x, "a merit REJECT names X (F35)")
        self.assertEqual(self.ref(), before, "nothing published")
        item = self.workflow().items.of(self.o.id)
        self.assertIsNone(item.pending, "X ended: refused on its merits (I1 end 2)")
        self.assertEqual(self.state().integrated, {self.issued[0].envelope["task_id"]: n})


# -- R109: the dumps ---------------------------------------------------------------------------------------------------


def dump_states():
    """``(name, Workflow)`` of fixture states on a fixture copy of today's analyzer digest and of ``SHADOW_3``'s (L2's
    ``MemFlow`` and ``PemFlow``: an accepted plan, its item's result, its review and a hand-built integration), none
    of which reaches anything L7 adds: no publisher, no fence, no equivalent publication."""

    from .test_gate_lift_l2a import SHADOW_3, TODAY
    from .test_gate_lift_l2b import PemFlow
    from .test_gate_lift_l2c import MemFlow, authority

    for label, digest in (("today", TODAY), ("shadow-3", SHADOW_3)):
        for kind, flow in (("memory", lambda: MemFlow(authority(), analyzers=digest)),
                           ("document", lambda: PemFlow(analyzers=digest))):
            f = flow()
            yield f"{label}/{kind}/accepted", f.w()
            x, cand = f.submit("# Records\nDone.\n")
            yield f"{label}/{kind}/submitted", f.w()
            f.review(x, cand, "PASS")
            yield f"{label}/{kind}/reviewed", f.w()
            f.integrate(x, cand)
            yield f"{label}/{kind}/integrated", f.w()


def dump() -> str:
    """Each state's obligations as ``(kind, target, params, holder, plan)``, their readiness, and each non-gate
    obligation's brief text, canonical JSON."""

    from .test_briefs import renderer

    out = {}
    for name, w in dump_states():
        render = renderer(w)
        out[name] = [[o.kind, o.target, o.params, o.holder, o.plan, w.readiness(o).state,
                      list(w.readiness(o).waiting_on), render.brief(o).text if o.kind != "GATE" else None]
                     for o in w.obligations]
    return json.dumps(out, sort_keys=True, indent=1) + "\n"


class Dumps(unittest.TestCase):
    def test_the_dump_is_byte_identical_across_l7(self) -> None:
        """R109: "The independent dump over fixture copies of today's digest and SHADOW_3's is byte-identical across
        L7, as at L3-L6" (the design §8). The digest was generated independently by this module's ``dump()`` run
        with ``29cec8da``'s archived ``orchestrator/src`` (L6 checked, before L7a's ``9d002191``), and matched the
        working source byte for byte.

        Moved by gate-lift L8d, in its ``INTAKE`` rows only (eight, the foreign change of the PEM file at position 3):
        R148 removes R33's wait (the investigator step is ``READY``; its GR14 wait is the disposition step's, R146) and
        R149 names the classifier version in every ``INTAKE`` brief's governing-version section. With those rows
        normalised so, ``L7_DUMP_DIGEST``'s dump equals today's; nothing else moved.

        Moved by gate-lift L8f in the same eight ``INTAKE`` rows, their briefs' intake object only: R166 adds the foreign
        change's ``disposition_target`` (``{absorption: a}``) and its ``dispositions`` (none here). With those two keys
        removed, ``L8E_DUMP_DIGEST``'s dump equals today's byte for byte; nothing else moved."""

        self.assertEqual(hashlib.sha256(dump().encode()).hexdigest(), DUMP_DIGEST)


#: the dump L3-L7 kept, before L8d's R148 and R149
L7_DUMP_DIGEST = "da3f4a9060b61a738dcc2a18079aa2ba08764802b6103b2d03d46cbd6eca04df"
#: the dump L8d and L8e kept, before L8f's R166
L8E_DUMP_DIGEST = "5ad84073918811b8fcb5749dc2fc4310d5a23720f23b798e331f89649f340201"
DUMP_DIGEST = "7539ef12a65d02f2689825855295459b3e1e20285d2d8c561c22026ecf22bc96"


if __name__ == "__main__":
    unittest.main()
