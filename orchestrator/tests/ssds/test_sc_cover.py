"""Signed Admission and support discriminators for SC-COVER-1 (SD-329, SD-330)."""

from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from ssds.content.manifest import Term
from ssds.content.resolve import resolve
from ssds.content.tree import Entry, Tree
from ssds.derivation import F, T, State, Support, Workflow
from ssds.derivation.frames import Transformation, frame_at, frame_of, transformation_of
from ssds.derivation.offers import offer_review_accepts
from ssds.derivation.queries import lineage_edges
from ssds.dispatcher.requests import integration_due, integration_request
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l3c as l3c
from ._fixtures import record
from ._scenario import attested, content, on_record
from .test_rereview_build import SCOPE_TEXT, SCOPE_UNITS, ItemLevelBuild4, Schema2, ScopePlanWork, Tools, partition_spent


class EarlySchema2(Schema2):
    """Activate on the signed prefix before the partition and part work."""

    def setUp(self):
        super(Schema2, self).setUp()

    def parts_integrated(self):
        self.activate_schema_two()
        return super().parts_integrated()


class CoverageHistory(Tools, ItemLevelBuild4):
    def setUp(self):
        original = 'id = "records"\n    kind = "EVIDENCE_RECORD"\n    scope = [{ path = "records.md" }]'
        replacement = 'id = "records"\n    kind = "EVIDENCE_RECORD"\n    role = "composite"\n    scope = ' + self.cover
        self.assertIn(original, l3c.MANIFEST)
        self.EXTRA_FILES = {**type(self).EXTRA_FILES, "records.md": self.initial}
        self.EXTRA_UNITS = type(self).EXTRA_UNITS + self.members
        with patch.object(l3c, "MANIFEST", l3c.MANIFEST.replace(original, replacement, 1)):
            super().setUp()

    def absorb(self, text):
        self.foreign({"records.md": text})
        self.admitted(self.put(self.human_request_at_head(), set_ref=False))

    def parts_integrated(self):
        partition = partition_spent(self)
        if self.ambiguous is not None:
            self.absorb(self.ambiguous)
        self.a22_work_new_part(partition["id"], 0, {"records.md": self.worked})
        self.a22_work_new_part(partition["id"], 1, {})
        return self.w().items.all[0].item_level_target

    def item_pass(self, basis):
        review = self.item_verdict(self.target, actor=self.human(), basis=basis)
        return review, self.by_human(*attested(review))

    def part_verdict(self, transformation):
        w = self.w()
        frame = frame_of(w.s, transformation_of(w.s, transformation))
        original = super().part_verdict(transformation)
        basis = [e for e in original["basis"] if e["target"]["unit"] not in
                 ("records", "records.branch", "records.body", "ssds.unclassified")]
        if "records.body" not in frame.changed:
            return with_id({**original, "basis": basis})
        if self.ambiguous is None:
            return with_id({**original, "basis": [*basis, content("records", frame.view.rev("records"))]})

        weak = with_id({**original, "actor": self.human(), "actor_class": "HUMAN",
                        "basis": [*basis, content("records", frame.view.rev("records"))]})
        refusal = self.by_human(*attested(weak))
        self.assertEqual(dict(refusal.refused).get(weak["id"]), ("REVIEW_BASIS_MINIMUM",), refusal)
        exact = [content(u, frame.view.rev(u)) for u in sorted(frame.changed) if u != "ssds.unclassified"]
        return with_id({**original, "basis": [*basis, *exact]})


