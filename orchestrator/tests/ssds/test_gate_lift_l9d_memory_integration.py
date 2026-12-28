"""Gate-lift L9d, slice 6: memory at integration (L9d-R11; A9-G7's remainder; build-entry check 5).

Every case runs through a production entrypoint (L9d-R1): the real ``Admission`` (``admit``, ``absorb``) composed with
the ledger repository's commit graph and the product's parent reader, the real ``Publisher`` (``Lifted.composed``), the
Dispatcher's ``brief_for`` and ``issue`` (the recorded brief a HAS's coverage is checked against, A10 §7 #3), and
derivation read from the ledger the run wrote. Two harnesses:
- **L** (``test_gate_lift_l9d_pem_local.LocalMemory``, slice 5's fixture over l8i's ``SignedCarrier`` and l7e's
  ``Lifted``): the memory ledger with the publisher and an item whose contract fires an occasion and owes a HAS (the
  ``brief`` item: ``change_intent = ["rework"]``, ``memory.terms``, ``design`` ``GOVERNING``). It takes the place of
  l9b's ``StaleMemoryAtIntegration``, whose flow is a ``_scenario.Scenario`` chain, which L9d-R1 rules out as carrying
  a case's step;
- **F** (l7e's ``Seventeen`` through l9b's ``UncertaintyDrift``): route 1's uncertainty (the root unpublished, then
  unparseable) for L9b's N3 and the template-4 sibling.

Cases and their owners:
- A10 §7 #5 ("An accepted PEM change to a dispositioned entry ... after the result's admission and before integration,
  makes the rebased candidate ``INCOMPLETE``; the same change after integration reopens nothing; an unrelated PEM change
  makes nothing stale") and #16 (an assessment-only change "the HAS becomes stale at the next evaluation (rebase or
  integration revalidation, including after an absorption), for both a candidate result and a records-only result";
  register A10-R1: "every rebase, integration and absorption check"); Manual §16.11 (f); the integration design I1 and
  I3 (a stale HAS "leaves ``X`` pending ... takes ``REVALIDATE``"); L9b's ``CONFORMANCE_INCOMPLETE`` (F35);
- L9b's recheck N3 (L9d-R11): Manual §10.3's "no stranded obligation", with I4;
- L9b's N2 and its sibling (L9d-R11, revision 2's NB2): **diagnostics only**. Their exact codes wait on Stage S's
  choice between (i) and (ii); the tests record what both owners return and assert nothing about which is right.

Builders (L9d-R15, N8): each scenario is a ``build_*`` method (``IntegrationScenarios`` on harness L,
``DriftBuilders`` on harness F; neither has a ``test_`` method) that writes the whole ledger its test checks and returns
the fixture with it written, calling the test's checkpoint callback ``at(point, **values)`` at each named point, so the
expected values stay in the tests. ``BUILDERS`` lists them for slice 7's replay. The diagnostics persist their observed
codes (note 6). No real ledger is touched (F1).
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from ssds.admission.checks import on_merits
from ssds.admission.engine import conformance_codes
from ssds.content.git import commit_parents
from ssds.derivation.workflow import Workflow
from ssds.dispatcher import Task, brief_for, issue, task_id
from ssds.dispatcher.journal import Journal
from ssds.ledger.read import read_chain, with_id

from . import test_gate_lift_l3d as l3d
from . import test_gate_lift_l7f_contract as l7f_contract
from . import test_gate_lift_l8i_integration as l8i
from . import test_gate_lift_l9b as l9b
from . import test_gate_lift_l9d_pem_local as local
from ._fixtures import record
from ._scenario import content
from .test_gate_lift_l2a import ROOT_PATH
from .test_gate_lift_l2c import tagged
from .test_gate_lift_l2d import bound
from .test_gate_lift_l2e import CLOSEOUT, activation
from .test_gate_lift_l3c import REF

NONE = {"none": "PEM_UNAVAILABLE"}
WORK = {"design.md": "# Design\n\nReworked.\n"}


class IntegrationScenarios(local.LocalMemoryScenarios):
    """Harness L's memory-bearing result and its integration (no ``test_`` methods; slice 7 imports this)."""

    def issue_with_brief(self, o):
        """The Dispatcher issues ``o`` with its rendered brief (``brief_for`` then ``issue``, R99's graph): the
        recorded brief whose candidates a HAS's coverage is checked against (A10 §7 #3)."""

        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        held = self.admission.qualification(chain)
        task = Task(task_id(o.id, held.head), o.id, o.kind, o.holder, self.workflow().contract_revision(o))
        text = brief_for(chain, self.trees, held, task, "HARNESS", local.DOCTRINE, ancestry=self.graph,
                         parents=commit_parents(self.product))
        return issue(Journal(self.home, "demo"), self.issuer, task, held,
                     governs={"mode": "NATIVE", "ruleset": self.SYSTEM}, route="HARNESS", brief=text,
                     workflow=self.workflow())

    def has(self, *entries: str) -> dict:
        """A HAS made in the presented state: its basis the reader's publication and overlay, one row per entry."""

        reader = self.asked()["reader"]
        return {"has": REF, "pem_basis": {"accepted_project_state": "c9", "accepted_pem": reader["publication"],
                                          "candidate_overlay_semantic_candidate": reader["overlay"] or "NONE"},
                "dispositions": [{"id": e, "disposition": "APPLICABLE"} for e in entries]}

    def blocks(self, sp001: str = "", sp002: str = "") -> tuple[str, ...]:
        """PC-001 owner-bound through ``design`` (GOVERNING), SP-001 a tag candidate (``solver``), SP-002 matching
        nothing: the brief's candidates are PC-001 and SP-001. ``sp001``/``sp002`` add an assessment-only field."""

        return (bound("PC-001", self.owner_route(revision=self.genesis_head)), tagged("SP-001", "solver", extra=sp001),
                tagged("SP-002", "other", extra=sp002))

    def slots(self, closeout=CLOSEOUT, **has) -> dict:
        return {**l8i.AUTHOR_SLOTS, "pem_activation": activation(("mature_change", True)),
                "closeout_learning": closeout,
                "historical_applicability": has.get("has") or self.has("PC-001", "SP-001")}

    def memory_result(self, files=None, slots=None, candidate: bool = True, between=None) -> dict:
        """The ``brief`` item's task issued with its brief, its result (a candidate, or records-only) admitted;
        ``between`` runs after the issue and before the submission. The HAS is made at issue."""

        self.item = "plan.work.brief"
        self.o = self.item_of("brief")
        self.task = self.issue_with_brief(self.o)
        slots = slots or self.slots()
        if between is not None:
            between()
        if candidate:
            self.result, self.x = self.submission(self.task, files or WORK, slots=slots or self.slots())
            self.cand = self.result["target"]["candidate"]
        else:
            rec = record("TASK_RESULT", target={"task": self.task.envelope["task_id"]}, outcome="COMPLETE",
                         fields={"slots": dict(slots or self.slots())})
            self.result = self.bind(with_id({**rec, "governs": {"mode": "NATIVE", "ruleset": self.SYSTEM}}), self.task)
        got = self.admit(self.signed(self.task, [self.result]))
        self.assertIn(self.result["id"], got.admitted, got)
        return self.result

    def memory_ledger(self) -> None:
        self.genesis_head = self.head()
        self.write_root(*self.blocks())

    def stale_candidate_ledger(self) -> None:
        """The builder of T20's candidate row: the result admitted clean, then an accepted publication changing only
        SP-001's guidance (a dispositioned entry), then the review."""

        self.memory_ledger()
        self.memory_result()
        self.assertTrue(self.workflow().conformance(self.result["id"]).clean)
        self.write_root(*self.blocks(sp001="guidance: tighter\n"))
        self.review()

    def revalidations(self) -> list[dict]:
        return [o.target for o in self.workflow().obligations if o.kind == "REVALIDATE"]

    def integrating(self):
        return self.composed().admit(self.integrating_request())

    def build_integration_then_change(self, at=None):
        """#5, #16: the result admitted; an unrelated entry changed; reviewed and integrated; then a dispositioned
        entry changed after the integration."""

        self.memory_ledger()
        self.memory_result()
        self.write_root(*self.blocks(sp002="guidance: tighter\n"))
        self._check(at, "unrelated change")
        self.review()
        self.integrate_x()
        integrated = self.state().integrated
        self._check(at, "integrated", integrated=integrated)
        self.write_root(*self.blocks(sp001="guidance: tighter\n", sp002="guidance: tighter\n"))
        self._check(at, "changed after integration", integrated=integrated)
        return self

    def build_stale_candidate(self, at=None):
        """#16 (candidate) and A10-R1: the stale candidate's integrating request at the unmoved head, then again after
        an absorption (``move_head``)."""

        self.stale_candidate_ledger()
        self._check(at, "stale")
        for moved in (False, True):
            if moved:
                self.move_head()
            self._check(at, "before integrating", moved=moved)
            head = self.head()
            refused = self.integrating()
            self._check(at, "refused", moved=moved, refused=refused, head=head)
        return self

    def build_records_only(self, at=None, before_admission: bool = True):
        """#16 (records-only): the dispositioned entry changed between issue and admission, or (the control) after."""

        self.memory_ledger()
        change = lambda: self.write_root(*self.blocks(sp001="guidance: tighter\n"))  # noqa: E731
        self.memory_result(candidate=False, between=change if before_admission else None)
        if not before_admission:
            change()
        self._check(at, "evaluated")
        return self

    def has_at_publication(self) -> dict:
        """The HAS over the issued brief's candidates, its basis the publication (the reader read it at issue)."""

        publication = self.asked()["reader"]["publication"]
        return {"has": REF, "pem_basis": {"accepted_project_state": "c9", "accepted_pem": publication,
                                          "candidate_overlay_semantic_candidate": "NONE"},
                "dispositions": [{"id": e, "disposition": "APPLICABLE"} for e in ("PC-001", "SP-001")]}

    def build_mixed(self, at=None):
        """Build-entry check 5's form: the result admitted while the root is unparseable, with a HAS and
        ``closeout_learning`` ``NONE``/``PEM_UNAVAILABLE``; a publication restoring the reader and changing SP-001; the
        review; the integrating request. Sets ``self.observed``."""

        self.memory_ledger()
        self.push({ROOT_PATH: "not a memory\n"})
        self._check(at, "unreadable")
        self.memory_result(slots=self.slots(closeout=NONE, has=self.has_at_publication()))
        at_admission = self.workflow().conformance(self.result["id"])
        self.write_root(*self.blocks(sp001="guidance: tighter\n"))
        self._check(at, "readable")
        w = self.workflow()
        c = w.conformance(self.result["id"])
        self.review()
        refused = self.integrating()
        self.observed = {
            "derivation_at_admission": sorted((h.template, h.cls) for h in at_admission.hits if h.cls != "CLEAN"),
            "derivation_after": sorted((h.template, h.cls) for h in c.hits if h.cls != "CLEAN"),
            "route": c.route, "uncertainty": c.uncertainty, "has_restorable": c.has_restorable,
            "conformance_codes": sorted(conformance_codes(c)), "revalidate_x": {"record": self.result["id"]} in [
                o.target for o in w.obligations if o.kind == "REVALIDATE"],
            "integration": (refused.decision, sorted(refused.reasons)),
        }
        return self


