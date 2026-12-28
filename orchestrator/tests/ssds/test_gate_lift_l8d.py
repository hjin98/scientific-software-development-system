"""Gate-lift plan §4.10, L8d: S-3's two ``INTAKE`` steps, the iteration bound, F-e's wait, the real-ledger readiness and
the classifier version (readings R144-R149; the register's S-3 row, SD-116; GR17-GR19).

For an intake object ``o`` (a quarantined delta, a foreign change) derivation derives two ``INTAKE`` obligations of one
kind and target, told apart by ``params``: the investigator step, today's identity (no ``params``), held by the
investigator; and the disposition step, ``params {step: dispose}``, held by the human, derived once a classification
bearing on ``o`` and admitted at or after ``o``'s position stands (R144, R146). The investigator step is discharged by
such a classification or by a standing disposition of ``o``, its readiness ``ANSWERED`` while discharged (re-derived at
each head); undischarged it is ``READY`` until ``flow("budget")`` results have left it so, then waits (R145). A delta
whose run no absorption began waits with no attention (R147, an interim deviation for L8m). Every ``INTAKE`` brief's
governing-version section names the classifier version, from one source (R149).

Most cases run the real derivation on scenario ledgers (``test_phase_g_step2d``'s ``quarantining``: one foreign change
and the delta it began). Tests 2, 3 and 7 run the real ``Admission``, Dispatcher issue path and ``open_task``
(``test_phase_f_step8a.Fixture``). Expected values come from the plan's R144-R149 text and the S-3 row's ten cases
(``qualification/ssds80/models/cases_gl_intake.py``, cited by name), never from the code under test. The case
``non_standing_absorb_discharges_nothing`` is carried to L8f whole (an agent's ``ABSORB`` of a foreign change, S-2);
``unanswerable_delta_waits_with_human_attention``'s ``HUMAN_ATTENTION`` assertion is carried to L8m (R147's wait is
built in its place); the foreign forms of ``standing_disposition_discharges_both`` and
``disposition_without_classification_ends_investigation`` are carried to L8f. L8f built them
(``test_gate_lift_l8f.CarriedS3``) and lifted R146's wait (R165): a foreign change's disposition step is now ``READY``
at once, as a delta's is (the pins of ``Cases.test_classification_moves_intake_to_a_human`` and ``ForeignChange``).
"""

from __future__ import annotations

import types
import unittest
from unittest import mock

from ssds.derivation import Workflow
from ssds.derivation.workflow import ANSWERED, HUMAN, INVESTIGATOR, READY, WAITING, make
from ssds.dispatcher.schedule import ready

from ._fixtures import chain_of, record
from ._scenario import HUMAN_B, OWNER, Scenario, adjudication, agent, attested, challenge, fresh, judgment
from .test_phase_g_step2b import DOC, FILES, digest
from .test_phase_g_step2d import quarantining

#: R145's budget wait and R147's F-e wait (plan text)
BUDGET = "its budget is spent ({n} results without a standing classification); its escalation's human attention waits " \
         "on L8m (C37)"
FE = "nothing can classify or dispose it (F-e); its human attention waits on L8m"
#: R33's wait, removed by R148
R33 = ("its task cannot close: the investigator step has no completion rule (GR17), and on a real shadow ledger its "
       "closing TASK_RESULT is refused at the boundary (F1)")


