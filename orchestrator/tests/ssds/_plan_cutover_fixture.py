"""7b-i-R13 test-local signed /4 compositions for a plan's mode-only cutover (SD-260; SD-273, C77 option B).

Each is a real signed composition: real lifecycle Admission (signatures verified), real integrating Admission,
publisher, History, Support and Workflow. Nothing is seeded; never a production factory.
"""
from contextlib import contextmanager
from unittest import mock

from ssds.admission.engine import integration_codes
from ssds.derivation import Support
from ssds.derivation.writescope import cutover_authorized
from ._cutover4_integration_fixture import PlanCutover
from ._fixtures import record
from ._scenario import attested, content
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
from .test_lint import item_block
from .test_phase_g_7a_schema import LEGACY

PLAN_UNITS = {"plan.work", "plan.work.item", "plan.work.objective"}
MANIFEST = ".ssds/manifest.toml"
PLAN_FILE = "plans/work.md"
SECOND = '''
    [[unit]]
    id = "plan.b"
    kind = "PLAN"
    role = "composite"
    scope = [{ file = "plans/b.md" }]
    [[unit]]
    id = "plan.b.objective"
    part_of = "plan.b"
    subject = false
    scope = [{ file = "plans/b.md", heading = ["Objective"] }]
    [[unit]]
    id = "plan.b.note"
    part_of = "plan.b"
    subject = false
    scope = [{ file = "plans/b.md", heading = ["Note"] }]
'''
B_TEXT = "# B\n\n## Objective\n\nA second plan.\n\n## Note\n\nA movable note.\n"


def migrate_block(write_scope="[]", affected='["plan.work"]', name="work"):
    block = item_block(kind="MIGRATE", write_scope=write_scope, affected=affected, scientific="NOT_APPLIES",
                       o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                       slots='["claims","unverified_assumptions","deviations","o1_content"]',
                       **({"objective_ref": f"#{name}"} if name != "work" else {}))
    return block.replace('item = "work"', f'item = "{name}"')


class PlanCut(PlanCutover):
    """PlanCutover's stopped-probe form (empty scope, unchanged tree, MIGRATE naming plan.work), with helpers."""

    def snapshot(self, subject="plan.work"):
        s = self.state()
        return s.mode_spec(subject), s.tenure(subject), self.ref(), self.head()

    def codes(self):
        return integration_codes(self.cand, Support(self.state()), self.task.binding(self.integrating_request()))

    def authorized(self):
        return cutover_authorized(self.frame())

    def submit_files(self, files, item="item"):
        """A result whose candidate writes ``files`` (no conformance premise: negatives write outside the scope)."""
        self.item = f"plan.work.{item}"
        self.o = next(i.obligation for i in self.w().items.all if i.unit == self.item)
        self.task = self.issue_for(self.o)
        self.result, self.x = self.submission(self.task, files, slots=AUTHOR_SLOTS)
        got = self.admit(self.signed(self.task, [self.result]))
        self.assertIn(self.result["id"], got.admitted, got)
        self.cand = self.result["target"]["candidate"]
        return self.frame()

    def text(self, path):
        return (self.product / path).read_text()

    def edited(self, path, before, after):
        text = self.text(path)
        self.assertIn(before, text)
        return {path: text.replace(before, after, 1)}

    def frame_acceptance(self, subject="plan.work", stamp=None):
        """A human's prospective ACCEPTANCE on the exact frame triple, and its request's decision (not asserted)."""
        from ssds.ledger.read import with_id
        frame = self.frame()
        rev = frame.view.rev(subject)
        verdict = record("ACCEPTANCE", target={"subject": subject, "scope_id": frame.view.scope_id(subject), "rev": rev},
                         outcome="PASS", actor=self.human(), basis=[content(subject, rev)],
                         frame={"transformation": self.x})
        if stamp is not None:
            verdict = with_id({**{k: v for k, v in verdict.items() if k != "id"}, "recorded_at": stamp})
        return verdict, self.by_human(*attested(verdict))

    def plan_equivalence(self, subject="plan.work"):
        """Condition 2 for a changed plan (an exact MIGRATION equivalence), so a negative isolates the scope codes."""
        frame = self.frame()
        return self.equivalence(target={"unit": subject, "from": frame.head_view.rev(subject),
                                        "to": frame.view.rev(subject), "class": "MIGRATION"})

    def attempt(self):
        """The integrating request through a composed Admission; returns (decision, prior snapshot)."""
        admission = self.composed()
        prior = self.snapshot()
        got = admission.admit(self.integrating_request())
        return got, prior


class D4Beside(PlanCut):
    """P5: an in-scope ordinary D4 write beside the plan's mode effect (s1 is D4 here)."""
    INITIAL = PlanCut.INITIAL.replace('kind = "D3"', 'kind = "D4"')
    BLOCK = migrate_block(write_scope='["s1"]', affected='["plan.work","s1"]')


class Rebased(D4Beside):
    """P3: a changed-bytes plan carrier (D4Beside's) and an ordinary AUTHOR D3 item ``concurrent`` whose integration
    moves the head, so the plan carrier integrates as a clean rebase ``Y`` of ``X`` (an unchanged-tree carrier would
    integrate as ``X`` itself on the empty branch, I5)."""
    FOLLOWUPS = ("concurrent",)


class TwoPlans(PlanCut):
    """N5/P4: a second LEGACY plan ``plan.b`` (no items), cut over only by its own record."""
    INITIAL = PlanCut.INITIAL + SECOND
    EXTRA_FILES = {**PlanCut.EXTRA_FILES, "plans/b.md": B_TEXT}
    MODES = {**PlanCut.MODES, "plan.b": LEGACY}
    BLOCK = migrate_block(affected='["plan.work","plan.b"]')


class Overtaken(PlanCut):
    """N9: a second MIGRATE item ``concurrent`` naming plan.work, for a second carrier of the same plan."""
    FOLLOWUPS = ("concurrent",)

    def setUp(self):
        from . import test_gate_lift_l8i_integration as source

        def block(name, *, restoration=False, scope=None):
            return migrate_block(name=name)
        with mock.patch.object(source, "author_block", block):
            super().setUp()


class Earlier(PlanCut):
    """N10: the same plan carrier on an earlier system (``SYSTEM`` set per subclass)."""
    SYSTEM = "ssds-rules/3"


class NoAcceptors(PlanCut):
    """SD-273 (F1b): no ``[domains.plan] acceptors`` key: no one is designated."""

    def extra_policy(self):
        return super().extra_policy().replace(f'acceptors=["{self.human()}"]\n', '', 1)


class EarlierNoAcceptors(NoAcceptors):
    """N10 with F1b's policy: an earlier system (``SYSTEM`` set per subclass) and no plan acceptors key."""
    SYSTEM = "ssds-rules/3"


class AgentAcceptors(PlanCut):
    """SD-273: an explicit list naming the agent class."""

    def extra_policy(self):
        return super().extra_policy().replace(f'acceptors=["{self.human()}"]', 'acceptors=["class:AGENT"]', 1)


class OtherAcceptor(PlanCut):
    """SD-273: an explicit list naming someone other than the fixture's human."""

    def extra_policy(self):
        return super().extra_policy().replace(f'acceptors=["{self.human()}"]', 'acceptors=["human:SHA256:other"]', 1)


@contextmanager
def plan_fixture(cls=PlanCut):
    f = cls("runTest")
    try:
        f.setUp()
        yield f
    finally:
        f.doCleanups()
