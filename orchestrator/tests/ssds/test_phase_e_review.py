"""Repairs of the Phase E Review of 09f3505 (different family, B1-B6), each case failing on the reviewed code.

The constructions are the Review's executed trajectories (its scratch ``probes.py``), run through the real
derivation and renderer; expected values are the Review's discriminators, written from Manual §10.4 (SD-36),
§5.5 and §16.6, §16.5, §16.3 (3) and §16.8, never computed by the rule under test.
"""

from __future__ import annotations

import json
import os
import unittest

from ssds.derivation import Workflow, queries
from ssds.ledger.read import transformation_id, with_id

from ssds.derivation.evidence import obligation_token
from ._fixtures import finding_digest, typed_findings
from ._scenario import designated, store
from ._scenario import attested
from . import test_assessment as ta
from . import test_step5_review
from ._fixtures import record
from ._scenario import HUMAN, Scenario, challenge, content, judgment, on_record
from .test_briefs import renderer, section
from .test_lint import CONV_DECLARATION, FILES, MANIFEST, RUNNERS
from .test_obligations import TWO
from .test_routes import Flow, document_item

D4_RECORDS = MANIFEST.replace('id = "records"\n    kind = "EVIDENCE_RECORD"', 'id = "records"\n    kind = "D4"')
#: ``tests.conv`` evidences ``records`` (an authored EVIDENCES relation), whose domain requires evidence: the obligation
#: is the relation's (§10.2; Phase F reading F87).
EVIDENCED = {**FILES, "specs/conv.ssds-spec.toml": "# ssds:rel EVIDENCES records\n" + CONV_DECLARATION}
HEALTH = obligation_token("records", "tests.conv")


class EvidenceFlow(Flow):
    """An item writing a D4 unit whose domain requires evidence ``health``."""

    def __init__(self) -> None:
        text = document_item().replace("secondary = []", 'secondary = [{ check = "TEST_INTEGRITY.no_skips" }, '
                                                         '{ check = "BOUNDARY.write_scope" }]')
        self.sc = Scenario(D4_RECORDS, {**EVIDENCED, "plans/work.md": text}, policy='schema = 1\n[domains.D4]\nevidence = true\n' + RUNNERS)
        self.counter = 0
        self.accept_plan()

    def assessment(self, realization: dict, outcome: str) -> dict:
        fields = {"mode": "ORDINARY", "reading": {"unit": "tests.conv", "rev": self.sc.rev("tests.conv")}}
        if outcome == "FAIL":
            fields["failing_outputs"] = ["x"]
        rec = judgment("EVIDENCE_ASSESSMENT", {"realization": realization["id"], "obligation": HEALTH}, outcome,
                       basis=[on_record(realization["id"]), content("tests.conv", self.sc.rev("tests.conv"))], fields=fields)
        self.sc.admit(rec)
        return rec


class Discharge(unittest.TestCase):
    def test_b1_an_item_reads_its_subjects_evidence_at_every_head(self) -> None:
        f = EvidenceFlow()
        x, cand = f.submit("# Records\nDone.\n")
        view = f.sc.view(cand)
        real = with_id(record("REALIZATION", target={"spec": {"unit": "tests.conv", "rev": f.sc.rev("tests.conv")},
                                                     "claim": [{"unit": "records", "rev": view.rev("records")}]},
                              outcome="COMPLETE", actor="machinery:runner-ci@ed25519:test", actor_class="MACHINERY",
                              fields={"execution": designated({"tree": cand, "units": [], "reads": []}),
                                      "configuration": {"spec": "spec", "fixed": []}, "evaluated": store(f.sc, {"x": 2, "x_verdict": "PASS"})}))
        f.sc.admit(real)
        f.assessment(real, "PASS")
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        self.assertEqual(f.item().discharge(), "DISCHARGED")
        f.assessment(real, "FAIL")
        w = f.w()
        self.assertLess(w.d.a.ev("records", HEALTH, w._value, w.d.base, w.d.j.nonind), 2)
        self.assertEqual(f.item().discharge(), "OPEN", "never latched (SD-36): no provisional permission was given")
        self.assertNotEqual(f.item().route.route, "discharged")


class EvidenceProjection(unittest.TestCase):
    def test_b2_a_challenged_assessment_is_no_supporting_premise(self) -> None:
        r = ta.Runs()
        real = r.run(r.tree("T0"), ta.GOOD)
        passing = judgment("EVIDENCE_ASSESSMENT", {"realization": real["id"], "obligation": ta.OBL}, "PASS",
                           basis=[on_record(real["id"]), content("spec", r.sc.rev("spec"))],
                           fields={"mode": "ORDINARY", "reading": {"unit": "spec", "rev": r.sc.rev("spec")}})
        r.sc.admit(passing)
        self.assertTrue(Workflow(r.sc.derive()).briefing.required_evidence("code")[0]["holds"])
        r.sc.admit(challenge({"record": passing["id"]}))
        w = Workflow(r.sc.derive())
        self.assertEqual(w.d.current(passing["id"]), 0)
        (entry,) = [e for e in queries.evidence(w, "code") if e.get("assessment") == passing["id"]]
        self.assertNotEqual(entry["status"], "current", "a non-current assessment is not current evidence")
        (required,) = w.briefing.required_evidence("code")
        self.assertEqual((required["holds"], required["via"]), (False, []))
        self.assertNotEqual(required["status"], "holding")


class ReviewBriefs(unittest.TestCase):
    def review_of(self, f: Flow, x: str):
        w = f.w()
        return w, next(o for o in w.of_kind("REVIEW") if o.target.get("transformation") == x)

    def test_b3_unresolved_findings_survive_a_prose_amendment(self) -> None:
        f = Flow()
        x, cand = f.submit("# Records\nFirst candidate.\n")
        earlier = f.review(x, cand, "NO_PASS", findings=[{"obligation": "o1", "units": ["records"], "detail": "FIRST_FINDING"}])
        f.sc.absorb({"plans/work.md": document_item(prose="Document it differently.\n")})
        f.accept_plan()
        x2, _ = f.submit("# Records\nSecond candidate.\n")
        w, o = self.review_of(f, x2)
        carried = w.briefing.carried(o)
        self.assertIn(earlier["id"], [c["record"] for c in carried])
        self.assertIn(finding_digest("FIRST_FINDING"), section(renderer(w).brief(o), "Carried objections (another judge's)"))

    def test_b4_the_review_brief_shows_the_actual_edit(self) -> None:
        for value in ("REVIEW_PROBE_ALPHA", "REVIEW_PROBE_BETA"):
            with self.subTest(value=value):
                f = Flow()
                x, cand = f.submit(f"# Records\n{value}\n")
                w, o = self.review_of(f, x)
                diff = section(renderer(w).brief(o), "Candidate diff and machine-produced facts")
                self.assertIn(f"+{value}", diff, "the candidate's changed text")
                self.assertIn(cand, diff, "bound to the candidate")
                self.assertIn(x, diff, "and to its transformation")

    def test_b5_governing_text_at_the_bound_revision(self) -> None:
        f = Flow()
        old = f.sc.rev("design")
        f.sc.absorb({"plans/work.md": document_item().replace("[contract]", f'governing = ["design@{old}"]\n[contract]')})
        f.accept_plan()
        f.sc.absorb({"design.md": "# Design\nREVIEW_PROBE_NEW_GOVERNING_TEXT\n"})
        governing = section(renderer(f.w()).brief(f.item().obligation), "3. Governing content")
        self.assertNotIn("REVIEW_PROBE_NEW_GOVERNING_TEXT", governing, "never the current text in its place")
        self.assertIn("# Design", governing)
        self.assertIn(old, governing)

    def test_b5_an_unavailable_revision_is_said_to_be(self) -> None:
        f = Flow()
        missing = "sha256:" + "d" * 64
        f.sc.absorb({"plans/work.md": document_item().replace("[contract]", f'governing = ["design@{missing}"]\n[contract]')})
        f.accept_plan()
        governing = section(renderer(f.w()).brief(f.item().obligation), "3. Governing content")
        self.assertIn("UNAVAILABLE", governing)


