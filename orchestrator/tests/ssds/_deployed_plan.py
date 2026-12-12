"""Revision 3h (n5c): the ``PlanLedger``-lineage fixtures under the RR and A21 cells, from a deployed-mode genesis.

``test_gate_lift_l3c.PlanLedger.setUp`` widens ``genesis.SHADOW_MODES`` to ``NATIVE`` around its genesis (l.77). That
family belongs to earlier accepted builds and is not edited here. The RR and A21 cells get their own setup instead:

- ``deployed_genesis()`` replaces ``PlanLedger.setUp``, for one setup call, by that same method with only its
  widening ``with`` line removed (its block dedented). It is compiled from ``PlanLedger.setUp``'s own source against
  ``test_gate_lift_l3c``'s module globals, so the patches its subclasses apply there (``admit_genesis``,
  ``plan_text``) still apply, and any other change to that method reaches these cells too. ``unwidened_source``
  pins that exactly the widening line differs. The setup asserts that ``SHADOW_MODES`` is the deployed tuple when the
  genesis is prepared and that the admitted genesis declares only deployed modes.
- ``DeployedPlan`` (the ``Recut`` family): ``plan.work`` is ``UNGOVERNED`` at genesis and is cut over to ``NATIVE``
  ``/4`` through the real owners by a second plan's item, as catalogue S-39's P2 does (SD-260's mode-only plan
  cutover, an unchanged tree): ``plan.boot``'s ``MIGRATE`` item ``cut`` (write scope empty, affected ``plan.work``),
  accepted by the fixture human; its task's result; the signed ``MODE_TRANSITION`` by the plan cutover holder; the
  frame ``ACCEPTANCE`` (condition 3); a review; the publisher-backed integration. The plan domain's policy table
  (``[domains.plan]``: acceptors, cutover holder, explicit ``OPAQUE`` minimum, as ``_cutover4_integration_fixture``'s
  ``PlanCutover``) is added for that cutover. The boot item stays derived (superseding its acceptance is unbuilt),
  which these cells do not read.
- ``DeployedItemLevel`` (``ItemLevelBuild4``): the same plan cutover, used only by the stop cell
  ``test_rereview_build.ItemLevelNativeStop4``, which pins why the ``REREVIEW``/A20 cells keep the widened family.
"""
import inspect
import textwrap
from contextlib import contextmanager
from unittest import mock

from ssds.admission import genesis
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l3c as l3c
from ._fixtures import commit, git, record
from .test_gate_lift_l8i_integration import AUTHOR_SLOTS
from .test_lint import item_block
from .test_phase_g_7a_schema import NATIVE

DEPLOYED = ("LEGACY", "UNGOVERNED")
#: ``PlanLedger.setUp`` as defined, captured at import (``deployed_genesis`` patches the class attribute).
ORIGINAL = l3c.PlanLedger.__dict__["setUp"]
WIDENING = 'with mock.patch("ssds.admission.genesis.SHADOW_MODES", ("LEGACY", "UNGOVERNED", "NATIVE")):'


def unwidened_source():
    """``PlanLedger.setUp``'s source with its widening ``with`` line removed and its block dedented; and the
    original. Raises unless that line occurs exactly once and governs a non-empty block."""
    original = textwrap.dedent(inspect.getsource(ORIGINAL))
    lines = original.splitlines()
    found = [n for n, line in enumerate(lines) if line.strip() == WIDENING]
    if len(found) != 1:
        raise AssertionError(f"PlanLedger.setUp's widening line occurs {len(found)} times")
    (n,) = found
    indent = len(lines[n]) - len(lines[n].lstrip())
    block = n + 1
    while block < len(lines) and (not lines[block].strip() or len(lines[block]) - len(lines[block].lstrip()) > indent):
        block += 1
    if block == n + 1:
        raise AssertionError("PlanLedger.setUp's widening line governs no block")
    body = [line[4:] if line.strip() else line for line in lines[n + 1:block]]
    return "\n".join(lines[:n] + body + lines[block:]) + "\n", original


def _compile():
    namespace: dict = {}
    exec(compile(unwidened_source()[0], l3c.__file__ + " (unwidened)", "exec"), l3c.__dict__, namespace)
    return namespace["setUp"]


