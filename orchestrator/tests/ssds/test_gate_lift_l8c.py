"""Gate-lift plan §4.10, L8c: S-1, the realignment chain (readings R141-R143; the register's S-1 row, SD-113).

After an enacted ``ABSORB`` of delta ``(a, k)`` whose adverse disposition the owner upholds, a ``COORDINATE`` decision
keyed ``(REALIGN, (a, k))`` is owed by the standing plan's principal (the human with none), with outcomes ``AMEND``,
``CHALLENGE`` or ``ESCALATE``, while (i) the upholding stands and (ii) the adopting admission is still the last
admission that set ``Σ[k]`` (R141). An answer does not end the duty: the route waits on the answer's own work, and the
chain's next decision, keyed on the answer it follows, is owed when that work ends with the duty standing (R142). A
human holder's ``AMEND`` stays inadmissible until C38 (R143).

Most cases run the real derivation (``Workflow``, ``Reports``) on scenario ledgers (``_scenario.Scenario``) whose
plan is test_lint's, with a D4 key ``(src, scope)`` absorbed foreign, adopted by an attested human's ``ABSORB`` and
upheld by the D4 owner's adverse reassessment superseding it. Tests 2, 7 and 8 and the end of test 4 run the real
``Admission`` (``test_gate_lift_l7f.Principal``'s scratch composition; ``integration_codes`` for the issue-time plan).
Expected values come from the plan's R141-R143 text, the S-1 row and its sixteen cases
(``qualification/ssds80/models/cases_gl_intake.py``, cited by name), never from the code under test.
"""

from __future__ import annotations

import hashlib
import json
import unittest

from ssds.content import decl_to_json
from ssds.derivation import Workflow
from ssds.derivation.reports import Reports
from ssds.derivation.workflow import HUMAN as HUMAN_ROLE
from ssds.derivation.workflow import PRINCIPAL as PRINCIPAL_ROLE
from ssds.derivation.workflow import READY, WAITING
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import admission_body, record, tree
from ._scenario import (HUMAN, HUMAN_B, OWNER, Scenario, adjudication, agent, attested, challenge, fresh, judgment,
                        structure_deltas)
from .test_lint import FILES, MANIFEST, RUNNERS, item_block, plan_text
from .test_phase_f_step9c_ii_i import adopt

KEY = ("src", "scope")
NARROW = 'scope = [{ prefix = "src/" }]'
WIDE = 'scope = [{ prefix = "src/" }, { path = "more.md" }]'
#: a second plan, so ``[workflow] standing_plan`` can name another plan (P -> Q)
OTHER = '''
    [[unit]]
    id = "plan.other"
    kind = "PLAN"
    scope = [{ file = "plans/other.md" }]
'''
BASE_MANIFEST = MANIFEST + OTHER
PRINCIPAL = agent("principal")


def policy(standing: str | None = "plan.work", d4_owner: str | None = OWNER, extra: str = "") -> str:
    out = "schema = 1\n"
    if standing is not None:
        out += f'[workflow]\nstanding_plan = "{standing}"\n'
    if d4_owner is not None:
        out += f'[domains.D4]\nowner = "{d4_owner}"\n'
    return out + extra + RUNNERS


def document(budget: int = 3) -> str:
    return item_block(kind="DOCUMENT", write_scope='["records.md"]', affected='["records.md"]', budget=budget,
                      o1_verifier='"REVIEW"', secondary="[]", dependencies="{}")


def fix_block(kind: str = "REPAIR", write_scope: str | None = '["src", "ssds.manifest", "more.md"]',
              affected: str = '["src", "ssds.manifest", "more.md"]', item_id: str = "fix", heading: str = "fix",
              extra_contract: str = "", extra_item: str = "", budget: int = 3) -> str:
    """A restoring item's block (an ``ssds-item``): ``write_scope`` None leaves its contract out."""

    block = item_block(kind=kind, write_scope=write_scope or "[]", affected=affected, o1_verifier='"REVIEW"',
                       secondary="[]", dependencies="{}", objective_ref=f"#{heading}", extra_contract=extra_contract,
                       extra_item=extra_item, budget=budget)
    block = block.replace('item = "work"', f'item = "{item_id}"')
    if write_scope is None:
        block = block.split("[contract]")[0]
    return block


def section(heading: str, block: str, prose: str = "Restore the declaration.\n") -> str:
    return (f"\n## {heading.capitalize()}\n\n{prose}\n### o1\n\nThe restoration lands.\n\n### o2\n\nIt is reviewed.\n\n"
            f"```ssds-item\n{block}```\n")


def item_unit(unit: str, heading: str) -> str:
    return (f'    [[unit]]\n    id = "{unit}"\n    part_of = "plan.work"\n    subject = false\n'
            f'    scope = [{{ file = "plans/work.md", heading = ["{heading.capitalize()}"] }}]\n')


class Realign:
    """A scenario ledger with the realignment duty: ``(src, scope)`` widened foreign to claim ``more.md`` (position 1),
    adopted by an attested human's ``ABSORB`` (``m``, position 2), and the D4 owner's attested adverse reassessment
    superseding the ``ABSORB`` (position 3), the upholding (GR26). ``v0`` is ``src``'s genesis scope."""

    def __init__(self, standing: str | None = "plan.work", owner: str | None = OWNER, uphold: bool = True,
                 upholder: str = OWNER, absorber: str = HUMAN, extra_policy: str = "", manifest: str = BASE_MANIFEST,
                 narrow: str = NARROW, wide: str = WIDE, key: tuple[str, str] = KEY, files: dict | None = None) -> None:
        self.key = key
        self.base_manifest = manifest
        self.plan = plan_text(document())
        self.sc = Scenario(manifest, {**FILES, "plans/work.md": self.plan, "plans/other.md": "# Other\n",
                                      "more.md": "m\n", **(files or {})},
                           policy=policy(standing, owner, extra_policy))
        self.sc.manifest = manifest.replace(narrow, wide)
        self.sc.absorb({})
        self.counter = 0
        self.absorb = self.absorbed(absorber)
        self.m = self.sc.position - 1
        self.upholding = self.uphold(upholder) if uphold else None

    # -- the duty's facts -------------------------------------------------------------------------------------------

    def absorbed(self, actor: str = HUMAN) -> dict:
        """An attested human's ``ABSORB`` of the key's current delta, enacted by the records-only adoption (SD-69)."""

        d = self.sc.derive()
        absorption, value = d.s.current_delta(self.key)
        self.target = {"absorption": absorption, "key": list(self.key)}
        absorb = judgment("INTAKE_DISPOSITION", self.target, "ABSORB", actor=actor)
        json_value = decl_to_json({self.key: value})["units"][self.key[0]][self.key[1]]
        element = {**self.target, "value": json_value}
        self.sc.entries.append(admission_body(self.sc.position, self.sc.head, self.sc.head, records=attested(absorb),
                                              deltas=[element]))
        return absorb

    def uphold(self, actor: str = OWNER, outcome: str = "REJECT") -> dict:
        """GR26: an adverse reassessment superseding the ``ABSORB`` (attested: the content is of unknown authorship)."""

        rec = judgment("INTAKE_DISPOSITION", self.target, outcome, actor=actor, supersedes=[self.absorb["id"]])
        self.sc.admit(*attested(rec))
        return rec

    def w(self) -> Workflow:
        return Workflow(self.sc.derive())

    def decisions(self, w: Workflow | None = None) -> list:
        w = w or self.w()
        return [o for o in w.obligations if o.kind == "COORDINATE" and "realign" in o.target]

    def decision(self, w: Workflow | None = None):
        found = self.decisions(w)
        assert len(found) == 1, found
        return found[0]

    def reports(self) -> Reports:
        return Reports(self.w())

    # -- answers ------------------------------------------------------------------------------------------------------

    def issue(self) -> int:
        """The issue position of a task's envelope: the head (Dispatcher issues at the head it read)."""

        return self.sc.position - 1

    def answer(self, o, outcome: str, actor: str = PRINCIPAL, plan_change: dict | None = None, challenges=(),
               bound: bool = True, issued_at: int | None = None) -> tuple[dict, tuple | None, list]:
        """A ``COORDINATION_DECISION`` naming ``o`` (§15.5); an ``AMEND`` carries its plan change, the same task's
        ``TASK_RESULT`` submitting a candidate, in the same entry; a ``CHALLENGE`` its challenge records, by the same
        actor in the same entry. With ``issued_at``, the principal's records name a stored envelope issued there
        (``Conformance.issued_at``, R17), and the system contract ``COORDINATE`` their binding carries (F66).
        Returns (decision, (x, candidate, manifest) or None, challenge records)."""

        self.counter += 1
        task = f"coord-{self.counter}"
        human = actor.startswith("human:")
        # a human's decision carries no task binding at Admission; a fixture's human AMEND with a plan change binds one,
        # so its wait can be read (R143: Admission refuses such a human AMEND until C38; test 8)
        binding = None if (human and plan_change is None) or not bound else fresh(actor, task, obligation=o.id)
        if binding is not None and not human and issued_at is None:
            issued_at = self.issue()  # an agent's task is issued at the head (R142's "who may answer", revision 136)
        if binding is not None and issued_at is not None:
            data = json.dumps({"envelope": {"task_id": task, "obligation_id": o.id, "issued_at_position": issued_at}},
                              sort_keys=True).encode()
            digest = "sha256:" + hashlib.sha256(data).hexdigest()
            self.sc.objects.setdefault(self.sc.position, {})[digest] = data
            binding.update(envelope=digest, item={"system": "COORDINATE", "version": "ssds-rules/1"})
        rec = judgment("COORDINATION_DECISION", {"records": [o.id]}, outcome, actor=actor,
                       actor_class="HUMAN" if human else "AGENT", fields={"tasks": []}, binding=binding)
        records = [rec]
        change = None
        if plan_change is not None:
            base = self.sc.head
            files = {p: e.data.decode() for p, e in self.sc.trees[base].items() if p != ".ssds/manifest.toml"}
            manifest = plan_change.pop(".ssds/manifest.toml", None)
            cand = self.sc.add_tree(tree({**files, **plan_change}, manifest or self.sc.manifest))
            x = transformation_id(base, cand)
            result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                            outcome="COMPLETE", actor=actor, actor_class="HUMAN" if human else "AGENT",
                            frame={"transformation": x})
            result["binding"] = dict(binding) if binding is not None else fresh(actor, task, obligation=o.id)
            records.append(with_id(result))
            change = (x, cand, manifest)
        made = [challenge(t, actor=actor) for t in challenges]
        self.sc.admit(*records, *made)
        return rec, change, made

    def integrate(self, change: tuple) -> int:
        """The admission integrating a submitted plan change on the head, its declaration changes recorded (§8.3
        step 9)."""

        from ._fixtures import structure_of

        x, cand, manifest = change
        sc = self.sc
        new = structure_of(sc.trees[cand])
        old = structure_of(sc.trees[sc.head])
        sc.entries.append(admission_body(sc.position, sc.head, cand, deltas=structure_deltas(old, new), integrates=x))
        sc.files = {p: e.data.decode() for p, e in sc.trees[cand].items() if p != ".ssds/manifest.toml"}
        sc.head = cand
        sc.structure = new
        if manifest is not None:
            sc.manifest = manifest
        return sc.position - 1

    def refuse(self, change: tuple) -> None:
        """An admission refusing the plan change's integration (an entry deciding ``REJECT`` naming it)."""

        self.sc.entries.append(admission_body(self.sc.position, self.sc.head, self.sc.head, integrates=change[0],
                                              decision="REJECT"))

    # -- plan changes ---------------------------------------------------------------------------------------------------

    def adding(self, block: str, unit: str = "plan.work.fix", heading: str = "fix") -> dict:
        """A plan change adding an item part ``unit`` under heading ``heading``, its manifest declaration with it."""

        text = self.current_plan() + section(heading, block)
        return {"plans/work.md": text, ".ssds/manifest.toml": self.sc.manifest + item_unit(unit, heading)}

    def current_plan(self) -> str:
        return self.sc.trees[self.sc.head]["plans/work.md"].data.decode()

    def revising(self, old: str, new: str) -> dict:
        text = self.current_plan()
        assert old in text, old
        return {"plans/work.md": text.replace(old, new)}

    def amended(self, o, change: dict, actor: str = PRINCIPAL) -> tuple[dict, int]:
        """An ``AMEND`` of ``o`` whose plan change integrates."""

        rec, made, _ = self.answer(o, "AMEND", actor=actor, plan_change=change)
        return rec, self.integrate(made)

    def accept_plan(self) -> dict:
        """An attested owner's ``PLAN_ACCEPTANCE`` of the plan's current Objective and items (§11.2)."""

        from ._scenario import content

        s = self.sc.derive().s
        plan = s.plans.plans["plan.work"]
        objective = {"unit": plan.objective, "rev": s.view.rev(plan.objective)}
        items = [{"unit": u, "rev": s.view.rev(u)} for u in sorted(plan.items)]
        acceptance = judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=OWNER,
                              basis=[content(e["unit"], e["rev"], "PLAN_CONTROL") for e in [objective, *items]],
                              fields={"objective": objective, "items": items})
        self.sc.admit(*attested(acceptance))
        return acceptance

    def restore(self, files: dict | None = None) -> int:
        """An admission whose candidate restores ``v0`` in the declaration (an authored change of ``k``)."""

        manifest = self.sc.manifest.replace(WIDE, NARROW)
        base = self.sc.head
        cand = self.sc.add_tree(tree({**self.sc.files, **(files or {})}, manifest))
        return self.integrate((transformation_id(base, cand), cand, manifest))