class DriftBuilders:
    """Harness F's scenarios over l9b's ``UncertaintyDrift``: N3's two ledgers and the template-4 sibling. No
    ``test_`` methods; each ``build_*`` writes its whole ledger, calls ``at(point, **values)`` at its checkpoints and
    returns the fixture."""

    _check = staticmethod(local.LocalMemoryScenarios._check)

    def drifted(self):
        self.corrupt()
        result, x = self.submitted()
        before = {"obligation": self.item.id, "cause": "NO_ACCEPTED_PUBLICATION"}
        req, r1, _ = self.reviewer_request(x, self.verdict(x, uncertainty=before, basis=self.judged(x)))
        self.assertIn(r1["id"], self.admission.admit(req, self.head()).admitted)
        self.publish()
        self.drifted_result = result
        return x, r1

    def review_request(self, o, x, route="HARNESS"):
        now = {"obligation": self.item.id, "cause": "UNPARSEABLE"}
        issued = self.issue_for(o, route=route)
        verdict = self.bind(self.verdict(x, uncertainty=now, basis=self.judged(x)), issued)
        own = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(l3d.REVIEWER_SLOTS)}), issued)
        return verdict, self.admission.admit(self.signed(issued, [verdict, own]), self.head())

    def revalidations(self, w, r1):
        return [o for o in w.obligations if o.kind == "REVALIDATE" and o.target == {"record": r1["id"]}]

    def beside_a_non_qualifying_review(self):
        """The premise: ``R1`` drifted, ``REVALIDATE(R1)`` derived, and ``R2`` bound to it under a non-``HARNESS``
        route admitted, current (it records the current cause) and not qualifying (``lineage_class`` ``UNKNOWN``)."""

        x, r1 = self.drifted()
        review_o = self.review_obligation(x)
        (revalidate,) = self.revalidations(self.w(), r1)
        r2, got = self.review_request(revalidate, x, route="MANUAL")
        self.assertIn(r2["id"], got.admitted, "the premise: R2 is admitted")
        w = self.w()
        self.assertTrue(w.review_records_uncertainty(r2["id"], x), "the premise: R2 records the current cause")
        self.assertTrue(w.d.j.nonind(r2["id"]), "the premise: R2 is not independent")
        self.assertFalse(w._qualifies(review_o, r2["id"]), "the premise: R2 does not qualify for REVIEW(X)")
        issued = next(i for i in self.issued if i.envelope["task_id"] == self.drifted_result["binding"]["task"])
        return x, r1, review_o, revalidate, issued

    def build_non_qualifying_alone(self, at=None):
        """N3's control: beside ``R2``, the integrating request, then a fresh ``REVIEW(X)``."""

        x, r1, review_o, revalidate, issued = self.beside_a_non_qualifying_review()
        self._check(at, "beside R2", review_o=review_o)
        refused = self.integrate(self.admission_with_publisher(), issued, self.drifted_result)
        self._check(at, "integration refused", refused=refused)
        fresh, got = self.review_request(review_o, x)
        self._check(at, "fresh review", fresh=fresh, got=got)
        return self

    def build_repaired_route(self, at=None):
        """N3: beside ``R2``, a qualifying re-review bound to ``REVALIDATE(R1)``, then the integrating request."""

        x, r1, review_o, revalidate, issued = self.beside_a_non_qualifying_review()
        self._check(at, "beside R2", r1=r1, revalidate=revalidate)
        r3, got = self.review_request(revalidate, x)
        self._check(at, "re-review", r1=r1, r3=r3, got=got, review_o=review_o)
        accepted = self.integrate(self.admission_with_publisher(), issued, self.drifted_result)
        self._check(at, "integrated", accepted=accepted)
        return self

    def build_template_four(self, at=None):
        """N2's sibling: the result states ``PEM_UNAVAILABLE`` while unpublished; a passing review records it; the
        human publishes the parseable root; the integrating request. Sets ``self.observed``."""

        result, x = self.submitted()
        issued = next(i for i in self.issued if i.envelope["task_id"] == result["binding"]["task"])
        u = {"obligation": self.item.id, "cause": l3d.CAUSE}
        req, bound_, _ = self.reviewer_request(x, self.verdict(x, uncertainty=u, basis=self.judged(x)))
        self.assertIn(bound_["id"], self.admission.admit(req, self.head()).admitted)
        self.publish()
        w = Workflow(self.derive())
        self._check(at, "published", w=w)
        c = w.conformance(result["id"])
        refused = self.integrate(self.admission_with_publisher(), issued, result)
        self.observed = {
            "derivation": sorted((h.template, h.cls) for h in c.hits if h.cls != "CLEAN"), "route": c.route,
            "has_restorable": c.has_restorable, "conformance_codes": sorted(conformance_codes(c)),
            "review_records_uncertainty": w.review_records_uncertainty(bound_["id"], x),
            "revalidations": sorted(str(o.target) for o in w.obligations if o.kind == "REVALIDATE"),
            "integration": (refused.decision, sorted(refused.reasons)),
        }
        return self


