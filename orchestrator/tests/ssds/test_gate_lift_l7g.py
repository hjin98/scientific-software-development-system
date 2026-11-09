"""Gate-lift plan §4.9, L7g: the §5.10 veto owner's plan-acceptance reach and relief (readings R130-R133; SD-184,
SD-185; catalogue §5.10 (b)'s ``PLAN_ACCEPTANCE`` row, (d) route 3 and its formula, (f), §13.4).

The scenarios run the real derivation owner (``Judgments``, ``Workflow``) over scenario ledgers: a plan ``plan.work``
whose items are ``plan.work.item`` and ``plan.work.copy`` (a second file, so its part can hold byte-identical item
prose), and a second plan ``plan.other`` holding a copy of the item. A rejection reaches by the content meet (R130):
byte-identical item prose, with the Objective spans its ``ref``s name, and equal values of every field ``⊑`` holds fixed,
the ``item`` key excepted. Relief is on the exact judged revisions, by the rejecter or the owner, from a later position
only (R131, SD-185). ``REFUSED`` follows §5.10 (f) (R132). The end-to-end coordination is ``test_gate_lift_l7h``.
Expected values come from the texts each test cites, never from the code under test or the design models.
"""

from __future__ import annotations

import json
import unittest

from ssds.derivation import Workflow

from ._scenario import HUMAN, HUMAN_B, OWNER, Scenario, attested, content, judgment, submit
from .test_gate_lift_l3c import PLAIN
from .test_lint import FILES, RUNNERS, item_block

#: the owner of the plan domain, and the humans who may judge it (§5.10 (a) "Owner"; §10.3)
POLICY = (f'schema = 1\n[domains.plan]\nowner = "{OWNER}"\nadjudicators = ["{OWNER}"]\n'
          f'humans = ["{HUMAN}", "{HUMAN_B}", "{OWNER}"]\n' + RUNNERS)
MANIFEST = '''
    [[unit]]
    id = "plan.work"
    kind = "PLAN"
    role = "composite"
    scope = [{ file = "plans/work.md" }, { file = "plans/copy.md" }]
    [[unit]]
    id = "plan.work.objective"
    part_of = "plan.work"
    subject = false
    scope = [{ file = "plans/work.md", heading = ["Objective"] }]
    [[unit]]
    id = "plan.work.item"
    part_of = "plan.work"
    subject = false
    scope = [{ file = "plans/work.md", heading = ["Item"] }]
    [[unit]]
    id = "plan.work.copy"
    part_of = "plan.work"
    subject = false
    scope = [{ file = "plans/copy.md", heading = ["Item"] }]
    [[unit]]
    id = "plan.other"
    kind = "PLAN"
    role = "composite"
    scope = [{ file = "plans/other.md" }]
    [[unit]]
    id = "plan.other.objective"
    part_of = "plan.other"
    subject = false
    scope = [{ file = "plans/other.md", heading = ["Objective"] }]
    [[unit]]
    id = "plan.other.item"
    part_of = "plan.other"
    subject = false
    scope = [{ file = "plans/other.md", heading = ["Item"] }]
    [[unit]]
    id = "src"
    kind = "D4"
    scope = [{ prefix = "src/" }]
    [[unit]]
    id = "numerics"
    kind = "D2"
    scope = [{ path = "numerics.md" }]
    [[unit]]
    id = "design"
    kind = "D3"
    scope = [{ path = "design.md" }]
    [[unit]]
    id = "tests.conv"
    kind = "EVIDENCE_SPEC"
    scope = [{ path = "specs/conv.toml" }, { path = "specs/conv.ssds-spec.toml" }]
    [[unit]]
    id = "records"
    kind = "EVIDENCE_RECORD"
    scope = [{ path = "records.md" }]
'''
ITEMS = {"plan.work": ("plan.work.copy", "plan.work.item"), "plan.other": ("plan.other.item",)}
PROSE = "Make the solver adaptive.\n"
OBJECTIVE = "Adaptive solver.\n"
#: the span the item's ``objective`` ref names in the Objective (``#aim``; §13.2), which §13.4 counts as item prose
AIM_TEXT = "Converge in fewer steps.\n"
#: an item whose ``objective`` ref names that Objective span
AIM = item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', o1_verifier='"REVIEW"',
                 secondary="[]", dependencies="{}", objective_ref="#aim")
#: an item part that does not parse (an ``ItemFailure``): unresolvable, so it reaches by its exact revision only
BROKEN = 'item = "work"\nkind = [\n'


def item(block: str = PLAIN, prose: str = PROSE) -> str:
    """An item part, the same bytes wherever it is written (``test_lint.plan_text``'s item section)."""

    return (f"## Item\n\n{prose}\n### o1\n\nThe convergence evidence passes.\n\n### o2\n\nThe change is reviewed.\n\n"
            f"```ssds-item\n{block}```\n")


def plan(block: str = PLAIN, prose: str = PROSE, objective: str = OBJECTIVE, title: str = "# Work") -> str:
    return f"{title}\n\n## Objective\n\n{objective}\n" + item(block, prose)


def copy(block: str = PLAIN, prose: str = PROSE) -> str:
    return "# Copy\n\n" + item(block, prose)


def aimed(intro: str = OBJECTIVE, aim: str = AIM_TEXT) -> str:
    """An Objective whose ``### Aim`` span the ``AIM`` item's ``objective`` ref names, after an unreferenced intro."""

    return f"{intro}\n### Aim\n\n{aim}"