class Object:
    """A scenario with ``quarantining``'s foreign change (position 1) and its delta ``(doc.a, scope)``."""

    def __init__(self, budget: int | None = None) -> None:
        policy = None if budget is None else f"schema = 1\n[workflow]\nbudget = {budget}\n"
        self.sc = Scenario(DOC, {**FILES, "notes.md": "n\n"}, policy=policy)
        quarantining(self.sc)
        self.a = digest(self.sc, 1)
        self.delta = {"absorption": self.a, "key": ["doc.a", "scope"]}
        self.change = {"change": self.a}
        self.counter = 0

    def w(self) -> Workflow:
        return Workflow(self.sc.derive())

    def steps(self, target: dict, w: Workflow | None = None) -> dict:
        """step -> obligation, for the ``INTAKE`` obligations of ``target`` ("investigate" for no params)."""

        w = w or self.w()
        return {o.params.get("step", "investigate"): o for o in w.obligations
                if o.kind == "INTAKE" and o.target == target}

    def summary(self, target: dict) -> tuple:
        """The S-3 model's digest (``intake_gl.summary``) read off the real derivation: each step with its holder and
        whether it is discharged, and its wait where it waits on F-e."""

        w = self.w()
        out = []
        for step, o in self.steps(target, w).items():
            holder = {INVESTIGATOR: "investigator", HUMAN: "human"}[o.holder]
            out.append((step, holder, w.discharge(o) == "DISCHARGED"))
        return tuple(sorted(out))

    def classify(self, target: dict, actor: str = OWNER, supersedes=()) -> dict:
        """An attested human's ``INTAKE_CLASSIFICATION`` (an advisory record, no independence requirement)."""

        rec = judgment("INTAKE_CLASSIFICATION", target, "PROPOSED", actor=actor, fields={"kind": "D3"},
                       supersedes=supersedes)
        self.sc.admit(rec)
        return rec

    def dispose(self, outcome: str = "REJECT", actor: str = OWNER) -> dict:
        rec = judgment("INTAKE_DISPOSITION", self.delta, outcome, actor=actor)
        self.sc.admit(*attested(rec))
        return rec

    def result(self, o, outcome: str = "INCONCLUSIVE") -> dict:
        """The investigator's ``TASK_RESULT`` bound to the step, carrying no classification (§12.3's outcomes)."""

        from ssds.ledger.read import with_id

        self.counter += 1
        actor = agent(f"investigator-{self.counter}")
        rec = record("TASK_RESULT", target={"task": f"intake-{self.counter}"}, outcome=outcome, actor=actor,
                     actor_class="AGENT", fields={"slots": {"claims": {"none": "NONE_MADE"},
                                                            "findings": {"none": "NONE_FOUND"},
                                                            "unverified_assumptions": {"none": "NONE_MADE"}}})
        rec["binding"] = fresh(actor, f"intake-{self.counter}", obligation=o.id)
        rec = with_id(rec)
        self.sc.admit(rec)
        return rec


