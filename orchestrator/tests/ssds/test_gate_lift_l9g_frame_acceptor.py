"""F-L9G4-2 (SD-323): who may accept a D3 or D4 subject that its own pending carrier changed.

Routing (``Workflow.judged_authors`` and ``eligible_judges``) reads the authors of the subject's revision as Admission's
classification does (``Judgment.piece_authors``; Manual §5.10 (b): "Authorship is a ledger fact, read the same way by
every rule"). On ``ssds-rules/4`` only; ``/3`` keeps the human-only routing, and D1 and D2 acceptance is a human's by
rule. A subject the carrier promotes, restores or newly declares keeps the admitted reading: Admission classifies its
acceptance over every content entry it cites, which routing cannot know.
"""

from __future__ import annotations

import unittest
from dataclasses import replace

from ssds.derivation import Support, Workflow
from ssds.derivation.frames import frame_state
from ssds.ledger.read import with_id

from . import test_gate_lift_l8i_integration as l8i
from . import test_phase_f_step4c as step4c
from ._fixtures import record
from ._recutover_fixture import NativeRecut, native_fixture
from ._scenario import Scenario, agent, content, submit
from .test_gate_lift_l9c import NONE_FOUND
from .test_gate_lift_l9g_group7 import holder
from .test_phase_g_7a_schema import NATIVE
from .test_phase_g_7bi_conditions import Premises

FRESH = "agent:fresh-reviewer"
H, O = "human:SHA256:H", "human:SHA256:O"
NESTED, NESTED_FILES, PROMOTED = step4c.NESTED, step4c.NESTED_FILES, step4c.IntegratingRequest.PROMOTED
NEW = '''
    [[unit]]
    id = "w"
    kind = "D3"
    subject = true
    scope = [{ file = "w.md" }]
'''
AGENTS = '[domains.{domain}]\nacceptors = ["class:AGENT", "{human}"]\n'


class Carrier(l8i.SignedCarrier):
    SYSTEM = "ssds-rules/4"
    DOMAIN = "D3"

    def extra_policy(self):
        return AGENTS.format(domain=self.DOMAIN, human=self.human())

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
    """A native cutover of ``s1`` whose carrier also changes it; the domain lets a fresh agent accept."""

    DOMAIN = "D3"
    equivalence = Premises.equivalence

    def extra_policy(self):
        return (AGENTS.format(domain=self.DOMAIN, human=self.human()) + f'cutover_holders = ["{self.human()}"]\n'
                'reconstruction_minimum = "OPAQUE"\n')

    def setUp(self):
        super().setUp()
        self.admission = replace(self.admission, entry_policy=lambda req: None)


def ledger(manifest=NESTED, files=NESTED_FILES, acceptors=("class:AGENT", H, O)):
    """A hand-built ``ssds-rules/4`` ledger with native D3 subjects."""

    native = {"mode": "NATIVE", "ruleset": "ssds-rules/4"}
    named = ", ".join(f'"{a}"' for a in acceptors)
    sc = Scenario(manifest, files, modes={"*": native, "s1": native},
                  policy=f'schema = 1\n[domains.D3]\nacceptors = [{named}]\nhumans = ["{H}", "{O}"]\n')
    genesis = sc.entries[0]["lifecycle"]
    fields = {**genesis, "ruleset": {**genesis["ruleset"], "system": "ssds-rules/4"}}
    sc.entries[0]["lifecycle"] = with_id({k: v for k, v in fields.items() if k != "id"})
    return sc


def routed(sc, x, subject):
    """``subject``'s frame ``ACCEPT``: its authors and eligible judges."""

    s = sc.derive().s
    w = Workflow(Support(frame_state(s.h, s.n, x, s)))
    (o,) = [o for o in w.obligations if o.kind == "ACCEPT" and o.target["subject"] == subject]
    return w.judged_authors(o), w.eligible_judges(o)


class FrameAcceptor(unittest.TestCase):
    def test_a_changed_subjects_fresh_agent_is_routed_counts_and_integrates(self) -> None:
        """The frames an agent's task may answer are a pending native cutover's (7a-R6): dispatched, admitted as
        independent, and enough for the cutover to integrate with no human acceptance."""

        for domain in ("D3", "D4"):
            with self.subTest(domain), holder(Cutover, DOMAIN=domain) as f:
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

    def test_a_human_maker_and_a_restored_revisions_earlier_author_are_excluded(self) -> None:
        sc = ledger()
        sc.integrate({"pkg/a.py": "a = 2\n"}, H, "t0")
        sc.integrate({"pkg/a.py": "a = 3\n"}, agent("b"), "t1")
        made, _, _ = submit(sc, {"pkg/a.py": "a = 4\n"}, H, "t2")
        self.assertEqual(routed(sc, made, "s1"), (frozenset({H}), (O, FRESH)))
        restored, _, _ = submit(sc, {"pkg/a.py": "a = 2\n"}, agent("m"), "t3")
        authors, judges = routed(sc, restored, "s1")
        self.assertTrue({H} < authors and "UNKNOWN" not in authors, authors)
        self.assertEqual(judges, (O, FRESH))

    def test_an_author_recorded_after_the_candidates_base_is_excluded(self) -> None:
        """``H`` integrates the pending candidate's revision, and it is then set back: ``H`` is still its author."""

        sc = ledger()
        x, _, _ = submit(sc, {"pkg/a.py": "a = 5\n"}, agent("m"), "t0")
        before, judges = routed(sc, x, "s1")
        self.assertEqual(judges, (H, O, FRESH))
        sc.integrate({"pkg/a.py": "a = 5\n", "other.md": "# Other\n"}, H, "t1")  # more than X, so not X itself
        sc.integrate({"pkg/a.py": "a = 1\n"}, agent("b"), "t2")
        self.assertEqual(routed(sc, x, "s1"), (before | {H}, (O, FRESH)))

    def test_a_policy_naming_only_humans_offers_no_agent(self) -> None:
        sc = ledger(acceptors=(H, O))
        x, _, _ = submit(sc, {"pkg/a.py": "a = 4\n"}, agent("m"), "t0")
        self.assertEqual(routed(sc, x, "s1")[1], (H, O))

    def test_a_promoted_or_new_subject_keeps_the_admitted_reading(self) -> None:
        """Its acceptance may cite its former source, a completeness judgment or its governing closure (§19.4, §4.3)."""

        unknown = (frozenset({"UNKNOWN"}), (H, O))
        sc = ledger()
        x, _, _ = submit(sc, {"pkg/sub/u.py": "u = 2\n"}, agent("m"), "t0", manifest=PROMOTED)
        self.assertEqual(routed(sc, x, "p"), unknown, "promoted and changed")
        x, _, _ = submit(sc, {"w.md": "# W\n"}, agent("m"), "t1", manifest=NESTED + NEW)
        self.assertEqual(routed(sc, x, "w"), unknown, "newly declared")
        sc.integrate({"pkg/sub/u.py": "u = 2\n"}, H, "t2")
        x, _, _ = submit(sc, {}, agent("m"), "t3", manifest=PROMOTED)
        self.assertEqual(routed(sc, x, "p"), (frozenset({H}), (O, FRESH)), "promoted unchanged: its admitted author")


if __name__ == "__main__":
    unittest.main()
