"""F-L9G4-2 (SD-323): who may accept a D3 subject that its own pending carrier changed.

Routing (``Workflow.judged_authors`` and ``eligible_judges``) reads the same authors as Admission's classification
(``Judgment.judged_authors``; Manual §5.10 (b): "Authorship is a ledger fact, read the same way by every rule"). On
``ssds-rules/4`` only; ``/3`` keeps the human-only routing, and D1 and D2 acceptance is a human's by rule.
"""

from __future__ import annotations

import unittest
from dataclasses import replace

from ssds.admission.request import request_message
from ssds.derivation import Support, Workflow
from ssds.derivation.frames import frame_state
from ssds.ledger.read import with_id

from . import test_gate_lift_l8i_integration as l8i
from ._fixtures import git, record, sshsig
from ._recutover_fixture import NativeRecut, native_fixture
from ._scenario import content
from .test_admission_requests import finding
from .test_gate_lift_l9c import NONE_FOUND
from .test_gate_lift_l9g_group7 import holder
from .test_phase_g_7a_schema import NATIVE
from .test_phase_g_7bi_conditions import Premises

FRESH = "agent:fresh-reviewer"
AGENTS = '[domains.D3]\nacceptors = ["class:AGENT", "{human}"]\n'


class Carrier(l8i.SignedCarrier):
    SYSTEM = "ssds-rules/4"

    def extra_policy(self):
        return AGENTS.format(human=self.human())

    def frame_workflow(self):
        s = self.derive().s
        return Workflow(Support(frame_state(s.h, s.n, self.x, s)))

    def accept(self, subject):
        w = self.frame_workflow()
        (o,) = [o for o in w.obligations if o.kind == "ACCEPT" and o.target["subject"] == subject]
        return w, o

    def assert_classified_alike(self, t, subject, basis=()):
        """A signed acceptance in the pending frame: Admission classifies it against the authors routing read."""

        w, o = self.accept(subject)
        verdict = self.acceptance(subject, frame=self.frame(), basis=basis)
        d = self.derive()
        t.assertEqual(d.j.judged_authors(verdict["id"], d.s.position_of(verdict["id"])), w.judged_authors(o))
        return w, o


class Cutover(NativeRecut):
    """A native cutover of D3 ``s1`` whose carrier also changes it; the domain lets a fresh agent accept."""

    DOMAIN = "D3"
    equivalence = Premises.equivalence

    def extra_policy(self):
        return (AGENTS.format(human=self.human()) + f'cutover_holders = ["{self.human()}"]\n'
                'reconstruction_minimum = "OPAQUE"\n')

    def setUp(self):
        super().setUp()
        self.admission = replace(self.admission, entry_policy=lambda req: None)


class Promotion(Carrier):
    """``p`` promoted out of ``s1``. An integrated edit first gives both a recorded author; with ``PUSH``, a foreign
    push to another part of ``s1`` then leaves the source alone with none."""

    PUSH = False

    def promote(self):
        self.prepare_candidate("demote", {"pkg/sub/u.py": "u = 2\n"})
        self.review()
        self.publish_change()
        if self.PUSH:
            pushed = self.foreign_on(self.head(), "pkg/a.py", "a = 9\n")
            rec = with_id({**finding(units=("design",), note="observes the push"), "actor": self.human()})
            request = self.request([rec], base_position=self.last().position, base_commit=self.head())
            request["binding"] = {"human": {"actor": self.human(),
                                            "signature": sshsig(self.private, request_message(request))}}
            admission = self.composed()
            self.set_ref(pushed)
            got = admission.admit(request)
            self.assertIn(rec["id"], got.admitted, got)
            self.assertEqual(self.head(), pushed)
            git(self.product, "checkout", "-q", "--detach", pushed)  # the next candidate starts from the head
        self.prepare_change("item", l8i.NESTED, l8i.PROMOTED)