class Inspector(unittest.TestCase):
    def test_b6_a_qualified_gate_stays_an_entry_until_superseded(self) -> None:
        sc = Scenario(TWO, {"arch.md": "a\n", "impl.md": "i\n", "spec.toml": "s\n"},
                      policy='schema = 1\n[domains.D3]\ngates = ["g"]\ngate_holders = ["human:SHA256:alice"]\n'
                             'humans = ["human:SHA256:alice"]\n')
        w = Workflow(sc.derive())
        gate = next(o for o in w.of_kind("GATE") if o.target["subject"]["subject"] == "arch")
        qualified = judgment("GATE_DECISION", dict(gate.target, core="sha256:" + "c" * 64), "ACCEPT", actor=HUMAN,
                             basis=[content("arch", sc.rev("arch"))],
                             fields={"adequacy": "ADEQUATE", "qualification": "QUALIFIED"})
        sc.admit(qualified)
        w = Workflow(sc.derive())
        self.assertEqual(w.of_kind("GATE"), [], "no further gate answer is owed")
        entries = {e["obligation"]: e for e in renderer(w).inspector()["entries"]}
        self.assertIn(qualified["id"], entries, "§16.8: visible while eligible")
        self.assertEqual(entries[qualified["id"]]["kind"], "QUALIFIED_GATE")
        sc.admit(judgment("ACCEPTANCE", sc.triple("impl"), "PASS", actor=HUMAN, basis=[content("impl", sc.rev("impl"))]))
        self.assertIn(qualified["id"], {e["obligation"] for e in renderer(Workflow(sc.derive())).inspector()["entries"]},
                      "after an unrelated admission")
        superseding = judgment("GATE_DECISION", dict(gate.target, core="sha256:" + "c" * 64), "ACCEPT", actor=HUMAN,
                               basis=[content("arch", sc.rev("arch"))], supersedes=[qualified["id"]],
                               fields={"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"})
        sc.admit(superseding)
        self.assertNotIn(qualified["id"], {e["obligation"] for e in renderer(Workflow(sc.derive())).inspector()["entries"]},
                         "authorized supersession removes it")



# -- the re-Review of b791215 (E-B1 to E-B4): its executed constructions (scratch probes.py), as tests --------


def _submit(f: Flow, changes: dict, tree_edit=None) -> tuple[str, str]:
    from ._scenario import agent, fresh
    from .test_routes import SLOTS

    f.counter += 1
    task = f"probe-task-{f.counter}"
    base, cand, x, _ = f._candidate(changes)
    if tree_edit:
        t = dict(f.sc.trees[cand])
        tree_edit(t)
        cand = f.sc.add_tree(t)
        x = transformation_id(base, cand)
    holder = f.item()
    binding = dict(fresh(agent("maker"), task), obligation=holder.obligation.id, item={"unit": holder.unit, "rev": f.sc.rev(holder.unit)})
    result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                    outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                    fields={"slots": SLOTS})
    f.sc.admit(with_id(dict(result, binding=binding)))
    return x, cand


def _realization(f, unit: str = "records") -> dict:
    real = with_id(record("REALIZATION", target={"spec": {"unit": "tests.conv", "rev": f.sc.rev("tests.conv")},
                                                 "claim": [{"unit": unit, "rev": f.sc.rev(unit)}]},
                          outcome="COMPLETE", actor="machinery:runner-ci@ed25519:test", actor_class="MACHINERY",
                          fields={"execution": designated({"tree": f.sc.head, "units": [], "reads": []}),
                                  "configuration": {"spec": "spec", "fixed": []}, "evaluated": store(f.sc, {"x": 2, "x_verdict": "PASS"})}))
    f.sc.admit(real)
    return real


def _partitioned_with_evidence():
    from .test_partition import NOTES, PartFlow, plan

    f = PartFlow.__new__(PartFlow)
    text = plan().replace('verifier = "REVIEW"', 'verifier = "REVIEW"\nsecondary = [{check="TEST_INTEGRITY.no_skips"}, '
                                                 '{check="BOUNDARY.write_scope"}]')
    f.sc = Scenario(D4_RECORDS + NOTES, {**EVIDENCED, "plans/work.md": text, "notes/a.md": "a\n", "notes/b.md": "b\n"},
                    policy='schema = 1\n[domains.D4]\nevidence = true\n' + RUNNERS)
    f.counter = 0
    f.accept_plan()
    f.spend(f.item().obligation)
    f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
    f.work_part(f.item().parts[0], {"records.md": "# Records done\n"})
    real = _realization(f)
    EvidenceFlow.assessment(f, real, "PASS")
    f.work_part(f.item().parts[1], {"notes/a.md": "a done\n", "notes/b.md": "b done\n"})
    f.item_level("PASS")
    return f, real


