"""Signed Admission and support discriminators for SC-COVER-1 (SD-329, SD-330)."""

from unittest import TestCase
from unittest.mock import patch

from ssds.content.manifest import Term
from ssds.content.resolve import resolve
from ssds.content.tree import Entry, Tree
from ssds.derivation import F, T, State, Support
from ssds.derivation.frames import Transformation, frame_at, frame_of, transformation_of
from ssds.derivation.queries import lineage_edges
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l3c as l3c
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
subject = false
scope = [{ file = "replacement.md", heading = ["Replacement"] }]
"""

    def test_pending_relationship_cannot_change_a_fixed_admission(self):
        review, admitted = self.item_pass([content("records", self.w().s.cur("records"))])
        rid = review["id"]
        self.assertIn(rid, admitted.admitted, admitted)
        w = self.w()
        self.assertEqual(w.s.position_of(rid), w.s.n)
        self.assertEqual(w.d.current(rid), T)
        self.assertTrue(w.s.view.regions["replacement"])
        self.assertNotIn("replacement", lineage_edges(w.s))

        head = self.head()
        manifest = self.text(".ssds/manifest.toml").replace(
            'scope = [{ file = "replacement.md", heading = ["Replacement"] }]',
            'scope = [{ file = "replacement.md", heading = ["Replacement"] }]\n'
            '[unit.semantic]\nrelations = [{ type = "REPLACES", object = "records.body" }]')
        candidate = self.candidate_on(head, {".ssds/manifest.toml": manifest, "replacement.md": "# Elsewhere\n"})
        pending = Transformation(transformation_id(head, candidate), head, candidate)
        frame = frame_at(w.s.h, w.s.n, pending, None)
        self.assertTrue(frame.exists, frame.no_frame)
        framed = State(w.s.h, w.s.n, frame)
        self.assertEqual(lineage_edges(framed)["replacement"], {"records.body"})
        self.assertIsNone(framed.view.regions["replacement"])
        self.assertEqual(Support(framed).review_coverage.missing(rid), frozenset())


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