class IntegrationBuild(IntegrationScenarios, local.LocalMemory):
    """Harness L with slice 6's builders."""


class DriftBuild(DriftBuilders, l9b.UncertaintyDrift):
    """Harness F with slice 6's builders."""


for _name in [n for n in dir(l9b.UncertaintyDrift) if n.startswith("test_")]:
    setattr(DriftBuild, _name, None)  # l9b's and l7e's own tests run in their modules


class PrincipalBuilders:
    """The N3 repair's principal sibling (its same-family check's O1), on l7f's ``Ends`` flow: a principal's
    ``CONTRACT`` candidate has no ``REVALIDATE(review)`` (§10.3), so a lost passing review ends ``X`` ("4 review lost")
    unless "another passing review still current" remains (``ContractCandidate._extra_end``). The order: a
    non-independent passing ``R2`` bound to ``REVIEW(X)`` under a non-``HARNESS`` route is admitted first (``answer``
    skips it, ``REVIEW`` requiring independence); a qualifying ``R1`` then answers ``REVIEW(X)``; a context move stales
    only ``R1`` (its extra basis entry on ``numerics``, as ``test_staleness_of_the_review``). No ``test_`` methods; each
    ``build_*`` writes its whole ledger, calls ``at(point, **values)`` at its checkpoints and returns the fixture."""

    _check = staticmethod(local.LocalMemoryScenarios._check)

    def bound_review(self, x, route="HARNESS", extra_basis=()):
        s = self.state()
        from ssds.derivation import transformation_of
        from ssds.derivation.frames import frame_of

        frame = frame_of(s, transformation_of(s, x))
        basis = [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)] + list(extra_basis)
        verdict = self.verdict(x, uncertainty={"obligation": self.o.id, "cause": l3d.CAUSE}, basis=basis)
        issued = self.issue_for(self.review_obligation(x), route=route)
        bound_ = self.bind(verdict, issued)
        own = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(l3d.REVIEWER_SLOTS)}), issued)
        return bound_, self.put(self.signed(issued, [bound_, own]))

    def two_reviews(self):
        """``R2`` under a ``MANUAL`` route, then a qualifying ``R1`` with an entry on ``numerics``; both admitted."""

        result, x, cand, issued = self.pending_x()
        review_o = self.review_obligation(x)
        r2, got = self.bound_review(x, route="MANUAL")
        self.assertIn(r2["id"], got.admitted, got)
        r1, got = self.bound_review(x, extra_basis=[content("numerics", self.state().view.rev("numerics"))])
        self.assertIn(r1["id"], got.admitted, got)
        w = self.wf()
        self.assertEqual(w.answer(review_o), r1["id"], "the premise: R1 answers REVIEW(X)")
        return x, cand, issued, review_o, r1, r2

    def move(self):
        self.foreign({"numerics.md": "# Numerics\nmoved\n"})
        self.put(self.human_note(), set_ref=False)

    def build_principal_lost(self, at=None):
        """The discriminator's ledger: ``R2``, then ``R1``; the move losing ``R1``; a racing integrating request; the
        next ``CONTRACT`` task's one-request integration (``assert_ready_again``'s, R124, SD-179)."""

        x, cand, issued, review_o, r1, r2 = self.two_reviews()
        self._check(at, "two reviews", review_o=review_o, r2=r2)
        self.move()
        self._check(at, "moved", x=x, r1=r1, r2=r2)
        raced = self.put(self.integrating(issued, cand), set_ref=False)
        self._check(at, "raced", got=raced, cand=cand)
        self._check(at, "ended")
        req, result, _, x2, cand2, _ = self.principal(self.o, files=self.contracted(title="# Work (next)"),
                                                     slots=l7f_contract.CLAIMS, decision=None)
        got = self.put(req)
        self._check(at, "next task", got=got, x=x2)
        return self

    def build_principal_qualifying(self, at=None):
        """The first control's ledger: ``R1``, then an authenticated human's unbound review attesting non-authorship
        (§5.10 (f)); the move losing ``R1``."""

        result, x, cand, issued = self.pending_x()
        review_o = self.review_obligation(x)
        r1, got = self.bound_review(x, extra_basis=[content("numerics", self.state().view.rev("numerics"))])
        self._check(at, "R1", r1=r1, got=got)
        s = self.state()
        from ssds.derivation import transformation_of
        from ssds.derivation.frames import frame_of

        frame = frame_of(s, transformation_of(s, x))
        basis = [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]
        human = self.verdict(x, uncertainty={"obligation": self.o.id, "cause": l3d.CAUSE}, basis=basis,
                             actor=self.human())
        attest = record("NON_AUTHORSHIP_ATTESTATION", target={"record": human["id"]}, outcome="NOT_AUTHOR",
                        actor=self.human())
        got = self.by_human(human, attest)
        self._check(at, "human review", human=human, got=got)
        self.move()
        self._check(at, "moved", review_o=review_o, human=human)
        return self

    def build_principal_alone(self, at=None):
        """The second control's ledger: ``R2`` alone, then a qualifying review."""

        result, x, cand, issued = self.pending_x()
        review_o = self.review_obligation(x)
        r2, got = self.bound_review(x, route="MANUAL")
        self._check(at, "R2 alone", r2=r2, got=got, review_o=review_o)
        r1, got = self.bound_review(x)
        self._check(at, "R1", r1=r1, got=got, review_o=review_o)
        return self


