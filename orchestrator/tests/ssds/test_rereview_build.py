"""REREVIEW, slice 1 of the REREVIEW/A20/A21 build: A13's form 1, A20's form 2 and S-45's precedence on
``ssds-rules/4``.

Governing SSDP 7.2.1. The detailing is ``workplans/active/SSDS-8.0-G2-REREVIEW-DETAILING-DRAFT.md`` revision 3c; its
§7.2 and §7.3 define the cells named in each docstring (RR-n, A20-n). The authority is catalogue §10.2's ``REREVIEW``
row (A13 as A20 amends it), the G2 register's revision 11 row 2 (b), S-30 and S-45, and SD-299 to SD-301, SD-307 and
SD-309. Every ``/4`` cell runs at schema 1 (``Build4``) and on activated schema 2 (``Build4Schema2``), as R11
requires. ``Frozen1``, ``Frozen2`` and ``Frozen3`` are RR-14 and A20-7 on ``/1`` to ``/3``.

Every step goes through signed scratch Admission and the real derivation, Dispatcher, Admission, Judgments and brief
owners, with no seeded facts and no patched owners. Records are synthetic signed fixture trajectories for developers
and reviewers. The probe module ``test_rereview_slice0_probe`` holds the converted RR-1 to RR-3, RR-10 and RR-13
cells and A20-1's, A20-2's, A20-4's and A20-5's history premises.
"""
import json
from unittest import TestCase

from ssds.derivation.state import P
from ssds.dispatcher import select_judge
from ssds.interface.render import Renderer
from ssds.ledger.read import L8I_RULESET, L8KN_RULESET, read_chain, with_id

from . import test_gate_lift_g2r11_item_level as g2r11
from ._fixtures import record
from .test_rereview_slice0_probe import Dispatch, HistoryTools, ItemLevelBuild4, Schema2
from ._rr_replay import assert_replay
from ._deployed_plan import DeployedItemLevel
from .test_gate_lift_l3c import REF
from .test_gate_lift_l8b import partition_spent
from .test_gate_lift_l9c import NONE_FOUND
from .test_lint import item_block, plan_text


def adverse_slots(part=None):
    finding = {"finding": REF, "materiality": "ROUTINE", "units": ["records"],
               **({"part": part} if part is not None else {})}
    return {"claims": [{"claim": REF}], "findings": [finding]}