class FrameAcceptor(unittest.TestCase):
    def test_a_changed_subjects_fresh_agent_is_routed_counts_and_integrates(self) -> None:
        """The frames an agent's task may answer are a pending native cutover's (7a-R6): dispatched, admitted as
        independent, and enough for the cutover to integrate with no human acceptance."""

        with holder(Cutover) as f:
            f.prepare_candidate("item", {"pkg/a.py": "a = 2\n"})
            f.cutover(f.cutover_record())
            f.equivalence()  # condition 2 for changed content; not the acceptance
            w = f.frame_workflow()
            (o,) = w.of_kind("ACCEPT")
            makers = w.d.j.transformation_authors(f.x)
            self.assertNotIn("UNKNOWN", makers)
            self.assertEqual((w.judged_authors(o), w.eligible_judges(o)), (makers, (f.human(), FRESH)))
            _, issued, brief = f.dispatch("ACCEPT")
            self.assertNotIn(b"authorship is unknown", brief if isinstance(brief, bytes) else brief.encode())
            frame = {"transformation": f.x}
            verdict = f.bind(record("ACCEPTANCE", target=o.target, outcome="PASS", frame=frame,
                                    basis=[content("s1", o.target["rev"])]), issued)
            result = f.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                                   frame=frame, fields={"slots": dict(NONE_FOUND)}), issued)
            got = f.admit(f.signed(issued, [verdict, result]))
            self.assertIn(verdict["id"], got.admitted, got)
            d = f.derive()
            self.assertEqual(d.j.judged_authors(verdict["id"], d.s.position_of(verdict["id"])), makers,
                             "routing and classification read one authorship")
            self.assertIs(d.j.nonind(verdict["id"]), False)
            f.review()
            f.publish_change()
            self.assertEqual(f.state().mode_spec("s1"), NATIVE)

    def test_the_routing_reads_an_ordinary_changed_subject_alike(self) -> None:
        with holder(Carrier) as f:
            f.prepare_candidate("item", {"pkg/a.py": "a = 2\n"})
            w, o = f.assert_classified_alike(self, "s1")
            self.assertEqual(w.eligible_judges(o), (f.human(), FRESH))

    def test_earlier_systems_keep_the_human_route(self) -> None:
        with holder(Carrier, SYSTEM="ssds-rules/3") as f:
            f.prepare_candidate("item", {"pkg/a.py": "a = 2\n"})
            w, o = f.accept("s1")
            self.assertEqual((w.judged_authors(o), w.eligible_judges(o)), (frozenset({"UNKNOWN"}), (f.human(),)))

    def test_d2_acceptance_stays_a_humans(self) -> None:
        with native_fixture("D2") as f:
            f.assessed_carrier("item", {"pkg/a.py": "a = 2\n"})
            f.cutover(f.cutover_record())
            w = f.frame_workflow()
            (o,) = w.of_kind("ACCEPT")
            self.assertEqual((o.holder, w.judged_authors(o), w.eligible_judges(o)),
                             ("HUMAN", frozenset({"UNKNOWN"}), (f.human(),)))

    def test_an_unchanged_subject_keeps_its_admitted_authors(self) -> None:
        """Genesis content has no recorded author, so a frame that leaves ``s1`` alone still routes to a human."""

        with holder(Carrier) as f:
            f.prepare_candidate("item", {"design.md": "# Design, revised\n"})
            w, o = f.accept("s1")
            self.assertEqual((w.judged_authors(o), w.eligible_judges(o)), (frozenset({"UNKNOWN"}), (f.human(),)))

    def test_a_promotion_counts_its_source_as_admission_does(self) -> None:
        """A promoted ``p``'s acceptance cites its source's content, whose authors Admission also counts."""

        for push in (False, True):
            with self.subTest(source="unknown" if push else "known"), holder(Promotion, PUSH=push) as f:
                f.promote()
                s = f.frame_workflow().s
                self.assertNotIn("UNKNOWN", s.authors("p", s.cur("p")), "p's own content has a recorded author")
                parent = f.acceptance("s1")
                w, o = f.assert_classified_alike(self, "p", f.source_basis(parent))
                self.assertEqual(("UNKNOWN" in w.judged_authors(o), FRESH in w.eligible_judges(o)), (push, not push))


if __name__ == "__main__":
    unittest.main()