class MarkerRestoration(CoverageHistory):
    cover = '[{ path = "records.md" }]'
    members = """
[[unit]]
id = "records.body"
part_of = "records"
subject = false
scope = [{ file = "records.md", anchor = "retained" }]
"""
    ambiguous = None
    initial = "# Records\n<!-- ssds:begin retained -->\nEntry text.\n<!-- ssds:end retained -->\n"
    worked = "# Records\nEntry text kept by the writing part.\n"
    restored = "# Records\n<!-- ssds:begin retained -->\nEntry text kept by the writing part.\n<!-- ssds:end retained -->\n"

    def test_marker_only_restoration_cuts_current_support(self):
        w = self.w()
        rev = w.s.cur("records")
        review, receipt = self.item_pass([content("records", rev)])
        self.assertIn(review["id"], receipt.admitted, receipt)
        plan = self.plan_acceptance()
        plan = with_id({**plan, "basis": [*plan["basis"], on_record(review["id"])]})
        receipt = self.by_human(plan)
        self.assertIn(plan["id"], receipt.admitted, receipt)
        before = self.w()
        self.assertEqual(before.items.all[0].discharge(), "DISCHARGED")
        self.assertEqual(before.d.current(plan["id"]), T)

        self.absorb(self.restored)
        after = self.w()
        item = after.items.all[0]
        self.assertEqual(after.s.cur("records"), rev)
        self.assertEqual(item.item_level_target, self.target)
        self.assertTrue(after.s.view.regions["records.body"])
        self.assertEqual(after.d.current(review["id"]), F)
        self.assertEqual(after.d.base(review["id"]), T)
        self.assertEqual(after.d.current(plan["id"]), F)
        self.assertEqual(after.d.stale_entries(plan), [len(plan["basis"]) - 1])
        part = item.parts[0]
        self.assertEqual(part.discharge(), "OPEN")
        self.assertTrue(part.budget_spent)
        self.assertIsNone(part.pending)
        self.assertEqual(part.route.route, "COORDINATE:budget-spent")
        (decision,) = part.route.decisions
        self.assertEqual(after.readiness(decision).state, "READY")
        self.assertEqual(item.discharge(), "OPEN")
        self.assertEqual(after.answer(self.o), review["id"])

        late = with_id({**plan, "provenance": {"attempt": 2}})
        refused = self.by_human(late)
        self.assertIn("STALE_BASIS", dict(refused.refused).get(late["id"], ()), refused)
        for mode in ("standing", "identity"):
            kept = with_id({**plan, "basis": [*plan["basis"][:-1], on_record(review["id"], mode)]})
            admitted = self.by_human(kept)
            self.assertIn(kept["id"], admitted.admitted, admitted)


class MarkerRestorationSchema2(EarlySchema2, MarkerRestoration):
    pass


class DuplicateHeading(CoverageHistory):
    cover = '[{ file = "records.md", heading = ["Records"] }]'
    members = """
[[unit]]
id = "records.body"
part_of = "records"
subject = false
scope = [{ file = "records.md", heading = ["Records", "Member"] }]
"""
    initial = "# Records\n\n## Member\n\nInitial.\n"
    ambiguous = initial + "\n# Records\n\nAnother section.\n"
    worked = ambiguous.replace("Initial.", "Part work.")

    def test_admission_requires_a_measured_output(self):
        review, refused = self.item_pass([content("records", self.w().s.cur("records"))])
        self.assertEqual(dict(refused.refused).get(review["id"]), ("REVIEW_BASIS_MINIMUM",), refused)
        review, admitted = self.item_pass([content("records.body", self.w().s.cur("records.body"))])
        self.assertIn(review["id"], admitted.admitted, admitted)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")


class DuplicateHeadingSchema2(EarlySchema2, DuplicateHeading):
    pass


class PartialComposite(DuplicateHeading):
    cover = '[{ file = "records.md", heading = ["A"] }, { file = "records.md", heading = ["B"] }]'
    members = """
[[unit]]
id = "records.branch"
role = "composite"
part_of = "records"
subject = false
scope = [{ file = "records.md", heading = ["B"] }]

[[unit]]
id = "records.body"
part_of = "records.branch"
subject = false
scope = [{ file = "records.md", heading = ["B", "Member"] }]
"""
    initial = "# A\n\nStable.\n\n# B\n\n## Member\n\nInitial.\n"
    ambiguous = initial + "\n# B\n\nAnother section.\n"
    worked = ambiguous.replace("## Member\n\nInitial.\n\n", "")


class PartialCompositeSchema2(EarlySchema2, PartialComposite):
    pass