class PrincipalBuild(PrincipalBuilders, l7f_contract.Ends):
    """l7f's ``Ends`` with the principal path's builders."""


for _name in [n for n in dir(l7f_contract.Ends) if n.startswith("test_")]:
    setattr(PrincipalBuild, _name, None)  # l7f's own tests run in their module

#: Every ledger slice 6's tests check, for slice 7's replay (L9d-R17): (name, builder class, build method, keyword
#: arguments), as slice 4's module lists its own. No builder class carries a (callable) ``test_`` method.
BUILDERS = (
    ("#5/#16 integration then change", IntegrationBuild, "build_integration_then_change", {}),
    ("#16 stale candidate, A10-R1", IntegrationBuild, "build_stale_candidate", {}),
    ("#16 records-only", IntegrationBuild, "build_records_only", {}),
    ("#16 records-only control", IntegrationBuild, "build_records_only", {"before_admission": False}),
    ("N3 non-qualifying alone", DriftBuild, "build_non_qualifying_alone", {}),
    ("N3 repaired route", DriftBuild, "build_repaired_route", {}),
    ("N3 principal: a lost review beside a non-qualifying one", PrincipalBuild, "build_principal_lost", {}),
    ("N3 principal: a qualifying current review", PrincipalBuild, "build_principal_qualifying", {}),
    ("N3 principal: a non-qualifying review alone", PrincipalBuild, "build_principal_alone", {}),
    ("check 5 mixed (diagnostic)", IntegrationBuild, "build_mixed", {}),
    ("N2 sibling (diagnostic)", DriftBuild, "build_template_four", {}),
)