def deployed_plan_ledger_setup(self):
    """``PlanLedger.setUp`` without the widening; pins the deployed genesis."""
    self.assertEqual(genesis.SHADOW_MODES, DEPLOYED, "no widening of the genesis modes is in force")
    prepare = l3c.prepare_genesis
    prepared = []

    def observed(spec, *args, **kwargs):
        self.assertEqual(genesis.SHADOW_MODES, DEPLOYED)
        result = prepare(spec, *args, **kwargs)
        prepared.append({m.get("mode") for m in spec.modes.values()})
        return result
    with mock.patch.object(l3c, "prepare_genesis", observed):
        _compile()(self)
    self.assertEqual(len(prepared), 1)
    self.assertLessEqual(prepared[0], set(DEPLOYED), "the genesis declares only deployed modes")
    self.deployed_genesis = True
    self.genesis_modes = prepared[0]


@contextmanager
def deployed_genesis():
    with mock.patch.object(l3c.PlanLedger, "setUp", deployed_plan_ledger_setup):
        yield


BOOT_UNITS = """
[[unit]]
id = "plan.boot"
kind = "PLAN"
role = "composite"
scope = [{ file = "plans/boot.md" }]

[[unit]]
id = "plan.boot.objective"
part_of = "plan.boot"
subject = false
scope = [{ file = "plans/boot.md", heading = ["Objective"] }]

[[unit]]
id = "plan.boot.cut"
part_of = "plan.boot"
subject = false
scope = [{ file = "plans/boot.md", heading = ["Cut"] }]
"""
BOOT_BLOCK = item_block(kind="MIGRATE", write_scope="[]", affected='["plan.work"]', scientific="NOT_APPLIES",
                        o1_verifier='"REVIEW"', secondary="[]", dependencies="{}",
                        slots='["claims","unverified_assumptions","deviations","o1_content"]',
                        objective_ref="#cut").replace('item = "work"', 'item = "cut"')
BOOT_TEXT = ("# Boot\n\n## Objective\n\nCut the work plan over.\n\n## Cut\n\nCut plan.work over to NATIVE.\n\n"
             "### o1\n\nThe change is independently accepted.\n\n### o2\n\nThe change is reviewed.\n\n"
             f"```ssds-item\n{BOOT_BLOCK}```\n")


class DeployedPlan:
    """Mixin before a ``Recut``-family class: deployed genesis, then ``plan.work`` cut over (see the module)."""

    def setUp(self):
        self.INITIAL = type(self).INITIAL + BOOT_UNITS
        self.EXTRA_FILES = {**type(self).EXTRA_FILES, "plans/boot.md": BOOT_TEXT}
        self.native_plan = dict(type(self).MODES["plan.work"])
        self.MODES = {**type(self).MODES, "plan.work": {"mode": "UNGOVERNED"}}
        with deployed_genesis():
            super().setUp()
        self.cut_plan()

    def extra_policy(self):
        h = self.human()
        return super().extra_policy() + (f'\n[domains.plan]\nacceptors = ["{h}"]\ncutover_holders = ["{h}"]\n'
                                         'reconstruction_minimum = "OPAQUE"\n')

    def cut_plan(self):
        s = self.derive().s
        self.assertEqual(s.mode("plan.work"), "UNGOVERNED")
        objective = {"unit": "plan.boot.objective", "rev": s.view.rev("plan.boot.objective")}
        items = [{"unit": "plan.boot.cut", "rev": s.view.rev("plan.boot.cut")}]
        acceptance = self.plan_acceptance(objective=objective, items=items, units=("plan.boot",))
        got = self.by_human(acceptance)
        self.assertIn(acceptance["id"], got.admitted, got)
        self.item = "plan.boot.cut"
        self.o = next(item.obligation for item in self.w().items.all if item.unit == self.item)
        self.task = self.issue_for(self.o)
        self.branches += 1
        git(self.product, "checkout", "-q", "-b", f"work-{self.branches}")
        self.cand = commit(self.product, "the plan cutover carrier (unchanged tree)")
        git(self.product, "checkout", "-q", "-")
        head = self.head()
        self.x = transformation_id(head, self.cand)
        result = record("TASK_RESULT", target={"task": self.task.envelope["task_id"], "candidate": self.cand,
                                               "base": head, "transformation": self.x},
                        outcome="COMPLETE", frame={"transformation": self.x}, fields={"slots": dict(AUTHOR_SLOTS)})
        self.result = self.bind(with_id(result), self.task)
        got = self.admit(self.signed(self.task, [self.result]))
        self.assertIn(self.result["id"], got.admitted, got)
        conformance = self.w().conformance(self.result["id"])
        self.assertTrue(conformance.clean, conformance.view())
        self.cutover(self.cutover_record(subject="plan.work", **{"from": {"mode": "UNGOVERNED"}}))
        frame = self.frame()
        self.assertTrue(frame.exists, frame.structural.findings)
        self.acceptance("plan.work", frame=frame)
        self.review()
        k = self.publish_change()
        s = self.derive().s
        self.assertEqual((dict(s.mode_spec("plan.work")), s.tenure("plan.work")), (NATIVE, k))
        self.assertEqual(NATIVE, self.native_plan, "the class's own plan.work mode")
        for name in ("item", "o", "task", "result", "x", "cand"):
            delattr(self, name)