class ReReview(unittest.TestCase):
    """The re-Review of b791215: E-B1 to E-B4, each failing on b791215, with the controls it named."""

    def override(self, f, subjects: list[str]) -> None:
        from ._scenario import OWNER

        c = challenge(f.sc.triple("design"))
        f.sc.admit(c)
        f.sc.admit(judgment("RISK_OVERRIDE", {"record": c["id"]}, None, actor=OWNER,
                            fields={"continuation": {"subjects": subjects, "items": ["plan.work.item"], "kinds": ["DOCUMENT"]}}))

    def test_e_b1_no_composite_discharge_around_an_open_part(self) -> None:
        f, real = _partitioned_with_evidence()
        self.assertEqual(f.item().discharge(), "DISCHARGED")
        EvidenceFlow.assessment(f, real, "FAIL")
        self.assertEqual(f.item().discharge(), "OPEN")
        self.override(f, [])
        item = f.item()
        self.assertIn("OPEN", [p.discharge() for p in item.parts])
        self.assertEqual(item.discharge(), "OPEN", "a part outside the provisional permission keeps the whole open")
        self.assertNotEqual(item.route.route, "discharged")

    def test_e_b1_complete_permission_discharges_provisionally(self) -> None:
        f, real = _partitioned_with_evidence()
        EvidenceFlow.assessment(f, real, "FAIL")
        self.override(f, ["records", "notes.a", "notes.b"])
        item = f.item()
        self.assertEqual(item.discharge(), "DISCHARGED_PROVISIONAL")
        self.assertTrue(all(p.discharge() in ("DISCHARGED", "DISCHARGED_PROVISIONAL") for p in item.parts))

    def test_e_b2_an_item_level_re_review_carries_earlier_findings(self) -> None:
        from .test_partition import partitioned_and_worked

        f = partitioned_and_worked()
        old = f.item_level("NO_PASS", [{"part": 0, "units": ["records"], "detail": "WHOLE_RESULT_FINDING"}])
        f.work_part(f.item().parts[0], {"records.md": "# Repaired result\n"})
        w = f.w()
        o = next(o for o in w.of_kind("REVIEW") if o.target.get("integrated") == "ITEM")
        self.assertIn(old["id"], [c["record"] for c in w.briefing.carried(o)])
        self.assertIn(finding_digest("WHOLE_RESULT_FINDING"), section(renderer(w).brief(o), "Carried objections (another judge's)"))

    def diff(self, edit, addition: bool = False) -> str:
        from .test_partition import NOTES

        f = Flow()
        if addition:
            text = document_item(write_scope='["records.md", "notes/"]').replace('affected = ["records.md"]',
                                                                                 'affected = ["records.md", "notes/"]')
            f.sc = Scenario(MANIFEST + NOTES, {**FILES, "plans/work.md": text, "notes/b.md": "b\n"})
            f.accept_plan()
        x, _ = _submit(f, {}, tree_edit=edit)
        w = f.w()
        o = next(o for o in w.of_kind("REVIEW") if o.target.get("transformation") == x)
        return section(renderer(w).brief(o), "Candidate diff and machine-produced facts")

    def test_e_b3_added_entry_types_are_distinguished(self) -> None:
        from ssds.content import Entry

        bodies = []
        for mode in ("100644", "100755", "120000"):
            d = self.diff(lambda t, m=mode: t.__setitem__("notes/a.md", Entry(m, b"target\n")), addition=True)
            bodies.append(d[d.index("### notes/a.md"):])
        self.assertEqual(len(set(bodies)), 3, "regular, executable and symbolic-link additions")
        self.assertIn("absent -> link 120000", bodies[2])

    def test_e_b3_a_final_newline_edit_is_kept(self) -> None:
        from ssds.content import Entry

        bodies = []
        for data in (b"# Records\nSAME_TEXT", b"# Records\nSAME_TEXT\n"):
            d = self.diff(lambda t, v=data: t.__setitem__("records.md", Entry("100644", v)))
            bodies.append(d[d.index("### records.md"):])
        self.assertNotEqual(bodies[0], bodies[1])
        self.assertIn("\\ No newline at end of file", bodies[0])

    def test_e_b3_controls(self) -> None:
        from ssds.content import Entry

        for label, edit, needle in (("deletion", lambda t: t.pop("records.md"), "-# Records"),
                                    ("mode", lambda t: t.__setitem__("records.md", Entry("100755", t["records.md"].data)),
                                     "100644 -> 100755"),
                                    ("type", lambda t: t.__setitem__("records.md", Entry("120000", b"target\n")),
                                     "100644 -> 120000"),
                                    ("binary", lambda t: t.__setitem__("records.md", Entry("100644", b"\xff\xfe\x00")),
                                     "binary content:")):
            with self.subTest(label=label):
                self.assertIn(needle, self.diff(edit))

    def test_e_b4_an_eligible_qualified_gate_stays_visible_when_not_current(self) -> None:
        sc = Scenario(TWO, {"arch.md": "a\n", "impl.md": "i\n", "spec.toml": "s\n"},
                      policy='schema = 1\n[domains.D3]\ngates = ["g"]\ngate_holders = ["human:SHA256:alice"]\n'
                             'humans = ["human:SHA256:alice"]\n')
        w = Workflow(sc.derive())
        gate = next(o for o in w.of_kind("GATE") if o.target["subject"]["subject"] == "arch")
        qualified = judgment("GATE_DECISION", dict(gate.target, core="sha256:" + "c" * 64), "ACCEPT", actor=HUMAN,
                             basis=[content("arch", sc.rev("arch"))], fields={"adequacy": "ADEQUATE", "qualification": "QUALIFIED"})
        sc.admit(qualified)
        sc.admit(challenge({"record": qualified["id"]}))
        w = Workflow(sc.derive())
        self.assertEqual(w.d.current(qualified["id"]), 0)
        self.assertIn(qualified["id"], w.d.eligible_gate_decisions("arch", "g"))
        entries = {e["obligation"]: e for e in renderer(w).inspector()["entries"]}
        self.assertIn(qualified["id"], entries, "only loss of eligibility or supersession removes it")
        self.assertEqual(entries[qualified["id"]]["evidence_core"]["current"], "F")


# -- the re-Review of 89684fb (E-R1): retained work across partition history, its constructions as tests -----


FOLLOWUP_UNIT = '''
    [[unit]]
    id = "plan.work.followup"
    part_of = "plan.work"
    subject = false
    scope = [{ file = "plans/work.md", heading = ["Followup"] }]
'''


def _retained_flow():
    from .test_lint import item_block, plan_text
    from .test_partition import NOTES, PartFlow, plan

    text = plan().replace('verifier = "REVIEW"', 'verifier = "REVIEW"\nsecondary = [{check="TEST_INTEGRITY.no_skips"}, '
                                                 '{check="BOUNDARY.write_scope"}]')
    followup = item_block(kind="DOCUMENT", write_scope='["notes/b.md"]', affected='["notes/b.md"]', o1_verifier='"REVIEW"',
                          secondary="[]", dependencies="{}", extra_item='depends_on = ["work"]')
    followup = followup.replace('item = "work"', 'item = "followup"').replace('ref = "#item"', 'ref = "#followup"')
    text += "\n## Followup" + plan_text(followup).split("## Item", 1)[1]

    class RetainedFlow(PartFlow):
        def __init__(self) -> None:
            self.sc = Scenario(D4_RECORDS + NOTES + FOLLOWUP_UNIT, {**EVIDENCED, "plans/work.md": text, "notes/a.md": "a\n",
                                                                    "notes/b.md": "b\n"},
                               policy='schema = 1\n[domains.D4]\nevidence = true\n' + RUNNERS)
            self.counter = 0
            from ._scenario import OWNER

            units = ["plan.work.item", "plan.work.followup"]
            sc = self.sc
            sc.admit(*attested(judgment(
                "PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=OWNER,
                basis=[content("plan.work.objective", sc.rev("plan.work.objective"))]
                + [content(u, sc.rev(u), "PLAN_CONTROL") for u in units],
                fields={"objective": {"unit": "plan.work.objective", "rev": sc.rev("plan.work.objective")},
                        "items": [{"unit": u, "rev": sc.rev(u)} for u in units]})))

        def item(self):
            return self.w().items.by_id("plan.work", "work")

    return RetainedFlow()


def _retained(kind: str):
    f = _retained_flow()
    if kind == "whole":  # history A: the whole item integrated the work before its first partition
        x, cand = _submit(f, {"records.md": "# Retained whole result\n"})
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        real = _realization(f)
        EvidenceFlow.assessment(f, real, "PASS")
        assert f.item().discharge() == "DISCHARGED"
        EvidenceFlow.assessment(f, real, "FAIL")
        assert f.item().discharge() == "OPEN"
        f.attempt(f.item().obligation, "notes/a.md")
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records", "notes.a"]), (["o2", "o3"], ["notes.b"])])
        f.work_part(f.item().parts[0], {"notes/a.md": "a final\n"})
        f.work_part(f.item().parts[1], {"notes/b.md": "b final\n"})
    else:  # history B: a part integrated the work, then was replaced by a re-partition
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records", "notes.a"]), (["o2", "o3"], ["notes.b"])])
        f.work_part(f.item().parts[0], {"records.md": "# Retained part result\n"})
        real = _realization(f)
        EvidenceFlow.assessment(f, real, "PASS")
        f.work_part(f.item().parts[1], {"notes/b.md": "b done\n"})
        f.item_level("PASS")
        assert f.item().discharge() == "DISCHARGED"
        EvidenceFlow.assessment(f, real, "FAIL")
        assert f.item().discharge() == "OPEN"
        f.attempt(f.item().parts[0].obligation, "notes/a.md")
        f.partition(f.budget_decision(f.item().parts[0]), [(["o1"], ["records", "notes.a"])])
        replacement = next(p for p in f.item().parts if p.share[2] == frozenset({"o1"}))
        f.work_part(replacement, {"notes/a.md": "a replaced\n"})
    f.item_level("PASS")
    return f