class Cases(unittest.TestCase):
    """Test 1: the ten S-3 cases (``cases_gl_intake.py``) at the real derivation, in the forms R144-R147 name."""

    def test_investigator_step_alone_before_classification(self) -> None:
        """S-3 ``investigator_step_alone_before_classification`` (GR17), both forms: the investigator step alone,
        undischarged and ``READY`` (R148: no R33 wait)."""

        for form in ("delta", "change"):
            with self.subTest(form):
                ob = Object()
                target = getattr(ob, form)
                self.assertEqual(ob.summary(target), (("investigate", "investigator", False),))
                (o,) = ob.steps(target).values()
                self.assertEqual((o.params, ob.w().readiness(o)), ({}, ob.w().readiness(o)))
                self.assertEqual(ob.w().readiness(o).state, READY)

    def test_classification_moves_intake_to_a_human(self) -> None:
        """S-3 ``classification_moves_intake_to_a_human`` (SD-116), the delta form: the disposition step derived,
        held by the human, ``READY`` at once; the investigator step discharged, ``ANSWERED``. The foreign form: the
        disposition step derived and ``READY`` at once too, R146's wait lifted by S-2 (L8f, R165)."""

        ob = Object()
        ob.classify(ob.delta)
        self.assertEqual(ob.summary(ob.delta), (("dispose", "human", False), ("investigate", "investigator", True)))
        w = ob.w()
        steps = ob.steps(ob.delta, w)
        self.assertEqual(steps["dispose"].params, {"step": "dispose"})
        self.assertEqual((w.readiness(steps["dispose"]).state, w.readiness(steps["investigate"]).state),
                         (READY, ANSWERED))
        ob.classify({"paths": [".ssds/manifest.toml"]})
        w = ob.w()
        steps = ob.steps(ob.change, w)
        self.assertEqual(w.readiness(steps["dispose"]), type(w.readiness(steps["dispose"]))(READY, ()))
        self.assertEqual(w.readiness(steps["investigate"]).state, ANSWERED)

    def test_inconclusive_result_does_not_move_intake(self) -> None:
        """S-3 ``inconclusive_result_does_not_move_intake`` (SD-116: the classification is the trigger, not the
        result), both forms."""

        for form in ("delta", "change"):
            with self.subTest(form):
                ob = Object()
                target = getattr(ob, form)
                (o,) = ob.steps(target).values()
                ob.result(o)
                self.assertEqual(ob.summary(target), (("investigate", "investigator", False),))
                self.assertEqual(ob.w().readiness(o).state, READY, "the next iteration")

    def test_stale_classification_does_not_move_a_new_change(self) -> None:
        """S-3 ``stale_classification_does_not_move_a_new_change`` (GR19, narrowed by position), the foreign form: a
        classification admitted before the change judged older bytes."""

        ob = Object()
        early = ob.classify({"paths": ["notes.md"]})
        ob.sc.absorb({"notes.md": "n2\n"})
        later = {"change": digest(ob.sc, ob.sc.position - 1)}
        self.assertEqual(ob.summary(later), (("investigate", "investigator", False),))
        from ssds.derivation.queries import explain

        w = ob.w()
        (o,) = ob.steps(later, w).values()
        shown = [c["record"] for c in explain(w, o.id)["intake"]["classifications"]]
        self.assertEqual(shown, [early["id"]], "shown (GR19), moving nothing")

    def test_superseded_classification_moves_nothing(self) -> None:
        """S-3 ``superseded_classification_moves_nothing``, both forms: superseded by a record that does not stand
        (one an open blocking challenge holds), the original moves nothing."""

        for form, target in (("delta", None), ("change", {"paths": [".ssds/manifest.toml"]})):
            with self.subTest(form):
                ob = Object()
                t = target or ob.delta
                first = ob.classify(t)
                second = ob.classify(t, supersedes=[first["id"]])
                ob.sc.admit(challenge({"record": second["id"]}))
                d = ob.sc.derive()
                self.assertEqual((d.j.stands(first["id"]), d.j.stands(second["id"])), (False, False))
                self.assertEqual(ob.summary(getattr(ob, form)), (("investigate", "investigator", False),))

    def test_standing_disposition_discharges_both(self) -> None:
        """S-3 ``standing_disposition_discharges_both`` (SD-116), the delta form with an adverse disposition standing by
        existence (R146): both steps discharged."""

        ob = Object()
        ob.classify(ob.delta)
        ob.dispose("REJECT", actor=agent("someone"))  # adverse: stands by existence, needing no independence
        self.assertEqual(ob.summary(ob.delta), (("dispose", "human", True), ("investigate", "investigator", True)))
        w = ob.w()
        self.assertEqual({w.readiness(o).state for o in ob.steps(ob.delta, w).values()}, {ANSWERED})

    def test_disposition_without_classification_ends_investigation(self) -> None:
        """S-3 ``disposition_without_classification_ends_investigation``, the delta form: a standing adverse
        disposition with no classification discharges the investigator step; no disposition step is derived."""

        ob = Object()
        ob.dispose("ARCHIVE")
        self.assertEqual(ob.summary(ob.delta), (("investigate", "investigator", True),))

    def test_unanswerable_delta_waits_with_human_attention(self) -> None:
        """S-3 ``unanswerable_delta_waits_with_human_attention`` (F-e), as R147 builds it: the investigator step waits
        with R147's text and derives no attention (the case's ``HUMAN_ATTENTION`` is carried to L8m)."""

        sc = Scenario(DOC, FILES)
        sc.manifest = "schema = [\n"
        sc.absorb({})
        w = Workflow(sc.derive())
        delta = next(o for o in w.obligations if o.kind == "INTAKE" and "absorption" in o.target)
        self.assertEqual(delta.target["absorption"], "")
        self.assertEqual(w.readiness(delta), type(w.readiness(delta))(WAITING, (FE,)))
        self.assertFalse([o for o in w.obligations if o.kind == "HUMAN_ATTENTION" and delta.id in o.target_json])

    def test_ended_delta_derives_no_intake(self) -> None:
        """S-3 ``ended_delta_derives_no_intake``, the delta form: a delta adopted by an ``ABSORB`` is no intake object;
        both steps end with it."""

        from ssds.content import decl_to_json

        from ._fixtures import admission_body

        ob = Object()
        ob.classify(ob.delta)
        self.assertEqual(set(ob.steps(ob.delta)), {"investigate", "dispose"})
        absorption, value = ob.sc.derive().s.current_delta(("doc.a", "scope"))
        element = {**ob.delta, "value": decl_to_json({("doc.a", "scope"): value})["units"]["doc.a"]["scope"]}
        absorb = judgment("INTAKE_DISPOSITION", ob.delta, "ABSORB")
        ob.sc.entries.append(admission_body(ob.sc.position, ob.sc.head, ob.sc.head, records=attested(absorb),
                                            deltas=[element]))
        self.assertEqual(ob.steps(ob.delta), {})


