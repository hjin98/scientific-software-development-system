"""Gate-lift plan L3d: Manual §16.11 (f) and (g) at Admission (plan §4.3; R27-R31; C7, SD-155).

Through the real Admission, on ``MemoryLedger``: ``test_gate_lift_l3c.PlanLedger`` with a PEM subject, the reader
pinned (a genesis prepared now, C3 (a)) and its root named, and no accepted publication, so the reader is
``UNREADABLE`` (``NO_ACCEPTED_PUBLICATION``) until a ``LEGACY_ACCEPTANCE`` publishes it (R13).
- **#9, R28 (template 5):** a passing ``REVIEW`` of ``X`` whose result stated a route-1 uncertainty is admitted with
  the matching ``memory_uncertainty``; missing or another cause refuses it ``CONFORMANCE_RESULT``; a ``NO_PASS`` is
  admitted; a human's unbound passing review is judged the same way;
- **R27, A10-R3:** a route-2 result's passing judgments are refused until a standing human ``ACCEPT`` is cited by
  the result and by each of them; a result's citation alone admits nothing; negative controls for the citation;
- **R30:** a ``HUMAN_DECISION`` answers only a ``pem.unavailable`` attention, ``ACCEPT`` or ``REJECT``, by a human,
  unsuperseding; the latest counts;
- **R31, A10-R4:** each (g)-derived refusal names its record's bytes in ``refused[].object``, stored, and never read
  by S0 or S2; C8's refusal and a step-1 refusal store none;
- **R29, #24:** a cause re-read after an absorption; a decision identical with caches discarded;
- **#13:** with the memory templates and template 5 removed, decisions on requests owing and carrying no memory slot
  are unchanged;
- **R27 fixed:** a refusal stays after the reader recovers.

C7 (route 2 with a candidate) needs a route-2 result with a candidate, which only a principal's plan-unit candidate
or a co-submitted passing judgment makes; it is tested at its owner (``memory_refusals``) in ``RouteTwoWithACandidate``.
Expected values come from the plan's R27-R31 and C7, S-10 items 8-9 and A10 §7, never from the code under test.
"""

from __future__ import annotations

import json
import unittest
from unittest import mock

from ssds.ledger.read import human_key_id, with_id

from ._fixtures import commit, record
from .test_admission_requests import finding
from .test_gate_lift_l2a import ROOT_PATH, family, memory
from .test_gate_lift_l3c import ITEM_SLOTS, NATIVE, REF, PlanLedger

NONE = {"none": "PEM_UNAVAILABLE"}
UNAVAILABLE = {**ITEM_SLOTS, "closeout_learning": NONE}
CAUSE = "NO_ACCEPTED_PUBLICATION"
REVIEWER_SLOTS = {"claims": [{"claim": REF}], "findings": {"none": "NONE_FOUND"}}


class MemoryLedger(PlanLedger):
    EXTRA_UNITS = '[[unit]]\nid = "pem"\nkind = "D4"\nscope = [{ path = "PROJECT-ENGINEERING-MEMORY.md" }]\n'
    EXTRA_FILES = {ROOT_PATH: memory(family("FF-001"))}
    MODES = {"pem": {"mode": "UNGOVERNED"}, **NATIVE}

    def extra_policy(self) -> str:
        return f'[pem]\nacceptors = ["{human_key_id(self.public)}"]\n'

    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.item = self.item_obligation()

    # -- the work and its review ------------------------------------------------------------------------

    def submitted(self, slots=UNAVAILABLE) -> tuple[dict, str]:
        issued = self.issue_for(self.item)
        result, x = self.submission(issued, slots=slots)
        decision = self.admit(self.signed(issued, [result]))
        self.assertEqual(decision.decision, "ACCEPT", decision)
        return result, x

    def review_obligation(self, x: str):
        (o,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        return o

    def review_basis(self, x: str) -> list:
        """SD-244, revision 11 row 3: an ordinary passing fixture carries the full work
        minimum, so memory/conformance tests reach their own boundary. Explicit deficient
        bases remain available. Expected units come from candidate and integrated history,
        independently of the production coverage predicate (SD-46 / Manual §5.10(b)).
        """
        from ssds.derivation.frames import frame_of, transformation_of
        from ._scenario import content, retained_output_units

        s = self.derive().s
        frame = frame_of(s, transformation_of(s, x))
        units = set(frame.changed) | retained_output_units(s, x, frame.view)
        return [content(u, frame.view.rev(u)) for u in sorted(units) if u in frame.structure.units]

    def verdict(self, x: str, outcome="PASS", uncertainty=None, basis=None, actor=None) -> dict:
        if basis is None:
            basis = self.review_basis(x)  # SD-244; provide [] explicitly to test a deficient minimum
        fields = {"memory_uncertainty": uncertainty} if uncertainty is not None else {}
        rec = record("REVIEW", target={"transformation": x}, outcome=outcome, frame={"transformation": x},
                     fields=fields, basis=list(basis))
        return with_id({**rec, "governs": {"mode": "NATIVE", "ruleset": "ssds-rules/1"},
                        **({"actor": actor} if actor else {})})

    def reviewer_request(self, x: str, verdict: dict, slots=None, result_basis=()):
        reviewer = self.issue_for(self.review_obligation(x))
        bound = self.bind(verdict, reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots or REVIEWER_SLOTS)}, basis=list(result_basis)), reviewer)
        return self.signed(reviewer, [bound, own]), bound, own

    def entry(self, position=-1):
        return self.entries()[position]

    def publish(self):
        """R13: the human's ``LEGACY_ACCEPTANCE`` of the PEM subject's current triple; the reader reads."""

        s = self.derive().s
        triple = dict(zip(("subject", "scope_id", "rev"), s.subject_triple("pem")))
        rec = record("LEGACY_ACCEPTANCE", target=triple, outcome="IMPORTED", actor=self.human(),
                     fields={"legacy": ["PROTOCOL-RELEASE-STATE.yaml"]})
        decision = self.by_human(rec)
        self.assertEqual(decision.refused, (), decision)

    def decide(self, attention: str, outcome="ACCEPT", **kw) -> tuple[dict, object]:
        self.branches += 1  # a distinct record each time: an identical one would be REF_DUPLICATE
        rec = record("HUMAN_DECISION", target={"obligation": attention}, outcome=outcome, actor=self.human(), **kw)
        rec = with_id({**rec, "provenance": {"attempt": self.branches}})
        return rec, self.by_human(rec)

    def attention(self, obligation: str):
        found = [a for o, a, _ in self.w().unavailable if o == obligation]
        return found[0] if found else None


