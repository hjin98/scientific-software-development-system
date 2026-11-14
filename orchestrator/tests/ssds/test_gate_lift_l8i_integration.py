"""L8i signed structural qualification through the Dispatcher, Admission and Publisher."""

from __future__ import annotations

from dataclasses import replace
from functools import partial
from unittest import mock

from ssds.admission.engine import integration_frame
from ssds.admission.genesis import admit_genesis
from ssds.admission.request import EntryInvalid
from ssds.content import TreeView, ancestry
from ssds.derivation.frames import Frame, Transformation, frame_of, transformation_of
from ssds.derivation.legacy_release import Source, eligible_releases
from ssds.interface.render import Renderer
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l3c as plan_fixture
from . import test_gate_lift_l3d as memory_fixture
from . import test_gate_lift_l7e as publication_fixture
from . import test_phase_f_step4c as structure_fixture
from ._fixtures import git, init_repo, record, sshsig
from ._scenario import attested, content, on_record
from .test_gate_lift_l2a import REPO
from .test_gate_lift_l2e import CLOSEOUT, activation
from .test_lint import item_block, plan_text as standard_plan_text

RULESET = "ssds-rules/2"
NATIVE = {"mode": "NATIVE", "ruleset": RULESET}
UNGOVERNED = {"mode": "UNGOVERNED"}
LEGACY = {"mode": "LEGACY", "protocol": "7.2.1"}
NESTED = structure_fixture.NESTED
PROMOTED = structure_fixture.IntegratingRequest.PROMOTED
ABSENT = NESTED[:NESTED.index('    [[unit]]\n    id = "p"')] + NESTED[
    NESTED.index('    [[unit]]\n    id = "u"'):
].replace('part_of = "p"', 'part_of = "s1"')
AUTHOR_SLOTS = {**plan_fixture.ITEM_SLOTS, "o1_content": {"none": "NONE_MADE"}}


def author_block(name, *, restoration=False, scope='["ssds.manifest","s1","design"]'):
    return item_block(
        kind="AUTHOR", extra_item='authority = "D3"\n',
        extra_contract='change_intent = ["restoration"]\n' if restoration else "",
        write_scope=scope, affected=scope,
        scientific="NOT_APPLIES", o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
        slots='["claims", "unverified_assumptions", "deviations", "o1_content"]',
        **({"objective_ref": f"#{name}"} if name != "work" else {}),
    ).replace('item = "work"', f'item = "{name}"')


def item_declaration(name):
    return f"""
[[unit]]
id = "plan.work.{name}"
part_of = "plan.work"
subject = false
scope = [{{ file = "plans/work.md", heading = ["{name.title()}"] }}]
"""