EXTRA = '    [[unit]]\n    id = "extra"\n    kind = "D4"\n    scope = [{ path = "more.md" }]\n'


def new_unit() -> Realign:
    """``v0`` absent: a D4 unit ``extra`` claiming ``more.md`` declared foreign, each of its keys adopted by one
    attested human's ``ABSORB`` in one records-only adoption, and the owner's upholding of the ``(extra, scope)``
    ``ABSORB``."""

    r = Realign.__new__(Realign)
    r.key, r.counter = ("extra", "scope"), 0
    r.plan = plan_text(document())
    r.sc = Scenario(BASE_MANIFEST, {**FILES, "plans/work.md": r.plan, "plans/other.md": "# Other\n", "more.md": "m\n"},
                    policy=policy())
    r.sc.manifest = BASE_MANIFEST + EXTRA
    r.sc.absorb({})
    d = r.sc.derive()
    absorbs, elements = [], []
    for field in ("kind", "role", "scope", "subject"):
        absorption, value = d.s.current_delta(("extra", field))
        target = {"absorption": absorption, "key": ["extra", field]}
        absorbs.append(judgment("INTAKE_DISPOSITION", target, "ABSORB"))
        elements.append({**target, "value": decl_to_json({("extra", field): value})["units"]["extra"][field]})
        if field == "scope":
            r.target, r.absorb = target, absorbs[-1]
    r.sc.entries.append(admission_body(r.sc.position, r.sc.head, r.sc.head, records=attested(*absorbs),
                                       deltas=elements))
    r.m = r.sc.position - 1
    r.upholding = r.uphold()
    return r


def route(r: Realign) -> tuple | None:
    """The S-1 model's route summary (``cases_gl_intake._route``), read off the real derivation: ``("OWE", after,
    holder)`` for the decision owed, ``("WAIT", after, on)`` for an answered one whose route waits (``on`` the wait's
    kind, ``awaiting-amendment`` or ``awaiting-challenge``), None with no duty."""

    w = r.w()
    found = r.decisions(w)
    if not found:
        return None
    assert len(found) == 1, found
    (o,) = found
    readiness = w.readiness(o)
    if readiness.state == WAITING:
        return ("WAIT", o.target["after"], readiness.waiting_on[0].split(":", 1)[0])
    return ("OWE", o.target["after"], o.holder)


def dismissed(r: Realign, challenge_record: dict, outcome: str = "DISMISSED") -> dict:
    """An adjudication of a challenge (§5.10 (d) route 4): ``UPHELD`` revokes its target, ``DISMISSED`` does not."""

    rec = adjudication(challenge_record["id"], outcome, actor=HUMAN_B)
    r.sc.admit(rec)
    return rec


class Cases(unittest.TestCase):
    """Test 1: the sixteen S-1 cases (``cases_gl_intake.py``) at the real derivation, each by its case name."""

    def test_realignment_owed_after_upheld_adoption(self) -> None:
        """S-1 ``realignment_owed_after_upheld_adoption`` (R141): after the enacted, upheld ``ABSORB``, a ``COORDINATE``
        decision keyed ``(REALIGN, (a, k))`` is owed by the standing plan's principal, restoring ``v0``; outcomes
        ``AMEND``, ``CHALLENGE``, ``ESCALATE``."""

        r = Realign()
        w = r.w()
        o = r.decision(w)
        self.assertEqual(o.target, {"realign": {"absorption": r.target["absorption"], "key": list(KEY)}, "after": None})
        self.assertEqual((o.holder, o.plan, w.readiness(o).state), (PRINCIPAL_ROLE, "plan.work", READY))
        view = w.briefing.realignment(o)
        self.assertEqual((view["v0"], view["adopting"], view["upholding"], view["absorb"]),
                         ({"state": "PRESENT", "value": [{"prefix": "src/"}]}, r.m, r.upholding["id"], r.absorb["id"]))
        self.assertEqual(w.briefing.decision_outcomes(o), ["AMEND", "CHALLENGE", "ESCALATE"], "the S-1 row's outcomes")

    def test_restoring_admission_ends_it(self) -> None:
        """S-1 ``restoring_admission_ends_it`` (R141 (ii)): an admission restoring ``v0`` sets ``Σ[k]``."""

        r = Realign()
        r.restore()
        self.assertIsNone(route(r))

    def test_restored_then_new_foreign_change_does_not_reopen(self) -> None:
        """S-1 ``restored_then_new_foreign_change_does_not_reopen`` (R141: "A later foreign delta on ``k`` is its own
        intake object and reopens nothing"): its own ``INTAKE``, no realignment."""

        r = Realign()
        r.restore()
        r.sc.manifest = r.sc.manifest.replace(NARROW, WIDE)
        r.sc.absorb({})
        w = r.w()
        self.assertEqual(r.decisions(w), [])
        self.assertIn({"absorption": w.s.current_delta(KEY)[0], "key": list(KEY)},
                      [o.target for o in w.obligations if o.kind == "INTAKE"])

    def test_veto_without_upholding_derives_no_realignment(self) -> None:
        """S-1 ``veto_without_upholding_derives_no_realignment`` (GR26): an independent ``QUARANTINE`` vetoes the
        ``ABSORB`` and derives the owner's adjudication; no realignment without the owner's upholding."""

        r = Realign(uphold=False)
        r.sc.admit(*attested(judgment("INTAKE_DISPOSITION", r.target, "QUARANTINE", actor=HUMAN_B,
                                      fields={"paths": ["more.md"]})))
        w = r.w()
        self.assertTrue(w.d.j.vetoed(r.absorb["id"]))
        self.assertTrue(w.of_kind("ADJUDICATE_DISAGREEMENT"))
        self.assertEqual(r.decisions(w), [])

    def test_authored_change_after_adoption_ends_realignment(self) -> None:
        """S-1 ``authored_change_after_adoption_ends_realignment`` (R141 (ii)): an authored change of ``k`` to a third
        value is the last setter."""

        r = Realign(files={"extra.md": "e\n"})
        third = r.sc.manifest.replace(WIDE, 'scope = [{ prefix = "src/" }, { path = "more.md" }, { path = "extra.md" }]')
        base = r.sc.head
        cand = r.sc.add_tree(tree(r.sc.files, third))
        r.integrate((transformation_id(base, cand), cand, third))
        self.assertIsNone(route(r))

    def test_later_adoption_ends_realignment(self) -> None:
        """S-1 ``later_adoption_ends_realignment`` (R141 (ii)): a later ``ABSORB`` of a new delta on ``k`` set
        ``Σ[k]``; the new adoption, not upheld, owes nothing."""

        r = Realign(files={"extra.md": "e\n"})
        r.sc.manifest = r.sc.manifest.replace(WIDE, 'scope = [{ prefix = "src/" }, { path = "more.md" }, '
                                                    '{ path = "extra.md" }]')
        r.sc.absorb({})
        r.absorbed()
        self.assertIsNone(route(r))

    def test_realignment_answered_only_by_a_decision_naming_it(self) -> None:
        """S-1 ``realignment_answered_only_by_a_decision_naming_it`` (R142, §15.5): a decision naming another delta's
        realignment (of another absorption, or another key) does not answer it; one naming it does."""

        from ssds.derivation.workflow import make

        r = Realign()
        o = r.decision()
        for other in ({"absorption": "sha256:" + "9" * 64, "key": list(KEY)},
                      {"absorption": r.target["absorption"], "key": ["src", "kind"]}):
            stranger = make("COORDINATE", {"realign": other, "after": None})
            r.answer(stranger, "AMEND", plan_change=r.adding(fix_block()))
        self.assertEqual(route(r), ("OWE", None, PRINCIPAL_ROLE))
        r.answer(o, "AMEND", plan_change=r.adding(fix_block()))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))

    def test_realignment_route_waits_on_its_answer(self) -> None:
        """S-1 ``realignment_route_waits_on_its_answer`` (R142): an ``AMEND`` while its plan change is pending and
        while its restoring item is open; a ``CHALLENGE`` while its challenge is open; no new decision meanwhile."""

        r = Realign()
        _, change, _ = r.answer(r.decision(), "AMEND", plan_change=r.adding(fix_block()))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        self.assertIn("has neither integrated nor been refused", r.w().readiness(r.decision()).waiting_on[0])
        r.integrate(change)
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        self.assertIn("plan.work.fix", r.w().readiness(r.decision()).waiting_on[0])
        c = Realign()
        c.answer(c.decision(), "CHALLENGE", challenges=[{"record": c.upholding["id"]}])
        self.assertEqual(route(c), ("WAIT", None, "awaiting-challenge"))

    def test_realignment_continues_after_a_dismissed_challenge(self) -> None:
        """S-1 ``realignment_continues_after_a_dismissed_challenge`` (R142): dismissed, the next decision keyed on
        the answer is owed; upheld, the upholding is relieved and the duty ends (R141 (i))."""

        for outcome, expected in (("DISMISSED", "next"), ("UPHELD", None)):
            with self.subTest(outcome):
                r = Realign()
                d1, _, (made,) = r.answer(r.decision(), "CHALLENGE", challenges=[{"record": r.upholding["id"]}])
                dismissed(r, made, outcome)
                self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE) if expected else None)

    def test_realignment_continues_after_its_item_closes_unrestored(self) -> None:
        """S-1 ``realignment_continues_after_its_item_closes_unrestored`` (R142): the restoring item withdrawn by a
        later amendment, the next decision is owed; a second unsuccessful answer derives the third."""

        r = Realign()
        before = r.current_plan()
        d1, _ = r.amended(r.decision(), r.adding(fix_block()))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        base = r.sc.head
        cand = r.sc.add_tree(tree({**r.sc.files, "plans/work.md": before}, r.sc.manifest))
        r.integrate((transformation_id(base, cand), cand, None))  # the item's part withdrawn from the plan
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))
        d2, _, (made,) = r.answer(r.decision(), "CHALLENGE", challenges=[{"record": r.upholding["id"]}])
        dismissed(r, made)
        self.assertEqual(route(r), ("OWE", d2["id"], PRINCIPAL_ROLE))

    def test_escalated_realignment_goes_to_a_human(self) -> None:
        """S-1 ``escalated_realignment_goes_to_a_human`` (R142): an ``ESCALATE`` answers the decision; the next is
        held for an authenticated human."""

        r = Realign()
        d1, _, _ = r.answer(r.decision(), "ESCALATE")
        self.assertEqual(route(r), ("OWE", d1["id"], HUMAN_ROLE))

    def test_realignment_held_for_a_human_stays_held(self) -> None:
        """S-1 ``realignment_held_for_a_human_stays_held`` (R142): after an ``ESCALATE`` every later decision stays
        held; an agent's answer to a held decision answers nothing."""

        r = Realign()
        d1, _, _ = r.answer(r.decision(), "ESCALATE")
        d2, _, (made,) = r.answer(r.decision(), "CHALLENGE", actor=HUMAN_B, challenges=[{"record": r.upholding["id"]}])
        dismissed(r, made)
        self.assertEqual(route(r), ("OWE", d2["id"], HUMAN_ROLE))
        a = Realign()
        e1, _, _ = a.answer(a.decision(), "ESCALATE")
        a.answer(a.decision(), "AMEND", plan_change=a.adding(fix_block()))
        self.assertEqual(route(a), ("OWE", e1["id"], HUMAN_ROLE), "the agent's AMEND answers nothing")

    def test_realignment_first_answer_naming_the_key_counts(self) -> None:
        """S-1 ``realignment_first_answer_naming_the_key_counts`` (R142, §15.5): a second decision naming an already
        answered decision answers nothing, neither that decision again nor the chain's next one."""

        r = Realign()
        first = r.decision()
        d1, _, (made,) = r.answer(first, "CHALLENGE", challenges=[{"record": r.upholding["id"]}])
        dismissed(r, made)
        r.answer(first, "AMEND", plan_change=r.adding(fix_block()))
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))

    def test_amend_without_a_restoring_item_owes_the_next_decision(self) -> None:
        """S-1 ``amend_without_a_restoring_item_owes_the_next_decision`` (R142): an integrated plan change adding no
        restoring item (an Objective edit) owes the next decision at once."""

        r = Realign()
        d1, _ = r.amended(r.decision(), r.revising("Adaptive solver.", "Adaptive solver, realigned."))
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))

    def test_restoration_ends_the_chain(self) -> None:
        """S-1 ``restoration_ends_the_chain`` (R141 (ii)): the restoring admission ends the duty whatever answers the
        chain holds; so does a later authored change."""

        r = Realign()
        r.amended(r.decision(), r.adding(fix_block()))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        r.restore()
        self.assertIsNone(route(r))
        a = Realign(files={"extra.md": "e\n"})
        _, _, (made,) = a.answer(a.decision(), "CHALLENGE", challenges=[{"record": a.upholding["id"]}])
        dismissed(a, made)
        third = a.sc.manifest.replace(WIDE, 'scope = [{ prefix = "src/" }, { path = "more.md" }, { path = "extra.md" }]')
        base = a.sc.head
        cand = a.sc.add_tree(tree(a.sc.files, third))
        a.integrate((transformation_id(base, cand), cand, third))
        self.assertIsNone(route(a))

    def test_no_realignment_without_enactment(self) -> None:
        """S-1 ``no_realignment_without_enactment`` (R141): an upheld objection to an ``ABSORB`` admitted without
        its adoption owes no realignment."""

        r = Realign(uphold=False)
        unenacted = judgment("INTAKE_DISPOSITION", {"absorption": "sha256:" + "1" * 64, "key": list(KEY)}, "ABSORB")
        sc = Scenario(BASE_MANIFEST, {**FILES, "plans/work.md": r.plan, "plans/other.md": "# Other\n", "more.md": "m\n"},
                      policy=policy())
        sc.manifest = WIDE.join(BASE_MANIFEST.split(NARROW))
        sc.absorb({})
        absorption, _ = sc.derive().s.current_delta(KEY)
        target = {"absorption": absorption, "key": list(KEY)}
        unenacted = judgment("INTAKE_DISPOSITION", target, "ABSORB")
        sc.admit(*attested(unenacted))  # admitted, no adopted delta: never enacted
        sc.admit(*attested(judgment("INTAKE_DISPOSITION", target, "REJECT", actor=OWNER,
                                    supersedes=[unenacted["id"]])))
        w = Workflow(sc.derive())
        self.assertEqual([o for o in w.obligations if o.kind == "COORDINATE" and "realign" in o.target], [])