def persist(name: str, observed: dict) -> Path:
    """Note 6: a diagnostic's observed codes, written as JSON under the temporary directory (``SSDS_L9D_DIAGNOSTICS``
    overrides it) and named on the test run's output, so a run leaves evidence for Stage S. The file is shared and
    overwritten on every run; evidence should cite the run's stderr ``[L9d diagnostic]`` line."""

    folder = Path(os.environ.get("SSDS_L9D_DIAGNOSTICS") or tempfile.gettempdir()) / "ssds-l9d-diagnostics"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.json"
    path.write_text(json.dumps(observed, indent=2, sort_keys=True, default=list) + "\n")
    print(f"\n[L9d diagnostic] {name}: {json.dumps(observed, sort_keys=True, default=list)}\n  -> {path}",
          file=sys.stderr)
    return path


class TheBuildersCarryNoTest(unittest.TestCase):
    """N8: slice 7 imports builders, never test classes, so no inherited ``test_*`` method reruns."""

    def test_every_tested_ledger_has_its_builder(self) -> None:
        """Each test class of this module (other than this one) is a builder of ``BUILDERS`` or a subclass of one, so
        slice 7 replays exactly the tested ledgers (slice 4's check, ``test_gate_lift_l9d_pem_foreign``)."""

        import inspect

        builders = {cls for _, cls, _, _ in BUILDERS}
        module = sys.modules[__name__]
        for name, cls in inspect.getmembers(module, inspect.isclass):
            if not issubclass(cls, unittest.TestCase) or cls.__module__ != __name__ or cls is TheBuildersCarryNoTest \
                    or not any(m.startswith("test") and callable(getattr(cls, m)) for m in dir(cls)):
                continue
            with self.subTest(name):
                self.assertTrue(any(issubclass(cls, b) for b in builders), name)

    def test_no_builder_has_a_test_method(self) -> None:
        for name, cls, method, _ in BUILDERS:
            with self.subTest(name):
                self.assertTrue(callable(getattr(cls, method)))
                self.assertEqual([m for m in dir(cls) if m.startswith("test") and callable(getattr(cls, m))], [])