class Tools(Dispatch, HistoryTools):
    """Steps over the item-level fixture (``self.o`` the item-level ``REVIEW``, ``self.target`` its target)."""

    def rereviews(self, w=None):
        w = w or self.w()
        return [o for o in w.obligations if o.kind == "REREVIEW"]

    def the_rereview(self, lost):
        """Exactly one ``REREVIEW(target, lost)``, ``READY``, ``REVIEWER``, the item's plan, ``/4``'s contract."""
        w = self.w()
        found = self.rereviews(w)
        self.assertEqual([(o.target, o.params, o.holder) for o in found], [(self.target, {"lost": lost}, "REVIEWER")])
        (o,) = found
        self.assertEqual((o.plan, w.readiness(o).state), (w.items.all[0].plan, "READY"))
        self.assertEqual(w.contract_revision(o), {"system": "REREVIEW", "version": "ssds-rules/4"})
        return o

    def revalidations(self, w=None):
        w = w or self.w()
        return [(o.target["record"], o.holder) for o in w.obligations
                if o.kind == "REVALIDATE" and o.params.get("for") == self.o.id]

    def route_4_decision(self):
        (d,) = [o for o in self.w().items.all[0].route.decisions if o.target.get("condition") == "item-level-no-part"]
        return d

    def a22_work_new_part(self, partition, index, files, *, human=False):
        from ssds.dispatcher.requests import integration_due, integration_request
        from ._scenario import attested

        item = next(i for i in self.w().items.all if i.unit == "plan.work.item")
        part = next(p for p in item.parts if p.share[:2] == (partition, index))
        issued = self.issue_for(part.obligation)
        result, x = self.part_result(issued, files)
        self.admitted(self.put(self.signed(issued, [result])))
        verdict = self.part_verdict(x)
        if human:
            verdict = with_id({**verdict, "actor": self.human(), "actor_class": "HUMAN"})
            self.admitted(self.by_human(*attested(verdict)))
        else:
            req, _, _ = self.reviewer_request(x, verdict, slots=NONE_FOUND)
            self.admitted(self.put(req))
        due = integration_due(self.w(), x)
        self.assertTrue(due.due, due)
        got = self.put(integration_request(issued, result["target"]["candidate"],
                                           len(self.entries()) - 1, self.head()))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)

    def adjudicate(self, challenge_id, outcome):
        adjudication = record("ADJUDICATION", target={"record": challenge_id}, outcome=outcome, actor=self.human())
        attested = record("NON_AUTHORSHIP_ATTESTATION", target={"record": adjudication["id"]}, outcome="NOT_AUTHOR",
                          actor=self.human())
        self.human_signed([adjudication, attested])
        return adjudication

    def revoked(self, rid):
        """``Revocation.revoke``, returning the challenge and its ``UPHELD`` adjudication."""
        c = self.challenge(rid)
        return c, self.adjudicate(c["id"], "UPHELD")

    def re_review(self, o, outcome="PASS", issued=None, part=None):
        """A reviewer's covering review bound to ``o`` on its task: (receipt, the review)."""
        slots = NONE_FOUND if outcome == "PASS" else adverse_slots(part)
        got, bound, _ = self.by_reviewer(o, self.item_verdict(self.target, outcome), slots=slots, issued=issued)
        return got, bound

    def stale_signed(self, issued, records, position):
        """The task's signed request with its base at ``position`` (an earlier head), not the current one."""
        req = self.request(list(records), base_position=position)
        req["binding"] = issued.binding(req)
        return req

    def early_result_refused(self, o, issued, issued_at):
        """§6: a result from a task issued while ``o`` was derived, now not derived: ``AUTH_ENVELOPE`` at a base
        where it is not derived (an envelope check, so the whole request is rejected with it as the request's
        reason), ``OBLIGATION_NOT_DERIVED`` at a base where it still was (likewise the request's reason)."""
        verdict = self.item_verdict(self.target)
        bound = self.bind(verdict, issued)
        own = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(NONE_FOUND)}), issued)
        got = self.put(self.signed(issued, [bound, own]))
        self.assertEqual((got.decision, got.reasons, got.admitted), ("REJECT", ("AUTH_ENVELOPE",), ()), got)
        self.assertNotIn(bound["id"], self.state().records)
        bound = self.bind(with_id({**verdict, "provenance": {"attempt": 2}}), issued)
        own = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(NONE_FOUND)}), issued)
        got = self.put(self.stale_signed(issued, [bound, own], issued_at))
        self.assertEqual((got.decision, got.reasons, got.admitted), ("REJECT", ("OBLIGATION_NOT_DERIVED",), ()), got)
        self.assertNotIn(bound["id"], self.state().records)

    def absorbed_back(self):
        """RR-11's ``UNKNOWN`` premise through signed Admission (build repair of the Sol review's blocker 2, B3):
        two foreign pushes, each absorbed by Admission (catalogue §8.6), move part ``o1``'s output ``records`` away
        and then back to the revision its integration produced. ``History.produced`` folds every position that
        changed a unit to a revision, so that revision now has two producers: the part's integration (its maker)
        and the second absorption, whose producer is unrecorded (``UNKNOWN``). No output moved at the head, the
        parts and the item-level target are unchanged, and the item-level ``REVIEW``'s judged authors gain
        ``UNKNOWN`` (``Workflow.judged_authors``' integrated-target branch)."""
        w = self.w()
        outputs = [dict(p.outputs) for p in w.items.all[0].parts]
        rev = outputs[0]["records"]
        before = w.judged_authors(self.o)
        self.assertNotIn("UNKNOWN", before)
        self.foreign({"records.md": "# Records\nmoved by someone else\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        self.assertNotEqual(self.w().s.cur("records"), rev, "the first absorption moves the output")
        self.foreign({"records.md": "# Records\nThe part.\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        w = self.w()
        item = w.items.all[0]
        self.assertEqual((w.s.cur("records"), [dict(p.outputs) for p in item.parts], item.item_level_target),
                         (rev, outputs, self.target), "back on the integrated revision: no output moved (C3)")
        producers = [actors for _, actors in w.s.h.produced("records", rev, w.s.n)]
        self.assertEqual(len(producers), 2)
        self.assertEqual((producers[0], producers[1]), (before, frozenset({"UNKNOWN"})))
        self.assertEqual(w.judged_authors(self.o), before | {"UNKNOWN"})

    def plan_humans(self):
        """The humans the item-level ``REVIEW``'s domain names, sorted: the fixture's two."""
        w = self.w()
        return tuple(sorted(w.s.policy.get(w.domain_of(self.o), "humans", ())))

    def missing_judge(self, o, w=None):
        """The existing missing-judge attention for ``o`` (``Reports.waiting_attention``): its targets and details."""
        w = w or self.w()
        return [(a.target, a.detail) for a in w.obligations
                if a.kind == "HUMAN_ATTENTION" and a.target == {"waiting": o.id}]

    def head_position(self):
        return len(self.entries()) - 1

    def h2(self):
        """H2: a human's passing answer P1; its author's adverse A2 superseding it; A2 revoked."""
        p1 = self.answer_item(human=True, outcome="PASS")
        got, a2 = self.offer_human(self.superseding("NO_PASS", p1["id"]), self.original_second)
        self.admitted(got)
        c, upheld = self.revoked(a2["id"])
        return p1, a2, c, upheld

    def lost_answer(self, human=False, part=None):
        """Form 1's history: an adverse answer revoked."""
        r = self.answer_item(human=human, outcome="NO_PASS", part=part)
        self.revoke(r["id"])
        return r

    def sibling(self, rid=None):
        """Another human's unbound covering PASS with no ``supersedes`` (off every chain)."""
        got, p = self.offer_human(self.item_verdict(self.target), not self.original_second)
        self.admitted(got)
        return p

    def brief(self, o, w=None):
        return Renderer(w or self.w(), {}, lambda *_: None).brief(o)

    # -- RR-15 and A20-8: replay (§8) ----------------------------------------------------------------------------------

    def replay(self, heads):
        """§8's cold and warm replay at ``heads`` on this ledger (``_rr_replay.assert_replay``)."""
        return assert_replay(self, read_chain(self.home.ledger_repository("demo"), "demo"), self.trees, heads)

    def kinds(self, observed):
        return [o[0] for o in observed["obligations"]]

    def replay_heads(self, form):
        """Form 1 (an adverse answer revoked) or form 2 (H2), then, on ``/4``, the ``REREVIEW`` completed by a
        covering PASS bound to it: the heads before the revocation, after it, and after the completion."""
        if form == 1:
            lost = self.answer_item(outcome="NO_PASS")
        else:
            p1 = self.answer_item(human=True, outcome="PASS")
            got, lost = self.offer_human(self.superseding("NO_PASS", p1["id"]), self.original_second)
            self.admitted(got)
        before = self.head_position()
        self.revoke(lost["id"])
        heads = [before, self.head_position()]
        if self.on_4():
            got, _ = self.re_review(self.the_rereview(lost["id"]))
            self.admitted(got)
            heads.append(self.head_position())
            w = self.w()
            self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("DISCHARGED", []))
        return lost, heads


class Cells(Tools):
    """The ``/4`` cells (RR-4 to RR-9, RR-11, RR-12; A20-1 to A20-3, A20-5, A20-6)."""

    # -- RR-4: a fresh adverse re-review ----------------------------------------------------------------------------

    def fresh_adverse(self, part):
        a = self.lost_answer(part=part)
        rr = self.the_rereview(a["id"])
        got, n = self.re_review(rr, "NO_PASS", part=part)
        self.admitted(got)  # adverse reviews are exempt from row 3
        w = self.w()
        self.assertEqual(w.discharge(self.o), "REFUSED")
        self.assertEqual(self.rereviews(w), [], "R10: a standing adverse item-level review ends it (C2, C4)")
        return a, rr, n

    def test_rr4_fresh_adverse_re_review_no_part(self):
        """RR-4, no part: route 4's ``COORDINATE`` on the item; after its revocation ``REREVIEW(target, A)`` returns
        with the same identity and the preference excludes both revoked judges."""
        a, rr, n = self.fresh_adverse(None)
        r = self.routes()
        self.assertEqual(r["item"], ("OPEN", "COORDINATE:item-level-no-part"))
        self.assertIn("item-level-no-part", r["coordinate"])
        self.revoke(n["id"])
        again = self.the_rereview(a["id"])
        self.assertEqual(again.id, rr.id, "R6: the same lost keeps its identity")
        w = self.w()
        self.assertEqual(sorted(w.revoked_reviews(again)), sorted([a["id"], n["id"]]))
        self.assertNotIn(select_judge(w, again).name, {a["actor"], n["actor"]})

    def test_rr4_fresh_adverse_re_review_naming_a_part(self):
        """RR-4, naming part 0: that part's route (it reopens), not route 4; after its revocation ``REREVIEW``
        returns with the same identity."""
        a, rr, n = self.fresh_adverse(0)
        w = self.w()
        item = w.items.all[0]
        self.assertEqual(item._named_parts(n["id"]), frozenset({item.parts[0].obligation.id}))
        self.assertNotIn("item-level-no-part", self.routes()["coordinate"])
        self.assertEqual(item.parts[0].discharge(), "OPEN", "the named part's route (§10.4)")
        self.revoke(n["id"])
        self.assertEqual(self.the_rereview(a["id"]).id, rr.id)

    # -- RR-5: S-30 invariant (ii) ------------------------------------------------------------------------------------

    def waiting_sibling(self, bound):
        """A revoked, a task for ``REREVIEW`` issued, then a passing sibling (a human's unbound PASS, or a PASS bound
        to ``REREVIEW`` on another task) under an open blocking challenge."""
        a = self.lost_answer()
        rr = self.the_rereview(a["id"])
        early, at = self.issue_for(rr), self.head_position()
        if bound:
            got, p = self.re_review(rr)
            self.admitted(got)
        else:
            p = self.sibling()
        self.assertEqual(self.w().discharge(self.o), "DISCHARGED")
        c = self.challenge(p["id"])
        w = self.w()
        self.assertEqual(w.s.status1(p["id"]), "BLOCKED")
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("OPEN", []), "C5: not derived while it waits")
        self.early_result_refused(rr, early, at)
        return a, rr, p, c

    def test_rr5_human_sibling_dismissed(self):
        """RR-5: a human's unbound PASS under an open blocking challenge: no ``REREVIEW``; the early-issued result is
        refused; ``DISMISSED`` gives ``DISCHARGED``."""
        a, rr, p, c = self.waiting_sibling(bound=False)
        self.adjudicate(c["id"], "DISMISSED")
        w = self.w()
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("DISCHARGED", []))

    def test_rr5_bound_sibling_upheld(self):
        """RR-5: a ``REREVIEW``-bound PASS under an open blocking challenge: no ``REREVIEW``; ``UPHELD`` re-derives
        ``REREVIEW(target, A)``, ``READY``, with its identity."""
        a, rr, p, c = self.waiting_sibling(bound=True)
        self.adjudicate(c["id"], "UPHELD")
        self.assertEqual(self.the_rereview(a["id"]).id, rr.id)

    def test_rr5_human_sibling_upheld_and_bound_sibling_dismissed(self):
        """RR-5's other two branches: a human sibling upheld re-derives ``REREVIEW``; a bound one dismissed
        discharges."""
        a, rr, p, c = self.waiting_sibling(bound=False)
        self.adjudicate(c["id"], "UPHELD")
        self.assertEqual(self.the_rereview(a["id"]).id, rr.id)
        got, q = self.re_review(rr)
        self.admitted(got)
        c2 = self.challenge(q["id"])
        self.assertEqual(self.rereviews(), [])
        self.adjudicate(c2["id"], "DISMISSED")
        self.assertEqual((self.w().discharge(self.o), self.rereviews()), ("DISCHARGED", []))

    def test_rr5_provisional_outside_an_override_listing_review(self):
        """RR-5: a challenge made ``PROVISIONAL`` by a risk override whose continuation lists no ``REVIEW``: still no
        ``REREVIEW`` (C5)."""
        a = self.lost_answer()
        p = self.sibling()
        c = self.challenge(p["id"])
        override = record("RISK_OVERRIDE", target={"record": c["id"]}, actor=self.human(),
                          fields={"continuation": {"subjects": [], "items": [], "kinds": []}})
        got = self.human_put(override)
        self.assertIn(override["id"], got.admitted, got)
        w = self.w()
        self.assertEqual(w.s.status1(p["id"]), "PROVISIONAL")
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("OPEN", []))

    # -- RR-6: a sibling lost for another term ------------------------------------------------------------------------

    def test_rr6_blocked_sibling_also_stale_suppresses_nothing(self):
        """RR-6: a ``BLOCKED`` sibling that also fails a basis term (its read moved, no part moved): ``REREVIEW``."""
        a = self.lost_answer()
        verdict = self.item_verdict(self.target)
        verdict = with_id({**verdict, "basis": verdict["basis"] + [self.read_entry()]})
        got, p = self.offer_human(verdict, not self.original_second)
        self.admitted(got)
        self.challenge(p["id"])
        self.move_read()
        w = self.w()
        self.assertEqual(w.s.status1(p["id"]), "BLOCKED")
        self.assertTrue(w.d.judgment_lost(w.s.record(p["id"]), w.d.frame_of(p["id"])))
        self.the_rereview(a["id"])

    def test_rr6_superseded_blocked_sibling_suppresses_nothing(self):
        """RR-6: a superseded ``BLOCKED`` sibling (its author's passing successor revoked): ``REREVIEW``."""
        a = self.lost_answer()
        p = self.sibling()
        got, q = self.offer_human(self.superseding("PASS", p["id"]), not self.original_second)
        self.admitted(got)
        self.revoke(q["id"])
        self.challenge(p["id"])
        w = self.w()
        self.assertEqual((w.s.status1(p["id"]), w.s.superseded(p["id"])), ("BLOCKED", True))
        self.the_rereview(a["id"])

    def read_entry(self):
        from ._scenario import content

        return content("extra.read", self.w().s.cur("extra.read"))

    # -- RR-7: moved outputs ------------------------------------------------------------------------------------------

    def moved_and_reintegrated(self, route_prefix="partitioned:"):
        self.foreign({"records.md": "# Records\nmoved by someone else\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        w = self.w()
        self.assertEqual((self.rereviews(w), w.items.all[0].discharge()), ([], "OPEN"), "§13.7's wait (C3)")
        self.assertNotIn(self.o.id, [o.id for o in w.obligations])
        self.assertEqual(self.revalidations(w), [])
        route = w.items.all[0].route.route
        self.assertTrue(route.startswith(route_prefix), route)
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe part, again.\n"})
        w = self.w()
        new = w.items.all[0].item_level_target
        self.assertNotEqual(new, self.target)
        (o,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target.get("integrated") == "ITEM"]
        self.assertEqual((o.target, w.readiness(o).state), (new, "READY"))
        self.assertEqual((self.rereviews(w), w.items.all[0].discharge()), ([], "OPEN"))

    def test_rr7_part_reintegrates_after_the_revocation(self):
        """RR-7: ``REREVIEW`` derived, then a part's outputs move and it re-integrates: no ``REREVIEW``, the new
        target's ``REVIEW`` is ``READY``."""
        a = self.lost_answer()
        self.the_rereview(a["id"])
        self.moved_and_reintegrated()

    def test_a22_revalidation_waits_for_the_open_part(self):
        passing = self.answer_item(outcome="PASS")
        self.revoke(passing["id"])
        self.assertEqual(self.revalidations(), [(passing["id"], "REVIEWER")])
        self.moved_and_reintegrated()
        self.o = self.item_review()
        self.target = self.o.target
        passing = self.answer_item(outcome="PASS")
        self.revoke(passing["id"])
        (route,) = self.recovery()
        self.assertEqual((route.target, self.w().readiness(route).state), ({"record": passing["id"]}, "READY"))

    def test_rr7_part_reintegrates_before_the_revocation(self):
        """RR-7: the adverse answer, then the part moves and re-integrates, then the answer is revoked: no
        ``REREVIEW``."""
        a = self.answer_item(outcome="NO_PASS")
        self.moved_and_reintegrated("COORDINATE:item-level-no-part")
        self.revoke(a["id"])
        self.assertEqual(self.rereviews(), [])

    # -- RR-8: other ends ---------------------------------------------------------------------------------------------

    def test_rr8_a_humans_unbound_covering_pass_ends_it(self):
        """RR-8: a human's unbound covering PASS discharges the item-level ``REVIEW`` and ends ``REREVIEW``."""
        a = self.lost_answer()
        self.the_rereview(a["id"])
        self.sibling()
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge(), self.rereviews(w)),
                         ("DISCHARGED", "DISCHARGED", []))

    def test_rr8_route_4_amend_before_the_revocation_observed(self):
        """RR-8's ``AMEND`` branch, observed (its forecast premise does not hold; reported). An adverse answer naming
        no part; the principal's ``AMEND`` answers route 4's decision with an Objective change, integrated with it;
        then the answer is revoked. The AMEND moves no part's output, so the item-level target is unchanged and the
        item-level ``REVIEW`` of it is derived again once the objection no longer stands: every condition of
        catalogue §10.2's row holds, and form 1 derives ``REREVIEW(target, A)``. The detailing's "no longer derived"
        premise is not reached by such an ``AMEND``."""
        a = self.answer_item(outcome="NO_PASS")
        d = self.route_4_decision()
        amended = plan_text(self.BLOCK, objective="Adaptive solver, amended.\n")
        req, *_ = self.principal(d, files={"plans/work.md": amended})
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.revoke(a["id"])
        w = self.w()
        self.assertEqual(w.items.all[0].item_level_target, self.target)
        self.assertEqual([o.id for o in w.obligations if o.id == self.o.id], [self.o.id])
        self.the_rereview(a["id"])

    def test_rr8_route_4_amend_of_the_item_before_the_revocation(self):
        """RR-8's ``AMEND`` branch: an adverse answer naming no part; the principal's ``AMEND`` answers route 4's
        decision with a change to the item's contract (its budget), integrated with it; then the answer is revoked.
        The item-level ``REVIEW`` of the old target is no longer derived (the item awaits a new partition), so no
        ``REREVIEW``."""
        a = self.answer_item(outcome="NO_PASS")
        d = self.route_4_decision()
        self.assertIn("budget = 1", self.BLOCK)
        amended = plan_text(self.BLOCK.replace("budget = 1", "budget = 2"))
        req, *_ = self.principal(d, files={"plans/work.md": amended})
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.revoke(a["id"])
        w = self.w()
        self.assertEqual([o.id for o in w.obligations if o.id == self.o.id], [], "the premise: no longer derived")
        self.assertEqual(self.rereviews(w), [])

    def test_rr8_earlier_objection_restands(self):
        """RR-8's earlier-objection end. An adverse answer ``e`` naming part 1 on the first target T0 is revoked
        (form 1 gives ``REREVIEW(T0, e)``); part 0's output moves and part 0 re-integrates (target T1); an adverse
        ``A`` on T1 is revoked (``REREVIEW(T1, A)``); then a blocking counter-challenge on ``e``'s ``UPHELD``
        adjudication makes ``e`` stand again. The end as it happens: ``e`` is the item's standing objection, it reopens
        the part it names (parts ``DISCHARGED``, ``OPEN``; route ``partitioned:*``), so the item-level ``REVIEW`` of T1
        is no longer derived and no ``REREVIEW`` remains. C4 never decides here: the route ends it first (mutant m5
        survives this cell)."""
        e = self.answer_item(outcome="NO_PASS", part=1)
        c, upheld = self.revoked(e["id"])
        self.the_rereview(e["id"])
        self.moved_and_reintegrated()
        w = self.w()
        (o1,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target.get("integrated") == "ITEM"]
        self.assertNotEqual(o1.target, self.target)
        self.target, self.o = o1.target, o1
        a = self.answer_item(outcome="NO_PASS")
        self.revoke(a["id"])
        self.the_rereview(a["id"])
        self.challenge(upheld["id"])
        w = self.w()
        item = w.items.all[0]
        self.assertTrue(w.d.j.stands_adverse(e["id"]))
        self.assertEqual(item._objections, [e["id"]])
        self.assertEqual([p.discharge() for p in item.parts], ["DISCHARGED", "OPEN"])
        self.assertTrue(item.route.route.startswith("partitioned:"), item.route.route)
        self.assertEqual([o.id for o in w.obligations if o.id == o1.id], [], "the item-level REVIEW of T1")
        self.assertEqual(self.rereviews(w), [])

    def test_rr8_route_4_partition_before_the_revocation(self):
        """RR-8's ``PARTITION`` branch: an adverse answer naming no part; the principal's ``PARTITION`` answers route
        4's decision (a re-partition of the whole item, as ``partition_spent``'s); then the answer is revoked. The
        item-level ``REVIEW`` of the old target is no longer derived, so no ``REREVIEW``."""
        import hashlib
        import json

        from .test_gate_lift_l7f import CLAIMS

        a = self.answer_item(outcome="NO_PASS")
        d = self.route_4_decision()
        issued = self.issue_for(d)
        spec = json.dumps({"parts": [{"obligations": ["o1"], "write_scope": ["records.md"]},
                                     {"obligations": ["o2"], "write_scope": []}], "order": []},
                          sort_keys=True, separators=(",", ":"))
        digest = "sha256:" + hashlib.sha256(spec.encode()).hexdigest()
        answer = self.bind(with_id({**record("COORDINATION_DECISION", target={"records": [d.id]}, outcome="PARTITION",
                                            fields={"tasks": []}),
                                    "refs": [{"store": "LEDGER", "digest": digest, "media_type": "application/json"}]}),
                           issued)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                  fields={"slots": dict(CLAIMS)}), issued)
        got = self.put(self.signed(issued, [answer, result], objects={digest: spec}))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.revoke(a["id"])
        w = self.w()
        self.assertEqual([o.id for o in w.obligations if o.id == self.o.id], [], "the premise: no longer derived")
        self.assertEqual(self.rereviews(w), [])

    def test_rr5_provisional_inside_an_override_listing_review(self):
        """RR-5's branch "inside an override listing ``REVIEW``": the override's scope is read from the obligation's
        target (``provisional_allowed``: subjects and items), and an item-level target names neither, so no override
        reaches the item-level ``REVIEW``: it stays ``OPEN``, not ``DISCHARGED_PROVISIONAL``. That overrides do not
        reach item-level targets predates this build (row 2 (a) shares it; an owner item). ``REREVIEW`` is still not
        derived (C5). The ``DISCHARGED_PROVISIONAL`` leg is reached through policy instead (``Provisional4``)."""
        a = self.lost_answer()
        p = self.sibling()
        c = self.challenge(p["id"])
        item = self.w().items.all[0].unit
        override = record("RISK_OVERRIDE", target={"record": c["id"]}, actor=self.human(),
                          fields={"continuation": {"subjects": [], "items": [item], "kinds": ["REVIEW"]}})
        got = self.human_put(override)
        self.assertIn(override["id"], got.admitted, got)
        w = self.w()
        self.assertEqual(w.s.status1(p["id"]), "PROVISIONAL")
        self.assertFalse(w.provisional_allowed(self.o, None))
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("OPEN", []))

    # -- RR-9: a chained history --------------------------------------------------------------------------------------

    def replacement(self, read=False):
        a = self.lost_answer()
        rr = self.the_rereview(a["id"])
        verdict = self.item_verdict(self.target)
        if read:
            verdict = with_id({**verdict, "basis": verdict["basis"] + [self.read_entry()]})
        got, p, _ = self.by_reviewer(rr, verdict, slots=NONE_FOUND)
        self.admitted(got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("DISCHARGED", []))
        return a, rr, p

    def test_rr9_chain_upheld_then_a_third_pass_completes(self):
        """RR-9: revoke A, ``REREVIEW``, replacement PASS P bound to it, P challenged (open: no ``REREVIEW``), then
        ``UPHELD``: ``REREVIEW(target, A)`` again, the preference excluding A's and P's judges, and a third PASS
        completes. P has no ``supersedes``, so it is off the answer's chain and row 2 (a) derives nothing."""
        a, rr, p = self.replacement()
        c = self.challenge(p["id"])
        self.assertEqual((self.rereviews(), self.revalidations()), ([], []))
        self.adjudicate(c["id"], "UPHELD")
        again = self.the_rereview(a["id"])
        self.assertEqual(again.id, rr.id)
        w = self.w()
        self.assertEqual(self.revalidations(w), [])
        self.assertEqual(sorted(w.revoked_reviews(again)), sorted([a["id"], p["id"]]))
        self.assertNotIn(select_judge(w, again).name, {a["actor"], p["actor"]})
        got, _ = self.re_review(again)
        self.admitted(got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge(), self.rereviews(w)),
                         ("DISCHARGED", "DISCHARGED", []))

    def test_rr9_chain_dismissed_completes_with_no_new_review(self):
        """RR-9: the ``DISMISSED`` branch completes with no new review."""
        a, rr, p = self.replacement()
        c = self.challenge(p["id"])
        self.adjudicate(c["id"], "DISMISSED")
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge(), self.rereviews(w)),
                         ("DISCHARGED", "DISCHARGED", []))

    def test_rr9_replacement_stale_re_derives_rereview_not_revalidate(self):
        """RR-9: P stale with no part moved re-derives ``REREVIEW(target, A)`` and no ``REVALIDATE(P)``."""
        a, rr, p = self.replacement(read=True)
        outputs = [dict(x.outputs) for x in self.w().items.all[0].parts]
        self.move_read()
        self.assertEqual(outputs, [dict(x.outputs) for x in self.w().items.all[0].parts])
        self.assertEqual(self.the_rereview(a["id"]).id, rr.id)
        self.assertEqual(self.revalidations(), [])

    # -- RR-11: eligibility, both forms -------------------------------------------------------------------------------

    def assert_eligibility(self, rr):
        w = self.w()
        self.assertEqual(w.judged_authors(rr), w.judged_authors(self.o), "R7: the item-level REVIEW's authors")
        self.assertNotIn("unknown", " ".join(sorted(w.judged_authors(rr))).lower())
        eligible = w.eligible_judges(rr)
        self.assertEqual(eligible, w.eligible_judges(self.o))
        self.assertIn("agent:fresh-reviewer", eligible)
        select_judge(w, rr)
        self.assertEqual(self.w().eligible_judges(rr), eligible, "the preference never changes eligibility")

    def nonindependent_pass_does_not_discharge(self, rr):
        """A PASS bound to ``REREVIEW`` by a reviewer whose lineage holds part ``o1``'s producing session (as
        ``test_gate_lift_l9c``'s cell for the item-level ``REVIEW``): admitted, ``nonind``, and it discharges nothing,
        so ``REREVIEW`` stays derived."""
        from ssds.admission.request import binding_digest

        author = self.issued0.attestation["session"]
        self.branches += 1
        governs = {"mode": "NATIVE", "ruleset": self.SYSTEM}
        issued = self.issuer.issue(task_id=f"t-{self.branches}-rereview", obligation_id=rr.id, role="REVIEWER",
                                   contract_revision=self.w().contract_revision(rr), governs=governs, route="HARNESS",
                                   issued_at_position=self.head_position(), input_sessions=[author])
        envelope = issued.envelope
        binding = {"task": envelope["task_id"], "obligation": envelope["obligation_id"], "role": envelope["role"],
                   "lineage": [issued.attestation["session"], author], "lineage_class": "ATTESTED_FRESH",
                   "envelope": binding_digest(issued.binding()), "item": envelope["contract_revision"]}
        agent = {"actor": f"agent:{envelope['task_id']}/1", "actor_class": "AGENT", "governs": governs}
        verdict = with_id({**self.item_verdict(self.target), **agent, "binding": binding})
        own = with_id({**record("TASK_RESULT", target={"task": envelope["task_id"]}, outcome="COMPLETE",
                                fields={"slots": dict(NONE_FOUND)}), **agent, "binding": binding})
        if self.w().s.h.schema(self.w().s.n) == 2:  # Schema2.bind's form: the retained inventory on the result
            value, _ = self.inventory()
            own = with_id({**own, "refs": [value["coverage"]["basis"]],
                           "fields": {**own["fields"], "slots": {**own["fields"]["slots"], "missing_records": value}}})
        got = self.put(self.signed(issued, [verdict, own]))
        self.assertIn(verdict["id"], got.admitted, got)
        w = self.w()
        self.assertTrue(w.d.j.nonind(verdict["id"]))
        self.assertEqual(w.discharge(self.o), "OPEN")
        self.assertEqual([o.id for o in self.rereviews(w)], [rr.id])
        if w.s.h.schema(w.s.n) == 2:  # R9, l.766: a non-independent REREVIEW-bound result, as for REVIEW
            (reasons,) = self.witness_reasons(own["id"])
            self.assertIn("NONINDEPENDENT_SUBJECT", reasons)

    def test_rr11_eligibility_form_1(self):
        """RR-11, form 1: the judged authors and eligible judges are the item-level ``REVIEW``'s."""
        a = self.lost_answer()
        rr = self.the_rereview(a["id"])
        self.assert_eligibility(rr)
        self.nonindependent_pass_does_not_discharge(rr)

    def test_rr11_eligibility_form_2(self):
        """RR-11, form 2 (H2): the same."""
        p1, a2, _, _ = self.h2()
        rr = self.the_rereview(a2["id"])
        self.assert_eligibility(rr)
        self.nonindependent_pass_does_not_discharge(rr)

    # -- RR-11's edge variant "unknown authors: humans only" (B3; Sol review blocker 2) ----------------------------

    def assert_humans_only(self, rr, revoked_judge=None):
        """RR-11, unknown authors: the ``REREVIEW``'s judged authors and eligible judges equal the item-level
        ``REVIEW``'s; they hold ``UNKNOWN``, so no fresh agent is eligible, only the domain's independent humans; the
        obligation stays ``READY``; the preference selects a human (``MANUAL``) other than the revoked judge, and
        never changes eligibility."""
        w = self.w()
        self.assertIn("UNKNOWN", w.judged_authors(rr))
        self.assertEqual(w.judged_authors(rr), w.judged_authors(self.o))
        eligible = w.eligible_judges(rr)
        self.assertEqual(eligible, w.eligible_judges(self.o))
        self.assertEqual(eligible, self.plan_humans())
        self.assertNotIn("agent:fresh-reviewer", eligible)
        self.assertEqual(w.readiness(rr).state, "READY")
        judge = select_judge(w, rr)
        self.assertEqual((judge.name in eligible, judge.route), (True, "MANUAL"))
        if revoked_judge is not None:
            self.assertNotEqual(judge.name, revoked_judge)
        self.assertEqual(self.w().eligible_judges(rr), eligible, "the preference never changes eligibility")
        self.assertEqual(self.missing_judge(rr), [])

    def human_completes(self, rr):
        """A human's unbound covering PASS: without a non-authorship attestation it is admitted ``nonind`` (unknown
        authorship is closed only by attestation, ``Judgments.independent_of``) and ends nothing; with one it
        discharges the item-level ``REVIEW`` and ends ``REREVIEW``, as RR-8's human route."""
        got, plain = self.offer_human(self.item_verdict(self.target), self.original_second)
        self.admitted(got)
        w = self.w()
        self.assertTrue(w.d.j.nonind(plain["id"]))
        self.assertEqual((w.discharge(self.o), [o.id for o in self.rereviews(w)]), ("OPEN", [rr.id]))
        from ssds.admission.request import request_message
        from ._fixtures import sshsig
        from ._scenario import attested
        second = not self.original_second  # the other human, so the record differs from ``plain``
        actor, key = (self.second, self.second_private) if second else (self.human(), self.private)
        verdict = with_id({**self.item_verdict(self.target), "actor": actor, "actor_class": "HUMAN"})
        req = self.request(attested(verdict), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": actor, "signature": sshsig(key, request_message(req))}}
        got = self.put(req)
        self.assertIn(verdict["id"], got.admitted, got)
        w = self.w()
        self.assertFalse(w.d.j.nonind(verdict["id"]))
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("DISCHARGED", []))

    def test_rr11_unknown_authors_item_level_review_humans_only(self):
        """RR-11's reference behaviour: with ``UNKNOWN`` in its judged authors and no answer, the item-level ``REVIEW``
        is ``READY`` for the domain's independent humans only."""
        self.absorbed_back()
        w = self.w()
        self.assertIn(self.o.id, [o.id for o in w.obligations])
        self.assertEqual((w.eligible_judges(self.o), w.readiness(self.o).state), (self.plan_humans(), "READY"))
        self.assertEqual(self.missing_judge(self.o, w), [])

    def test_rr11_unknown_authors_humans_only_form_1(self):
        """RR-11, form 1, unknown authors: an agent's adverse answer, the output absorbed back (``UNKNOWN``), the
        answer revoked: ``REREVIEW(target, a)`` for humans only, then completed by an attested human."""
        a = self.answer_item(outcome="NO_PASS")
        self.absorbed_back()
        self.revoke(a["id"])
        rr = self.the_rereview(a["id"])
        self.assert_humans_only(rr)
        self.human_completes(rr)

    def test_rr11_unknown_authors_humans_only_form_2(self):
        """RR-11, form 2 (H2), unknown authors: a human's PASS P1, its author's adverse A2 superseding it, the output
        absorbed back, A2 revoked: ``REREVIEW(target, A2)`` for humans only, the preference avoiding A2's judge."""
        p1 = self.answer_item(human=True, outcome="PASS")
        got, a2 = self.offer_human(self.superseding("NO_PASS", p1["id"]), self.original_second)
        self.admitted(got)
        self.absorbed_back()
        self.revoke(a2["id"])
        rr = self.the_rereview(a2["id"])
        self.assertEqual(self.w().answer(self.o), p1["id"])
        self.assert_humans_only(rr, revoked_judge=a2["actor"])

    # -- RR-12: the brief ---------------------------------------------------------------------------------------------

    def assert_brief(self, rr, revoked, superseded_answer=None):
        w = self.w()
        b = w.briefing
        carried = b.carried(rr)
        kinds = {(c["kind"], c["record"]) for c in carried}
        for c, upheld in revoked:
            self.assertIn(("CHALLENGE", c["id"]), kinds)
            self.assertIn(("ADJUDICATION", upheld["id"]), kinds)
        answer = [c for c in carried if c["why"] == "the superseded passing answer the revoked review withdrew (A20)"]
        self.assertEqual([c["record"] for c in answer], [superseded_answer] if superseded_answer else [])
        review, mine = b.work(self.o), b.work(rr)
        self.assertEqual((mine.item, mine.part, mine.plan, mine.subjects, mine.domain, mine.written),
                         (review.item, review.part, review.plan, review.subjects, review.domain, review.written))
        self.assertIsNotNone(mine.item, "B1: the item-level branch, not the default")
        self.assertEqual([c for c in carried if c["why"].startswith("a re-review")],
                         [c for c in b.carried(self.o) if c["why"].startswith("a re-review")])
        self.assertEqual(b.memory_uncertainties(rr), b.memory_uncertainties(self.o))  # a consistency check (SD-227)
        reach = "its reach includes the target asked"  # the standing-adverse loop: a consistency check (note 7)
        self.assertEqual([c for c in carried if c["why"] == reach], [c for c in b.carried(self.o) if c["why"] == reach])
        self.assertEqual(b.owed_slots(rr), sorted(["claims", "findings"] + (["missing_records"] if
                                                                            w.s.h.schema(w.s.n) == 2 else [])))
        brief, other = self.brief(rr, w), self.brief(self.o, w)
        sections = dict(brief.sections)
        self.assertEqual(brief.form, "REVIEW")
        self.assertEqual(sections["Allowed outcomes"], "PASS, NO_PASS")
        self.assertEqual(sections["Contract and item"], dict(other.sections)["Contract and item"])
        self.assertNotIn("no contract", sections["Contract and item"])
        self.assertIn(self.o.target_json, sections["Header"])
        renderer = Renderer(w, {}, lambda *_: None)
        events = renderer.events(rr)
        self.assertEqual([e for e in events if e[0].startswith("domain:")],
                         [e for e in renderer.events(self.o) if e[0].startswith("domain:")])
        self.assertTrue([e for e in events if e[0].startswith("domain:")], "the domain-owner reference")
        for c, upheld in revoked:
            self.assertIn(c["id"], sections["Carried objections (another judge's)"])
        return brief

    def test_rr12_brief_form_1(self):
        """RR-12, form 1: the revoked review's challenge and upholding; the item's work, contract and findings."""
        a = self.answer_item(outcome="NO_PASS")
        revoked = [self.revoked(a["id"])]
        self.assert_brief(self.the_rereview(a["id"]), revoked)

    def test_rr12_brief_form_2_names_the_superseded_answer(self):
        """RR-12 and A20-1's brief, form 2: also P1, with R9's why-text."""
        p1, a2, c, upheld = self.h2()
        self.assert_brief(self.the_rereview(a2["id"]), [(c, upheld)], superseded_answer=p1["id"])

    def witness_reasons(self, *results):
        """``missing_records._witness_rows``' reasons for each result, on the ``records`` triple (the unit part
        ``o1`` writes), whose population holds the reviewers' results."""
        from ssds.derivation.missing_records import MissingRecords

        w = self.w()
        subject, scope_id, rev = w.s.subject_triple("records")
        rows = {r["result"]: r for r in MissingRecords(w, {"subject": subject, "scope_id": scope_id,
                                                           "rev": rev})._witness_rows()}
        return [sorted(rows[r]["reasons"]) for r in results]

    def test_rr12_missing_records_witness_reasons_equal(self):
        """RR-12 (R9's ``missing_records._witness_rows``, l.759-761 and l.766): a reviewer's ``TASK_RESULT`` bound to
        the item-level ``REVIEW`` and one bound to ``REREVIEW`` are both admitted on schema 2 and give equal reasons;
        neither is ``WRONG_KIND``. Both are ``WRONG_TARGET``: an item-level target is never a subject triple."""
        w = self.w()
        if w.s.h.schema(w.s.n) != 2:
            self.skipTest("missing_records is owed on schema 2 only (R9); the schema-2 class runs it")
        got, rec, own1 = self.by_reviewer(self.o, self.item_verdict(self.target, "NO_PASS"), slots=adverse_slots())
        self.admitted(got)
        self.revoke(rec["id"])
        rr = self.the_rereview(rec["id"])
        got, again, own2 = self.by_reviewer(rr, self.item_verdict(self.target), slots=NONE_FOUND)
        self.admitted(got)
        first, second = self.witness_reasons(own1["id"], own2["id"])
        self.assertEqual(first, second)
        self.assertNotIn("WRONG_KIND", second)
        self.assertIn("WRONG_TARGET", second)

    # -- A20-1: H2 completes ------------------------------------------------------------------------------------------

    def test_a20_1_h2_completes(self):
        """A20-1: one ``REREVIEW(target, A2)``, dispatched, and a covering independent PASS bound to it: ``o`` and
        the item ``DISCHARGED``; ``answer(o)`` is P1, still superseded; the preference avoids A2's author."""
        p1, a2, c, upheld = self.h2()
        rr = self.the_rereview(a2["id"])
        w = self.w()
        self.assertEqual(w.revoked_reviews(rr), (a2["id"],))
        self.assertIn(a2["actor"], w.eligible_judges(rr))
        self.assertNotEqual(select_judge(w, rr).name, a2["actor"])
        issued = self.dispatched(rr)
        got, _ = self.re_review(rr, issued=issued)
        self.admitted(got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge(), self.rereviews(w)),
                         ("DISCHARGED", "DISCHARGED", []))
        self.assertEqual((w.answer(self.o), w.s.superseded(p1["id"])), (p1["id"], True))
        self.assertEqual(w.d.current(p1["id"]), 0, "P1 is never current again (§5.5)")

    # -- A20-2: two live successors; a chain --------------------------------------------------------------------------

    def test_a20_2_two_live_successors(self):
        """A20-2: two ``REREVIEW``s with distinct identities; one qualifying PASS bound to one discharges ``o`` and
        ends both; a result from the other's task is refused (§6)."""
        p1 = self.answer_item(human=True, outcome="PASS")
        got, a2 = self.offer_human(self.superseding("NO_PASS", p1["id"]), self.original_second)
        self.admitted(got)
        got, a2b = self.offer_human(self.superseding("NO_PASS", p1["id"], read=True), self.original_second)
        self.admitted(got)
        self.revoke(a2["id"])
        self.revoke(a2b["id"])
        w = self.w()
        found = self.rereviews(w)
        self.assertEqual(sorted(o.params["lost"] for o in found), sorted([a2["id"], a2b["id"]]))
        self.assertEqual(len({o.id for o in found}), 2)
        first, second = found
        other, at = self.issue_for(second), self.head_position()
        got, _ = self.re_review(first)
        self.admitted(got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("DISCHARGED", []))
        self.early_result_refused(second, other, at)

    def test_a20_2_chain_gives_one_for_the_live_tip(self):
        """A20-2: P1 -> A2 (revoked) -> A3 (A2's author, adverse) -> A3 revoked: exactly ``REREVIEW(target, A3)``."""
        p1, a2, _, _ = self.h2()
        got, a3 = self.offer_human(self.superseding("NO_PASS", a2["id"]), self.original_second)
        self.admitted(got)
        self.assertEqual(self.w().discharge(self.o), "REFUSED")
        self.revoke(a3["id"])
        self.the_rereview(a3["id"])

    # -- A20-3: mixed tips --------------------------------------------------------------------------------------------

    def mixed(self, read=False):
        """H2, a task for ``REREVIEW(target, A2)`` issued, then P1's author's passing P3 superseding P1 (a live tip)."""
        p1, a2, _, _ = self.h2()
        rr = self.the_rereview(a2["id"])
        early, at = self.issue_for(rr), self.head_position()
        got, p3 = self.offer_human(self.superseding("PASS", p1["id"], read=read), self.original_second)
        self.admitted(got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("DISCHARGED", []))
        return p1, a2, p3, rr, early, at

    def test_a20_3_lost_by_revocation(self):
        """A20-3: P3 revoked: ``REVALIDATE(P3)`` only (row 2 (a), held ``HUMAN``), and no ``REREVIEW`` (Q-A20-5)."""
        p1, a2, p3, rr, _, _ = self.mixed()
        self.revoke(p3["id"])
        self.assertEqual((self.revalidations(), self.rereviews()), ([(p3["id"], "HUMAN")], []))

    def test_a20_3_lost_by_a_moved_read(self):
        """A20-3: P3 stale, no part moved: ``REVALIDATE(P3)`` only."""
        p1, a2, p3, rr, _, _ = self.mixed(read=True)
        self.move_read()
        self.assertEqual((self.revalidations(), self.rereviews()), ([(p3["id"], "HUMAN")], []))

    def test_a20_3_challenge_branches(self):
        """A20-3: P3 under an open blocking challenge: nothing derived and the early-issued result refused;
        ``UPHELD``: ``REVALIDATE(P3)`` only (the on-chain contrast to A20-6's off-chain sibling)."""
        p1, a2, p3, rr, early, at = self.mixed()
        c = self.challenge(p3["id"])
        self.assertEqual((self.revalidations(), self.rereviews(), self.w().discharge(self.o)), ([], [], "OPEN"))
        self.early_result_refused(rr, early, at)
        self.adjudicate(c["id"], "UPHELD")
        self.assertEqual((self.revalidations(), self.rereviews()), ([(p3["id"], "HUMAN")], []))

    def test_a20_3_challenge_dismissed(self):
        """A20-3: ``DISMISSED``: discharged, nothing derived."""
        p1, a2, p3, rr, _, _ = self.mixed()
        c = self.challenge(p3["id"])
        self.adjudicate(c["id"], "DISMISSED")
        w = self.w()
        self.assertEqual((w.discharge(self.o), self.revalidations(w), self.rereviews(w)), ("DISCHARGED", [], []))

    # -- A20-5: the A3 neighbour --------------------------------------------------------------------------------------

    def test_a20_5_a3_neighbour_completes_as_rr1(self):
        """A20-5: A1 revoked, A1 -> P2 -> adverse A3, A3 revoked: ``REREVIEW(target, A1)`` only, completing as RR-1."""
        a1, p2, a3 = self.a3_neighbour(revoke_original=True)
        rr = self.the_rereview(a1["id"])
        issued = self.dispatched(rr)
        got, _ = self.re_review(rr, issued=issued)
        self.admitted(got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge(), self.rereviews(w), w.answer(self.o)),
                         ("DISCHARGED", "DISCHARGED", [], a1["id"]))

    def a3_neighbour(self, revoke_original):
        from .test_rereview_slice0_probe import Histories

        return Histories.a3_neighbour(self, revoke_original)

    # -- A20-6: ends and challenges -----------------------------------------------------------------------------------

    def test_a20_6_authors_current_successor_ends_it(self):
        """A20-6: A2's author's passing P3 superseding A2, current: discharged and ``REREVIEW`` ends."""
        p1, a2, _, _ = self.h2()
        self.the_rereview(a2["id"])
        got, p3 = self.offer_human(self.superseding("PASS", a2["id"]), self.original_second)
        self.admitted(got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("DISCHARGED", []))

    def test_a20_6_fresh_adverse_re_review(self):
        """A20-6: a fresh adverse re-review: ``REFUSED``, route 4; after its revocation ``REREVIEW(target, A2)``
        returns with its identity."""
        p1, a2, _, _ = self.h2()
        rr = self.the_rereview(a2["id"])
        got, n = self.re_review(rr, "NO_PASS")
        self.admitted(got)
        r = self.routes()
        self.assertEqual((r["discharge"], r["rereview"], r["item"]),
                         ("REFUSED", [], ("OPEN", "COORDINATE:item-level-no-part")))
        self.revoke(n["id"])
        self.assertEqual(self.the_rereview(a2["id"]).id, rr.id)

    def test_a20_6_part_reintegrates(self):
        """A20-6: a part re-integrates: no ``REREVIEW``, §13.7's wait, then the new target's ``REVIEW``."""
        p1, a2, _, _ = self.h2()
        self.the_rereview(a2["id"])
        self.moved_and_reintegrated()

    def off_chain(self):
        p1, a2, _, _ = self.h2()
        rr = self.the_rereview(a2["id"])
        early, at = self.issue_for(rr), self.head_position()
        p = self.sibling()
        self.assertEqual(self.w().discharge(self.o), "DISCHARGED")
        c = self.challenge(p["id"])
        w = self.w()
        self.assertEqual((w.s.status1(p["id"]), w.discharge(self.o), self.rereviews(w)), ("BLOCKED", "OPEN", []))
        self.early_result_refused(rr, early, at)
        return a2, rr, c

    def test_a20_6_off_chain_sibling_upheld(self):
        """A20-6: an off-chain sibling (no ``supersedes``) under an open blocking challenge: nothing derived, the
        early-issued result refused; ``UPHELD`` re-derives ``REREVIEW(target, A2)``."""
        a2, rr, c = self.off_chain()
        self.adjudicate(c["id"], "UPHELD")
        self.assertEqual(self.the_rereview(a2["id"]).id, rr.id)

    def test_a20_6_off_chain_sibling_dismissed(self):
        """A20-6: ``DISMISSED`` discharges."""
        a2, rr, c = self.off_chain()
        self.adjudicate(c["id"], "DISMISSED")
        self.assertEqual((self.w().discharge(self.o), self.rereviews()), ("DISCHARGED", []))

    def test_a20_6_counter_challenge(self):
        """A20-6: a blocking counter-challenge on A2's ``UPHELD`` adjudication: A2 ``REVOKED`` but standing,
        ``REFUSED``, no ``REREVIEW``; dismissed: A2 no longer stands and ``REREVIEW(target, A2)`` returns."""
        p1, a2, c, upheld = self.h2()
        rr = self.the_rereview(a2["id"])
        counter = self.challenge(upheld["id"])
        w = self.w()
        self.assertEqual((w.s.status1(a2["id"]), w.d.j.stands_adverse(a2["id"])), ("REVOKED", True))
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("REFUSED", []))
        self.adjudicate(counter["id"], "DISMISSED")
        w = self.w()
        self.assertEqual((w.s.status1(a2["id"]), w.d.j.stands_adverse(a2["id"])), ("REVOKED", False))
        self.assertEqual(self.the_rereview(a2["id"]).id, rr.id)


    # -- RR-15 and A20-8: replay and cache (§8) ------------------------------------------------------------------

    def test_rr15_replay_form_1(self):
        """RR-15 (§8): form 1's history on ``/4``. At the heads before and after the revocation, and after the
        ``REREVIEW`` completes, the cold prefix replay equals the warm checkpoint and the resumed history equals the
        cold head; a ``/33`` checkpoint is rejected. The replayed values are the build's: ``REREVIEW`` is derived
        at the revocation's head only, with ``lost`` the revoked answer."""
        lost, (before, after, done) = self.replay_heads(1)
        seen, head = self.replay([before, after, done])
        self.assertEqual([self.kinds(seen[h]).count("REREVIEW") for h in (before, after, done)], [0, 1, 0])
        (rr,) = [o for o in seen[after]["obligations"] if o[0] == "REREVIEW"]
        self.assertEqual((json.loads(rr[2]), rr[4], rr[7]), ({"lost": lost["id"]}, "REVIEWER", "READY"))
        self.assertEqual(head, seen[done])

    def test_a20_8_replay_form_2(self):
        """A20-8 (§8): H2's history (form 2) on ``/4``, at the same heads as RR-15; ``REREVIEW(target, A2)`` is
        derived at the revocation's head only."""
        lost, (before, after, done) = self.replay_heads(2)
        seen, head = self.replay([before, after, done])
        self.assertEqual([self.kinds(seen[h]).count("REREVIEW") for h in (before, after, done)], [0, 1, 0])
        (rr,) = [o for o in seen[after]["obligations"] if o[0] == "REREVIEW"]
        self.assertEqual(json.loads(rr[2]), {"lost": lost["id"]})