class MoveBetweenEqualSpans(CoverageHistory):
    """The member's exact review stays current while the item's indirect witness moves."""

    cover = MarkerRestoration.cover
    members = MarkerRestoration.members
    ambiguous = None
    original_span = "<!-- ssds:begin retained -->\nSame work.\n<!-- ssds:end retained -->\n"
    initial = "# Records\n<!-- ssds:begin retained -->\nFirst draft.\n<!-- ssds:end retained -->\nSame work.\n"
    worked = "# Records\n" + original_span + "Same work.\n"
    moved = "# Records\nSame work.\n" + original_span

    def part_verdict(self, transformation):
        original = super(CoverageHistory, self).part_verdict(transformation)
        basis = [e for e in original["basis"] if e["target"]["unit"] != "ssds.unclassified"]
        return with_id({**original, "basis": basis})

    def test_open_item_revalidates_with_a_direct_basis(self):
        before = self.w()
        cover_rev = before.s.cur("records")
        member_rev = before.s.cur("records.body")
        review, admitted = self.item_pass([content("records", cover_rev)])
        self.assertIn(review["id"], admitted.admitted, admitted)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")

        self.absorb(self.moved)
        after = self.w()
        item = after.items.all[0]
        self.assertEqual((after.s.cur("records"), after.s.cur("records.body")), (cover_rev, member_rev))
        self.assertEqual([part.discharge() for part in item.parts], ["DISCHARGED", "DISCHARGED"])
        self.assertEqual(after.d.current(review["id"]), F)
        self.assertEqual(item.item_level_target, self.target)
        (revalidation,) = [o for o in after.obligations if o.kind == "REVALIDATE"
                           and o.params.get("for") == self.o.id]
        self.assertEqual(revalidation.target, {"record": review["id"]})
        self.assertEqual(after.readiness(revalidation).state, "READY")
        repaired, admitted = self.item_pass([content("records", cover_rev), content("records.body", member_rev)])
        self.assertIn(repaired["id"], admitted.admitted, admitted)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")


class MoveBetweenEqualSpansSchema2(EarlySchema2, MoveBetweenEqualSpans):
    pass


class InterruptedDeletion(ScopePlanWork, MarkerRestoration):
    """A separate scope integration and absorption interrupt another item's absence."""

    EXTRA_FILES = {**MarkerRestoration.EXTRA_FILES, "plans/scope.md": SCOPE_TEXT}
    EXTRA_UNITS = MarkerRestoration.EXTRA_UNITS + SCOPE_UNITS
    successor = """
[[unit]]
id = "records.successor"
part_of = "records"
subject = false
renamed_from = ["records.body"]
scope = [{ file = "records.md", heading = ["Returned"] }]
"""

    def parts_integrated(self):
        partition = partition_spent(self)
        task = self.issue_scope_task()
        self.a22_work_new_part(partition["id"], 0, {"records.md": self.worked})
        manifest = self.text(".ssds/manifest.toml")
        self.work_scope_plan({
            ".ssds/manifest.toml": manifest + "\n" + self.successor,
            "records.md": self.worked + "\n## Returned\nEntry returned under a new selector.\n",
        }, task=task)
        returned = self.w().s.view
        self.assertIsNone(returned.regions["records.body"])
        self.assertTrue(returned.regions["records.successor"])
        self.absorb(self.worked)
        absent = self.w().s.view
        self.assertIsNone(absent.regions["records.body"])
        self.assertIsNone(absent.regions["records.successor"])
        self.a22_work_new_part(partition["id"], 1, {})
        return next(i for i in self.w().items.all if i.unit == "plan.work.item").item_level_target

    def test_marker_only_restoration_cuts_current_support(self):
        """The original deletion no longer witnesses the fixed item target."""

        w = self.w()
        cover = content("records", w.s.cur("records"))
        review, refused = self.item_pass([cover])
        self.assertEqual(dict(refused.refused).get(review["id"]), ("REVIEW_BASIS_MINIMUM",), refused)
        direct = content("records.body", w.s.cur("records.body"))
        review, admitted = self.item_pass([cover, direct])
        self.assertIn(review["id"], admitted.admitted, admitted)
        self.assertEqual(next(i for i in self.w().items.all if i.unit == "plan.work.item").discharge(), "DISCHARGED")


class InterruptedDeletionSchema2(EarlySchema2, InterruptedDeletion):
    pass


class RestorationAtAdmission(MarkerRestoration):
    """A later valid state cannot repair a witness missing at admission."""

    def test_marker_only_restoration_cuts_current_support(self):
        cover = content("records", self.w().s.cur("records"))
        self.absorb(self.restored)
        review, refused = self.item_pass([cover])
        self.assertEqual(dict(refused.refused).get(review["id"]), ("REVIEW_BASIS_MINIMUM",), refused)
        self.absorb(self.worked)
        # The earlier request was refused. A new judgment uses the witness in
        # its own valid state and gets a distinct identity.
        review = self.item_verdict(self.target, actor=self.human(), basis=[cover])
        review = with_id({**review, "provenance": {"attempt": 2}})
        admitted = self.by_human(*attested(review))
        self.assertIn(review["id"], admitted.admitted, admitted)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")


