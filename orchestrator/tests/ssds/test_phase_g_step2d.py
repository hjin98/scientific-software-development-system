"""Phase G step 2d: ``INTAKE`` routed beyond S3 (plan §3.2; readings GR17-GR19).

2d-ii, views, and 2d-iii, the brief: from Manual §18.5 ("views show each quarantined delta beside its effective value
with the absorption entry that introduced it"), §16.2's ``CANDIDATE`` label, reading GR19's matching and supersession
rules, and catalogue §12.3's Investigator outcomes.

2d-i, the investigator step as a workflow obligation. Expected values come from catalogue §10's ``INTAKE(δ)`` row
("investigator, then a disposition reviewer"), §12.3's Investigator row, §8.3 step 3 (an envelope names an
obligation its role holds), readings GR17 (the investigator step only, never answered) and GR18 (every ``INTAKE``
waits, with its reasons), and SD-70 (a frame derives none); never from the code under test. Gate-lift L8d (readings
R144-R148) replaces GR18's wait: the investigator step, its identity kept, is ``READY`` on every ledger until its
discharge or its budget (``test_gate_lift_l8d``), and the foreign change's wait moves to its disposition step (R146).
"""

from __future__ import annotations

import types
import unittest

from ssds.derivation import Support, Workflow, derive
from ssds.derivation.frames import frame_state
from ssds.derivation.workflow import READY
from ssds.dispatcher.schedule import ready
from ssds.ledger.read import read_chain

from ._fixtures import chain_of
from ._scenario import Scenario
from .test_admission_requests import RequestFixture
from .test_phase_g_step2b import DOC, FILES, digest
from .test_phase_g_step2c import classification

# GR18's wait, reworded by the gate-lift plan's R33 once L3 lifts SD-70's gate, then removed by L8d (R148)
GR18 = ("its task cannot close: the investigator step has no completion rule (GR17), and on a real shadow ledger its "
        "closing TASK_RESULT is refused at the boundary (F1)")


def quarantining(sc: Scenario) -> None:
    """A foreign change to the manifest: one foreign change, and the delta it began."""

    sc.manifest = DOC.replace('scope = [{ file = "doc.md", heading = ["A"] }]',
                              'scope = [{ file = "doc.md", heading = ["A"] }, { file = "doc.md", heading = ["C"] }]')
    sc.absorb({})


def intake(w: Workflow) -> list:
    return [o for o in w.obligations if o.kind == "INTAKE"]