class RetainedWork(unittest.TestCase):
    """E-R1: a failing term of retained work reopens the item across partition history, its restoring route is
    live and dependent work waits; complete permission gives at most provisional discharge."""

    def check(self, kind: str) -> None:
        for scope, want in ((None, "OPEN"), ([], "OPEN"), (["records", "notes.a", "notes.b"], "DISCHARGED_PROVISIONAL")):
            with self.subTest(history=kind, permission=scope):
                f = _retained(kind)
                if scope is not None:
                    ReReview().override(f, scope)
                w = f.w()
                item = w.items.by_id("plan.work", "work")
                followup = w.items.by_id("plan.work", "followup")
                self.assertIn("records", item.subjects, "the retained subject is the item's")
                self.assertEqual(item.discharge(), want)
                if want == "OPEN":
                    self.assertNotEqual(item.route.route, "discharged")
                    self.assertEqual(followup.readiness().state, "WAITING", "dependent work waits")
                    restoring = [p for p in item.parts if p.discharge() == "OPEN"]
                    self.assertTrue(restoring, "the part that answers for the retained work reopens")
                    self.assertIn(restoring[0].route.route.split(":")[0], ("re-dispatch", "COORDINATE", "dispatch"))

    def test_history_a_work_of_the_whole_before_its_partition(self) -> None:
        self.check("whole")

    def test_history_b_work_of_a_replaced_part(self) -> None:
        self.check("replacement")

    def test_retained_work_no_part_covers_goes_to_the_principal(self) -> None:
        f = _retained_flow()
        x, cand = _submit(f, {"records.md": "# Retained whole result\n"})
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        real = _realization(f)
        EvidenceFlow.assessment(f, real, "PASS")
        EvidenceFlow.assessment(f, real, "FAIL")
        f.attempt(f.item().obligation, "notes/a.md")
        f.partition(f.budget_decision(f.item()), [(["o1"], ["notes.a"]), (["o2", "o3"], ["notes.b"])])
        f.work_part(f.item().parts[0], {"notes/a.md": "a final\n"})
        f.work_part(f.item().parts[1], {"notes/b.md": "b final\n"})
        f.item_level("PASS")
        item = f.item()
        self.assertEqual(item.uncovered_subjects, frozenset({"records"}))
        self.assertEqual(item.discharge(), "OPEN")
        self.assertEqual(item.route.route, "COORDINATE:item-level-no-part", "the principal decides, on SD-54's chain")
        self.assertTrue(item.route.decisions)


def _tighten(f) -> None:
    """An R1 tightening (SD-52): one more required slot gives the item a new revision and keeps its obligation."""

    text = f.sc.files["plans/work.md"]
    old = 'slots = ["claims", "unverified_assumptions", "deviations"]'
    assert old in text
    f.sc.absorb({"plans/work.md": text.replace(old, old[:-1] + ', "findings"]', 1)})


class RetainedAcrossRevisions(unittest.TestCase):
    """Same-family check of 100c8ae8: retained work survives an R1 tightening, which keeps a still-valid partition
    under SD-175 (C27 (a); it used to leave it) (R1), and a
    PARTITION that does not cover a no-part condition derives the chain's next decision once its parts are done,
    never leaving the item waiting on a finished partition (R2)."""

    def history_c(self, scope=None, keyed=True):
        from unittest import mock

        from . import test_partition

        f = _retained_flow()
        f.spend(f.item().obligation)
        split = [(["o1"], ["records", "notes.a"]), (["o2", "o3"], ["notes.b"])]
        f.partition(f.budget_decision(f.item()), split)
        f.work_part(f.item().parts[0], {"records.md": "# Part result under the first revision\n"}, keyed)
        real = _realization(f)
        EvidenceFlow.assessment(f, real, "PASS")
        f.work_part(f.item().parts[1], {"notes/b.md": "b done\n"})
        f.item_level("PASS")
        assert f.item().discharge() == "DISCHARGED"
        EvidenceFlow.assessment(f, real, "FAIL")
        rev = f.sc.rev("plan.work.item")
        _tighten(f)
        # SD-175 (C27 (a); gate-lift plan §4.7): the budget-spent decision is keyed on the obligation's identity, so
        # this R1 tightening (one more slot) keeps the still-valid PARTITION and its parts (it used to leave them)
        assert f.sc.rev("plan.work.item") != rev and f.item() is not None and f.item().partition is not None
        self.assertEqual(len(f.item().parts), 2, "the same split, kept")
        self.assertIn("records", f.item().subjects, "its part's work is still the item's")
        # §10.4: an R1 tightening after integration re-dispatches the kept parts; they are re-done at the new revision
        with mock.patch.object(test_partition, "SLOTS", dict(test_partition.SLOTS, findings={"none": "NONE_FOUND"})):
            f.work_part(f.item().parts[0], {"notes/a.md": "a at the new revision\n"})
            f.work_part(f.item().parts[1], {"notes/b.md": "b at the new revision\n"})
            f.item_level("PASS")
        if scope is not None:
            ReReview().override(f, scope)
        return f

    def test_r1_tightening_keeps_retained_work(self) -> None:
        for scope, want, keyed in ((None, "OPEN", True), (["records", "notes.a", "notes.b"], "DISCHARGED_PROVISIONAL", True),
                                   (None, "OPEN", False)):
            with self.subTest(permission=scope, keyed=keyed):  # unkeyed: found by the part obligation it was bound to
                w = self.history_c(scope, keyed).w()
                item, followup = w.items.by_id("plan.work", "work"), w.items.by_id("plan.work", "followup")
                self.assertIn("records", item.retained_subjects)
                self.assertEqual(item.discharge(), want)
                if want == "OPEN":
                    self.assertEqual(followup.readiness().state, "WAITING")
                    holding = next(p for p in item.parts if "records" in p.subjects)
                    # SD-175: the kept part keeps its iterations, and its budget (2) is spent by its first enactment
                    # and its re-dispatch at the new revision, so §10.4's one route is COORDINATE (a fresh
                    # partition used to reset it, giving re-dispatch)
                    self.assertEqual((holding.discharge(), holding.route.route), ("OPEN", "COORDINATE:budget-spent"))

    def stranded(self):
        f = _retained_flow()
        x, cand = _submit(f, {"records.md": "# Retained whole result\n"})
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        real = _realization(f)
        EvidenceFlow.assessment(f, real, "PASS")
        EvidenceFlow.assessment(f, real, "FAIL")
        f.attempt(f.item().obligation, "notes/a.md")
        f.partition(f.budget_decision(f.item()), [(["o1", "o2", "o3"], ["notes.a"])])
        f.work_part(f.item().parts[0], {"notes/a.md": "a final\n"})
        f.item_level("PASS")
        (decision,) = [o for o in f.item().route.decisions if o.target.get("condition") == "item-level-no-part"]
        answer = f.partition(decision, [(["o1", "o2", "o3"], ["notes.b"])])  # lint-valid, does not cover records
        f.work_part(next(p for p in f.item().parts if p.discharge() == "OPEN"), {"notes/b.md": "b final\n"})
        f.item_level("PASS")
        return f, answer

    def test_r2_a_partition_not_covering_the_condition_asks_again(self) -> None:
        f, answer = self.stranded()
        item = f.item()
        self.assertEqual(item.uncovered_subjects, frozenset({"records"}))
        self.assertTrue(all(p.discharge() != "OPEN" for p in item.parts))
        self.assertEqual(item.route.route, "COORDINATE:item-level-no-part")
        (decision,) = item.route.decisions
        self.assertEqual(decision.target["after"], answer["id"], "the next decision names the partition it follows")
        self.assertIn(decision.id, {o.id for o in f.w().obligations}, "and it is a derived obligation")
        listed = section(renderer(f.w()).decision(decision), "Plan objective and items")
        self.assertIn('failing retained work no part covers: ["records"]', listed, "the brief names what to cover")
        # a covering answer to it is found and hands the retained work to a part
        f.partition(decision, [(["o1", "o2", "o3"], ["records"])])
        item = f.item()
        holding = next(p for p in item.parts if "records" in p.subjects)
        self.assertEqual(holding.share[0], item.partition.decision)
        self.assertEqual(item.uncovered_subjects, frozenset())
        self.assertEqual(item.route.route, f"partitioned:{item.partition.decision}")