class RestorationAtAdmissionSchema2(EarlySchema2, RestorationAtAdmission):
    pass


class AdmissionFrameIsolation(MarkerRestoration):
    EXTRA_FILES = {**MarkerRestoration.EXTRA_FILES, "replacement.md": "# Replacement\nReplacement text.\n"}
    EXTRA_UNITS = MarkerRestoration.EXTRA_UNITS + """
[[unit]]
id = "replacement"
kind = "EVIDENCE_RECORD"
scope = [{ file = "replacement.md", heading = ["Replacement"] }]
"""

    def reviewed_item(self):
        review, admitted = self.item_pass([content("records", self.w().s.cur("records"))])
        rid = review["id"]
        self.assertIn(rid, admitted.admitted, admitted)
        w = self.w()
        self.assertEqual(w.s.position_of(rid), w.s.n)
        self.assertEqual(w.d.current(rid), T)
        self.assertTrue(w.s.view.regions["replacement"])
        self.assertNotIn("replacement", lineage_edges(w.s))
        return w, rid

    def projected_successor(self, w, *, live):
        head = self.head()
        scope = 'scope = [{ file = "replacement.md", heading = ["Replacement"] }]'
        manifest = self.text(".ssds/manifest.toml")
        self.assertIn(scope, manifest)
        manifest = manifest.replace(scope, scope + '\n[unit.semantic]\n'
                                    'relations = [{ type = "REPLACES", object = "records.body" }]')
        files = {".ssds/manifest.toml": manifest}
        if not live:
            files["replacement.md"] = "# Elsewhere\n"
        candidate = self.candidate_on(head, files)
        pending = Transformation(transformation_id(head, candidate), head, candidate)
        frame = frame_at(w.s.h, w.s.n, pending, None)
        self.assertTrue(frame.exists, frame.no_frame)
        framed = State(w.s.h, w.s.n, frame)
        self.assertEqual(lineage_edges(framed)["replacement"], {"records.body"})
        return framed

    def test_pending_relationship_cannot_change_a_fixed_admission(self):
        w, rid = self.reviewed_item()
        framed = self.projected_successor(w, live=False)
        self.assertIsNone(framed.view.regions["replacement"])
        self.assertEqual(Support(framed).review_coverage.missing(rid), frozenset())

    def test_live_frame_successor_invalidates_the_current_witness(self):
        w, rid = self.reviewed_item()
        framed = self.projected_successor(w, live=True)
        self.assertTrue(framed.view.regions["replacement"])
        coverage = Support(framed).review_coverage
        self.assertEqual({unit for unit, _ in coverage.missing(rid)}, {"records.body"})
        self.assertEqual(coverage.missing(rid, w.s.view), frozenset())

    def test_frame_relation_removal_uses_the_evaluated_tree(self):
        w, rid = self.reviewed_item()
        old_manifest = self.text(".ssds/manifest.toml")
        proposed = self.projected_successor(w, live=True).frame.x.candidate
        self.foreign({".ssds/manifest.toml": self.text(".ssds/manifest.toml", at=proposed)})
        self.admitted(self.put(self.human_request_at_head(), set_ref=False))
        admitted = self.w()
        self.assertEqual(lineage_edges(admitted.s)["replacement"], {"records.body"})
        self.assertEqual(admitted.d.current(rid), F)

        head = self.head()
        candidate = self.candidate_on(head, {".ssds/manifest.toml": old_manifest})
        pending = Transformation(transformation_id(head, candidate), head, candidate)
        frame = frame_at(admitted.s.h, admitted.s.n, pending, None)
        self.assertTrue(frame.exists, frame.no_frame)
        framed = State(admitted.s.h, admitted.s.n, frame)
        self.assertNotIn("replacement", lineage_edges(framed))
        self.assertEqual(Support(framed).review_coverage.missing(rid), frozenset())


class AdmissionFrameIsolationSchema2(EarlySchema2, AdmissionFrameIsolation):
    pass