class Build4(Cells, ItemLevelBuild4):
    """The cells on ``ssds-rules/4``, schema 1."""


class Build4Schema2(Schema2, Cells, ItemLevelBuild4):
    """The cells on activated schema-2 ``ssds-rules/4``."""


# -- RR-14 and A20-7: the frozen systems -------------------------------------------------------------------------------

class ItemLevelBuild2(ItemLevelBuild4):
    """The item-level fixture with genesis, modes and envelopes on ``ssds-rules/2``."""

    SYSTEM = L8I_RULESET
    MODES = {"pem": {"mode": "UNGOVERNED"}, "*": {"mode": "NATIVE", "ruleset": L8I_RULESET}}


class ItemLevelBuild3(ItemLevelBuild4):
    """The item-level fixture on ``ssds-rules/3``."""

    SYSTEM = L8KN_RULESET
    MODES = {"pem": {"mode": "UNGOVERNED"}, "*": {"mode": "NATIVE", "ruleset": L8KN_RULESET}}


class FrozenCells(Tools):
    """RR-14 and A20-7: on ``/1``, ``/2`` and ``/3`` the RR-1 to RR-3 histories, H2 and the two-tip history derive no
    ``REREVIEW``, and their routes keep the base's strand (SD-300, SD-307)."""

    def assert_strand(self, answer):
        w = self.w()
        self.assertNotEqual(w.s.h.ruleset(w.s.n)["system"], "ssds-rules/4")
        r = self.routes()
        self.assertEqual((r["answer"], r["discharge"], r["review"], r["item"]),
                         (answer, "OPEN", ["ANSWERED"], ("OPEN", "item-level-review")))
        self.assertEqual((r["revalidate"], r["rereview"], r["coordinate"], r["disagreement"], r["ready"]),
                         ([], [], [], [], []))

    def test_rr14_p8(self):
        a = self.lost_answer()
        self.assert_strand(a["id"])

    def test_rr14_part_naming(self):
        a = self.lost_answer(part=0)
        self.assert_strand(a["id"])

    def test_rr14_human(self):
        a = self.lost_answer(human=True)
        self.assert_strand(a["id"])

    def test_a20_7_h2(self):
        p1, a2, _, _ = self.h2()
        self.assert_strand(p1["id"])

    def test_a20_7_two_tips(self):
        p1 = self.answer_item(human=True, outcome="PASS")
        for read in (False, True):
            got, a = self.offer_human(self.superseding("NO_PASS", p1["id"], read=read), self.original_second)
            self.admitted(got)
            self.revoke(a["id"])
        self.assert_strand(p1["id"])


    def frozen_replay(self, form):
        _, heads = self.replay_heads(form)
        seen, head = self.replay(heads)
        self.assertEqual([self.kinds(seen[h]).count("REREVIEW") for h in heads] + [self.kinds(head).count("REREVIEW")],
                         [0, 0, 0])

    def test_rr15_replay_frozen_form_1(self):
        """RR-15 (§8) on the frozen systems: form 1's history replays cold and warm alike at the heads before and
        after the revocation, a ``/33`` checkpoint is rejected, and no ``REREVIEW`` is derived at any head (SD-300).
        Equality with the base's own values is the slice-3 differential run's, not this cell's (build record)."""
        self.frozen_replay(1)

    def test_a20_8_replay_frozen_h2(self):
        """A20-8 (§8) on the frozen systems: H2's history, as ``test_rr15_replay_frozen_form_1`` (SD-307)."""
        self.frozen_replay(2)