class MemoryAtIntegration(IntegrationBuild):
    def test_5_16_unrelated_change_then_integration_then_a_dispositioned_change(self) -> None:
        """A10 §7 #5 and #16: an unrelated entry's change before integration makes nothing stale, and the integration
        is ``ACCEPT`` (``unrelated_entry_change_stales_none``, refuting ``whole_file``); the same kind of change to a
        dispositioned entry after integration reopens nothing (A10-R1 (f): "the integrated enactment's verdict
        stands")."""

        def at(point, **v):
            if point == "unrelated change":
                self.assertTrue(self.workflow().conformance(self.result["id"]).clean,
                                "an unrelated entry stales nothing")
            elif point == "integrated":
                self.assertIn(self.task.envelope["task_id"], v["integrated"])
            elif point == "changed after integration":
                self.assertEqual(self.state().integrated, v["integrated"], "the integration stands")
                self.assertTrue(self.workflow().conformance(self.result["id"]).clean, "fixed as decided at integration")
                self.assertEqual(self.revalidations(), [], "nothing reopens")
            seen.append(point)

        seen: list[str] = []
        self.build_integration_then_change(at)
        self.assertEqual(len(seen), 3)

    def test_16_candidate_result_at_integration_and_after_an_absorption(self) -> None:
        """A10 §7 #16 (candidate result) and register A10-R1 ("every rebase, integration and absorption check"): an
        assessment-only change to a dispositioned entry after admission stales the HAS at the next evaluation;
        derivation routes it to ``REVALIDATE(x)`` (I3) and the integrating admission refuses it non-merit, ``X``
        pending (L9b's built route), at the unmoved head and again rebased after an absorption (``move_head``, then
        the Dispatcher's request). The exact set at the real Admission is ``{CONFORMANCE_INCOMPLETE,
        OBLIGATION_PREDICATE_UNMET}``: the first is the stale HAS (``conformance_codes``' ``_stale_memory``; F35); the
        second is the claimed obligation's discharge predicate, which I6 reads with "clean conformance in D_n[Y]"
        (R98; ``integration_due`` reports ``conformance`` unmet, so the Dispatcher itself would not submit)."""

        def at(point, **v):
            if point == "stale":
                w = self.workflow()
                c = w.conformance(self.result["id"])
                self.assertEqual({(h.template, h.cls) for h in c.hits if h.cls != "CLEAN"},
                                 {("OBLIGATION.has_fresh", "INCOMPLETE")})
                self.assertTrue(c.has_restorable)
                self.assertIn({"record": self.result["id"]}, self.revalidations(), "REVALIDATE(x)")
                self.assertEqual(self.due().unmet, ("conformance",))
            elif point == "before integrating" and v["moved"]:
                self.assertNotEqual(self.due().integrates, self.x, "a rebase: the Dispatcher names Y")
            elif point == "refused":
                with self.subTest(after_an_absorption=v["moved"]):
                    refused = v["refused"]
                    self.assertEqual((refused.decision, set(refused.reasons)),
                                     ("REJECT", {"CONFORMANCE_INCOMPLETE", "OBLIGATION_PREDICATE_UNMET"}), refused)
                    self.assertFalse(on_merits(refused.reasons), "X stays pending (F35)")
                    self.assertEqual(self.head(), v["head"])
                    self.assertEqual(self.state().integrated, {})
                    self.assertIn({"record": self.result["id"]}, self.revalidations(), "the restoring route stays")
            seen.append(point)

        seen: list[str] = []
        self.build_stale_candidate(at)
        self.assertEqual(seen.count("refused"), 2)

    def test_16_records_only_result(self) -> None:
        """A10 §7 #16 (records-only result): the same assessment-only change stales a records-only result's HAS at its
        next evaluation, which for a result without a candidate is "the admitted head at admission" (S-10 item 5;
        Manual §14.1 as A10's edit 6a states it; l2e's ``test_records_only_result_at_its_admission``): a change between
        issue and admission stales it, derivation shows it, with no integration; the same change after admission
        changes nothing (the control). Since the stale HAS holds in the admission state itself, the ``COMPLETE``
        outcome also reads a ``DISCREPANCY`` (SD-152: a memory ``INCOMPLETE`` counts in ``outcome_consistent`` when it
        holds in the result's admission state; l3b's ``test_a_has_stale_at_admission_is_both``)."""

        self.build_records_only()
        c = self.workflow().conformance(self.result["id"])
        self.assertEqual({(h.template, h.cls) for h in c.hits if h.cls != "CLEAN"},
                         {("OBLIGATION.has_fresh", "INCOMPLETE"), ("FAITHFULNESS.outcome_consistent", "DISCREPANCY")})
        self.assertEqual(self.state().integrated, {})

    def test_16_records_only_result_control(self) -> None:
        self.build_records_only(before_admission=False)
        self.assertTrue(self.workflow().conformance(self.result["id"]).clean, "never re-evaluated after admission")


# ---------------------------------------------------------------------------------------------------------------
# L9b's recheck N3: a non-qualifying current review beside a drifted one (harness F)