class AuthoredSuccessor(CoverageHistory):
    cover = MarkerRestoration.cover
    members = MarkerRestoration.members + """
[[unit]]
id = "records.successor"
part_of = "records"
subject = false
scope = [{ file = "records.md", heading = ["Records", "Successor"] }]
"""
    ambiguous = None
    successor = "\n## Successor\nReplacement text.\n"
    initial = MarkerRestoration.initial + successor
    worked = MarkerRestoration.worked + successor.replace(
        "Replacement text.", "<!-- ssds:rel REPLACES records.body -->\nReplacement text.")

    def parts_integrated(self):
        partition_spent(self)
        self.maker = self.issue_for(self.w().items.all[0].parts[0].obligation)
        self.result, self.x = self.part_result(self.maker, {"records.md": self.worked})
        self.admitted(self.put(self.signed(self.maker, [self.result])))

    def item_review(self):
        return self.review_obligation(self.x)

    def test_signed_review_reads_live_successor_in_its_admitting_frame(self):
        w = self.w()
        framed = w.d.frame_support(self.x)
        self.assertNotIn("records.successor", lineage_edges(w.s))
        self.assertEqual(lineage_edges(framed.s)["records.successor"], {"records.body"})
        self.assertTrue(framed.s.view.regions["records.successor"])
        self.assertIsNone(framed.s.view.regions["records.body"])
        weak = self.part_verdict(self.x)
        weak = with_id({**weak, "actor": self.human(), "actor_class": "HUMAN"})
        refused = self.by_human(*attested(weak))
        self.assertEqual(dict(refused.refused).get(weak["id"]), ("REVIEW_BASIS_MINIMUM",), refused)
        direct = content("records.body", framed.s.view.rev("records.body"))
        better = with_id({**weak, "basis": [*weak["basis"], direct]})
        self.admitted(self.by_human(*attested(better)))
        w = self.w()
        self.assertTrue(integration_due(w, self.x).due)
        integrated = self.put(integration_request(self.maker, self.result["target"]["candidate"], w.s.n, self.head()))
        self.assertEqual((integrated.decision, integrated.refused), ("ACCEPT", ()), integrated)


class AuthoredSuccessorSchema2(EarlySchema2, AuthoredSuccessor):
    pass


class PendingDeletion(CoverageHistory):
    cover = MarkerRestoration.cover
    members = MarkerRestoration.members
    ambiguous = None
    initial = MarkerRestoration.initial
    worked = MarkerRestoration.worked
    returned = "# Replacement\nReplacement text.\n"
    EXTRA_FILES = {**CoverageHistory.EXTRA_FILES, "replacement.md": returned}
    EXTRA_UNITS = CoverageHistory.EXTRA_UNITS + """
[[unit]]
id = "replacement"
kind = "EVIDENCE_RECORD"
renamed_from = ["records.body"]
scope = [{ file = "replacement.md", heading = ["Replacement"] }]
"""

    def absorb_replacement(self, text):
        self.foreign({"replacement.md": text})
        self.admitted(self.put(self.human_request_at_head(), set_ref=False))

    def parts_integrated(self):
        self.absorb_replacement("# Elsewhere\n")
        partition_spent(self)
        self.maker = self.issue_for(self.w().items.all[0].parts[0].obligation)
        self.result, self.x = self.part_result(self.maker, {"records.md": self.worked})
        self.admitted(self.put(self.signed(self.maker, [self.result])))

    def item_review(self):
        return self.review_obligation(self.x)

    def witnessed_pass(self):
        verdict = self.part_verdict(self.x)
        verdict = with_id({**verdict, "actor": self.human(), "actor_class": "HUMAN"})
        self.admitted(self.by_human(*attested(verdict)))
        self.assertTrue(integration_due(self.w(), self.x).due)
        return verdict

    def test_pending_review_uses_its_own_frame(self):
        review = self.witnessed_pass()
        w = self.w()
        head = self.head()
        candidate = self.candidate_on(head, {"replacement.md": "# Unrelated\nOther work.\n"})
        other = Transformation(transformation_id(head, candidate), head, candidate)
        frame = frame_at(w.s.h, w.s.n, other, None)
        self.assertTrue(frame.exists, frame.no_frame)
        self.assertTrue(frame.view.regions["records.body"])
        framed = Workflow(Support(State(w.s.h, w.s.n, frame)))
        self.assertTrue(w.covers_outputs(review["id"], self.x))
        self.assertTrue(framed.covers_outputs(review["id"], self.x))

    def test_pending_witness_loss_has_an_admissible_recovery(self):
        review = self.witnessed_pass()
        self.absorb_replacement(self.returned)
        w = self.w()
        self.assertTrue(w.d.j.same_work_content(self.x, w.s.n))
        framed = w.d.frame_support(self.x)
        self.assertEqual(framed.current(review["id"]), F)
        self.assertFalse(integration_due(w, self.x).due)
        (route,) = self.revalidations_of_x()
        self.assertEqual(route.target, {"record": review["id"]})
        self.assertEqual(w.readiness(route).state, "READY")

        verdict = self.part_verdict(self.x)
        direct = content("records.body", framed.s.view.rev("records.body"))
        verdict = with_id({**verdict, "basis": [*verdict["basis"], direct]})
        receipt, replacement, _ = self.by_reviewer(route, verdict)
        self.assertIn(replacement["id"], receipt.admitted, receipt)
        challenge = self.challenge(review["id"])
        w = self.w()
        self.assertTrue([o for o in w.obligations if o.kind == "ADJUDICATE" and
                         o.target == {"record": challenge["id"]}])
        self.assertEqual(w.discharge(self.o), "DISCHARGED")
        self.assertFalse(self.revalidations_of_x())
        self.assertTrue(integration_due(w, self.x).due)
        receipt = self.put(integration_request(self.maker, self.result["target"]["candidate"], w.s.n, self.head()))
        self.assertEqual((receipt.decision, receipt.refused), ("ACCEPT", ()), receipt)