class SignedCarrier(publication_fixture.Lifted):
    """Ordinary D3 AUTHOR results and direct, attested human judgments on a signed /2 fixture."""

    SYSTEM = RULESET
    AUTHOR_SCOPE = '["ssds.manifest","s1","design"]'
    BLOCK = author_block("work", scope=AUTHOR_SCOPE)
    EXTRA_FILES = structure_fixture.NESTED_FILES
    INITIAL = NESTED
    FOLLOWUPS = ("demote", "restore")
    MEMORY = False
    PUBLISH_MEMORY = True
    MODES = {"*": UNGOVERNED, "plan.work": NATIVE, "s1": NATIVE}

    def spec(self, **overrides):
        if self.MEMORY:
            overrides["repositories"] = (REPO,)
        return super().spec(system=self.SYSTEM, **overrides)

    def setUp(self):
        self.EXTRA_UNITS = self.INITIAL + "".join(item_declaration(name) for name in self.FOLLOWUPS)
        if self.MEMORY:
            self.EXTRA_UNITS += memory_fixture.MemoryLedger.EXTRA_UNITS
            self.EXTRA_FILES = {**self.EXTRA_FILES, **memory_fixture.MemoryLedger.EXTRA_FILES}
        original_plan = plan_fixture.plan_text

        def plan_text(block):
            return original_plan(block) + "".join(
                f"\n## {name.title()}\n\nImplement the declared change.\n\n"
                "### o1\n\nThe change is independently accepted.\n\n"
                "### o2\n\nThe change is reviewed.\n\n```ssds-item\n"
                + author_block(name, restoration=name == "restore", scope=self.AUTHOR_SCOPE) + "```\n"
                for name in self.FOLLOWUPS
            )

        # Retain PlanLedger's setup, GR1 fixture-native premise and real signed genesis writer.
        with mock.patch.object(plan_fixture, "plan_text", plan_text), mock.patch.object(
            plan_fixture, "admit_genesis", partial(admit_genesis, fixture_ruleset=True),
        ):
            plan_fixture.PlanLedger.setUp(self)
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({"LEGACY_RELEASE"}))
        self.governed = init_repo(self.root / "governed")
        self.ledger = self.home.ledger_repository("demo")
        self.graph = ancestry(self.ledger)
        self.now = 0.0
        self.notes = 0
        self.assertEqual(self.admission.chain().genesis["ruleset"]["system"], self.SYSTEM)
        if self.MEMORY and self.PUBLISH_MEMORY:
            memory_fixture.MemoryLedger.publish(self)
        state = self.derive().s
        units = ["plan.work.item", *(f"plan.work.{name}" for name in self.FOLLOWUPS)]
        acceptance = self.plan_acceptance(items=[{"unit": unit, "rev": state.view.rev(unit)} for unit in units])
        admitted = self.by_human(acceptance)
        self.assertIn(acceptance["id"], admitted.admitted, admitted)
        self.assertEqual(sorted(self.w().s.plans.plans["plan.work"].items), sorted(units))

    def extra_policy(self):
        return f'[domains.D3]\nacceptors = ["{self.human()}"]\n'

    def issue_for(self, obligation, contract=None, route="HARNESS", *, ruleset=None):
        self.branches += 1
        issued = self.issuer.issue(
            task_id=f"t-{self.branches}-{obligation.kind}", obligation_id=obligation.id, role=obligation.holder,
            contract_revision=contract or self.w().contract_revision(obligation),
            governs={"mode": "NATIVE", "ruleset": ruleset or self.SYSTEM}, route=route, issued_at_position=self.last().position,
        )
        self.issued = [*getattr(self, "issued", []), issued]
        return issued

    def bind(self, rec, issued, keep_id=False, keep_actor=False):
        bound = with_id({**rec, "governs": issued.envelope["governs"]})
        return plan_fixture.RequestFixture.bind(self, bound, issued, keep_id, keep_actor)

    def acceptance(self, subject, *, frame=None, basis=(), legacy=False):
        if frame is None:
            subject, scope, rev = self.derive().s.subject_triple(subject)
        else:
            scope, rev = frame.view.scope_id(subject), frame.view.rev(subject)
        triple = {"subject": subject, "scope_id": scope, "rev": rev}
        if legacy:
            verdict = record("LEGACY_ACCEPTANCE", target=triple, outcome="IMPORTED", actor=self.human(),
                             basis=[content(subject, rev)], fields={"legacy": ["fixture:exact-scope-acceptance"]})
            got = self.by_human(verdict)
        else:
            verdict = record("ACCEPTANCE", target=triple, outcome="PASS", actor=self.human(),
                             basis=[content(subject, rev), *basis],
                             frame={"transformation": self.x} if frame else "ADMITTED")
            got = self.by_human(*attested(verdict))
        self.assertIn(verdict["id"], got.admitted, got)
        return verdict

    def source_basis(self, acceptance):
        return [on_record(acceptance["id"]), content("s1", acceptance["target"]["rev"])]

    def prepare_change(self, item, before, after, slots=None):
        manifest = (self.product / ".ssds/manifest.toml").read_text()
        self.assertIn(before, manifest)
        return self.prepare_candidate(item, {".ssds/manifest.toml": manifest.replace(before, after)}, slots)

    def prepare_candidate(self, item, files, slots=None):
        self.item = f"plan.work.{item}"
        self.o = next(item.obligation for item in self.w().items.all if item.unit == self.item)
        self.task = self.issue_for(self.o)
        self.result, self.x = self.submission(self.task, files, slots=slots or AUTHOR_SLOTS)
        result = self.admit(self.signed(self.task, [self.result]))
        self.assertIn(self.result["id"], result.admitted, result)
        self.cand = self.result["target"]["candidate"]
        frame = self.frame()
        self.assertTrue(frame.exists, frame.structural.findings)
        conformance = self.w().conformance(self.result["id"])
        self.assertTrue(conformance.clean, conformance.view())
        return frame, conformance

    def frame(self):
        state = self.derive().s
        return frame_of(state, transformation_of(state, self.x))

    def review(self):
        state = self.derive().s
        frame = self.frame()
        basis = [content(self.item, state.view.rev(self.item))]
        basis.extend(content(unit, frame.candidate_rev(unit)) for unit in sorted(frame.changed))
        verdict = record("REVIEW", target={"transformation": self.x}, outcome="PASS", actor=self.human(),
                         frame={"transformation": self.x}, basis=basis)
        got = self.by_human(*attested(verdict))
        self.assertIn(verdict["id"], got.admitted, got)

    def assert_enactment_missing(self):
        due = self.due()
        self.assertFalse(due.due, due)
        self.assertIn("enactment", due.unmet, due)
        previous = self.head()
        refused = self.composed().admit(self.integrating_request())
        self.assertEqual(refused.decision, "REJECT", refused)
        self.assertIn("ENACTMENT_MISSING", refused.reasons)
        self.assertEqual(self.head(), previous)
        self.assertEqual(self.ref(), previous)
        return refused

    def publish_change(self, *, integrates=None):
        got = self.submit(self.composed())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        entry = self.last()
        admission = entry.entry["admission"]
        self.assertEqual(admission["integrates"], integrates or self.x)
        self.assertEqual(self.ref(), admission["admitted_commit"])
        self.assertFalse(any(entry.entry["entry_kind"] == "ABSORPTION" for entry in self.entries()))
        git(self.product, "checkout", "-q", "--detach", admission["admitted_commit"])
        return entry.position

    def assert_source_and_mode(self, frame, mode):
        self.assertEqual(frame.structural.source_subject("p"), "s1")
        self.assertEqual(frame.mode_spec("p"), mode)
        final = integration_frame(self.cand, self.workflow().d)
        self.assertNotIsInstance(final, str)
        self.assertEqual(final.structural.source_subject("p"), "s1")
        self.assertEqual(final.mode_spec("p"), mode)
        self.assertEqual(final.view.scope_id("p"), frame.view.scope_id("p"))
        self.assertEqual(final.view.rev("p"), frame.view.rev("p"))

    def assert_held_mode(self, subject, mode):
        state = self.state()
        self.assertEqual(state.mode_spec(subject), mode)