#: test_lint's secondary checks, which an item whose write scope meets a D4 unit owes (§13.3 coverage)
from .test_lint import SECONDARY  # noqa: E402

FULL = '["src", "ssds.manifest", "more.md"]'
TOOL = '    [[unit]]\n    id = "tool"\n    kind = "D4"\n    scope = [{ path = "tool.py" }]\n'


def dangling(**kw) -> Realign:
    """A D4 path dangling at the head (revision 133's fixture): ``tool``'s scope moved foreign from ``tool.py`` to
    ``tool2.py``, adopted and upheld, then ``tool2.py`` deleted foreign. ``v0`` is ``[{path: tool.py}]``, so ``W`` is
    ``{tool, ssds.unclassified, ssds.manifest}`` and ``tool`` has no head-side region."""

    r = Realign(manifest=BASE_MANIFEST + TOOL, narrow='scope = [{ path = "tool.py" }]',
                wide='scope = [{ path = "tool2.py" }]', key=("tool", "scope"),
                files={"tool.py": "t = 1\n", "tool2.py": "t = 2\n"}, **kw)
    del r.sc.files["tool2.py"]
    r.sc.absorb({})
    return r


def submit_work(r: Realign, item, files: dict, outcome: str = "COMPLETE", manifest: str | None = None) -> tuple:
    """An item task's result submitting a candidate on the head (§7.1): (x, candidate)."""

    from .test_routes import SLOTS

    r.counter += 1
    task = f"task-{r.counter}"
    base = r.sc.head
    cand = r.sc.add_tree(tree({**r.sc.files, **files}, manifest or r.sc.manifest))
    x = transformation_id(base, cand)
    result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                    outcome=outcome, actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                    fields={"slots": SLOTS})
    result["binding"] = dict(fresh(agent("maker"), task), obligation=item.obligation.id,
                             item={"unit": item.unit, "rev": r.sc.rev(item.unit)})
    r.sc.admit(with_id(result))
    return x, cand


def review_work(r: Realign, x: str, cand: str, unit: str, outcome: str = "PASS") -> None:
    """An independent agent's review of ``X`` with its own result (§11.5)."""

    from ._scenario import content

    r.counter += 1
    task = f"review-{r.counter}"
    before, after = r.sc.view(), r.sc.view(cand)
    changed = [u for u in after.structure.units if u not in before.structure.units or before.rev(u) != after.rev(u)]
    actor = agent("checker")
    verdict = judgment("REVIEW", {"transformation": x}, outcome, actor=actor, actor_class="AGENT",
                       basis=[content(u, after.rev(u)) for u in sorted(changed)] + [content(unit, r.sc.rev(unit))],
                       frame={"transformation": x}, binding=fresh(actor, task))
    result = record("TASK_RESULT", target={"task": task}, outcome="COMPLETE", actor=actor, actor_class="AGENT",
                    fields={"slots": {"claims": [], "findings": {"none": "NONE_FOUND"}}})
    result["binding"] = fresh(actor, task)
    r.sc.admit(verdict, with_id(result))


def item(r: Realign, unit: str = "plan.work.fix"):
    return next(i for i in r.w().items.all if i.unit == unit)