class NonQualifyingCurrentReview(DriftBuild):
    """l9b's drift flow: the result states ``(o, NO_ACCEPTED_PUBLICATION)``; ``R1``'s passing ``REVIEW(X)`` records it;
    the human publishes, so the cause drifts to ``UNPARSEABLE`` and ``REVALIDATE(R1)`` is derived (SD-225)."""

    def test_a_non_qualifying_review_alone_does_not_discharge(self) -> None:
        """The control: ``R2`` alone discharges nothing, and ``X`` does not integrate through the real Admission and
        publisher (``OBLIGATION_PREDICATE_UNMET``, not on its merits); ``REVIEW(X)`` stays answered once (I4), so a
        fresh ``REVIEW(X)`` is refused ``OBLIGATION_ANSWERED`` and the revalidation is the route."""

        def at(point, **v):
            if point == "beside R2":
                self.assertNotIn(self.w().discharge(v["review_o"]), ("DISCHARGED", "DISCHARGED_PROVISIONAL"),
                                 "R2 does not discharge it")
            elif point == "integration refused":
                refused = v["refused"]
                self.assertEqual(refused.decision, "REJECT", refused)
                self.assertIn("OBLIGATION_PREDICATE_UNMET", refused.reasons)
                self.assertFalse(on_merits(refused.reasons), "X stays pending")
                self.assertEqual(Workflow(self.derive()).s.integrated, {}, "X does not integrate")
            elif point == "fresh review":
                self.assertNotIn(v["fresh"]["id"], v["got"].admitted)
                self.assertIn("OBLIGATION_ANSWERED", dict(v["got"].refused).get(v["fresh"]["id"], ()), v["got"])
            seen.append(point)

        seen: list[str] = []
        self.build_non_qualifying_alone(at)
        self.assertEqual(len(seen), 3)

    def test_no_stranded_review_obligation(self) -> None:
        """L9d-R11, L9b's recheck N3; expected value Manual §10.3's "no stranded obligation", with I4 (``REVIEW(X)`` is
        answered once; the revalidated review is the route, its answer the reviewer's re-review). After a current but
        non-qualifying re-review ``R2`` (bound under a non-``HARNESS`` route: ``lineage_class`` ``UNKNOWN``, so it never
        counts as independent; S1 ``cases.py:136-140``), ``REVALIDATE(R1)`` stays derived and ready, a qualifying
        (``HARNESS``) reviewer's re-review bound to it is admitted, discharges ``REVIEW(X)``, and ``X`` integrates
        through the real Admission and publisher.

        The defect this discriminates (build of L9d slice 6, report-s56 finding 1): ``_review_revalidations``'s
        short-circuit counted ``R2`` as "another passing review of X ... current there", so nothing was derived, a
        re-review bound to ``REVALIDATE(R1)`` was refused ``AUTH_ENVELOPE`` and a fresh ``REVIEW(X)``
        ``OBLIGATION_ANSWERED``: a strand. Repaired by counting only a current review that ``_qualifies`` (L9d-R15)."""

        def at(point, **v):
            if point == "beside R2":
                w = self.w()
                self.assertEqual([o.id for o in self.revalidations(w, v["r1"])], [v["revalidate"].id],
                                 "REVALIDATE(R1) stays derived")
                self.assertEqual(w.readiness(v["revalidate"]).state, "READY", w.readiness(v["revalidate"]).waiting_on)
            elif point == "re-review":
                got = v["got"]
                self.assertIn(v["r3"]["id"], got.admitted,
                              f"a qualifying re-review is admitted: {got.decision} {got.reasons}")
                w = self.w()
                self.assertTrue(w._qualifies(v["review_o"], v["r3"]["id"]))
                self.assertIn(w.discharge(v["review_o"]), ("DISCHARGED", "DISCHARGED_PROVISIONAL"),
                              "it discharges REVIEW(X)")
                self.assertEqual(self.revalidations(w, v["r1"]), [], "a qualifying current review: none is needed")
            elif point == "integrated":
                self.assertEqual(v["accepted"].decision, "ACCEPT", v["accepted"])
            seen.append(point)

        seen: list[str] = []
        self.build_repaired_route(at)
        self.assertEqual(len(seen), 3)