class NativeRestoration(SignedCarrier):
    """An ungoverned genesis default discriminates a native source at promotion and return."""

    MEMORY = True
    MODES = {**SignedCarrier.MODES, "pem": UNGOVERNED}

    def extra_policy(self):
        return super().extra_policy() + memory_fixture.MemoryLedger.extra_policy(self)

    def test_signed_old_envelope_and_old_record_refused_on_activated_ledger(self):
        obligation = next(item.obligation for item in self.w().items.all if item.unit == "plan.work.item")
        issued = self.issue_for(obligation, ruleset="ssds-rules/1")
        manifest = (self.product / ".ssds/manifest.toml").read_text().replace(NESTED, PROMOTED)
        result, _ = self.submission(issued, {".ssds/manifest.toml": manifest}, slots=AUTHOR_SLOTS)
        self.assertEqual(result["governs"], issued.envelope["governs"])
        got = self.admit(self.signed(issued, [result]))
        self.assertEqual(got.decision, "REJECT", got)
        self.assertIn("AUTH_VERSION", got.reasons)
        self.assertNotIn(result["id"], self.derive().s.records)

    def test_native_return_from_absence_with_current_parent_acceptance(self):
        self.assert_native_restoration(ABSENT)

    def test_native_return_from_standing_part_with_current_parent_acceptance(self):
        self.assert_native_restoration(NESTED)

    def assert_native_restoration(self, demoted_manifest):
        parent = self.acceptance("s1")
        frame, _ = self.prepare_change("item", NESTED, PROMOTED)
        self.assert_source_and_mode(frame, NATIVE)
        self.assertEqual(frame.structural.tenure_starts, ("p",))
        self.review()
        self.acceptance("p", frame=frame, basis=[
            on_record(parent["id"], mode="identity"), content("s1", parent["target"]["rev"]),
        ])
        self.assertEqual(self.due().enactments[0].waiting_for, ("parent acceptance",))
        self.assert_enactment_missing()
        former = self.acceptance("p", frame=frame, basis=self.source_basis(parent))
        first_tenure = self.publish_change()
        self.assert_held_mode("p", NATIVE)
        self.assertEqual(self.derive().acceptances("p"), [former["id"]])

        slots = {**AUTHOR_SLOTS, "pem_activation": activation(("revert_restoration", False)),
                 "closeout_learning": CLOSEOUT}
        frame, _ = self.prepare_change("demote", PROMOTED, demoted_manifest,
                                       slots if demoted_manifest == NESTED else AUTHOR_SLOTS)
        self.assertEqual(frame.structural.tenure_starts, ())
        self.review()
        self.publish_change()
        demoted = self.derive()
        self.assertEqual(demoted.s.view.structure.subj("p"), "s1" if demoted_manifest == NESTED else None)
        self.assertEqual("p" in demoted.s.view.structure.units, demoted_manifest == NESTED)
        self.assertIsNone(demoted.s.tenure("p"))
        self.assertIn(former["id"], demoted.s.records)
        self.assertEqual(demoted.acceptances("p"), [])
        self.assertEqual(demoted.acceptances("s1"), [parent["id"]])

        frame, conformance = self.prepare_change("restore", demoted_manifest, PROMOTED, slots)
        self.assertEqual(frame.restored, ("p",))
        self.assert_source_and_mode(frame, NATIVE)
        self.assertEqual(frame.structural.tenure_starts, ("p",))
        self.assertEqual(conformance.memory_slots, {"pem_activation", "closeout_learning"})
        self.review()
        self.assert_enactment_missing()
        fresh = self.acceptance("p", frame=frame, basis=[
            on_record(former["id"], mode="identity"), *self.source_basis(parent),
        ])
        self.assertEqual(fresh["target"], former["target"])
        restored_tenure = self.publish_change()
        self.assertGreater(restored_tenure, first_tenure)
        self.assert_held_mode("p", NATIVE)
        restored = self.derive()
        self.assertEqual(restored.s.tenure("p"), restored_tenure)
        self.assertEqual(restored.s.tenure("s1"), 0)
        self.assertEqual(restored.acceptances("s1"), [parent["id"]])
        self.assertEqual(restored.acceptances("p"), [fresh["id"]])
        self.assertFalse(restored.binds_tenure(former["id"], "p", restored_tenure))
        self.assertTrue(restored.binds_tenure(fresh["id"], "p", restored_tenure))