class IterationBound(unittest.TestCase):
    """Test 4: R145's iteration bound, and the revert of ``ANSWERED`` (R145's sole rule)."""

    def test_the_budget(self) -> None:
        """Results without a classification leave the step ``READY`` until ``flow("budget")`` of them, then it waits
        with R145's text, derives no attention, and is absent from ``schedule.ready``: the default budget (3) and 1."""

        for budget in (None, 1):
            with self.subTest(budget=budget):
                ob = Object(budget)
                (o,) = ob.steps(ob.delta).values()
                spend = 3 if budget is None else budget
                for n in range(spend):
                    self.assertEqual(ob.w().readiness(o).state, READY, f"after {n}")
                    ob.result(o)
                w = ob.w()
                self.assertEqual(w.readiness(o), type(w.readiness(o))(WAITING, (BUDGET.format(n=spend),)))
                self.assertFalse([a for a in w.obligations if a.kind == "HUMAN_ATTENTION" and o.id in a.target_json])
                self.assertNotIn(o.id, [t.obligation_id for t in listed(ob.sc)])
                ob.classify(ob.delta)
                self.assertEqual(ob.w().readiness(o).state, ANSWERED, "discharge takes precedence over the budget")

    def test_a_result_before_the_objects_position_does_not_count(self) -> None:
        """R145: "its admitted ``TASK_RESULT``s bound to it ... since ``o``'s position", as §10.3 counts an item's."""

        ob = Object(1)
        (o,) = ob.steps(ob.change).values()
        ob.result(o)
        ob.sc.absorb({"notes.md": "n2\n"})
        later = {"change": digest(ob.sc, ob.sc.position - 1)}
        (fresh_o,) = ob.steps(later).values()
        self.assertEqual(ob.w().readiness(fresh_o).state, READY)

    def test_only_results_bound_to_the_step_count(self) -> None:
        """R145 (same-family build check N1): "its admitted ``TASK_RESULT``s bound to it (``binding.obligation`` is its
        id)": a result bound to another obligation does not spend its budget (``flow("budget")`` = 1)."""

        from ssds.ledger.read import with_id

        ob = Object(1)
        (o,) = ob.steps(ob.delta).values()
        rec = record("TASK_RESULT", target={"task": "other"}, outcome="COMPLETE", actor=agent("x"), actor_class="AGENT",
                     fields={"slots": {"claims": {"none": "NONE_MADE"}, "findings": {"none": "NONE_FOUND"}}})
        rec["binding"] = fresh(agent("x"), "other")
        ob.sc.admit(with_id(rec))
        self.assertEqual(ob.w().readiness(o).state, READY)
        ob.result(o)
        self.assertEqual(ob.w().readiness(o).state, WAITING, "its own bound result spends it")

    def test_answered_reverts(self) -> None:
        """With no standing disposition and an unspent budget, the only standing classification taken out of standing
        returns the step to ``READY``: by an open blocking challenge, by its revocation by an upheld challenge, and by
        its supersession by a classification an open blocking challenge holds (re-check Codex's N3 row)."""

        def blocked(ob, c):
            ob.sc.admit(challenge({"record": c["id"]}))

        def revoked(ob, c):
            ch = challenge({"record": c["id"]})
            ob.sc.admit(ch)
            ob.sc.admit(adjudication(ch["id"], "UPHELD", actor=HUMAN_B))

        def superseded(ob, c):
            second = ob.classify(ob.delta, supersedes=[c["id"]])
            ob.sc.admit(challenge({"record": second["id"]}))

        for name, undo in (("blocked", blocked), ("revoked", revoked), ("superseded", superseded)):
            with self.subTest(name):
                ob = Object()
                (o,) = ob.steps(ob.delta).values()
                c = ob.classify(ob.delta)
                self.assertEqual(ob.w().readiness(o).state, ANSWERED)
                undo(ob, c)
                self.assertEqual(ob.w().readiness(o).state, READY)
                self.assertNotIn("dispose", ob.steps(ob.delta), "the disposition step goes with it")

    def test_a_standing_replacement_keeps_it_discharged(self) -> None:
        ob = Object()
        (o,) = ob.steps(ob.delta).values()
        c = ob.classify(ob.delta)
        ob.classify(ob.delta, supersedes=[c["id"]])
        self.assertEqual(ob.w().readiness(o).state, ANSWERED)


def listed(sc: Scenario) -> tuple:
    """``dispatcher/schedule.ready`` at the scenario's head (step 2d's ``held`` for a fixture chain)."""

    chain = chain_of("demo", sc.entries, sc.objects)
    held = types.SimpleNamespace(current=True, provisional=None, head=chain.readable_through, state="H*")
    return ready(chain, sc.trees.__getitem__, held)