class Frozen1(FrozenCells, g2r11.ItemLevelBuild):
    """``ssds-rules/1``."""


class Frozen2(FrozenCells, ItemLevelBuild2):
    """``ssds-rules/2``."""


class Frozen3(FrozenCells, ItemLevelBuild3):
    """``ssds-rules/3``."""


# -- RR-11's edge variant "none: WAITING 'no eligible judge'" (B3; Sol review blocker 2) -------------------------

class NoJudge4(Tools, ItemLevelBuild4):
    """``ItemLevelBuild4`` whose policy names no humans for the item-level ``REVIEW``'s domain (``plan``): the
    fixture's ``[domains.plan]`` table, which ``g2r11.ItemLevelBuild.extra_policy`` appends last, is dropped (the
    ``D4`` humans and the registered keys stay). With ``UNKNOWN`` judged authors no fresh agent is eligible either."""

    def extra_policy(self):
        policy = super().extra_policy()
        cut = policy.index("[domains.plan]\n")
        self.assertNotIn("\n[", policy[cut:], "the plan table is the last one")
        return policy[:cut]

    def assert_none(self, o, w=None):
        w = w or self.w()
        self.assertIn("UNKNOWN", w.judged_authors(o))
        self.assertEqual(w.eligible_judges(o), ())
        self.assertEqual(w.readiness(o).waiting_on, ("no eligible judge",))
        self.assertEqual(w.readiness(o).state, "WAITING")
        self.assertEqual(self.missing_judge(o, w), [({"waiting": o.id}, f"{o.kind} waits on a missing judge")])

    def assert_rereview_none(self, lost):
        w = self.w()
        (rr,) = self.rereviews(w)
        self.assertEqual((rr.target, rr.params, rr.holder, rr.plan), (self.target, {"lost": lost}, "REVIEWER",
                                                                       w.items.all[0].plan))
        self.assertEqual(w.judged_authors(rr), w.judged_authors(self.o))
        self.assertEqual(w.eligible_judges(rr), w.eligible_judges(self.o))
        self.assert_none(rr, w)
        self.assertIsNone(select_judge(w, rr))

    def test_rr11_none_item_level_review_waits(self):
        """RR-11's reference behaviour: the item-level ``REVIEW`` with ``UNKNOWN`` judged authors and no eligible
        human waits on "no eligible judge", with the existing missing-judge attention."""
        self.absorbed_back()
        self.assertEqual(self.plan_humans(), ())
        self.assertIn(self.o.id, [o.id for o in self.w().obligations])
        self.assert_none(self.o)

    def test_rr11_none_form_1(self):
        """RR-11, form 1, none eligible: ``REREVIEW(target, a)`` waits on "no eligible judge", with the existing
        missing-judge attention, as the item-level ``REVIEW`` does."""
        a = self.answer_item(outcome="NO_PASS")
        self.absorbed_back()
        self.revoke(a["id"])
        self.assert_rereview_none(a["id"])

    def test_rr11_none_form_2(self):
        """RR-11, form 2 (H2), none eligible: ``REREVIEW(target, A2)``, the same."""
        p1 = self.answer_item(human=True, outcome="PASS")
        got, a2 = self.offer_human(self.superseding("NO_PASS", p1["id"]), self.original_second)
        self.admitted(got)
        self.absorbed_back()
        self.revoke(a2["id"])
        self.assert_rereview_none(a2["id"])