class Restoring(unittest.TestCase):
    """Test 3: which items restore (R142, revisions 129-133): capability, by scope and domain, read from the
    integrated plan content and re-read at each head."""

    def amend(self, r: Realign, block: str, **kw) -> dict:
        d1, _ = r.amended(r.decision(), r.adding(block, **kw))
        return d1

    def test_a_an_item_on_another_unit(self) -> None:
        """(a) ``amend_without_a_restoring_item_owes_the_next_decision``: an ``AMEND`` adding only an item on another
        unit (``records.md``) owes the next decision at once."""

        r = Realign()
        d1 = self.amend(r, document().replace('item = "work"', 'item = "fix"').replace("#item", "#fix"))
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))

    def test_b_the_scope_must_cover_w(self) -> None:
        """(b) A D4 scope key with a ``REPAIR`` item (``src``, expanded to claim ``more.md``; test_lint's analogue of
        ``LAYERED``'s ``code``): contracted, ``[src]`` and ``[src, ssds.manifest]`` fail, ``[src, ssds.manifest,
        more.md]`` is restoring. Before a contract, ``affected=[src, ssds.manifest]`` waits (3 (d))."""

        for scope, restoring in (('["src"]', False), ('["src", "ssds.manifest"]', False), (FULL, True)):
            with self.subTest(scope=scope):
                r = Realign()
                d1 = self.amend(r, fix_block(write_scope=scope, affected=FULL))
                self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment") if restoring
                                 else ("OWE", d1["id"], PRINCIPAL_ROLE))
        r = Realign()
        self.amend(r, fix_block(write_scope=None, affected='["src", "ssds.manifest"]'))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        self.assertIn("plan.work.fix (waiting for its CONTRACT", r.w().readiness(r.decision()).waiting_on[0])

    def test_c_w_is_the_real_write_set(self) -> None:
        """(c) Scope expansion and contraction: ``W`` is the minimal restoration's write set, with the manifest (and
        an absent ``v0``, ``LastSetter``)."""

        expanded = Realign().reports()
        (duty,) = expanded.realignment_duties()
        self.assertEqual(expanded.restoration(duty)[2], {"src", "ssds.unclassified", "ssds.manifest"})
        contracted = Realign(wide='scope = [{ path = "src/solver.py" }]').reports()
        (duty,) = contracted.realignment_duties()
        head, restored, written = contracted.restoration(duty)
        self.assertEqual(written, {"src", "ssds.unclassified", "ssds.manifest"}, "src/io.py returns to src")
        self.assertIn("src/io.py", head.unclassified_owned)
        self.assertNotIn("src/io.py", restored.unclassified_owned)

    def test_d_before_a_contract_the_bound_lint_enforces(self) -> None:
        """(d) Before its contract an item whose ``affected`` covers ``W``'s head-side projection waits; one whose
        ``affected`` does not owes the next decision. Codex's fixture: an unchanged unclassified ``unrelated.txt``
        outside ``affected`` does not matter; the item then takes the lint-clean contract ``[src, ssds.manifest,
        more.md]`` and stays restoring (revision 132)."""

        r = Realign(files={"unrelated.txt": "u\n"})
        d1 = self.amend(r, fix_block(write_scope=None, affected='["src", "ssds.manifest"]'))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        contracted = item_block(kind="REPAIR", write_scope=FULL, affected='["src", "ssds.manifest"]',
                                objective_ref="#fix").replace('item = "work"', 'item = "fix"')
        text = r.current_plan()
        start = text.index("## Fix")
        r.integrate(self.change(r, {"plans/work.md": text[:start] + section("fix", contracted)[1:]}))
        self.assertEqual(r.sc.derive().s.plans.item_lint("plan.work.fix"), (), "lint-clean")
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        narrow = Realign()
        d1 = self.amend(narrow, fix_block(write_scope=None, affected='["src"]'))
        self.assertEqual(route(narrow), ("OWE", d1["id"], PRINCIPAL_ROLE), "the manifest outside affected")

    def test_d_an_external_pin_and_a_dangling_path(self) -> None:
        """(d) The same-family re-check's fixtures (revisions 132-133): a D4 path dangling at the head waits with
        ``affected=[tool.py, ssds.manifest]`` and is restoring with the write scope ``[tool.py, ssds.manifest]``."""

        pin = '{ package = "pypi:numpy", version = "%s", digest = "sha256:' + "b" * 64 + '" }'
        lib = '    [[unit]]\n    id = "lib"\n    kind = "EXTERNAL"\n    scope = [' + pin % "1.26.4" + ']\n'
        r = Realign(manifest=BASE_MANIFEST + lib, key=("lib", "scope"), narrow=pin % "1.26.4", wide=pin % "1.26.5",
                    extra_policy=f'[domains.external]\nowner = "{OWNER}"\n')
        (duty,) = r.reports().realignment_duties()
        self.assertEqual(r.reports().restoration(duty)[2], {"lib", "ssds.manifest"})
        self.amend(r, fix_block(write_scope=None, affected='["ssds.manifest"]'))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"), "the EXTERNAL pin before its contract")
        r = Realign(manifest=BASE_MANIFEST + lib, key=("lib", "scope"), narrow=pin % "1.26.4", wide=pin % "1.26.5",
                    extra_policy=f'[domains.external]\nowner = "{OWNER}"\n')
        self.amend(r, fix_block(write_scope='["lib", "ssds.manifest"]', affected='["ssds.manifest"]'))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"), "and with it")
        r = dangling()
        self.amend(r, fix_block(write_scope=None, affected='["tool.py", "ssds.manifest"]'))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        r = dangling()
        self.amend(r, fix_block(write_scope='["tool.py", "ssds.manifest"]', affected='["tool.py", "ssds.manifest"]'))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        self.assertEqual(r.sc.derive().s.plans.item_lint("plan.work.fix"), (), "lint-clean")

    @staticmethod
    def change(r: Realign, files: dict) -> tuple:
        """A plan revision integrated by another admission (no ``AMEND``): (x, candidate, manifest)."""

        manifest = files.pop(".ssds/manifest.toml", None)
        base = r.sc.head
        cand = r.sc.add_tree(tree({**r.sc.files, **files}, manifest or r.sc.manifest))
        return transformation_id(base, cand), cand, manifest

    def test_e_withdrawing_the_restoring_item(self) -> None:
        """(e) A restoring and a non-restoring item on the same unit; the restoring one withdrawn while the other
        stays open: the next decision is owed (a non-restoring open item never holds the route)."""

        r = Realign()
        before = r.current_plan()
        both = r.adding(fix_block(), unit="plan.work.fix", heading="fix")
        both["plans/work.md"] += section("other", fix_block(write_scope='["src"]', affected=FULL, item_id="other",
                                                            heading="other"))
        both[".ssds/manifest.toml"] += item_unit("plan.work.other", "other")
        d1, _ = r.amended(r.decision(), both)
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        text = r.current_plan()
        fix = text[text.index("\n## Fix"):text.index("\n## Other")]
        r.integrate(self.change(r, {"plans/work.md": text.replace(fix, "")}))
        self.assertIn("plan.work.other", r.sc.derive().s.plans.plans["plan.work"].items)
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))
        del before

    def test_f_an_r2_revision_of_an_existing_item(self) -> None:
        """(f) An R2 revision (its work key changes: ``affected``, a fixed field) of an existing item that can then
        perform the restoration counts as restoring."""

        r = Realign()
        revised = r.current_plan().replace('affected = ["records.md"]\n', f'affected = {FULL}\n') \
            .replace('write_scope = ["records.md"]', f'write_scope = {FULL}')
        before = r.sc.derive().s.plans.items["plan.work.item"][1].parsed
        r.amended(r.decision(), {"plans/work.md": revised})
        after = r.sc.derive().s.plans.items["plan.work.item"][1].parsed
        self.assertEqual(before.affected, ("records.md",))
        self.assertNotEqual(before.affected, after.affected, "a fixed field: an R2 revision")
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        self.assertIn("plan.work.item", r.w().readiness(r.decision()).waiting_on[0])

    def test_g_narrowing_closes_and_both_re_reading_paths(self) -> None:
        """(g) A later revision narrowing a restoring item's write scope off ``W`` (an R1 tightening) closes it; a
        still-unanswered next decision disappears when a later revision makes it restoring again (its id unchanged);
        a next decision already answered stays in the chain's walk (Codex's note; revision 132)."""

        r = Realign()
        d1 = self.amend(r, fix_block())
        full, narrowed = f"write_scope = {FULL}", 'write_scope = ["src"]'
        r.integrate(self.change(r, r.revising(full, narrowed)))
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE), "closed")
        nxt = r.decision()
        r.integrate(self.change(r, r.revising(narrowed, full)))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"), "restoring again: the wait resumes")
        r.integrate(self.change(r, r.revising(full, narrowed)))
        self.assertEqual(r.decision().id, nxt.id, "the same next decision returns")
        d2, _, _ = r.answer(r.decision(), "CHALLENGE")
        r.integrate(self.change(r, r.revising(narrowed, full)))
        self.assertEqual(route(r), ("OWE", d2["id"], PRINCIPAL_ROLE), "an answered next decision is kept")

    def test_h_a_partitioned_item_and_an_older_revisions_discharge(self) -> None:
        """(h) A partitioned restoring item stays open after one part's discharge (the item's own discharge, never one
        part's); an older revision's discharge does not close its current revision."""

        r = Realign()
        block = fix_block(kind="DOCUMENT", write_scope='["src", "ssds.manifest", "more.md", "records.md"]',
                          affected='["src", "ssds.manifest", "more.md", "records.md"]', budget=2)
        self.amend(r, block)
        r.accept_plan()
        fix = item(r)
        for n in range(2):
            submit_work(r, fix, {"records.md": f"# attempt {n}\n"}, outcome="PARTIAL")
        fix = item(r)
        (spent,) = [o for o in fix.route.decisions if o.target.get("condition") == "budget-spent"]
        partition(r, spent, [(["o1"], ["records"]), (["o2"], ["src", "ssds.manifest", "more.md"])])
        fix = item(r)
        self.assertEqual(len(fix.parts), 2)
        x, cand = submit_work(r, fix.parts[0], {"records.md": "# Records done\n"})
        review_work(r, x, cand, "plan.work.fix")
        r.integrate((x, cand, None))
        fix = item(r)
        self.assertEqual((fix.parts[0].discharge(), fix.discharge()), ("DISCHARGED", "OPEN"))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"), "one part's discharge closes nothing")

    def test_h_an_older_revisions_discharge(self) -> None:
        r = Realign()
        self.amend(r, fix_block(kind="DOCUMENT", write_scope=FULL, affected=FULL))
        d1 = r.decisions()[0].target
        r.accept_plan()
        x, cand = submit_work(r, item(r), {"src/solver.py": "def step():\n    return 2\n"})
        review_work(r, x, cand, "plan.work.fix")
        r.integrate((x, cand, None))
        self.assertEqual(item(r).discharge(), "DISCHARGED")
        self.assertEqual(route(r)[0], "OWE", "discharged without restoring: closed")
        r.integrate(self.change(r, r.revising("Restore the declaration.", "Restore the declaration, again.")))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"),
                         "an R2 revision: the older revision's discharge does not close the current one")
        del d1

    def test_i_a_capable_item_discharged_without_restoring(self) -> None:
        """(i) A capable item whose discharge did not restore ``v0`` closes, and the next decision is owed."""

        r = Realign()
        d1 = self.amend(r, fix_block(kind="DOCUMENT", write_scope=FULL, affected=FULL))
        r.accept_plan()
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        x, cand = submit_work(r, item(r), {"src/solver.py": "def step():\n    return 2\n"})
        review_work(r, x, cand, "plan.work.fix")
        r.integrate((x, cand, None))
        self.assertEqual(item(r).discharge(), "DISCHARGED")
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))

    def test_j_the_domain_test(self) -> None:
        """(j) The domain rule (revision 131): negatives, a contractless ``REPAIR`` over a D3 key and an ``AUTHOR`` D3
        item over Codex's ``doc.scope`` restoration (``W`` holds ``ssds.unclassified``), each owing the next decision
        however wide its ``affected``; positives, a same-domain ``AUTHOR`` item for a D3 key that moves no bytes
        (``W`` in D3 and ``MANIFEST``), and a ``REPAIR`` item for a D4 key (``test_b``)."""

        d3 = dict(key=("design", "scope"), narrow='scope = [{ path = "design.md" }]',
                  wide='scope = [{ path = "design.md" }, { path = "more.md" }]', extra_policy=f'[domains.D3]\nowner = "{OWNER}"\n')
        wide = '["design", "ssds.manifest", "more.md", "ssds.unclassified"]'
        for kind, write_scope in (("REPAIR", None), ("AUTHOR", wide)):
            with self.subTest(kind):
                r = Realign(**d3)
                extra = 'authority = "D3"\n' if kind == "AUTHOR" else ""
                d1 = self.amend(r, fix_block(kind=kind, write_scope=write_scope, affected=wide, extra_item=extra))
                self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))
        same = dict(key=("design", "scope"), narrow='scope = [{ path = "design.md" }]',
                    wide='scope = [{ file = "design.md" }]', extra_policy=f'[domains.D3]\nowner = "{OWNER}"\n')
        r = Realign(**same)
        (duty,) = r.reports().realignment_duties()
        self.assertEqual(r.reports().restoration(duty)[2], {"design", "ssds.manifest"}, "no byte moves")
        self.amend(r, fix_block(kind="AUTHOR", write_scope='["design", "ssds.manifest"]',
                                affected='["design", "ssds.manifest"]', extra_item='authority = "D3"\n'))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))

    def test_l_the_role_test(self) -> None:
        """(l) The role test (revision 136; L8c build check, Codex B1, its ``Capability`` probe): over Codex's D3
        ``design.scope`` restoration (``W`` = ``{design, ssds.manifest, ssds.unclassified}``), a contractless
        ``INVESTIGATE`` item whose ``affected`` covers ``W`` is lint-clean and not restoring, so the next decision is
        owed at once; the domain test alone (conformance's clause, unchanged) does not refuse it. A same-scope ``AUTHOR``
        D3 item is no positive here either (``W`` holds ``ssds.unclassified``, the cross-domain case); the ``REPAIR``
        positive is test (b)'s."""

        from ssds.derivation.conformance import domain_violations

        d3 = dict(key=("design", "scope"), narrow='scope = [{ path = "design.md" }]',
                  wide='scope = [{ path = "design.md" }, { path = "more.md" }]',
                  extra_policy=f'[domains.D3]\nowner = "{OWNER}"\n')
        scope = '["design", "ssds.manifest", "more.md", "ssds.unclassified"]'
        r = Realign(**d3)
        d1, _ = r.amended(r.decision(), r.adding(fix_block(kind="INVESTIGATE", write_scope=None, affected=scope)))
        w = r.w()
        reports = Reports(w)
        (duty,) = reports.realignment_duties()
        written = reports.restoration(duty)[2]
        self.assertEqual(written, {"design", "ssds.manifest", "ssds.unclassified"})
        part = w.s.plans.plans["plan.work"].items["plan.work.fix"]
        self.assertEqual(w.s.plans.item_lint("plan.work.fix"), ())
        kinds = {u: w.s.view.structure.kind(u) for u in written}
        self.assertEqual(domain_violations("INVESTIGATE", None, kinds, contracted=False), [], "the domain clause's meaning")
        self.assertFalse(reports.can_restore(duty, part.parsed))
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))

    def test_j_evidence_specifications(self) -> None:
        """(j) Evidence specifications (revision 132): an ``AUTHOR`` item whose contract names the ``EVIDENCE_SPEC``
        unit in ``W`` is restoring; one whose contract does not is not; before a contract, such an item waits. ``W``
        holds an ``EVIDENCE_SPEC`` unit only through a kind read in ``view_v0``: ``design``'s kind adopted from
        ``EVIDENCE_SPEC`` to ``D3`` (a kind key, refused at an absorption, SD-111; a derivation fixture)."""

        spec_kind = dict(key=("design", "kind"), narrow='id = "design"\n    kind = "EVIDENCE_SPEC"',
                         wide='id = "design"\n    kind = "D3"', extra_policy=f'[domains.D3]\nowner = "{OWNER}"\n',
                         manifest=BASE_MANIFEST.replace('id = "design"\n    kind = "D3"',
                                                        'id = "design"\n    kind = "EVIDENCE_SPEC"'))
        authority = 'authority = "D3"\n'
        scope = '["design", "ssds.manifest"]'
        for named, expected in (('evidence_specs = ["design"]\n', "WAIT"), ("", "OWE")):
            with self.subTest(named=bool(named)):
                r = Realign(**spec_kind)
                (duty,) = r.reports().realignment_duties()
                head, restored, written = r.reports().restoration(duty)
                self.assertEqual((head.structure.kind("design"), restored.structure.kind("design")),
                                 ("D3", "EVIDENCE_SPEC"))
                block = fix_block(kind="AUTHOR", write_scope=scope, affected=scope, extra_item=authority)
                block = block.replace("dependencies = {}", named + "dependencies = {}")
                self.amend(r, block)
                self.assertEqual(route(r)[0], expected)
        r = Realign(**spec_kind)
        self.amend(r, fix_block(kind="AUTHOR", write_scope=None, affected=scope, extra_item=authority))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"), "before a contract it may still name it")