class UngovernedRestoration(SignedCarrier):
    MODES = {"*": LEGACY, "plan.work": NATIVE, "s1": UNGOVERNED}

    def test_return_from_absence_needs_a_fresh_acceptance_without_creating_ordinary_acc(self):
        frame, _ = self.prepare_change("item", NESTED, PROMOTED)
        self.assert_source_and_mode(frame, UNGOVERNED)
        self.review()
        former = self.acceptance("p", frame=frame)
        first_tenure = self.publish_change()
        self.assert_held_mode("p", UNGOVERNED)
        self.assertEqual(self.derive().acceptances("p"), [])

        self.prepare_change("demote", PROMOTED, ABSENT)
        self.review()
        self.publish_change()
        self.assertNotIn("p", self.state().view.structure.units)
        self.assertIn(former["id"], self.derive().s.records)

        frame, _ = self.prepare_change("restore", ABSENT, PROMOTED)
        self.assertEqual(frame.restored, ("p",))
        self.assert_source_and_mode(frame, UNGOVERNED)
        self.review()
        self.assert_enactment_missing()
        fresh = self.acceptance("p", frame=frame, basis=[on_record(former["id"], mode="identity")])
        self.assertEqual(fresh["target"], former["target"])
        restored_tenure = self.publish_change()
        self.assertGreater(restored_tenure, first_tenure)
        self.assert_held_mode("p", UNGOVERNED)
        self.assertEqual(self.state().tenure("p"), restored_tenure)
        self.assertEqual(self.derive().acceptances("p"), [])


class LegacyReleaseCarrier(SignedCarrier):
    def extra_policy(self):
        return super().extra_policy() + f'\n[legacy_owners]\n"7.2.1" = "{self.human()}"\n'

    def release(self, subject):
        release = record("LEGACY_RELEASE", target=None, actor=self.human(), fields={"scope": [subject]})
        release = with_id({**release, "recorded_at": f"2026-01-01T00:00:{self.last().position:02d}Z"})
        signature = sshsig(self.private, self.admission.lifecycle_message(release))
        position = self.admission.admit_lifecycle(release, signature, self.head())
        entry = self.entries()[position].entry
        self.assertEqual(entry["entry_kind"], "LIFECYCLE")
        self.assertEqual(entry["lifecycle"]["kind"], "LEGACY_RELEASE")
        return entry["lifecycle"]["id"]


