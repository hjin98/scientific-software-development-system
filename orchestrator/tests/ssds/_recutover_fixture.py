"""7b-iv test-local signed /4 composition for rollback then re-cutover; never a production factory.

Every positive trajectory runs through the real lifecycle Admission (signature verification included), the Ledger
Store, the publisher-backed integration, History, Support and Workflow. No ACC, binding, currentness, mode, tenure,
run or pending state is seeded: each carrier is an actual task, result, signed record and integration.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any
from unittest import mock

from ssds.derivation import Support, Workflow
from ssds.derivation.frames import frame_state
from ssds.ledger.read import with_id
from ._fixtures import record
from ._rollback_fixture import Rollback
from ._scenario import attested, content
from ._cutover4_dispatch_fixture import Cutover4DispatchFixture
from .test_lint import item_block
from .test_phase_g_7a_schema import LEGACY, NATIVE


@dataclass(frozen=True)
class Leg:
    """One carrier's actual identities: its enactment (task), transformation, signed record and frame witness."""

    enactment: str
    x: str
    record: dict
    witness: dict | None
    task: Any


class Recut(Rollback):
    """7b-iii's signed rollback composition with further D3 AUTHOR carriers for a second cutover."""

    FOLLOWUPS = ("concurrent", "cut", "again")

    def leg(self, rec, witness):
        return Leg(self.task.envelope["task_id"], self.x, rec, witness, self.task)

    def first(self):
        """e1: status proposal, carrier ``item`` (unchanged bytes), signed c1, frame acceptance j1, review, k1."""
        self.proposal()
        self.prepare()
        rec = self.cutover_record()
        self.cutover(rec)
        j1 = self.acceptance("s1", frame=self.frame())
        self.review()
        leg = self.leg(rec, j1)
        return leg, self.publish_change()

    def carrier(self, item="again", files=None):
        """A new pending carrier: a new task and result (a new enactment), no record yet."""
        self.prepare_candidate(item, files or {"pkg/a.py": "a = 1\n"})
        return self.leg(None, None)

    def record_cutover(self, subject="s1", **delta):
        rec = self.cutover_record(subject=subject, **delta)
        self.cutover(rec)
        return rec

    def stamped_acceptance(self, subject, stamp, *, frame=True, basis=()):
        """An ACCEPTANCE identical in judgment to an earlier one but a distinct record (a distinct ``recorded_at``):
        the same triple and basis would otherwise be REF_DUPLICATE (7b-iii's finding for fresh records)."""
        view = self.frame().view if frame else None
        if view is None:
            s, scope, rev = self.derive().s.subject_triple(subject)
        else:
            scope, rev = view.scope_id(subject), view.rev(subject)
        triple = {"subject": subject, "scope_id": scope, "rev": rev}
        base = record("ACCEPTANCE", target=triple, outcome="PASS", actor=self.human(),
                      basis=[content(subject, rev), *basis],
                      frame={"transformation": self.x} if frame else "ADMITTED")
        verdict = with_id({**{k: v for k, v in base.items() if k != "id"}, "recorded_at": stamp})
        got = self.by_human(*attested(verdict))
        self.assertIn(verdict["id"], got.admitted, got)
        return verdict

    def fresh_import(self, old, stamp):
        """A fresh LEGACY_ACCEPTANCE citing the same evidence as ``old`` (iii-R6/T7), a distinct record."""
        fresh = with_id({**{k: v for k, v in old.items() if k != "id"}, "recorded_at": stamp})
        got = self.by_human(fresh)
        self.assertIn(fresh["id"], got.admitted, got)
        return fresh

    def frame_support(self, x=None):
        s = self.state()
        return Support(frame_state(s.h, s.n, x or self.x, s))

    def integrate(self):
        """The Dispatcher's integrating request through a composed Admission, its decision returned unasserted."""
        return self.composed().admit(self.integrating_request())

    def publish_after_fence(self):
        """``publish_change`` for a history that already holds a fencing absorption: the Dispatcher's integrating
        request where ``integration_due`` says so, ACCEPT, and its own publisher's ref at the admitted commit."""
        from ._fixtures import git
        got = self.submit(self.composed())
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        admitted = self.last().entry["admission"]["admitted_commit"]
        self.assertEqual(self.ref(), admitted)
        git(self.product, "checkout", "-q", "--detach", admitted)
        return self.last().position


@contextmanager
def fixture(cls=Recut):
    f = cls("runTest")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