POLICIES = {"P": "plan.work", "Q": "plan.other", "none": None}


class Recovery(unittest.TestCase):
    """Test 3 (k), revision 131 (re-check Codex B1): publication recovery after a realignment ``AMEND``'s
    integration keeps ``P``, by the one historical resolver (``conformance.issued_obligation``)."""

    def fenced_reapply(self, change_to: str):
        r = Realign()
        o = r.decision()
        issued = r.issue()
        _, made, _ = r.answer(o, "AMEND", plan_change=r.adding(fix_block()), issued_at=issued)
        n = r.integrate(made)
        r.sc.fence(n)
        w = r.w()
        attention = Reports(w).fence_attention(n)
        self.assertEqual(attention.plan, "plan.work")
        r.sc.admit(judgment("HUMAN_DECISION", {"obligation": attention.id}, "ACCEPT", actor=OWNER))
        (before,) = [c for c in r.w().obligations if c.kind == "COORDINATE" and "reapply" in c.target]
        adopt(r.sc, policy(standing=POLICIES[change_to]))
        return r, n, before

    def test_k_the_reapply_coordination_keeps_p(self) -> None:
        """The re-apply coordination of a fenced realignment ``AMEND`` (R91) keeps ``P`` and a stable id under
        ``standing_plan`` P->Q and P->none; its own ``AMEND`` is judged against ``P``."""

        for change_to in ("Q", "none"):
            with self.subTest(change_to):
                r, n, before = self.fenced_reapply(change_to)
                w = r.w()
                (after,) = [c for c in w.obligations if c.kind == "COORDINATE" and "reapply" in c.target]
                self.assertEqual((after.id, after.plan, after.target["plan"]), (before.id, "plan.work", "plan.work"))
                self.assertEqual(Reports(w)._admission_plan(n), "plan.work")
                issued = r.issue()
                text = r.current_plan() + "\nRe-applied.\n"
                _, made, _ = r.answer(after, "AMEND", plan_change={"plans/work.md": text}, issued_at=issued)
                result = next(rid for rid in r.sc.derive().s.of_kind("TASK_RESULT")
                              if r.sc.derive().s.record(rid)["target"].get("transformation") == made[0])
                contract = r.w().conformance(result).contract[0]
                self.assertEqual(contract.write_scope, ("plan.work",), "judged against P")


class Policy(unittest.TestCase):
    """Test 4: the chain's identity and its waits across ``[workflow] standing_plan`` changes (R141, R142; revision
    129's plan-free target; revision 130's issue-time plan)."""

    def test_identity_and_the_pending_wait(self) -> None:
        """P->Q, P->none->Q and none->P during a pending ``AMEND`` wait: the decision ids do not change and the wait
        persists."""

        for start, steps in (("P", ("Q",)), ("P", ("none", "Q")), ("none", ("P",))):
            with self.subTest(start=start, steps=steps):
                r = Realign(standing=POLICIES[start])
                o = r.decision()
                actor = PRINCIPAL if start == "P" else HUMAN
                r.answer(o, "AMEND", actor=actor, plan_change=r.adding(fix_block()))
                self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
                for step in steps:
                    adopt(r.sc, policy(standing=POLICIES[step]))
                    self.assertEqual(r.decision().id, o.id)
                    self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))

    def test_after_escalate(self) -> None:
        """After ``ESCALATE`` the hold is read from the chain's answers, never from policy: under each change the next
        decision's id is unchanged, an agent's answer still does not count, and its holder stays the human."""

        for steps in (("Q",), ("none", "Q"), ("none", "P")):
            with self.subTest(steps=steps):
                r = Realign()
                d1, _, _ = r.answer(r.decision(), "ESCALATE")
                held = r.decision()
                for step in steps:
                    adopt(r.sc, policy(standing=POLICIES[step]))
                    r.answer(r.decision(), "CHALLENGE", challenges=[{"record": r.upholding["id"]}])
                    self.assertEqual(r.decision().id, held.id)
                    self.assertEqual(route(r), ("OWE", d1["id"], HUMAN_ROLE))

    def test_the_issue_time_plan(self) -> None:
        """Between the ``AMEND`` task's issue under P and its candidate's submission, P->Q and P->none: the result's
        system contract is P's (``Conformance.bound`` at the envelope's issue, the decisions out of the binding
        index; revision 130), and Admission's ``integration_codes`` (its ``AUTH_WRITE_SCOPE``) reads P's. A decision
        issued after the change carries Q's plan, or the human's with none."""

        from ssds.admission.engine import integration_codes

        for change_to, holder, plan in (("Q", PRINCIPAL_ROLE, "plan.other"), ("none", HUMAN_ROLE, None)):
            with self.subTest(change_to):
                r = Realign()
                o = r.decision()
                issued = r.issue()
                adopt(r.sc, policy(standing=POLICIES[change_to]))
                now = r.decision()
                self.assertEqual((now.id, now.holder, now.plan), (o.id, holder, plan))
                self.assertNotIn(o.id, r.w().binding_index(), "out of the head binding index (revision 130)")
                _, made, _ = r.answer(o, "AMEND", plan_change=r.adding(fix_block()), issued_at=issued)
                d = r.sc.derive()
                result = next(rid for rid in d.s.of_kind("TASK_RESULT")
                              if d.s.record(rid)["target"].get("transformation") == made[0])
                w = Workflow(d)
                self.assertEqual(w.conformance(result).contract[0].write_scope, ("plan.work",))
                task = d.s.record(result)["target"]["task"]
                codes = integration_codes(made[1], d, {"envelope": {"task_id": task}}, one_request=True)
                self.assertNotIn("AUTH_WRITE_SCOPE", codes)


# -- the real Admission (tests 2, 7, 8) -------------------------------------------------------------------------------

from .test_gate_lift_l3c import ITEM_SLOTS, NATIVE as NATIVE_MODES  # noqa: E402
from .test_gate_lift_l7f import Principal  # noqa: E402

TOOL_UNIT = '[[unit]]\nid = "tool"\nkind = "D4"\nscope = [{ path = "tool.py" }]\n'
#: the restoring item: a ``REPAIR`` whose write scope covers ``W`` of the dangling D4 key and meets no D4 region at the
#: head, so lint owes it no EVIDENCE obligation (§13.3) and its route needs no runner (a REVIEW verifier only)
REPAIR = fix_block(write_scope='["tool.py", "ssds.manifest"]', affected='["tool.py", "ssds.manifest"]')