class LegacyRestoration(LegacyReleaseCarrier):
    MODES = {"*": {"mode": "LEGACY", "protocol": "7.1.0"}, "plan.work": NATIVE, "s1": LEGACY}

    def current_releases(self, subject):
        support = self.derive()
        head = self.head()
        frame = Frame(support.s.h, support.s.n, Transformation(transformation_id(head, head), head, head), None)
        return eligible_releases(support, subject, subject, frame, carried=True)

    def test_exact_release_does_not_cover_deleting_its_governed_descendant(self):
        parent = self.acceptance("s1", legacy=True)
        released = self.release("p")
        without_child = PROMOTED[:PROMOTED.index('    [[unit]]\n    id = "u"')]
        frame, _ = self.prepare_change("item", NESTED, without_child)
        self.assert_source_and_mode(frame, LEGACY)
        self.review()
        self.acceptance("p", frame=frame, basis=[*self.source_basis(parent), on_record(released, mode="identity")])
        self.assertEqual(self.due().enactments[0].waiting_for, ("legacy release",))
        self.assert_enactment_missing()

    def test_signed_release_promotion_and_part_based_restoration(self):
        parent = self.acceptance("s1", legacy=True)
        frame, _ = self.prepare_change("item", NESTED, PROMOTED)
        self.assert_source_and_mode(frame, LEGACY)
        self.review()
        basis = self.source_basis(parent)
        self.acceptance("p", frame=frame, basis=basis)
        inspector = Renderer(self.workflow(), {"position": self.last().position}, None).inspector()
        (proof,) = inspector["enactment_waits"]
        self.assertEqual((proof["frame"], proof["subject"], proof["scope_id"], proof["rev"]),
                         (self.x, "p", frame.view.scope_id("p"), frame.view.rev("p")))
        self.assertEqual(proof["source"], "s1")
        self.assertEqual(proof["parent_acceptances"], [parent["id"]])
        self.assertEqual(proof["waiting_for"], ["legacy release"])
        self.assert_enactment_missing()  # a current frame judgment without a release

        released = self.release("p")
        self.assert_enactment_missing()  # an admitted release with no judgment naming it
        first = self.acceptance("p", frame=frame, basis=[*basis, on_record(released, mode="identity")])
        first_tenure = self.publish_change()
        self.assert_held_mode("p", LEGACY)
        self.assertEqual(self.derive().acceptances("p"), [])
        self.assertEqual(self.derive().acceptances("s1"), [parent["id"]])
        self.assertEqual(self.current_releases("p"), ((released, Source("s1", 0, "7.2.1")),))
        issued_after_promotion = self.release("p")
        self.assertEqual(self.current_releases("p"), (
            (released, Source("s1", 0, "7.2.1")),
            (issued_after_promotion, Source("p", first_tenure, "7.2.1")),
        ))

        self.prepare_change("demote", PROMOTED, NESTED)
        self.review()
        self.publish_change()
        self.assertEqual(self.state().view.structure.subj("p"), "s1")
        self.assertIsNone(self.state().tenure("p"))
        self.assertIn(first["id"], self.derive().s.records)
        self.assertEqual(self.current_releases("p"), ())

        frame, _ = self.prepare_change("restore", NESTED, PROMOTED)
        self.assertEqual(frame.restored, ("p",))
        self.assert_source_and_mode(frame, LEGACY)
        self.review()
        history = [on_record(first["id"], mode="identity"), *basis]
        self.acceptance("p", frame=frame, basis=[*history, on_record(released, mode="identity")])
        self.assert_enactment_missing()  # a release consumed through the prior promotion cannot return with the part

        fresh_release = self.release("p")
        self.assert_enactment_missing()  # the fresh release still needs a fresh judgment naming it
        fresh = self.acceptance("p", frame=frame, basis=[*history, on_record(fresh_release, mode="identity")])
        self.assertEqual(fresh["target"], first["target"])
        restored_tenure = self.publish_change()
        self.assertGreater(restored_tenure, first_tenure)
        self.assert_held_mode("p", LEGACY)
        self.assertEqual(self.state().tenure("p"), restored_tenure)
        self.assertEqual(self.state().tenure("s1"), 0)
        self.assertEqual(self.derive().acceptances("p"), [])
        self.assertEqual(self.derive().acceptances("s1"), [parent["id"]])

    def test_legacy_return_from_absence_cannot_supply_an_exact_release(self):
        parent = self.acceptance("s1", legacy=True)
        frame, _ = self.prepare_change("item", NESTED, PROMOTED)
        released = self.release("p")
        first = self.acceptance("p", frame=frame, basis=[
            *self.source_basis(parent), on_record(released, mode="identity"),
        ])
        self.review()
        self.publish_change()

        self.prepare_change("demote", PROMOTED, ABSENT)
        self.review()
        self.publish_change()
        self.assertNotIn("p", self.state().view.structure.units)
        prefix = tuple(entry.digest for entry in self.entries())
        with self.assertRaises(EntryInvalid):
            self.release("p")
        self.assertEqual(tuple(entry.digest for entry in self.entries()), prefix)
        enclosing = self.release("s1")

        frame, _ = self.prepare_change("restore", ABSENT, PROMOTED)
        self.assertEqual(frame.restored, ("p",))
        self.review()
        self.acceptance("p", frame=frame, basis=[
            *self.source_basis(parent), on_record(first["id"], mode="identity"),
            on_record(released, mode="identity"), on_record(enclosing, mode="identity"),
        ])
        self.assert_enactment_missing()

    def assert_equal_region_part_does_not_release_return(self, *, lineage, remove_other):
        parent = self.acceptance("s1", legacy=True)
        frame, _ = self.prepare_change("item", NESTED, PROMOTED)
        released = self.release("p")
        self.acceptance("p", frame=frame, basis=[
            *self.source_basis(parent), on_record(released, mode="identity"),
        ])
        self.review()
        self.publish_change()

        without_p = NESTED.replace('id = "p"', 'id = "b"').replace('part_of = "p"', 'part_of = "b"')
        self.prepare_change("demote", PROMOTED, without_p)
        self.review()
        self.publish_change()
        self.assertNotIn("p", self.state().view.structure.units)
        self.assertEqual(self.state().view.structure.subj("b"), "s1")
        equal_region_release = self.release("b")

        returning = PROMOTED
        if lineage:
            returning = returning.replace('id = "p"', 'id = "p"\n    renamed_from = ["b"]')
        if not remove_other:
            b_start = without_p.index('    [[unit]]\n    id = "b"')
            u_start = without_p.index('    [[unit]]\n    id = "u"')
            p_start = returning.index('    [[unit]]\n    id = "p"')
            returning = (returning[:p_start] + without_p[b_start:u_start]
                         + returning[p_start:].replace('part_of = "s1"', 'part_of = "b"'))
        frame, _ = self.prepare_change("restore", without_p, returning)
        self.assert_source_and_mode(frame, LEGACY)
        self.assertEqual(frame.head_view.regions["b"], frame.view.regions["p"])
        self.assertEqual("b" in frame.view.structure.units, not remove_other)
        self.review()
        self.acceptance("p", frame=frame, basis=[
            *self.source_basis(parent), on_record(equal_region_release, mode="identity"),
        ])
        self.assert_enactment_missing()

    def test_equal_region_other_part_cannot_release_return(self):
        self.assert_equal_region_part_does_not_release_return(lineage=False, remove_other=False)

    def test_equal_region_retained_lineage_cannot_release_return(self):
        self.assert_equal_region_part_does_not_release_return(lineage=True, remove_other=False)

    def test_equal_region_consumed_lineage_cannot_release_return(self):
        self.assert_equal_region_part_does_not_release_return(lineage=True, remove_other=True)