def with_contract(extra: str, block: str = PLAIN) -> str:
    """``block`` with ``extra`` in its ``[contract]`` table (``test_lint.item_block``'s ``extra_contract`` place)."""

    return block.replace("budget = 3\n", f"budget = 3\n{extra}\n")


class Plans(unittest.TestCase):
    """A scenario ledger over the two plans; judgments recorded as humans record them (attested)."""

    def ledger(self, work: str | None = None, copied: str | None = None, other: str | None = None) -> Scenario:
        self.sc = Scenario(MANIFEST, {**FILES, "plans/work.md": work or plan(), "plans/copy.md": copied or copy(),
                                      "plans/other.md": other or plan(title="# Other")}, policy=POLICY)
        return self.sc

    def judged(self, actor: str, outcome: str, subject: str = "plan.work") -> dict:
        """A ``PLAN_ACCEPTANCE`` of ``subject``'s whole target at the head (C6's shape), not yet admitted."""

        sc, objective = self.sc, f"{subject}.objective"
        # canonical key order, as a record read from the ledger has it (``Workflow._on_target`` compares JSON text)
        fields = json.loads(json.dumps({"objective": {"unit": objective, "rev": sc.rev(objective)},
                                        "items": [{"unit": u, "rev": sc.rev(u)} for u in ITEMS[subject]]},
                                       sort_keys=True))
        basis = [content(objective, sc.rev(objective))] + [content(u, sc.rev(u), "PLAN_CONTROL") for u in ITEMS[subject]]
        return judgment("PLAN_ACCEPTANCE", {"units": [subject]}, outcome, actor=actor, basis=basis, fields=fields)

    def judge(self, actor: str, outcome: str, subject: str = "plan.work") -> dict:
        record = self.judged(actor, outcome, subject)
        self.sc.admit(*attested(record))
        return record

    def w(self) -> Workflow:
        return Workflow(self.sc.derive())

    def absorb(self, work: str | None = None, copied: str | None = None, other: str | None = None) -> None:
        files = {"plans/work.md": work, "plans/copy.md": copied, "plans/other.md": other}
        self.sc.absorb({path: text for path, text in files.items() if text is not None})

    def reached(self, rejection: dict, acceptance: dict, w: Workflow | None = None) -> list[str]:
        """The items of ``acceptance`` the rejection's reach holds, each asked alone under the acceptance's Objective
        revision (``reaches_target``, the reach a brief's carried objections follow, §16.5)."""

        w = w or self.w()
        objective = acceptance["fields"]["objective"]
        return [i["unit"] for i in acceptance["fields"]["items"]
                if w.d.j.reaches_target(rejection["id"], "PLAN_ACCEPTANCE", {"objective": objective, "items": [i]})]

    @staticmethod
    def accept_of(w: Workflow, subject: str = "plan.work") -> list:
        return [o for o in w.of_kind("PLAN_ACCEPT") if o.plan == subject]

    @staticmethod
    def coordinations(w: Workflow, subject: str = "plan.work") -> list:
        return [o for o in w.of_kind("COORDINATE") if o.plan == subject and "rejection" in o.target]


# -- R130: reach is the content meet ------------------------------------------------------------------------------------