class TheInvestigatorStep(unittest.TestCase):
    def test_one_per_intake_object_held_by_the_investigator(self) -> None:
        sc = Scenario(DOC, FILES)
        quarantining(sc)
        w = Workflow(sc.derive())
        absorption = digest(sc, 1)
        expected = [{"change": absorption}] + [{"absorption": absorption, "key": list(k)}
                                               for k in sorted(w.s.s0.quarantine)]
        found = intake(w)
        self.assertEqual(sorted((o.target_json for o in found)), sorted(__import__("json").dumps(t, sort_keys=True)
                                                                         for t in expected))
        self.assertEqual({o.holder for o in found}, {"INVESTIGATOR"})
        self.assertTrue(all(o.id in w.binding_index() for o in found), "an envelope can name it")

    def test_every_one_is_ready_with_no_wait(self) -> None:
        """Rewritten by gate-lift L8d (R144-R148): with neither a classification nor a result, every investigator
        step is ``READY`` with no wait: R33's wait is removed (R148), the foreign change's GR14 wait is its disposition
        step's (R146), and the budget is unspent (R145). Renamed in L9g round 2 (Account AB6 (a)): its old name,
        ``test_every_one_waits_with_its_reasons``, kept PG 2d-i's superseded oracle."""

        sc = Scenario(DOC, FILES)
        quarantining(sc)
        w = Workflow(sc.derive())
        for o in intake(w):
            with self.subTest(target=o.target):
                r = w.readiness(o)
                self.assertEqual((r.state, tuple(r.waiting_on)), (READY, ()))
                self.assertNotIn(GR18, r.waiting_on)

    def test_never_answered_its_discharge_open(self) -> None:
        sc = Scenario(DOC, FILES)
        quarantining(sc)
        w = Workflow(sc.derive())
        for o in intake(w):
            self.assertIsNone(w.answer(o))
            self.assertEqual(w.discharge(o), "OPEN")

    def test_the_dispatcher_lists_every_one(self) -> None:
        """Rewritten by gate-lift L8d (R148, L3's known-deviation pattern, disclosed): the investigator steps are
        ``READY`` on every ledger, so ``dispatcher/schedule.py``'s ``ready`` lists one per intake object; derivation
        does not know a ledger is real, and F1 refuses their results there. Renamed in L9g round 2 (Account AB6 (a)):
        its old name, ``test_the_dispatcher_lists_none``, kept PG 2d-i's superseded oracle."""

        sc = Scenario(DOC, FILES)
        quarantining(sc)
        chain = chain_of("demo", sc.entries, sc.objects)
        held = types.SimpleNamespace(current=True, provisional=None, head=chain.readable_through, state="H*")
        w = Workflow(sc.derive())
        self.assertEqual(sorted(t.obligation_id for t in ready(chain, sc.trees.__getitem__, held) if t.kind == "INTAKE"),
                         sorted(o.id for o in intake(w)))

    def test_no_human_attention_from_it(self) -> None:
        sc = Scenario(DOC, FILES)
        quarantining(sc)
        w = Workflow(sc.derive())
        ids = {o.id for o in intake(w)}
        self.assertTrue(ids)
        attention = [o for o in w.obligations if o.kind == "HUMAN_ATTENTION"]
        self.assertFalse([o for o in attention if any(i in o.target_json or i in o.params_json for i in ids)])

    def test_a_frame_derives_none(self) -> None:
        sc = Scenario(DOC, FILES)
        quarantining(sc)
        x, _ = sc.integrate({"impl.md": "i2\n"}, "agent:implementer", "task-1")
        admitted = sc.derive()
        self.assertTrue(intake(Workflow(admitted)))
        in_frame = Support(frame_state(admitted.s.h, admitted.s.n, x, admitted.s))
        self.assertEqual(intake(Workflow(in_frame)), [])

    def test_none_without_an_intake_object(self) -> None:
        sc = Scenario(DOC, FILES)
        self.assertEqual(intake(Workflow(sc.derive())), [])


def admitted_classification(sc: Scenario, target: dict, actor: str = "human:SHA256:test", supersedes=()) -> dict:
    from ._fixtures import record

    rec = record("INTAKE_CLASSIFICATION", target=target, outcome="PROPOSED", fields={"kind": "D3"}, actor=actor,
                 supersedes=supersedes)
    sc.admit(rec)
    return rec


