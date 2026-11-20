"""Gate-lift L9b: three defects the L9 surveys found, each probed first (plan §4.11).

C9-G6. Conformance read a part result's contract from the part as derived in the evaluating state. After a
re-partition replaced the part, it was no longer found there, and the contract widened to the whole item's: the
result's write-scope violation read clean. Manual §14.1 makes conformance "a pure function of the contract at the
task's basis", and §13.7 binds "each part's task ... to its own part obligation", restricted to its share (catalogue
§13.7). The part is now resolved at the envelope's issue position, which R41's owner reads too.

A9-G18. While an admission ``n`` is fenced and unsettled, a human decision naming a record of its integrated
enactment is refused ``NOT_SETTLED`` (R84; F41). The enactment is ``X`` with every clean rebase of it (catalogue §6.9
R12; the integration design I5, N11), but only the integrated ``X'_n`` and ``X`` were named, so a record framed in a
sibling rebase ``X'_m`` escaped. Oracles transcribe R84 and R12; no model execution.

A9-G7. A stale HAS at the integrating admission read ``CONFORMANCE_FAILED``, a merit, which ends ``X`` and takes a new
iteration, while derivation routes the same staleness to ``REVALIDATE(x)`` with ``X`` pending. A10 §7 #16: "the HAS
becomes stale at the next evaluation (rebase or integration revalidation ...)"; Manual §16.11 (f): a stale HAS makes
the result ``INCOMPLETE``; the integration design I1: conformance ``INCOMPLETE`` "because of the state, not because of
the result, leaves ``X`` pending ... a stale HAS, which takes ``REVALIDATE`` (I3)". It now reads
``CONFORMANCE_INCOMPLETE``, a non-merit refusal (F35).

R198. L8k's accepted detailing names ``ENACTMENT_FRAME``, ``ENACTMENT_RELEASE`` and ``REF_MODE`` (and ``REF_TARGET``
for a wrong ``from``/``to``) for refusals the build made with unlabelled lifecycle reasons. Each now leads its
``EntryInvalid`` reason with its token at the lifecycle gate, where the refusal happens.

SC-L9f-1's fail-closed interim (SD-225). A passing review of ``X`` records the memory uncertainty its result states
on route 1, checked when the review is admitted (template 5). The cause is read in the state the result is evaluated
in, so it can change before ``X`` integrates, and the integration then carried an uncertainty no judgment accepted,
against Manual §16.11 (g): "No permissive effect of a result that states an uncertainty therefore exists before the
uncertainty is accepted"; "an acceptance binds one uncertainty for one obligation". Such a review no longer
discharges ``REVIEW(X)`` and its revalidation is derived; the integration waits, not on its merits.
"""

from __future__ import annotations

import hashlib
import json
import unittest

from ssds.admission.checks import on_merits
from ssds.admission.engine import conformance_codes
from ssds.admission.legality import Legality
from ssds.derivation import icommit_spec
from ssds.derivation.conformance import Conformance
from ssds.derivation.context import derived_context
from ssds.derivation.workflow import Workflow
from ssds.derivation.frames import transformation_of
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import record
from ._scenario import OWNER, Scenario, admission_body, agent, fresh, judgment, on_record, submit
from .test_frames import UNITS
from . import test_gate_lift_l3d as l3d
from . import test_gate_lift_l7d as l7d
from . import test_gate_lift_l7e as l7e
from . import test_gate_lift_l7f_contract as l7f_contract
from . import test_gate_lift_l8k_unit_transition as l8k
from .test_partition import PartFlow
from .test_routes import SLOTS