class NativeRecut(Cutover4DispatchFixture):
    """7b-i's D1/D2 composition (real Dispatcher tasks, revising review, run) with the rollback record and a second
    carrier ``again`` whose item has the subject's own authority. The domain policy instance has no ordinary gates
    (``gates = []``), as 7b-i's integration-only consumer control; gate cells are separate (blocking)."""

    FOLLOWUPS = ("again",)
    GATED = False
    rollback_record = Rollback.rollback_record
    rollback = Rollback.rollback
    fresh_import = Recut.fresh_import
    publish_after_fence = Recut.publish_after_fence

    def setUp(self):
        from . import test_gate_lift_l8i_integration as source
        domain = self.DOMAIN
        slots = '["claims", "unverified_assumptions", "deviations", "o1_content"' + (
            ', "revision_assessments"' if domain in ("D1", "D2") else '') + ']'
        authority = domain in ("D1", "D2", "D3")

        def block(name, *, restoration=False, scope=None):
            return item_block(kind="AUTHOR" if authority else "MIGRATE",
                              extra_item=(f'authority = "{domain}"\n' if authority else '')
                              + ('gates = ["ordinary"]\n' if self.GATED else ''),
                              write_scope='["s1"]', affected='["s1"]', scientific="NOT_APPLIES",
                              o1_verifier='"REVIEW"', secondary="[]", dependencies="{}", slots=slots,
                              objective_ref=f"#{name}").replace('item = "work"', f'item = "{name}"')

        with mock.patch.object(source, "author_block", block):
            super().setUp()
        from dataclasses import replace
        allowed = {"TASK_RESULT", "PLAN_ACCEPTANCE", "NON_AUTHORSHIP_ATTESTATION", "REVIEW", "ACCEPTANCE",
                   "LEGACY_ACCEPTANCE", "GATE_DECISION", "MODE_TRANSITION", "CHALLENGE", "ADJUDICATION",
                   "EQUIVALENCE", "FINDING", "HUMAN_DECISION"}
        self.admission = replace(self.admission, lifecycle_kinds=frozenset({"MODE_TRANSITION", "LEGACY_RELEASE"}),
                                 entry_policy=lambda req: None if all(r["kind"] in allowed for r in req.get("records", ()))
                                 else "scratch composition permits only its qualification records")

    def extra_policy(self):
        text = super().extra_policy() + 'reconstruction_minimum = "OPAQUE"\n'
        text = text.replace('gates = ["ordinary"]', 'gates = []')
        return text + f'\n[legacy_owners]\n"7.2.1" = "{self.human()}"\n'

    def assessed_carrier(self, item, files=None):
        """A D1/D2 carrier's result (with its own revision assessment) admitted before its cutover record."""
        from ssds.content import TreeView
        from .test_gate_lift_l3c import REF
        from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
        files = files or {"pkg/a.py": "a = 1\n"}
        candidate_rev = TreeView(self.trees(self.candidate(files)), self.state().view.structure).rev("s1")
        values = {**AUTHOR_SLOTS, "revision_assessments": [{"subject": "s1", "rev": candidate_rev, "assessment": REF}]}
        self.item = f"plan.work.{item}"
        self.o = next(i.obligation for i in self.w().items.all if i.unit == self.item)
        self.task = self.issue_for(self.o)
        self.result, self.x = self.submission(self.task, files, slots=values)
        got = self.admit(self.signed(self.task, [self.result]))
        self.assertIn(self.result["id"], got.admitted, got)
        self.cand = self.result["target"]["candidate"]
        self.assertTrue(self.frame().exists)
        return self.result

    def assessed_cutover(self, item):
        """7b-i's D1/D2 sequence on ``item``: early result, record, dispatched revising review after the record,
        acceptance standing on it, transformation review. Returns (early result, revising result, acceptance)."""
        from ._scenario import on_record
        early = self.assessed_carrier(item)
        rec = self.cutover_record()
        self.cutover(rec)
        _, issued, _ = self.dispatch()
        revising = self.revising_result(issued)
        got = self.admit(self.signed(issued, [revising]))
        self.assertIn(revising["id"], got.admitted, got)
        accepted = self.acceptance("s1", frame=self.frame(), basis=[on_record(revising["id"], mode="standing")])
        self.review()
        return early, revising, accepted


@contextmanager
def native_fixture(domain, *, gated=False):
    class Signed(NativeRecut):
        DOMAIN = domain
        GATED = gated
        GATES = ("ordinary",) if gated else ()

        def extra_policy(self):
            text = NativeRecut.extra_policy(self)
            return text.replace('gates = []', 'gates = ["ordinary"]') if gated else text
    f = Signed("runTest")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()


def frame_workflow(f, x=None):
    s = f.state()
    return Workflow(Support(frame_state(s.h, s.n, x or f.x, s)))


__all__ = ["LEGACY", "NATIVE", "Leg", "NativeRecut", "Recut", "fixture", "frame_workflow", "native_fixture"]