class ForeignChange(unittest.TestCase):
    """Test 6 (R146, its wait lifted by L8f's R165): a foreign change's disposition step is ``READY`` for the human; a
    foreign-form classification after its position discharges its investigator step."""

    def test_the_disposition_step_is_ready_and_the_investigator_step_is_discharged(self) -> None:
        ob = Object()
        ob.classify({"paths": [".ssds/manifest.toml"]})
        w = ob.w()
        steps = ob.steps(ob.change, w)
        self.assertEqual((steps["dispose"].holder, w.readiness(steps["dispose"])),
                         (HUMAN, type(w.readiness(steps["dispose"]))(READY, ())))
        self.assertEqual(w.discharge(steps["investigate"]), "DISCHARGED")
        self.assertEqual(w.readiness(steps["investigate"]).state, ANSWERED)
        ids = [t.obligation_id for t in listed(ob.sc)]
        self.assertNotIn(steps["investigate"].id, ids, "it leaves schedule.ready")
        self.assertNotIn(steps["dispose"].id, ids, "a human-held step is a brief, never a task")


class FEWait(unittest.TestCase):
    """Test 5: F-e's wait (R147)."""

    def test_no_absorption_began_its_run(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.manifest = "schema = [\n"
        sc.absorb({})
        w = Workflow(sc.derive())
        deltas = [o for o in w.obligations if o.kind == "INTAKE" and o.target.get("absorption") == ""]
        self.assertTrue(deltas)
        for o in deltas:
            self.assertEqual(w.readiness(o).waiting_on, (FE,))
            self.assertEqual(w.discharge(o), "OPEN")
        self.assertNotIn(deltas[0].id, [t.obligation_id for t in listed(sc)])
        attention = [a for a in w.obligations if a.kind == "HUMAN_ATTENTION"]
        self.assertFalse([a for a in attention if any(o.id in a.target_json for o in deltas)])


class ShadowShaped(unittest.TestCase):
    """Test 8 (R148): a fixture ledger shaped like ``ssdp-shadow-3`` (a foreign change, no integration)."""

    def test_the_steps_are_listed_ready_subject_to_discharge(self) -> None:
        """R148's disclosed deviation (L3's known-deviation pattern): the investigator steps are ``READY`` on every
        ledger (derivation does not know a ledger is real; F1 refuses their results there), so ``dispatcher serve``
        lists one per foreign change and per quarantined delta; a discharged one is not listed. R33's wait is gone."""

        ob = Object()
        w = ob.w()
        ids = {t.obligation_id for t in listed(ob.sc)}
        steps = [o for o in w.obligations if o.kind == "INTAKE"]
        self.assertEqual({o.target_json for o in steps}, {make("INTAKE", t).target_json for t in (ob.delta, ob.change)})
        self.assertTrue(all(o.id in ids for o in steps))
        self.assertFalse([o for o in steps if R33 in w.readiness(o).waiting_on])
        ob.classify(ob.delta)
        self.assertNotIn(ob.steps(ob.delta)["investigate"].id, {t.obligation_id for t in listed(ob.sc)})

    def test_a_reserved_leaf_deltas_sd69_absorb_ends_its_steps(self) -> None:
        """R148 (same-family N3): a reserved-leaf delta's SD-69 ``ABSORB`` with its adoption passes F1
        (``shadow_boundary``) and ends the object, and with it the steps."""

        from ssds.admission.engine import shadow_boundary
        from ssds.content import decl_to_json

        from ._fixtures import RESERVED_LEAVES, admission_body

        policy_leaf = RESERVED_LEAVES["ssds.policy"]
        sc = Scenario(DOC + policy_leaf, FILES)
        sc.manifest = DOC + policy_leaf.replace('{ file = ".ssds/policy.toml" }', '{ path = ".ssds/policy.toml" }')
        sc.absorb({})
        d = sc.derive()
        key = ("ssds.policy", "scope")
        absorption, value = d.s.current_delta(key)
        target = {"absorption": absorption, "key": list(key)}
        w = Workflow(d)
        self.assertIn(target, [o.target for o in w.obligations if o.kind == "INTAKE"])
        element = {**target, "value": decl_to_json({key: value})["units"]["ssds.policy"]["scope"]}
        absorb = judgment("INTAKE_DISPOSITION", target, "ABSORB")
        self.assertIsNone(shadow_boundary({"records": [absorb], "adopted_deltas": [element]}), "F1 passes it")
        sc.entries.append(admission_body(sc.position, sc.head, sc.head, records=attested(absorb), deltas=[element]))
        self.assertNotIn(target, [o.target for o in Workflow(sc.derive()).obligations if o.kind == "INTAKE"])


# -- the real Admission, issue path and open_task (tests 2, 3, 7) -------------------------------------------------------

from .test_phase_f_step8a import Fixture as IssuingFixture  # noqa: E402

GOVERNS = {"mode": "LEGACY", "protocol": "7.2.1"}
VERSION = "; classifier ssds-classifier/1"


def DOCTRINE(source, path):  # noqa: N802 - test_phase_f_step8e's one doctrine reader
    return None


class AtAdmission(IssuingFixture):
    """``test_phase_f_step8a.Fixture`` (a real Admission ledger with a Dispatcher issue key) after a foreign push,
    absorbed by Admission itself: ``code``'s scope widened to claim a new ``notes.md`` (a quarantined delta) and
    ``notes.md`` added (a foreign change with an uncovered path)."""

    def setUp(self) -> None:
        from ssds.admission.engine import Admission

        from ._fixtures import commit

        super().setUp()
        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('scope = [{ prefix = "src/" }]',
                                                         'scope = [{ prefix = "src/" }, { path = "notes.md" }]'))
        (self.product / "notes.md").write_text("a foreign note\n")
        self.observed = commit(self.product, "a foreign change")
        self.real = Admission(self.home, "demo", self.trees, product=self.product)
        self.notes = 0
        got = self.real.admit(self.human_request([self.note()]), self.observed)
        self.assertEqual(got.decision, "ACCEPT", got)
        s = self.workflow().s
        absorption, _ = s.current_delta(("code", "scope"))
        self.delta = {"absorption": absorption, "key": ["code", "scope"]}
        self.change = {"change": absorption}

    def note(self) -> dict:
        from ssds.ledger.read import with_id

        from .test_admission_requests import finding

        self.notes += 1
        return with_id({**finding(note=f"l8d {self.notes}"), "actor": self.human()})

    def human_request(self, records, **overrides) -> dict:
        from ssds.admission.engine import Admission
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(records, base_position=len(self.entries()) - 1,
                           base_commit=Admission.expected_head(self.entries()), **overrides)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def workflow(self) -> Workflow:
        from ssds.derivation import derive

        return Workflow(derive(self.chain(), self.trees))

    def step(self, target: dict, step: str = "investigate"):
        return next(o for o in self.workflow().obligations if o.kind == "INTAKE" and o.target == target
                    and o.params.get("step", "investigate") == step)

    def task(self, o):
        """``o``'s task at the named head, as the Dispatcher forms it (``schedule.ready``'s ``Task``), whether or not
        derivation finds it ``READY`` (GR18: issuance reads no readiness), so the same path issues on the parent."""

        from ssds.dispatcher import Task, task_id

        held = self.held()
        w = self.workflow()
        return Task(task_id(o.id, held.head), o.id, o.kind, o.holder, w.contract_revision(o))

    def issued(self, o, brief: bool | bytes = True):
        """The Dispatcher's issue path (``brief_for``, ``schedule.issue``) for ``o`` with its rendered brief, a given
        brief's bytes, or none."""

        from ssds.dispatcher import brief_for, issue
        from ssds.dispatcher.journal import Journal

        task = self.task(o)
        if brief is True:
            text = brief_for(self.chain(), self.trees, self.held(), task, "HARNESS", DOCTRINE)
        else:
            text = brief if isinstance(brief, bytes) else None
        issued = issue(Journal(self.home, "demo"), self.issuer, task, self.held(), governs=GOVERNS, route="HARNESS",
                       brief=text, workflow=self.workflow())
        return task, issued

    def opened(self, task):
        from ssds.cli import HomeAccess
        from ssds.dispatcher.journal import Journal
        from ssds.interface.operations import Session

        return Session(HomeAccess(self.home, "demo"), self.trees, DOCTRINE).open_task(task.task_id,
                                                                                   Journal(self.home, "demo"))

    def open_ids(self) -> set[str]:
        from ssds.dispatcher.journal import Journal

        return {e["task_id"] for e in Journal(self.home, "demo").open_tasks()}

    def investigation(self, issued, target: dict):
        """The investigator's result and its co-submitted classification, bound to the envelope (step 2d's
        ``AnInvestigatorsEnvelope``): (decision, classification)."""

        from ssds.ledger.read import with_id

        from .test_phase_g_step2c import classification

        rec = self.bind(classification(target, self.human()), issued)
        rec = with_id({**rec, "binding": {**rec["binding"], "item": issued.envelope["contract_revision"]}})
        none = {"claims": {"none": "NONE_MADE"}, "findings": {"none": "NONE_FOUND"},
                "unverified_assumptions": {"none": "NONE_MADE"}}
        own = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="FOUND",
                               fields={"slots": none}), issued)
        own = with_id({**own, "binding": {**own["binding"], "item": issued.envelope["contract_revision"]}})
        got = self.real.admit(self.signed(issued, [rec, own], base_commit=self.observed), self.observed)
        return got, rec