def boot_slots(f):
    """The boot item's result slots: ``AUTHOR_SLOTS``, and on a memory-bearing composition (``MemoryLedger``) the PEM
    slots it requires, stated unavailable as that family's own results state them."""
    from .test_gate_lift_l3d import NONE, MemoryLedger
    return {**AUTHOR_SLOTS, **({"closeout_learning": NONE, "pem_activation": NONE}
                               if isinstance(f, MemoryLedger) else {})}


def carry_plan_cutover(f, governed):
    """The boot plan's mode-only cutover of ``plan.work`` on a bare ``PlanLedger`` composition (no carrier helpers):
    accept ``plan.boot``; its item's task result on an unchanged tree; the signed ``MODE_TRANSITION``; the frame
    ``ACCEPTANCE``; a review; the publisher-backed integration. The boot item stays derived."""
    from dataclasses import replace
    from ssds.admission.engine import Admission
    from ssds.admission.publish import Publisher
    from ssds.content import ancestry
    from ssds.content.git import commit_parents
    from ssds.derivation.frames import frame_of, transformation_of
    from ssds.dispatcher.requests import integration_due, integration_request
    from ssds.derivation import Workflow
    from ._fixtures import sshsig
    from ._scenario import attested, content
    from .test_phase_g_7a_schema import fields

    s = f.derive().s
    f.assertEqual(s.mode("plan.work"), "UNGOVERNED")
    objective = {"unit": "plan.boot.objective", "rev": s.view.rev("plan.boot.objective")}
    items = [{"unit": "plan.boot.cut", "rev": s.view.rev("plan.boot.cut")}]
    boot = f.plan_acceptance(objective=objective, items=items, units=("plan.boot",))
    got = f.by_human(boot)
    f.assertIn(boot["id"], got.admitted, got)
    o = next(item.obligation for item in f.w().items.all if item.unit == "plan.boot.cut")
    task = f.issue_for(o)
    f.branches += 1
    git(f.product, "checkout", "-q", "-b", f"boot-{f.branches}")
    cand = commit(f.product, "the plan cutover carrier (unchanged tree)")
    git(f.product, "checkout", "-q", "-")
    head = f.head()
    x = transformation_id(head, cand)
    result = record("TASK_RESULT", target={"task": task.envelope["task_id"], "candidate": cand, "base": head,
                                           "transformation": x},
                    outcome="COMPLETE", frame={"transformation": x}, fields={"slots": boot_slots(f)})
    result = f.bind(with_id(result), task)
    got = f.admit(f.signed(task, [result]))
    f.assertIn(result["id"], got.admitted, got)
    w = Workflow(f.derive())
    conformance = w.conformance(result["id"])
    f.assertTrue(conformance.clean, conformance.view())
    before = f.admission
    f.admission = replace(before, lifecycle_kinds=before.lifecycle_kinds | {"MODE_TRANSITION"})
    rec = record("MODE_TRANSITION", target=None, actor=f.human(), frame={"transformation": x},
                 fields=fields(subject="plan.work", **{"from": {"mode": "UNGOVERNED"}}))
    rec = with_id({**rec, "ruleset": dict(f.derive().s.h.ruleset(len(f.entries()) - 1))})
    f.admission.admit_lifecycle(rec, sshsig(f.private, f.admission.lifecycle_message(rec)), f.head())
    f.admission = before
    state = f.derive().s
    frame = frame_of(state, transformation_of(state, x))
    f.assertTrue(frame.exists, frame.structural.findings)
    triple = {"subject": "plan.work", "scope_id": frame.view.scope_id("plan.work"), "rev": frame.view.rev("plan.work")}
    j = record("ACCEPTANCE", target=triple, outcome="PASS", actor=f.human(),
               basis=[content("plan.work", triple["rev"])],
               frame={"transformation": x})
    got = f.by_human(*attested(j))
    f.assertIn(j["id"], got.admitted, got)
    basis = [content("plan.boot.cut", state.view.rev("plan.boot.cut"))] + [
        content(u, frame.candidate_rev(u)) for u in sorted(frame.changed) if frame.candidate_rev(u) is not None]
    # Manual §16.11 (g), template 5: a passing review carries the uncertainty the result states (none where the
    # composition has no PEM reader, as in the Recut family).
    uncertainty = conformance.uncertainty
    review = record("REVIEW", target={"transformation": x}, outcome="PASS", actor=f.human(),
                    frame={"transformation": x}, basis=basis,
                    fields={"memory_uncertainty": {"obligation": uncertainty[0], "cause": uncertainty[1]}}
                    if uncertainty is not None else {})
    got = f.by_human(*attested(review))
    f.assertIn(review["id"], got.admitted, got)
    ledger = f.home.ledger_repository("demo")
    ref = "refs/heads/integration"
    head = f.head()
    git(f.product, "update-ref", ref, head)
    composed = Admission(f.home, "demo", f.trees, ancestry=ancestry(ledger), parents=commit_parents(f.product),
                         publisher=Publisher(f.product, ref, governed_product=governed, clock=lambda: 0.0))
    due = integration_due(Workflow(f.derive()), x)
    f.assertTrue(due.due, due)
    got = composed.admit(integration_request(task, cand, len(f.entries()) - 1, head))
    f.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
    entry = f.entries()[-1]
    admitted = entry.entry["admission"]["admitted_commit"]
    git(f.product, "checkout", "-q", "--detach", admitted)
    s = f.derive().s
    f.assertEqual((dict(s.mode_spec("plan.work")), s.tenure("plan.work")), (NATIVE, entry.position))