class Reach(Plans):
    """R130 (§5.10 (b)'s ``PLAN_ACCEPTANCE`` row, §13.4; Codex K5; SD-184): "a rejection naming item revision ``r*``
    reaches an acceptance or target naming ``r`` exactly when the two have a common tightening: byte-identical item
    prose and equal values of every field ``⊑`` holds fixed, the ``item`` key excepted. It is read across items and
    plans"."""

    def test_an_exact_copy_in_another_item_and_in_another_plan(self) -> None:
        """The row: "a rejection of ``r*`` reaches every acceptance naming an item revision, in any item or plan, with
        the same prose and fixed fields" (SD-32, SD-33). A rejection recorded in ``plan.other`` reaches both items of
        ``plan.work``'s acceptance, and vetoes it."""

        self.ledger()
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        rejected = self.judge(HUMAN, "REJECTED", "plan.other")
        w = self.w()
        self.assertEqual(self.reached(rejected, accepted, w), ["plan.work.copy", "plan.work.item"])
        self.assertTrue(w.d.j.same(rejected["id"], accepted["id"]))
        self.assertTrue(w.d.j.vetoed(accepted["id"]))
        self.assertIsNone(w.covered("plan.work.item"))

    def test_a_copy_differing_only_in_its_item_key_is_reached(self) -> None:
        """The row: "the ``item`` key excepted because it names the item rather than what was judged"."""

        self.ledger(copied=copy(PLAIN.replace('item = "work"', 'item = "copy"')))
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        rejected = self.judge(HUMAN, "REJECTED", "plan.other")
        self.assertEqual(self.reached(rejected, accepted), ["plan.work.copy", "plan.work.item"])

    def test_a_prose_change_and_a_fixed_field_change_are_not_reached(self) -> None:
        """§13.4: a common tightening needs "byte-identical" item prose and the same value of every fixed field; a
        verifier is fixed (an R2 change). After either change to ``plan.work.item``, a rejection of its earlier
        revision reaches only the unchanged copy, in the same item unit's plan, and in another plan not at all."""

        fixed = PLAIN.replace('statement = { ref = "#o2" }\nverifier = "REVIEW"',
                              'statement = { ref = "#o2" }\nverifier = { evidence = "tests.conv", runner = "ci" }')
        self.assertNotEqual(fixed, PLAIN, "the fixture changes o2's verifier")
        for label, changed in (("prose", plan(prose="Make the solver adaptive, again.\n")), ("a fixed field", plan(fixed))):
            with self.subTest(label):
                self.ledger()
                rejected = self.judge(HUMAN, "REJECTED")
                self.absorb(work=changed)
                accepted = self.judge(HUMAN_B, "ACCEPTED")
                self.assertEqual(self.reached(rejected, accepted), ["plan.work.copy"])
                self.ledger(other=changed.replace("# Work", "# Other"))
                accepted = self.judge(HUMAN_B, "ACCEPTED", "plan.other")
                rejected = self.judge(HUMAN, "REJECTED")
                w = self.w()
                self.assertFalse(w.d.j.same(rejected["id"], accepted["id"]))
                self.assertFalse(w.d.j.vetoed(accepted["id"]))

    def test_a_terms_only_difference_is_not_reached(self) -> None:
        """R130: the key holds the contract's memory ``terms``, which ``tightens`` holds fixed (S-10 item 7: "any
        ``terms`` change is R2"), unlike ``work_key``."""

        solver = with_contract('memory = { terms = ["solver"] }')
        self.ledger(work=plan(solver), copied=copy(solver), other=plan(solver, title="# Other"))
        rejected = self.judge(HUMAN, "REJECTED")
        self.absorb(work=plan(with_contract('memory = { terms = ["mesh"] }')))
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        self.assertEqual(self.reached(rejected, accepted), ["plan.work.copy"], "the item's terms changed, the copy's not")
        other = self.judge(HUMAN_B, "ACCEPTED", "plan.other")
        self.assertEqual(self.reached(rejected, other), ["plan.other.item"], "the same terms elsewhere: reached")

    def test_memory_bindings_meet_when_compatible(self) -> None:
        """SD-186 (stakeholder record item 117, replacing revision 120's reading): "memory bindings that are compatible,
        meaning the same form, or either empty", "a pairwise check, not an equality key". With the same prose, fixed
        fields and terms, ``()`` meets ``[PEM]`` and ``[DS-001]``, ``[DS-001]`` meets ``[DS-001, FF-001]``, and
        ``[PEM]`` and ``[DS-001]`` have no common tightening (a mixed binding is outside the grammar), so they do not
        meet; each pair in both directions."""

        bindings = {"none": 'memory = { terms = ["solver"] }', "pem": 'memory = { bind = ["PEM"], terms = ["solver"] }',
                    "entry": 'memory = { bind = ["DS-001"], terms = ["solver"] }',
                    "entries": 'memory = { bind = ["DS-001", "FF-001"], terms = ["solver"] }'}
        pairs = {("none", "pem"): True, ("none", "entry"): True, ("entry", "entries"): True, ("pem", "entry"): False,
                 ("pem", "entries"): False}
        for (x, y), meets in pairs.items():
            for a, b in ((x, y), (y, x)):
                with self.subTest(rejected=a, accepted=b):
                    self.ledger(work=plan(with_contract(bindings[b])), copied=copy(with_contract(bindings[b])),
                                other=plan(with_contract(bindings[a]), title="# Other"))
                    accepted = self.judge(HUMAN_B, "ACCEPTED")
                    rejected = self.judge(HUMAN, "REJECTED", "plan.other")
                    w = self.w()
                    self.assertEqual(w.d.j.vetoed(accepted["id"]), meets)
                    self.assertEqual(self.reached(rejected, accepted, w),
                                     ["plan.work.copy", "plan.work.item"] if meets else [])

    def test_a_tightening_and_a_loosening_are_reached(self) -> None:
        """The row: a rejection of ``r*`` "denies ``r*`` and every tighter revision", and an acceptance of ``r`` claims
        every revision tighter than ``r``; they contradict when they have a common tightening, so a tighter and a
        looser revision are both reached (a budget is tightenable, §13.4)."""

        tight = PLAIN.replace("budget = 3", "budget = 2")
        cases = {"an acceptance of a tighter revision": (plan(tight), plan(title="# Other")),
                 "an acceptance of a looser revision": (plan(), plan(tight, title="# Other"))}
        for label, (work, other) in cases.items():
            with self.subTest(label):
                self.ledger(work=work, copied=copy(), other=other)
                accepted = self.judge(HUMAN_B, "ACCEPTED")
                rejected = self.judge(HUMAN, "REJECTED", "plan.other")
                self.assertIn("plan.work.item", self.reached(rejected, accepted))

    def test_a_negative_reach(self) -> None:
        """Codex K5 (same-family N3): after an R2 prose change the rejected revision's reach does not hold the new
        revision; a peer's acceptance of it is unvetoed and covers the item."""

        self.ledger()
        self.judge(HUMAN_B, "ACCEPTED")
        rejected = self.judge(HUMAN, "REJECTED")
        self.absorb(work=plan(prose="Make the solver adaptive, again.\n"))
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        w = self.w()
        self.assertEqual(self.reached(rejected, accepted, w), ["plan.work.copy"], "the unchanged copy is reached")
        self.absorb(copied=copy(prose="Make the solver adaptive, again.\n"))
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        w = self.w()
        self.assertEqual(self.reached(rejected, accepted, w), [])
        self.assertFalse(w.d.j.vetoed(accepted["id"]))
        self.assertIsNotNone(w.covered("plan.work.item"))

    def test_new_wait(self) -> None:
        """Codex's ``test_new_wait`` (K5): another human accepts; a human rejects; an absorption changes the item's
        prose (R2), keeping its unit. The unanswered ``PLAN_ACCEPT`` is ``READY``: "changed prose is outside the
        rejected target's reach", so nothing waits on the rejection and no coordination is derived (R137)."""

        self.ledger()
        self.judge(HUMAN_B, "ACCEPTED")
        self.judge(HUMAN, "REJECTED")
        changed = "Make the solver adaptive, again.\n"
        self.absorb(work=plan(prose=changed), copied=copy(prose=changed))
        w = self.w()
        (o,) = self.accept_of(w)
        self.assertIsNone(w.answer(o))
        self.assertEqual(w.readiness(o).state, "READY", w.readiness(o))
        self.assertEqual(self.coordinations(w), [])

    def test_an_unresolvable_revision_reaches_its_exact_revision_only(self) -> None:
        """R130 (same-family N1): "An unresolvable revision reaches by its exact ``(unit, rev)`` only. That narrows the
        reach, and it is harmless only because an unparseable item is never issuable. The test pins it." A rejection of
        an unparseable revision reaches an acceptance of that revision, not one of another unparseable revision of the
        same unit, nor a byte-identical unparseable copy elsewhere."""

        self.ledger(work=plan(BROKEN), other=plan(BROKEN, title="# Other"))
        rejected = self.judge(HUMAN, "REJECTED")
        same = self.judge(HUMAN_B, "ACCEPTED")
        elsewhere = self.judge(HUMAN_B, "ACCEPTED", "plan.other")
        self.absorb(work=plan(BROKEN + "x = [\n"))
        later = self.judge(HUMAN_B, "ACCEPTED")
        w = self.w()
        self.assertEqual(self.reached(rejected, same, w), ["plan.work.copy", "plan.work.item"])
        self.assertEqual(self.reached(rejected, elsewhere, w), [])
        self.assertEqual(self.reached(rejected, later, w), ["plan.work.copy"], "the copy still parses and is unchanged")