class PendingDeletionSchema2(EarlySchema2, PendingDeletion):
    pass


class OfferSiblings(PendingDeletion):
    def composed(self, set_ref=True):
        return replace(super().composed(set_ref), fixture_offers=True)

    def signed_offer(self):
        submitted = self.result["target"]
        offer = record("INTAKE_OFFER", target={"commit": submitted["candidate"], "base": submitted["base"]},
                       actor=self.human())
        offer = with_id({**offer, "provenance": {"locator": "fixture:a22-offer-siblings"}})
        self.admitted(self.human_put(offer))
        return offer

    def disposition(self, offer, outcome):
        decided = record("INTAKE_DISPOSITION", target={"offer": offer["id"]}, outcome=outcome,
                         actor=self.human(), basis=[on_record(offer["id"], "identity")])
        records = attested(decided) if outcome == "ABSORB" else [decided]
        self.admitted(self.human_put(*records))

    def test_integration_requires_offer_merit_and_current_coverage_on_one_review(self):
        offer = self.signed_offer()
        self.disposition(offer, "ABSORB")
        weak = self.part_verdict(self.x)
        weak = with_id({**weak, "actor": self.human(), "actor_class": "HUMAN",
                        "fields": {**weak["fields"], "offer_acceptance": ["records.md"]}})
        self.admitted(self.human_put(*attested(weak)))
        w = self.w()
        framed = w.d.frame_support(self.x)
        direct = content("records.body", framed.s.view.rev("records.body"))
        healthy = with_id({**weak, "basis": [*weak["basis"], direct], "fields": {}})
        self.admitted(self.human_put(*attested(healthy)))
        self.absorb_replacement(self.returned)
        self.disposition(offer, "REJECT")

        w = self.w()
        framed = w.d.frame_support(self.x)
        check = w.offer_review_check(self.x)
        self.assertEqual(check.review_required, {"records.md"})
        self.assertTrue(offer_review_accepts(w.d, check, weak["id"]))
        self.assertFalse(offer_review_accepts(w.d, check, healthy["id"]))
        self.assertEqual((framed.current(weak["id"]), framed.current(healthy["id"])), (F, T))
        self.assertEqual(w.integration_reviews(self.o), (healthy["id"],))
        receipt = self.put(integration_request(self.maker, self.result["target"]["candidate"], w.s.n, self.head()))
        self.assertEqual((receipt.decision, receipt.reasons), ("REJECT", ("REF_REVIEW",)), receipt)


