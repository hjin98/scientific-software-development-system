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

Builders (L9d-R15, N8): every scenario that writes a ledger is a ``*Build`` mixin with no ``test_`` method, its
``build_*`` method writing the ledger on the fixture it is mixed into; slice 7 imports them (``BUILDERS``) and
replays the ledgers they write, without inheriting a test.

Stopped (reported, not repaired here): #9's READABLE ``"passing": "REFUSE"`` element (``NineReadablePassing``), whose
tests are marked ``expectedFailure`` and name the departing owner; see the slice report.
"""

from __future__ import annotations

import dataclasses
import json
import unittest
from unittest import mock

from ssds.admission.engine import Admission
from ssds.admission.publish import Publisher
from ssds.content import ancestry as graph_of
from ssds.content.git import commit_parents
from ssds.derivation import Workflow, derive
from ssds.dispatcher.journal import Journal
from ssds.dispatcher.requests import integration_request
from ssds.dispatcher.schedule import brief_for, issuable, issue, ready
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
        """The obligations the Dispatcher would issue at the held head, before and after scheduling (``ready``,
        ``issuable``)."""

        tasks = ready(self.chain(), self.trees, self.held())
        allowed, _ = issuable(tasks, self.journal().open_tasks(), self.journal().closed_readings())
        return {t.obligation_id for t in allowed}

    def dispatch(self, o):
        """The Dispatcher's issue of ``o`` (§9.1, §16.4): the ready task, its brief rendered by ``brief_for`` and the
        envelope ``issue`` signs with that brief's digest. Returns (issued, brief bytes)."""

        held = self.held()
        found = [t for t in ready(self.chain(), self.trees, held) if t.obligation_id == o.id]
        self.assertEqual(len(found), 1, f"{o.kind} is not ready at the held head")
        text = brief_for(self.chain(), self.trees, held, found[0], "HARNESS", lambda source, path: None)
        issued = issue(self.journal(), self.issuer, found[0], held, governs=NATIVE_GOVERNS, route="HARNESS", brief=text)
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
    issued by the Dispatcher. No ``test_`` method."""

    EXPECTED: dict = {}
    OTHER: dict = {}  # the other memory slots the item owes, filled

    def build_occasion(self):
        self.publish()
        self.assert_foreign()
        self.task, self.brief = self.dispatch(self.item)
        return self.task, self.brief


class OccasionCase:
    """#1 at the Dispatcher's brief and the interface, and template 1 at Admission (A10 §7 #1: "each require one
    ``pem_activation`` answer per occasion; an item with none of these requires none, and its brief carries no PEM
    owner text"; cases ``one_answer_per_occasion_row`` and ``no_occasion_no_owner_text``, cases_gl_pem:184-195;
    Manual §16.11 (b) "one occasion per row", (c))."""

    def test_the_issued_brief(self) -> None:
        task, brief = self.build_occasion()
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

    def answered(self, slots: dict) -> set:
        """The Dispatcher-issued task's one result (§7.1) with ``slots``, admitted; its non-clean hits, less the
        ``outcome_consistent`` discrepancy an ``INCOMPLETE`` implies."""

        task, _ = self.build_occasion()
        result, _ = self.submission(task, slots=slots)
        decision = self.admit(self.signed(task, [result]))
        self.assertIn(result["id"], decision.admitted, decision)
        self.result = result
        return {h for h in hits(self.w(), result["id"]) if h[0] != "FAITHFULNESS.outcome_consistent"}

    def answers(self) -> list:
        return activation(*((k, False) for k in sorted(self.EXPECTED)))

    def test_a_missing_answer(self) -> None:
        found = self.answered({**ITEM_SLOTS, **self.OTHER})
        if not self.EXPECTED:
            self.assertEqual(found, set(), "none owed, none missing")
            self.assertNotIn("pem_activation", self.w().conformance(self.result["id"]).memory_slots)
            return
        self.assertEqual(found, {("OBLIGATION.slots_filled", "INCOMPLETE",
                                  "required slot pem_activation is empty or missing")})

    def test_one_answer_per_occasion(self) -> None:
        if self.EXPECTED:
            self.assertEqual(self.answered({**ITEM_SLOTS, **self.OTHER, "pem_activation": self.answers()}), set())

    def test_an_occasion_answered_twice(self) -> None:
        if self.EXPECTED:
            answers = self.answers()
            found = self.answered({**ITEM_SLOTS, **self.OTHER, "pem_activation": answers + answers[:1]})
            self.assertEqual(found, {("OBLIGATION.pem_occasions_answered", "INCOMPLETE",
                                      f"occasion {answers[0]['occasion']} answered 2 times")})


class NoOccasion(OccasionBuild, OccasionCase):
    """No occasion: the plain DOCUMENT item owes no ``pem_activation`` and its brief carries no PEM owner text."""

    BLOCK = block()


class Migration(OccasionBuild, OccasionCase):
    BLOCK = block("MIGRATE")
    EXPECTED = {"migration": A}

    def test_all_false_answers_owe_no_has(self) -> None:
        """#2's second clause: "an all-``false`` assessment with reasons requires no HAS"
        (``binding_owes_has_assessment_false_does_not``, cases_gl_pem:220, ``(True, False)``'s second element)."""

        task, _ = self.build_occasion()
        result, _ = self.submission(task, slots={**ITEM_SLOTS, "pem_activation": activation(("migration", False))})
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        c = self.w().conformance(result["id"])
        self.assertEqual(c.memory_slots, {"pem_activation"})
        self.assertEqual(hits(self.w(), result["id"]), set())


class Optimization(OccasionBuild, OccasionCase):
    """``optimization`` also owes ``closeout_learning`` (S-10 item 10, ``closeout_owed_classes``), filled here."""

    BLOCK = block(extra='change_intent = ["optimization"]')
    EXPECTED = {"mature_change": A}
    OTHER = {"closeout_learning": NOT_MATERIAL}


class MatureTag(OccasionBuild, OccasionCase):
    """C1's ``[pem] mature``: a write scope touching a ``mature``-tagged unit."""

    BLOCK = block()
    EXPECTED = {"mature_change": A}

    def extra_policy(self) -> str:
        return super().extra_policy() + 'mature = ["records"]\n'


class RecurrenceBuild(Foreign):
    """A non-floor recurrence ``COORDINATE`` decision (two results of one item obligation failing the same template,
    SD-133; l3d ``Seventeen``'s set-up), the memory published, the decision issued by the Dispatcher to its principal.
    No ``test_`` method."""

    def build_recurrence(self):
        self.publish()
        for i in range(2):
            issued = self.issue_for(self.item)
            result, _ = self.submission(issued, files={"records.md": f"# Records {i}\n"}, slots=UNCITED)
            self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        (self.d,) = [o for o in self.w().obligations if o.kind == "COORDINATE" and "recurrence" in o.target]
        self.task, self.brief = self.dispatch(self.d)
        return self.d, self.task, self.brief

    def principal_request(self, issued, slots, basis=()):
        res = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots)}, basis=list(basis)), issued)
        decline = self.bind(record("COORDINATION_DECISION", target={"records": [self.d.id]}, outcome="DECLINE",
                                   fields={"tasks": []}, basis=list(basis)), issued)
        return self.admit(self.signed(issued, [res, decline])), res, decline


