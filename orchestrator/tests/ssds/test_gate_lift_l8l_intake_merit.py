"""Signed offer-clearance waits and merit decisions at the real integration boundary.

A named offer's dependency context is fixed at the frame each judgment judged (SD-206): movement before it refuses
nothing and the brief discloses it; later movement loses the judgment on the ordinary route, and a pending challenge on
a bound waits (SD-207)."""

import json

from ssds.admission.request import request_message
from ssds.content import TreeView
from ssds.derivation.offer_basis import DEPENDENCY_CLASSES, OfferBasis, judgment_bases, subject_bases
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l8l_admission as admission_fixture
from . import test_gate_lift_l8n_human_carrier as carrier_fixture
from ._fixtures import git, record, sshsig
from ._scenario import attested, challenge, content, on_record
from ssds.derivation.frames import frame_of, transformation_of

from .test_gate_lift_l3d import REVIEWER_SLOTS, UNAVAILABLE
from .test_gate_lift_l7f import CLAIMS
from .test_gate_lift_l7f_contract import CAUSE, UNCERTAIN


class NamedOffer(admission_fixture.SignedOffer):
    def carry(self, offers, files):
        """The CONTRACT carrier's result naming ``offers``, admitted alone and still pending."""

        request, result, _, x, candidate, issued = self.principal(
            self.o, files=files, slots=UNCERTAIN, decision=None, candidates=False,
        )
        result = with_id({**result, "fields": {**result["fields"], "offers": [offer["id"] for offer in offers]}})
        request["records"] = [result]
        request["binding"] = issued.binding(request)
        self.assertIn(result["id"], self.put(request).admitted)
        return x, candidate, issued

    def absorb(self, offer):
        absorb = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                        basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(absorb["id"], self.put(self.human_request(attested(absorb))).admitted)

    def reviewed(self, x):
        reviewed, review = self.review(x, uncertainty={"obligation": self.o.id, "cause": CAUSE})
        self.assertIn(review["id"], reviewed.admitted, reviewed)
        return review

    def context(self, review):
        state = self.state()
        return judgment_bases(state, state.record(review["id"]))

    def disclosed(self, x):
        from .test_briefs import renderer

        held = self.wf()
        review, = [o for o in held.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}]
        sections = dict(renderer(held).brief(review).sections)
        self.assertIn("treated as judged by you", sections["Named-offer judgment window"])
        return {entry["offer"]: entry for entry in json.loads(
            sections["Named-offer dependency context (judged in this frame)"])}

    def moved(self, text):
        self.foreign({"uncovered.md": text})
        self.put(self.human_note(), set_ref=False)

    def certificate(self, scope, classes=DEPENDENCY_CLASSES, pinned=None):
        state = self.state()
        return record("COMPLETENESS", actor=self.human(), outcome="COMPLETE",
                      target={"scope": sorted(scope), "classes": sorted(classes),
                              "membership": state.view.membership_digest(tuple(sorted(scope)))},
                      basis=[content(unit, state.cur(unit)) for unit in sorted(pinned or scope)])

    def test_complete_scope_standing_before_the_judgment_bounds_its_context(self):
        complete = self.certificate(self.state().view.structure.units)
        self.assertIn(complete["id"], self.put(self.human_request(attested(complete))).admitted)
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        basis, = self.context(review)
        self.assertFalse(basis.whole_tree)
        self.assertEqual(basis.certificates, {complete["id"]})
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")
        self.assertGreater(self.wf().d.current(review["id"]), 0)

    def test_partial_class_completeness_is_never_a_named_offer_premise(self):
        """§4.6 bounds a reached unit only by a scope complete for every class in R. A smaller scope's judgment
        missing one class bounds nothing, so withdrawing it leaves the review current, whatever the class order
        (cross-family review of 15ec4f3c, B1)."""

        # Missing the class this process iterates last is the order that collected it before the repair.
        partial = self.certificate(["plan.work.item"], list(DEPENDENCY_CLASSES)[:-1])
        full = self.certificate(self.state().view.structure.units)
        admitted = self.put(self.human_request(attested(partial) + attested(full))).admitted
        self.assertTrue({partial["id"], full["id"]} <= set(admitted))
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        basis, = self.context(review)
        self.assertFalse(basis.whole_tree)
        self.assertEqual(basis.certificates, {full["id"]})
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")
        objection = challenge({"record": partial["id"]}, actor=self.human())
        self.assertIn(objection["id"], self.put(self.human_request([objection])).admitted)
        self.assertGreater(self.wf().d.current(review["id"]), 0)

    def test_named_wait_preserves_x_and_standing_adverse_ends_exact_x(self):
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.assertIsNotNone(self.wf().contract_pending(x))

        waiting = self.put(self.integrating(issued, candidate))
        self.assertEqual((waiting.decision, waiting.reasons), ("REJECT", ("REF_INTAKE",)))
        self.assertIsNone(self.section()["integrates"])
        self.assertIsNotNone(self.wf().contract_pending(x))

        rejection = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="REJECT", actor=self.human(),
                           basis=[on_record(offer["id"], mode="identity")])
        self.assertIn(rejection["id"], self.put(self.human_request([rejection])).admitted)
        adverse = self.put(self.integrating(issued, candidate))
        self.assertEqual((adverse.decision, adverse.reasons), ("REJECT", ("REF_INTAKE",)))
        self.assertEqual(self.section()["integrates"], x)

    def test_judged_context_stays_live_after_integration(self):
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")
        self.assertGreater(self.wf().d.current(review["id"]), 0)

        self.moved("a dependency could have been here\n")
        self.assertEqual(self.wf().d.current(review["id"]), 0)

    def test_movement_after_the_offer_base_is_judged_and_disclosed_not_refused(self):
        """SD-206 (b), (c): the context is read at the frame the reviewer judges, which shows the reviewer what moved
        since the offer's base; the carrier is never refused for that movement."""

        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        self.moved("new context outside the offer\n")
        disclosed = self.disclosed(x)[offer["id"]]
        self.assertEqual(disclosed["moved_since_offer_base"], ["uncovered.md"])
        self.assertEqual(disclosed["offered_changes_not_taken"], [])
        self.reviewed(x)
        decision = self.put(self.integrating(issued, candidate))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertIsNotNone(self.section()["integrates"])

    def test_moved_context_after_review_is_a_lost_review(self):
        """SD-207: a context that moves between the review and integration loses the review on the ordinary route,
        which for a principal's CONTRACT ends X (no REVALIDATE for a principal, §10.3); never a merit refusal."""

        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        self.assertIsNotNone(self.wf().contract_pending(x))
        self.moved("moved after the review\n")
        self.assertIsNone(self.wf().contract_pending(x))
        refused = self.put(self.integrating(issued, candidate))
        self.assertEqual(refused.decision, "REJECT", refused)
        self.assertNotIn("STALE_RETAINED", refused.reasons)
        self.assertIsNone(self.section()["integrates"])

    def test_moved_widened_unit_in_a_bounded_context_is_a_lost_review(self):
        """SD-207 for a bounded context (same-family check of the rebuild, B2): content outside the bound moving keeps
        the review current; a widened unit moving loses it, which ends the principal's X."""

        # Every unit but unclassified paths; its own basis pins only the plan, so the widened unit's own revision,
        # not the certificate, is what a move of design.md breaks.
        complete = self.certificate(self.state().s0.chain("plan.work.item")[2],
                                    pinned=self.state().s0.chain("plan.work.item")[1])
        self.assertIn(complete["id"], self.put(self.human_request(attested(complete))).admitted)
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        basis, = self.context(review)
        self.assertFalse(basis.whole_tree)
        self.assertIn("design", basis.units)
        self.moved("outside the bounded context\n")
        self.assertGreater(self.wf().d.frame_support(x).current(review["id"]), 0)
        self.assertIsNotNone(self.wf().contract_pending(x))
        self.foreign({"design.md": "a widened unit moved after the review\n"})
        self.put(self.human_note(), set_ref=False)
        self.assertIsNone(self.wf().contract_pending(x))
        refused = self.put(self.integrating(issued, candidate))
        self.assertEqual(refused.decision, "REJECT", refused)
        self.assertNotIn("STALE_RETAINED", refused.reasons)

    def test_movement_between_issue_and_admission_is_judged_and_replays_alike(self):
        """The anchor is the head just before admission, which Admission and replay both read: a review whose task
        was issued before the context moved is admitted, records the movement as judged, and stays current after
        replay (same-family check of the rebuild: the brief-to-admission window, kept explicit)."""

        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        self.assertEqual(self.disclosed(x)[offer["id"]]["moved_since_offer_base"], [])
        reviewer = self.issue_for(self.review_obligation(x))
        s = self.state()
        frame = frame_of(s, transformation_of(s, x))
        basis = [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        verdict = self.verdict(x, "PASS", uncertainty={"obligation": self.o.id, "cause": CAUSE}, basis=basis)
        self.moved("moved after the reviewer's task was issued\n")
        bound = self.bind(verdict, reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(REVIEWER_SLOTS)}), reviewer)
        late = self.put(self.signed(reviewer, [bound, own]))
        self.assertEqual((late.decision, late.refused), ("ACCEPT", ()), late)
        state = self.state()
        review = state.record([rid for rid in state.of_kind("REVIEW")][-1])
        context, = self.context(review)
        self.assertEqual(context.moved(), ["uncovered.md"])
        self.assertGreater(self.wf().d.frame_support(x).current(review["id"]), 0)
        self.assertIsNotNone(self.wf().contract_pending(x))
        decision = self.put(self.integrating(issued, candidate))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)

    def test_a_frame_judgment_after_integration_judges_the_admitted_state(self):
        """Same-family check of the rebuild, B1: a frame-X acceptance admitted after X integrated judged the admitted
        head, so movement between the integration and it refuses nothing."""

        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        self.reviewed(x)
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")
        self.moved("moved after integration, before a later frame-X judgment\n")
        s = self.state()
        owner = next(seg.owner for seg in s.view.ownership["plans/work.md"])
        subject = s.view.structure.subj(owner)
        subj, scope, rev = s.subject_triple(subject)
        acceptance = record("ACCEPTANCE", target={"subject": subj, "scope_id": scope, "rev": rev}, outcome="PASS",
                            actor=self.human(), frame={"transformation": x}, basis=[content(subject, rev)])
        got = self.put(self.human_request(attested(acceptance)))
        self.assertIn(acceptance["id"], got.admitted, got)
        self.assertTrue(self.context(acceptance))
        self.assertGreater(self.wf().d.current(acceptance["id"]), 0)

    def test_an_offer_the_carrier_takes_nothing_from_widens_nothing(self):
        """Same-family check of the rebuild, N1: an empty seed is an empty context (SD-206 (a)), never an unresolved
        one; the brief names every untaken change and the carrier integrates after review."""

        files = self.contracted()
        taken, received = self.offered(files)
        self.assertIn(taken["id"], received.admitted)
        untaken, received = self.offered({"offered-only.md": "nothing here is carried\n"})
        self.assertIn(untaken["id"], received.admitted)
        for offer in (taken, untaken):
            self.absorb(offer)
        x, candidate, issued = self.carry([taken, untaken], files)
        disclosed = self.disclosed(x)[untaken["id"]]
        self.assertEqual(disclosed["offered_changes_not_taken"], ["offered-only.md"])
        self.assertEqual(disclosed["context"], [])
        review = self.reviewed(x)
        self.assertEqual(self.context(review)[1].units, frozenset())
        decision = self.put(self.integrating(issued, candidate))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)

    def test_an_edited_take_still_widens_and_is_disclosed(self):
        """Same-family re-check of dab2246c, B-R1: a carrier that takes an offered change and edits it still builds on
        the author's change, so it widens as an exact take does; the brief names the path as edited, not untaken."""

        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        edited = {path: text + "\nThe carrier's own line.\n" for path, text in files.items()}
        x, candidate, issued = self.carry([offer], edited)
        self.absorb(offer)
        disclosed = self.disclosed(x)[offer["id"]]
        self.assertEqual(disclosed["offered_changes_not_taken"], [])
        self.assertEqual(disclosed["offered_changes_edited_by_carrier"], ["plans/work.md"])
        self.assertEqual(disclosed["context"], "whole tree (unbounded)")
        review = self.reviewed(x)
        self.assertTrue(self.context(review)[0].whole_tree)
        self.moved("moved after the review of an edited take\n")
        self.assertIsNone(self.wf().contract_pending(x))
        refused = self.put(self.integrating(issued, candidate))
        self.assertEqual(refused.decision, "REJECT", refused)

    def test_pending_challenge_on_the_bounding_certificate_waits(self):
        """Cross-family review of 15ec4f3c, B-N3, under SD-207: a pending blocking challenge on the bounding
        certificate between the review and integration is a wait; X stays pending and integrates once it ends."""

        # The plan's composite scope bounds the item, so uncovered content stays outside the widened context.
        complete = self.certificate(self.state().s0.chain("plan.work.item")[1])
        self.assertIn(complete["id"], self.put(self.human_request(attested(complete))).admitted)
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        self.assertEqual(self.context(review)[0].certificates, {complete["id"]})
        # Uncovered content outside every widened unit moves: only the bound keeps the review current.
        self.moved("outside the bounded context\n")
        self.assertGreater(self.wf().d.frame_support(x).current(review["id"]), 0)  # read in X's frame
        objection = challenge({"record": complete["id"]}, actor=self.human())
        self.assertIn(objection["id"], self.put(self.human_request([objection])).admitted)
        waiting = self.put(self.integrating(issued, candidate))
        self.assertEqual((waiting.decision, waiting.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)), waiting)
        self.assertIsNotNone(self.wf().contract_pending(x))
        withdrawal = record("WITHDRAWAL", target={"record": objection["id"]}, outcome=None, actor=self.human())
        self.assertIn(withdrawal["id"], self.put(self.human_request([withdrawal])).admitted)
        decision = self.put(self.integrating(issued, candidate))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertGreater(self.wf().d.current(review["id"]), 0)

    def test_two_named_offers_disclose_their_disagreement_and_integrate_after_review(self):
        """SD-206 (c): the later offer saw a change the earlier did not; the brief names it, and a review informed
        by it integrates. No named offer masks another's context."""

        files = self.contracted()
        earlier, received = self.offered(files)
        self.assertIn(earlier["id"], received.admitted)
        self.moved("the later offer sees this change\n")
        later, received = self.offered(files)
        self.assertIn(later["id"], received.admitted)
        for offer in (earlier, later):
            self.absorb(offer)
        x, candidate, issued = self.carry([earlier, later], files)
        waiting = self.put(self.integrating(issued, candidate))
        self.assertEqual((waiting.decision, waiting.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)), waiting)
        self.assertIsNotNone(self.wf().contract_pending(x))
        disclosed = self.disclosed(x)
        self.assertEqual(disclosed[earlier["id"]]["disagrees_with"], {later["id"]: ["uncovered.md"]})
        self.assertEqual(disclosed[later["id"]]["disagrees_with"], {earlier["id"]: ["uncovered.md"]})
        self.assertEqual(disclosed[earlier["id"]]["moved_since_offer_base"], ["uncovered.md"])
        self.assertEqual(disclosed[later["id"]]["moved_since_offer_base"], [])
        self.reviewed(x)
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")

    def test_partial_take_names_the_untaken_offered_change(self):
        """A carrier may take only part of a named offer. The brief names the untaken offered change, and a review
        of the carrier as it is integrates. (A principal carrier writes only its plan's units, so its own work beside
        the offer is not exercised here; the two-offer test covers outputs that differ between offers.)"""

        files = self.contracted()
        offer, received = self.offered({**files, "offered-extra.md": "only the offer changes this\n"})
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        disclosed = self.disclosed(x)[offer["id"]]
        self.assertEqual(disclosed["offered_changes_not_taken"], ["offered-extra.md"])
        self.assertEqual(disclosed["moved_since_offer_base"], [])
        self.reviewed(x)
        decision = self.put(self.integrating(issued, candidate))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)

    def test_a_deletion_reaches_a_subject_judgment_through_its_base_region(self):
        """Cross-family review of 15ec4f3c, B-N2, under SD-206 (e): a deletion-only output has no region in the
        judged frame, so the subject's region in the offer's base carries the context to its subject judgment."""

        base = self.state().view
        judged = TreeView(base.tree.replace({"records.md": None}), base.structure, base.manifest_path)
        self.assertFalse({span.path for span in judged.regions.get("records") or ()})
        deletion = OfferBasis("offer", base, judged.tree, judged, {"records.md": None}, (), (), frozenset(),
                              frozenset(), True)
        self.assertEqual(subject_bases((deletion,), "records"), (deletion,))
        self.assertEqual(subject_bases((deletion,), "design"), ())

    def bounded_review(self):
        complete = self.certificate(self.state().s0.chain("plan.work.item")[1])
        self.assertIn(complete["id"], self.put(self.human_request(attested(complete))).admitted)
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        self.assertEqual(self.context(review)[0].certificates, {complete["id"]})
        return complete, x, candidate, issued, review

    def test_a_pending_challenge_on_a_bound_waits_even_when_nothing_moved(self):
        """Codex review of dab2246c, B2: SD-207's wait has no unchanged-tree exception; a bounded context holds only
        through a standing bound."""

        complete, x, candidate, issued, review = self.bounded_review()
        objection = challenge({"record": complete["id"]}, actor=self.human())
        self.assertIn(objection["id"], self.put(self.human_request([objection])).admitted)
        self.assertEqual(self.state().status1(complete["id"]), "BLOCKED")
        waiting = self.put(self.integrating(issued, candidate))
        self.assertEqual((waiting.decision, waiting.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)), waiting)
        self.assertIsNotNone(self.wf().contract_pending(x))

    def test_a_provisional_bound_waits(self):
        """Codex review of dab2246c (its PROVISIONAL probe): a risk-overridden challenge leaves the bound PROVISIONAL,
        which waits as BLOCKED does."""

        complete, x, candidate, issued, review = self.bounded_review()
        self.moved("outside the bounded context\n")
        objection = challenge({"record": complete["id"]}, actor=self.human())
        self.assertIn(objection["id"], self.put(self.human_request([objection])).admitted)
        override = record("RISK_OVERRIDE", target={"record": objection["id"]}, actor=self.human(),
                          fields={"continuation": {"subjects": [], "items": [], "kinds": ["REVIEW"]}})
        self.assertIn(override["id"], self.put(self.human_request([override])).admitted)
        self.assertEqual(self.state().status1(complete["id"]), "PROVISIONAL")
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "REJECT")
        self.assertIsNotNone(self.wf().contract_pending(x))

    def test_a_record_premise_false_in_the_judged_frame_bounds_nothing(self):
        """Codex review of dab2246c, B3: completeness bounds only where it is current in the judged frame; a
        certificate resting on an acceptance of the plan revision X replaces bounds nothing there."""

        s = self.state()
        subj, scope, rev = s.subject_triple("plan.work")
        premise = record("ACCEPTANCE", target={"subject": subj, "scope_id": scope, "rev": rev},
                         outcome="PASS", actor=self.human(), basis=[content(subj, rev)])
        self.assertIn(premise["id"], self.put(self.human_request(attested(premise))).admitted)
        complete = self.certificate(self.state().s0.chain("plan.work.item")[1])
        complete = with_id({**complete, "basis": [*complete["basis"], on_record(premise["id"])]})
        self.assertIn(complete["id"], self.put(self.human_request(attested(complete))).admitted)
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        self.assertGreater(self.wf().d.current(premise["id"]), 0)
        self.assertEqual(self.wf().d.frame_support(x).current(premise["id"]), 0)
        self.assertTrue(self.context(review)[0].whole_tree)

    def test_a_blocking_challenge_on_a_bound_record_premise_loses_the_review(self):
        """SD-208 (2): only a pending challenge on the bounding completeness judgment itself waits. A blocking
        challenge on one of its record premises makes the bound non-current, so the review is lost on the ordinary
        route and the principal's X ends, even when nothing moved."""

        s = self.state()
        subj, scope, rev = s.subject_triple("design")
        premise = record("ACCEPTANCE", target={"subject": subj, "scope_id": scope, "rev": rev},
                         outcome="PASS", actor=self.human(), basis=[content(subj, rev)])
        self.assertIn(premise["id"], self.put(self.human_request(attested(premise))).admitted)
        complete = self.certificate(self.state().s0.chain("plan.work.item")[1])
        complete = with_id({**complete, "basis": [*complete["basis"], on_record(premise["id"])]})
        self.assertIn(complete["id"], self.put(self.human_request(attested(complete))).admitted)
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        review = self.reviewed(x)
        self.assertEqual(self.context(review)[0].certificates, {complete["id"]})
        self.assertIsNotNone(self.wf().contract_pending(x))
        objection = challenge({"record": premise["id"]}, actor=self.human())
        self.assertIn(objection["id"], self.put(self.human_request([objection])).admitted)
        self.assertEqual(self.state().status1(premise["id"]), "BLOCKED")
        self.assertIsNone(self.wf().contract_pending(x))
        refused = self.put(self.integrating(issued, candidate))
        self.assertEqual(refused.decision, "REJECT", refused)
        self.assertNotIn("STALE_RETAINED", refused.reasons)
        self.assertIsNone(self.section()["integrates"])

    def test_the_first_judgment_in_a_declared_rebase_frame_resolves_its_context(self):
        """Codex review of dab2246c, B1: a review declaring a rebase X' its own request introduces judges X''s frame;
        its named-offer context resolves at Admission as at replay."""

        from ssds.derivation import icommit_spec

        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)
        self.moved("moved before the rebase review\n")
        s = self.state()
        spec = icommit_spec(transformation_of(s, x), self.head(), self.trees, ".ssds/manifest.toml", "demo")
        for oid, loose in spec.objects.items():
            kind, body = loose.split(b" ", 1)[0].decode(), loose.split(b"\0", 1)[1]
            self.assertEqual(git(self.product, "hash-object", "-w", "-t", kind, "--stdin", data=body), oid)
        rebased = transformation_id(self.head(), spec.commit)
        frame = frame_of(s, transformation_of(s, x))
        verdict = record("REVIEW", target={"transformation": x}, outcome="PASS", actor=self.human(),
                         frame={"transformation": rebased, "base": self.head(), "candidate": spec.commit,
                                "adopts": [], "rebases": x},
                         basis=[content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)],
                         fields={"memory_uncertainty": {"obligation": self.o.id, "cause": CAUSE}})
        got = self.put(self.human_request(attested(verdict)))
        self.assertIn(verdict["id"], got.admitted, got)
        self.assertGreater(self.wf().d.frame_support(rebased).current(verdict["id"]), 0)

    def test_an_item_review_with_a_moved_offer_context_is_revalidated(self):
        """SD-207 for an item obligation (Codex review of dab2246c, its item probe): a moved context derives
        REVALIDATE(review), which a fresh reviewer answers, and the item integrates."""

        got, _, _, _, _ = self.first(slots=CLAIMS, candidates=True)
        self.assertEqual(got.decision, "ACCEPT", got)
        self.accept_plan()
        self.o = self.item_obligation()
        files = {"records.md": "# Records\nOffered documentation.\n"}
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        self.absorb(offer)
        issued = self.issue_for(self.o)
        candidate = self.candidate_on(self.head(), files)
        x = transformation_id(self.head(), candidate)
        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"], "base": self.head(),
                                                         "candidate": candidate, "transformation": x},
                                  outcome="COMPLETE", frame={"transformation": x},
                                  fields={"slots": dict(UNAVAILABLE), "offers": [offer["id"]]}), issued)
        self.assertIn(result["id"], self.put(self.signed(issued, [result])).admitted)
        review = self.reviewed(x)
        self.moved("context moved after the item review\n")
        w = self.wf()
        again, = [o for o in w.obligations if o.kind == "REVALIDATE" and o.target == {"record": review["id"]}]
        self.assertEqual(w.readiness(again).state, "READY")
        reviewer = self.issue_for(again)
        s = self.state()
        frame = frame_of(s, transformation_of(s, x))
        basis = [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        verdict = self.bind(self.verdict(x, "PASS", uncertainty={"obligation": self.o.id, "cause": CAUSE},
                                         basis=basis), reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(REVIEWER_SLOTS)}), reviewer)
        self.assertIn(verdict["id"], self.put(self.signed(reviewer, [verdict, own])).admitted)
        self.assertGreater(self.wf().d.frame_support(x).current(verdict["id"]), 0)
        self.assertEqual(self.put(self.integrating(issued, candidate)).decision, "ACCEPT")

    def test_named_clearance_with_original_context_allows_review_and_integration(self):
        files = self.contracted()
        offer, received = self.offered(files)
        self.assertIn(offer["id"], received.admitted)
        x, candidate, issued = self.carry([offer], files)
        self.absorb(offer)

        self.assertIn("OBLIGATION_PREDICATE_UNMET", self.put(self.integrating(issued, candidate)).reasons)
        self.reviewed(x)
        decision = self.put(self.integrating(issued, candidate))
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertEqual(self.section()["integrates"], x)


class AtomicOfferGuard(carrier_fixture.OfferBoundHumanCarrier):
    def test_copied_human_amend_cannot_clear_offer_in_its_own_request(self):
        held, _ = self.escalated()
        before = self.head()
        provisional, _, _ = self.human_carrier(held)
        offer = record("INTAKE_OFFER", target={"commit": provisional["candidates"][0], "base": before},
                       actor=self.human())
        offer = with_id({**offer, "provenance": {"locator": "fixture:exact-plan-copy"}})
        self.assertIn(offer["id"], self.human_records([offer], attest=False).admitted)

        request, result, amend = self.human_carrier(held)
        absorb = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome="ABSORB", actor=self.human(),
                        basis=[on_record(offer["id"], mode="identity")])
        request["records"].extend(attested(absorb))
        request["binding"] = {"human": {"actor": self.human(),
                                        "signature": sshsig(self.private, request_message(request))}}
        decision = self.put(request)
        self.assertEqual(decision.reasons, ("REF_REVIEW",))
        self.assert_unenacted(decision, request, result, amend, before)
        self.assertNotIn(absorb["id"], self.state().records)