class DeletionLookupDomain(MarkerRestoration):
    cover = '[{ file = "records.md", heading = ["Records"] }]'

    def part_verdict(self, transformation):
        base = super().part_verdict(transformation)
        state = self.w().s
        frame = frame_of(state, transformation_of(state, transformation))
        if "records.body" not in frame.changed:
            return base
        return with_id({**base, "basis": [*base["basis"], content("records.body", frame.view.rev("records.body"))]})

    def test_marker_only_restoration_cuts_current_support(self):
        """A measured before-image in a section cannot establish absence across the file."""

        state = self.w().s
        cover = content("records", state.cur("records"))
        review, refused = self.item_pass([cover])
        self.assertEqual(dict(refused.refused).get(review["id"]), ("REVIEW_BASIS_MINIMUM",), refused)
        review, admitted = self.item_pass([cover, content("records.body", state.cur("records.body"))])
        self.assertIn(review["id"], admitted.admitted, admitted)


class MalformedAnchor(DeletionLookupDomain):
    cover = MarkerRestoration.cover
    worked = MarkerRestoration.worked + "<!-- ssds:begin retained -->\n"

    def test_marker_only_restoration_cuts_current_support(self):
        state = self.w().s
        term, = state.view.structure.units["records.body"].scope
        resolution = state.view.resolution(term)
        self.assertIsNone(resolution.region)
        self.assertFalse(resolution.missing)
        super().test_marker_only_restoration_cuts_current_support()


class EmptyFile(CoverageHistory):
    cover = MarkerRestoration.cover
    members = MarkerRestoration.members.replace('file = "records.md", anchor = "retained"', 'file = "records.md"')
    ambiguous = None
    initial = "# Records\nSome contents.\n"
    worked = ""

    def part_verdict(self, transformation):
        # Preserve the retained-output basis on the empty second part as well.
        verdict = super(CoverageHistory, self).part_verdict(transformation)
        basis = verdict["basis"]
        if not any(e["target"]["unit"] == "records.body" for e in basis):
            return verdict
        kept = [e for e in basis if e["target"]["unit"] not in ("records", "records.body")]
        state = self.w().s
        frame = frame_of(state, transformation_of(state, transformation))
        return with_id({**verdict, "basis": [*kept, content("records", frame.view.rev("records"))]})

    def test_resolved_zero_length_extent_is_coverable(self):
        state = self.w().s
        span, = state.view.regions["records.body"]
        self.assertEqual((span.path, span.start, span.end), ("records.md", 0, 0))
        review, receipt = self.item_pass([content("records", state.cur("records"))])
        self.assertIn(review["id"], receipt.admitted, receipt)
        self.assertEqual(self.w().items.all[0].discharge(), "DISCHARGED")


class LookupEvidence(TestCase):
    def test_missing_requires_a_governed_successful_lookup(self):
        cases = (
            (Term("heading", "doc.md", ("Wanted",)), b"# Other\n", True, True),
            (Term("heading", "doc.md", ("Wanted",)), b"# Wanted\n# Wanted\n", True, False),
            (Term("anchor", "doc.md", "part"), b"# Other\n", True, True),
            (Term("anchor", "doc.md", "part"), b"<!-- ssds:begin part -->\n", True, False),
            (Term("anchor", "doc.md", "part"), b"<!-- ssds:end part extra -->\n", True, False),
            (Term("anchor", "doc.md", "part"), b"<!-- ssds:begin part\n", True, False),
            (Term("anchor", "src.py", "part"), b"def other(): pass\n", True, True),
            (Term("anchor", "src.py", "part"), b"def broken(\n", True, False),
            (Term("symbol", "src.py", "solve"), b"def other(): pass\n", True, True),
            (Term("symbol", "src.py", "solve"), b"def solve(): pass\ndef solve(): pass\n", True, False),
            (Term("symbol", "src.py", "solve"), b"def solve(\n", True, False),
            (Term("symbol", "src.txt", "solve"), b"no analyzer\n", True, False),
            (Term("file", "doc.md"), None, True, True),
            (Term("file", "doc.md"), None, False, False),
            (Term("heading", "doc.md", ("Wanted",)), Entry("120000", b"link"), True, False),
        )
        for term, body, governed, missing in cases:
            with self.subTest(term=term, body=body, governed=governed):
                tree = Tree({term.file: body} if body is not None else {})
                observation = resolve(term, tree, lambda _: governed)
                self.assertIsNone(observation.region)
                self.assertEqual(observation.missing, missing)