class ContractCandidate(LegacyReleaseCarrier):
    """The principal's reviewed CONTRACT candidate stays within the plan it controls."""

    BLOCK = 'item = "work"\nkind = "DOCUMENT"\nobjective = { ref = "#item" }\naffected = ["records.md"]\n'
    INITIAL = item_declaration("appendix")
    FOLLOWUPS = ()
    MEMORY = True
    MODES = {"*": LEGACY, "pem": UNGOVERNED}
    PUBLISH_MEMORY = False

    def extra_policy(self):
        return super().extra_policy() + memory_fixture.MemoryLedger.extra_policy(self)

    def setUp(self):
        def plan_with_appendix(block):
            return standard_plan_text(block) + "\n## Appendix\n\nSupplemental plan material.\n"

        with mock.patch.object(plan_fixture, "plan_text", plan_with_appendix):
            super().setUp()

    def test_correct_native_governs_does_not_authenticate_old_system_contract_version(self):
        (contract,) = [o for o in self.w().obligations if o.kind == "CONTRACT"]
        old = {"system": "CONTRACT", "version": "ssds-rules/1"}
        issued = self.issue_for(contract, contract=old)
        text = (self.product / "plans/work.md").read_text().replace(self.BLOCK, plan_fixture.PLAIN)
        slots = {"claims": plan_fixture.ITEM_SLOTS["claims"], "pem_activation": memory_fixture.NONE}
        result, _ = self.submission(issued, {"plans/work.md": text}, slots=slots)
        self.assertEqual(issued.envelope["contract_revision"], old)
        self.assertEqual(self.w().contract_revision(contract), {"system": "CONTRACT", "version": RULESET})
        self.assertEqual(result["governs"], NATIVE)
        self.assertEqual(issued.envelope["governs"], NATIVE)
        got = self.admit(self.signed(issued, [result]))
        self.assertEqual((got.decision, got.reasons), ("REJECT", ("AUTH_ENVELOPE",)), got)
        self.assertNotIn(result["id"], self.derive().s.records)

    def test_contract_candidate_waits_for_both_proofs(self):
        (contract,) = [o for o in self.w().obligations if o.kind == "CONTRACT"]
        self.item = contract.target["item"]
        self.task = self.issue_for(contract)
        parent = self.acceptance("plan.work", legacy=True)
        manifest = (self.product / ".ssds/manifest.toml").read_text()
        promotion = 'id = "plan.work.appendix"\nkind = "PLAN"\npart_of = "plan.work"\nsubject = true'
        manifest = manifest.replace(
            'id = "plan.work.appendix"\npart_of = "plan.work"\nsubject = false', promotion,
        )
        slots = {"claims": plan_fixture.ITEM_SLOTS["claims"], "pem_activation": memory_fixture.NONE}
        self.result, self.x = self.submission(
            self.task, {".ssds/manifest.toml": manifest}, slots=slots,
        )
        self.cand = self.result["target"]["candidate"]
        got = self.admit(self.signed(self.task, [self.result]))
        self.assertIn(self.result["id"], got.admitted, got)
        conformance = self.w().conformance(self.result["id"])
        self.assertTrue(conformance.clean, conformance.view())
        self.assertEqual(conformance.route, 1)
        self.assertIsNotNone(self.w().contract_pending(self.x))
        self.assertEqual(self.integrating_request()["claims"], [])

        frame = self.frame()
        self.assertEqual(frame.structural.tenure_starts, ("plan.work.appendix",))
        basis = [content(unit, frame.candidate_rev(unit)) for unit in sorted(frame.changed)]
        verdict = record("REVIEW", target={"transformation": self.x}, outcome="PASS", actor=self.human(),
                         frame={"transformation": self.x}, basis=basis,
                         fields={"memory_uncertainty": {"obligation": contract.id, "cause": memory_fixture.CAUSE}})
        got = self.by_human(*attested(verdict))
        self.assertIn(verdict["id"], got.admitted, got)

        self.assert_enactment_missing()
        basis = [on_record(parent["id"]), content("plan.work", parent["target"]["rev"])]
        self.acceptance("plan.work.appendix", frame=frame, basis=basis)
        self.assertEqual(self.due().enactments[0].waiting_for, ("legacy release",))
        self.assert_enactment_missing()
        released = self.release("plan.work.appendix")
        self.assert_enactment_missing()
        self.acceptance("plan.work.appendix", frame=frame, basis=[*basis, on_record(released, mode="identity")])
        self.assertTrue(self.due().due, self.due())
        tenure = self.publish_change()
        self.assert_held_mode("plan.work.appendix", LEGACY)
        self.assertEqual(self.state().tenure("plan.work.appendix"), tenure)
        self.assertEqual(self.derive().acceptances("plan.work.appendix"), [])