class PrincipalNonQualifyingCurrentReview(PrincipalBuild):
    """The N3 repair's principal sibling (O1); the builders' docstring states the flow."""

    def test_a_lost_review_ends_x_beside_a_non_qualifying_current_one(self) -> None:
        """Manual §10.3's "no stranded obligation": with ``R1`` lost and only the non-qualifying ``R2`` current, ``X``
        ends "4 review lost" (on ``R1``), ``REVIEW(X)`` is no longer derived, a racing integration is refused, and
        ``CONTRACT`` is ready again with its next task admissible (R124). Before the repair ``X`` stayed pending,
        ``REVIEW(X)`` answered and open, a fresh review refused ``OBLIGATION_ANSWERED`` and ``CONTRACT`` waiting."""

        def at(point, **v):
            if point == "two reviews":
                w = self.wf()
                self.assertTrue(w.d.j.nonind(v["r2"]["id"]), "the premise: R2 is not independent")
                self.assertFalse(w._qualifies(v["review_o"], v["r2"]["id"]),
                                 "the premise: R2 does not qualify for REVIEW(X)")
                self.assertEqual(w.discharge(v["review_o"]), "DISCHARGED", "the premise: R1 discharges REVIEW(X)")
            elif point == "moved":
                x, r1, r2 = v["x"], v["r1"], v["r2"]
                w = self.wf()
                self.assertTrue(w.review_records_uncertainty(r2["id"], x), "R2 is still current")
                self.assertFalse(w._frame_support(x).judgment_lost(w.s.record(r2["id"]), w._frame_support(x).frame_of(
                    r2["id"])), "R2 is still current")
                end = self.candidate_reading().candidate_end
                self.assertIsNotNone(end, "X ends")
                self.assertTrue(end[0].startswith("4 review lost"), end)
                self.assertEqual(end[2], r1["id"], "on the lost review")
                self.assertFalse([o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": x}],
                                 "the ended candidate's review is suppressed")
                self.assertFalse([o for o in w.obligations if o.kind == "REVALIDATE"], "no principal REVALIDATE")
            elif point == "raced":  # l7f's ``race``, its assertions on the refused request
                got = v["got"]
                self.assertEqual(got.decision, "REJECT", got)
                self.assertNotIn(v["cand"], [self.state().h.integrations[n].transformation
                                             for n in self.state().h.integrations])
                self.assertEqual(self.state().integrated, {})
            elif point == "ended":  # l7f's ``assert_ready_again``, before its next task
                o = self.o
                w = self.wf()
                self.assertIn(o.id, {c.id for c in w.obligations}, "the obligation is still derived")
                self.assertIsNone(w.contract_candidates[o.id].pending, "X has ended")
                self.assertEqual(w.readiness(o).state, "READY", w.readiness(o))
                self.assertIn(o.id, self.ready(), "dispatchable again")
            elif point == "next task":  # ``assert_ready_again``'s admissible next task
                got = v["got"]
                self.assertEqual((got.decision, got.reasons, got.refused), ("ACCEPT", (), ()), got)
                self.assertEqual(self.section()["integrates"], v["x"])
            seen.append(point)

        seen: list[str] = []
        self.build_principal_lost(at)
        self.assertEqual(seen, ["two reviews", "moved", "raced", "ended", "next task"])

    def test_a_qualifying_current_review_keeps_x_pending(self) -> None:
        """The control: a qualifying review still current beside the lost ``R1`` keeps ``X`` pending. A second bound
        ``HARNESS`` review is refused ``OBLIGATION_ANSWERED`` once ``R1`` answers ``REVIEW(X)``, so the current one is
        an authenticated human's unbound, independent review (attesting non-authorship, §5.10 (f))."""

        def at(point, **v):
            if point == "R1":
                self.assertIn(v["r1"]["id"], v["got"].admitted, v["got"])
            elif point == "human review":
                self.assertIn(v["human"]["id"], v["got"].admitted, v["got"])
            elif point == "moved":
                w = self.wf()
                self.assertTrue(w._qualifies(v["review_o"], v["human"]["id"]),
                                "the premise: the human's review qualifies")
                reading = self.candidate_reading()
                self.assertIsNone(reading.candidate_end, reading.candidate_end)
                self.assertIsNotNone(reading.pending)
                self.assertEqual(w.discharge(v["review_o"]), "DISCHARGED")
            seen.append(point)

        seen: list[str] = []
        self.build_principal_qualifying(at)
        self.assertEqual(seen, ["R1", "human review", "moved"])

    def test_a_non_qualifying_review_alone_leaves_review_x_open(self) -> None:
        """The control with no review lost: ``R2`` alone ends nothing, and ``REVIEW(X)`` stays unanswered (``answer``
        skips a non-independent passing review), so a qualifying review is admitted and discharges it."""

        def at(point, **v):
            if point == "R2 alone":
                self.assertIn(v["r2"]["id"], v["got"].admitted, v["got"])
                w = self.wf()
                self.assertIsNone(self.candidate_reading().candidate_end)
                self.assertIsNone(w.answer(v["review_o"]))
                self.assertEqual(w.readiness(v["review_o"]).state, "READY", w.readiness(v["review_o"]))
            elif point == "R1":
                self.assertIn(v["r1"]["id"], v["got"].admitted, v["got"])
                self.assertEqual(self.wf().discharge(v["review_o"]), "DISCHARGED")
            seen.append(point)

        seen: list[str] = []
        self.build_principal_alone(at)
        self.assertEqual(seen, ["R2 alone", "R1"])


# ---------------------------------------------------------------------------------------------------------------
# Build-entry check 5 and L9b's N2 sibling: diagnostics only (L9d-R11, NB2)


class MixedIncompleteDiagnostic(IntegrationBuild):
    def test_check_5_one_result_with_a_stale_has_and_template_four(self) -> None:
        """Build-entry check 5 (L9d-R11's N2, a hypothesis): one result carrying both a stale HAS and template 4's hit.
        The form built: the task issued with its brief while the reader is ``READABLE``; the root made unparseable;
        the result admitted with its HAS over the brief's candidates and ``closeout_learning`` ``NONE`` with
        ``PEM_UNAVAILABLE``; then a publication that both restores the reader and changes SP-001 (dispositioned).

        **Diagnostic only: nothing about (i) or (ii) is asserted.** The observed codes on both owners are persisted
        (``persist``: JSON under the temporary directory, named on the run's output). Asserted only: the premise (the
        result admitted while the reader is ``UNREADABLE``, then ``READABLE``)."""

        def at(point, **v):
            expected = {"unreadable": "UNREADABLE", "readable": "READABLE"}[point]
            self.assertEqual(self.asked()["reader"]["state"], expected, "the premise")

        self.build_mixed(at)
        self.assertTrue(persist("check-5-mixed", self.observed).is_file())


class TemplateFourAloneDiagnostic(DriftBuild):
    """L9d-R11's sibling of N2 (a hypothesis): template 4 alone after recovery, no stale HAS, on l7e's route-one flow:
    the result states ``PEM_UNAVAILABLE`` while the root is unpublished (``NO_ACCEPTED_PUBLICATION``); a passing review
    records it; the human publishes the parseable root, so the reader reads. **Diagnostic only** (it goes to Stage S
    whatever the mixed case shows, recheck of ``5a648af4`` R2-N2): the observed codes are persisted, nothing exact."""

    def test_observed_codes_after_recovery(self) -> None:
        def at(point, **v):
            self.assertTrue(v["w"].s.pem.facts.readable, "the premise: the reader reads")

        self.build_template_four(at)
        self.assertTrue(persist("n2-sibling-template-four", self.observed).is_file())


if __name__ == "__main__":
    unittest.main()
