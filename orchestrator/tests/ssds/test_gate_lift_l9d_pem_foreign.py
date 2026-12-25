"""Gate-lift plan §4.11, L9d slice 4: the PEM discriminators on harness F, a foreign memory root (the L9d detailing
draft, revision 2, readings L9d-R6, R7, R8 and R16; its "Tests owed" rows T15, T16 and T17).

Harness F (L9d-R6): L3d's ``MemoryLedger`` (L3c's ``PlanLedger`` with a PEM subject; a genesis ``prepare_genesis``
makes now, so the reader is pinned, C3), L7f's ``Principal`` for the principal's flows and L7e's publisher composition
for integrations. The genesis declares no repository (``()``), so the root's ``repository`` (l2a's ``REPO``) is
foreign and every owner route is ``EXTERNAL`` (§16.11 (a), A10 §7 #8, ``pem.py:150-155``). Every step of every case
passes through a production entrypoint (L9d-R1, A9-G1): ``Admission.admit``; the real ``Publisher`` of an explicit
scratch composition (R109); the Dispatcher's ``schedule.ready``, ``issuable``, ``issue`` and ``brief_for``; the
interface's ``Session`` (``status``, ``inspect``, ``open_task``, ``ask``); and derivation read from the ledger the run
wrote. A test's set-up may use the fixtures' own issue key (``PlanLedger.issue_for``) where the case's step is not the
issue; where the expected value names the brief, the task is issued by the Dispatcher. No real ledger, SSDS home or
governed product repository is read or written (F1, GR13).

Expected values come from the owners each test cites: A10 §7 (``qualification/ssds80/MANUAL-AMENDMENT-A10-PROPOSAL-
SSDS-8.0-PROJECT-ENGINEERING-MEMORY.md:251-281``) and its register entries A10-R1 and A10-R3 (``:314-321``), Manual
§16.11 as A10 amends it, the settled cases of ``qualification/ssds80/models/cases_gl_pem.py``, the gate-lift plan's
readings R27-R31, C7 and R114, and the L9d draft's readings, never from the code under test.

Builders (L9d-R15, N8; the same-family check of ``1dd54798``, B1): every ledger a test checks is written by a
``build_*`` method of a ``*Build`` mixin with no ``test_`` method, which makes every submission, integration and
redispatch and returns the fixture with its ledger written; the test calls it, then asserts (on the ledger, and on
what the builder recorded at a point of its run). Slice 7 imports them (``BUILDERS``) and replays exactly the tested
ledgers, without inheriting a test.

#9's owed-slot form (``NineOwedSlot``) was stopped here as SERIOUS CHALLENGE SC-L9d-1 (the principal's ``DECLINE``
beside a ``NONE``/``PEM_UNAVAILABLE`` answer given while ``READABLE`` was admitted); the stakeholder decided it a D4
departure from A10 §7 #9 (SD-236), repaired in ``admission/legality.py`` (``unavailable_while_readable``), and its
main assertion now runs (``test_gate_lift_l9d_pem_unavailable`` holds the repair's other forms).
"""

from __future__ import annotations

import dataclasses
import json
import unittest
from unittest import mock

from ssds.admission.engine import Admission
from ssds.admission.legality import Retained
from ssds.admission.publish import Publisher
from ssds.content import ancestry as graph_of
from ssds.content.git import commit_parents
from ssds.derivation import Workflow, derive
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.requests import integration_request
from ssds.dispatcher.schedule import brief_for, issue, ready
from ssds.ledger.read import read_chain, with_id

from . import test_gate_lift_l7d as l7d
from . import test_lint
from ._fixtures import commit, git, record
from ._scenario import content
from .test_gate_lift_l2a import ROOT_PATH, family, memory
from .test_gate_lift_l3c import ITEM_SLOTS, REF
from .test_gate_lift_l3d import (CAUSE, NONE, PRINCIPAL_NONE, REVIEWER_SLOTS, UNAVAILABLE, UNCITED, MemoryLedger,
                                 standing)
from .test_gate_lift_l7f import CLAIMS, UNCERTAIN, Principal
from .test_gate_lift_l9d_pem_local import LocalMemory, LocalMemoryScenarios

A = "ASSESSMENT"
GARBAGE = "not a memory\n"  # the root unparseable: the reader is UNREADABLE (UNPARSEABLE)
NATIVE_GOVERNS = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}
#: §16.3's PEM owner text, injected into the brief's duties (render.OWNER; unrendered without a pinned doctrine)
OWNER_SECTION = "### Injected owner (pem: source/shared/references/project-engineering-memory.md)"
MEMORY_SECTION = "## Project Engineering Memory (§16.11)"  # the brief's memory section (render._memory_sections)
PROPOSED = {"answer": "UPDATE_PROPOSED", "reasoning": REF, "proposal": REF}
NOT_MATERIAL = {"answer": "NOT_MATERIAL", "reasoning": REF}


def block(kind: str = "DOCUMENT", extra: str = "", item: str = "work", write: str = "records.md",
          extra_item: str = "") -> str:
    """test_lint's item block as L3c's ``PLAIN`` (one REVIEW-verified DOCUMENT item writing ``records.md``, no runner
    check), with ``extra`` contract keys (``change_intent``, ``memory``)."""

    text = test_lint.item_block(kind=kind, write_scope=f'["{write}"]', affected=f'["{write}"]', o1_verifier='"REVIEW"',
                                secondary="[]", dependencies="{}", extra_contract=extra, extra_item=extra_item)
    return text.replace('item = "work"', f'item = "{item}"')


def activation(*answers: tuple[str, bool]) -> list:
    return [{"occasion": occasion, "activates": on, "reason": REF} for occasion, on in answers]


def hits(w: Workflow, rid: str) -> set[tuple[str, str, str]]:
    """The result's non-clean template hits, (template, class, finding)."""

    return {(h.template, h.cls, h.finding) for h in w.conformance(rid).hits if h.cls != "CLEAN"}


def sections(text: bytes | str) -> list[str]:
    text = text.decode("utf-8") if isinstance(text, bytes) else text
    return [line for line in text.splitlines() if line.startswith("## ")]


def section(text: bytes | str, title: str) -> str:
    text = text.decode("utf-8") if isinstance(text, bytes) else text
    return text.split(title, 1)[1].split("\n## ", 1)[0] if title in text else ""


def listed(text: bytes | str) -> list[str]:
    """The candidate ids the brief's memory section lists (as ``test_gate_lift_l2e.TheIssuedBriefAgreesWithTemplateTwo``
    reads them)."""

    return [json.loads(line.split(": ", 1)[1].rsplit("; binding", 1)[0])["id"]
            for line in section(text, MEMORY_SECTION).splitlines() if line.startswith("- ")]


# =====================================================================================================================
# Harness F's production paths


class Foreign(MemoryLedger):
    """Harness F (L9d-R6) with the Dispatcher, the interface and a publisher composition. No ``test_`` method."""

    def chain(self):
        return read_chain(self.home.ledger_repository("demo"), "demo")

    def held(self):
        return self.admission.qualification(self.chain())  # test_gate_lift_l8d.py:489-511's pattern

    def journal(self) -> Journal:
        return Journal(self.home, "demo")

    def ready_ids(self) -> set[str]:
        """The obligations ``schedule.ready`` offers at the held head (before scheduling: one task per plan's
        coordination is ``issuable``'s, which ``issue`` applies against the open tasks)."""

        return {t.obligation_id for t in ready(self.chain(), self.trees, self.held())}

    def dispatch(self, o):
        """The Dispatcher's issue of ``o`` (§9.1, §16.4): the ready task, its brief rendered by ``brief_for`` and the
        envelope ``issue`` signs with that brief's digest. Returns (issued, brief bytes)."""

        held = self.held()
        found = [t for t in ready(self.chain(), self.trees, held) if t.obligation_id == o.id]
        self.assertEqual(len(found), 1, f"{o.kind} is not ready at the held head")
        text = brief_for(self.chain(), self.trees, held, found[0], "HARNESS", lambda source, path: None)
        issued = issue(self.journal(), self.issuer, found[0], held, governs=NATIVE_GOVERNS, route="HARNESS", brief=text,
                       workflow=Workflow(derive(self.chain(), self.trees)))
        self.issued = [*getattr(self, "issued", []), issued]
        return issued, text

    def finish(self, issued) -> None:
        """The journal records the task finished (the Dispatcher's collection does so after its request)."""

        self.journal().finished(issued.envelope["task_id"])

    def session(self):
        from ssds.cli import HomeAccess
        from ssds.interface.operations import Session

        return Session(HomeAccess(self.home, "demo"), self.trees)

    def opened(self, issued) -> dict:
        """``open(task)`` (reading F69): the brief at the task's basis, refused unless it renders the issued digest."""

        return self.session().open_task(issued.envelope["task_id"], self.journal())

    def assert_opened(self, issued, text: bytes) -> None:
        answer = self.opened(issued)["answer"]
        self.assertEqual(answer["text"].encode("utf-8"), text, "open(task) reproduces the issued brief's bytes")

    # -- the memory root --------------------------------------------------------------------------------------------

    def move_root(self, text: str | None) -> str:
        """The root rewritten (or removed) on the head and absorbed (§8.3 step 9)."""

        if text is None:
            (self.product / ROOT_PATH).unlink()
        else:
            (self.product / ROOT_PATH).write_text(text)
        head = commit(self.product, "the memory changes")
        self.admission.absorb(self.entries(), head)
        return head

    def republish(self, text: str) -> None:
        """A new accepted publication: the root written, absorbed, then accepted (R13)."""

        self.move_root(text)
        self.publish()

    def assert_foreign(self) -> None:
        """L9d-R6's harness F: the genesis declares no repository, so the root is foreign."""

        facts = self.derive().s.pem.facts
        self.assertTrue(facts.readable, facts)
        self.assertTrue(facts.foreign, "every entry is foreign (A10 §7 #8)")

    # -- an integration through the real publisher (l7e Seventeen's composition) -------------------------------------

    def composed(self) -> Admission:
        if not hasattr(self, "governed"):
            self.governed = l7d.init_repo(self.root / "governed")
        git(self.product, "update-ref", l7d.INTEGRATION_REF, self.head())
        return Admission(self.home, "demo", self.trees, ancestry=graph_of(self.home.ledger_repository("demo")),
                         parents=commit_parents(self.product),
                         publisher=Publisher(self.product, l7d.INTEGRATION_REF, governed_product=self.governed,
                                             clock=lambda: 0.0))

    def judged(self, x: str) -> list:
        """The review's judged content (§5.10 (b)): the item's plan revision and the candidate's changed units."""

        from ssds.derivation import transformation_of
        from ssds.derivation.frames import frame_of

        s = self.derive().s
        frame = frame_of(s, transformation_of(s, x))
        return [content("plan.work.item", s.view.rev("plan.work.item"))] + \
            [content(u, frame.candidate_rev(u)) for u in sorted(frame.changed)]

    def review_and_integrate(self, result: dict, x: str, verdict_fields=None):
        """The candidate's reviewer passes it, then the Dispatcher's integrating request (R99) is admitted through a
        composition with the real publisher (R109); returns the integrating decision."""

        admission = self.composed()
        verdict = self.verdict(x, basis=self.judged(x), **(verdict_fields or {}))
        req, bound, _ = self.reviewer_request(x, verdict)
        decision = admission.admit(req)
        self.assertIn(bound["id"], decision.admitted, decision)
        return self.integrate(result, admission)

    def integrate(self, result: dict, admission: Admission | None = None):
        """The Dispatcher's integrating request for ``result``'s candidate (R99), through the composition."""

        issued = next(i for i in self.issued if i.envelope["task_id"] == result["binding"]["task"])
        return (admission or self.composed()).admit(integration_request(
            issued, result["target"]["candidate"], len(self.entries()) - 1, self.head()))