#: an item whose ``o1`` and ``o2`` statements each name an Objective span (``#requirement``, ``#review``), so that the
#: order of its obligations would order its referenced spans if they were read by position
REQUIRING = PLAIN.replace('statement = { ref = "#o1" }', 'statement = { ref = "#requirement" }').replace(
    'statement = { ref = "#o2" }', 'statement = { ref = "#review" }')
REQUIREMENT = OBJECTIVE + "\n### Requirement\n\nThe records are complete.\n\n### Review\n\nThe change is reviewed.\n"


def reordered(block: str) -> str:
    """``block`` with its two ``[[contract.obligations]]`` tables swapped: the same obligation set (§13.4)."""

    prefix, one, two = block.split("[[contract.obligations]]")
    two, tail = two.split("[contract.expectations]")
    return prefix + "[[contract.obligations]]" + two + "[[contract.obligations]]" + one + "[contract.expectations]" + tail


class ReferencedSpans(Plans):
    """R130 (Codex M2, M5; same-family B4): the key holds "the bytes of every Objective span its ``ref``s name, read
    at the judgment's or target's Objective revision. §13.4 counts that span as item prose"; "The key is cached per
    ``(unit, rev, objective revision)``"."""

    def aimed(self, other_aim: str = AIM_TEXT) -> None:
        """Both plans' items name their Objective's ``### Aim`` span; the Objectives' unreferenced intros differ."""

        self.ledger(work=plan(AIM, objective=aimed()), copied=copy(AIM),
                    other=plan(AIM, objective=aimed("Another solver.\n", other_aim), title="# Other"))

    def test_two_plans_with_identical_item_bytes_meet_only_on_the_same_referenced_span(self) -> None:
        """M2: identical item bytes under different referenced Objective content do not meet; the same referenced span
        under an otherwise different Objective does."""

        for other_aim, expected in ((AIM_TEXT, ["plan.work.copy", "plan.work.item"]),
                                    ("Use fewer mesh points.\n", [])):
            with self.subTest(other_aim=other_aim):
                self.aimed(other_aim)
                accepted = self.judge(HUMAN_B, "ACCEPTED")
                rejected = self.judge(HUMAN, "REJECTED", "plan.other")
                w = self.w()
                self.assertEqual(w.d.j.same(rejected["id"], accepted["id"]), bool(expected))
                self.assertEqual(self.reached(rejected, accepted, w), expected)

    def test_one_item_revision_under_two_objective_revisions_in_both_orders(self) -> None:
        """M5, B4: one item revision judged under two Objective revisions whose referenced span differs gets two keys,
        whichever is looked up first in one derivation."""

        self.aimed()
        rejected = self.judge(HUMAN, "REJECTED")
        rev = self.sc.rev("plan.work.item")
        self.absorb(work=plan(AIM, objective=aimed(aim="Converge in fewer, larger steps.\n")))
        self.assertEqual(self.sc.rev("plan.work.item"), rev, "the item revision is unchanged")
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        self.assertEqual(rejected["fields"]["items"], accepted["fields"]["items"], "the same item revisions")
        for order in ((rejected, accepted), (accepted, rejected)):
            with self.subTest(first=order[0]["outcome"]):
                w = self.w()
                plans = w.s.plans
                if order[0] is rejected:
                    self.assertFalse(w.d.j.same(rejected["id"], accepted["id"]))
                    self.assertFalse(w.d.j.vetoed(accepted["id"]))
                    self.assertEqual(self.reached(rejected, accepted, w), [])
                keys = [plans.meet_key("plan.work.item", rev, r["fields"]["objective"]) for r in order]
                self.assertNotEqual(keys[0], keys[1])
                self.assertFalse(w.d.j.same(rejected["id"], accepted["id"]))
                again = [plans.meet_key("plan.work.item", rev, r["fields"]["objective"]) for r in order]
                self.assertEqual(keys, again)

    def test_an_objective_change_outside_the_referenced_span_keeps_the_reach(self) -> None:
        """§13.4 counts only the referenced span as item prose: the rest of the Objective is not in the key, and the
        row's "under any objective revision" holds."""

        self.aimed()
        rejected = self.judge(HUMAN, "REJECTED")
        self.absorb(work=plan(AIM, objective=aimed("An adaptive solver.\n")))
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        self.assertNotEqual(rejected["fields"]["objective"], accepted["fields"]["objective"])
        self.assertTrue(self.w().d.j.vetoed(accepted["id"]))
        self.assertEqual(self.reached(rejected, accepted), ["plan.work.copy", "plan.work.item"])


