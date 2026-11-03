"""Phase G step 2d: ``INTAKE`` routed beyond S3 (plan §3.2; readings GR17-GR19).

2d-i, the investigator step as a workflow obligation. Expected values come from catalogue §10's ``INTAKE(δ)`` row
("investigator, then a disposition reviewer"), §12.3's Investigator row, §8.3 step 3 (an envelope names an
obligation its role holds), readings GR17 (the investigator step only, never answered) and GR18 (every ``INTAKE``
waits, with its reasons), and SD-70 (a frame derives none); never from the code under test.
"""

from __future__ import annotations

import types
import unittest

from ssds.derivation import Support, Workflow, derive
from ssds.derivation.frames import frame_state
from ssds.derivation.workflow import WAITING
from ssds.dispatcher.schedule import ready
from ssds.ledger.read import read_chain

from ._fixtures import chain_of
from ._scenario import Scenario
from .test_admission_requests import RequestFixture
from .test_phase_g_step2b import DOC, FILES, digest
from .test_phase_g_step2c import classification

GR18 = ("its task cannot close: the investigator's closing TASK_RESULT is refused until the gate lift (SD-70), and "
        "the investigator step has no completion rule (GR17)")
GR14 = "its disposition target is unsettled (GR14)"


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

    def test_every_one_waits_with_its_reasons(self) -> None:
        sc = Scenario(DOC, FILES)
        quarantining(sc)
        w = Workflow(sc.derive())
        for o in intake(w):
            with self.subTest(target=o.target):
                r = w.readiness(o)
                self.assertEqual(r.state, WAITING)
                expected = (GR18, GR14) if "change" in o.target else (GR18,)
                self.assertEqual(tuple(r.waiting_on), expected)

    def test_never_answered_its_discharge_open(self) -> None:
        sc = Scenario(DOC, FILES)
        quarantining(sc)
        w = Workflow(sc.derive())
        for o in intake(w):
            self.assertIsNone(w.answer(o))
            self.assertEqual(w.discharge(o), "OPEN")

    def test_the_dispatcher_lists_none(self) -> None:
        """GR18: a waiting obligation is no task (``dispatcher/schedule.py``'s ``ready``), so a real ledger's
        ``would_issue`` stays as Phase F left it."""

        sc = Scenario(DOC, FILES)
        quarantining(sc)
        chain = chain_of("demo", sc.entries, sc.objects)
        held = types.SimpleNamespace(current=True, provisional=None, head=chain.readable_through, state="H*")
        self.assertEqual([t for t in ready(chain, sc.trees.__getitem__, held) if t.kind == "INTAKE"], [])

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


class AnInvestigatorsEnvelope(RequestFixture):
    """The agent route of 2c, end to end: an Investigator's envelope names the routed ``INTAKE``, and its
    classification is admitted though the obligation waits (authorization reads no readiness)."""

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

    def test_an_investigator_classification_is_admitted(self) -> None:
        self.assertEqual(self.intake.target, {"change": self.intake.target["change"]})
        self.assertEqual(self.workflow.readiness(self.intake).state, WAITING)
        issued = self.issue_for("INVESTIGATOR")
        self.assertEqual(issued.envelope["contract_revision"]["system"], "INTAKE")
        rec = self.bound_classification(issued)
        decision = self.real.admit(self.signed(issued, [rec], base_commit=self.observed), self.observed)
        self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))

    def test_a_reviewer_cannot_name_it(self) -> None:
        issued = self.issue_for("REVIEWER")
        rec = self.bound_classification(issued)
        decision = self.real.admit(self.signed(issued, [rec], base_commit=self.observed), self.observed)
        self.assertIn("AUTH_ENVELOPE", decision.reasons, (decision.reasons, decision.refused))
        self.assertNotIn(rec["id"], decision.admitted)


if __name__ == "__main__":
    unittest.main()