class EndToEnd(AtAdmission):
    def test_2_a_quarantined_delta_end_to_end(self) -> None:
        """Test 2 (R144-R146): the investigator's task is issued with its brief, and its result admitted with a
        classification (R145's Admission point: the builder confirms it is admitted); the investigator step is
        discharged, ``ANSWERED``, and leaves ``schedule.ready`` and ``would_issue``; the disposition step is ready
        for the human; a human's ``ABSORB`` stands, and both steps end with the delta."""

        from ssds.content import decl_to_json
        from ssds.dispatcher import would_issue
        from ssds.ledger.read import with_id

        o = self.step(self.delta)
        task, issued = self.issued(o)
        self.assertIsNotNone(issued.envelope["brief"])
        got, rec = self.investigation(issued, self.delta)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertIn(rec["id"], got.admitted)
        w = self.workflow()
        self.assertEqual((w.discharge(o), w.readiness(o).state), ("DISCHARGED", ANSWERED))
        self.assertNotIn(o.id, [t.obligation_id for t in ready(self.chain(), self.trees, self.held())])
        self.assertNotIn(o.id, [t.obligation_id for t in would_issue(self.chain(), self.trees, self.held())])
        dispose = self.step(self.delta, "dispose")
        self.assertEqual((dispose.holder, w.readiness(dispose).state), (HUMAN, READY))
        s = w.s
        absorption, value = s.current_delta(("code", "scope"))
        element = {**self.delta, "value": decl_to_json({("code", "scope"): value})["units"]["code"]["scope"]}
        absorb = with_id({**record("INTAKE_DISPOSITION", target=self.delta, outcome="ABSORB"), "actor": self.human()})
        attest = with_id({**record("NON_AUTHORSHIP_ATTESTATION", target={"record": absorb["id"]}, outcome="NOT_AUTHOR"),
                          "actor": self.human()})
        got = self.real.admit(self.human_request([absorb, attest], adopted_deltas=[element]), self.observed)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertTrue(self.workflow().d.j.stands(absorb["id"]))
        self.assertEqual([x for x in self.workflow().obligations if x.kind == "INTAKE" and x.target == self.delta], [])