class ObligationOrder(Plans):
    """Codex K2 on the build (``order_probe.py``): the referenced spans are keyed by their reference's identity and
    ordered as ``fixed_values`` orders the obligations (R130), so a reordering of the same obligations, which
    ``tightens`` keeps and changes no prose, fixed value or referenced content, keeps the rejection's reach."""

    def test_a_reordered_obligation_set_is_still_vetoed(self) -> None:
        from ssds.derivation.plans import fixed_values, tightens

        copied = REQUIRING.replace('item = "work"', 'item = "copy"')
        self.ledger(work=plan(REQUIRING, objective=REQUIREMENT), copied=copy(copied))
        rejected = self.judge(HUMAN, "REJECTED")
        old = self.w()
        self.absorb(work=plan(reordered(REQUIRING), objective=REQUIREMENT), copied=copy(reordered(copied)))
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        w = self.w()
        p, q = (x.s.plans.plans["plan.work"].items["plan.work.item"] for x in (old, w))
        self.assertNotEqual(p.parsed, q.parsed, "the obligations are reordered")
        self.assertEqual(fixed_values(p.parsed), fixed_values(q.parsed))
        self.assertTrue(tightens(p.parsed, old.s.plans.prose(p), q.parsed, w.s.plans.prose(q), w.s.view))
        self.assertEqual(w.s.plans.item_lint("plan.work.item"), ())
        self.assertTrue(w.d.j.vetoed(accepted["id"]))
        self.assertFalse(w.issuable("plan.work.item"), "a reordered obligation set is still within the rejection's reach")


class UnreadableObjective(Plans):
    """Same-family N5 on the build: a revision is unresolvable only where a reference needs an Objective span that
    cannot be read. An item whose references all name spans of its own part needs no Objective, so a rejection naming
    an Objective revision no view holds still reaches its copies by the meet; an item referencing the Objective there
    reaches by its exact revision only (R130)."""

    def rejection_under(self, objective_rev: str) -> dict:
        record = self.judged(HUMAN, "REJECTED", "plan.other")
        fields = json.loads(json.dumps({**record["fields"], "objective": {"unit": "plan.other.objective",
                                                                          "rev": objective_rev}}, sort_keys=True))
        rejected = judgment("PLAN_ACCEPTANCE", {"units": ["plan.other"]}, "REJECTED", actor=HUMAN,
                            basis=record["basis"], fields=fields)
        self.sc.admit(*attested(rejected))
        return rejected

    def test_an_item_needing_no_objective_span_keeps_its_reach(self) -> None:
        self.ledger()
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        rejected = self.rejection_under("sha256:" + "0" * 64)
        w = self.w()
        self.assertIsNotNone(w.s.plans.meet_key("plan.other.item", rejected["fields"]["items"][0]["rev"],
                                                rejected["fields"]["objective"]))
        self.assertTrue(w.d.j.vetoed(accepted["id"]))
        self.assertEqual(self.reached(rejected, accepted, w), ["plan.work.copy", "plan.work.item"])

    def test_an_item_needing_an_unreadable_objective_span_reaches_its_exact_revision_only(self) -> None:
        self.ledger(work=plan(AIM, objective=aimed()), copied=copy(AIM), other=plan(AIM, objective=aimed(),
                                                                                    title="# Other"))
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        rejected = self.rejection_under("sha256:" + "0" * 64)
        w = self.w()
        self.assertFalse(w.d.j.vetoed(accepted["id"]))
        self.assertEqual(self.reached(rejected, accepted, w), [])


class ObjectiveAuthors(Plans):
    """Codex K3 on the build (``authorship_probe.py``): a plan acceptance's independence counts the producers of the
    Objective content its items' references name, at its pinned revisions (§5.10 (a): "a plan item revision's judged
    content is its prose and fixed fields", §13.4 counting the referenced span as item prose; (e): a ``nonind``
    record relieves nothing)."""

    MAKER, OBJECTIVE_AUTHOR = "agent:maker/1", "agent:objective/1"

    def made(self, block: str, objective: str) -> None:
        """Agent ``MAKER`` produces the items; agent ``OBJECTIVE_AUTHOR`` then produces the Objective revision."""

        prose = "Keep the improved records.\n"
        self.ledger()
        self.sc.integrate({"plans/work.md": plan(block, prose=prose, objective=aimed()),
                           "plans/copy.md": copy(block.replace('item = "work"', 'item = "copy"'), prose=prose)},
                          self.MAKER, "make-items")
        self.sc.integrate({"plans/work.md": plan(block, prose=prose, objective=objective)}, self.OBJECTIVE_AUTHOR,
                          "change-objective")

    def by_agent(self, outcome: str, task: str) -> dict:
        from ssds.ledger.read import with_id

        from ._scenario import fresh

        record = self.judged(self.OBJECTIVE_AUTHOR, outcome)
        record = with_id({**record, "actor_class": "AGENT",
                          "binding": fresh(self.OBJECTIVE_AUTHOR, task, role="REVIEWER")})
        self.sc.admit(record)
        return record

    def test_the_referenced_objectives_producer_is_not_independent(self) -> None:
        self.made(AIM, aimed(aim="A new requirement.\n"))
        rejected = self.by_agent("REJECTED", "reject")
        accepted = self.by_agent("ACCEPTED", "judge")
        w = self.w()
        objective = accepted["fields"]["objective"]
        self.assertIn(self.OBJECTIVE_AUTHOR, w.s.authors(objective["unit"], objective["rev"]))
        self.assertIn(self.OBJECTIVE_AUTHOR, w.d.j.judged_authors(accepted["id"]))
        self.assertTrue(w.d.j.nonind(accepted["id"]))
        self.assertFalse(w.d.j.relieved(rejected["id"], accepted["id"]))
        self.assertIsNone(w.covered("plan.work.item"))

    def test_an_unreferenced_objectives_producer_stays_independent(self) -> None:
        """The control: items whose references name only their own parts judge no Objective span, so its producer's
        acceptance is independent of the items' maker."""

        self.made(PLAIN, aimed("A changed intro.\n"))
        accepted = self.by_agent("ACCEPTED", "judge")
        w = self.w()
        self.assertNotIn(self.OBJECTIVE_AUTHOR, w.d.j.judged_authors(accepted["id"]))
        self.assertFalse(w.d.j.nonind(accepted["id"]))