class Recurrence(RecurrenceBuild):
    """#1's fourth occasion: "a recurrence decision" requires one ``pem_activation`` answer, and its brief carries the
    owner text (A10 §7 #1; ``principal_answered_recurrence_owes_slots``, SD-133 (a): pinned with a PEM root)."""

    def test_the_principal_owes_one_answer(self) -> None:
        d, task, brief = self.build_recurrence()
        self.assertIn(OWNER_SECTION, brief.decode())
        self.assertIn("Memory occasions fired: recurrence", section(brief, MEMORY_SECTION))
        self.assert_opened(task, brief)
        # missing: a result-only INCOMPLETE (``slots_filled``) refuses the request's principal decision (§8.3 step 7)
        decision, res, decline = self.principal_request(task, CLAIMS)
        self.assertEqual(dict(decision.refused).get(decline["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(("OBLIGATION.slots_filled", "INCOMPLETE", "required slot pem_activation is empty or missing"),
                      hits(self.w(), res["id"]))
        self.finish(task)
        again = self.issue_for(d)
        decision, res, decline = self.principal_request(again, {**CLAIMS,
                                                                "pem_activation": activation(("recurrence", False))})
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertNotIn(d.id, {o.id for o in self.w().obligations}, "the DECLINE answers the decision")


def has(facts, *entries: str, project_state: str = "c9", **extra) -> dict:
    """A HAS made in a state whose PEM facts are ``facts`` (S-10 item 7's schema; §16.11 (c))."""

    return {"has": REF, "pem_basis": {"accepted_project_state": project_state, "accepted_pem": facts.publication,
                                      "candidate_overlay_semantic_candidate": facts.overlay or "NONE"},
            "dispositions": [{"id": e, "disposition": "APPLICABLE"} for e in entries], **extra}


class BindBuild(OccasionBuild):
    """A ``MIGRATE`` item whose contract binds ``FF-001`` (``memory.bind``). No ``test_`` method."""

    BLOCK = block("MIGRATE", 'memory = { bind = ["FF-001"] }')
    EXPECTED = {"binding": "ACTIVATED", "migration": A}


class Binding(BindBuild):
    OFF = {**ITEM_SLOTS, "pem_activation": activation(("migration", False))}

    def test_a_binding_owes_the_has_whatever_pem_activation_says(self) -> None:
        """#2: "A ``memory.bind`` contract requires ``historical_applicability`` whatever ``pem_activation`` says"
        (``binding_owes_has_assessment_false_does_not``'s first element, ``True``)."""

        task, brief = self.build_occasion()
        self.assertEqual(listed(brief), ["FF-001"], "the bound entry is a candidate, external (foreign)")
        result, _ = self.submission(task, slots=self.OFF)
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        self.assertIn(("OBLIGATION.slots_filled", "INCOMPLETE", "required slot historical_applicability is empty or "
                       "missing"), hits(self.w(), result["id"]))

    def test_with_its_has_the_result_is_clean(self) -> None:
        task, _ = self.build_occasion()
        facts = self.derive().s.pem.facts
        result, _ = self.submission(task, slots={**self.OFF, "historical_applicability": has(facts, "FF-001")})
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        self.assertEqual(hits(self.w(), result["id"]), set())

    def test_an_empty_accepted_project_state_is_refused_at_step_one(self) -> None:
        """T15: a HAS whose ``pem_basis.accepted_project_state`` is ``""`` is refused ``SCHEMA_RECORD`` at step 1
        (``basis_identity_checks_overlay_and_project_state``'s second element, cases_gl_pem:598-605, the model's
        ``False``; R4: "``pem_basis`` identities are non-empty strings"; L1a's empty ``accepted_pem`` form,
        ``test_gate_lift_l1a.py:184``). The whole request is rejected; its non-empty control is admitted."""

        task, _ = self.build_occasion()
        facts = self.derive().s.pem.facts
        slots = {**ITEM_SLOTS, "pem_activation": activation(("migration", False))}
        result, _ = self.submission(task, slots={**slots, "historical_applicability": has(facts, "FF-001",
                                                                                          project_state="")})
        before = len(self.entries())
        decision = self.admit(self.signed(task, [result]))
        self.assertEqual((decision.decision, decision.admitted, dict(decision.refused)),
                         ("REJECT", (), {result["id"]: ("SCHEMA_RECORD",)}), decision)
        self.assertEqual(len(self.entries()), before + 1, "one refusal entry")
        self.assertNotIn(result["id"], self.derive().s.records)
        result, _ = self.submission(task, slots={**slots, "historical_applicability": has(facts, "FF-001")})
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted, "the control")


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


class Coverage(CoverageBuild):
    """#3: "A HAS missing a disposition for one listed candidate makes the result ``INCOMPLETE``; coverage is checked
    against the recorded brief's candidates, not a recomputed set" (``coverage_against_recorded_brief``,
    cases_gl_pem:229, ``(False, True)``; §16.11 (c), §16.4; R17)."""

    def test_a_missing_disposition(self) -> None:
        task, brief = self.build_occasion()
        self.assertEqual(listed(brief), ["FF-001", "FF-002"])
        facts = self.derive().s.pem.facts
        result, _ = self.submission(task, slots=self.slots(facts, "FF-001"))
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        w = self.w()
        self.assertEqual(w.conformance(result["id"]).recorded, (tuple(listed(brief)), 0),
                         "the recorded brief is the one the Dispatcher issued")
        self.assertEqual({h for h in hits(w, result["id"]) if h[0] == "OBLIGATION.has_coverage_basis"},
                         {("OBLIGATION.has_coverage_basis", "INCOMPLETE", "listed candidate FF-002 has no disposition")})

    def test_every_listed_candidate_dispositioned(self) -> None:
        task, brief = self.build_occasion()
        result, _ = self.submission(task, slots=self.slots(self.derive().s.pem.facts, "FF-001", "FF-002"))
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        self.assertEqual(hits(self.w(), result["id"]), set(), "the control")

    def test_never_a_recomputed_set(self) -> None:
        task, brief = self.build_occasion()
        issue_facts = self.derive().s.pem.facts
        self.republish(memory(family("FF-001"), retagged("FF-002")))  # after issue FF-002 stops matching the term
        now = self.session().open(self.item.id)["answer"]["text"]
        self.assertEqual(listed(now), ["FF-001"], "recomputed now, FF-002 is gone (the control)")
        result, _ = self.submission(task, slots=self.slots(issue_facts, "FF-001"))
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        self.assertIn(("OBLIGATION.has_coverage_basis", "INCOMPLETE", "listed candidate FF-002 has no disposition"),
                      hits(self.w(), result["id"]))


class RevertBuild(Foreign):
    """``records`` held ``# Records`` at genesis and ``# Records B`` at the head (an absorbed change), the memory
    published, the item issued by the Dispatcher. No ``test_`` method."""

    GENESIS = "# Records\n"  # test_lint.FILES["records.md"]

    def build_revert(self):
        self.assertEqual((self.product / "records.md").read_text(), self.GENESIS)
        self.publish()
        (self.product / "records.md").write_text("# Records B\n")
        self.admission.absorb(self.entries(), commit(self.product, "records B"))
        self.task, self.brief = self.dispatch(self.item)
        return self.task


class Revert(RevertBuild):
    """#4: "A candidate that reverts a unit to an earlier admitted revision raises the revert occasion at conformance
    and owes ``closeout_learning``; a partial revert does not" (``revert_to_any_earlier_admitted_revision``,
    ``partial_revert_not_detected``, ``detected_revert_owes_slots_and_closeout``, cases_gl_pem:200-211: ``["u"]``,
    ``[]``, ``({"revert_restoration": "ASSESSMENT"}, True)``; §15.7). Each is carried through its integration on the
    real publisher."""

    def test_a_revert_owes_the_slots(self) -> None:
        task = self.build_revert()
        result, _ = self.submission(task, files={"records.md": self.GENESIS})
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        c = self.w().conformance(result["id"])
        self.assertEqual((c.occasions, c.memory_slots), ({"revert_restoration": A}, {"pem_activation",
                                                                                     "closeout_learning"}))
        self.assertTrue({("OBLIGATION.slots_filled", "INCOMPLETE", f"required slot {s} is empty or missing")
                         for s in ("closeout_learning", "pem_activation")} <= hits(self.w(), result["id"]))

    def test_a_revert_with_its_slots_integrates(self) -> None:
        task = self.build_revert()
        result, x = self.submission(task, files={"records.md": self.GENESIS},
                                    slots={**ITEM_SLOTS, "pem_activation": activation(("revert_restoration", False)),
                                           "closeout_learning": NOT_MATERIAL})
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        self.assertEqual(self.w().conformance(result["id"]).occasions, {"revert_restoration": A})
        self.assertEqual(hits(self.w(), result["id"]), set())
        # the reverted revision is genesis's, whose authorship is unknown: no agent is an eligible judge (§5.10 (b));
        # a human attesting non-authorship reviews it (§5.10 (f))
        (review,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        self.assertEqual(self.w().readiness(review).waiting_on, ("no eligible judge",))
        verdict = with_id({**self.verdict(x, actor=self.human(), basis=self.judged(x)), "actor_class": "HUMAN"})
        attest = record("NON_AUTHORSHIP_ATTESTATION", target={"record": verdict["id"]}, outcome="NOT_AUTHOR",
                        actor=self.human())
        self.assertIn(verdict["id"], self.by_human(verdict, attest).admitted)
        decision = self.integrate(result)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertEqual(self.derive().s.integrated, {task.envelope["task_id"]: decision.position})

    def test_a_partial_revert_owes_nothing_and_integrates(self) -> None:
        task = self.build_revert()
        result, x = self.submission(task, files={"records.md": self.GENESIS + "\n"})
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        c = self.w().conformance(result["id"])
        self.assertEqual((c.occasions, c.memory_slots), ({}, frozenset()))
        self.assertEqual(hits(self.w(), result["id"]), set())
        decision = self.review_and_integrate(result, x)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertEqual(self.derive().s.integrated, {task.envelope["task_id"]: decision.position})