class DeployedItemLevel:
    """Mixin before an ``ItemLevelBuild4``-family class, for the stop cell ``ItemLevelNativeStop4`` only: a
    deployed-mode genesis (every ``NATIVE`` premise mode ``UNGOVERNED`` there), and ``plan.work`` cut over to ``NATIVE``
    ``/4`` by the boot plan inside ``PlanLedger``'s setup, before the family accepts ``plan.work``. The family's own
    setups past ``MemoryLedger`` are not run: they read the item set as one item (``test_gate_lift_l8b`` l.104,
    ``(item,) = self.w().items.all``), which the boot carrier's item, still derived, refutes."""

    @contextmanager
    def deployed(self):
        from ._fixtures import init_repo
        self.EXTRA_UNITS = type(self).EXTRA_UNITS + BOOT_UNITS
        self.EXTRA_FILES = {**type(self).EXTRA_FILES, "plans/boot.md": BOOT_TEXT}
        self.native_modes = dict(type(self).MODES)
        self.MODES = {s: ({"mode": "UNGOVERNED"} if m.get("mode") == "NATIVE" else m)
                      for s, m in type(self).MODES.items()}

        def setup(f):
            deployed_plan_ledger_setup(f)
            carry_plan_cutover(f, init_repo(f.root / "governed-boot"))
        with mock.patch.object(l3c.PlanLedger, "setUp", setup):
            yield

    def extra_policy(self):
        h = self.human()
        text = super().extra_policy()
        held = f'acceptors = ["{h}"]\ncutover_holders = ["{h}"]\nreconstruction_minimum = "OPAQUE"\n'
        if "[domains.plan]\n" not in text:
            return text + "[domains.plan]\n" + held
        return text.replace("[domains.plan]\n", "[domains.plan]\n" + held)

    def item_obligation(self):
        """``MemoryLedger``'s single-item reading (``test_gate_lift_l3c`` l.119-120), kept for ``plan.work``."""
        (item,) = [i for i in self.w().items.all if i.plan == "plan.work"]
        return item.obligation