class RealignAtAdmission(Principal):
    """``test_gate_lift_l7f.Principal``'s scratch composition (the real ``Admission`` with a publisher; ``PlanLedger``'s
    accepted plan) without the PEM subject, under a policy naming ``plan.work`` the standing plan and this human the
    D4 owner. Each record is admitted by Admission itself: a foreign move of ``tool``'s scope from ``tool.py`` to
    ``tool2.py``, absorbed; this human's attested ``ABSORB`` with its adoption (SD-69); their attested ``REJECT``
    superseding it (the ``ABSORB`` author's own reassessment, the author being the D4 owner: the upholding, GR26); and
    a foreign deletion of ``tool2.py``, absorbed, leaving the D4 path dangling at the head."""

    EXTRA_UNITS = TOOL_UNIT
    EXTRA_FILES = {"tool.py": "t = 1\n"}
    MODES = NATIVE_MODES

    def extra_policy(self) -> str:
        return f'[workflow]\nstanding_plan = "plan.work"\n[domains.D4]\nowner = "{self.human()}"\n'

    def setUp(self) -> None:
        super().setUp()
        manifest = self.text(".ssds/manifest.toml")
        self.foreign({".ssds/manifest.toml": manifest.replace('{ path = "tool.py" }', '{ path = "tool2.py" }'),
                      "tool2.py": "t = 2\n"})
        got = self.put(self.human_note(), set_ref=False)
        self.assertEqual(got.decision, "ACCEPT", got)
        s = self.state()
        absorption, value = s.current_delta(("tool", "scope"))
        self.target = {"absorption": absorption, "key": ["tool", "scope"]}
        self.absorb = with_id({**record("INTAKE_DISPOSITION", target=self.target, outcome="ABSORB"),
                               "actor": self.human()})
        element = {**self.target, "value": decl_to_json({("tool", "scope"): value})["units"]["tool"]["scope"]}
        got = self.human_records([self.absorb], adopted_deltas=[element])
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.upholding = with_id({**record("INTAKE_DISPOSITION", target=self.target, outcome="REJECT",
                                           supersedes=[self.absorb["id"]]), "actor": self.human()})
        got = self.human_records([self.upholding])
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.foreign({"tool2.py": None})
        got = self.put(self.human_note(), set_ref=False)
        self.assertEqual(got.decision, "ACCEPT", got)

    def human_note(self) -> dict:
        """A human's signed records-only request carrying one distinct report (its provenance keyed by a note), at the
        head; the procedure absorbs a foreign push before it."""

        from ssds.admission.request import request_message

        from ._fixtures import sshsig
        from .test_admission_requests import finding

        self.notes += 1
        rec = with_id({**finding(units=("records",), note=f"l8c {self.notes}"), "actor": self.human()})
        req = self.request([rec], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def candidate_on(self, base: str, files: dict) -> str:
        """``Principal.candidate_on``, where a ``None`` text deletes the path."""

        from ._fixtures import commit, git

        self.branches += 1
        git(self.product, "checkout", "-q", "-b", f"principal-{self.branches}", base)
        for path, text in files.items():
            target = self.product / path
            if text is None:
                target.unlink()
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        cand = commit(self.product, f"principal candidate {self.branches}")
        git(self.product, "checkout", "-q", "-")
        return cand

    def human_records(self, records: list, attest: bool = True, **overrides):
        """An authenticated human's signed records-only request at the head; each human judgment attested
        (§5.10 (f): content of unknown authorship)."""

        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        if attest:
            records = list(records) + [with_id({**record("NON_AUTHORSHIP_ATTESTATION", target={"record": r["id"]},
                                                         outcome="NOT_AUTHOR"), "actor": self.human()})
                                       for r in records if r["kind"] in ("INTAKE_DISPOSITION", "PLAN_ACCEPTANCE")]
        req = self.request(records, base_position=len(self.entries()) - 1, **overrides)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return self.put(req)

    def realign(self) -> list:
        return [o for o in self.wf().obligations if o.kind == "COORDINATE" and "realign" in o.target]

    def fix_change(self) -> dict:
        text = self.text("plans/work.md") + section("fix", REPAIR)
        manifest = self.text(".ssds/manifest.toml") + item_unit("plan.work.fix", "fix").replace("    ", "")
        return {"plans/work.md": text, ".ssds/manifest.toml": manifest}

    def review_x(self, x: str) -> None:
        """An independent reviewer's passing ``REVIEW`` of ``X`` with its own result (l7d's ``Integrating.review``)."""

        from ssds.derivation import transformation_of
        from ssds.derivation.frames import frame_of

        from ._scenario import content
        from .test_gate_lift_l3c import REF

        (review_o,) = [o for o in self.wf().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        reviewer = self.issue_for(review_o)
        s = self.state()
        frame = frame_of(s, transformation_of(s, x))
        basis = [content("plan.work.fix", s.view.rev("plan.work.fix"))] + \
            [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        verdict = self.bind(record("REVIEW", target={"transformation": x}, outcome="PASS",
                                   frame={"transformation": x}, basis=basis), reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": {"claims": [{"claim": REF}], "findings": {"none": "NONE_FOUND"}}}),
                        reviewer)
        got = self.put(self.signed(reviewer, [verdict, own]))
        self.assertEqual(got.decision, "ACCEPT", got)


class EndToEnd(RealignAtAdmission):
    """Test 2: one scratch ledger end to end through the real Admission, with plan acceptance and contract."""

    def test_2_the_chain_from_upholding_to_restoration(self) -> None:
        """R141-R142 (revision 132): the upholding is admitted and the decision derived for the principal; the
        principal's ``AMEND`` integrates in one request (L7f) with a plan change adding a ``REPAIR`` item that can
        perform the restoration on a D4 key (its write scope covers ``W``; the domain test admits it); between the
        ``AMEND`` and the item's ``PLAN_ACCEPTANCE`` the answered decision waits, naming the item, and no next decision
        is derived; the item's integration restores ``v0`` and the chain ends.

        The D4 key is revision 133's dangling path: a lint-clean item whose write scope meets a D4 region at the head
        owes an EVIDENCE obligation (§13.3 coverage), whose discharge needs a runner's realization this scratch
        composition does not stage; ``tool``'s head region is absent, so the restoring write scope ``[tool.py,
        ssds.manifest]`` meets none."""

        (o,) = self.realign()
        self.assertEqual((o.target["after"], o.holder, o.plan), (None, "PRINCIPAL", "plan.work"))
        req, result, amend, x, cand, issued = self.principal(o, files=self.fix_change())
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.section()["integrates"], x, "integrated in the AMEND's own entry (R120)")
        (waiting,) = self.realign()
        readiness = self.wf().readiness(waiting)
        self.assertEqual((waiting.id, readiness.state), (o.id, WAITING))
        self.assertIn(f"awaiting-amendment:{amend['id']}", readiness.waiting_on[0])
        self.assertIn("plan.work.fix (waiting for its PLAN_ACCEPT)", readiness.waiting_on[0])
        s = self.state()
        items = [{"unit": u, "rev": s.view.rev(u)} for u in ("plan.work.fix", "plan.work.item")]
        got = self.human_records([self.plan_acceptance(items=items)])
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.wf()
        (fix,) = [i for i in w.items.all if i.unit == "plan.work.fix"]
        self.assertEqual(w.s.plans.item_lint("plan.work.fix"), ())
        (still,) = self.realign()
        self.assertEqual(still.id, o.id)
        self.assertIn("plan.work.fix (open", w.readiness(still).waiting_on[0])
        task = self.issue_for(fix.obligation)
        restored = self.text(".ssds/manifest.toml").replace('{ path = "tool2.py" }', '{ path = "tool.py" }')
        cand = self.candidate_on(self.head(), {".ssds/manifest.toml": restored})
        head = self.head()
        fx = transformation_id(head, cand)
        rec = record("TASK_RESULT", target={"task": task.envelope["task_id"], "candidate": cand, "base": head,
                                            "transformation": fx}, outcome="COMPLETE", frame={"transformation": fx},
                     fields={"slots": dict(ITEM_SLOTS)})
        got = self.put(self.signed(task, [self.bind(rec, task)]))
        self.assertEqual(got.decision, "ACCEPT", got)
        self.review_x(fx)
        from ssds.dispatcher.requests import integration_request

        got = self.composed().admit(integration_request(task, cand, len(self.entries()) - 1, self.head()))
        self.assertEqual((got.decision, got.reasons), ("ACCEPT", ()), got)
        s = self.state()
        self.assertEqual(s.h.sigma(s.n)[("tool", "scope")], s.h.sigma(self.absorbed_at() - 1)[("tool", "scope")],
                         "v0 restored")
        self.assertEqual(self.realign(), [], "the chain ends: the restoring admission set Σ[k] (R141 (ii))")

    def absorbed_at(self) -> int:
        s = self.state()
        return s.position_of(self.absorb["id"])


class HumanAnswersAtAdmission(RealignAtAdmission):
    """Tests 7 and 8 through the real Admission, on a held realignment decision (after the principal's ``ESCALATE``)."""

    def escalated(self):
        (o,) = self.realign()
        issued = self.issue_for(o)
        from .test_gate_lift_l7f import CLAIMS

        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                  fields={"slots": dict(CLAIMS)}), issued)
        dec = self.bind(record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="ESCALATE",
                               fields={"tasks": []}), issued)
        got = self.put(self.signed(issued, [result, dec]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        (held,) = self.realign()
        self.assertEqual((held.target["after"], held.holder), (dec["id"], "HUMAN"))
        return held, dec

    def test_7_an_agents_answer_does_not_count_a_humans_challenge_does(self) -> None:
        """R142, SD-55's pattern: a held decision answered by an agent does not count (at the derivation owner,
        ``Cases.test_realignment_held_for_a_human_stays_held`` and ``Policy.test_after_escalate``; at the real
        Admission an agent's task for it is not even admissible: its holder is the human, no agent role,
        ``AUTH_ENVELOPE``); an authenticated human's ``CHALLENGE`` with its ``COORDINATION_DECISION`` (Codex's probe,
        repeated on the realignment decision), admitted at the real Admission, counts: the route waits on the
        challenge."""

        held, d1 = self.escalated()
        issued = self.issue_for(held)
        from .test_gate_lift_l7f import CLAIMS

        result = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                  fields={"slots": dict(CLAIMS)}), issued)
        agents = self.bind(record("COORDINATION_DECISION", target={"records": [held.id]}, outcome="CHALLENGE",
                                  fields={"tasks": []}), issued)
        got = self.put(self.signed(issued, [result, agents]))
        self.assertEqual((got.decision, got.reasons), ("REJECT", ("AUTH_ENVELOPE",)), got)
        self.assertNotIn(agents["id"], self.state().records)
        (still,) = self.realign()
        self.assertEqual((still.id, self.wf().readiness(still).state), (held.id, READY))
        objection = with_id({**record("CHALLENGE", target={"record": self.upholding["id"]},
                                      fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"}),
                             "actor": self.human()})
        humans = with_id({**record("COORDINATION_DECISION", target={"records": [held.id]}, outcome="CHALLENGE",
                                   fields={"tasks": []}), "actor": self.human()})
        got = self.human_records([humans, objection], attest=False)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        (waiting,) = self.realign()
        readiness = self.wf().readiness(waiting)
        self.assertEqual((waiting.id, readiness.state), (held.id, WAITING))
        self.assertIn(f"awaiting-challenge:{humans['id']}", readiness.waiting_on[0])
        self.assertIn(objection["id"], readiness.waiting_on[0])

    def test_8_a_humans_amend_on_a_held_decision_is_refused(self) -> None:
        """R143: a human's ``AMEND`` is not admissible until C38 (C8 needs the plan change in the same request, and a
        human has no ``TASK_RESULT`` to carry it): refused ``OBLIGATION_PLAN_CHANGE_MISSING``, the chain stays
        derived. On the parent the decision is not derived (``OBLIGATION_NOT_DERIVED``)."""

        held, _ = self.escalated()
        amend = with_id({**record("COORDINATION_DECISION", target={"records": [held.id]}, outcome="AMEND",
                                  fields={"tasks": []}), "actor": self.human()})
        got = self.human_records([amend], attest=False)
        self.assertEqual(dict(got.refused).get(amend["id"]), ("OBLIGATION_PLAN_CHANGE_MISSING",), got)
        self.assertNotIn(amend["id"], self.state().records)
        (still,) = self.realign()
        self.assertEqual(still.id, held.id)


def adopt_policy(t: RealignAtAdmission, standing: str | None) -> None:
    """A ``RULESET_ADOPTION`` putting a policy with ``standing_plan`` at ``standing`` (removed with None) in force, as
    a lifecycle entry appended under the ledger's own host key with its policy object and a witnessed checkpoint.
    Admission admits no ``RULESET_ADOPTION``, so this controlled transition is a fixture (Codex's
    ``PolicyAdmission.adopt_policy``, L8c build check); it replaces no Admission, Conformance or Reports owner."""

    from ssds.ledger.append import HostKey, append_entry, write_checkpoint
    from ssds.ledger.qualification import FileWitness

    from ._fixtures import entry

    s = t.state()
    old = s.h.ruleset(s.n)
    replacement = "" if standing is None else f'standing_plan = "{standing}"'
    data = t.text(".ssds/policy.toml").replace('standing_plan = "plan.work"', replacement).encode()
    digest = "sha256:" + hashlib.sha256(data).hexdigest()
    rec = record("RULESET_ADOPTION", target=None, actor=t.human(),
                 fields={"system": old["system"], "policy": digest, "analyzers": ["ssds.analyzer.python/1"]})
    last = t.entries()[-1]
    key = HostKey.from_private_bytes((t.home.root / "keys" / "admission" / "demo.ed25519").read_bytes())
    made = append_entry(t.ledger, entry("demo", last.position + 1, last.digest, key, lifecycle=rec, obs=t.head()), key,
                        last.commit, objects={digest: data})
    write_checkpoint(FileWitness(t.home.witness_root), made.checkpoint)


class InvestigatorAtAdmission(RealignAtAdmission):
    """Test 3 (l), revision 136 (L8c build check, Codex B1; Codex's ``InvestigatorAdmission`` probe): on the dangling-D4
    fixture, the principal's signed ``AMEND`` adding a contractless ``INVESTIGATE`` item in place of the restoring
    ``REPAIR`` is admitted and integrates; with no capable restoring item the next decision is owed at once."""

    def test_l_investigation_is_not_restoration(self) -> None:
        files = self.fix_change()
        files["plans/work.md"] = files["plans/work.md"].replace(
            REPAIR, fix_block(kind="INVESTIGATE", write_scope=None, affected='["tool.py", "ssds.manifest"]'))
        (o,) = self.realign()
        req, result, dec, x, cand, issued = self.principal(o, files=files)
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
        self.assertEqual(self.section()["integrates"], x)
        w = self.wf()
        self.assertEqual(w.s.plans.item_lint("plan.work.fix"), ())
        (current,) = self.realign()
        self.assertEqual((current.target["after"], w.readiness(current).state), (dec["id"], READY),
                         "no capable restoring item: the next decision is owed at once")


class PolicyAtAdmission(RealignAtAdmission):
    """Test 4's issue-time cases, revision 136 (L8c build check, Codex B2 and B3): the principal's ``AMEND`` task is
    issued under P, ``standing_plan`` moves to Q or to none, and its signed request goes through the real Admission.
    The request is admitted and its plan change integrates; the result's system contract is P's; the ``AMEND``
    counts (R142's "who may answer": bound to an envelope issued while the principal held the decision), and the
    decision waits on its restoring item. A decision issued after the change carries Q's plan, or the human's."""

    def issue_then_switch(self, standing: str | None):
        (o,) = self.realign()
        self.assertEqual((o.holder, o.plan), ("PRINCIPAL", "plan.work"))
        req, result, dec, x, cand, issued = self.principal(o, files=self.fix_change())
        adopt_policy(self, standing)
        (now,) = self.realign()
        expected = ("PRINCIPAL", standing) if standing else ("HUMAN", None)
        self.assertEqual((now.id, now.holder, now.plan), (o.id, *expected), "issued after the change: Q's or the human's")
        got = self.put(req)
        return o, got, result, dec, x

    def test_4_issued_under_p_submitted_under_q_or_none(self) -> None:
        for standing in ("plan.other", None):
            with self.subTest(standing=standing):
                if standing is None:  # a fresh ledger per case
                    self.tearDown()
                    self.setUp()
                o, got, result, dec, x = self.issue_then_switch(standing)
                self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
                self.assertEqual(set(got.admitted), {result["id"], dec["id"]})
                self.assertEqual(self.section()["integrates"], x, "the plan change integrates")
                w = self.wf()
                self.assertEqual(w.conformance(result["id"]).contract[0].write_scope, ("plan.work",), "P's contract")
                (waiting,) = self.realign()
                readiness = w.readiness(waiting)
                self.assertEqual((waiting.id, readiness.state), (o.id, WAITING), "the AMEND counts")
                self.assertIn(f"awaiting-amendment:{dec['id']}", readiness.waiting_on[0])
                self.assertIn("plan.work.fix", readiness.waiting_on[0])

    def test_4_a_principal_envelope_issued_while_the_human_held_it_cannot_count(self) -> None:
        """With no standing plan the decision's holder is the human: a principal-role envelope for it is not
        issuable (``AUTH_ENVELOPE``), so no non-human answer under it can count (R143, revision 136)."""

        adopt_policy(self, None)
        (o,) = self.realign()
        self.assertEqual(o.holder, "HUMAN")
        req, result, dec, *_ = self.principal(o, files=self.fix_change())
        got = self.put(req)
        self.assertEqual((got.decision, got.reasons), ("REJECT", ("AUTH_ENVELOPE",)), got)
        (still,) = self.realign()
        self.assertEqual((still.id, self.wf().readiness(still).state), (o.id, READY))


class RecoveryAtAdmission(RealignAtAdmission):
    """Test 3 (k) through the real Admission (revision 136; L8c build check, Codex B3): the realignment ``AMEND``'s
    integration is fenced by a takeover (l7f's ``Reapply``), the fence ``ACCEPT``ed; ``standing_plan`` moves P->Q or
    P->none; the re-apply coordination keeps P and its id, and its own ``AMEND`` is a signed request the real
    Admission admits, judged against P (R91, R141's resolver)."""

    def fenced_reapply(self):
        from ssds.admission.request import PublicationWaiting

        from .test_gate_lift_l7e import PAUSED, WAIT
        from .test_gate_lift_l7f import Reapply

        (o,) = self.realign()
        req, result, amend, x, cand, issued = self.principal(o, files=self.fix_change())
        with PAUSED:  # a crash before its publisher's compare-and-swap (§22.3)
            got = self.composed().admit(req)
        self.assertEqual((got.decision, self.section()["integrates"]), ("ACCEPT", x), got)
        n = got.position
        other = self.composed(set_ref=False)
        with self.assertRaises(PublicationWaiting):
            other.admit(self.human_note())
        self.now += WAIT
        other.admit(self.human_note())  # the takeover fences n
        attention = Reports(self.wf()).fence_attention(n).id
        decided = other.admit(Reapply.fence_decision(self, attention, "ACCEPT"))
        if decided.refused:  # refused NOT_SETTLED, its own entry settling n (R78): decided again
            decided = other.admit(Reapply.fence_decision(self, attention, "ACCEPT"))
        self.assertEqual(decided.refused, (), decided)
        (reapply,) = [c for c in self.wf().obligations if c.kind == "COORDINATE" and "reapply" in c.target]
        self.assertEqual(reapply.plan, "plan.work")
        return n, reapply

    def test_k_the_reapply_amend_through_the_real_admission(self) -> None:
        for standing in ("plan.other", None):
            with self.subTest(standing=standing):
                if standing is None:
                    self.tearDown()
                    self.setUp()
                n, before = self.fenced_reapply()
                adopt_policy(self, standing)
                w = self.wf()
                (after,) = [c for c in w.obligations if c.kind == "COORDINATE" and "reapply" in c.target]
                self.assertEqual((after.id, after.plan, after.target["plan"]), (before.id, "plan.work", "plan.work"))
                self.assertEqual(Reports(w)._admission_plan(n), "plan.work")
                req, result, amend, x, cand, issued = self.principal(after, files=self.amended("Re-applied."))
                got = self.composed(set_ref=False).admit(req)
                self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
                self.assertEqual(self.section()["integrates"], x)
                w = self.wf()
                self.assertEqual(w.conformance(result["id"]).contract[0].write_scope, ("plan.work",), "judged against P")
                self.assertEqual(Reports(w).fence_coordination_state(after)[0], "answered")


class Untested(unittest.TestCase):
    """Same-family build check N1 (L8c/L8d): rules correct by probe, now each discriminated by a test."""

    def test_a_refused_plan_change_owes_the_next_decision(self) -> None:
        """R142: "A refused change owes the next decision at once"."""

        r = Realign()
        d1, change, _ = r.answer(r.decision(), "AMEND", plan_change=r.adding(fix_block()))
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        r.refuse(change)
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))

    def test_a_decline_answers_nothing(self) -> None:
        """R142: "Every other outcome answers nothing, as for ``pem.stale_binding``" (disclosed: Admission admits it)."""

        r = Realign()
        r.answer(r.decision(), "DECLINE")
        self.assertEqual(route(r), ("OWE", None, PRINCIPAL_ROLE))

    def test_with_no_standing_plan_at_issue_only_a_humans_answer_counts(self) -> None:
        """R142/R143 (revision 136): with no standing plan the human holds the decision, so an agent's envelope issued
        then is no principal's and its answer does not count; a human's does."""

        r = Realign(standing=None)
        o = r.decision()
        self.assertEqual(o.holder, HUMAN_ROLE)
        r.answer(o, "CHALLENGE", actor=PRINCIPAL)
        self.assertEqual(route(r), ("OWE", None, HUMAN_ROLE))
        d1, _, _ = r.answer(o, "CHALLENGE", actor=HUMAN_B)
        self.assertEqual(route(r), ("OWE", d1["id"], HUMAN_ROLE))

    def test_an_unbound_agent_answer_does_not_count(self) -> None:
        """R142 (revision 136): a non-human answer counts only bound to an envelope for this decision."""

        r = Realign()
        r.answer(r.decision(), "CHALLENGE", bound=False)
        self.assertEqual(route(r), ("OWE", None, PRINCIPAL_ROLE))

    def test_only_a_same_actor_same_request_challenge_holds(self) -> None:
        """R142: the route waits while "a ``CHALLENGE`` record co-submitted by the same actor in the same request is
        open": another actor's challenge in the request, or the same actor's earlier one, holds nothing."""

        r = Realign()
        o = r.decision()
        r.counter += 1
        binding = fresh(PRINCIPAL, "c-other", obligation=o.id)
        data = json.dumps({"envelope": {"task_id": "c-other", "obligation_id": o.id,
                                        "issued_at_position": r.issue()}}, sort_keys=True).encode()
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        r.sc.objects.setdefault(r.sc.position, {})[digest] = data
        binding["envelope"] = digest
        dec = judgment("COORDINATION_DECISION", {"records": [o.id]}, "CHALLENGE", actor=PRINCIPAL, actor_class="AGENT",
                       fields={"tasks": []}, binding=binding)
        r.sc.admit(dec, challenge({"record": r.upholding["id"]}, actor=agent("other")))
        self.assertEqual(route(r), ("OWE", dec["id"], PRINCIPAL_ROLE), "another actor's challenge")
        e = Realign()
        e.sc.admit(challenge({"record": e.upholding["id"]}, actor=PRINCIPAL))
        d1, _, _ = e.answer(e.decision(), "CHALLENGE")
        self.assertEqual(route(e), ("OWE", d1["id"], PRINCIPAL_ROLE), "an earlier challenge")

    def test_only_items_the_change_added_or_r2_revised(self) -> None:
        """R142: a capable item already in the plan (added by another change), and an ``AMEND`` editing only the
        Objective: the change adds or revises no restoring item, so the next decision is owed at once."""

        r = Realign()
        r.integrate(Restoring.change(r, r.adding(fix_block())))
        d1, _ = r.amended(r.decision(), r.revising("Adaptive solver.", "Adaptive solver, realigned."))
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))

    def test_ended_otherwise_closes_the_item(self) -> None:
        """R142: an obligation derived for the revision and no longer derived while the revision stays (its plan
        acceptance superseded) is "ended otherwise": closed, the next decision owed."""

        r = Realign()
        d1, _ = r.amended(r.decision(), r.adding(fix_block()))
        acc = r.accept_plan()
        self.assertIn("plan.work.fix", [i.unit for i in r.w().items.all])
        self.assertEqual(route(r), ("WAIT", None, "awaiting-amendment"))
        rej = judgment("PLAN_ACCEPTANCE", acc["target"], "REJECTED", actor=OWNER, supersedes=[acc["id"]],
                       basis=acc.get("basis"), fields=acc["fields"])
        r.sc.admit(*attested(rej))
        self.assertNotIn("plan.work.fix", [i.unit for i in r.w().items.all])
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))