class ShareAtTheTasksBasis(unittest.TestCase):
    """§13.7's example: ``P1`` splits the item into ``a`` (``o1``, ``records``) and ``b`` (``o2``, ``o3``,
    ``notes.a``, ``notes.b``); ``P2`` re-partitions ``b``. A result of ``b``'s task, issued before ``P2``, writes
    ``records.md``: inside the item, outside ``b``'s share."""

    def setUp(self) -> None:
        self.f = f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        self.b = f.item().parts[1]
        self.issued_at = f.sc.position - 1

    def envelope(self) -> str:
        data = json.dumps({"envelope": {"issued_at_position": self.issued_at}}, sort_keys=True).encode()
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        self.f.sc.objects.setdefault(self.f.sc.position, {})[digest] = data
        return digest

    def part_result(self, files: dict, task: str, envelope: bool = True) -> dict:
        f = self.f
        base, cand, x, _ = f._candidate(files)
        rec = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                     outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                     fields={"slots": SLOTS})
        rec["binding"] = dict(fresh(agent("maker"), task), obligation=self.b.obligation.id,
                              item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
        if envelope:
            rec["binding"]["envelope"] = self.envelope()
        rec = with_id(rec)
        f.sc.admit(rec)
        return rec

    def repartition(self) -> None:
        f = self.f
        f.spend(self.b.obligation, "notes/a.md")
        f.partition(f.budget_decision(f.item().parts[1]), [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])

    def conformance(self, rid: str) -> Conformance:
        return Conformance(Workflow(self.f.sc.derive()), rid)

    def assert_b_contract(self, c: Conformance) -> None:
        self.assertEqual(c.contract[0].write_scope, ("notes.a", "notes.b"))
        self.assertEqual({o.id for o in c.contract[0].obligations}, {"o2", "o3"})
        self.assertIn(("BOUNDARY.write_scope", "VIOLATION"), {(h.template, h.cls) for h in c.hits})

    def test_the_control_before_the_re_partition(self) -> None:
        self.assert_b_contract(self.conformance(self.part_result({"records.md": "# by b\n"}, "b-1")["id"]))

    def test_a_part_results_contract_survives_a_re_partition_of_its_part(self) -> None:
        r = self.part_result({"records.md": "# by b\n"}, "b-1")
        self.repartition()
        c = self.conformance(r["id"])
        self.assert_b_contract(c)
        self.assertEqual(c.contract[0].write_scope, derived_context(c.s, r)[0], "one reading of the share: R41's")

    def test_admitted_after_the_re_partition_it_still_reads_its_share(self) -> None:
        self.repartition()
        self.assert_b_contract(self.conformance(self.part_result({"records.md": "# by b, later\n"}, "b-2")["id"]))

    def test_an_item_revision_after_issue_keeps_the_share(self) -> None:
        """The task's basis is its issue position: amending the item's prose afterwards, and accepting the plan
        again, makes another item revision current; the result's contract is still ``b``'s share at issue (L9b's
        check N3, M1)."""

        from .test_partition import plan

        r = self.part_result({"records.md": "# by b\n"}, "b-1")
        rev = self.f.sc.rev("plan.work.item")
        self.f.sc.absorb({"plans/work.md": plan().replace("Document the solver in three places.",
                                                          "Document the solver in three careful places.")})
        self.f.accept_plan()
        self.assertNotEqual(self.f.sc.rev("plan.work.item"), rev, "the premise: another item revision")
        self.assert_b_contract(self.conformance(r["id"]))

    def test_with_no_stored_envelope_the_replaced_part_still_restricts(self) -> None:
        r = self.part_result({"records.md": "# by b\n"}, "b-1", envelope=False)
        self.repartition()
        self.assert_b_contract(self.conformance(r["id"]))


class SiblingRebaseFrames(unittest.TestCase):
    """``X`` is submitted; at head ``H1`` a review is framed in ``X'_m = icommit(X, H1)``; at ``H2`` another in
    ``X'_n``, which ``n`` integrates; ``n`` is then fenced and unsettled. ``X'_m`` never integrates."""

    def setUp(self) -> None:
        self.sc = sc = Scenario(UNITS, {"u.md": "1\n", "w.md": "5\n", "v.md": "7\n"})
        self.x, _, self.result = submit(sc, {"u.md": "2\n"}, agent("maker"), "task-1")
        sc.absorb({"w.md": "6\n"})
        self.fm = self.rebase_frame()
        self.review_m = self.review(self.fm, "reviewer")
        sc.absorb({"v.md": "8\n"})
        self.fn = self.rebase_frame()
        self.review_n = self.review(self.fn, "reviewer2")
        self.n = sc.position
        sc.entries.append(admission_body(self.n, sc.head, self.fn["candidate"], integrates=self.fn["transformation"]))
        sc.head = self.fn["candidate"]
        sc.fence(self.n)
        self.legality = Legality(sc.derive())

    def rebase_frame(self) -> dict:
        sc = self.sc
        spec = icommit_spec(transformation_of(sc.derive().s, self.x), sc.head, sc.trees.__getitem__,
                            ".ssds/manifest.toml", "demo")
        self.assertEqual(spec.branch, "merge", "the premise: a clean rebase")
        sc.trees[spec.commit] = spec.tree
        return {"transformation": transformation_id(sc.head, spec.commit), "base": sc.head,
                "candidate": spec.commit, "adopts": [], "rebases": self.x}

    def review(self, frame: dict, who: str) -> dict:
        rec = with_id(judgment("REVIEW", {"transformation": self.x}, "PASS", actor=agent(who), actor_class="AGENT",
                               frame=frame))
        self.sc.admit(rec)
        return rec

    def codes(self, rec: dict) -> set:
        return set(self.legality.codes(with_id(rec)))

    def test_the_premise(self) -> None:
        s = self.legality.w.s
        self.assertFalse(s.settled(self.n))
        self.assertEqual(s.enactment(self.fm["transformation"]), s.enactment(self.fn["transformation"]))

    def test_every_rebase_and_its_records_are_named(self) -> None:
        names = self.legality.w.unsettled_fences()[self.n]
        for named in (self.x, self.fn["transformation"], self.fm["transformation"], self.result["id"],
                      self.review_n["id"], self.review_m["id"]):
            self.assertIn(named, names)

    def test_a_decision_naming_a_sibling_frame_record_is_not_settled(self) -> None:
        for rid in (self.review_n["id"], self.review_m["id"]):
            self.assertEqual(self.codes(judgment("ACCEPTANCE", {"record": rid}, "PASS", actor=OWNER)),
                             {"NOT_SETTLED"}, rid)
            self.assertEqual(self.codes(judgment("ACCEPTANCE", {"subject": "u"}, "PASS", actor=OWNER,
                                                 basis=[on_record(rid)])), {"NOT_SETTLED"}, rid)

    def test_a_decision_targeting_a_sibling_rebase_is_not_settled(self) -> None:
        for t in (self.fn["transformation"], self.fm["transformation"]):
            self.assertIn("NOT_SETTLED", self.codes(judgment("HUMAN_DECISION", {"obligation": t}, "ACCEPT")), t)


class StaleMemoryAtIntegration(unittest.TestCase):
    """L3b's memory-bearing item (``SD152``), through l4e's ``Memory`` flow: an accepted publication then changes a
    dispositioned entry's guidance (A10 §7 #16's case)."""

    def setUp(self) -> None:
        from .test_gate_lift_l4e import Memory

        self.flow = Memory("test_a_stale_has_routes_to_revalidate")
        self.addCleanup(self.flow.doCleanups)
        _, self.f, self.r, _ = self.flow.flow()

    def stale(self) -> None:
        from .test_gate_lift_l2a import family
        from .test_gate_lift_l2e import blocks

        self.f.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"))

    def test_a_fresh_has_integrates_clean(self) -> None:
        self.assertEqual(conformance_codes(self.f.w().conformance(self.r["id"])), set())

    def test_an_unreadable_reader_is_not_the_restorable_wait(self) -> None:
        """§16.11 (g): an unreadable reader is the memory wait's, never this route's (``has_restorable``): a
        re-attestation's fresh HAS cannot restore it (L9b's check N3, M7)."""

        from ssds.admission.engine import _stale_memory

        from .test_gate_lift_l2a import ROOT_PATH

        self.f.sc.absorb({ROOT_PATH: "not a memory\n"})
        c = self.f.w().conformance(self.r["id"])
        fresh = [h for h in c.hits if h.template == "OBLIGATION.has_fresh" and h.cls == "INCOMPLETE"]
        self.assertTrue(fresh, "the premise: freshness cannot be established")
        self.assertFalse(c.has_restorable)
        self.assertFalse(any(_stale_memory(h, c) for h in fresh))

    def test_a_stale_has_refuses_the_integration_without_ending_x(self) -> None:
        self.stale()
        w = self.f.w()
        c = w.conformance(self.r["id"])
        self.assertTrue(c.has_restorable, "the premise: a stale HAS a re-attestation restores")
        codes = conformance_codes(c)
        self.assertEqual(codes, {"CONFORMANCE_INCOMPLETE"})
        self.assertFalse(on_merits(codes), "X stays pending (F35)")
        self.assertTrue(any(o.kind == "REVALIDATE" and o.target.get("record") == self.r["id"] for o in w.obligations),
                        "the route that restores it, as derivation reads it")


class L8kTokens(l8k.SignedUnitMove):
    """R198: L8k's detailing (its line 17) maps a wrong frame, a missing or stale release and a forbidden mode to
    ``ENACTMENT_FRAME``, ``ENACTMENT_RELEASE`` and ``REF_MODE``, and a wrong ``from``/``to`` on a legal crossing to
    ``REF_TARGET`` before appending (A11 §4.11; R160; SD-187 confirmed the tokens). Each refusal is at the lifecycle
    gate and leads its ``EntryInvalid`` reason with its token; nothing is appended."""

    test_composite_waits_for_release_and_transition_then_integrates_the_same_carrier = None

    def raw(self, uid, basis, frame, modes=None):
        from ssds.ledger.read import with_id

        from ._fixtures import record, sshsig
        from .test_gate_lift_l8i_integration import LEGACY
        from .test_gate_lift_l8k_unit_transition import DESTINATION_MODE

        modes = modes or (LEGACY, DESTINATION_MODE)
        approval = record("MODE_TRANSITION", target=None, actor=self.human(), basis=basis, frame=frame,
                          fields={"unit": uid, "from": modes[0], "to": modes[1]})
        approval = with_id({**approval, "recorded_at": f"2026-01-01T00:00:{self.last().position:02d}Z"})
        signature = sshsig(self.private, self.admission.lifecycle_message(approval))
        return self.admission.admit_lifecycle(approval, signature, self.head())

    def refused(self, token: str, fn) -> None:
        from ssds.admission.request import EntryInvalid

        before = len(self.entries())
        with self.assertRaises(EntryInvalid) as caught:
            fn()
        self.assertRegex(str(caught.exception), r"\[['\"]" + token + ":", "the token leads a listed reason")
        self.assertEqual(len(self.entries()), before, "nothing appended")

    def carrier(self):
        from .test_gate_lift_l8k_unit_transition import INITIAL, MOVED

        self.prepare_change("item", INITIAL, MOVED)
        self.review()

    def test_a_wrong_frame_is_enactment_frame(self) -> None:
        self.carrier()
        basis = [on_record(self.release("p"), mode="identity")]
        self.refused("ENACTMENT_FRAME", lambda: self.raw("p", basis, "ADMITTED"))
        self.refused("ENACTMENT_FRAME", lambda: self.raw("p", basis, {"transformation": "sha256:" + "7" * 64}))

    def test_a_missing_or_inapplicable_release_is_enactment_release(self) -> None:
        self.carrier()
        self.refused("ENACTMENT_RELEASE", lambda: self.raw("p", [], {"transformation": self.x}))
        wrong = self.release("u")
        self.refused("ENACTMENT_RELEASE",
                     lambda: self.raw("p", [on_record(wrong, mode="identity")], {"transformation": self.x}))

    def test_signed_modes_off_the_legal_crossing_are_ref_target(self) -> None:
        """A signed ``UNCLASSIFIED`` endpoint on a legal crossing names other modes than the carrier's: ``REF_TARGET``,
        as the A11 model reads it (``record_must_name_the_two_modes``). ``REF_MODE`` is a carrier really crossing
        ``UNCLASSIFIED``, which no production genesis can hold (L9b's check N1)."""

        from .test_gate_lift_l8i_integration import LEGACY
        from .test_gate_lift_l8k_unit_transition import DESTINATION_MODE

        self.carrier()
        basis = [on_record(self.release("p"), mode="identity")]
        frame = {"transformation": self.x}
        self.refused("REF_TARGET", lambda: self.raw("p", basis, frame, modes=(LEGACY, {"mode": "UNCLASSIFIED"})))
        self.refused("REF_TARGET",
                     lambda: self.raw("p", basis, frame, modes=({"mode": "UNCLASSIFIED"}, DESTINATION_MODE)))
        self.refused("REF_TARGET", lambda: self.raw("p", basis, frame, modes=(DESTINATION_MODE, LEGACY)))

    def test_an_ended_carrier_is_enactment_frame(self) -> None:
        """L8k's ``EndedCarrier``: a carrier whose enactment ended names no pending original carrier (L9b's check
        B1)."""

        from ._fixtures import record
        from ._scenario import content

        from .test_gate_lift_l8k_unit_transition import INITIAL, MOVED, attested

        frame, _ = self.prepare_change("item", INITIAL, MOVED)
        basis = [content(self.item, self.state().view.rev(self.item))]
        basis.extend(content(unit, frame.candidate_rev(unit)) for unit in sorted(frame.changed))
        verdict = record("REVIEW", target={"transformation": self.x}, outcome="NO_PASS", actor=self.human(),
                         frame={"transformation": self.x}, basis=basis)
        self.assertIn(verdict["id"], self.by_human(*attested(verdict)).admitted)
        released = self.release("p")
        self.refused("ENACTMENT_FRAME", lambda: self.transition("p", released))

    def test_at_integration_a_missing_approval_stays_enactment_missing(self) -> None:
        self.carrier()
        refused = self.composed().admit(self.integrating_request())
        self.assertEqual((refused.decision, "ENACTMENT_MISSING" in refused.reasons), ("REJECT", True), refused)



class UncertaintyDrift(l7e.Seventeen):
    """l7e's route-one flow (R114): the PEM file is unparseable and unpublished, so a result states
    ``(o, NO_ACCEPTED_PUBLICATION)``, and a passing ``REVIEW(X)`` records it. The human then publishes the PEM subject:
    the reader stays ``UNREADABLE``, now ``UNPARSEABLE``."""

    test_route_one = None

    def corrupt(self) -> None:
        from ._fixtures import commit
        from .test_gate_lift_l2a import ROOT_PATH

        (self.product / ROOT_PATH).write_text("not a memory\n")
        self.admission.absorb(self.entries(), commit(self.product, "the memory becomes unparseable"))

    def admission_with_publisher(self):
        from ssds.admission.engine import Admission
        from ssds.admission.publish import Publisher
        from ssds.content import ancestry as graph_of
        from ssds.content.git import commit_parents

        from ._fixtures import git

        governed = l7d.init_repo(self.root / "governed")
        git(self.product, "update-ref", l7d.INTEGRATION_REF, self.head())
        return Admission(self.home, "demo", self.trees, ancestry=graph_of(self.home.ledger_repository("demo")),
                         parents=commit_parents(self.product),
                         publisher=Publisher(self.product, l7d.INTEGRATION_REF, governed_product=governed,
                                             clock=lambda: 0.0))

    def integrate(self, admission, issued, result):
        from ssds.dispatcher.requests import integration_request

        cand = result["target"]["candidate"]
        return admission.admit(integration_request(issued, cand, len(self.entries()) - 1, self.head()))

    def test_a_drifted_cause_waits_for_a_review_that_records_it(self) -> None:
        self.corrupt()
        result, x = self.submitted()
        c = self.w().conformance(result["id"])
        self.assertEqual((c.route, c.uncertainty), (1, (self.item.id, "NO_ACCEPTED_PUBLICATION")), "the premise")
        issued = next(i for i in self.issued if i.envelope["task_id"] == result["binding"]["task"])
        before = {"obligation": self.item.id, "cause": "NO_ACCEPTED_PUBLICATION"}
        req, bound, _ = self.reviewer_request(x, self.verdict(x, uncertainty=before, basis=self.judged(x)))
        self.assertIn(bound["id"], self.admission.admit(req, self.head()).admitted)
        self.publish()
        w = self.w()
        self.assertEqual(w.conformance(result["id"]).uncertainty, (self.item.id, "UNPARSEABLE"), "the cause drifted")
        self.assertFalse(w.review_records_uncertainty(bound["id"], x))
        self.assertNotIn(w.discharge(self.review_obligation(x)), ("DISCHARGED", "DISCHARGED_PROVISIONAL"))
        (revalidate,) = [o for o in w.obligations if o.kind == "REVALIDATE" and o.target == {"record": bound["id"]}]
        now = {"obligation": self.item.id, "cause": "UNPARSEABLE"}
        self.assertEqual(w.briefing.memory_uncertainties(revalidate), [now],
                         "the re-review's brief carries the current cause as a required review item (Codex B3)")

        admission = self.admission_with_publisher()
        refused = self.integrate(admission, issued, result)
        self.assertEqual(refused.decision, "REJECT", refused)
        self.assertIn("OBLIGATION_PREDICATE_UNMET", refused.reasons)
        self.assertFalse(on_merits(refused.reasons), "X stays pending")
        self.assertEqual(Workflow(self.derive()).s.integrated, {}, "X does not integrate")

        rereviewer = self.issue_for(revalidate)
        verdict = self.bind(self.verdict(x, uncertainty=now, basis=self.judged(x)), rereviewer)
        own = self.bind(record("TASK_RESULT", target={"task": rereviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(l3d.REVIEWER_SLOTS)}), rereviewer)
        decision = self.admission.admit(self.signed(rereviewer, [verdict, own]), self.head())
        self.assertIn(verdict["id"], decision.admitted, decision)
        accepted = self.integrate(admission, issued, result)
        self.assertEqual(accepted.decision, "ACCEPT", accepted)



class ContractUncertaintyDrift(l7f_contract.Ends):
    """The same drift on a principal's ``CONTRACT`` candidate (l7f's ``Ends`` flow, route 1): a principal has no
    ``REVALIDATE(review)`` (§10.3), so a review that no longer records the current cause is lost and ``X`` ends ("4
    review lost"), and ``CONTRACT`` is ready again: nothing strands (Manual §10.3; L9b's recheck B1)."""

    def test_a_drifted_cause_ends_the_principals_candidate(self) -> None:
        from .test_gate_lift_l2a import ROOT_PATH

        self.foreign({ROOT_PATH: "not a memory\n"})
        self.put(self.human_note(), set_ref=False)
        result, x, cand, issued = self.reviewed()
        review = self.last_review[1]["id"]
        self.assertEqual(self.wf().conformance(result["id"]).uncertainty[1], "NO_ACCEPTED_PUBLICATION", "the premise")
        self.publish()
        w = self.wf()
        self.assertEqual(w.conformance(w.current_result(x)).uncertainty[1], "UNPARSEABLE", "the cause drifted")
        self.assertFalse(w.review_records_uncertainty(review, x))
        reading = self.candidate_reading()
        self.assertIsNone(reading.pending, "X is no longer pending")
        self.assertTrue(reading.candidate_end[0].startswith("4 review lost"), reading.candidate_end)
        self.assertEqual(w.readiness(self.o).state, "READY", w.readiness(self.o).waiting_on)


for _name in [n for n in dir(l7f_contract.Ends) if n.startswith("test_")]:
    setattr(ContractUncertaintyDrift, _name, None)  # the inherited tests run in their own module


if __name__ == "__main__":
    unittest.main()