# -- R131: relief on the exact target, from a later position --------------------------------------------------------------


class Relief(Plans):
    """R131 (§5.10 (d) route 3 and its formula; Codex K4; SD-184, SD-185): "``relieved_on`` for a ``PLAN_ACCEPTANCE``
    compares the judged revisions: ``fields.objective`` and the set of ``fields.items``"; "relief counts only from a
    passing judgment admitted at a later position than the rejection"."""

    def test_relief(self) -> None:
        """Codex's ``test_relief`` (K4): A accepts ``r0``; the prose changes to ``r1``; A rejects ``r1``; a peer B
        accepts ``r1``. A's only pass judges ``r0``, so it relieves nothing (and it is earlier): the rejection stands,
        B's acceptance is vetoed, and the item is not issuable."""

        self.ledger()
        self.judge(HUMAN_B, "ACCEPTED")
        self.judge(HUMAN, "ACCEPTED")
        changed = "A different scientific purpose.\n"
        self.absorb(work=plan(prose=changed), copied=copy(prose=changed))
        rejected = self.judge(HUMAN, "REJECTED")
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        w = self.w()
        self.assertTrue(w.d.j.stands_adverse(rejected["id"]))
        self.assertFalse(w.d.j.relieved(rejected["id"], accepted["id"]))
        self.assertTrue(w.d.j.vetoed(accepted["id"]))
        self.assertIsNone(w.covered("plan.work.item"))

    def test_p13_and_p12(self) -> None:
        """Same-family P13 and P12 (L7f re-check B2): HUMAN accepts revision 1; an R2 change; HUMAN rejects revision
        2; HUMAN_B accepts revision 2. B's acceptance is vetoed and the item not issuable, whoever accepted first
        (P13); after HUMAN's rejection the new ``PLAN_ACCEPT`` waits on its coordination (P12)."""

        for first in (HUMAN_B, HUMAN):
            with self.subTest(first=first):
                self.ledger()
                self.judge(first, "ACCEPTED")
                changed = "Make the solver adaptive, again.\n"
                self.absorb(work=plan(prose=changed), copied=copy(prose=changed))
                self.judge(HUMAN, "REJECTED")
                w = self.w()
                (o,) = self.accept_of(w)
                self.assertEqual(w.readiness(o).state, "WAITING", "P12")
                self.assertIn("COORDINATE", w.readiness(o).waiting_on[0])
                accepted = self.judge(HUMAN_B, "ACCEPTED")
                w = self.w()
                self.assertTrue(w.d.j.vetoed(accepted["id"]), "P13")
                self.assertIsNone(w.covered("plan.work.item"))

    def test_self_relief(self) -> None:
        """SD-185 (same-family B1, ``SelfRelief``): "An earlier acceptance never relieves its author's later rejection,
        so that rejection vetoes it, and SD-183's coordination follows". The acceptor rejects a tightening of what it
        accepted, or what it accepted itself: its acceptance is vetoed, the item not issuable, and ``PLAN_ACCEPT``,
        the owner's ``ADJUDICATE_DISAGREEMENT`` and the coordination are derived."""

        for tighten in (True, False):
            with self.subTest(tighten=tighten):
                self.ledger()
                accepted = self.judge(HUMAN, "ACCEPTED")
                if tighten:
                    self.absorb(work=plan(PLAIN.replace("budget = 3", "budget = 2")))
                rejected = self.judge(HUMAN, "REJECTED")
                w = self.w()
                self.assertTrue(w.d.j.vetoed(accepted["id"]))
                self.assertIsNone(w.covered("plan.work.item"))
                kinds = {o.kind for o in w.obligations}
                self.assertTrue({"PLAN_ACCEPT", "ADJUDICATE_DISAGREEMENT", "COORDINATE"} <= kinds, kinds)
                (disagreement,) = w.of_kind("ADJUDICATE_DISAGREEMENT")
                self.assertEqual((disagreement.target, disagreement.params),
                                 ({"record": rejected["id"]}, {"vetoes": accepted["id"]}))

    def test_an_acceptance_before_the_rejection_relieves_nothing_one_after_does(self) -> None:
        """SD-185: the owner's acceptance of the rejected target admitted before the rejection relieves nothing; the
        rejecter's acceptance of it admitted after does (route 3: "the rejecter's or the owner's")."""

        self.ledger()
        earlier = self.judge(OWNER, "ACCEPTED")
        rejected = self.judge(HUMAN, "REJECTED")
        w = self.w()
        self.assertFalse(w.d.j.relieved(rejected["id"], earlier["id"]))
        self.assertTrue(w.d.j.vetoed(earlier["id"]))
        self.assertIsNone(w.covered("plan.work.item"))
        later = self.judge(HUMAN, "ACCEPTED")
        w = self.w()
        self.assertTrue(w.d.j.relieved(rejected["id"], earlier["id"]), "the exact target, relieved from later")
        self.assertFalse(w.d.j.vetoed(later["id"]))
        self.assertIsNotNone(w.covered("plan.work.item"))

    def test_a_judgment_at_the_rejections_own_position_does_not_relieve(self) -> None:
        """R131 (re-check N1): "A judgment at the rejection's own position is not later, so it does not relieve: fail
        closed, and tested"."""

        self.ledger()
        rejected, accepted = self.judged(HUMAN, "REJECTED"), self.judged(HUMAN, "ACCEPTED")
        self.sc.admit(*attested(rejected, accepted))
        w = self.w()
        self.assertFalse(w.d.j.relieved(rejected["id"], accepted["id"]))
        self.assertTrue(w.d.j.vetoed(accepted["id"]))
        self.assertIsNone(w.covered("plan.work.item"))

    def test_relief_on_a_reached_target_other_than_the_rejections_own(self) -> None:
        """Route 3: "the author's or the owner's passing judgment on a reached target, which exempts that target ...
        so a judgment about one item revision ... never lifts the objection for another". A rejection of ``r0``; a
        tightening to ``r1``; the rejecter's acceptance of ``r1`` relieves ``r1`` only: a peer's acceptance of ``r0``
        stays vetoed."""

        self.ledger()
        peer = self.judge(HUMAN_B, "ACCEPTED")
        rejected = self.judge(HUMAN, "REJECTED")
        self.absorb(work=plan(PLAIN.replace("budget = 3", "budget = 2")))
        relief = self.judge(HUMAN, "ACCEPTED")
        w = self.w()
        self.assertTrue(w.d.j.relieved(rejected["id"], relief["id"]))
        self.assertFalse(w.d.j.vetoed(relief["id"]))
        self.assertTrue(w.d.j.vetoed(peer["id"]), "a relief of r1 never lifts the objection for r0")
        self.assertIsNotNone(w.covered("plan.work.item"))

    def test_partial_relief_across_two_rejecters(self) -> None:
        """Route 3 is per rejection: with two rejecters, one relief leaves the other standing, at the coordination
        level too (SD-183's coordination is keyed on the rejection, R135)."""

        self.ledger()
        self.judge(HUMAN_B, "ACCEPTED")
        first, second = self.judge(HUMAN, "REJECTED"), self.judge(OWNER, "REJECTED")
        self.absorb(work=plan(PLAIN.replace("budget = 3", "budget = 2")))

        def coordinated() -> set[str]:
            return {o.target["rejection"] for o in self.coordinations(self.w())}

        self.assertEqual(coordinated(), {first["id"], second["id"]})
        self.judge(HUMAN, "ACCEPTED")
        self.assertEqual(coordinated(), {second["id"]}, "OWNER's rejection stands, unrelieved")
        self.assertIsNone(self.w().covered("plan.work.item"))
        self.judge(OWNER, "ACCEPTED")
        self.assertEqual(coordinated(), set(), "both relieved")
        self.assertIsNotNone(self.w().covered("plan.work.item"))

    def test_non_independent_and_state_local_relief_relieve_nothing(self) -> None:
        """§5.10 (e): "a record with ``nonind`` has ``base = F`` ..., so it ... relieves ... nothing"; invariant 5 (state
        locality): a relieving record of a pending enactment's frame changes no admitted value. The rejecter's later
        acceptance without its non-authorship attestation (unknown authorship: ``nonind``), and one declared in a
        pending transformation's frame, relieve nothing."""

        self.ledger()
        self.judge(HUMAN_B, "ACCEPTED")
        rejected = self.judge(HUMAN, "REJECTED")
        unattested = self.judged(HUMAN, "ACCEPTED")
        self.sc.admit(unattested)
        w = self.w()
        self.assertTrue(w.d.j.nonind(unattested["id"]))
        self.assertTrue(w.d.j.vetoed(unattested["id"]))
        self.assertIsNone(w.covered("plan.work.item"))
        x, _, _ = submit(self.sc, {"records.md": "# Records\nPending.\n"}, "agent:implementer/1", "pending")
        framed = judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=HUMAN,
                          basis=self.judged(HUMAN, "ACCEPTED")["basis"], fields=self.judged(HUMAN, "ACCEPTED")["fields"],
                          frame={"transformation": x})
        self.sc.admit(*attested(framed))
        w = self.w()
        self.assertFalse(w.s.acts(framed["id"]), "a pending enactment's frame")
        self.assertFalse(w.d.j.relieved(rejected["id"], unattested["id"]))
        self.assertIsNone(w.covered("plan.work.item"))