class PemMetadataAtAdmission(RealignAtAdmission):
    """Same-family N1's last rule (R141, re-check same-family N6): the ``pem.unavailable`` attention of a
    realignment-bound result reads its plan through the historical resolver (the decision is outside the binding
    index). ``RealignAtAdmission`` with L3d's PEM subject, its reader ``UNREADABLE``; the principal's result states a
    memory uncertainty (l7f's ``UNCERTAIN``), so step 7 admits it records-only."""

    EXTRA_UNITS = TOOL_UNIT + '[[unit]]\nid = "pem"\nkind = "D4"\nscope = [{ path = "PROJECT-ENGINEERING-MEMORY.md" }]\n'

    @property
    def EXTRA_FILES(self):  # noqa: N802 - PlanLedger's hook
        from .test_gate_lift_l2a import ROOT_PATH, family, memory

        return {"tool.py": "t = 1\n", ROOT_PATH: memory(family("FF-001"))}

    MODES = {"pem": {"mode": "UNGOVERNED"}, **NATIVE_MODES}

    def extra_policy(self) -> str:
        from ssds.ledger.read import human_key_id

        return super().extra_policy() + f'[pem]\nacceptors = ["{human_key_id(self.public)}"]\n'

    def test_the_attentions_plan_is_the_issue_times(self) -> None:
        from .test_gate_lift_l7f import UNCERTAIN

        (o,) = self.realign()
        self.assertNotIn(o.id, self.wf().binding_index())
        req, result, amend, *_ = self.principal(o, files=self.fix_change(), slots=UNCERTAIN)
        got = self.put(req)
        self.assertIn(result["id"], got.admitted, got)
        w = self.wf()
        found = [a for obligation, a, _ in w.unavailable if obligation == o.id]
        self.assertTrue(found, "the result's route-2 memory uncertainty derives its attention")
        self.assertEqual(found[0].plan, "plan.work")