class LifecycleRetained(test_step5_review.Lifecycle):
    """Reading E15 for the no-part condition retained work raises (R2): SD-54's chain when the condition is a failing
    term of retained work no part covers, with one more answer, a lint-valid ``PARTITION`` that does not cover it,
    whose parts are then done; P1-P6 over every such chain, and a covering ``PARTITION`` hands the route to its parts."""

    ALPHABET = test_step5_review.ALPHABET + [("PARTITION-ELSEWHERE", True, a) for a in ("principal", "human")]

    def start(self, condition: str):
        f = _retained_flow()
        x, cand = _submit(f, {"records.md": "# Retained whole result\n"})
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        real = _realization(f)
        EvidenceFlow.assessment(f, real, "PASS")
        EvidenceFlow.assessment(f, real, "FAIL")
        f.attempt(f.item().obligation, "notes/a.md")
        f.partition(f.budget_decision(f.item()), [(["o1", "o2", "o3"], ["notes.a"])])
        f.work_part(f.item().parts[0], {"notes/a.md": "a final\n"})
        f.item_level("PASS")
        assert f.item().route.route == "COORDINATE:item-level-no-part"
        return f

    def amendment(self, f, n: int) -> dict[str, str]:
        import re

        return {"plans/work.md": re.sub(r"Adaptive solver[^\n]*", f"Adaptive solver, round {n}.",
                                        f.sc.files["plans/work.md"], count=1)}

    def suspended(self, f, counted) -> list[str]:
        """No decision of the chain is open while the item waits on live part work: overlapping parts of successive
        partitions reopen each other by drift until a budget sends one to the principal (a disclosed, live path), and
        after an amendment the reopened part waits on the plan's re-acceptance, whose obligation is open."""

        item, w = f.item(), f.w()
        accepting = any(o.kind == "PLAN_ACCEPT" and o.plan == item.plan for o in w.obligations)

        def live(part) -> bool:
            readiness = part.readiness()
            if readiness.state == "READY" or part.route.decisions:
                return True
            return accepting and all(r.startswith("not issuable") for r in readiness.waiting_on)

        if self.route4(f, counted):
            return self.route4(f, counted)  # a ready part never stands in for the no-part decision (E-R3)
        if item.route.route.startswith("partitioned:") and any(live(p) for p in item.parts if p.discharge() == "OPEN"):
            return []
        return ["P1: no open decision to answer"]

    def partition_elsewhere(self, f, d, actor: str, n: int, uncounted: bool):
        rec = f.partition(d, [(["o1", "o2", "o3"], ["notes.b"])], actor=actor)
        if not uncounted:  # its part is done and the item-level review passes; retained records stays uncovered
            f.work_part(next(p for p in f.item().parts if p.share[0] == rec["id"]), {"notes/b.md": f"b, round {n}\n"})
            f.item_level("PASS")
        return rec

    def test_every_chain_up_to_length_two_and_a_sample_of_length_four(self) -> None:
        import random

        rng = random.Random(20261023)
        sample = [s for k in range(2) for s in test_step5_review.chains(k, self.ALPHABET)]
        for k, size in ((2, 24), (3, 12), (4, 12)):  # the full enumeration is LifecycleRetainedFull
            sample += rng.sample(list(test_step5_review.chains(k, self.ALPHABET)), size)
        for seq in sample:
            with self.subTest(chain=seq):
                self.assertEqual(self.replay("item-level-no-part", seq), [])


@unittest.skipUnless(os.environ.get("SSDS_SLOW"), "the named slow check of reading E15: set SSDS_SLOW=1")
class LifecycleRetainedFull(LifecycleRetained):
    def test_every_chain_up_to_length_two_and_a_sample_of_length_four(self) -> None:
        pass

    def test_every_chain_up_to_length_four(self) -> None:
        bad = [(seq, problems) for k in range(5) for seq in test_step5_review.chains(k, self.ALPHABET)
               if (problems := self.replay("item-level-no-part", seq))]
        self.assertEqual(bad, [])


class NoPartObjection(unittest.TestCase):
    """Re-Review of 49bebf3, E-R3: an item-level NO-PASS naming no part goes to the principal whatever the partition's
    shape, even when it reopens the one part whose work it judged; the item-level review of a newer result, which
    alone retires the objection, is derived beside the open decision."""

    def flow(self, size: int, named: bool = False):
        from .test_partition import PartFlow

        f = PartFlow()
        f.spend(f.item().obligation)
        if size == 1:
            f.partition(f.budget_decision(f.item()), [(["o1", "o2", "o3"], ["records", "notes.a", "notes.b"])])
            f.work_part(f.item().parts[0], {"records.md": "# Records done\n", "notes/a.md": "a done\n", "notes/b.md": "b done\n"})
        else:
            f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
            f.work_part(f.item().parts[0], {"records.md": "# Records done\n"})
            f.work_part(f.item().parts[1], {"notes/a.md": "a done\n", "notes/b.md": "b done\n"})
        assert f.item().route.route == "item-level-review"
        f.item_level("NO_PASS", findings=[{"part": 0, "units": ["records"]}] if named else None)
        return f

    def test_every_shape_derives_the_principal_decision(self) -> None:
        for size, named in ((1, False), (2, False), (1, True)):
            with self.subTest(parts=size, named_part=named):
                f = self.flow(size, named)
                item = f.item()
                self.assertEqual(item.discharge(), "OPEN")
                expected = item._decision("item-level-no-part", None)
                if named:
                    self.assertTrue(item.route.route.startswith("partitioned:"), "a named part takes its own route")
                    self.assertEqual(item.parts[0].route.route, "re-dispatch")
                else:
                    self.assertEqual(item.route.route, "COORDINATE:item-level-no-part")
                    self.assertIn(expected.id, {o.id for o in f.w().obligations})

    def carried_review(self, f):
        item = f.item()
        return [o for o in f.w().of_kind("REVIEW") if o.target == item.item_level_target]

    def test_one_part_continuation_ends_in_the_carried_review(self) -> None:
        f = self.flow(1)
        (decision,) = f.item().route.decisions
        answer, _ = f.decide(decision, "AMEND")  # carries no plan change: settled at once
        (following,) = f.item().route.decisions
        self.assertEqual(following.target["after"], answer["id"], "SD-54: the next decision names the answer")
        f.work_part(f.item().parts[0], {"records.md": "# Records redone\n", "notes/a.md": "a redone\n", "notes/b.md": "b redone\n"})
        item = f.item()
        self.assertEqual(item.route.route, "COORDINATE:item-level-no-part", "the open decision stays (review 879fa490 B9)")
        self.assertIn(following.id, {o.id for o in f.w().obligations})
        self.assertTrue(self.carried_review(f), "the review of the newer result, which carries the objection, is owed")
        f.item_level("PASS")
        item = f.item()
        self.assertEqual(item.discharge(), "DISCHARGED")
        self.assertNotIn(following.id, {o.id for o in f.w().obligations}, "a retired objection owes no decision")

    def test_a_partition_answer_hands_over_then_the_carried_review(self) -> None:
        f = self.flow(1)  # the objection reopened the sole part, so the new partition keeps no part (E32)
        (decision,) = f.item().route.decisions
        answer = f.partition(decision, [(["o1", "o2", "o3"], ["records", "notes.a", "notes.b"])])
        self.assertEqual(f.item().route.route, f"partitioned:{answer['id']}")
        self.assertFalse(self.carried_review(f))
        part = next(p for p in f.item().parts if p.share[0] == answer["id"])
        f.work_part(part, {"records.md": "# Records again\n", "notes/a.md": "a again\n", "notes/b.md": "b again\n"})
        self.assertTrue(self.carried_review(f))
        f.item_level("PASS")
        self.assertEqual(f.item().discharge(), "DISCHARGED")