class LegacyRebase(LegacyReleaseCarrier):
    MODES = {"*": LEGACY, "plan.work": NATIVE}
    FOLLOWUPS = ("concurrent",)

    def pending_promotion(self):
        parent = self.acceptance("s1", legacy=True)
        frame, _ = self.prepare_change("item", NESTED, PROMOTED)
        approved = self.release("p")
        judgment = self.acceptance("p", frame=frame, basis=[
            *self.source_basis(parent), on_record(approved, mode="identity"),
        ])
        self.review()
        self.assertTrue(self.due().due, self.due())
        return judgment

    def integrate_concurrent(self, files):
        original = self.item, self.o, self.task, self.result, self.x, self.cand
        self.prepare_candidate("concurrent", files)
        self.review()
        self.publish_change()
        self.item, self.o, self.task, self.result, self.x, self.cand = original
        final = integration_frame(self.cand, self.workflow().d)
        self.assertNotIsInstance(final, str)
        self.assertEqual(final.x.rebases, self.x)
        self.assertNotEqual(final.x.id, self.x)
        return final

    def test_disjoint_admitted_work_preserves_proof_in_final_y(self):
        judgment = self.pending_promotion()
        final = self.integrate_concurrent({"design.md": "# Design\n\nIndependently revised.\n"})
        self.assertEqual(final.view.rev("p"), judgment["target"]["rev"])
        self.assertEqual(final.mode_spec("p"), LEGACY)
        self.assertTrue(self.due().due, self.due())
        tenure = self.publish_change(integrates=final.x.id)
        self.assertEqual(self.state().tenure("p"), tenure)
        self.assertEqual(self.state().h.rebased(final.x.id, tenure), self.x)
        self.assert_held_mode("p", LEGACY)

    def test_changed_promoted_bytes_refuse_proof_in_final_y(self):
        judgment = self.pending_promotion()
        final = self.integrate_concurrent({"pkg/sub/u.py": "u = 2\n"})
        self.assertEqual(final.mode_spec("p"), LEGACY)
        self.assertNotEqual(final.view.rev("p"), judgment["target"]["rev"])
        self.assertEqual(self.due().enactments[0].rev, final.view.rev("p"))
        self.assertIn("prospective acceptance", self.due().enactments[0].waiting_for)
        self.assert_enactment_missing()
        self.assertIsNone(self.state().tenure("p"))