# =====================================================================================================================
# T15: occasions, slots and HAS coverage (A10 §7 #1-#4)


class OccasionBuild(Foreign):
    """One item whose contract fires ``EXPECTED`` (§16.11 (b)), its memory published (READABLE, foreign), its task
    issued by the Dispatcher and, given ``slots``, its one result (§7.1) submitted. No ``test_`` method."""

    EXPECTED: dict = {}
    OTHER: dict = {}  # the other memory slots the item owes, filled

    def build_occasion(self, slots=None):
        self.publish()
        self.assert_foreign()
        self.task, self.brief = self.dispatch(self.item)
        if slots is not None:
            self.result, _ = self.submission(self.task, slots=slots)
            self.decision = self.admit(self.signed(self.task, [self.result]))
        return self

    def answers(self) -> list:
        return activation(*((k, False) for k in sorted(self.EXPECTED)))

    def build_missing(self):
        return self.build_occasion({**ITEM_SLOTS, **self.OTHER})

    def build_once(self):
        return self.build_occasion({**ITEM_SLOTS, **self.OTHER, "pem_activation": self.answers()})

    def build_twice(self):
        answers = self.answers()
        return self.build_occasion({**ITEM_SLOTS, **self.OTHER, "pem_activation": answers + answers[:1]})


class OccasionCase:
    """#1 at the Dispatcher's brief and the interface, and template 1 at Admission (A10 §7 #1: "each require one
    ``pem_activation`` answer per occasion; an item with none of these requires none, and its brief carries no PEM
    owner text"; cases ``one_answer_per_occasion_row`` and ``no_occasion_no_owner_text``, cases_gl_pem:184-195;
    Manual §16.11 (b) "one occasion per row", (c))."""

    def test_the_issued_brief(self) -> None:
        self.build_occasion()
        task, brief = self.task, self.brief
        fired = bool(self.EXPECTED)
        self.assertEqual(OWNER_SECTION in brief.decode(), fired, "the PEM owner text exactly when an occasion fires")
        self.assertEqual(MEMORY_SECTION in brief.decode(), fired)
        if fired:
            self.assertIn(f"Memory occasions fired: {', '.join(sorted(self.EXPECTED))}",
                          section(brief, MEMORY_SECTION))
            self.assertIn("The publication's root is foreign", section(brief, MEMORY_SECTION))
        answer = self.opened(task)["answer"]
        self.assertEqual("inject:pem" in answer["duties"], fired, "open(task) carries the same duties")
        self.assert_opened(task, brief)
        owed = "pem_activation" in self.w().items.of(self.item.id).required_slots
        self.assertEqual(owed, fired, "pem_activation owed exactly when an occasion fires")

    def found(self) -> set:
        """The admitted result's non-clean hits, less the ``outcome_consistent`` discrepancy an ``INCOMPLETE``
        implies."""

        self.assertIn(self.result["id"], self.decision.admitted, self.decision)
        return {h for h in hits(self.w(), self.result["id"]) if h[0] != "FAITHFULNESS.outcome_consistent"}

    def test_a_missing_answer(self) -> None:
        self.build_missing()
        if not self.EXPECTED:
            self.assertEqual(self.found(), set(), "none owed, none missing")
            self.assertNotIn("pem_activation", self.w().conformance(self.result["id"]).memory_slots)
            return
        self.assertEqual(self.found(), {("OBLIGATION.slots_filled", "INCOMPLETE",
                                         "required slot pem_activation is empty or missing")})

    def test_one_answer_per_occasion(self) -> None:
        if self.EXPECTED:
            self.build_once()
            self.assertEqual(self.found(), set())

    def test_an_occasion_answered_twice(self) -> None:
        if self.EXPECTED:
            self.build_twice()
            self.assertEqual(self.found(), {("OBLIGATION.pem_occasions_answered", "INCOMPLETE",
                                             f"occasion {self.answers()[0]['occasion']} answered 2 times")})


class NoOccasionBuild(OccasionBuild):
    BLOCK = block()


class MigrationBuild(OccasionBuild):
    BLOCK = block("MIGRATE")
    EXPECTED = {"migration": A}

    def build_all_false(self):
        return self.build_occasion({**ITEM_SLOTS, "pem_activation": activation(("migration", False))})


class OptimizationBuild(OccasionBuild):
    """``optimization`` also owes ``closeout_learning`` (S-10 item 10, ``closeout_owed_classes``), filled here."""

    BLOCK = block(extra='change_intent = ["optimization"]')
    EXPECTED = {"mature_change": A}
    OTHER = {"closeout_learning": NOT_MATERIAL}


class MatureTagBuild(OccasionBuild):
    """C1's ``[pem] mature``: a write scope touching a ``mature``-tagged unit."""

    BLOCK = block()
    EXPECTED = {"mature_change": A}

    def extra_policy(self) -> str:
        return super().extra_policy() + 'mature = ["records"]\n'


class NoOccasion(NoOccasionBuild, OccasionCase):
    """No occasion: the plain DOCUMENT item owes no ``pem_activation`` and its brief carries no PEM owner text."""


class Migration(MigrationBuild, OccasionCase):
    def test_all_false_answers_owe_no_has(self) -> None:
        """#2's second clause: "an all-``false`` assessment with reasons requires no HAS"
        (``binding_owes_has_assessment_false_does_not``, cases_gl_pem:220, ``(True, False)``'s second element)."""

        self.build_all_false()
        self.assertIn(self.result["id"], self.decision.admitted)
        self.assertEqual(self.w().conformance(self.result["id"]).memory_slots, {"pem_activation"})
        self.assertEqual(hits(self.w(), self.result["id"]), set())


class Optimization(OptimizationBuild, OccasionCase):
    pass


class MatureTag(MatureTagBuild, OccasionCase):
    pass


class RecurrenceBuild(Foreign):
    """A non-floor recurrence ``COORDINATE`` decision (two results of one item obligation failing the same template,
    SD-133; l3d ``Seventeen``'s set-up), the memory published unless not ``published``, the decision issued by the
    Dispatcher to its principal. No ``test_`` method."""

    def build_recurrence(self, published: bool = True):
        if published:
            self.publish()
        for i in range(2):
            issued = self.issue_for(self.item)
            result, _ = self.submission(issued, files={"records.md": f"# Records {i}\n"}, slots=UNCITED)
            self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        (self.d,) = [o for o in self.w().obligations if o.kind == "COORDINATE" and "recurrence" in o.target]
        self.task, self.brief = self.dispatch(self.d)
        return self

    def principal_request(self, issued, slots, basis=()):
        res = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots)}, basis=list(basis)), issued)
        decline = self.bind(record("COORDINATION_DECISION", target={"records": [self.d.id]}, outcome="DECLINE",
                                   fields={"tasks": []}, basis=list(basis)), issued)
        return self.admit(self.signed(issued, [res, decline])), res, decline

    def build_answers(self):
        """The dispatched principal's request with no ``pem_activation``, then a second task's with one answer."""

        self.build_recurrence()
        self.missing = self.principal_request(self.task, CLAIMS)
        self.finish(self.task)
        again = self.issue_for(self.d)
        self.answered = self.principal_request(again, {**CLAIMS, "pem_activation": activation(("recurrence", False))})
        return self

    def build_unavailable_answer(self, published: bool = True):
        """#9's owed-slot route-2 form: the dispatched principal's result answering its owed ``pem_activation`` with
        ``NONE``/``PEM_UNAVAILABLE``, with its ``DECLINE``, the reader ``READABLE`` (or, the control, not)."""

        self.build_recurrence(published=published)
        self.first = self.principal_request(self.task, {**CLAIMS, "pem_activation": NONE})
        return self

    def build_no_answer(self):
        """The control: the owed slot missing, the reader ``READABLE``."""

        self.build_recurrence()
        self.first = self.principal_request(self.task, CLAIMS)
        return self

    def open(self) -> bool:
        return self.d.id in {o.id for o in self.w().obligations}