def partition(r: Realign, decision, parts: list) -> dict:
    """The principal's ``PARTITION`` answering a route decision (§13.7; reading E32)."""

    spec = json.dumps({"parts": [{"obligations": o, "write_scope": w} for o, w in parts], "order": []},
                      sort_keys=True).encode()
    digest = "sha256:" + hashlib.sha256(spec).hexdigest()
    r.counter += 1
    rec = record("COORDINATION_DECISION", target={"records": [decision.id]}, outcome="PARTITION", actor=PRINCIPAL,
                 actor_class="AGENT", fields={"tasks": []})
    rec["binding"] = fresh(PRINCIPAL, f"coord-p{r.counter}")
    rec["refs"] = [{"store": "LEDGER", "digest": digest, "media_type": "application/json"}]
    rec = with_id(rec)
    r.sc.objects[r.sc.position] = {digest: spec}
    r.sc.admit(rec)
    return rec


class LastSetter(unittest.TestCase):
    """Test 5: R141 (ii), the last admission that set ``Σ[k]``; ``v0`` absent; a frame."""

    def test_each_later_setter_ends_it(self) -> None:
        """An authored setter, a records-only adoption (``Cases``), an overtaken authored integration, and a later
        authored admission that is then fenced (same-family N7) each end (ii)."""

        from .test_gate_lift_l8a import Graph

        r = Realign(files={"extra.md": "e\n"})
        g = Graph()
        third = r.sc.manifest.replace(WIDE, 'scope = [{ prefix = "src/" }, { path = "more.md" }, { path = "extra.md" }]')
        b = r.sc.head
        cand = r.sc.add_tree(tree(r.sc.files, third))
        n = r.integrate((transformation_id(b, cand), cand, third))
        g.parent[cand] = b
        foreign = r.sc.add_tree(tree({**r.sc.files, "notes.md": "n\n"}, r.sc.manifest))
        g.parent[foreign] = b  # a push on B_n overtakes n
        r.sc.observe(foreign)
        from ssds.derivation.publication import OVERTAKEN, publication_at

        d = r.sc.derive(ancestry=g.ancestry)
        self.assertEqual(publication_at(d.s.h, d.s.n).classes.get(n), OVERTAKEN)
        self.assertEqual([o for o in Workflow(d).obligations if "realign" in o.target], [], "overtaken: still folded")
        f = Realign(files={"extra.md": "e\n"})
        b = f.sc.head
        cand = f.sc.add_tree(tree(f.sc.files, third))
        n = f.integrate((transformation_id(b, cand), cand, third))
        f.sc.fence(n)
        d = f.sc.derive()
        self.assertIn(n, d.s.fences)
        self.assertEqual([o for o in Workflow(d).obligations if "realign" in o.target], [], "fenced: Σ still folds it")

    def test_with_v0_absent_the_restoration_removes_the_key(self) -> None:
        """R141: "``v0`` ... may be absent: the restoring change then removes the key". A key absent at genesis
        (``src``'s ``role``) set foreign and adopted: ``view_v0`` has no such key, and ``W`` is ``{src, ssds.manifest}``
        (test 3 (c))."""

        r = new_unit()
        rep = r.reports()
        (duty,) = rep.realignment_duties()
        self.assertEqual(duty.key, ("extra", "scope"))
        self.assertIsNone(duty.v0)
        head, restored, written = rep.restoration(duty)
        self.assertIn(("extra", "scope"), head.structure.decl)
        self.assertNotIn(("extra", "scope"), restored.structure.decl)
        self.assertEqual(written, {"extra", "ssds.manifest", "ssds.unclassified"}, "more.md released")
        self.assertEqual(r.w().briefing.realignment(r.decision())["v0"], {"state": "ABSENT"})

    def test_a_frame_derives_none_and_ends_none(self) -> None:
        """R141: "Derived in the admitted state only ... a frame's candidate never ends or starts one"."""

        from ssds.derivation import Support
        from ssds.derivation.frames import frame_state

        r = Realign()
        manifest = r.sc.manifest.replace(WIDE, NARROW)
        b = r.sc.head
        cand = r.sc.add_tree(tree(r.sc.files, manifest))
        x = transformation_id(b, cand)
        result = record("TASK_RESULT", target={"task": "t-frame", "candidate": cand, "transformation": x, "base": b},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x})
        result["binding"] = fresh(agent("maker"), "t-frame")
        r.sc.admit(with_id(result))
        d = r.sc.derive()
        self.assertEqual(len(r.decisions(Workflow(d))), 1, "the admitted state keeps it")
        framed = Support(frame_state(d.s.h, d.s.n, x, d.s))
        self.assertEqual([o for o in Workflow(framed).obligations if "realign" in o.target], [])


class Challenge(unittest.TestCase):
    """Test 6: R142's ``CHALLENGE``."""

    def test_with_a_record_it_waits_then_dismissal_or_upholding(self) -> None:
        r = Realign()
        d1, _, (made,) = r.answer(r.decision(), "CHALLENGE", challenges=[{"record": r.upholding["id"]}])
        o = r.decision()
        self.assertEqual(o.target["after"], None)
        self.assertIn(made["id"], r.w().readiness(o).waiting_on[0], "the challenge record is named")
        dismissed(r, made)
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))
        u = Realign()
        _, _, (made,) = u.answer(u.decision(), "CHALLENGE", challenges=[{"record": u.upholding["id"]}])
        dismissed(u, made, "UPHELD")
        self.assertIsNone(route(u), "the upholding relieved: (i) ends")

    def test_with_no_record_the_next_decision_is_owed_at_once(self) -> None:
        """Codex N4, same-family N5: ``_settled``'s challenge rule (false for an empty list) is not reused."""

        r = Realign()
        d1, _, _ = r.answer(r.decision(), "CHALLENGE")
        self.assertEqual(route(r), ("OWE", d1["id"], PRINCIPAL_ROLE))

    def test_an_upholding_with_an_open_challenge_stays_standing_adverse(self) -> None:
        """R141 (i): standing as ``stands_adverse`` reads it, not ``stands`` (``BLOCKED`` by an open blocking challenge).
        A pin: this passes on the parent."""

        r = Realign()
        r.sc.admit(challenge({"record": r.upholding["id"]}))
        d = r.sc.derive()
        self.assertEqual(d.s.status1(r.upholding["id"]), "BLOCKED")
        self.assertTrue(d.j.stands_adverse(r.upholding["id"]))
        self.assertFalse(d.j.stands(r.upholding["id"]))


class NoDuty(unittest.TestCase):
    """Test 9: no duty arises. Pins: each passes on the parent."""

    def test_no_upholding(self) -> None:
        self.assertEqual(Realign(uphold=False).decisions(), [])

    def test_an_adverse_disposition_not_the_owners(self) -> None:
        r = Realign(upholder=HUMAN_B)
        self.assertIn(r.upholding["id"], r.sc.derive().s.records)
        self.assertEqual(r.decisions(), [])

    def test_the_absorb_authors_reassessment_owner_only_later(self) -> None:
        """Re-check same-family N6: an admitted adverse disposition superseding the ``ABSORB`` by its author, who
        becomes the D4 owner only later: the owner is read at the disposition's own admission position."""

        r = Realign(owner=HUMAN_B, upholder=HUMAN)  # HUMAN authored the ABSORB; HUMAN_B owns D4 when it is admitted
        self.assertIn(r.upholding["id"], r.sc.derive().s.records, "admitted: the case is not vacuous")
        adopt(r.sc, policy(d4_owner=HUMAN))
        d = r.sc.derive()
        self.assertEqual(d.j.owner(r.upholding), HUMAN, "HUMAN owns D4 now")
        self.assertEqual(r.decisions(), [])

    def test_a_later_foreign_delta_on_k(self) -> None:
        """No upholding, then a later foreign delta on ``k``: its own intake object, never a realignment."""

        r = Realign(uphold=False, files={"extra.md": "e\n"})
        r.sc.manifest = r.sc.manifest.replace(WIDE, 'scope = [{ prefix = "src/" }, { path = "more.md" }, '
                                                    '{ path = "extra.md" }]')
        r.sc.absorb({})
        self.assertEqual(r.decisions(), [])


class Brief(unittest.TestCase):
    """A-G4: the decision's brief and ``explain`` show ``k``, ``v0``, the observed ``decl(T_n)[k]``, the adopting
    admission ``m``, the upholding record, the chain's earlier answers and, while it waits, the restoring items."""

    def test_the_brief_and_explain(self) -> None:
        from ssds.derivation.queries import explain

        from .test_briefs import renderer

        r = Realign()
        d1, _, (made,) = r.answer(r.decision(), "CHALLENGE", challenges=[{"record": r.upholding["id"]}])
        dismissed(r, made)
        d2, _ = r.amended(r.decision(), r.adding(fix_block()))
        w = r.w()
        o = r.decision(w)
        shown = explain(w, o.id)["realignment"]
        self.assertEqual((shown["key"], shown["v0"], shown["observed"], shown["adopting"], shown["upholding"]),
                         (list(KEY), {"state": "PRESENT", "value": [{"prefix": "src/"}]},
                          {"state": "PRESENT", "value": [{"prefix": "src/"}, {"path": "more.md"}]}, r.m,
                          r.upholding["id"]))
        self.assertEqual([a["record"] for a in shown["answers"]], [d1["id"], d2["id"]])
        self.assertEqual(shown["restoring"], ["plan.work.fix"])
        text = renderer(w).brief(o).text
        for fact in (f"realignment of src.scope", f"at admission {r.m}", r.upholding["id"], d1["id"], d2["id"],
                     "restoring items: plan.work.fix", '"prefix": "src/"', '"path": "more.md"'):
            self.assertIn(fact, text)


class OwnerChange(unittest.TestCase):
    """Test 10 (re-check same-family B2): a duty that exists survives a later change of the domain's owner."""

    def test_the_duty_survives(self) -> None:
        r = Realign()
        before = r.decision()
        adopt(r.sc, policy(d4_owner=HUMAN_B))
        self.assertEqual(r.sc.derive().j.owner(r.upholding), HUMAN_B)
        self.assertEqual(r.decision().id, before.id)


if __name__ == "__main__":
    unittest.main()