class NoJudge4Schema2(Schema2, NoJudge4):
    """RR-11's none variant on activated schema-2 ``/4``."""


# -- RR-7's C3 discriminator (m4; Sol review blocker 4) --------------------------------------------------------------

class NonExactPartReviews:
    """``ItemLevelBuild4`` whose part reviews carry their output entries in class ``CONSUMER:REVIEW`` instead of
    ``EXACT`` (the contract item revision's entry stays ``EXACT``). Admission's minimum (``review_minimum_codes``,
    ``covers_outputs``) reads only the ``(unit, rev)`` pairs, so these reviews are admitted as before; catalogue §4.4
    lets an ``EQUIVALENCE`` of class ``EDITORIAL`` cover such an entry, so a part review can stay current across a
    moved output. The edit that moves the output is a foreign push absorbed by Admission, not a part's task."""

    def part_verdict(self, x):
        verdict = super().part_verdict(x)
        basis = [e if e["target"]["unit"] == "plan.work.item" else {**e, "class": "CONSUMER:REVIEW"}
                 for e in verdict["basis"]]
        return with_id({**verdict, "basis": basis})

    def move_output(self):
        old = self.w().s.cur("records")
        self.foreign({"records.md": "# Records\nThe part, reworded.\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        moved = self.w().s.cur("records")
        self.assertNotEqual(old, moved)
        return old, moved

    def admit_equivalence(self, old, moved):
        from ._scenario import attested

        eq = record("EQUIVALENCE", target={"unit": "records", "from": old, "to": moved, "class": "EDITORIAL"},
                    outcome="EQUIVALENT", actor=self.human())
        got = self.human_put(*attested(eq))
        self.assertIn(eq["id"], got.admitted, got)
        return eq

    def editorial_move(self):
        old, moved = self.move_output()
        self.admit_equivalence(old, moved)
        return old

    def a22_partition(self, decision, *, records_scope=True):
        import hashlib
        from .test_gate_lift_l7f import CLAIMS

        issued = self.issue_for(decision)
        spec = json.dumps({"parts": [{"obligations": ["o1"], "write_scope": ["records.md"] if records_scope else []},
                                     {"obligations": ["o2"], "write_scope": []}], "order": []},
                          sort_keys=True, separators=(",", ":"))
        digest = "sha256:" + hashlib.sha256(spec.encode()).hexdigest()
        answer = record("COORDINATION_DECISION", target={"records": [decision.id]}, outcome="PARTITION",
                        fields={"tasks": []})
        answer = self.bind(with_id({**answer, "refs": [{"store": "LEDGER", "digest": digest,
                                                       "media_type": "application/json"}]}), issued)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                  fields={"slots": dict(CLAIMS)}), issued)
        got = self.put(self.signed(issued, [answer, result], objects={digest: spec}))
        self.assertIn(answer["id"], got.admitted, got)
        return answer["id"]