class WorkReliefOrderFree(unittest.TestCase):
    """SD-185: "Unchanged: route 3 for transformation ``REVIEW`` and ``CONFORMANCE``" (same-family N2 on the build): their
    relief stays order-free, so the adverse judgment's author's pass on the exact target admitted before it still
    relieves, read in ``X``'s frame (§5.10 (d) route 3, its formula)."""

    def test_an_earlier_pass_by_the_adverse_author_still_relieves(self) -> None:
        from ssds.derivation import Support, frame_state

        from .test_judgment import History

        for kind, outcomes in (("REVIEW", ("NO_PASS", "PASS")), ("CONFORMANCE", ("NONCONFORMANT", "CONFORMANT"))):
            with self.subTest(kind):
                h = History(policy='schema = 1\n[domains.D4]\nowner = "human:SHA256:O"\n')
                h.enact("a", "k", {"u": 1}, "A")
                x = h.candidate({"v": 1}, "C", "k", ["u", "v"])
                target = {"transformation": x} if kind == "REVIEW" else \
                    {"transformation": x, "item": {"unit": "plan", "rev": h.sc.rev("plan")}}
                frame = {"transformation": x}
                earlier = judgment(kind, target, outcomes[1], actor="human:SHA256:R", frame=frame)
                h.sc.admit(earlier)
                adverse = judgment(kind, target, outcomes[0], actor="human:SHA256:R", frame=frame)
                peer = judgment(kind, target, outcomes[1], actor="agent:P/1", actor_class="AGENT", frame=frame)
                h.sc.admit(adverse, peer)
                s = h.sc.derive().s
                there = Support(frame_state(s.h, h.sc.position - 1, x, s))
                self.assertTrue(there.j.same(adverse["id"], peer["id"]))
                self.assertTrue(there.j.relieved(adverse["id"], peer["id"]), "an earlier pass on the exact target")