class DischargedAtAdmission(AtAdmission):
    """Same-family build check N2: once the investigator step is discharged (R145), a further ``TASK_RESULT`` bound to
    it is refused ``OBLIGATION_DISCHARGED`` at the real Admission (F31's existing legality consumer reading R145's
    discharge; disclosed): a task issued before another actor's classification discharged the step cannot close by
    its result (the stranded-task corollary, for L8f/L8m)."""

    def test_a_result_bound_to_a_discharged_step_is_refused(self) -> None:
        from ssds.ledger.read import with_id

        o = self.step(self.delta)
        head = len(self.entries()) - 1
        revision = self.workflow().contract_revision(o)
        issued_first, issued_late = (
            self.issuer.issue(task_id=f"intake-{n}", obligation_id=o.id, role=o.holder, contract_revision=revision,
                              governs=GOVERNS, route="HARNESS", issued_at_position=head) for n in (1, 2))
        got, _ = self.investigation(issued_first, self.delta)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.workflow().discharge(o), "DISCHARGED")
        none = {"claims": {"none": "NONE_MADE"}, "findings": {"none": "NONE_FOUND"},
                "unverified_assumptions": {"none": "NONE_MADE"}}
        own = self.bind(record("TASK_RESULT", target={"task": issued_late.envelope["task_id"]}, outcome="NONE_FOUND",
                               fields={"slots": none}), issued_late)
        own = with_id({**own, "binding": {**own["binding"], "item": issued_late.envelope["contract_revision"]}})
        got = self.real.admit(self.signed(issued_late, [own], base_commit=self.observed), self.observed)
        self.assertEqual(dict(got.refused).get(own["id"]), ("OBLIGATION_DISCHARGED",), got)
        self.assertNotIn(own["id"], self.workflow().s.records)