class SettledPartition(unittest.TestCase):
    """Same-family checks of af327075 and 98c4d9a4: a partition answering the no-part chain follows SD-54's one
    post-answer rule, as an ``AMEND`` does. It holds the route until its work has integrated, and a decision owed
    after it is never taken back by a part an objection reopened, redone work or a re-partition."""

    def answered(self):
        f = NoPartObjection().flow(1)
        (decision,) = f.item().route.decisions
        answer = f.partition(decision, [(["o1", "o2", "o3"], ["records", "notes.a", "notes.b"])])
        part = next(p for p in f.item().parts if p.share[0] == answer["id"])
        f.work_part(part, {"records.md": "# r2\n", "notes/a.md": "a2\n", "notes/b.md": "b2\n"})
        return f, answer

    def following(self, f, answer):
        item = f.item()
        self.assertEqual(item.route.route, "COORDINATE:item-level-no-part")
        (following,) = item.route.decisions
        self.assertEqual(following.target["after"], answer["id"], "SD-54: the next decision names the answer")
        self.assertIn(following.id, {o.id for o in f.w().obligations})
        return following

    def test_b1_its_work_integrated_the_next_decision_is_owed_beside_the_carried_review(self) -> None:
        f, answer = self.answered()
        following = self.following(f, answer)
        self.assertTrue(f.item().carried_review_owed, "the review that alone retires the objection runs beside it")
        f.item_level("NO_PASS")  # the carried review objects again, naming no part, and reopens the part
        self.assertEqual(next(p for p in f.item().parts if p.share[0] == answer["id"]).discharge(), "OPEN")
        self.assertEqual(self.following(f, answer).id, following.id)

    def test_s1_redone_work_never_takes_back_the_decision(self) -> None:
        f, answer = self.answered()
        f.item_level("NO_PASS")
        following = self.following(f, answer)
        part = next(p for p in f.item().parts if p.share[0] == answer["id"])
        f.work_part(part, {"records.md": "# r3\n", "notes/a.md": "a3\n", "notes/b.md": "b3\n"})
        self.assertEqual(self.following(f, answer).id, following.id, "the objection stands; so does its decision")

    def test_s1_an_answered_decision_stays_on_the_chain(self) -> None:
        f, answer = self.answered()
        f.item_level("NO_PASS")
        following = self.following(f, answer)
        amend, _ = f.decide(following, "AMEND")  # settled at once
        part = next(p for p in f.item().parts if p.share[0] == answer["id"])
        f.work_part(part, {"records.md": "# r3\n", "notes/a.md": "a3\n", "notes/b.md": "b3\n"})
        (next_,) = f.item().route.decisions
        self.assertEqual(next_.target["after"], amend["id"], "the counted answer is still on the chain")

    def test_s1_two_parts_one_redone(self) -> None:
        f = NoPartObjection().flow(2)
        (decision,) = f.item().route.decisions
        answer = f.partition(decision, [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        for i, files in ((0, {"records.md": "# r2\n"}), (1, {"notes/a.md": "a2\n", "notes/b.md": "b2\n"})):
            f.work_part([p for p in f.item().parts if p.share[0] == answer["id"]][i], files)
        f.item_level("NO_PASS")
        following = self.following(f, answer)
        f.work_part([p for p in f.item().parts if p.share[0] == answer["id"]][0], {"records.md": "# r3\n"})
        self.assertEqual(self.following(f, answer).id, following.id)

    def test_a_partition_whose_parts_a_later_whole_partition_dropped_does_not_hold_the_chain(self) -> None:
        f = NoPartObjection().flow(1)
        (decision,) = f.item().route.decisions
        two = [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])]
        answer = f.partition(decision, two)
        latest = f.item().enactments[-1]  # an out-of-scope NO-PASS of the item's own earlier enactment: a decision
        f.review(latest.transformation, f.item().s.record(latest.result)["target"]["candidate"], "NO_PASS", findings=[])
        (finding,) = [o for o in f.item().route.decisions if o.target.get("condition") is None]
        whole = f.partition(finding, two)  # a partition of the whole item, answering another decision
        item = f.item()
        self.assertTrue(any(p.decision == whole["id"] for p in item.partitions))
        self.assertFalse([p for p in item.parts if p.share[0] == answer["id"]], "it dropped the answer's parts")
        self.assertNotEqual(item.route.route, f"partitioned:{answer['id']}", "a branch with no part left never waits")
        self.following(f, answer)

    def test_c1_every_part_of_a_repartition_integrates_before_the_answer_settles(self) -> None:
        for depth in (1, 2):
            with self.subTest(depth=depth):
                f = NoPartObjection().flow(1)
                (decision,) = f.item().route.decisions
                answer = f.partition(decision, [(["o1", "o2", "o3"], ["records", "notes.a", "notes.b"])])
                part = next(p for p in f.item().parts if p.share[0] == answer["id"])
                f.spend(part.obligation)
                part = next(p for p in f.item().parts if p.share[0] == answer["id"])
                again = f.partition(f.budget_decision(part), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
                files = [{"records.md": "# r2\n"}, {"notes/a.md": "a2\n", "notes/b.md": "b2\n"}]
                leaves = [(again["id"], 0, files[0])]
                if depth == 1:
                    leaves.append((again["id"], 1, files[1]))
                else:  # the second part is re-partitioned in turn
                    second = next(p for p in f.item().parts if p.share[0] == again["id"] and p.share[1] == 1)
                    f.spend(second.obligation, "notes/a.md")
                    second = next(p for p in f.item().parts if p.share[0] == again["id"] and p.share[1] == 1)
                    deeper = f.partition(f.budget_decision(second), [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
                    leaves += [(deeper["id"], 0, {"notes/a.md": "a2\n"}), (deeper["id"], 1, {"notes/b.md": "b2\n"})]
                for k, (rid, index, change) in enumerate(leaves):
                    f.work_part(next(p for p in f.item().parts if p.share[0] == rid and p.share[1] == index), change)
                    if k < len(leaves) - 1:
                        item = f.item()
                        self.assertEqual(item.route.route, f"partitioned:{answer['id']}", "a sibling's work is pending")
                        self.assertFalse([o for o in item.route.decisions if o.target.get("condition") == "item-level-no-part"])
                self.following(f, answer)

    def test_b2_a_repartition_of_the_answers_part_keeps_the_route(self) -> None:
        for shape in ("one part", "two parts"):
            with self.subTest(answer=shape):
                f = NoPartObjection().flow(1)
                (decision,) = f.item().route.decisions
                split = ([(["o1", "o2", "o3"], ["records", "notes.a", "notes.b"])] if shape == "one part"
                         else [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
                answer = f.partition(decision, split)
                if shape == "two parts":
                    sibling = [p for p in f.item().parts if p.share[0] == answer["id"]][1]
                    f.work_part(sibling, {"notes/a.md": "a2\n", "notes/b.md": "b2\n"})
                part = next(p for p in f.item().parts if p.share[0] == answer["id"] and p.discharge() == "OPEN")
                f.spend(part.obligation)
                part = next(p for p in f.item().parts if p.share[0] == answer["id"] and p.discharge() == "OPEN")
                again = f.partition(f.budget_decision(part), [(sorted(part.share[2]), list(part.share[3]))])
                item = f.item()
                self.assertEqual(item.route.route, f"partitioned:{answer['id']}", "its work continues in the re-partition")
                self.assertFalse([o for o in item.route.decisions if o.target.get("condition") == "item-level-no-part"])
                self.assertTrue(any(p.share[0] == again["id"] and p.discharge() == "OPEN" for p in item.parts))


class NoPartTriggers(unittest.TestCase):
    """Re-Review of 9c7d77d: the no-part decision brief shows the adverse review that makes it owed (E-R4), and a
    finding's part selector counts only when it names exactly one judged part, else the principal decides (E-R5)."""

    FINDING = {"id": "JOINT-FAILURE-777", "units": ["records", "notes.a"]}  # a status names an earlier finding (SD-153)

    def brief(self, f, decision) -> str:
        return section(renderer(f.w()).decision(decision), "Decisions owed")

    def test_e_r4_the_brief_shows_the_standing_review(self) -> None:
        from .test_partition import partitioned_and_worked

        f = partitioned_and_worked()
        review = f.item_level("NO_PASS", findings=[self.FINDING])
        (decision,) = f.item().route.decisions
        record = f.w().s.record(review["id"])
        for stage in ("first", "after an answer", "held"):
            with self.subTest(stage=stage):
                if stage != "first":
                    for _ in range(1 if stage == "after an answer" else 2):
                        (decision,) = f.item().route.decisions
                        f.decide(decision, "AMEND")
                (decision,) = f.item().route.decisions
                if stage == "held":
                    self.assertEqual(f.item().route.route, "human-attention:item-level-no-part")
                text = self.brief(f, decision)
                self.assertIn(f"standing review {review['id']}", text)
                self.assertIn("NO_PASS on " + json.dumps(record["target"], sort_keys=True), text)
                self.assertIn(finding_digest("JOINT-FAILURE-777"), text)

    def test_e_r4_no_objection_no_invented_review(self) -> None:
        f, _ = RetainedAcrossRevisions().stranded()
        (decision,) = f.item().route.decisions
        text = self.brief(f, decision)
        self.assertNotIn("standing review", text)
        self.assertIn('failing retained work no part covers: ["records"]', text)

    def test_e_r5_selectors(self) -> None:
        from .test_partition import partitioned_and_worked

        # SD-153: a selector that is no integer (``True``, ``null``) is refused by the schema before any reader
        from ssds.ledger.schema import slot_value_ok

        for bad in (True, None):
            self.assertFalse(slot_value_ok("findings", typed_findings([{"units": ["records"], "part": bad}])))
        for selector, principal in ((99, True), (None, True), (0, False)):
            with self.subTest(part=selector):
                f = partitioned_and_worked()
                finding = {"units": ["records"], "id": "PART-SELECTOR-FINDING"}
                if selector is not None:
                    finding["part"] = selector
                f.item_level("NO_PASS", findings=[finding])
                item = f.item()
                if principal:
                    self.assertEqual(item.route.route, "COORDINATE:item-level-no-part")
                    self.assertTrue(all(p.discharge() != "OPEN" for p in item.parts))
                else:
                    self.assertTrue(item.route.route.startswith("partitioned:"))
                    self.assertEqual([p.share[1] for p in item.parts if p.discharge() == "OPEN"], [0])
                self.assertNotEqual(item.route.route, "item-level-review", "never back to the answered review")

    def test_e_r5_an_index_two_judged_parts_share_is_ambiguous(self) -> None:
        from .test_partition import PartFlow

        f = PartFlow()
        f.spend(f.item().obligation)
        first = f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        f.work_part(f.item().parts[0], {"records.md": "# Records done\n"})
        second = next(p for p in f.item().parts if p.share[0] == first["id"] and p.share[1] == 1)
        f.spend(second.obligation, "notes/a.md")
        second = next(p for p in f.item().parts if p.share[0] == first["id"] and p.share[1] == 1)
        again = f.partition(f.budget_decision(second), [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
        for index, change in ((0, {"notes/a.md": "a done\n"}), (1, {"notes/b.md": "b done\n"})):
            f.work_part(next(p for p in f.item().parts if p.share[0] == again["id"] and p.share[1] == index), change)
        self.assertEqual(f.item().route.route, "item-level-review")
        f.item_level("NO_PASS", findings=[{"part": 0, "units": ["records"]}])  # part 0 of both partitions
        self.assertEqual(f.item().route.route, "COORDINATE:item-level-no-part")


class SelectorNaming(unittest.TestCase):
    """Same-family check of 17b22d71: a review names parts only when every adverse finding carries a selector naming
    exactly one judged part that is still required, itself or through its re-partitions; otherwise the principal
    decides (N-1, N-2). A named part counts as redone only when every required part descending from it has (P2)."""

    @staticmethod
    def review_on(f, target, findings, actor, outcome="NO_PASS"):
        from ._scenario import agent, fresh

        f.counter += 1
        task = f"late-{f.counter}"
        verdict = judgment("REVIEW", target, outcome, actor=agent(actor), actor_class="AGENT",
                           basis=[content("records", f.sc.rev("records"))], binding=fresh(agent(actor), task))
        result = record("TASK_RESULT", target={"task": task}, outcome="COMPLETE", actor=agent(actor), actor_class="AGENT",
                        fields={"slots": {"claims": [], "findings": typed_findings(findings)}})
        result["binding"] = fresh(agent(actor), task)
        f.sc.admit(verdict, with_id(result))
        return verdict

    def test_n1_a_late_selector_naming_a_dropped_part_goes_to_the_principal(self) -> None:
        from ._scenario import agent
        from .test_partition import partitioned_and_worked

        for finding in ({"part": 0, "units": ["records"], "id": "LATE-DROPPED"}, {"units": ["records"], "id": "LATE-NOPART"}):
            with self.subTest(finding=finding):
                f = partitioned_and_worked()
                old = f.item().item_level_target
                f.item_level("NO_PASS", findings=[{"part": 0, "units": ["records"]}])
                self.review_on(f, old, [{"units": ["notes.a"]}], "integrator2")
                (decision,) = [o for o in f.item().route.decisions if o.target.get("condition") == "item-level-no-part"]
                whole = f.partition(decision, [(["o1", "o2", "o3"], ["records", "notes.a", "notes.b"])])
                f.work_part(next(p for p in f.item().parts if p.share[0] == whole["id"]), {"records.md": "# by C\n"})
                f.item_level("PASS", actor=agent("integrator3"))
                self.assertEqual(f.item().discharge(), "DISCHARGED")
                self.review_on(f, old, [finding], "integrator4")
                item = f.item()
                self.assertEqual(item.discharge(), "OPEN", "a standing adverse review never leaves the item discharged")
                self.assertEqual(item.route.route, "COORDINATE:item-level-no-part")

    def test_n2_any_finding_without_a_valid_selector_fails_safe(self) -> None:
        from .test_partition import partitioned_and_worked

        from ssds.ledger.schema import slot_value_ok

        # SD-153: free text and a null selector are refused by the schema before any reader
        for findings in (["free text about the notes", {"part": 0, "units": ["records"]}],
                         [{"part": None, "units": ["notes.a"]}, {"part": 0, "units": ["records"]}]):
            self.assertFalse(slot_value_ok("findings", typed_findings(findings)))
        for findings in ([{"part": 0, "units": ["records"]}, {"units": ["notes.a"], "id": "F-NOPART"}],):
            with self.subTest(findings=findings):
                f = partitioned_and_worked()
                f.item_level("NO_PASS", findings=findings)
                self.assertEqual(f.item().route.route, "COORDINATE:item-level-no-part")

    def test_p2_a_named_replaced_part_stands_until_every_descendant_is_redone(self) -> None:
        from .test_partition import partitioned_and_worked

        f = partitioned_and_worked()
        old = f.item().item_level_target
        f.item_level("NO_PASS", findings=[{"part": 1, "units": ["notes.a"]}])
        first = next(p for p in f.item().parts if p.discharge() == "OPEN")
        f.spend(first.obligation, "notes/a.md")
        first = next(p for p in f.item().parts if p.share[1] == 1 and p.share[0] == first.share[0])
        again = f.partition(f.budget_decision(first), [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
        for index, change in ((0, {"notes/a.md": "a v2\n"}), (1, {"notes/b.md": "b v2\n"})):
            f.work_part(next(p for p in f.item().parts if p.share[0] == again["id"] and p.share[1] == index), change)
        late = self.review_on(f, old, [{"part": 1, "units": ["notes.b"]}], "integrator2")  # names the replaced part
        children = lambda: [p for p in f.item().parts if p.share[0] == again["id"]]  # noqa: E731
        self.assertEqual([p.discharge() for p in children()], ["OPEN", "OPEN"], "it vetoes every descendant")
        f.work_part(children()[0], {"notes/a.md": "a v3\n"})
        self.assertIn(late["id"], f.item()._objections, "one redone descendant does not retire it")
        self.assertEqual(children()[1].discharge(), "OPEN")


class ObjectionRetirement(unittest.TestCase):
    """Same-family check of eccd24bd: an objection naming no part retires only on a later review of a newer result
    (B-S8); a named part counts only while every unreplaced part of its branch is required (N-a); and the selector
    rule's edges (a RESOLVED entry, depth-2 re-partitions)."""

    def test_b_s8_a_late_review_of_an_older_result_never_retires_the_objection(self) -> None:
        from .test_partition import partitioned_and_worked

        for late in ("PASS", "NO_PASS"):
            with self.subTest(late=late):
                f = partitioned_and_worked()
                older = f.item().item_level_target
                f.work_part(f.item().parts[0], {"records.md": "# Records v2\n"})
                objection = f.item_level("NO_PASS", findings=[{"units": ["records"], "id": "R-CURRENT"}])
                (decision,) = f.item().route.decisions
                SelectorNaming.review_on(f, older, [{"units": ["notes.a"]}] if late == "NO_PASS" else [], "integrator2", late)
                item = f.item()
                self.assertIn(objection["id"], item._objections)
                self.assertEqual(item.route.route, "COORDINATE:item-level-no-part")
                self.assertIn(decision.id, {o.id for o in f.w().obligations})

    def test_n_a_a_named_branch_partly_dropped_names_no_part(self) -> None:
        from .test_partition import partitioned_and_worked

        f = partitioned_and_worked()
        older = f.item().item_level_target
        named = f.item_level("NO_PASS", findings=[{"part": 1, "units": ["notes.b"], "id": "R-NOTES-B"}])
        first = next(p for p in f.item().parts if p.discharge() == "OPEN")
        f.spend(first.obligation, "notes/a.md")
        first = next(p for p in f.item().parts if p.share[1] == 1 and p.share[0] == first.share[0])
        again = f.partition(f.budget_decision(first), [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
        f.work_part(next(p for p in f.item().parts if p.share[0] == again["id"] and p.share[1] == 0), {"notes/a.md": "a v2\n"})
        SelectorNaming.review_on(f, older, [{"units": ["records"]}], "integrator2")
        (decision,) = [o for o in f.item().route.decisions if o.target.get("condition") == "item-level-no-part"]
        f.partition(decision, [(["o1", "o2", "o3"], ["records", "notes.a", "notes.b"])])  # drops the unfinished B1
        item = f.item()
        self.assertIn(named["id"], item.no_part_objections, "its subject's part was dropped: the principal decides")

    def test_a_resolved_entry_beside_a_valid_selector_still_names_the_part(self) -> None:
        from .test_partition import partitioned_and_worked

        from ssds.ledger.schema import slot_value_ok

        # SD-153: a status names an earlier finding (``of``); one naming none is refused by the schema
        self.assertFalse(slot_value_ok("findings", typed_findings([{"status": "RESOLVED"}])))
        for entry, named in (({"of": "sha256:" + "a" * 64, "status": "RESOLVED"}, True),):
            with self.subTest(entry=entry):
                f = partitioned_and_worked()
                f.item_level("NO_PASS", findings=[{"part": 0, "units": ["records"]}, entry])
                route = f.item().route.route
                self.assertEqual(route.startswith("partitioned:"), named)
                self.assertEqual(route == "COORDINATE:item-level-no-part", not named)

    def test_a_late_review_naming_a_replaced_part_vetoes_its_depth_two_descendants(self) -> None:
        from .test_partition import partitioned_and_worked

        f = partitioned_and_worked()
        older = f.item().item_level_target
        f.item_level("NO_PASS", findings=[{"part": 1, "units": ["notes.a"]}])
        first = next(p for p in f.item().parts if p.discharge() == "OPEN")
        f.spend(first.obligation, "notes/a.md")
        first = next(p for p in f.item().parts if p.share[1] == 1 and p.share[0] == first.share[0])
        b = f.partition(f.budget_decision(first), [(["o2"], ["notes.a"]), (["o3"], ["notes.b"])])
        b1 = next(p for p in f.item().parts if p.share[0] == b["id"] and p.share[1] == 1)
        f.spend(b1.obligation, "notes/b.md")
        b1 = next(p for p in f.item().parts if p.share[0] == b["id"] and p.share[1] == 1)
        c = f.partition(f.budget_decision(b1), [(["o3"], ["notes.b"])])
        f.work_part(next(p for p in f.item().parts if p.share[0] == b["id"]), {"notes/a.md": "a v2\n"})
        f.work_part(next(p for p in f.item().parts if p.share[0] == c["id"]), {"notes/b.md": "b v2\n"})
        SelectorNaming.review_on(f, older, [{"part": 1, "units": ["notes.b"]}], "integrator2")
        leaves = [p for p in f.item().parts if p.share[0] in (b["id"], c["id"])]
        self.assertEqual([p.discharge() for p in leaves], ["OPEN", "OPEN"])


class HistoricalDerivationCost(unittest.TestCase):
    """PERF-E1 (re-Review of c2b1ec2; Phase F step 1): a whole partition's required parts read their discharge in the
    state the partition was admitted to; each historical position is derived once per history, never once per
    reader, so repeated whole partitions cost no doubling."""

    def test_each_historical_position_is_derived_once(self) -> None:
        from unittest import mock

        from ssds.derivation import workflow as workflow_module

        from .test_routes import PRINCIPAL

        f = NoPartObjection().flow(1)
        for n in range(1, 6):
            (decision,) = [o for o in f.item().route.decisions if o.target.get("condition") == "item-level-no-part"]
            actor = PRINCIPAL if n < 3 else HUMAN
            answer = f.partition(decision, [(["o1", "o2", "o3"], ["records", "notes.a", "notes.b"])], actor=actor)
            part = next(p for p in f.item().parts if p.share[0] == answer["id"])
            f.work_part(part, {"records.md": f"# r{n}\n", "notes/a.md": f"a{n}\n", "notes/b.md": f"b{n}\n"})
            f.item_level("NO_PASS")
        built: list[int] = []
        original = workflow_module.Workflow.__init__

        def counting(self, support, *args, **kwargs):
            built.append(support.s.n)
            original(self, support, *args, **kwargs)

        w = f.w()
        with mock.patch.object(workflow_module.Workflow, "__init__", counting):
            item = w.items.by_id("plan.work", "work")
            routes = (item.route.route, [p.discharge() for p in item.parts])
        self.assertTrue(routes[0])
        self.assertEqual(len(built), len(set(built)), "no historical position is derived twice")
        self.assertLessEqual(len(built), w.s.n)

if __name__ == "__main__":
    unittest.main()