class OwnersDisagreement(Plans):
    """R131 (same-family re-check B1; §5.10 (b)'s row): "The owner's ``ADJUDICATE_DISAGREEMENT`` for a vetoed plan
    acceptance is shown ``WAITING``, named, while no answer of the owner is admissible ... That is the case once the
    rejected revision has left the head (C6 refuses relief on it) and supersession is unbuilt"."""

    def test_it_waits_named_once_the_rejected_revision_has_left_the_head(self) -> None:
        self.ledger()
        accepted = self.judge(HUMAN_B, "ACCEPTED")
        rejected = self.judge(HUMAN, "REJECTED")
        w = self.w()
        (o,) = w.of_kind("ADJUDICATE_DISAGREEMENT")
        self.assertEqual(w.readiness(o).state, "READY", "the owner may relieve the acceptance on its target at the head")
        changed = "Make the solver adaptive, again.\n"
        self.absorb(work=plan(prose=changed), copied=copy(prose=changed))
        w = self.w()
        (o,) = w.of_kind("ADJUDICATE_DISAGREEMENT")
        self.assertEqual((o.target["record"], o.params["vetoes"]), (rejected["id"], accepted["id"]))
        readiness = w.readiness(o)
        self.assertEqual(readiness.state, "WAITING", readiness)
        self.assertTrue(any(why.startswith("no answer of the owner is admissible") and rejected["id"] in why
                            and "CONDITIONAL_SUPERSESSION" in why for why in readiness.waiting_on), readiness)


# -- R132: REFUSED as §5.10 (f) states it --------------------------------------------------------------------------------


class Refused(Plans):
    """R132 (§5.10 (f), §10.4; Codex M3): "An answered judgment obligation whose target carries a standing, unrelieved
    adverse judgment in its reach is ``REFUSED`` (§10.4), whichever answered first"; "The answer's own status is still
    required"."""

    def rejected_then_answered(self, rejection_first: bool) -> tuple[dict, dict]:
        """A rejection at ``r0`` and a peer's answer at ``r1``, a tightening, in either admission order."""

        self.ledger()
        r0 = self.judged(HUMAN, "REJECTED")
        tightened = plan(PLAIN.replace("budget = 3", "budget = 2"))
        if rejection_first:
            self.sc.admit(*attested(r0))
            self.absorb(work=tightened)
            answer = self.judge(HUMAN_B, "ACCEPTED")
        else:
            self.absorb(work=tightened)
            answer = self.judge(HUMAN_B, "ACCEPTED")
            self.sc.admit(*attested(r0))
        return r0, answer

    def test_refused_in_both_orders_and_not_after_relief(self) -> None:
        for rejection_first in (True, False):
            with self.subTest(rejection_first=rejection_first):
                rejected, answer = self.rejected_then_answered(rejection_first)
                w = self.w()
                (o,) = self.accept_of(w)
                self.assertEqual(w.answer(o), answer["id"])
                self.assertEqual(w.discharge(o), "REFUSED")
                self.assertEqual(w.readiness(o).state, "WAITING")
                self.judge(HUMAN, "ACCEPTED")  # the rejecter's later relief on this target
                w = self.w()
                self.assertFalse(w.d.j.vetoed(answer["id"]))
                self.assertEqual(self.accept_of(w), [], "covered: no PLAN_ACCEPT is derived")
                self.assertIsNotNone(w.covered("plan.work.item"))

    def test_an_unanswered_obligation_is_not_refused(self) -> None:
        """"The answer's own status is still required": unanswered, it is ``OPEN``, waiting on its coordination."""

        self.ledger()
        self.judge(HUMAN, "REJECTED")
        w = self.w()
        (o,) = self.accept_of(w)
        self.assertIsNotNone(w.answer(o), "the rejection answers it")
        self.absorb(work=plan(PLAIN.replace("budget = 3", "budget = 2")))
        w = self.w()
        (o,) = self.accept_of(w)
        self.assertIsNone(w.answer(o))
        self.assertEqual(w.discharge(o), "OPEN")


if __name__ == "__main__":
    unittest.main()