def coverage_unit(name, *paths):
    terms = ", ".join(f'{{ file = "{path}" }}' for path in paths)
    return f'\n[[unit]]\nid = "{name}"\nkind = "D3"\nscope = [{terms}]\n'


class NonUniqueRestoration(SignedCarrier):
    """Prove a former subject cannot return by borrowing multiple owners or uncovered bytes."""

    INITIAL = (
        coverage_unit("left", "coverage/left/b.md")
        + coverage_unit("right", "coverage/right/b.md")
        + coverage_unit("p", "coverage/left/a.md", "coverage/right/a.md")
    )
    EXTRA_FILES = {
        "coverage/left/a.md": "# Left A\n",
        "coverage/left/b.md": "# Left B\n",
        "coverage/right/a.md": "# Right A\n",
        "coverage/right/b.md": "# Right B\n",
    }
    MODES = {"*": UNGOVERNED, "plan.work": NATIVE, "p": NATIVE}
    AUTHOR_SCOPE = '["ssds.manifest","coverage/"]'
    BLOCK = author_block("work", scope=AUTHOR_SCOPE)
    FOLLOWUPS = ("restore",)

    def assert_no_unique_source(self, *, uncovered):
        former = self.acceptance("p")
        left = coverage_unit("left", "coverage/left/a.md", "coverage/left/b.md")
        right = coverage_unit("right", "coverage/right/b.md") if uncovered else coverage_unit(
            "right", "coverage/right/a.md", "coverage/right/b.md",
        )
        manifest = (self.product / ".ssds/manifest.toml").read_text()
        self.assertIn(self.INITIAL, manifest)
        removed = manifest.replace(self.INITIAL, left + right)
        if uncovered:
            # Leave the file in Git outside the governed boundary during the absence.
            # The candidate reintroduces the same bytes directly into the restored subject.
            removed = removed.replace(
                "schema = 1\n", 'schema = 1\n[governed]\nignore = ["coverage/right/a.md"]\n', 1,
            )
        self.prepare_candidate("item", {".ssds/manifest.toml": removed})
        self.review()
        removal = self.publish_change()
        self.assertGreater(removal, 0)
        state = self.state()
        self.assertNotIn("p", state.view.structure.units)
        self.assertIsNone(state.tenure("p"))
        self.assertIn(former["id"], state.records)

        frame, _ = self.prepare_candidate("restore", {".ssds/manifest.toml": manifest})
        self.assertEqual(frame.restored, ("p",))
        self.assertEqual(frame.structural.tenure_starts, ("p",))
        self.assertIsNone(frame.structural.source_subject("p"))
        self.assertEqual(frame.mode_spec("p"), {})
        coverage = TreeView(frame.view.tree, frame.head_view.structure)
        self.assertEqual(set(frame.changed_files), {".ssds/manifest.toml"})
        self.assertEqual(coverage.owner_of_line("coverage/left/a.md", 0), "left")
        if uncovered:
            self.assertFalse(coverage.governed("coverage/right/a.md"))
            self.assertTrue(frame.view.governed("coverage/right/a.md"))
        else:
            self.assertEqual(coverage.owner_of_line("coverage/right/a.md", 0), "right")
            self.assertEqual(state.mode_spec("left"), state.mode_spec("right"))
        self.review()
        fresh = self.acceptance("p", frame=frame, basis=[on_record(former["id"], mode="identity")])
        self.assertEqual(fresh["target"], former["target"])
        self.assertEqual(self.due().unmet, ("enactment",))
        self.assertEqual(self.due().enactments[0].waiting_for, ("source",))
        refused = self.assert_enactment_missing()
        self.assertEqual(set(refused.reasons), {"ENACTMENT_MISSING", "OBLIGATION_PREDICATE_UNMET"})
        self.assertNotIn("p", self.state().view.structure.units)

    def test_return_with_uncovered_bytes_refuses_through_admission(self):
        self.assert_no_unique_source(uncovered=True)

    def test_return_with_two_sources_of_same_mode_refuses_through_admission(self):
        self.assert_no_unique_source(uncovered=False)