class Recurrence(RecurrenceBuild):
    """#1's fourth occasion: "a recurrence decision" requires one ``pem_activation`` answer, and its brief carries the
    owner text (A10 §7 #1; ``principal_answered_recurrence_owes_slots``, SD-133 (a): pinned with a PEM root)."""

    def test_the_principal_owes_one_answer(self) -> None:
        self.build_answers()
        self.assertIn(OWNER_SECTION, self.brief.decode())
        self.assertIn("Memory occasions fired: recurrence", section(self.brief, MEMORY_SECTION))
        self.assert_opened(self.task, self.brief)
        # missing: a result-only INCOMPLETE (``slots_filled``) refuses the request's principal decision (§8.3 step 7)
        decision, res, decline = self.missing
        self.assertEqual(dict(decision.refused).get(decline["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(("OBLIGATION.slots_filled", "INCOMPLETE", "required slot pem_activation is empty or missing"),
                      hits(self.w(), res["id"]))
        decision, res, decline = self.answered
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertFalse(self.open(), "the DECLINE answers the decision")


def has(facts, *entries: str, project_state: str = "c9", **extra) -> dict:
    """A HAS made in a state whose PEM facts are ``facts`` (S-10 item 7's schema; §16.11 (c))."""

    return {"has": REF, "pem_basis": {"accepted_project_state": project_state, "accepted_pem": facts.publication,
                                      "candidate_overlay_semantic_candidate": facts.overlay or "NONE"},
            "dispositions": [{"id": e, "disposition": "APPLICABLE"} for e in entries], **extra}


class BindBuild(OccasionBuild):
    """A ``MIGRATE`` item whose contract binds ``FF-001`` (``memory.bind``). No ``test_`` method."""

    BLOCK = block("MIGRATE", 'memory = { bind = ["FF-001"] }')
    EXPECTED = {"binding": "ACTIVATED", "migration": A}
    OFF = {**ITEM_SLOTS, "pem_activation": activation(("migration", False))}

    def build_without_has(self):
        return self.build_occasion(self.OFF)

    def build_with_has(self):
        self.publish()
        self.task, self.brief = self.dispatch(self.item)
        facts = self.derive().s.pem.facts
        self.result, _ = self.submission(self.task, slots={**self.OFF, "historical_applicability": has(facts, "FF-001")})
        self.decision = self.admit(self.signed(self.task, [self.result]))
        return self

    def build_empty_project_state(self):
        """The HAS with ``accepted_project_state: ""``, then the non-empty control on the same task."""

        self.publish()
        self.task, self.brief = self.dispatch(self.item)
        facts = self.derive().s.pem.facts
        self.refused_result, _ = self.submission(self.task, slots={**self.OFF, "historical_applicability": has(
            facts, "FF-001", project_state="")})
        self.before = len(self.entries())
        self.refusal = self.admit(self.signed(self.task, [self.refused_result]))
        self.after = len(self.entries())
        self.result, _ = self.submission(self.task, slots={**self.OFF, "historical_applicability": has(facts, "FF-001")})
        self.decision = self.admit(self.signed(self.task, [self.result]))
        return self


class Binding(BindBuild):
    def test_a_binding_owes_the_has_whatever_pem_activation_says(self) -> None:
        """#2: "A ``memory.bind`` contract requires ``historical_applicability`` whatever ``pem_activation`` says"
        (``binding_owes_has_assessment_false_does_not``'s first element, ``True``)."""

        self.build_without_has()
        self.assertEqual(listed(self.brief), ["FF-001"], "the bound entry is a candidate, external (foreign)")
        self.assertIn(self.result["id"], self.decision.admitted)
        self.assertIn(("OBLIGATION.slots_filled", "INCOMPLETE", "required slot historical_applicability is empty or "
                       "missing"), hits(self.w(), self.result["id"]))

    def test_with_its_has_the_result_is_clean(self) -> None:
        self.build_with_has()
        self.assertIn(self.result["id"], self.decision.admitted)
        self.assertEqual(hits(self.w(), self.result["id"]), set())

    def test_an_empty_accepted_project_state_is_refused_at_step_one(self) -> None:
        """T15: a HAS whose ``pem_basis.accepted_project_state`` is ``""`` is refused ``SCHEMA_RECORD`` at step 1
        (``basis_identity_checks_overlay_and_project_state``'s second element, cases_gl_pem:598-605, the model's
        ``False``; R4: "``pem_basis`` identities are non-empty strings"; L1a's empty ``accepted_pem`` form,
        ``test_gate_lift_l1a.py:184``). The whole request is rejected; its non-empty control is admitted."""

        self.build_empty_project_state()
        d = self.refusal
        self.assertEqual((d.decision, d.admitted, dict(d.refused)),
                         ("REJECT", (), {self.refused_result["id"]: ("SCHEMA_RECORD",)}), d)
        self.assertEqual(self.after, self.before + 1, "one refusal entry")
        self.assertNotIn(self.refused_result["id"], self.derive().s.records)
        self.assertIn(self.result["id"], self.decision.admitted, "the control")


TAGGED = memory(family("FF-001"), family("FF-002"))  # both entries carry the tag "frozen profile" (l2a's family)


def retagged(fid: str) -> str:
    return family(fid).replace("  - frozen profile\n", "  - elsewhere\n")


class CoverageBuild(OccasionBuild):
    """An item with a ``rework`` intent and the term ``frozen profile``: both entries of the root are tag candidates
    of its brief, issued by the Dispatcher. No ``test_`` method."""

    EXTRA_FILES = {ROOT_PATH: TAGGED}
    BLOCK = block(extra='change_intent = ["rework"]\nmemory = { terms = ["frozen profile"] }')
    EXPECTED = {"mature_change": A}

    def slots(self, facts, *entries) -> dict:
        return {**ITEM_SLOTS, "pem_activation": activation(("mature_change", True)), "closeout_learning": NOT_MATERIAL,
                "historical_applicability": has(facts, *entries)}

    def build_dispositioned(self, *entries: str, republish: bool = False):
        """The HAS dispositioning ``entries``, made in the issue state; with ``republish``, FF-002 stops matching the
        term after issue and before the result."""

        self.publish()
        self.task, self.brief = self.dispatch(self.item)
        facts = self.derive().s.pem.facts
        if republish:
            self.republish(memory(family("FF-001"), retagged("FF-002")))
            self.now_brief = self.session().open(self.item.id)["answer"]["text"]
        self.result, _ = self.submission(self.task, slots=self.slots(facts, *entries))
        self.decision = self.admit(self.signed(self.task, [self.result]))
        return self

    def build_missing_disposition(self):
        return self.build_dispositioned("FF-001")

    def build_all_dispositioned(self):
        return self.build_dispositioned("FF-001", "FF-002")

    def build_recomputed(self):
        return self.build_dispositioned("FF-001", republish=True)


class Coverage(CoverageBuild):
    """#3: "A HAS missing a disposition for one listed candidate makes the result ``INCOMPLETE``; coverage is checked
    against the recorded brief's candidates, not a recomputed set" (``coverage_against_recorded_brief``,
    cases_gl_pem:229, ``(False, True)``; §16.11 (c), §16.4; R17)."""

    def test_a_missing_disposition(self) -> None:
        self.build_missing_disposition()
        self.assertEqual(listed(self.brief), ["FF-001", "FF-002"])
        self.assertIn(self.result["id"], self.decision.admitted)
        w = self.w()
        self.assertEqual(w.conformance(self.result["id"]).recorded, (tuple(listed(self.brief)), 0),
                         "the recorded brief is the one the Dispatcher issued")
        self.assertEqual({h for h in hits(w, self.result["id"]) if h[0] == "OBLIGATION.has_coverage_basis"},
                         {("OBLIGATION.has_coverage_basis", "INCOMPLETE", "listed candidate FF-002 has no disposition")})

    def test_every_listed_candidate_dispositioned(self) -> None:
        self.build_all_dispositioned()
        self.assertIn(self.result["id"], self.decision.admitted)
        self.assertEqual(hits(self.w(), self.result["id"]), set(), "the control")

    def test_never_a_recomputed_set(self) -> None:
        self.build_recomputed()
        self.assertEqual(listed(self.now_brief), ["FF-001"], "recomputed now, FF-002 is gone (the control)")
        self.assertIn(self.result["id"], self.decision.admitted)
        self.assertIn(("OBLIGATION.has_coverage_basis", "INCOMPLETE", "listed candidate FF-002 has no disposition"),
                      hits(self.w(), self.result["id"]))


class RevertBuild(Foreign):
    """``records`` held ``# Records`` at genesis and ``# Records B`` at the head (an absorbed change), the memory
    published, the item issued by the Dispatcher, and its result. No ``test_`` method."""

    GENESIS = "# Records\n"  # test_lint.FILES["records.md"]
    REVERT_SLOTS = {**ITEM_SLOTS, "pem_activation": activation(("revert_restoration", False)),
                    "closeout_learning": NOT_MATERIAL}

    def build_revert(self, text: str, slots=None):
        self.assertEqual((self.product / "records.md").read_text(), self.GENESIS)
        self.publish()
        (self.product / "records.md").write_text("# Records B\n")
        self.admission.absorb(self.entries(), commit(self.product, "records B"))
        self.task, self.brief = self.dispatch(self.item)
        self.result, self.x = self.submission(self.task, files={"records.md": text}, slots=slots)
        self.decision = self.admit(self.signed(self.task, [self.result]))
        return self

    def build_revert_missing(self):
        """A revert to genesis's revision whose result fills no memory slot."""

        return self.build_revert(self.GENESIS)

    def build_revert_integrated(self):
        """A revert with its slots filled, reviewed by a human attesting non-authorship (the reverted revision is
        genesis's, whose authorship is unknown, so no agent is an eligible judge: §5.10 (b), (f)), integrated through
        the real publisher."""

        self.build_revert(self.GENESIS, self.REVERT_SLOTS)
        (review,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == self.x]
        self.review_wait = self.w().readiness(review).waiting_on
        verdict = with_id({**self.verdict(self.x, actor=self.human(), basis=self.judged(self.x)), "actor_class": "HUMAN"})
        attest = record("NON_AUTHORSHIP_ATTESTATION", target={"record": verdict["id"]}, outcome="NOT_AUTHOR",
                        actor=self.human())
        self.review_decision = self.by_human(verdict, attest)
        self.reviewed = verdict
        self.integration = self.integrate(self.result)
        return self

    def build_partial_integrated(self):
        """A partial revert (a blank line more), reviewed by an agent and integrated through the real publisher."""

        self.build_revert(self.GENESIS + "\n")
        self.integration = self.review_and_integrate(self.result, self.x)
        return self


class Revert(RevertBuild):
    """#4: "A candidate that reverts a unit to an earlier admitted revision raises the revert occasion at conformance
    and owes ``closeout_learning``; a partial revert does not" (``revert_to_any_earlier_admitted_revision``,
    ``partial_revert_not_detected``, ``detected_revert_owes_slots_and_closeout``, cases_gl_pem:200-211: ``["u"]``,
    ``[]``, ``({"revert_restoration": "ASSESSMENT"}, True)``; §15.7). Each is carried through its integration on the
    real publisher."""

    def test_a_revert_owes_the_slots(self) -> None:
        self.build_revert_missing()
        self.assertIn(self.result["id"], self.decision.admitted)
        c = self.w().conformance(self.result["id"])
        self.assertEqual((c.occasions, c.memory_slots), ({"revert_restoration": A}, {"pem_activation",
                                                                                     "closeout_learning"}))
        self.assertTrue({("OBLIGATION.slots_filled", "INCOMPLETE", f"required slot {s} is empty or missing")
                         for s in ("closeout_learning", "pem_activation")} <= hits(self.w(), self.result["id"]))

    def test_a_revert_with_its_slots_integrates(self) -> None:
        self.build_revert_integrated()
        self.assertIn(self.result["id"], self.decision.admitted)
        self.assertEqual(self.w().conformance(self.result["id"]).occasions, {"revert_restoration": A})
        self.assertEqual(hits(self.w(), self.result["id"]), set())
        self.assertEqual(self.review_wait, ("no eligible judge",))
        self.assertIn(self.reviewed["id"], self.review_decision.admitted)
        d = self.integration
        self.assertEqual((d.decision, d.reasons), ("ACCEPT", ()), d)
        self.assertEqual(self.derive().s.integrated, {self.task.envelope["task_id"]: d.position})

    def test_a_partial_revert_owes_nothing_and_integrates(self) -> None:
        self.build_partial_integrated()
        self.assertIn(self.result["id"], self.decision.admitted)
        c = self.w().conformance(self.result["id"])
        self.assertEqual((c.occasions, c.memory_slots), ({}, frozenset()))
        self.assertEqual(hits(self.w(), self.result["id"]), set())
        d = self.integration
        self.assertEqual((d.decision, d.reasons), ("ACCEPT", ()), d)
        self.assertEqual(self.derive().s.integrated, {self.task.envelope["task_id"]: d.position})


# =====================================================================================================================
# T16: the uncertainty routes (#9, #17, #21, A10-R1, A10-R3 and C7)


class Displayed(Foreign):
    """The interface's display of a ``pem.unavailable`` attention (§16.8; A10 §7 #17, #21 "attention shown"). No
    ``test_`` method. A builder records what the interface shows at a point of its run (``shown``); the test asserts
    it (``assert_shown``)."""

    def shown(self, attention, waiting) -> dict:
        rows = {o["id"]: o for o in self.session().status()["obligations"]}
        entries = self.session().inspect()["answer"]["entries"]
        return {"status kind": rows.get(attention.id, {}).get("kind"),
                "waiting readiness": rows.get(waiting.id, {}).get("readiness"),
                "inspected": attention.id in {e["obligation"] for e in entries if e["kind"] == "HUMAN_ATTENTION"}}

    def assert_shown(self, seen: dict) -> None:
        self.assertEqual(seen, {"status kind": "HUMAN_ATTENTION", "waiting readiness": "WAITING", "inspected": True},
                         "status shows the attention and the obligation waiting on it; the inspector lists it")


class NineReadableBuild(Foreign):
    """#9 while ``READABLE``: an item result stating ``PEM_UNAVAILABLE`` (L9d-R16). No ``test_`` method."""

    def build_nine(self):
        self.publish()
        self.result, self.x = self.submitted(UNAVAILABLE)
        return self


class NineReadable(NineReadableBuild):
    def test_admitted_as_an_incomplete(self) -> None:
        """L9d-R16 (§4.11): "rejected while ``READABLE``" is realized as an admitted ``INCOMPLETE``: the result is
        admitted with template 4's hit (``conformance.py:1023-1033``), and states no uncertainty."""

        self.build_nine()
        c = self.w().conformance(self.result["id"])
        self.assertIn(self.result["id"], self.derive().s.records)
        self.assertIsNone(c.uncertainty)
        self.assertIn(("OBLIGATION.pem_unavailable_reason", "INCOMPLETE",
                       "closeout_learning is NONE with PEM_UNAVAILABLE while the reader is not UNREADABLE in the "
                       "evaluated state"), hits(self.w(), self.result["id"]))


T4_ACTIVATION = ("OBLIGATION.pem_unavailable_reason", "INCOMPLETE", "pem_activation is NONE with PEM_UNAVAILABLE "
                 "while the reader is not UNREADABLE in the evaluated state")


class NineOwedSlot(RecurrenceBuild):
    """#9's owed-slot route-2 form (the same-family check of ``1dd54798``, finding 3): the recurrence decision's
    principal owes ``pem_activation`` and answers it ``NONE``/``PEM_UNAVAILABLE``, with its ``DECLINE``. Owners: the
    settled ``pem_unavailable_only_while_unreadable`` (cases_gl_pem:404-410: while ``READABLE``, ``{"result": "ADMIT",
    "passing": "REFUSE", "conformance": "INCOMPLETE"}``; its model ``pem_gl.admit``, :492-498, covers "the request's
    passing judgments and principal decisions") and A10 §7 #9 ("``PEM_UNAVAILABLE`` is rejected while the reader is
    ``READABLE``"); §16.11 (g) ("never by assertion").

    Stopped at the build as SERIOUS CHALLENGE SC-L9d-1 (production admitted the ``DECLINE``: ``conformance_alone``
    read only F30's ``result_only``, which leaves template 4 out); decided a D4 departure (SD-236) and repaired by
    ``legality.unavailable_while_readable``, the refusal's bytes retained (R31). The controls are unchanged."""

    def test_the_result_is_admitted_with_its_incomplete(self) -> None:
        self.build_unavailable_answer()
        decision, res, _ = self.first
        self.assertIn(res["id"], decision.admitted, decision)
        c = self.w().conformance(res["id"])
        self.assertIsNone(c.uncertainty, "no uncertainty is stated while the reader reads")
        self.assertIn(T4_ACTIVATION, hits(self.w(), res["id"]))

    def test_its_decline_is_refused_and_the_decision_stays_open(self) -> None:
        self.build_unavailable_answer()
        decision, _, decline = self.first
        why = dict(decision.refused).get(decline["id"])
        self.assertEqual(why, ("CONFORMANCE_RESULT",), decision)
        self.assertIsInstance(why, Retained, "a §16.11 (g) refusal keeps its bytes (R31; SD-236)")
        self.assertTrue(self.open(), "the decision is not answered")

    def test_the_control_unreadable(self) -> None:
        """While ``UNREADABLE`` the same answer is corroborated: route 2's uncertainty, the ``DECLINE`` refused (R27)."""

        self.build_unavailable_answer(published=False)
        decision, res, decline = self.first
        self.assertEqual(self.w().conformance(res["id"]).uncertainty, (self.d.id, CAUSE))
        self.assertEqual(dict(decision.refused).get(decline["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertTrue(self.open())

    def test_the_control_slot_missing(self) -> None:
        self.build_no_answer()
        decision, _, decline = self.first
        self.assertEqual(dict(decision.refused).get(decline["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertTrue(self.open())


class NineUnreadableBuild(Foreign):
    """#9's last clause: on the unreadable reader, an item owing no PEM slot dispatched, its result submitted, reviewed
    and integrated through the real publisher. No ``test_`` method."""

    def build_no_slot_integrated(self):
        self.reader = self.derive().s.pem.facts.state
        self.was_ready = self.item.id in self.ready_ids()
        self.task, _ = self.dispatch(self.item)
        self.result, self.x = self.submission(self.task, slots=ITEM_SLOTS)
        self.decision = self.admit(self.signed(self.task, [self.result]))
        self.integration = self.review_and_integrate(self.result, self.x)
        return self


class NineUnreadable(NineUnreadableBuild):
    def test_an_item_owing_no_slot_proceeds_and_integrates(self) -> None:
        """#9's last clause: "an item owing no PEM slot proceeds while memory is unreadable" (L9d-R16): its result
        is admitted, clean, with no uncertainty, and integrates through the real publisher."""

        self.build_no_slot_integrated()
        self.assertEqual((self.reader, self.was_ready), ("UNREADABLE", True))
        self.assertIn(self.result["id"], self.decision.admitted)
        c = self.w().conformance(self.result["id"])
        self.assertEqual((c.memory_slots, c.uncertainty, hits(self.w(), self.result["id"])),
                         (frozenset(), None, set()))
        d = self.integration
        self.assertEqual((d.decision, d.reasons), ("ACCEPT", ()), d)
        self.assertEqual(self.derive().s.integrated, {self.task.envelope["task_id"]: d.position})


class SeventeenBuild(RecurrenceBuild, Displayed):
    """#17 on the unreadable reader: the recurrence decision dispatched, its principal's ``DECLINE`` stating
    ``PEM_UNAVAILABLE`` refused; then the human's answer, the redispatch and the next ``DECLINE``. No ``test_``
    method."""

    def build_seventeen(self):
        for i in range(2):
            issued = self.issue_for(self.item)
            result, _ = self.submission(issued, files={"records.md": f"# Records {i}\n"}, slots=UNCITED)
            self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        (self.d,) = [o for o in self.w().obligations if o.kind == "COORDINATE" and "recurrence" in o.target]
        self.task, _ = self.dispatch(self.d)
        self.first = self.principal_request(self.task, PRINCIPAL_NONE)
        self.finish(self.task)
        self.a = self.attention(self.d.id)
        self.seen = {"open at first": self.open(), "shown": self.shown(self.a, self.d),
                     "ready before an answer": self.d.id in self.ready_ids()}
        return self

    def build_seventeen_accepted(self):
        self.build_seventeen()
        self.accept, _ = self.decide(self.a.id)
        self.seen["ready after ACCEPT"] = self.d.id in self.ready_ids()
        self.redispatched, self.redispatched_brief = self.dispatch(self.d)
        self.last_answer = self.principal_request(self.redispatched, PRINCIPAL_NONE,
                                                  basis=[standing(self.accept["id"])])
        return self

    def build_seventeen_rejected(self):
        self.build_seventeen()
        self.decide(self.a.id, "REJECT")
        self.seen["ready after REJECT"] = self.d.id in self.ready_ids()
        self.seen["open after REJECT"] = self.open()
        self.publish()
        self.seen["ready once readable"] = self.d.id in self.ready_ids()
        self.redispatched, _ = self.dispatch(self.d)
        self.last_answer = self.principal_request(self.redispatched, {**CLAIMS, "pem_activation": activation(
            ("recurrence", False))})
        return self


class Seventeen(SeventeenBuild):
    """A10 §7 #17 with the interface and the Dispatcher: "the decision is not answered, human attention is derived and
    shown, and an authenticated acceptance makes it answered while a rejection leaves it open"; A10-R1's redispatch
    (§16.11 (g): "not dispatched again until the human decides or the reader is ``READABLE``"; ``waiting_route``,
    cases_gl_pem:436, ``("WAITING_HUMAN", "READY", "WAITING_READER", "READY")``). The integration half is
    ``test_gate_lift_l7e.Seventeen`` (R114)."""

    def assert_first(self) -> None:
        decision, res, decline = self.first
        self.assertEqual(dict(decision.refused).get(decline["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(res["id"], decision.admitted)
        self.assertTrue(self.seen["open at first"])
        self.assert_shown(self.seen["shown"])
        self.assertFalse(self.seen["ready before an answer"], "WAITING_HUMAN: not dispatched")

    def test_shown_then_redispatched_after_an_acceptance(self) -> None:
        self.build_seventeen_accepted()
        self.assert_first()
        self.assertTrue(self.seen["ready after ACCEPT"], "READY after ACCEPT")
        self.assert_opened(self.redispatched, self.redispatched_brief)
        decision, _, decline = self.last_answer
        self.assertIn(decline["id"], decision.admitted, decision)
        self.assertFalse(self.open(), "the redispatched task's cited DECLINE answers the decision")

    def test_a_rejection_waits_for_the_reader(self) -> None:
        self.build_seventeen_rejected()
        self.assert_first()
        self.assertFalse(self.seen["ready after REJECT"], "WAITING_READER after REJECT")
        self.assertTrue(self.seen["open after REJECT"])
        self.assertTrue(self.seen["ready once readable"], "READY once the reader reads")
        decision, _, decline = self.last_answer
        self.assertIn(decline["id"], decision.admitted, decision)
        self.assertFalse(self.open())


class PrincipalF(Principal, Displayed):
    """L7f's ``Principal`` on harness F, with the Dispatcher and the interface. No ``test_`` method."""


class PlanAcceptanceBuild(PrincipalF):
    """#21's ``PLAN_ACCEPTANCE`` variant (L9d-R8): the principal's ``AMEND`` rewrites the Objective's and the item's
    prose, so the plan's authors are only the principal's session and ``agent:fresh-reviewer`` is eligible; the
    ``PLAN_ACCEPT`` it derives is dispatched to a reviewer. No ``test_`` method."""

    def build_plan_acceptance(self, published: bool = False):
        if published:
            self.publish()
        o = self.coordinate()
        text = self.text("plans/work.md")
        both = {"plans/work.md": text.replace("Adaptive solver.\n", "Adaptive solver, amended.\n").replace(
            "Make the solver adaptive.\n", "Make the solver adaptive, amended.\n")}
        req, *_ = self.principal(o, files=both)
        self.assertEqual(self.put(req).decision, "ACCEPT")
        (self.pa,) = [q for q in self.wf().obligations if q.kind == "PLAN_ACCEPT"]
        self.seen = {"eligible": self.wf().eligible_judges(self.pa)}
        return self

    def answer(self, slots=None, basis=(), dispatched: bool = True):
        """A dispatched reviewer's records-only result and its passing ``PLAN_ACCEPTANCE`` (the fixture's issue key
        where the obligation is not ready, so the refusal itself is the case's step)."""

        task = self.dispatch(self.pa)[0] if dispatched else self.issue_for(self.pa)
        t = self.pa.target
        acc = self.bind(record("PLAN_ACCEPTANCE", target={"units": ["plan.work"]}, outcome="ACCEPTED",
                               basis=[{"mode": "content", "target": e, "class": "PLAN_CONTROL"}
                                      for e in [t["objective"], *t["items"]]] + list(basis),
                               fields={"objective": t["objective"], "items": t["items"]}), task)
        res = self.bind(record("TASK_RESULT", target={"task": task.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots or {**REVIEWER_SLOTS, "pem_activation": NONE})},
                               basis=list(basis)), task)
        decision = self.put(self.signed(task, [acc, res]))
        self.finish(task)
        return decision, acc, res

    def dependents(self) -> dict:
        """"a dependent item stays not issuable and a dependent task stays not ready (readiness tested, not only the
        obligation's label)"; recorded at a point of the run."""

        w = self.wf()
        items = w.items.all
        return {"issuable": w.issuable("plan.work.item"), "items": [i.readiness().state for i in items],
                "offered": bool({i.obligation.id for i in items} & self.ready_ids())}

    def build_accepted(self):
        self.build_plan_acceptance()
        self.first = self.answer()
        self.a = self.attention(self.pa.id)
        self.seen.update({"shown": self.shown(self.a, self.pa), "pa ready": self.pa.id in self.ready_ids(),
                          "withheld": self.dependents()})
        accept, _ = self.decide(self.a.id)
        self.seen["pa ready after ACCEPT"] = self.pa.id in self.ready_ids()
        self.last = self.answer(basis=[standing(accept["id"])])
        self.seen["after"] = self.dependents()
        return self

    def build_rejected(self):
        self.build_plan_acceptance()
        self.first = self.answer()
        reject, _ = self.decide(self.attention(self.pa.id).id, "REJECT")
        self.seen["pa ready after REJECT"] = self.pa.id in self.ready_ids()
        self.cited_reject = self.answer(basis=[standing(reject["id"])], dispatched=False)
        self.seen["withheld"] = self.dependents()
        self.publish()
        self.seen["pa ready once readable"] = self.pa.id in self.ready_ids()
        self.last = self.answer(slots={**REVIEWER_SLOTS, "pem_activation": []})
        self.seen["after"] = self.dependents()
        return self

    def build_control(self):
        self.build_plan_acceptance(published=True)
        self.last = self.answer(slots={**REVIEWER_SLOTS, "pem_activation": []})
        self.seen["after"] = self.dependents()
        return self


WITHHELD = {"issuable": False, "items": [], "offered": False}
OFFERED = {"issuable": True, "items": ["READY"], "offered": True}


class PlanAcceptanceVariant(PlanAcceptanceBuild):
    """A10 §7 #21, ``PLAN_ACCEPTANCE`` variant (L9d-R8; ``records_only_passing_refused_until_human``,
    cases_gl_pem:411: ``{"result": "ADMIT", "passing": "REFUSE", "attention": ...}``; ``waiting_route``)."""

    def test_withheld_until_an_acceptance_then_cited(self) -> None:
        self.build_accepted()
        self.assertIn("agent:fresh-reviewer", self.seen["eligible"], "the both-texts amendment")
        decision, acc, res = self.first
        self.assertEqual(dict(decision.refused).get(acc["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(res["id"], decision.admitted, "the result is admitted")
        self.assert_shown(self.seen["shown"])
        self.assertFalse(self.seen["pa ready"])
        self.assertEqual(self.seen["withheld"], WITHHELD)
        self.assertTrue(self.seen["pa ready after ACCEPT"], "redispatched after ACCEPT")
        decision, acc, _ = self.last
        self.assertIn(acc["id"], decision.admitted, decision)
        self.assertEqual(self.seen["after"], OFFERED)

    def test_after_a_rejection_withheld_until_the_reader_reads(self) -> None:
        self.build_rejected()
        self.assertFalse(self.seen["pa ready after REJECT"])
        decision, acc, _ = self.cited_reject
        self.assertEqual(dict(decision.refused).get(acc["id"]), ("CONFORMANCE_RESULT",))
        self.assertEqual(self.seen["withheld"], WITHHELD)
        self.assertTrue(self.seen["pa ready once readable"], "ready once the reader reads")
        decision, acc, _ = self.last
        self.assertIn(acc["id"], decision.admitted, decision)
        self.assertEqual(self.seen["after"], OFFERED)

    def test_the_control_reader_published_first(self) -> None:
        self.build_control()
        decision, _, _ = self.last
        self.assertEqual(decision.refused, (), decision)
        self.assertEqual(self.seen["after"], OFFERED)


MIGRATE_NONE = {**ITEM_SLOTS, "pem_activation": NONE}


class TransitionBuild(Foreign):
    """A ``MIGRATE`` item (so its brief carries the memory section) issued by the Dispatcher in one reader state, its
    result evaluated in the other. No ``test_`` method."""

    BLOCK = block("MIGRATE")

    def submit_after(self):
        self.result, _ = self.submission(self.task, slots=MIGRATE_NONE)
        self.decision = self.admit(self.signed(self.task, [self.result]))
        return self

    def build_unreadable_then_readable(self):
        self.task, self.brief = self.dispatch(self.item)
        self.publish()
        return self.submit_after()

    def build_readable_then_unreadable(self):
        self.publish()
        self.task, self.brief = self.dispatch(self.item)
        self.move_root(GARBAGE)
        return self.submit_after()


class ReaderTransitions(TransitionBuild):
    """A10-R1 (A10 §10, register: "(g) makes the evaluated state's reader state count and the brief state the
    issue-time one"), both transitions between the Dispatcher's issue and Admission (§16.11 (g); l3d
    ``ReaderTransitions`` with the issued brief)."""

    def test_unreadable_at_issue_readable_at_admission(self) -> None:
        self.build_unreadable_then_readable()
        self.assertIn("Reader state: UNREADABLE (NO_ACCEPTED_PUBLICATION)", section(self.brief, MEMORY_SECTION))
        self.assertIn(self.result["id"], self.decision.admitted)
        c = self.w().conformance(self.result["id"])
        self.assertIsNone(c.uncertainty, "the evaluated state reads: no uncertainty")
        self.assertIn(T4_ACTIVATION, hits(self.w(), self.result["id"]))
        self.assert_opened(self.task, self.brief)  # the brief stays the issue-time one

    def test_readable_at_issue_unreadable_at_admission(self) -> None:
        self.build_readable_then_unreadable()
        self.assertIn("Reader state: READABLE", section(self.brief, MEMORY_SECTION))
        self.assertIn(self.result["id"], self.decision.admitted)
        c = self.w().conformance(self.result["id"])
        self.assertEqual((c.route, c.uncertainty, c.clean), (1, (self.item.id, "UNPARSEABLE"), True))
        self.assert_opened(self.task, self.brief)


class RouteTwoBuild(Foreign):
    """A reviewer's records-only result stating the uncertainty (route 2, R27): its passing ``REVIEW`` of ``X`` refused,
    ``REVIEW(X)`` waiting on the human's ``pem.unavailable`` attention; then each continuation. No ``test_``
    method."""

    SLOTS = {**REVIEWER_SLOTS, "closeout_learning": NONE}

    def build_route_two(self):
        _, self.x = self.submitted(ITEM_SLOTS)
        self.review_o = self.review_obligation(self.x)
        self.first_task, _ = self.dispatch(self.review_o)
        self.first = self.reviewer(self.first_task)
        self.a = self.attention(self.review_o.id)
        self.seen = {"ready before an answer": self.review_o.id in self.ready_ids()}
        return self

    def reviewer(self, task, slots=None, basis=()):
        # SD-244, revision 11 row 3: this R27 continuation must pass the work minimum
        # before testing uncertainty/citations; the task result still reads only its own citations.
        bound = self.bind(self.verdict(self.x, basis=self.review_basis(self.x) + list(basis)), task)
        own = self.bind(record("TASK_RESULT", target={"task": task.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots or self.SLOTS)}, basis=list(basis)), task)
        decision = self.admit(self.signed(task, [bound, own]))
        self.finish(task)
        return decision, bound, own

    def answered(self) -> bool:
        return self.w().answer(self.review_o) is not None

    def build_accepted(self):
        self.build_route_two()
        accept, _ = self.decide(self.a.id)
        self.seen["ready after ACCEPT"] = self.review_o.id in self.ready_ids()
        task, _ = self.dispatch(self.review_o)
        self.last = self.reviewer(task, basis=[standing(accept["id"])])
        return self

    def build_rejected(self):
        self.build_route_two()
        self.decide(self.a.id, "REJECT")
        self.seen["ready after REJECT"] = self.review_o.id in self.ready_ids()
        self.publish()
        self.seen["ready once readable"] = self.review_o.id in self.ready_ids()
        task, _ = self.dispatch(self.review_o)
        self.last = self.reviewer(task, slots=REVIEWER_SLOTS)
        return self

    def build_recovered(self):
        self.build_route_two()
        self.publish()
        self.seen["ready once readable"] = self.review_o.id in self.ready_ids()
        self.late = self.decide(self.a.id)
        return self

    def build_cause_change(self):
        self.build_route_two()
        accept, _ = self.decide(self.a.id)  # NO_ACCEPTED_PUBLICATION
        task, _ = self.dispatch(self.review_o)
        self.publish()
        self.move_root(GARBAGE)  # UNPARSEABLE now, before the redispatched task's result
        self.last = self.reviewer(task, basis=[standing(accept["id"])])
        self.b = self.attention(self.review_o.id)
        self.seen["ready after the change"] = self.review_o.id in self.ready_ids()
        return self


class Redispatch(RouteTwoBuild):
    """A10-R1's redispatch, acceptance, rejection, recovery and cause change through the Dispatcher (§16.11 (g)(2):
    "not dispatched again until the human decides or the reader is ``READABLE``"; "After a rejection, the obligation
    waits for a readable reader"; the acceptance "keyed on the obligation and cause, so a re-dispatch reuses it";
    ``waiting_route``, ``human_acceptance_same_cause_same_obligation``, ``no_decision_ready_once_readable``,
    cases_gl_pem:424-440, :686)."""

    def assert_first(self) -> None:
        decision, bound, _ = self.first
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertFalse(self.seen["ready before an answer"])

    def test_accept_then_redispatched(self) -> None:
        self.build_accepted()
        self.assert_first()
        self.assertTrue(self.seen["ready after ACCEPT"])
        decision, bound, own = self.last
        self.assertEqual(set(decision.admitted), {bound["id"], own["id"]}, decision)
        self.assertTrue(self.answered())

    def test_reject_then_the_reader(self) -> None:
        self.build_rejected()
        self.assert_first()
        self.assertFalse(self.seen["ready after REJECT"], "waits for a readable reader")
        self.assertTrue(self.seen["ready once readable"])
        decision, bound, _ = self.last
        self.assertIn(bound["id"], decision.admitted, decision)
        self.assertTrue(self.answered())

    def test_recovery_before_a_human_decision(self) -> None:
        self.build_recovered()
        self.assert_first()
        self.assertTrue(self.seen["ready once readable"], "ready once the reader reads, no decision needed")
        rec, d = self.late
        self.assertEqual(dict(d.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED",), "nothing left to answer")

    def test_a_change_of_cause(self) -> None:
        self.build_cause_change()
        self.assert_first()
        decision, bound, own = self.last
        self.assertEqual(self.w().conformance(own["id"]).uncertainty, (self.review_o.id, "UNPARSEABLE"))
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",), "another cause's")
        self.assertNotEqual(self.b.id, self.a.id)
        self.assertEqual(self.b.params, {"cause": "UNPARSEABLE"}, "a new attention keyed on the new cause")
        self.assertFalse(self.seen["ready after the change"])


class C7Build(PrincipalF):
    """C33 case B on harness F (l7f ``CaseB``): the principal's ``AMEND`` with a candidate whose result states the
    uncertainty, records-only, then a standing human ``ACCEPT``; then the next requests, each permissive record cited
    or not, and the one citing both, integrated through the real publisher. No ``test_`` method."""

    UNCITED = ("the result alone", "the decision alone", "neither")

    def build_c7(self):
        self.o = self.coordinate()
        req, result, amend, x, cand, issued = self.principal(self.o, slots=UNCERTAIN)
        self.first = (self.put(req), result, amend)
        self.accept, self.accepted = self.decide(self.attention(self.o.id).id)
        cite = [standing(self.accept["id"])]
        self.uncited = {}
        for name, basis, decision_basis in zip(self.UNCITED, (cite, (), ()), ((), cite, ())):
            req, result, amend, *_ = self.principal(self.o, files=self.amended(f"Uncited: {name}."),
                                                    slots=UNCERTAIN, basis=basis, decision_basis=decision_basis)
            self.uncited[name] = (self.put(req), result, amend, self.entries()[-1].position)
        req, result, amend, self.x, *_ = self.principal(self.o, files=self.amended("Cited."), slots=UNCERTAIN,
                                                        basis=cite, decision_basis=cite)
        self.cited = self.put(req)
        return self


class C7Citation(C7Build):
    """A10-R3 ("the standing dependency must reach each permissive record relying on the human exception"; plan
    :1079 "each permissive record carries its own such entry ... A result's citation alone admits nothing") and C7's
    standing citation (SD-155, plan C7 (a)) on a route-2 result with a candidate, through the real Admission and
    publisher: each uncited permissive record is refused ``CONFORMANCE_RESULT`` and nothing integrates; both cited,
    the candidate integrates in one entry (I12)."""

    def records_only(self, decision, result, amend, position) -> None:
        """L7f's ``assert_records_only`` read at ``position`` of the written ledger (R121's second step, R31, R128)."""

        section_ = self.entries()[position].entry["admission"]
        self.assertEqual(decision.decision, "ACCEPT", decision)
        self.assertEqual((section_["integrates"], section_["admitted_commit"]), (None, section_["base_commit"]))
        self.assertIn(result["id"], decision.admitted)
        refusal = next(r for r in section_["refused"] if r["record_id"] == amend["id"])
        self.assertEqual((refusal["reasons"], refusal.get("object")), (["CONFORMANCE_RESULT"], amend["id"]))

    def test_each_permissive_record_cites(self) -> None:
        self.build_c7()
        self.assertEqual(self.accepted.refused, ())
        for name in self.UNCITED:
            with self.subTest(name):
                self.records_only(*self.uncited[name])
        self.assertEqual((self.cited.decision, self.cited.refused), ("ACCEPT", ()), self.cited)
        self.assertEqual(self.entries()[self.cited.position].entry["admission"]["integrates"], self.x)
        self.assertEqual(set(self.state().integrated.values()), {self.cited.position}, "only the cited one")


#: Build-entry check 2's fixture: a second item, ``plan.work.two`` writing ``notes``, governed by ``records`` (so its
#: readiness waits on ``records``' validity, ``items.py:1486-1489``), in the same accepted plan.
TWO_UNITS = ('[[unit]]\nid = "plan.work.two"\npart_of = "plan.work"\nsubject = false\n'
             'scope = [{ file = "plans/work.md", heading = ["Item two"] }]\n'
             '[[unit]]\nid = "notes"\nkind = "EVIDENCE_RECORD"\nscope = [{ path = "notes.md" }]\n')
TWO_TEXT = ("\n## Item two\n\nA dependent item.\n\n### o1\n\nThe notes are written.\n\n### o2\n\nThey are reviewed.\n\n"
            "```ssds-item\n" + block(item="two", write="notes.md", extra_item='governing = ["records@sha256:'
                                     + "0" * 64 + '"]').replace('ref = "#item"', 'ref = "#item-two"') + "```\n")


class SubjectBuild(Displayed):
    """#21's subject variant (L9d-R8, build-entry check 2): ``records`` integrated by the item's implementer (a known
    author), the D4 ``acceptors`` admitting agents (``[domains.D4] acceptors = ["class:AGENT"]``,
    ``workflow.py:1925-1926``), so its ``ACCEPT`` is ready for ``agent:fresh-reviewer``; a dependent item governed by
    ``records``; then the acceptance's tasks. No ``test_`` method."""

    EXTRA_UNITS = MemoryLedger.EXTRA_UNITS + TWO_UNITS
    EXTRA_FILES = {**MemoryLedger.EXTRA_FILES, "notes.md": "# Notes\n"}

    def extra_policy(self) -> str:
        return super().extra_policy() + '[domains.D4]\nacceptors = ["class:AGENT"]\n'

    def setUp(self) -> None:
        from . import test_gate_lift_l3c as l3c

        plain = l3c.plan_text
        with mock.patch.object(l3c, "plan_text", lambda b: plain(b) + TWO_TEXT):
            super().setUp()

    def accept_plan(self) -> dict:
        s = self.derive().s
        acceptance = self.plan_acceptance(items=[{"unit": u, "rev": s.view.rev(u)}
                                                 for u in ("plan.work.item", "plan.work.two")])
        decision = self.by_human(acceptance)
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        return acceptance

    def item_obligation(self):
        return self.w().items.by_id("plan.work", "work").obligation

    def two(self):
        return self.w().items.by_id("plan.work", "two")

    def build_subject(self, published: bool = False):
        if published:
            self.publish()
        result, x = self.submitted(ITEM_SLOTS)
        self.integration = self.review_and_integrate(result, x)
        rev = self.derive().s.view.rev("records")
        (self.o,) = [o for o in self.w().obligations if o.kind == "ACCEPT" and o.target.get("subject") == "records"
                     and o.target["rev"] == rev]
        self.seen = {"eligible": self.w().eligible_judges(self.o), "two waits": self.two().readiness().waiting_on}
        return self

    def answer(self, slots=None, basis=(), dispatched: bool = True):
        task = self.dispatch(self.o)[0] if dispatched else self.issue_for(self.o)
        t = self.o.target
        acc = self.bind(record("ACCEPTANCE", target=dict(t), outcome="PASS",
                               basis=[content("records", t["rev"]), *basis]), task)
        res = self.bind(record("TASK_RESULT", target={"task": task.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots or {**REVIEWER_SLOTS, "closeout_learning": NONE})},
                               basis=list(basis)), task)
        decision = self.admit(self.signed(task, [acc, res]))
        self.finish(task)
        return decision, acc, res

    def dependent_ready(self) -> bool:
        two = self.two()
        return two.readiness().state == "READY" and two.obligation.id in self.ready_ids()

    def build_accepted(self):
        self.build_subject()
        self.first = self.answer()
        self.a = self.attention(self.o.id)
        self.seen.update({"shown": self.shown(self.a, self.o), "o ready": self.o.id in self.ready_ids(),
                          "dependent ready": self.dependent_ready()})
        accept, _ = self.decide(self.a.id)
        self.seen["o ready after ACCEPT"] = self.o.id in self.ready_ids()
        self.last = self.answer(basis=[standing(accept["id"])])
        self.seen["dependent ready after"] = self.dependent_ready()
        return self

    def build_rejected(self):
        self.build_subject()
        self.first = self.answer()
        reject, _ = self.decide(self.attention(self.o.id).id, "REJECT")
        self.cited_reject = self.answer(basis=[standing(reject["id"])], dispatched=False)
        self.seen["dependent ready"] = self.dependent_ready()
        self.publish()
        self.seen["o ready once readable"] = self.o.id in self.ready_ids()
        self.last = self.answer(slots=REVIEWER_SLOTS)
        self.seen["dependent ready after"] = self.dependent_ready()
        return self

    def build_control(self):
        self.build_subject(published=True)
        self.last = self.answer(slots=REVIEWER_SLOTS)
        self.seen["dependent ready after"] = self.dependent_ready()
        return self


class SubjectVariant(SubjectBuild):
    """A10 §7 #21, subject ``ACCEPTANCE`` variant with dependents' readiness (L9d-R8: the existing
    ``test_gate_lift_l3d.SubjectAcceptance`` cannot show it, its ``ACCEPT`` lacking a judge at set-up)."""

    def assert_check_two(self) -> None:
        self.assertEqual((self.integration.decision, self.integration.reasons), ("ACCEPT", ()), self.integration)
        self.assertIn("agent:fresh-reviewer", self.seen["eligible"], "check 2: an agent may accept")
        self.assertIn("governing unit records is not valid", self.seen["two waits"], "check 2: it waits")

    def test_withheld_until_an_acceptance_then_cited(self) -> None:
        self.build_accepted()
        self.assert_check_two()
        decision, acc, res = self.first
        self.assertEqual(dict(decision.refused).get(acc["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(res["id"], decision.admitted)
        self.assert_shown(self.seen["shown"])
        self.assertFalse(self.seen["o ready"])
        self.assertFalse(self.seen["dependent ready"], "the dependent task is not ready")
        self.assertTrue(self.seen["o ready after ACCEPT"])
        decision, acc, _ = self.last
        self.assertIn(acc["id"], decision.admitted, decision)
        self.assertTrue(self.seen["dependent ready after"], "the cited acceptance acts: the dependent task is ready")

    def test_after_a_rejection_withheld_until_the_reader_reads(self) -> None:
        self.build_rejected()
        self.assert_check_two()
        decision, acc, _ = self.cited_reject
        self.assertEqual(dict(decision.refused).get(acc["id"]), ("CONFORMANCE_RESULT",))
        self.assertFalse(self.seen["dependent ready"])
        self.assertTrue(self.seen["o ready once readable"])
        decision, acc, _ = self.last
        self.assertIn(acc["id"], decision.admitted, decision)
        self.assertTrue(self.seen["dependent ready after"])

    def test_the_control_reader_published_first(self) -> None:
        self.build_control()
        self.assert_check_two()
        decision, _, _ = self.last
        self.assertEqual(decision.refused, (), decision)
        self.assertTrue(self.seen["dependent ready after"])


# =====================================================================================================================
# T17: #12, #18 and #13


class CloseoutBuild(Foreign):
    """A ``REPAIR`` item (it owes ``closeout_learning``, §16.11 (h)), its memory published, its task issued by the
    Dispatcher, its result answering ``closeout_learning`` with ``ANSWER``; for ``UPDATE_PROPOSED``, the derived
    decision dispatched to the principal and answered with ``DECLINE``. No ``test_`` method."""

    BLOCK = block("REPAIR")
    ANSWER = PROPOSED

    def snapshot(self) -> tuple:
        """What "writes nothing" reads (§16.11 (h)): the root's blob at the head, the accepted publication and the
        integrations."""

        s = self.derive().s
        return git(self.product, "rev-parse", f"{self.head()}:{ROOT_PATH}"), s.pem.facts.publication, s.integrated

    def build_closeout(self):
        self.publish()
        self.seen = {"before": self.snapshot()}
        task, _ = self.dispatch(self.item)
        self.result, _ = self.submission(task, slots={**ITEM_SLOTS, "closeout_learning": self.ANSWER})
        self.decision = self.admit(self.signed(task, [self.result]))
        self.seen["proposals"] = self.proposals()
        self.seen["after the result"] = self.snapshot()
        if self.ANSWER is PROPOSED and self.seen["proposals"]:
            (o,) = self.seen["proposals"]
            self.seen["offered"] = o.id in self.ready_ids()
            principal, _ = self.dispatch(o)
            res = self.bind(record("TASK_RESULT", target={"task": principal.envelope["task_id"]}, outcome="COMPLETE",
                                   fields={"slots": dict(CLAIMS)}), principal)
            decline = self.bind(record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="DECLINE",
                                       fields={"tasks": []}), principal)
            self.answer = self.admit(self.signed(principal, [res, decline]))
        return self

    def proposals(self) -> list:
        return [o for o in self.w().obligations if o.kind == "COORDINATE" and o.target.get("pem") == "update_proposed"]

    def assert_nothing_written(self, snapshot) -> None:
        self.assertEqual(snapshot, self.seen["before"], "no answer writes, admits or promotes memory")
        self.assertEqual(snapshot[2], {})


class UpdateProposed(CloseoutBuild):
    """A10 §7 #12: "``UPDATE_PROPOSED`` derives a principal decision and writes nothing", through the principal
    (``update_proposed_derives_a_decision_and_writes_nothing``, cases_gl_pem:451: kind ``COORDINATE``, key
    ``(pem_update_proposed, result)``, holder the principal, outcomes ``AMEND``/``DECLINE``, nothing written)."""

    def test_a_principal_decision_answered_by_the_principal(self) -> None:
        self.build_closeout()
        self.assertIn(self.result["id"], self.decision.admitted, self.decision)
        self.assertEqual(hits(self.w(), self.result["id"]), set())
        (o,) = self.seen["proposals"]
        self.assertEqual((o.holder, o.target), ("PRINCIPAL", {"pem": "update_proposed", "result": self.result["id"]}))
        self.assert_nothing_written(self.seen["after the result"])
        self.assertTrue(self.seen["offered"], "dispatched to the principal")
        self.assertEqual((self.answer.decision, self.answer.refused), ("ACCEPT", ()), self.answer)
        self.assertEqual(self.proposals(), [], "answered")
        self.assert_nothing_written(self.snapshot())


class NotMaterialBuild(CloseoutBuild):
    ANSWER = NOT_MATERIAL


class NotMaterial(NotMaterialBuild):
    """#12: "``REPAIR`` with ``NOT_MATERIAL`` derives nothing"."""

    def test_derives_nothing(self) -> None:
        self.build_closeout()
        self.assertIn(self.result["id"], self.decision.admitted, self.decision)
        self.assertEqual(self.seen["proposals"], [])
        self.assert_nothing_written(self.snapshot())


class MigrationAloneBuild(CloseoutBuild):
    """A ``MIGRATE`` item with ``change_intent = ["migration"]`` whose result gives an ``UPDATE_PROPOSED`` it does not
    owe. No ``test_`` method."""

    BLOCK = block("MIGRATE", 'change_intent = ["migration"]')

    def build_migration_alone(self):
        self.publish()
        self.seen = {"required": self.w().items.of(self.item.id).required_slots}
        task, _ = self.dispatch(self.item)
        self.result, _ = self.submission(task, slots={**ITEM_SLOTS, "pem_activation": activation(("migration", False)),
                                                      "closeout_learning": PROPOSED})
        self.decision = self.admit(self.signed(task, [self.result]))
        return self


class MigrationAlone(MigrationAloneBuild):
    """#12: "``migration`` alone owes no ``closeout_learning``" (``closeout_owed_classes``, cases_gl_pem:441,
    ``(True, True, False, False)``'s third element; ``plans.py:413``); an ``UPDATE_PROPOSED`` given anyway derives no
    decision (S-10 item 10: only the results that owe it)."""

    def test_owes_none_and_derives_none(self) -> None:
        self.build_migration_alone()
        self.assertNotIn("closeout_learning", self.seen["required"])
        self.assertIn(self.result["id"], self.decision.admitted)
        self.assertNotIn("closeout_learning", self.w().conformance(self.result["id"]).memory_slots)
        self.assertEqual(self.proposals(), [])


class AmendBuild(PrincipalF):
    """#18 through L7f's path: the principal's ``AMEND`` with its plan change, integrated in one request (I12),
    rewriting only the item's contract. No ``test_`` method."""

    def build_amend(self, extra: str):
        self.publish()
        o = self.coordinate()
        self.accepted_rev = self.state().view.rev("plan.work.item")
        self.before_slots = set(self.wf().items.of(self.item.id).required_slots)
        req, *_ = self.principal(o, files={"plans/work.md": test_lint.plan_text(block(extra=extra))})
        self.decision = self.put(req)
        self.integrates = self.section()["integrates"]
        self.amendment_class = self.state().plans.amendment_class("plan.work.item", self.accepted_rev)
        return self

    def build_terms(self):
        return self.build_amend('memory = { terms = ["frozen profile"] }')

    def build_bind(self):
        return self.build_amend('memory = { bind = ["FF-001"] }')

    def build_intent(self):
        return self.build_amend('change_intent = ["rework"]')


class MemoryAmendment(AmendBuild):
    """A10 §7 #18: "Adding a term to ``memory.terms`` ... is classified R2; adding a ``memory.bind`` entry or a
    ``change_intent`` value is R1 and removes no required candidate or slot" (``terms_change_r2_bind_and_intent_r1``,
    cases_gl_pem:250; §13.4 as A10 amends it). R2 leaves the item uncovered until a new plan acceptance; R1 keeps it
    issuable (§11.4, §13.4)."""

    def assert_integrated(self, expected: str) -> None:
        self.assertEqual((self.decision.decision, self.decision.reasons), ("ACCEPT", ()), self.decision)
        self.assertIsNotNone(self.integrates)
        self.assertEqual(self.amendment_class, expected)

    def test_a_terms_change_is_r2(self) -> None:
        self.build_terms()
        self.assert_integrated("R2")
        w = self.wf()
        self.assertFalse(w.issuable("plan.work.item"))
        self.assertEqual([o.kind for o in w.obligations if o.kind == "PLAN_ACCEPT"], ["PLAN_ACCEPT"])

    def check_r1(self) -> None:
        self.assert_integrated("R1")
        w = self.wf()
        self.assertTrue(w.issuable("plan.work.item"))
        self.assertEqual([o for o in w.obligations if o.kind == "PLAN_ACCEPT"], [])
        (item,) = w.items.all
        self.assertTrue(self.before_slots <= set(item.required_slots), "no required slot removed")

    def test_a_bind_entry_is_r1(self) -> None:
        self.build_bind()
        self.check_r1()
        (item,) = self.wf().items.all
        self.assertEqual(self.wf().briefing.memory(item.obligation).candidates.ids, ("FF-001",),
                         "it adds a bound candidate, removing none")

    def test_a_change_intent_is_r1(self) -> None:
        self.build_intent()
        self.check_r1()


HEADING_SENTINEL = "Lesson heading sentinel 7f3e"
BODY_SENTINEL = "Lesson body sentinel 9c1d: never repeat a frozen profile."
LESSON_ROOT = memory(family("FF-001", heading=f"FF-001 — {HEADING_SENTINEL}") + BODY_SENTINEL + "\n\n")


class LessonBuild(Foreign):
    """A root whose entry carries lesson text (its heading and a prose paragraph), an item bound to the entry and
    matching its tag, the reader published, the item issued by the Dispatcher, its result carrying a HAS, and its
    review. No ``test_`` method."""

    EXTRA_FILES = {ROOT_PATH: LESSON_ROOT}
    BLOCK = block("MIGRATE", 'memory = { bind = ["FF-001"], terms = ["frozen profile"] }')

    def build_lessons(self):
        self.publish()
        self.task, self.brief = self.dispatch(self.item)
        facts = self.derive().s.pem.facts
        self.result, x = self.submission(self.task, slots={**ITEM_SLOTS,
                                                           "pem_activation": activation(("migration", True)),
                                                           "historical_applicability": has(facts, "FF-001")})
        self.assertIn(self.result["id"], self.admit(self.signed(self.task, [self.result])).admitted)
        req, bound, _ = self.reviewer_request(x, self.verdict(x))
        self.assertIn(bound["id"], self.admit(req).admitted)
        return self


class NoLessonText(LessonBuild):
    """A10 §7 #13's first clause: "No ledger record, brief section or derived-index entry contains lesson text"
    (§16.11 (i): "never copies lesson text into a record or brief beyond entry identities, digests, enumerations and
    content references"; ``no_lesson_text_in_records_or_briefs``, cases_gl_pem:242), read at the production consumers:
    every admitted entry's bytes and stored objects, the brief ``brief_for`` issued and ``open_task`` reproduces, and
    ``Session.ask("memory", ...)``'s answers."""

    def test_nowhere(self) -> None:
        task = self.build_lessons().task
        self.assertIn(BODY_SENTINEL, (self.product / ROOT_PATH).read_text(), "the control: the memory holds it")
        texts = {"brief": self.brief.decode(), "open(task)": json.dumps(self.opened(task))}
        for i, e in enumerate(self.entries()):
            texts[f"entry {i}"] = json.dumps(e.entry, sort_keys=True)
            for oid, data in e.objects.items():
                texts[f"entry {i} object {oid}"] = data.decode("utf-8", "replace")
        session = self.session()
        for x in (self.item.id, "pem", "records"):
            texts[f"ask memory {x}"] = json.dumps(session.ask("memory", x))
        self.assertIn('"FF-001"', texts[f"ask memory {self.item.id}"], "the entry is named by its identity")
        for name, text in texts.items():
            with self.subTest(name):
                for sentinel in (HEADING_SENTINEL, BODY_SENTINEL, "never repeat"):
                    self.assertNotIn(sentinel, text)


class RequestSet(Foreign):
    """L9d-R7's request set on harness F: the human ``PLAN_ACCEPTANCE``, the ``LEGACY_ACCEPTANCE`` publication, the
    item results, the reviewer's ``REVIEW`` ``NO_PASS`` and ``PASS``, the principal's ``AMEND`` with ``CLAIMS`` and
    its candidate, and the integrating request; the reader ``READABLE`` or, the root then broken by an absorption,
    ``UNREADABLE``. Every decision is recorded as (label, decision, reasons, refused codes, admitted count). No
    ``test_`` method; ``runTest`` lets ``scenario`` build it outside a test run."""

    READABLE = True

    def runTest(self) -> None:  # pragma: no cover - driven by ``scenario``
        pass

    def record_decision(self, label: str, decision) -> None:
        self.decisions.append((label, decision.decision, tuple(sorted(decision.reasons)),
                               tuple(sorted(c for _, why in decision.refused for c in why)), len(decision.admitted)))

    def accept_plan(self) -> dict:
        self.decisions = []
        acceptance = self.plan_acceptance()
        self.record_decision("PLAN_ACCEPTANCE", self.by_human(acceptance))
        return acceptance

    def publish(self):
        from ssds.ledger.read import with_id as _with_id  # noqa: F401  (the publication is MemoryLedger's)

        s = self.derive().s
        triple = dict(zip(("subject", "scope_id", "rev"), s.subject_triple("pem")))
        rec = record("LEGACY_ACCEPTANCE", target=triple, outcome="IMPORTED", actor=self.human(),
                     fields={"legacy": ["PROTOCOL-RELEASE-STATE.yaml"]})
        self.record_decision("LEGACY_ACCEPTANCE", self.by_human(rec))

    def build_requests(self) -> list:
        from .test_gate_lift_l3d import FINDING_OUT

        self.publish()
        if not self.READABLE:
            self.move_root(GARBAGE)
        task = self.issue_for(self.item)
        r1, x1 = self.submission(task, files={"records.md": "# Records\nFirst.\n"})
        self.record_decision("item result 1", self.admit(self.signed(task, [r1])))
        req, _, _ = self.reviewer_request(x1, self.verdict(x1, "NO_PASS"),
                                          slots={"claims": [{"claim": REF}], "findings": FINDING_OUT})
        self.record_decision("REVIEW NO_PASS", self.admit(req))
        coordinate = [o for o in self.w().obligations if o.kind == "COORDINATE" and o.holder == "PRINCIPAL"]
        self.assertEqual(len(coordinate), 1, coordinate)
        p = Principal.principal  # L7f's request: the result with its candidate, the AMEND and ``candidates``
        self.compose_principal()
        req, *_ = p(self, coordinate[0], files=Principal.budget(self, 2), slots=CLAIMS)
        self.record_decision("AMEND with CLAIMS", self.composed().admit(req))
        item = self.w().items.of(self.item.id)
        task = self.issue_for(item.obligation)
        r2, x2 = self.on_head(task, {"records.md": "# Records\nSecond.\n"})
        self.record_decision("item result 2", self.admit(self.signed(task, [r2])))
        admission = self.composed()
        req, _, _ = self.reviewer_request(x2, self.verdict(x2, basis=self.judged(x2)))
        self.record_decision("REVIEW PASS", admission.admit(req))
        self.record_decision("integrating request", self.integrate(r2, admission))
        return self.decisions

    def on_head(self, issued, files: dict) -> tuple[dict, str]:
        """The item's result submitting a candidate made on the head the integrated ``AMEND`` left (L7f's
        ``candidate_on``), bound to its envelope."""

        from ssds.ledger.read import transformation_id

        head = self.head()
        cand = self.candidate_on(head, files)
        x = transformation_id(head, cand)
        rec = record("TASK_RESULT", target={"task": issued.envelope["task_id"], "candidate": cand, "base": head,
                                            "transformation": x},
                     outcome="COMPLETE", frame={"transformation": x}, fields={"slots": dict(ITEM_SLOTS)})
        return self.bind(rec, issued), x

    def compose_principal(self) -> None:
        for name in ("candidate_on", "text"):
            setattr(self, name, getattr(Principal, name).__get__(self))


def ledger_decisions(case) -> list:
    """Every Admission decision the ledger records, in order: (decision, reasons, refused codes, integrates)."""

    out = []
    for e in case.entries():
        if e.entry["entry_kind"] == "ADMISSION":
            section_ = e.entry["admission"]
            out.append((section_["decision"], tuple(section_["reasons"]),
                        tuple(sorted(c for r in section_["refused"] for c in r["reasons"])),
                        section_["integrates"] is not None))
    return out


class LocalRequestSet(LocalMemoryScenarios, LocalMemory):
    """L9d-R7's request set on harness L (slice 5's ``LocalMemory``: this repository declared, the root local and
    published): its set-up's human ``LEGACY_ACCEPTANCE``, owner ``ACCEPTANCE``s and ``PLAN_ACCEPTANCE``; then, the
    root broken by a foreign push when not ``READABLE``, the AUTHOR item's result, the human's ``REVIEW`` ``PASS`` and
    the integrating request through the real publisher. No ``test_`` method; ``runTest`` lets ``scenario`` build it
    outside a test run."""

    READABLE = True

    def runTest(self) -> None:  # pragma: no cover - driven by ``scenario``
        pass

    def build_requests(self) -> list:
        if not self.READABLE:
            self.push({ROOT_PATH: GARBAGE})
        self.prepare_candidate("item", {"design.md": "# Design\n\nChanged by the item.\n"})
        self.review()
        self.integrate_x()
        return ledger_decisions(self)


def scenario(readable: bool, removed: bool, harness: type = None) -> tuple[list, list]:
    """The request set's decisions on a fresh fixture of ``harness`` (F's ``RequestSet`` by default), with every memory
    template removed or not (the test-time library variant of ``test_gate_lift_l3d.Unchanged``:
    ``legality.memory_refusals`` and ``conformance.MEMORY_LEVEL`` patched away): (the labelled decisions F records,
    or ``[]``; every decision the ledger records)."""

    case = type("Run", (harness or RequestSet,), {"READABLE": readable})()
    patches = (mock.patch("ssds.admission.legality.memory_refusals", return_value=set()),
               mock.patch("ssds.derivation.conformance.MEMORY_LEVEL", ())) if removed else ()
    try:
        for p in patches:
            p.start()
        case.setUp()
        try:
            labelled = case.build_requests()
        except (AssertionError, ValueError) as exc:  # a run that cannot take its next step differs at that step
            labelled = [*getattr(case, "decisions", []), ("stopped", type(exc).__name__)]
        return (labelled if harness is None else []), ledger_decisions(case) + (
            [labelled[-1]] if labelled and labelled[-1][0] == "stopped" else [])
    finally:
        for p in patches:
            p.stop()
        case.doCleanups()


class MemoryChecksRemoved(unittest.TestCase):
    """A10 §7 #13's second clause, "removing every memory template leaves every non-memory admission decision
    unchanged", over L9d-R7's live request set on harnesses F and L, with the reader ``READABLE`` and ``UNREADABLE``,
    so the memory templates are live (the existing ``test_gate_lift_l3d.Unchanged`` ran where they are inert, L9d-R7's
    finding). None of these requests owes or carries a memory slot, so no refusal here is a memory template's, and
    every decision must be equal across the four runs of a harness: with the templates and without, in either reader
    state."""

    def runs(self, harness=None) -> dict:
        return {(readable, removed): scenario(readable, removed, harness) for readable in (True, False)
                for removed in (False, True)}

    def test_on_harness_f(self) -> None:
        runs = self.runs()
        labelled, recorded = runs[(True, False)]
        self.assertEqual([d[0] for d in labelled], ["PLAN_ACCEPTANCE", "LEGACY_ACCEPTANCE", "item result 1",
                                                    "REVIEW NO_PASS", "AMEND with CLAIMS", "item result 2",
                                                    "REVIEW PASS", "integrating request"])
        self.assertTrue(all(d[1] == "ACCEPT" for d in labelled), labelled)
        for key, run in runs.items():
            with self.subTest(readable=key[0], removed=key[1]):
                self.assertEqual(run, (labelled, recorded))

    def test_on_harness_l(self) -> None:
        runs = self.runs(LocalRequestSet)
        _, recorded = runs[(True, False)]
        self.assertTrue(all(d[0] == "ACCEPT" for d in recorded), recorded)
        self.assertEqual(sum(d[3] for d in recorded), 1, "one integration")
        for key, run in runs.items():
            with self.subTest(readable=key[0], removed=key[1]):
                self.assertEqual(run, ([], recorded))


# =====================================================================================================================
# Slice 7's builders (L9d-R15, N8)


def _builder(name: str, base: type, **attrs) -> type:
    """A configured builder: ``base`` with class attributes, and no ``test_`` method."""

    return type(name, (base,), {"__module__": __name__, **attrs})


_OCCASIONS = (("no occasion", NoOccasionBuild), ("migration", MigrationBuild), ("optimization", OptimizationBuild),
              ("mature tag", MatureTagBuild))

#: Every ledger this slice's tests check, for slice 7's replay (L9d-R17): (name, builder class, build method, its
#: keyword arguments). Each build method writes the whole ledger its test asserts on (every submission, integration
#: through the real publisher and redispatch) and returns the fixture with that ledger written; each test calls it,
#: then asserts. Slice 7 mixes a builder into its own test case, runs ``setUp`` and the build method, and replays the
#: ledger the fixture's ``home`` holds; no builder carries a ``test_`` method (N8). ``RequestSet`` and
#: ``LocalRequestSet`` (#13's request sets) are built the same way by ``build_requests``, and ``scenario`` runs them
#: with the memory templates removed.
BUILDERS = (
    *((f"#1 {name}, issued", cls, "build_occasion", {}) for name, cls in _OCCASIONS),
    *((f"#1 {name}, {how}", cls, f"build_{how}", {}) for name, cls in _OCCASIONS
      for how in ("missing", "once", "twice")),
    ("#2 all false", MigrationBuild, "build_all_false", {}),
    ("#1 recurrence", RecurrenceBuild, "build_answers", {}),
    ("#2 without HAS", BindBuild, "build_without_has", {}),
    ("#2 with HAS", BindBuild, "build_with_has", {}),
    ("T15 empty project state", BindBuild, "build_empty_project_state", {}),
    ("#3 missing disposition", CoverageBuild, "build_missing_disposition", {}),
    ("#3 all dispositioned", CoverageBuild, "build_all_dispositioned", {}),
    ("#3 recomputed", CoverageBuild, "build_recomputed", {}),
    ("#4 revert, missing", RevertBuild, "build_revert_missing", {}),
    ("#4 revert, integrated", RevertBuild, "build_revert_integrated", {}),
    ("#4 partial, integrated", RevertBuild, "build_partial_integrated", {}),
    ("#9 readable", NineReadableBuild, "build_nine", {}),
    ("#9 owed slot, readable", RecurrenceBuild, "build_unavailable_answer", {}),
    ("#9 owed slot, unreadable", RecurrenceBuild, "build_unavailable_answer", {"published": False}),
    ("#9 owed slot missing", RecurrenceBuild, "build_no_answer", {}),
    ("#9 unreadable, integrated", NineUnreadableBuild, "build_no_slot_integrated", {}),
    ("#17 accepted", SeventeenBuild, "build_seventeen_accepted", {}),
    ("#17 rejected", SeventeenBuild, "build_seventeen_rejected", {}),
    ("#21 plan acceptance, accepted", PlanAcceptanceBuild, "build_accepted", {}),
    ("#21 plan acceptance, rejected", PlanAcceptanceBuild, "build_rejected", {}),
    ("#21 plan acceptance, control", PlanAcceptanceBuild, "build_control", {}),
    ("#21 subject, accepted", SubjectBuild, "build_accepted", {}),
    ("#21 subject, rejected", SubjectBuild, "build_rejected", {}),
    ("#21 subject, control", SubjectBuild, "build_control", {}),
    ("A10-R1 unreadable then readable", TransitionBuild, "build_unreadable_then_readable", {}),
    ("A10-R1 readable then unreadable", TransitionBuild, "build_readable_then_unreadable", {}),
    ("A10-R1 route 2, accepted", RouteTwoBuild, "build_accepted", {}),
    ("A10-R1 route 2, rejected", RouteTwoBuild, "build_rejected", {}),
    ("A10-R1 route 2, recovered", RouteTwoBuild, "build_recovered", {}),
    ("A10-R1 route 2, cause change", RouteTwoBuild, "build_cause_change", {}),
    ("A10-R3 and C7", C7Build, "build_c7", {}),
    ("#12 update proposed", CloseoutBuild, "build_closeout", {}),
    ("#12 not material", NotMaterialBuild, "build_closeout", {}),
    ("#12 migration alone", MigrationAloneBuild, "build_migration_alone", {}),
    ("#18 terms", AmendBuild, "build_terms", {}),
    ("#18 bind", AmendBuild, "build_bind", {}),
    ("#18 intent", AmendBuild, "build_intent", {}),
    ("#13 lessons", LessonBuild, "build_lessons", {}),
    ("#13 request set F, readable", RequestSet, "build_requests", {}),
    ("#13 request set F, unreadable", _builder("UnreadableRequestSet", RequestSet, READABLE=False), "build_requests",
     {}),
    ("#13 request set L, readable", LocalRequestSet, "build_requests", {}),
    ("#13 request set L, unreadable", _builder("UnreadableLocalRequestSet", LocalRequestSet, READABLE=False),
     "build_requests", {}),
)


class TheBuildersCarryNoTest(unittest.TestCase):
    """N8: slice 7 imports builders, never test classes, so no inherited ``test_*`` method reruns."""

    def test_every_tested_ledger_has_its_builder(self) -> None:
        """Each test class (other than these two) is a builder of ``BUILDERS`` or a subclass of one."""

        import inspect
        import sys

        builders = {cls for _, cls, _, _ in BUILDERS}
        module = sys.modules[__name__]
        for name, cls in inspect.getmembers(module, inspect.isclass):
            if not issubclass(cls, unittest.TestCase) or cls.__module__ != __name__ \
                    or not any(m.startswith("test") for m in dir(cls)):
                continue
            if cls in (TheBuildersCarryNoTest, MemoryChecksRemoved):
                continue
            with self.subTest(name):
                self.assertTrue(any(issubclass(cls, b) for b in builders), name)

    def test_no_builder_has_a_test_method(self) -> None:
        for name, cls, method, _ in BUILDERS:
            with self.subTest(name):
                self.assertTrue(callable(getattr(cls, method)))
                self.assertEqual([m for m in dir(cls) if m.startswith("test")], [])