class KeptIdentity(AtAdmission):
    """Test 3 (R144, R149): the investigator step keeps today's identity, against envelopes and a classification made
    before L8d with that id. A brief-bound envelope issued before L8d is simulated by its pre-L8d bytes: the brief as
    the running renderer renders it, without R149's mandatory classifier-version field."""

    def test_a_a_null_brief_envelope_opens(self) -> None:
        o = self.step(self.delta)
        self.assertEqual(o.params, {}, "today's identity: no params")
        task, issued = self.issued(o, brief=False)
        self.assertIsNone(issued.envelope["brief"])
        self.assertEqual(self.opened(task)["answer"]["obligation"], o.id)

    def test_b_a_pre_l8d_brief_bound_envelope_is_refused_at_open(self) -> None:
        """R144 (revision 130): such a task stays open, derives no ``REISSUE`` and is refused at open, fail closed."""

        from ssds.dispatcher import brief_for
        from ssds.interface.operations import Refused

        o = self.step(self.delta)
        current = brief_for(self.chain(), self.trees, self.held(), self.task(o), "HARNESS", DOCTRINE)
        self.assertIn(VERSION.encode(), current)
        task, issued = self.issued(o, brief=current.replace(VERSION.encode(), b""))
        with self.assertRaisesRegex(Refused, "not the"):
            self.opened(task)
        self.assertIn(task.task_id, self.open_ids(), "it stays open")
        self.assertEqual(self.workflow().of_kind("REISSUE"), [])

    def test_c_a_classification_bound_to_the_old_id_discharges_it(self) -> None:
        o = self.step(self.delta)
        task, issued = self.issued(o, brief=False)
        self.assertEqual(issued.envelope["obligation_id"], o.id)
        got, rec = self.investigation(issued, self.delta)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(rec["binding"]["obligation"], o.id)
        self.assertEqual(self.workflow().discharge(o), "DISCHARGED")

    def test_d_an_envelope_issued_after_l8d_opens(self) -> None:
        """An envelope issued with the running renderer's brief opens (a pin: it passes on the parent too); the
        version field it carries is R149's (``ClassifierVersion``)."""

        o = self.step(self.delta)
        task, issued = self.issued(o)
        opened = self.opened(task)
        self.assertEqual(opened["answer"]["digest"], issued.envelope["brief"])


class ClassifierVersion(AtAdmission):
    """Test 7 (R149): the classifier version's one source, bound by an issued brief's digest."""

    def test_one_source(self) -> None:
        """``Proposal.version`` defaults to ``CLASSIFIER_VERSION`` when each proposal is made (re-check Codex N1), and
        the brief renders that constant: the two agree."""

        from ssds.analyzers import classify
        from ssds.content import Entry

        self.assertEqual(classify.propose("x.txt", Entry("100644", b"x")).version, classify.CLASSIFIER_VERSION)
        with mock.patch.object(classify, "CLASSIFIER_VERSION", "ssds-classifier/2"):
            self.assertEqual(classify.propose("x.txt", Entry("100644", b"x")).version, "ssds-classifier/2")

    def test_a_changed_version_refuses_the_open(self) -> None:
        """An ``INTAKE`` task issued with its brief for a foreign change with an uncovered path: with the version
        changed between issue and open, ``open_task`` refuses, the task stays open, and no ``REISSUE`` is derived;
        unchanged, the open succeeds."""

        from ssds.analyzers import classify
        from ssds.derivation.queries import intake_object
        from ssds.interface.operations import Refused

        o = self.step(self.change)
        obj = intake_object(self.workflow(), o.target)
        self.assertTrue(obj["uncovered"] and obj["proposals"], obj)
        task, issued = self.issued(o)
        with mock.patch.object(classify, "CLASSIFIER_VERSION", "ssds-classifier/2"):
            with self.assertRaisesRegex(Refused, "not the"):
                self.opened(task)
        self.assertIn(task.task_id, self.open_ids())
        self.assertEqual(self.workflow().of_kind("REISSUE"), [])
        self.assertEqual(self.opened(task)["answer"]["digest"], issued.envelope["brief"])


class VersionField(unittest.TestCase):
    """Test 7's last clause (R149): the delta and covered-change briefs carry the version field, and changing it
    changes their digest (they carry no proposals)."""

    def test_delta_and_covered_change_briefs(self) -> None:
        from ssds.analyzers import classify

        from .test_briefs import renderer, section

        ob = Object()
        ob.sc.absorb({"impl.md": "i2\n"})  # a covered change: impl.md is a unit's
        covered = {"change": digest(ob.sc, ob.sc.position - 1)}
        w = ob.w()
        for target in (ob.delta, covered):
            with self.subTest(target=target):
                o = ob.steps(target, w)["investigate"]
                from ssds.derivation.queries import intake_object

                self.assertFalse(intake_object(w, target).get("proposals"), "no proposals carry a version")
                brief = renderer(w).brief(o)
                self.assertTrue(section(brief, "8. Governing version").endswith(VERSION))
                with mock.patch.object(classify, "CLASSIFIER_VERSION", "ssds-classifier/2"):
                    changed = renderer(w).brief(o)
                self.assertNotEqual(changed.digest, brief.digest)


if __name__ == "__main__":
    unittest.main()