class CoveredMove4(NonExactPartReviews, Tools, ItemLevelBuild4):
    def a22_decision(self, w, uncovered_rev):
        item = w.items.all[0]
        self.assertEqual((item.discharge(), item.route.route), ("OPEN", "COORDINATE:item-level-no-part"))
        (decision,) = [o for o in item.route.decisions if o.target.get("condition") == "item-level-no-part"]
        self.assertEqual(w.readiness(decision).state, "READY")
        brief = self.brief(decision, w).text
        self.assertIn("judged content with no current covering entry", brief)
        self.assertIn(uncovered_rev, brief)
        self.assertIn('"unit": "records"', brief)
        self.assertNotIn(self.o.id, [o.id for o in w.obligations])
        self.assertEqual((self.revalidations(w), self.rereviews(w)), ([], []))
        return decision

    def test_rr7_m4_moved_output_kept_discharged_by_an_equivalence(self):
        """A22-4: the equivalence keeps the parts discharged, but only the principal can handle the old target."""
        from ssds.derivation.state import T

        a = self.lost_answer()
        rr = self.the_rereview(a["id"])
        w = self.w()
        item = w.items.all[0]
        outputs = [dict(p.outputs) for p in item.parts]
        rev = outputs[0]["records"]
        (part_review,) = [r for r in w.s.of_kind("REVIEW") if w.s.record(r)["target"] == {"transformation": self.x0}
                          and w.s.record(r)["outcome"] == "PASS"]
        self.assertEqual({e["target"]["unit"]: e["class"] for e in w.s.record(part_review)["basis"]},
                         {"plan.work.item": "EXACT", "records": "CONSUMER:REVIEW"})
        old, moved = self.move_output()
        self.assertEqual(old, rev)
        w = self.w()
        self.assertEqual(([p.discharge() for p in w.items.all[0].parts], self.rereviews(w)),
                         (["OPEN", "DISCHARGED"], []),
                         "without the equivalence the move reopens the part (the existing RR-7 structure)")
        self.assertEqual(w.items.all[0].route.route.split(":", 1)[0], "partitioned")
        self.assertNotIn(self.o.id, [o.id for o in w.obligations])
        eq = self.admit_equivalence(rev, moved)
        w = self.w()
        item = w.items.all[0]
        self.assertEqual((w.d.current(eq["id"]), w.d.j.nonind(eq["id"])), (T, False))
        self.assertEqual(w.s.cur("records"), moved, "the output moved and was not re-integrated")
        self.assertEqual([dict(p.outputs) for p in item.parts], outputs)
        self.assertEqual(item.item_level_target, self.target)
        self.assertEqual([p.discharge() for p in item.parts], ["DISCHARGED", "DISCHARGED"])
        self.assertEqual(item.parts[0].predicate_terms["review"], T)
        self.assertEqual(w.d.current(part_review), T)
        self.assertEqual(item._objections, [])
        self.assertEqual((w.answer(self.o), w.s.status1(a["id"]), w.discharge(self.o)), (a["id"], "REVOKED", "OPEN"))
        self.assertNotIn(rr.id, [x.id for x in w.obligations])
        self.a22_decision(w, rev)

    def test_row2a_revocation_free_strand_after_a_covered_move(self):
        """A22-4: route 4 also handles a vanished passing answer when the result cannot be reviewed."""
        from ssds.derivation.state import F, T

        p = self.answer_item(outcome="PASS")
        w = self.w()
        item = w.items.all[0]
        self.assertEqual((w.discharge(self.o), item.discharge(), w.d.current(p["id"])), ("DISCHARGED", "DISCHARGED", T))
        outputs = [dict(q.outputs) for q in item.parts]
        rev = outputs[0]["records"]
        old, moved = self.move_output()
        self.assertEqual(old, rev)
        self.assertNotEqual(moved, rev)
        eq = self.admit_equivalence(rev, moved)
        w = self.w()
        item = w.items.all[0]
        self.assertEqual((w.d.current(eq["id"]), w.s.cur("records")), (T, moved))
        self.assertEqual([dict(q.outputs) for q in item.parts], outputs, "the part was not re-integrated")
        self.assertEqual(([q.discharge() for q in item.parts], item.item_level_target),
                         (["DISCHARGED", "DISCHARGED"], self.target))
        self.assertEqual({e["target"]["unit"]: e["class"] for e in p["basis"] if e["mode"] == "content"}.get("records"),
                         "EXACT", "the PASS reads the moved output exactly")
        self.assertEqual((w.d.current(p["id"]), w.d.judgment_lost(w.s.record(p["id"]), w.d.frame_of(p["id"]))),
                         (F, True))
        self.assertNotEqual(w.s.status1(p["id"]), "REVOKED", "no revocation")
        self.assertEqual((w.answer(self.o), w.discharge(self.o)), (p["id"], "OPEN"))
        self.a22_decision(w, rev)

    def test_a22_discharged_item_stays_discharged(self):
        """A22-6: a holding older non-EXACT review can outlive current EXACT answerability."""
        from ._scenario import content

        w = self.w()
        self.assertTrue(all(w.item_review_coverage(self.target).values()))
        verdict = self.item_verdict(self.target, basis=[content("records", w.s.cur("records"), "CONSUMER:REVIEW")])
        got, prior, _ = self.by_reviewer(self.o, verdict)
        self.assertIn(prior["id"], got.admitted, got)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")

        self.editorial_move()
        w = self.w()
        item = w.items.all[0]
        self.assertFalse(item.waived)
        self.assertTrue(any(not choices for choices in w.item_review_coverage(self.target).values()))
        self.assertEqual((item.discharge(), item.route.route, item.route.decisions), ("DISCHARGED", "discharged", ()))
        self.assertNotIn(self.o.id, [o.id for o in w.obligations])
        self.assertEqual((self.rereviews(w), self.revalidations(w)), ([], []))

    def test_a22_empty_repartition_reaches_discharge(self):
        from ._scenario import attested, content

        self.answer_item(outcome="PASS")
        rev = self.editorial_move()
        decision = self.a22_decision(self.w(), rev)
        partition = self.a22_partition(decision)
        self.a22_work_new_part(partition, 0, {}, human=True)
        self.a22_work_new_part(partition, 1, {})
        w = self.w()
        item = w.items.all[0]
        new_target = item.item_level_target
        self.assertNotEqual(new_target, self.target)
        (review,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target == new_target]
        self.assertEqual(w.readiness(review).state, "READY")
        v = self.item_verdict(new_target, actor=self.human(), basis=[content("records", w.s.cur("records"))])
        self.admitted(self.by_human(*attested(v)))
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")

    def test_a22_editing_repartition_reopens_old_part(self):
        self.answer_item(outcome="PASS")
        rev = self.editorial_move()
        old = self.w().items.all[0].parts[0].obligation.id
        partition = self.a22_partition(self.a22_decision(self.w(), rev))
        self.a22_work_new_part(partition, 0, {"records.md": "# Records\nThe part, again.\n"})
        old_part = next(p for p in self.w().items.all[0].parts if p.obligation.id == old)
        self.assertEqual((old_part.discharge(), old_part.route.route), ("OPEN", "COORDINATE:budget-spent"))

    def test_a22_amend_prose_retires_old_obligation(self):
        self.answer_item(outcome="PASS")
        rev = self.editorial_move()
        current = self.w()
        decision = self.a22_decision(current, rev)
        key = current.items.all[0].key
        req, *_ = self.principal(decision, files={"plans/work.md": plan_text(self.BLOCK, prose="Reframe the item.\n")})
        self.admitted(self.put(req))
        w = self.w()
        self.assertFalse(any(i.key == key for i in w.items.all))
        self.assertNotIn(self.o.id, [o.id for o in w.obligations])
        self.assertNotIn(decision.id, [o.id for o in w.obligations])

    def test_a22_carried_review_requires_covering_entries(self):
        self.answer_item(outcome="NO_PASS")
        w = self.w()
        self.assertEqual(w.discharge(self.o), "REFUSED")
        self.assertNotIn(self.o.id, [o.id for o in w.obligations])
        partition = self.a22_partition(self.route_4_decision())
        self.a22_work_new_part(partition, 0, {"records.md": "# Records\nRedone.\n"})
        self.a22_work_new_part(partition, 1, {})
        w = self.w()
        carried = w.items.all[0].item_level_target
        (review,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target == carried]
        self.assertNotEqual(review.id, self.o.id)
        decision = self.route_4_decision()
        self.assertEqual(w.readiness(review).state, "READY")
        self.editorial_move()
        w = self.w()
        self.assertEqual(w.items.all[0].item_level_target, carried)
        self.assertTrue(all(p.discharge() == "DISCHARGED" for p in w.items.all[0].parts))
        self.assertNotIn(review.id, [o.id for o in w.obligations])
        self.assertEqual(self.route_4_decision().id, decision.id, "the same item-level-no-part chain remains")


class CoveredMove4Schema2(Schema2, CoveredMove4):
    """RR-7's C3 discriminator on activated schema-2 ``/4``."""


class FrozenCoveredMove(NonExactPartReviews, Tools):
    assert_strand = FrozenCells.assert_strand

    def test_a22_historical_covered_move_still_waits(self):
        passing = self.answer_item(outcome="PASS")
        self.editorial_move()
        self.assertEqual([p.discharge() for p in self.w().items.all[0].parts], ["DISCHARGED", "DISCHARGED"])
        self.assert_strand(passing["id"])


class FrozenCoveredMove1(FrozenCoveredMove, g2r11.ItemLevelBuild):
    """Only the moved-output wait is needed here; RR-14/RR-15 cover the other frozen legs."""


class FrozenCoveredMove2(FrozenCoveredMove, ItemLevelBuild2):
    """A22-8's historical wait on /2."""


class FrozenCoveredMove3(FrozenCoveredMove, ItemLevelBuild3):
    """A22-8's historical wait on /3."""


class WaivedMove4(NonExactPartReviews, Tools, ItemLevelBuild4):
    def extra_policy(self):
        return super().extra_policy() + '[workflow]\nwaive_item_level_review = ["DOCUMENT"]\n'

    def parts_integrated(self):
        partition_spent(self)
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe part.\n"})
        self.issued1, self.x1 = self.work_part(1, {})
        return self.w().items.all[0].item_level_target

    def item_review(self):
        # The base fixture saves the canonical identity before the test. A waived item never derives it.
        from ssds.derivation.workflow import make

        return make("REVIEW", self.target, plan=self.w().items.all[0].plan)

    def test_a22_waived_item_stays_discharged(self):
        for move in (False, True):
            if move:
                self.editorial_move()
            w = self.w()
            item = w.items.all[0]
            self.assertTrue(item.waived)
            self.assertEqual(item.discharge(), "DISCHARGED")
            if move:
                self.assertTrue(any(not choices for choices in w.item_review_coverage(self.target).values()))
            self.assertEqual(item.unreviewable_content, (), "the waived item does not trigger A22's route-4 reason")
            self.assertNotIn(self.o.id, [o.id for o in w.obligations])
            self.assertEqual((item.route.decisions, self.rereviews(w), self.revalidations(w)), ((), [], []))


class WaivedMove4Schema2(Schema2, WaivedMove4):
    """A22-6 with activated schema 2."""