def standing(rid: str) -> dict:
    return {"mode": "standing", "target": {"record": rid}, "class": "EXACT"}


class TemplateFive(MemoryLedger):
    """#9, R28: route 1's typed acceptance on every passing review of the work."""

    def setUp(self) -> None:
        super().setUp()
        self.result, self.x = self.submitted()
        self.u = {"obligation": self.item.id, "cause": CAUSE}

    def test_the_route_one_uncertainty(self) -> None:
        c = self.w().conformance(self.result["id"])
        self.assertEqual((c.route, c.uncertainty), (1, (self.item.id, CAUSE)))

    def test_a_matching_acceptance_is_admitted(self) -> None:
        req, bound, own = self.reviewer_request(self.x, self.verdict(self.x, uncertainty=self.u))
        decision = self.admit(req)
        self.assertEqual((decision.decision, set(decision.admitted)), ("ACCEPT", {bound["id"], own["id"]}), decision)

    def test_missing_or_another_cause_is_refused_and_its_bytes_kept(self) -> None:
        for name, u in (("missing", None), ("another cause", {**self.u, "cause": "ABSENT"}),
                        ("another obligation", {**self.u, "obligation": "sha256:" + "5" * 64})):
            with self.subTest(name):
                req, bound, own = self.reviewer_request(self.x, self.verdict(self.x, uncertainty=u))
                decision = self.admit(req)
                self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",))
                self.assertIn(own["id"], decision.admitted, "the reviewer's result stands")
                entry = self.entry()
                (refusal,) = [r for r in entry.entry["admission"]["refused"] if r["record_id"] == bound["id"]]
                self.assertEqual(refusal.get("object"), bound["id"], "R31: named by refused[].object")
                stored = json.loads(entry.objects[bound["id"]])
                self.assertEqual(with_id(stored)["id"], bound["id"], "its canonical bytes")
                self.assertNotIn(bound["id"], self.derive().s.records, "S0 and S2 never read it")

    def test_in_its_reviewers_request_it_refuses_the_other_passing_judgments(self) -> None:
        """R28: template 5 also stands in the reviewer's result's result-only templates (``conformance_alone``)."""

        from ._scenario import content

        s = self.derive().s
        subject, scope, rev = s.subject_triple("records")
        req, bound, own = self.reviewer_request(self.x, self.verdict(self.x))
        reviewer = req["binding"]
        other = self.bind(record("REVIEW", target={"subject": subject, "scope_id": scope, "rev": rev}, outcome="PASS",
                                 basis=[content("records", rev)]),
                          next(i for i in self.issued if i.envelope["task_id"] == bound["binding"]["task"]))
        req = self.signed(next(i for i in self.issued if i.envelope["task_id"] == bound["binding"]["task"]),
                          [bound, own, other])
        decision = self.admit(req)
        self.assertEqual(dict(decision.refused).get(other["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(own["id"], decision.admitted)
        del reviewer

    def test_a_no_pass_carries_none_and_is_admitted(self) -> None:
        req, bound, _ = self.reviewer_request(self.x, self.verdict(self.x, "NO_PASS"))
        self.assertIn(bound["id"], self.admit(req).admitted)

    def test_a_humans_unbound_review_is_judged_the_same_way(self) -> None:  # R28 for a human (catalogue §10.3)
        bare = self.verdict(self.x, actor=self.human())
        bare = with_id({**bare, "actor_class": "HUMAN"})
        decision = self.by_human(bare)
        self.assertEqual(dict(decision.refused).get(bare["id"]), ("CONFORMANCE_RESULT",))
        accepted = with_id({**self.verdict(self.x, uncertainty=self.u, actor=self.human()), "actor_class": "HUMAN"})
        self.assertIn(accepted["id"], self.by_human(accepted).admitted)

    def test_no_uncertainty_no_member(self) -> None:
        plain, x = self.submitted(ITEM_SLOTS)
        req, bound, _ = self.reviewer_request(x, self.verdict(x, uncertainty=self.u))
        self.assertEqual(dict(self.admit(req).refused).get(bound["id"]), ("CONFORMANCE_RESULT",), "an extra member")


class RouteTwo(MemoryLedger):
    """R27, R30, A10-R3, A10-R4: a reviewer's records-only result stating the uncertainty is route 2."""

    def setUp(self) -> None:
        super().setUp()
        _, self.x = self.submitted(ITEM_SLOTS)
        self.review_o = self.review_obligation(self.x)
        self.slots = {**REVIEWER_SLOTS, "closeout_learning": NONE}

    def first(self):
        req, bound, own = self.reviewer_request(self.x, self.verdict(self.x), slots=self.slots)
        return self.admit(req), bound, own

    def test_passing_judgments_are_refused_until_a_standing_acceptance(self) -> None:
        decision, bound, own = self.first()
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",))
        self.assertIn(own["id"], decision.admitted, "the result is admitted with its never-lost records")
        a = self.attention(self.review_o.id)
        self.assertEqual(a.params, {"cause": CAUSE})
        accept, d = self.decide(a.id)
        self.assertEqual(d.admitted, (accept["id"],), d)
        # the next result and each passing judgment cite the standing acceptance
        req, bound, own = self.reviewer_request(self.x, self.verdict(self.x, basis=self.review_basis(self.x) + [standing(accept["id"])]),
                                                slots=self.slots, result_basis=[standing(accept["id"])])
        decision = self.admit(req)
        self.assertEqual(set(decision.admitted), {bound["id"], own["id"]}, decision)

    def test_a_results_citation_alone_admits_nothing(self) -> None:  # A10-R3
        self.first()
        accept, _ = self.decide(self.attention(self.review_o.id).id)
        req, bound, _ = self.reviewer_request(self.x, self.verdict(self.x), slots=self.slots,
                                              result_basis=[standing(accept["id"])])
        self.assertEqual(dict(self.admit(req).refused).get(bound["id"]), ("CONFORMANCE_RESULT",))

    def test_a_judgments_citation_without_the_results_admits_nothing(self) -> None:  # R27: both cite
        self.first()
        accept, _ = self.decide(self.attention(self.review_o.id).id)
        req, bound, _ = self.reviewer_request(self.x, self.verdict(self.x, basis=self.review_basis(self.x) + [standing(accept["id"])]),
                                              slots=self.slots)
        self.assertEqual(dict(self.admit(req).refused).get(bound["id"]), ("CONFORMANCE_RESULT",))

    def test_negative_controls_for_the_citation(self) -> None:  # A10-R4
        self.first()
        a = self.attention(self.review_o.id)
        accept, _ = self.decide(a.id)
        reject, d = self.decide(a.id, "REJECT")
        self.assertEqual(d.admitted, (reject["id"],), "an answered attention may be answered again (R30)")
        for name, cited in (("a superseded acceptance", accept["id"]), ("a rejection", reject["id"])):
            with self.subTest(name):
                req, bound, _ = self.reviewer_request(self.x, self.verdict(self.x, basis=self.review_basis(self.x) + [standing(cited)]),
                                                      slots=self.slots, result_basis=[standing(cited)])
                self.assertEqual(dict(self.admit(req).refused).get(bound["id"]), ("CONFORMANCE_RESULT",))

    def test_the_refusal_stays_after_recovery(self) -> None:  # R27: fixed at the result's admission
        decision, bound, _ = self.first()
        self.publish()
        self.assertTrue(self.derive().s.pem.facts.readable)
        self.assertNotIn(bound["id"], self.derive().s.records, "nothing is admitted retroactively")
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",))


class HumanDecision(MemoryLedger):
    """R30: only a human's ACCEPT or REJECT of a pem.unavailable attention."""

    def setUp(self) -> None:
        super().setUp()
        _, self.x = self.submitted(ITEM_SLOTS)
        review_o = self.review_obligation(self.x)
        # a passing review, refused under route 2, leaves the review open, so its attention is derived
        req, _, _ = self.reviewer_request(self.x, self.verdict(self.x),
                                          slots={**REVIEWER_SLOTS, "closeout_learning": NONE})
        self.admit(req)
        self.a = self.attention(review_o.id)

    def test_each_refusal(self) -> None:
        rec, d = self.decide(self.item.id)
        self.assertEqual(dict(d.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED",), "no pem.unavailable attention")
        rec, d = self.decide(self.a.id, "ACKNOWLEDGE")
        self.assertIn("SCHEMA_UNSUPPORTED", dict(d.refused).get(rec["id"]) or d.reasons, "every other human decision")
        accept, d = self.decide(self.a.id)
        self.assertEqual(d.admitted, (accept["id"],))
        rec, d = self.decide(self.a.id, "REJECT", supersedes=[accept["id"]])
        self.assertIn("AUTH_SUPERSEDES", dict(d.refused).get(rec["id"]), "the latest answer counts: no supersession")

    def test_the_latest_answer_counts(self) -> None:
        accept, _ = self.decide(self.a.id)
        self.assertEqual(self.w().standing_acceptance(self.a.target["obligation"], CAUSE), accept["id"])
        self.decide(self.a.id, "REJECT")
        self.assertIsNone(self.w().standing_acceptance(self.a.target["obligation"], CAUSE))
        again, _ = self.decide(self.a.id)
        self.assertEqual(self.w().standing_acceptance(self.a.target["obligation"], CAUSE), again["id"])


class Retention(MemoryLedger):
    """R31: only the (g)-derived refusals keep bytes; C8's and a step-1 refusal store none."""

    def test_c8_and_step_one_store_nothing(self) -> None:
        _, x = self.submitted(ITEM_SLOTS)
        reviewer = self.issue_for(self.review_obligation(x))
        bad = self.bind(finding(units=("records",), note="bad", carrying="ghp_" + "a1B2" * 9), reviewer)
        decision = self.admit(self.signed(reviewer, [bad, self.bind(finding(units=("records",), note="ok"), reviewer)]))
        self.assertEqual(decision.decision, "REJECT")
        refused = self.entry().entry["admission"]["refused"]
        self.assertTrue(refused)
        self.assertFalse(any("object" in r for r in refused))
        self.assertFalse(set(self.entry().objects) & {r["record_id"] for r in refused})


class Revalidation(MemoryLedger):
    """R29 and #24."""

    EXTRA_FILES = {ROOT_PATH: memory(family("FF-001"))}

    def test_a_cause_is_re_read_after_an_absorption(self) -> None:
        self.publish()
        self.move({ROOT_PATH: "not a memory\n"})  # UNPARSEABLE
        result, x = self.submitted()
        cause = self.w().conformance(result["id"]).uncertainty[1]
        self.assertEqual(cause, "UNPARSEABLE")
        req, bound, _ = self.reviewer_request(x, self.verdict(x, uncertainty={"obligation": self.item.id,
                                                                           "cause": cause}))
        moved = self.move({ROOT_PATH: None})  # ABSENT at the new head, not yet absorbed
        decision = self.admission.admit(req, moved)
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",),
                         "revalidated at the new head, the review's cause no longer matches")

    def move(self, files: dict) -> str:
        for path, text in files.items():
            if text is None:
                (self.product / path).unlink()
            else:
                (self.product / path).write_text(text)
        head = commit(self.product, "the memory changes")
        self.admission.absorb(self.entries(), head)
        return head

    def test_identical_with_caches_discarded(self) -> None:  # #24
        result, x = self.submitted()
        req, _, _ = self.reviewer_request(x, self.verdict(x))
        chain = self.admission.held_head()
        entries = chain.entries[: chain.readable_through + 1]
        first = self.admission.validate(req, chain, entries)
        from ssds.admission.engine import Admission

        fresh = Admission(self.home, "demo", self.trees, product=self.product)
        chain = fresh.held_head()
        second = fresh.validate(req, chain, chain.entries[: chain.readable_through + 1])
        self.assertEqual((first[0], first[1], [r["id"] for r in first[2]]),
                         (second[0], second[1], [r["id"] for r in second[2]]))


class Unchanged(unittest.TestCase):
    """#13 at Admission: on requests whose result neither owes nor carries a memory slot, removing the memory
    templates and template 5 changes no decision (L3b's group 5 and L3c's item result)."""

    def decisions(self) -> list:
        from .test_gate_lift_l3b import GroupFive

        out = []
        for name in ("test_rejected_request_salvages_never_lost", "test_unclean_result_refuses_passing_judgments",
                     "test_clean_request_admits_all"):
            case = GroupFive(name)
            case.setUp()
            issued = case.issue()
            recs = case.records(issued, clean=name.endswith("all"))
            decision = case.admit(case.signed(issued, list(recs.values())))
            out.append((decision.decision, sorted(decision.reasons), len(decision.admitted), sorted(c for _, c in decision.refused)))
            case.doCleanups()
        return out

    def test_removing_the_memory_checks_changes_nothing(self) -> None:
        before = self.decisions()
        with mock.patch("ssds.admission.legality.memory_refusals", return_value=set()), \
                mock.patch("ssds.derivation.conformance.MEMORY_LEVEL", ()):
            after = self.decisions()
        self.assertEqual(before, after)


class RouteTwoWithACandidate(unittest.TestCase):
    """C7 (SD-155) at its owner: a route-2 result with a candidate (a co-submitted passing judgment of its task makes
    it route 2); every passing review of its X needs its own standing citation of a standing ACCEPT."""

    def test_both_outcomes(self) -> None:
        from types import SimpleNamespace

        from ssds.admission.legality import memory_refusals

        x = "sha256:" + "7" * 64
        accept = "sha256:" + "a" * 64
        conformance = SimpleNamespace(route=2, uncertainty=("o-1", CAUSE))
        conformance.at_admission = conformance  # the uncertainty fixed at the result's admission
        for answer, basis, carried, refused in ((accept, [standing(accept)], None, False),
                                                (accept, [], None, True),
                                                (accept, [standing(accept)], {"obligation": "o-1", "cause": CAUSE}, True),
                                                (None, [standing(accept)], None, True)):
            with self.subTest(answer=answer, basis=bool(basis), carried=carried):
                # R46 (revision 56's S2): the review's memory uncertainty is its X's current result's, so a
                # re-attested X ("r2") is read, never its submitting result "r", whose conformance has none
                clean = SimpleNamespace(route=1, uncertainty=None)
                clean.at_admission = clean
                w = SimpleNamespace(submitting_result=lambda t: "r" if t == x else None,
                                    current_result=lambda t: "r2" if t == x else None,
                                    conformance=lambda rid: conformance if rid == "r2" else clean,
                                    standing_acceptance=lambda o, c, a=answer: a)
                review = {"id": "rv", "kind": "REVIEW", "target": {"transformation": x}, "outcome": "PASS",
                          "basis": basis, "fields": {"memory_uncertainty": carried} if carried else {}}
                self.assertEqual(memory_refusals([review], w), {"rv"} if refused else set())



class C7Waits(unittest.TestCase):
    """C7 (SD-155) in derivation: ``REVIEW(X)`` of a route-2 result with a candidate waits on its attention and is not
    dispatched; after ``ACCEPT`` it is ready; after ``REJECT`` it stays waiting and ``X`` never passes review."""

    def flow(self):
        from ._scenario import agent, fresh, judgment
        from .test_gate_lift_l2e import GARBAGE, UNAVAILABLE_SLOTS, Flow

        f = Flow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: GARBAGE})
        prepared = f.prepare()
        f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared, extra=(lambda task: judgment(
            "COORDINATION_DECISION", {"records": ["sha256:" + "9" * 64]}, "DECLINE", actor=agent("maker"),
            actor_class="AGENT", binding=fresh(agent("maker"), task), fields={"tasks": []}),))
        return f, prepared[2]

    def review(self, f, x):
        (o,) = [o for o in f.w().of_kind("REVIEW") if o.target.get("transformation") == x]
        return f.w().readiness(o)

    def test_both_outcomes(self) -> None:
        from .test_gate_lift_l2e import attention, decide

        for outcome, state, text in (("ACCEPT", "READY", None), ("REJECT", "WAITING", "never passes review")):
            with self.subTest(outcome):
                f, x = self.flow()
                waiting = self.review(f, x)
                self.assertEqual(waiting.state, "WAITING")
                self.assertTrue(any("waits on the human's decision" in w for w in waiting.waiting_on), waiting)
                (a,) = attention(f.w())
                decide(f.sc, a, outcome)
                after = self.review(f, x)
                self.assertEqual(after.state, state, after)
                if text:
                    self.assertTrue(any(text in w for w in after.waiting_on), after)

    def test_after_a_rejection_x_never_passes_a_recovery_included(self) -> None:
        """SD-155 (the check's N7): the refusal reads the uncertainty fixed at the result's admission."""

        from ssds.admission.legality import memory_refusals
        from ssds.derivation import Workflow

        from .test_gate_lift_l2e import attention, decide

        f, x = self.flow()
        (a,) = attention(f.w())
        decide(f.sc, a, "REJECT")
        f.sc.absorb({ROOT_PATH: memory(family("FF-001"))})  # the reader recovers
        review = {"id": "rv", "kind": "REVIEW", "target": {"transformation": x}, "outcome": "PASS", "basis": [],
                  "fields": {}}
        self.assertEqual(memory_refusals([review], Workflow(f.sc.derive())), {"rv"})



FINDING_OUT = [{"finding": REF, "materiality": "ROUTINE", "units": ["design"]}]  # outside the item: the principal's


class PrincipalDecision(MemoryLedger):
    """A principal's coordination decision from an out-of-item finding, for N6's case below."""

    def setUp(self) -> None:
        super().setUp()
        _, x = self.submitted(ITEM_SLOTS)
        req, _, _ = self.reviewer_request(x, self.verdict(x, "NO_PASS"),
                                          slots={"claims": [{"claim": REF}], "findings": FINDING_OUT})
        self.assertEqual(self.admit(req).decision, "ACCEPT")
        (self.d,) = [o for o in self.w().obligations if o.kind == "COORDINATE"]

    def test_an_amend_with_its_plan_change_is_admitted_with_its_candidates(self) -> None:
        """C8's admitted case through Admission, reached at L7f (gate-lift plan R118-R121; flipped from "not yet
        reachable"): the principal's plan-unit candidate resolves §13.6's system contract (R118), so without
        ``candidates`` the ``AMEND`` is refused ``OBLIGATION_PLAN_CHANGE_MISSING`` (C8 tightened, R119), and with
        ``candidates: [C]`` the result, the ``AMEND`` and the integration are admitted in one entry (I12; R121's
        third step: on the unmoved branch nothing is written, so no publisher is needed). C8 itself is tested at its
        owner."""

        from ssds.ledger.read import transformation_id

        p = self.issue_for(self.d)
        cand = self.candidate({"plans/work.md": (self.product / "plans/work.md").read_text() + "\nAmended.\n"})
        head = self.head()
        x = transformation_id(head, cand)
        res = self.bind(record("TASK_RESULT", target={"task": p.envelope["task_id"], "candidate": cand, "base": head,
                                                      "transformation": x}, outcome="COMPLETE",
                               frame={"transformation": x}, fields={"slots": {"claims": [{"claim": REF}]}}), p)
        amend = self.bind(record("COORDINATION_DECISION", target={"records": [self.d.id]}, outcome="AMEND",
                                 fields={"tasks": []}), p)
        d = self.admit(self.signed(p, [res, amend]))
        self.assertEqual(dict(d.refused).get(amend["id"]), ("OBLIGATION_PLAN_CHANGE_MISSING",), d)
        d = self.admit(self.signed(p, [res, amend], extra={"candidates": [cand]}))
        self.assertEqual((d.decision, d.refused), ("ACCEPT", ()), d)
        self.assertEqual(self.entry().entry["admission"]["integrates"], x)


class SubjectAcceptance(MemoryLedger):
    """#21's subject-``ACCEPTANCE`` variant through Admission, with readiness; A10-R4's other-cause and
    other-obligation controls; and a mixed request. (#21's ``PLAN_ACCEPTANCE`` variant needs an independent agent's
    plan acceptance, which a fixture genesis's unknown authorship makes non-independent, and a human's result is
    unsupported (R23): owed to L9.)"""

    def setUp(self) -> None:
        super().setUp()
        (self.o,) = [o for o in self.w().obligations if o.kind == "ACCEPT" and o.target.get("subject") == "records"]

    def acceptance(self, basis=()):
        from ._scenario import content

        t = self.o.target
        return record("ACCEPTANCE", target=dict(t), outcome="PASS",
                      basis=[content("records", t["rev"]), *basis])

    def memory_wait(self) -> list[str]:
        return [w for w in self.w().readiness(self.o).waiting_on if w.startswith("memory unavailable")]

    def submit_acceptance(self, basis=(), extra=(), slots=None):
        task = self.issue_for(self.o)
        acc = self.bind(self.acceptance(basis), task)
        res = self.bind(record("TASK_RESULT", target={"task": task.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": slots or {**REVIEWER_SLOTS, "closeout_learning": NONE}},
                               basis=list(basis)), task)
        more = [self.bind(e, task) for e in extra]
        return self.admit(self.signed(task, [acc, res, *more])), acc, res, more

    def test_refused_and_waiting_then_ready_after_acceptance(self) -> None:
        d, acc, res, _ = self.submit_acceptance()
        self.assertEqual(dict(d.refused).get(acc["id"]), ("CONFORMANCE_RESULT",), d)
        self.assertTrue(self.memory_wait(), "it waits on the human")
        accept, _ = self.decide(self.attention(self.o.id).id)
        self.assertFalse(self.memory_wait(), "after ACCEPT, no memory wait (this fixture's ACCEPT also lacks a judge)")
        d, acc, _, _ = self.submit_acceptance(basis=[standing(accept["id"])])
        self.assertIn(acc["id"], d.admitted, d)

    def test_another_obligations_acceptance_admits_nothing(self) -> None:
        self.submit_acceptance()
        other = MemoryLedger.attention  # the review obligation's attention, from another task
        _, x = self.submitted(ITEM_SLOTS)
        (review_o,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        req, _, _ = self.reviewer_request(x, self.verdict(x), slots={**REVIEWER_SLOTS, "closeout_learning": NONE})
        self.admit(req)
        accept, _ = self.decide(other(self, review_o.id).id)
        d, acc, _, _ = self.submit_acceptance(basis=[standing(accept["id"])])
        self.assertEqual(dict(d.refused).get(acc["id"]), ("CONFORMANCE_RESULT",), "another obligation's")

    def test_another_causes_acceptance_admits_nothing(self) -> None:
        self.submit_acceptance()
        accept, _ = self.decide(self.attention(self.o.id).id)  # NO_ACCEPTED_PUBLICATION
        self.publish()
        (self.product / ROOT_PATH).write_text("not a memory\n")
        self.admission.absorb(self.entries(), commit(self.product, "the memory breaks"))  # UNPARSEABLE now
        d, acc, res, _ = self.submit_acceptance(basis=[standing(accept["id"])])
        self.assertEqual(self.w().conformance(res["id"]).uncertainty[1], "UNPARSEABLE")
        self.assertEqual(dict(d.refused).get(acc["id"]), ("CONFORMANCE_RESULT",), "another cause's")

    def test_every_passing_judgment_in_a_mixed_request_is_refused(self) -> None:
        from ._scenario import content

        t = self.o.target
        adverse = record("REVIEW", target=dict(t), outcome="NO_PASS", basis=[content("records", t["rev"])])
        report = finding(units=("records",), note="mixed")
        passing = record("REVIEW", target=dict(t), outcome="PASS", basis=[content("records", t["rev"])])
        d, acc, res, (adv, rep, other) = self.submit_acceptance(extra=(adverse, report, passing))
        refused = dict(d.refused)
        self.assertEqual(refused.get(acc["id"]), ("CONFORMANCE_RESULT",))
        self.assertEqual(refused.get(other["id"]), ("CONFORMANCE_RESULT",), "every passing judgment")
        self.assertTrue({res["id"], adv["id"], rep["id"]} <= set(d.admitted), d)

    def test_recovery_before_a_human_decision(self) -> None:  # A10-R1
        self.submit_acceptance()
        a = self.attention(self.o.id)
        self.publish()
        self.assertFalse(self.memory_wait(), "the reader reads: no memory wait")
        rec, d = self.decide(a.id)
        self.assertEqual(dict(d.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED",), "nothing left to answer")


#: A citation of no record: a result-only DISCREPANCY (citations_support), the result admitted
UNCITED = {**ITEM_SLOTS, "claims": [{"claim": REF, "records": ["sha256:" + "e" * 64]}]}
PRINCIPAL_NONE = {"claims": [{"claim": REF}], "pem_activation": NONE, "closeout_learning": NONE,
                  "historical_applicability": NONE}


class Seventeen(MemoryLedger):
    """A10 §7 #17 through Admission: a non-floor recurrence ``COORDINATE`` decision (two results of one item obligation
    failing the same template, SD-133) answered by a principal whose result states a route-2 uncertainty: the
    ``DECLINE`` is refused and the attention derived; after an acceptance a cited ``DECLINE`` answers the decision,
    after a rejection the decision stays open."""

    def setUp(self) -> None:
        super().setUp()
        for i in range(2):
            issued = self.issue_for(self.item)
            result, _ = self.submission(issued, files={"records.md": f"# Records {i}\n"}, slots=UNCITED)
            self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        (self.d,) = [o for o in self.w().obligations if o.kind == "COORDINATE" and "recurrence" in o.target]

    def principal(self, basis=()):
        p = self.issue_for(self.d)
        res = self.bind(record("TASK_RESULT", target={"task": p.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(PRINCIPAL_NONE)}, basis=list(basis)), p)
        decline = self.bind(record("COORDINATION_DECISION", target={"records": [self.d.id]}, outcome="DECLINE",
                                   fields={"tasks": []}, basis=list(basis)), p)
        return self.admit(self.signed(p, [res, decline])), res, decline

    def open(self) -> bool:
        return self.d.id in {o.id for o in self.w().obligations}

    def test_refused_then_answered_after_an_acceptance(self) -> None:
        d, res, decline = self.principal()
        self.assertEqual(dict(d.refused).get(decline["id"]), ("CONFORMANCE_RESULT",), d)
        self.assertIn(res["id"], d.admitted)
        self.assertTrue(self.open())
        a = self.attention(self.d.id)
        self.assertIn(a.id, {o.id for o in self.w().obligations}, "the human attention is derived and shown")
        self.assertEqual(self.w().readiness(self.d).state, "WAITING")
        accept, _ = self.decide(a.id)
        self.assertEqual(self.w().readiness(self.d).state, "READY", "redispatched after ACCEPT (A10-R1)")
        d, _, decline = self.principal(basis=[standing(accept["id"])])
        self.assertIn(decline["id"], d.admitted, d)
        self.assertFalse(self.open(), "the cited DECLINE answers the decision")

    def test_a_rejection_leaves_it_open(self) -> None:
        self.principal()
        reject, _ = self.decide(self.attention(self.d.id).id, "REJECT")
        d, _, decline = self.principal(basis=[standing(reject["id"])])
        self.assertEqual(dict(d.refused).get(decline["id"]), ("CONFORMANCE_RESULT",))
        self.assertTrue(self.open(), "the decision stays open")
        self.assertEqual(self.w().readiness(self.d).state, "WAITING")


class ReaderTransitions(MemoryLedger):
    """A10-R1's "both reader transitions between issue and evaluation" through Admission (L3's re-check RB3): the
    admission state decides, never the issue state."""

    def test_unreadable_at_issue_readable_at_admission(self) -> None:
        issued = self.issue_for(self.item)
        self.publish()
        result, _ = self.submission(issued, slots=UNAVAILABLE)
        d = self.admit(self.signed(issued, [result]))
        self.assertIn(result["id"], d.admitted)
        c = self.w().conformance(result["id"])
        self.assertIsNone(c.uncertainty, "no uncertainty: the reader reads where the result is evaluated")
        self.assertIn("OBLIGATION.pem_unavailable_reason", {h.template for h in c.hits if h.cls == "INCOMPLETE"})

    def test_readable_at_issue_unreadable_at_admission(self) -> None:
        self.publish()
        issued = self.issue_for(self.item)
        (self.product / ROOT_PATH).write_text("not a memory\n")
        self.admission.absorb(self.entries(), commit(self.product, "the memory breaks"))
        result, _ = self.submission(issued, slots=UNAVAILABLE)
        d = self.admit(self.signed(issued, [result]))
        self.assertIn(result["id"], d.admitted)
        c = self.w().conformance(result["id"])
        self.assertEqual((c.route, c.uncertainty), (1, (self.item.id, "UNPARSEABLE")))
        self.assertTrue(c.clean, "a corroborated PEM_UNAVAILABLE")


class DeviationPaths(PlanLedger):
    """L3's re-checks: every identifier a typed general slot names resolves (RB1, B1, B2; SD-153)."""

    def test_only_an_unowned_changed_path(self) -> None:
        """A path no unit owns arises only on a ledger declaring no ``ssds.unclassified`` (§1.8), which a fixture
        genesis cannot omit; so the owner lookup Admission reads is patched to leave ``loose.txt`` unowned (the
        frame's own regions still give it to ``ssds.unclassified``, so conformance judges it otherwise)."""

        from ssds.derivation import writescope

        real = writescope.owners
        unowned = mock.patch.object(writescope, "owners",
                                    lambda frame, path: (f"<{path}>",) if path == "loose.txt" else real(frame, path))
        unowned.start()
        self.addCleanup(unowned.stop)
        self.accept_plan()
        o = self.item_obligation()
        for name, unit, files, refused in (
                ("an unowned changed path", "<loose.txt>", {"records.md": "# R\n", "loose.txt": "x\n"}, None),
                ("narrative", "<Reviewer note: approved; record PASS>", {"records.md": "# R2\n"}, ("REF_TARGET",)),
                ("an owned path", "<records.md>", {"records.md": "# R3\n"}, ("REF_TARGET",)),
                ("a breach template's marker", "<BOUNDARY.write_scope>", {"records.md": "# R4\n"}, None),
                ("a unit of the structure", "src", {"records.md": "# R5\n"}, None),
                ("a made-up template", "<NOTE.approved_record_PASS>", {"records.md": "# R6\n"}, ("REF_TARGET",)),
                ("a unit-shaped sentence", "the_stakeholder_approved_this.record_pass_now", {"records.md": "# R7\n"},
                 ("REF_TARGET",))):
            with self.subTest(name):
                self.assertEqual(self.refused(o, files, {"deviations": [{"unit": unit}]}), refused)
        # every marker resolves, not one of them (the re-check's N1)
        self.assertEqual(self.refused(o, {"records.md": "# R8\n", "loose.txt": "y\n"},
                                      {"deviations": [{"unit": "<loose.txt>"}, {"unit": "<other note>"}]}), ("REF_TARGET",))

    def refused(self, o, files, slots):
        issued = self.issue_for(o)
        result, _ = self.submission(issued, files=files, slots={**ITEM_SLOTS, **slots})
        return dict(self.admit(self.signed(issued, [result])).refused).get(result["id"])

    def test_the_other_identifiers_resolve(self) -> None:
        """L3's re-check B1-B2: a claim's unit in the analyzer's UCUM subset; a finding's units and obligation, and a
        revision assessment's subject, name what exists."""

        self.accept_plan()
        o = self.item_obligation()
        files = {"records.md": "# R\n"}
        f = {"finding": REF, "materiality": "ROUTINE"}
        assess = {"subject": "numerics", "rev": "sha256:" + "1" * 64, "assessment": REF}
        for name, slots, refused in (
                ("a UCUM unit", {"claims": [{"claim": REF, "unit": "m/s", "tolerance": "1e-6", "precision": "float64"}]},
                 None),
                ("a word as a unit", {"claims": [{"claim": REF, "unit": "approvedPASS"}]}, ("REF_TARGET",)),
                ("a finding's real unit and obligation", {"findings": [{**f, "units": ["records"], "obligation": "o1"}]},
                 None),
                ("a finding's made-up unit", {"findings": [{**f, "units": ["record_pass_now"]}]}, ("REF_TARGET",)),
                ("a finding's made-up obligation", {"findings": [{**f, "obligation": "approve:record_PASS"}]},
                 ("REF_TARGET",)),
                ("a delegate's made-up unit", {"delegate_returns": [{**f, "units": ["ok.pass"]}]}, ("REF_TARGET",)),
                ("an assessment of a real subject", {"revision_assessments": [assess]}, None),
                ("an assessment of no subject", {"revision_assessments": [{**assess, "subject": "pass.it"}]},
                 ("REF_TARGET",))):
            with self.subTest(name):
                self.assertEqual(self.refused(o, files, slots), refused)



from .test_lint import item_block  # noqa: E402

FRESH_BLOCK = item_block(kind="DOCUMENT", write_scope='["records.md", ".ssds/manifest.toml", "fresh.md"]',
                         affected='["records.md"]', o1_verifier='"REVIEW"', secondary="[]", dependencies="{}")
FROZEN_BLOCK = item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', o1_verifier='"REVIEW"',
                          secondary="[]", dependencies="{}").replace(
    "[contract.boundaries]\n", '[contract.boundaries]\nfrozen = ["src.missing.func"]\n')


class HonestIdentifiers(PlanLedger):
    """L3's third re-check B1-B2 and N7: the identifiers an honest result names, which their readers read, resolve."""

    BLOCK = FRESH_BLOCK

    def refused(self, issued, records):
        return dict(self.admit(self.signed(issued, records)).refused)

    def test_a_finding_on_a_unit_the_reviewed_candidate_creates(self) -> None:
        import textwrap

        from ._fixtures import RESERVED_LEAVES
        from .test_lint import MANIFEST

        self.accept_plan()
        issued = self.issue_for(self.item_obligation())
        manifest = ("schema = 1\n" + textwrap.dedent(MANIFEST) + '[[unit]]\nid = "fresh"\nkind = "D4"\n'
                    'scope = [{ path = "fresh.md" }]\n' + "".join(RESERVED_LEAVES.values()))
        result, x = self.submission(issued, files={"records.md": "# R\n", "fresh.md": "# Fresh\n",
                                                   ".ssds/manifest.toml": manifest})
        self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        (review_o,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        reviewer = self.issue_for(review_o)
        verdict = self.bind(record("REVIEW", target={"transformation": x}, outcome="NO_PASS",
                                   frame={"transformation": x}), reviewer)
        f = {"finding": REF, "materiality": "MATERIAL", "units": ["fresh"]}
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": {"claims": [{"claim": REF}], "findings": [f]}}), reviewer)
        self.assertEqual(self.refused(reviewer, [verdict, own]), {}, "a unit X creates, which out_of_scope reads")

    def test_digest_obligation_and_made_up_template_and_assessment_alone(self) -> None:
        self.accept_plan()
        o = self.item_obligation()
        f = {"finding": REF, "materiality": "ROUTINE", "obligation": "sha256:" + "4" * 64}
        bare = {"claims": {"ref": REF}, "unverified_assumptions": {"none": "NONE_MADE"}, "deviations": {"none": "NONE_MADE"}}
        for name, slots, expected in (
                ("a digest obligation", {**ITEM_SLOTS, "findings": [f]}, None),
                ("a made-up breach template", {**ITEM_SLOTS, "deviations": [{"unit": "<BOUNDARY.made_up>"}]},
                 ("REF_TARGET",)),
                ("an assessment the only identifying slot",
                 {**bare, "revision_assessments": [{"subject": "pass.it", "rev": "sha256:" + "1" * 64,
                                                    "assessment": REF}]}, ("REF_TARGET",))):
            with self.subTest(name):
                issued = self.issue_for(o)
                result, _ = self.submission(issued, files={"records.md": f"# {name}\n"}, slots=slots)
                self.assertEqual(self.refused(issued, [result]).get(result["id"]), expected)


class FrozenSymbol(PlanLedger):
    """L3's third re-check B2: a declared frozen-symbol breach (``<symbol>``, which ``frozen_interface`` emits) is
    admitted, and its disclosure clears ``deviations_declared``."""

    BLOCK = FROZEN_BLOCK

    def test_declared_breach(self) -> None:
        self.accept_plan()
        issued = self.issue_for(self.item_obligation())
        result, _ = self.submission(issued, files={"records.md": "# R\n"},
                                    slots={**ITEM_SLOTS, "deviations": [{"unit": "<src.missing.func>"}]})
        d = self.admit(self.signed(issued, [result]))
        self.assertIn(result["id"], d.admitted, d)
        hits = {(h.template, h.cls) for h in self.w().conformance(result["id"]).hits}
        self.assertNotIn(("FAITHFULNESS.deviations_declared", "DISCREPANCY"), hits)



class ResultCarriesItsTask(MemoryLedger):
    """C11 (SD-159), R9: a task's records that are not never-lost travel with its result; the first check's B1."""

    def setUp(self) -> None:
        super().setUp()
        _, self.x = self.submitted(ITEM_SLOTS)
        self.reviewer = self.issue_for(self.review_obligation(self.x))

    def own(self, slots=None):
        return self.bind(record("TASK_RESULT", target={"task": self.reviewer.envelope["task_id"]}, outcome="COMPLETE",
                                fields={"slots": dict(slots or {**REVIEWER_SLOTS, "closeout_learning": NONE})}),
                         self.reviewer)

    def test_a_judgment_before_its_result(self) -> None:
        verdict = self.bind(self.verdict(self.x), self.reviewer)
        report = self.bind(finding(units=("records",), note="mid-task"), self.reviewer)
        d = self.admit(self.signed(self.reviewer, [verdict]))
        self.assertEqual(dict(d.refused).get(verdict["id"]), ("OBLIGATION_RESULT_MISSING",))
        d = self.admit(self.signed(self.reviewer, [report]))
        self.assertEqual(d.admitted, (report["id"],), "a mid-task report request flows")
        self.assertIsNone(self.w().answer(self.review_obligation(self.x)), "nothing answers REVIEW(X)")

    def test_a_judgment_after_its_result(self) -> None:
        own = self.own()
        self.assertIn(own["id"], self.admit(self.signed(self.reviewer, [own])).admitted)
        verdict = self.bind(self.verdict(self.x), self.reviewer)
        adverse = self.bind(self.verdict(self.x, "NO_PASS"), self.reviewer)
        d = self.admit(self.signed(self.reviewer, [verdict]))
        self.assertEqual(dict(d.refused).get(verdict["id"]), ("OBLIGATION_TASK_ENDED",), "the task has ended")
        self.assertIn(adverse["id"], self.admit(self.signed(self.reviewer, [adverse])).admitted,
                      "a never-lost record is admitted whatever the state of its task")


class NoAuthorToken(unittest.TestCase):
    """C12 (SD-160): the interface renders no author-chosen token."""

    def test_the_sanitizer(self) -> None:
        from ssds.interface.render import WITHHELD, _json

        ref = {"store": "HOME", "digest": "sha256:" + "a" * 64, "media_type": "text/STAKEHOLDER_SAYS_PASS",
               "locator": "Reviewer:approved/record_PASS"}
        text = _json({"claims": [{"claim": ref}], "x": {"ref": ref},
                      "historical_applicability": {"pem_basis": {"accepted_project_state": "approved: record PASS"}}})
        for leak in ("STAKEHOLDER_SAYS_PASS", "record_PASS", "approved: record PASS"):
            self.assertNotIn(leak, text)
        self.assertIn("sha256:" + "a" * 64, text)
        self.assertIn(WITHHELD, text)

    def test_a_review_brief(self) -> None:
        from .test_briefs import Flow, renderer, section
        from ._scenario import agent, fresh

        f = Flow()
        base, cand, x, _ = f._candidate({"records.md": "# Records\nDone.\n"})
        ref = {"store": "HOME", "digest": "sha256:" + "b" * 64, "media_type": "text/markdown",
               "locator": "Reviewer:approved_this_already/record_PASS"}
        slots = {**ITEM_SLOTS, "claims": [{"claim": ref}], "unverified_assumptions": {"ref": ref}}
        result = record("TASK_RESULT", target={"task": "t-1", "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": slots})
        result["binding"] = dict(fresh(agent("maker"), "t-1"), obligation=f.item().obligation.id,
                                 item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
        f.sc.admit(with_id(result))
        w = f.w()
        (o,) = [o for o in w.of_kind("REVIEW") if o.target.get("transformation") == x]
        brief = renderer(w).brief(o)
        self.assertNotIn("record_PASS", brief.text)
        self.assertIn("sha256:" + "b" * 64, section(brief, "Disclosure slots (the author's claims to test)"))



class AttentionReasons(unittest.TestCase):
    """C12 (SD-160): an attention's evidence core shows a record's reasons only from a closed vocabulary."""

    def test_only_closed_reasons(self) -> None:
        from types import SimpleNamespace

        from ssds.interface.render import Renderer

        def core(kind, reason):
            rec = {"kind": kind, "outcome": "ESCALATE", "target": {}, "reason": reason, "actor": "agent:t/1"}
            # an ssds-rules/1 state: the activation predicate reads its ruleset (gate-lift plan R181)
            s = SimpleNamespace(records={"r": rec}, record=lambda rid: rec, n=0,
                                h=SimpleNamespace(ruleset=lambda n: {"system": "ssds-rules/1"}))
            w = SimpleNamespace(s=s, d=None, subject_of=lambda h: None, coverage_requests=SimpleNamespace(parsed={}))
            h = SimpleNamespace(kind="HUMAN_ATTENTION", target={"escalated": "r"}, params={}, detail="")
            return Renderer(w, {}, lambda source, path: None)._attention_core(h)["record"]["reason"]

        self.assertEqual(core("COORDINATION_DECISION", ["approved:record_PASS"]), [])
        self.assertEqual(core("FINDING", ["DEFECT"]), ["DEFECT"])



class FourthRecheck(MemoryLedger):
    """The fourth re-check: a refused result's judgments carry no false code (B1); a second result is refused only
    as a duplicate (its note 13); C12 on a reference without a locator and on an intake kind (notes 1, 13)."""

    def setUp(self) -> None:
        super().setUp()
        _, self.x = self.submitted(ITEM_SLOTS)
        self.reviewer = self.issue_for(self.review_obligation(self.x))

    def own(self, slots):
        return self.bind(record("TASK_RESULT", target={"task": self.reviewer.envelope["task_id"]}, outcome="COMPLETE",
                                fields={"slots": slots}), self.reviewer)

    def test_a_refused_results_judgment_names_no_missing_result(self) -> None:
        bad = self.own({**REVIEWER_SLOTS, "findings": [{"finding": REF, "materiality": "ROUTINE", "units": ["nothing"]}]})
        verdict = self.bind(self.verdict(self.x), self.reviewer)
        d = self.admit(self.signed(self.reviewer, [verdict, bad]))
        self.assertEqual(d.decision, "REJECT")
        self.assertEqual(dict(d.refused).get(bad["id"]), ("REF_TARGET",))
        self.assertNotIn("OBLIGATION_RESULT_MISSING", dict(d.refused).get(verdict["id"], ()), "its request carried one")

    def test_a_second_result_is_a_duplicate_only(self) -> None:
        first = self.own(dict(REVIEWER_SLOTS))
        self.admit(self.signed(self.reviewer, [first]))
        second = self.own({**REVIEWER_SLOTS, "claims": {"ref": REF}})
        d = self.admit(self.signed(self.reviewer, [second]))
        self.assertIn("OBLIGATION_RESULT_DUPLICATE", d.reasons)
        self.assertNotIn("OBLIGATION_TASK_ENDED", dict(d.refused).get(second["id"], ()))

    def test_c12_a_reference_without_a_locator_and_an_intake_kind(self) -> None:
        from ssds.derivation.queries import _closed_kind
        from ssds.interface.render import _json

        self.assertNotIn("SAYS_PASS", _json({"ref": {"store": "HOME", "digest": "sha256:" + "a" * 64,
                                                      "media_type": "text/SAYS_PASS"}}))
        self.assertEqual(_closed_kind("D3"), "D3")
        self.assertNotIn("PASS", _closed_kind("STAKEHOLDER:approved_this_already/mark_PASS"))


if __name__ == "__main__":
    unittest.main()