class TheViews(unittest.TestCase):
    """2d-ii: ``explain`` of an ``INTAKE`` obligation shows its intake object and the classifications bearing on it."""

    def setUp(self) -> None:
        self.sc = Scenario(DOC, FILES)
        quarantining(self.sc)  # position 1: a manifest change, quarantining ("doc.a", "scope")
        self.sc.absorb({"notes/new.txt": "n\n", "impl.md": "i2\n"})  # position 2: a change with an uncovered path

    def explained(self, target: dict) -> dict:
        from ssds.derivation.queries import explain

        w = Workflow(self.sc.derive())
        # the investigator step (no params): a standing classification also derives the disposition step on the same
        # target (gate-lift L8d, R144, R146)
        (o,) = [o for o in intake(w) if o.target == target and not o.params]
        return explain(w, o.id)["intake"]

    def test_a_delta_beside_its_effective_value_and_its_absorption(self) -> None:
        a1 = digest(self.sc, 1)
        view = self.explained({"absorption": a1, "key": ["doc.a", "scope"]})
        self.assertEqual(view["delta"], ["doc.a", "scope"])
        self.assertEqual((view["absorption"], view["position"]), (a1, 1))
        self.assertEqual(view["effective"], {"state": "PRESENT", "value": [{"file": "doc.md", "heading": ["A"]}]})
        self.assertEqual(view["observed"], {"state": "PRESENT", "value": [{"file": "doc.md", "heading": ["A"]},
                                                                          {"file": "doc.md", "heading": ["C"]}]})

    def test_a_unit_added_or_removed_by_a_foreign_change(self) -> None:
        """A quarantined key with no value on one side (``s0``: the keys of Σ and of the observed declaration):
        a unit added has no effective scope; a unit removed has no observed one."""

        from ssds.derivation.queries import explain

        for name, manifest, key, absent in (
                ("added", DOC + '''
    [[unit]]
    id = "doc.b"
    subject = false
    part_of = "doc"
    scope = [{ file = "doc.md", heading = ["B"] }]
''', ["doc.b", "scope"], "effective"),
                ("removed", DOC.split("    [[unit]]\n    id = \"doc.a\"")[0], ["doc.a", "scope"], "observed")):
            with self.subTest(name):
                sc = Scenario(DOC, FILES)
                sc.manifest = manifest
                sc.absorb({})
                w = Workflow(sc.derive())
                (o,) = [o for o in intake(w) if o.target.get("key") == key]
                view = explain(w, o.id)["intake"]
                self.assertEqual(view[absent], {"state": "ABSENT"})
                self.assertEqual(view["effective" if absent == "observed" else "observed"]["state"], "PRESENT")
                from .test_briefs import renderer

                self.assertIn("Intake object", renderer(w).brief(o).text)

    def test_a_foreign_change_with_its_paths(self) -> None:
        view = self.explained({"change": digest(self.sc, 2)})
        self.assertEqual((view["position"], view["paths"], view["removed"], view["uncovered"]),
                         (2, ["impl.md", "notes/new.txt"], [], ["notes/new.txt"]))

    def test_classifications_are_candidates_by_reading_gr19(self) -> None:
        a1, a2 = digest(self.sc, 1), digest(self.sc, 2)
        on_delta = admitted_classification(self.sc, {"absorption": a1, "key": ["doc.a", "scope"]})
        other_delta = admitted_classification(self.sc, {"absorption": a1, "key": ["doc.a", "kind"]})
        on_dir = admitted_classification(self.sc, {"paths": ["notes"]})
        disjoint = admitted_classification(self.sc, {"paths": ["arch.md"]})
        replaced = admitted_classification(self.sc, {"paths": ["impl.md"]})
        replacing = admitted_classification(self.sc, {"paths": ["impl.md"]}, supersedes=[replaced["id"]])
        delta_view = self.explained({"absorption": a1, "key": ["doc.a", "scope"]})
        self.assertEqual([c["record"] for c in delta_view["classifications"]], [on_delta["id"]])
        self.assertNotIn(other_delta["id"], [c["record"] for c in delta_view["classifications"]])
        change_view = self.explained({"change": a2})
        shown = {c["record"] for c in change_view["classifications"]}
        self.assertEqual(shown, {on_dir["id"], replacing["id"]}, "a directory holding a path; not disjoint; "
                                                                 "not one its author superseded")
        self.assertNotIn(disjoint["id"], shown)
        for c in change_view["classifications"] + delta_view["classifications"]:
            self.assertEqual((c["label"], c["proposed_kind"]), ("CANDIDATE", "D3"))

    def test_status_and_loss_withholding_are_shown(self) -> None:
        """GR19: a classification under a blocking challenge shows ``BLOCKED``; one a loss boundary withholds
        shows it."""

        from ._fixtures import record
        from .test_s3 import loss

        a2 = digest(self.sc, 2)
        challenged = admitted_classification(self.sc, {"paths": ["impl.md"]})
        self.sc.admit(record("CHALLENGE", target={"record": challenged["id"]}, actor="human:SHA256:other",
                             fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"}))
        (shown,) = [c for c in self.explained({"change": a2})["classifications"] if c["record"] == challenged["id"]]
        self.assertEqual((shown["status"], shown["loss_withheld"]), ("BLOCKED", False))
        loss(self.sc, 2)  # the ledger retains through position 2, before the classification
        (shown,) = [c for c in self.explained({"change": a2})["classifications"] if c["record"] == challenged["id"]]
        self.assertTrue(shown["loss_withheld"])

    def test_a_near_prefix_is_no_directory(self) -> None:
        self.sc.absorb({"notes2.txt": "x\n"})
        near = admitted_classification(self.sc, {"paths": ["notes"]})
        view = self.explained({"change": digest(self.sc, 3)})
        self.assertNotIn(near["id"], [c["record"] for c in view["classifications"]])

    def test_a_removed_path_bears_too(self) -> None:
        early = admitted_classification(self.sc, {"paths": ["arch.md"]})
        del self.sc.files["arch.md"]
        self.sc.absorb({})
        view = self.explained({"change": digest(self.sc, self.sc.position - 1)})
        self.assertEqual(view["removed"], ["arch.md"])
        self.assertEqual([c["record"] for c in view["classifications"]], [early["id"]])

    def test_a_delta_no_absorption_began(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.manifest = "schema = [\n"
        sc.absorb({})
        from ssds.derivation.queries import explain

        w = Workflow(sc.derive())
        delta = next(o for o in intake(w) if "absorption" in o.target)
        view = explain(w, delta.id)["intake"]
        self.assertIsNone(view["absorption"])
        self.assertIn("cannot be classified", view["note"])


class TheBrief(unittest.TestCase):
    """2d-iii: the brief's outcomes are the holder's template's, and it names its intake object."""

    def test_an_intake_brief(self) -> None:
        from .test_briefs import renderer, section

        sc = Scenario(DOC, FILES)
        quarantining(sc)
        w = Workflow(sc.derive())
        change = next(o for o in intake(w) if "change" in o.target)
        brief = renderer(w).brief(change)
        self.assertEqual(section(brief, "2. Allowed outcomes"), "FOUND, NONE_FOUND, INCONCLUSIVE")
        self.assertIn("### Intake object", section(brief, "1. Objective, obligation kind and workflow role"))
        self.assertIn(digest(sc, 1), section(brief, "1. Objective, obligation kind and workflow role"))

    def test_its_slots_are_the_intake_contract(self) -> None:
        """§13.6: the system contract for ``INTAKE`` owes ``claims``, ``findings``, ``unverified_assumptions``."""

        from .test_briefs import renderer

        sc = Scenario(DOC, FILES)
        quarantining(sc)
        w = Workflow(sc.derive())
        brief = renderer(w).brief(intake(w)[0])
        self.assertEqual({d for d in brief.duties if d.startswith("slot:")},
                         {"slot:claims", "slot:findings", "slot:unverified_assumptions"})

    def test_an_investigate_items_brief_shows_the_investigators_outcomes(self) -> None:
        from .test_briefs import renderer, section
        from .test_lint import FILES as PLAN_FILES, MANIFEST as PLAN_MANIFEST, item_block, plan_text
        from .test_routes import Flow

        flow = Flow.__new__(Flow)
        block = item_block(kind="INVESTIGATE", write_scope="[]", affected='["records.md"]', budget=3,
                           o1_verifier='"REVIEW"', secondary="[]", dependencies="{}")
        flow.sc = Scenario(PLAN_MANIFEST, {**PLAN_FILES, "plans/work.md": plan_text(block, prose="Investigate.\n")})
        flow.accept_plan()
        o = flow.item().obligation
        self.assertEqual(o.holder, "INVESTIGATOR")
        self.assertEqual(section(renderer(flow.w()).brief(o), "2. Allowed outcomes"), "FOUND, NONE_FOUND, INCONCLUSIVE")

    def test_the_outcomes_follow_the_template(self) -> None:
        from ssds.interface.render import TASK_OUTCOMES, task_outcomes

        self.assertEqual(task_outcomes("INVESTIGATOR"), "FOUND, NONE_FOUND, INCONCLUSIVE")
        self.assertEqual(task_outcomes("IMPLEMENTER"), "COMPLETE, PARTIAL, BLOCKED, INFEASIBLE")
        self.assertEqual(task_outcomes("REVIEWER"), "COMPLETE, BLOCKED")
        self.assertEqual(task_outcomes("DISPATCHER"), TASK_OUTCOMES, "no template")


class TheCost(unittest.TestCase):
    """2d-i: the foreign changes are computed once per position of a history, however many states read them."""

    def test_each_position_is_diffed_once(self) -> None:
        from unittest import mock

        from ssds.derivation import State

        sc = Scenario(DOC, FILES)
        for i in range(4):
            sc.absorb({f"f{i}.txt": "x\n"})
        h = sc.derive().s.h
        with mock.patch.object(State, "_foreign_change", autospec=True, side_effect=State._foreign_change) as diff:
            for k in range(sc.position):
                Workflow.historical(h, k).obligations
            Workflow(sc.derive()).obligations  # a fresh history: its own positions once more
        self.assertEqual(diff.call_count, (sc.position - 1) * 2)


class AnInvestigatorsEnvelope(RequestFixture):
    """The agent route of 2c, end to end: an Investigator's envelope names the routed ``INTAKE``, and its
    classification is admitted (authorization reads no readiness; since gate-lift L8d the step is ``READY``, R148)."""

    def setUp(self) -> None:
        from ssds.admission.engine import Admission

        from ._fixtures import commit
        from .test_admission_requests import finding
        from ssds.ledger.read import with_id

        super().setUp()
        (self.product / "notes.md").write_text("a foreign file\n")
        self.observed = commit(self.product, "a change of unknown provenance")
        self.real = Admission(self.home, "demo", self.trees, product=self.product)
        self.real.admit(self.human_request([with_id({**finding(), "actor": self.human()})]), self.observed)
        support = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        self.workflow = Workflow(support)
        (self.intake,) = intake(self.workflow)

    def human_request(self, records):
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(records, base_position=len(self.entries()) - 1, base_commit=self.observed)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def issue_for(self, role: str):
        head = len(self.entries()) - 1
        return self.issuer.issue(task_id=f"task-{head}-{role}", obligation_id=self.intake.id, role=role,
                                 contract_revision=self.workflow.contract_revision(self.intake),
                                 governs={"mode": "LEGACY", "protocol": "7.2.1"}, route="HARNESS",
                                 issued_at_position=head)

    def bound_classification(self, issued) -> dict:
        """Bound to the envelope, its contract revision (the system contract ``INTAKE``, §13.6) carried as
        authentication requires (``binding.item``, §12.2)."""

        from ssds.ledger.read import with_id

        rec = self.bind(classification({"paths": ["notes.md"]}, self.human()), issued)
        return with_id({**rec, "binding": {**rec["binding"], "item": issued.envelope["contract_revision"]}})

    def own_result(self, issued) -> dict:
        """The investigator's ``TASK_RESULT``, which carries its task's records (R9; gate-lift C11, SD-159)."""

        from ssds.ledger.read import with_id

        from ._fixtures import record

        none = {"claims": {"none": "NONE_MADE"}, "findings": {"none": "NONE_FOUND"},
                "unverified_assumptions": {"none": "NONE_MADE"}}
        rec = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="FOUND",
                               fields={"slots": none}), issued)
        return with_id({**rec, "binding": {**rec["binding"], "item": issued.envelope["contract_revision"]}})

    def test_an_investigator_classification_is_admitted(self) -> None:
        self.assertEqual(self.intake.target, {"change": self.intake.target["change"]})
        self.assertEqual(self.workflow.readiness(self.intake).state, READY, "gate-lift L8d (R148): no R33 wait")
        issued = self.issue_for("INVESTIGATOR")
        self.assertEqual(issued.envelope["contract_revision"]["system"], "INTAKE")
        rec = self.bound_classification(issued)
        decision = self.real.admit(self.signed(issued, [rec, self.own_result(issued)], base_commit=self.observed),
                                   self.observed)
        self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))
        alone = self.issue_for("INVESTIGATOR")
        lone = self.bound_classification(alone)
        refused = self.real.admit(self.signed(alone, [lone], base_commit=self.observed), self.observed).refused
        self.assertEqual(dict(refused).get(lone["id"]), ("OBLIGATION_RESULT_MISSING",), "alone: C11 (R9)")

    def test_a_reviewer_cannot_name_it(self) -> None:
        issued = self.issue_for("REVIEWER")
        rec = self.bound_classification(issued)
        decision = self.real.admit(self.signed(issued, [rec], base_commit=self.observed), self.observed)
        self.assertIn("AUTH_ENVELOPE", decision.reasons, (decision.reasons, decision.refused))
        self.assertNotIn(rec["id"], decision.admitted)


if __name__ == "__main__":
    unittest.main()