class UnownedMove4(Tools, ItemLevelBuild4):
    """A22-10: the write scope covers a path but does not name the unclassified unit."""

    BLOCK = item_block(kind="DOCUMENT", write_scope='["records.md", "loose.md"]', affected='["records.md", "loose.md"]',
                       o1_verifier='"REVIEW"', secondary="[]", dependencies="{}", budget=1)

    def setUp(self):
        self.EXTRA_FILES = {**type(self).EXTRA_FILES, "loose.md": "initial\n"}
        super().setUp()

    def part_verdict(self, x):
        verdict = super().part_verdict(x)
        return with_id({**verdict, "basis": [e for e in verdict["basis"] if e["target"]["unit"] != "ssds.unclassified"]})

    def item_verdict(self, *args, **kwargs):
        verdict = super().item_verdict(*args, **kwargs)
        return with_id({**verdict, "basis": [e for e in verdict["basis"] if e["target"]["unit"] != "ssds.unclassified"]})

    def parts_integrated(self):
        partition_spent(self, part0_scope=["records.md", "loose.md"])
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe part.\n", "loose.md": "loose\n"})
        self.issued1, self.x1 = self.work_part(1, {})
        return self.w().items.all[0].item_level_target

    def test_a22_unowned_output_does_not_wait(self):
        from ._scenario import content

        lost = self.lost_answer()
        rev = self.w().s.cur("ssds.unclassified")
        self.foreign({"loose.md": "edited by someone else\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        w = self.w()
        self.assertNotEqual(w.s.cur("ssds.unclassified"), rev)
        item = w.items.all[0]
        self.assertIn("ssds.unclassified", item.parts[0].outputs)
        self.assertEqual([p.discharge() for p in item.parts], ["DISCHARGED", "DISCHARGED"])
        (judged,) = w.item_review_coverage(self.target)
        self.assertEqual(judged, ("records", w.s.cur("records")))
        route = self.the_rereview(lost["id"])
        got, review, _ = self.by_reviewer(route, self.item_verdict(
            self.target, basis=[content(*judged)]))
        self.assertIn(review["id"], got.admitted, got)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")


class UnownedMove4Schema2(Schema2, UnownedMove4):
    """A22-10 with activated schema 2."""


SCOPE_UNITS = """
[[unit]]
id = "plan.scope"
kind = "PLAN"
role = "composite"
scope = [{ file = "plans/scope.md" }]

[[unit]]
id = "plan.scope.objective"
part_of = "plan.scope"
subject = false
scope = [{ file = "plans/scope.md", heading = ["Objective"] }]

[[unit]]
id = "plan.scope.rescope"
part_of = "plan.scope"
subject = false
scope = [{ file = "plans/scope.md", heading = ["Rescope"] }]
"""
SCOPE_BLOCK = item_block(kind="MIGRATE", write_scope='[".ssds/manifest.toml", "records.md"]', affected='["records"]',
                         scientific="NOT_APPLIES", o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                         slots='["claims","unverified_assumptions","deviations","o1_content"]',
                         objective_ref="#rescope").replace('item = "work"', 'item = "rescope"')
SCOPE_TEXT = ("# Scope\n\n## Objective\n\nRescope the record body.\n\n## Rescope\n\nDeclare records.body over the "
              "whole record file.\n\n### o1\n\nThe change is independently accepted.\n\n### o2\n\nThe change is "
              f"reviewed.\n\n```ssds-item\n{SCOPE_BLOCK}```\n")


class ScopePlanWork:
    def issue_scope_task(self):
        s = self.derive().s
        objective = {"unit": "plan.scope.objective", "rev": s.view.rev("plan.scope.objective")}
        items = [{"unit": "plan.scope.rescope", "rev": s.view.rev("plan.scope.rescope")}]
        accepted = self.plan_acceptance(objective=objective, items=items, units=("plan.scope",))
        self.admitted(self.by_human(accepted))
        item = next(i for i in self.w().items.all if i.unit == "plan.scope.rescope")
        return self.issue_for(item.obligation)

    def work_scope_plan(self, files, task=None):
        """Accept, review and integrate the second plan's candidate through signed Admission."""
        from ssds.derivation.frames import frame_of, transformation_of
        from ssds.dispatcher.requests import integration_due, integration_request
        from ssds.ledger.read import transformation_id
        from ._deployed_plan import boot_slots
        from ._scenario import attested, content

        task = self.issue_scope_task() if task is None else task
        item = next(i for i in self.w().items.all if i.unit == "plan.scope.rescope")
        head = self.head()
        cand = self.candidate_on(head, files)
        x = transformation_id(head, cand)
        result = record("TASK_RESULT", target={"task": task.envelope["task_id"], "candidate": cand, "base": head,
                                               "transformation": x},
                        outcome="COMPLETE", frame={"transformation": x}, fields={"slots": boot_slots(self)})
        result = self.bind(with_id(result), task)
        self.admitted(self.admit(self.signed(task, [result])))
        w = self.w()
        conformance = w.conformance(result["id"])
        self.assertTrue(conformance.clean, conformance.view())
        state = w.s
        frame = frame_of(state, transformation_of(state, x))
        basis = [content("plan.scope.rescope", state.view.rev("plan.scope.rescope"))] + [
            content(u, frame.candidate_rev(u)) for u in sorted(frame.changed) if frame.candidate_rev(u) is not None]
        uncertainty = conformance.uncertainty
        review = record("REVIEW", target={"transformation": x}, outcome="PASS", actor=self.human(),
                        frame={"transformation": x}, basis=basis,
                        fields={"memory_uncertainty": {"obligation": uncertainty[0], "cause": uncertainty[1]}}
                        if uncertainty is not None else {})
        self.admitted(self.by_human(*attested(review)))
        due = integration_due(self.w(), x)
        self.assertTrue(due.due, due)
        got = self.put(integration_request(task, cand, len(self.entries()) - 1, self.head()))
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        return item, x, sorted(frame.changed)


class ContainedMoveFixture(ScopePlanWork, Tools, ItemLevelBuild4):
    """RR-7's C3 discriminator on a history SD-314 admits (item 163): every content entry of every review is
    ``EXACT``. ``records`` is a composite with one member, ``records.body`` (its heading section). Part ``o1``'s
    review covers ``records.body`` through its ``EXACT`` entry on ``records``, the containing unit at its revision
    (the one coverage test, ``Workflow._covers_judged_content``: "a content entry on a unit containing it at that
    unit's revision", I2). The move is another plan's governed ``MIGRATE`` item whose candidate changes only the
    manifest: it rescopes ``records.body`` inside ``records``. A term is part of a unit's content
    (``TreeView.cid``), so ``records.body``'s revision moves, while ``records``'s bytes, terms and semantic
    declarations, so its revision (``TreeView.rev``), do not. (An absorbed foreign push adopts no structure:
    ``engine`` admits adopted deltas only for the reserved leaves, so the rescope must be integrated.)"""

    BODY = '[[unit]]\nid = "records.body"\npart_of = "records"\nsubject = false\n'
    HEADING = 'scope = [{ file = "records.md", heading = ["Records"] }]\n'
    WHOLE = 'scope = [{ file = "records.md" }]\n'
    SCOPE_PLAN = SCOPE_TEXT

    def setUp(self):
        from unittest import mock
        from . import test_gate_lift_l3c as l3c
        leaf = 'id = "records"\n    kind = "EVIDENCE_RECORD"\n'
        self.assertEqual(l3c.MANIFEST.count(leaf), 1)
        self.EXTRA_UNITS = type(self).EXTRA_UNITS + self.BODY + self.HEADING + SCOPE_UNITS
        self.EXTRA_FILES = {**type(self).EXTRA_FILES, "plans/scope.md": self.SCOPE_PLAN}
        with mock.patch.object(l3c, "MANIFEST", l3c.MANIFEST.replace(leaf, leaf + '    role = "composite"\n')):
            super().setUp()

    def part_verdict(self, x):
        verdict = super().part_verdict(x)
        basis = [e for e in verdict["basis"] if e["target"]["unit"] != "records.body"]
        return with_id({**verdict, "basis": basis})

    def rescope(self, replacement=None, *, task=None):
        manifest = self.text(".ssds/manifest.toml")
        declaration = self.BODY + self.HEADING
        self.assertEqual(manifest.count(declaration), 1)
        replacement = self.BODY + self.WHOLE if replacement is None else replacement
        return self.work_scope_plan({".ssds/manifest.toml": manifest.replace(declaration, replacement)}, task)

    def finish_from_brief(self, route, direct_rev):
        """A22-1/2/7/11: an actual answer built from the brief passes the same coverage owner as derivation."""
        from ._scenario import content

        w = self.w()
        self.assertEqual(w.readiness(route).state, "READY")
        section = dict(self.brief(route, w).sections)["Item-level review basis"]
        rows = json.loads(section.split("\n\n", 1)[1])
        body = next(row for row in rows if row["judged"]["unit"] == "records.body")
        self.assertEqual(body["judged"]["rev"], direct_rev)
        self.assertEqual(body["covering_entries"], [content("records", w.s.cur("records"))])
        basis = body["covering_entries"]
        for row in rows:
            self.assertIn(basis[0], row["covering_entries"])
        bad_basis = [("STALE_BASIS", content("records.body", direct_rev))]
        for member in ("records.body", "records.renamed"):
            if member in w.s.view.structure.units:
                bad_basis.append(("REVIEW_BASIS_MINIMUM", content(member, w.s.cur(member))))
        for code, entry in bad_basis:
            got, failed, _ = self.by_reviewer(route, self.item_verdict(self.target, basis=[entry]))
            self.assertNotIn(failed["id"], got.admitted, got)
            self.assertIn(code, dict(got.refused).get(failed["id"], ()), got)
        got, review, _ = self.by_reviewer(route, self.item_verdict(self.target, basis=basis))
        self.assertIn(review["id"], got.admitted, got)
        item = next(i for i in self.w().items.all if i.unit == "plan.work.item")
        self.assertEqual(item.discharge(), "DISCHARGED")

    def finish_revalidation(self, direct_rev):
        (revalidation,) = [o for o in self.w().obligations
                           if o.kind == "REVALIDATE" and o.params.get("for") == self.o.id]
        self.finish_from_brief(revalidation, direct_rev)


class ContainedMove4(ContainedMoveFixture):
    def test_a22_unanswered_review_brief(self):
        direct_rev = self.w().s.cur("records.body")
        self.rescope()
        (review,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target == self.target]
        before = self.head_position()
        self.finish_from_brief(review, direct_rev)
        seen, after = self.replay([before])
        self.assertIn("REVIEW", self.kinds(seen[before]))
        self.assertNotIn(review.id, [o[3] for o in after["obligations"]])

    def test_a22_removed_member_revalidation(self):
        self.answer_item(outcome="PASS")
        direct_rev = self.w().s.cur("records.body")
        self.rescope(replacement="")
        self.assertNotIn("records.body", self.w().s.view.structure.units)
        self.finish_revalidation(direct_rev)

    def test_a22_removed_member_rereview(self):
        lost = self.lost_answer()
        direct_rev = self.w().s.cur("records.body")
        self.rescope(replacement="")
        (route,) = self.rereviews()
        self.assertEqual(route.params, {"lost": lost["id"]})
        self.finish_from_brief(route, direct_rev)

    def test_a22_renamed_member_revalidation(self):
        self.answer_item(outcome="PASS")
        direct_rev = self.w().s.cur("records.body")
        self.rescope(replacement=self.BODY.replace("records.body", "records.renamed") + self.HEADING)
        self.assertIn("records.renamed", self.w().s.view.structure.units)
        self.finish_revalidation(direct_rev)

    def test_a22_renamed_member_rereview(self):
        lost = self.lost_answer()
        direct_rev = self.w().s.cur("records.body")
        self.rescope(replacement=self.BODY.replace("records.body", "records.renamed") + self.HEADING)
        (route,) = self.rereviews()
        self.assertEqual(route.params, {"lost": lost["id"]})
        self.finish_from_brief(route, direct_rev)

    def test_rr7_m4_contained_output_moved_by_a_rescope(self):
        """RR-7, C3, on an all-``EXACT`` history (SD-314). Form 1 is due. Then ``records.body``, an output of part
        ``o1``, moves by another item's integrated manifest-only rescope inside ``records``, without re-integrating
        the part. Shapes first: every content entry of every review is ``EXACT``; the part review has no entry on
        ``records.body`` and covers it through ``records``; the output moved and ``records`` did not; the parts'
        integrated outputs and the item-level target are unchanged; both parts stay ``DISCHARGED`` with part
        ``o1``'s review current; the item routes ``item-level-review``; the item-level ``REVIEW`` is derived on the
        same target, answered by the revoked answer and ``OPEN``, with no standing objection and no ``REVALIDATE``.
        Under A22 the existing REREVIEW survives and can be answered from its brief."""
        from ssds.derivation.state import T

        a = self.lost_answer()
        rr = self.the_rereview(a["id"])
        w = self.w()
        item = next(i for i in w.items.all if i.unit == "plan.work.item")
        outputs = [dict(p.outputs) for p in item.parts]
        self.assertEqual([sorted(o) for o in outputs], [["records.body"], []], "out(o1) is the innermost unit")
        body, whole = outputs[0]["records.body"], w.s.cur("records")
        (part_review,) = [r for r in w.s.of_kind("REVIEW") if w.s.record(r)["target"] == {"transformation": self.x0}
                          and w.s.record(r)["outcome"] == "PASS"]
        self.assertEqual(sorted(e["target"]["unit"] for e in w.s.record(part_review)["basis"]),
                         ["plan.work.item", "records"], "records.body is covered through its container")
        self.assertTrue(w.covers_outputs(part_review, self.x0))
        other, x, changed = self.rescope()
        self.assertEqual((other.plan, changed), ("plan.scope", ["ssds.manifest"]), "another item; only the manifest")
        w = self.w()
        self.assertEqual({e["class"] for r in w.s.of_kind("REVIEW") for e in w.s.record(r)["basis"]
                          if e["mode"] == "content"}, {"EXACT"}, "SD-314: every content entry of every review is EXACT")
        self.assertEqual(w.s.view.structure.units["records.body"].scope[0].to_json(), {"file": "records.md"})
        self.assertNotEqual(w.s.cur("records.body"), body, "the output moved")
        self.assertEqual(w.s.cur("records"), whole, "its container did not")
        item = next(i for i in w.items.all if i.unit == "plan.work.item")
        self.assertEqual([dict(p.outputs) for p in item.parts], outputs, "the part was not re-integrated")
        self.assertEqual(item.item_level_target, self.target)
        self.assertEqual([p.discharge() for p in item.parts], ["DISCHARGED", "DISCHARGED"])
        self.assertEqual((item.parts[0].predicate_terms["review"], w.d.current(part_review)), (T, T))
        self.assertEqual((item.discharge(), item.route.route, item._objections), ("OPEN", "item-level-review", []))
        (o,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target.get("integrated") == "ITEM"]
        self.assertEqual((o.id, o.target), (self.o.id, self.target))
        self.assertEqual((w.answer(o), w.s.status1(a["id"]), w.discharge(o)), (a["id"], "REVOKED", "OPEN"))
        self.assertEqual(self.revalidations(w), [])
        self.assertEqual(self.rereviews(w), [rr])
        self.finish_from_brief(rr, body)

    def test_row2a_strand_after_a_contained_move(self):
        """A22-1: the contained move loses an EXACT item-level PASS without reopening its parts."""
        from ssds.derivation.state import F, T

        p = self.answer_item(outcome="PASS")
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.d.current(p["id"])), ("DISCHARGED", T))
        self.assertEqual({e["target"]["unit"]: e["class"] for e in p["basis"] if e["mode"] == "content"},
                         {"records.body": "EXACT"}, "the PASS reads the output exactly")
        body = w.s.cur("records.body")
        self.rescope()
        w = self.w()
        self.assertEqual({e["class"] for r in w.s.of_kind("REVIEW") for e in w.s.record(r)["basis"]
                          if e["mode"] == "content"}, {"EXACT"})
        self.assertNotEqual(w.s.cur("records.body"), body)
        self.assertEqual((w.d.current(p["id"]), w.d.judgment_lost(w.s.record(p["id"]), w.d.frame_of(p["id"]))),
                         (F, True))
        self.assertNotEqual(w.s.status1(p["id"]), "REVOKED", "no revocation")
        self.finish_revalidation(body)


class ContainedMove4Schema2(Schema2, ContainedMove4):
    """RR-7's all-``EXACT`` C3 discriminator on activated schema-2 ``/4``."""


class UncoveredRetainedWork4(ScopePlanWork, NonExactPartReviews, Tools, ItemLevelBuild4):
    EXTRA_FILES = {**ItemLevelBuild4.EXTRA_FILES, "plans/scope.md": SCOPE_TEXT}
    EXTRA_UNITS = ItemLevelBuild4.EXTRA_UNITS + SCOPE_UNITS

    def test_a22_retained_work_outside_every_part(self):
        from ._scenario import attested, content

        self.answer_item(outcome="NO_PASS")
        partition = self.a22_partition(self.route_4_decision(), records_scope=False)
        self.a22_work_new_part(partition, 0, {}, human=True)
        self.a22_work_new_part(partition, 1, {}, human=True)
        w = self.w()
        item = next(i for i in w.items.all if i.unit == "plan.work.item")
        new_target = item.item_level_target
        self.assertNotEqual(new_target, self.target)
        self.assertEqual(item.uncovered_subjects, {"records"})
        old = w.s.cur("records")
        verdict = self.item_verdict(new_target, actor=self.human(), basis=[content("records", old)])
        self.admitted(self.by_human(*attested(verdict)))
        w = self.w()
        item = next(i for i in w.items.all if i.unit == "plan.work.item")
        self.assertEqual(item.unreviewable_content, ())
        self.assertTrue(all(part.discharge() == "DISCHARGED" for part in item.parts))

        other, _, _ = self.work_scope_plan({"records.md": "# Records\nEdited by a different item.\n"})
        self.assertEqual(other.plan, "plan.scope")
        w = self.w()
        item = next(i for i in w.items.all if i.unit == "plan.work.item")
        self.assertNotEqual(w.s.cur("records"), old)
        self.assertEqual(item.uncovered_subjects, {"records"})
        self.assertEqual(item.item_level_target, new_target)
        self.assertTrue(all(part.discharge() == "DISCHARGED" for part in item.parts))
        self.assertEqual(item.unreviewable_content, (("records", old),))
        self.assertEqual((item.uncovered_failing, item.no_part_objections), ((), []))
        self.assertEqual(item.route.route, "COORDINATE:item-level-no-part")


class UncoveredRetainedWork4Schema2(Schema2, UncoveredRetainedWork4):
    """A22-5 with activated schema 2."""


class DeadMember4(ContainedMoveFixture):
    # A declaration without a region must be named explicitly in the writer's scope.
    SCOPE_PLAN = SCOPE_TEXT.replace('"records.md"]', '"records.md", "records.body"]')

    def parts_integrated(self):
        partition = partition_spent(self)
        self.scope_task = self.issue_scope_task()  # issue while the member's heading still resolves
        self.a22_work_new_part(partition["id"], 0, {"records.md": "# Archive\nThe Records heading was removed.\n"})
        self.a22_work_new_part(partition["id"], 1, {})
        return next(i for i in self.w().items.all if i.unit == "plan.work.item").item_level_target

    def test_a22_dead_member_uses_membership_coverage(self):
        w = self.w()
        self.assertIn("records.body", w.s.view.structure.units)
        self.assertFalse(w.s.view.regions.get("records.body"))
        (review,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target == self.target]
        self.assertEqual(w.readiness(review).state, "READY")
        old = w.s.cur("records.body")
        self.rescope(replacement="", task=self.scope_task)
        self.assertNotIn("records.body", self.w().s.view.structure.units)
        self.finish_from_brief(review, old)



class DeadMember4Schema2(Schema2, DeadMember4):
    """A22-11's deleted member with activated schema 2."""


# -- RR-5's DISCHARGED_PROVISIONAL leg, through policy ----------------------------------------------------------------

class Provisional4(Tools, ItemLevelBuild4):
    """``ItemLevelBuild4`` whose policy lists ``REVIEW`` in ``[workflow] provisional_kinds`` (``provisional_scope``
    reads the policy first), so a ``PROVISIONAL`` passing sibling can discharge the item-level ``REVIEW``."""

    def extra_policy(self):
        return super().extra_policy() + '[workflow]\nprovisional_kinds = ["REVIEW"]\n'

    def test_rr5_provisional_inside_provisional_kinds(self):
        """RR-5: a revoked adverse answer gives ``REREVIEW``; a human's unbound passing sibling, a blocking challenge
        on it, then a ``RISK_OVERRIDE`` of that challenge: the sibling is ``PROVISIONAL`` and current, the item-level
        ``REVIEW`` reads ``DISCHARGED_PROVISIONAL``, and ``REREVIEW`` ends."""
        self.assertEqual(self.w().s.policy.flow("provisional_kinds"), ("REVIEW",))
        a = self.lost_answer()
        self.the_rereview(a["id"])
        p = self.sibling()
        c = self.challenge(p["id"])
        self.assertEqual(self.rereviews(), [])
        override = record("RISK_OVERRIDE", target={"record": c["id"]}, actor=self.human(),
                          fields={"continuation": {"subjects": [], "items": [], "kinds": []}})
        got = self.human_put(override)
        self.assertIn(override["id"], got.admitted, got)
        w = self.w()
        self.assertEqual((w.s.status1(p["id"]), w.d.current(p["id"])), ("PROVISIONAL", P))
        self.assertTrue(w.provisional_allowed(self.o, None))
        self.assertEqual((w.discharge(self.o), self.rereviews(w)), ("DISCHARGED_PROVISIONAL", []))


class Provisional4Schema2(Schema2, Provisional4):
    """RR-5's policy leg on activated schema-2 ``/4``."""


# -- A20-9: an owner on a domained item-level target ----------------------------------------------------------------

DOMAINED = item_block(kind="DOCUMENT", write_scope='["records.md", "src/"]', affected='["records.md", "src/"]',
                      o1_verifier='"REVIEW"', secondary="[]", dependencies="{}", budget=1)


class OwnerDomained4(Tools, ItemLevelBuild4):
    """A20-9's fixture: ``ItemLevelBuild4`` whose part ``o1`` writes ``src/`` (kind ``D4``), so the item-level judged
    content lies in domain ``D4``, and the policy names a human ``owner`` on ``D4`` and ``plan`` (as ``Owner4``)."""

    BLOCK = DOMAINED

    def extra_policy(self):
        owner = f'owner = "{self.human()}"\n'
        return super().extra_policy().replace("[domains.D4]\n", "[domains.D4]\n" + owner) \
            .replace("[domains.plan]\n", "[domains.plan]\n" + owner)

    def parts_integrated(self):
        partition_spent(self, part0_scope=["src/"])
        self.issued0, self.x0 = self.work_part(0, {"src/solver.py": "def step():\n    return 3\n"})
        self.issued1, self.x1 = self.work_part(1, {})
        item = self.w().items.all[0]
        self.assertEqual(([p.discharge() for p in item.parts], item.discharge(), item.route.route),
                         (["DISCHARGED", "DISCHARGED"], "OPEN", "item-level-review"), "the premise (L9c-R1)")
        return item.item_level_target

    def test_a20_9_owner_supersedes_an_agents_passing_answer(self):
        """A20-9, built outcome: the fixture is built through the real owners. An agent reviewer's passing answer P1
        is admitted; its judged content's domain is ``D4``, whose owner is the policy's human, not P1's author.
        Admission admits the owner's adverse A2 superseding P1 (§8.3 step 3's owner authority), and once A2 is
        revoked the H2 shape through it gives exactly ``REREVIEW(target, A2)``, which completes."""
        p1 = self.answer_item(outcome="PASS")
        w = self.w()
        record_ = w.s.record(p1["id"])
        self.assertEqual(w.d.j._policy_units(record_), ["src"])
        self.assertEqual((w.d.j.domain_of(record_), w.d.j.owner(record_)), ("D4", self.human()))
        self.assertNotEqual(record_["actor"], self.human())
        got, a2 = self.offer_human(self.superseding("NO_PASS", p1["id"]), False)
        self.admitted(got)
        self.assertEqual(self.w().discharge(self.o), "REFUSED")
        self.revoke(a2["id"])
        w = self.w()
        self.assertEqual((w.answer(self.o), w.s.superseded(p1["id"]), w.discharge(self.o)), (p1["id"], True, "OPEN"))
        rr = self.the_rereview(a2["id"])
        got, _ = self.re_review(rr, issued=self.dispatched(rr))
        self.admitted(got)
        w = self.w()
        self.assertEqual((w.discharge(self.o), w.items.all[0].discharge(), self.rereviews(w)),
                         ("DISCHARGED", "DISCHARGED", []))


class OwnerDomained4Schema2(Schema2, OwnerDomained4):
    """A20-9 on activated schema-2 ``/4``."""


# -- RR-15: no refusal code, wire construct or record declaration changes ---------------------------------------------

# -- Revision 3h (n5c): ItemLevelBuild4's NATIVE premise from a deployed-mode genesis, a source-bound stop -----------

class ItemLevelNativeStop4(DeployedItemLevel, ItemLevelBuild4):
    """Sol's narrow recheck of ``c7441ce3a``, blocker 3 (a): ``ItemLevelBuild4`` (under every ``REREVIEW``/A20 cell)
    declares ``"*"`` ``NATIVE`` ``/4`` at a genesis ``PlanLedger`` widens (``test_gate_lift_l3c`` l.77). From the
    deployed genesis, through the real owners, this cell reaches what can be reached and pins what cannot:

    - **Reached:** ``plan.work`` ``NATIVE`` ``/4`` by SD-260's mode-only plan cutover, carried by a second plan's
      ``MIGRATE`` item (``_deployed_plan.carry_plan_cutover``); then the family accepts ``plan.work`` as before.
    - **Refused (1), the reserved subjects:** ``ssds.manifest``, ``ssds.policy`` and ``ssds.unclassified`` are
      ``NATIVE`` under ``"*"``; no cutover names them (``cutover.transition_problems`` l.126-130, "REF_TARGET: a
      cutover names an effective non-reserved subject"), and being declared at genesis they cannot be newly declared
      over ``NATIVE`` bytes. (A cutover of the ``EVIDENCE_*`` subjects would also be staged: ``staged_integrations``
      l.284-292, refused at integration, ``integration_effect`` l.329-330.)
    - **Refused (2), the carrier item:** the carrier's item stays derived after its cutover is integrated, because
      superseding its ``PLAN_ACCEPTANCE`` is unbuilt (``judgment.CONDITIONAL_SUPERSESSION`` l.1315;
      ``authorize._supersession_unbuilt`` l.274-283, ``SCHEMA_UNSUPPORTED`` at l.202-204; the l3c family pins it,
      ``test_its_supersession_is_unsupported``). The family reads its item set as one item in its own setups
      (``test_gate_lift_l3c`` l.119-120, ``test_gate_lift_l8b`` l.104) and its cells read ``items.all[0]``, so its
      premise cannot be kept with ``plan.work`` cut over from a deployed genesis without editing the family.

    So the ``REREVIEW``/A20 cells keep the widened ``ItemLevelBuild4`` with the l3c family's claim limit (§7.1); the
    family's setups past ``MemoryLedger`` are not run here."""

    def setUp(self):
        from functools import partial
        from unittest import mock
        from ssds.admission.genesis import admit_genesis
        from .test_gate_lift_l3d import MemoryLedger
        with self.deployed(), mock.patch("tests.ssds.test_gate_lift_l3c.admit_genesis",
                                         partial(admit_genesis, fixture_ruleset=True)):
            MemoryLedger.setUp(self)

    def lifecycle_refusal(self, subject):
        from dataclasses import replace
        from ssds.admission.request import EntryInvalid
        from ._fixtures import sshsig
        from .test_phase_g_7a_schema import fields
        s = self.derive().s
        before = self.admission
        self.admission = replace(before, lifecycle_kinds=before.lifecycle_kinds | {"MODE_TRANSITION"})
        try:
            rec = record("MODE_TRANSITION", target=None, actor=self.human(),
                         frame={"transformation": "sha256:" + "0" * 64},
                         fields=fields(subject=subject, **{"from": dict(s.mode_spec(subject))}))
            rec = with_id({**rec, "ruleset": dict(s.h.ruleset(len(self.entries()) - 1))})
            with self.assertRaises(EntryInvalid) as refused:
                self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)),
                                               self.head())
            return str(refused.exception)
        finally:
            self.admission = before

    def test_native_premise_is_reached_for_the_plan_only(self):
        from ssds.admission import genesis
        from ssds.ledger.read import CUTOVER_RULESET
        from ._deployed_plan import DEPLOYED
        from .test_phase_g_7a_schema import NATIVE
        self.assertEqual((genesis.SHADOW_MODES, self.deployed_genesis), (DEPLOYED, True), "genesis is unpatched")
        self.assertEqual(self.native_modes["*"], {"mode": "NATIVE", "ruleset": CUTOVER_RULESET}, "the family premise")
        s = self.derive().s
        self.assertEqual(dict(s.mode_spec("plan.work")), NATIVE)
        self.assertEqual(sorted(i.plan for i in self.w().items.all), ["plan.boot", "plan.work"],
                         "the carrier's item stays")
        entries = len(self.entries())
        for subject in ("ssds.manifest", "ssds.policy", "ssds.unclassified"):
            with self.subTest(subject=subject):
                self.assertEqual(s.mode(subject), "UNGOVERNED")
                self.assertIn("REF_TARGET: a cutover names an effective non-reserved subject",
                              self.lifecycle_refusal(subject))
        self.assertEqual(len(self.entries()), entries, "nothing was admitted")
        boot = [rid for rid in s.of_kind("PLAN_ACCEPTANCE")
                if s.record(rid)["fields"]["objective"]["unit"] == "plan.boot.objective"]
        self.assertEqual(len(boot), 1)
        accepted = s.record(boot[0])
        retire = self.plan_acceptance(outcome="REJECTED", objective=accepted["fields"]["objective"],
                                      items=accepted["fields"]["items"], units=("plan.boot",), supersedes=boot)
        self.assertEqual(self.by_human(retire).refused, ((retire["id"], ("SCHEMA_UNSUPPORTED",)),))
        self.assertEqual(sorted(i.plan for i in self.w().items.all), ["plan.boot", "plan.work"])


class Cache(TestCase):
    """RR-15 (§6, §8): ``checks.REASONS`` and ``SCHEMA2_GATE_REASONS`` are byte-equal to the base's, and so is the
    record declaration map that ``SCHEMA_MIGRATION`` signs (``read_declarations``). The digests are SHA-256 of the
    sorted JSON, computed at the base ``1f5436bed`` and pinned here; the cache key moves only by
    ``DERIVATION_VERSION``."""

    BASE = {"REASONS": (75, "eb4f2706b6ff7941f7b09faef760810f6bba6d98fac87e331eb12f1dcbf173a7"),
            "SCHEMA2_GATE_REASONS": (5, "d3eaa262bf28605803055d1a5cabb7b7d24714a37fede397d8c9d2078c782e24"),
            "declarations": "c6b323943e9dbb34fb18ea1424c6d09413ed93f227867e8805c495ee15fb772b"}

    def test_rr15_refusal_sets_and_record_declarations_equal_the_base(self):
        import hashlib
        import json
        from ssds.admission.checks import REASONS, SCHEMA2_GATE_REASONS
        from ssds.derivation import DERIVATION_VERSION
        from ssds.ledger.evolution import read_declarations

        def digest(value):
            return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()
        self.assertEqual((len(REASONS), digest(sorted(REASONS))), self.BASE["REASONS"])
        self.assertEqual((len(SCHEMA2_GATE_REASONS), digest(sorted(SCHEMA2_GATE_REASONS))),
                         self.BASE["SCHEMA2_GATE_REASONS"])
        self.assertEqual(digest(read_declarations()), self.BASE["declarations"])
        self.assertEqual(DERIVATION_VERSION, "ssds-derivation/37")
