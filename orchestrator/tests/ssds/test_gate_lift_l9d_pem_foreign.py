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


# =====================================================================================================================
# T16: the uncertainty routes (#9, #17, #21, A10-R1, A10-R3 and C7)


class Displayed(Foreign):
    """The interface's display of a ``pem.unavailable`` attention (§16.8; A10 §7 #17, #21 "attention shown"). No
    ``test_`` method."""

    def assert_shown(self, attention, waiting) -> None:
        status = self.session().status()
        rows = {o["id"]: o for o in status["obligations"]}
        self.assertEqual(rows[attention.id]["kind"], "HUMAN_ATTENTION", "status shows the attention")
        self.assertEqual(rows[waiting.id]["readiness"], "WAITING", "and the obligation waiting on it")
        entries = self.session().inspect()["answer"]["entries"]
        self.assertIn(attention.id, {e["obligation"] for e in entries if e["kind"] == "HUMAN_ATTENTION"},
                      "the inspector lists it")


class NineReadableBuild(Foreign):
    """#9 while ``READABLE``: an item result stating ``PEM_UNAVAILABLE`` (L9d-R16). No ``test_`` method."""

    def build_nine(self):
        self.publish()
        self.result, self.x = self.submitted(UNAVAILABLE)
        return self.result, self.x


class NineReadable(NineReadableBuild):
    def test_admitted_as_an_incomplete(self) -> None:
        """L9d-R16 (§4.11): "rejected while ``READABLE``" is realized as an admitted ``INCOMPLETE``: the result is
        admitted with template 4's hit (``conformance.py:1023-1033``), and states no uncertainty."""

        result, _ = self.build_nine()
        c = self.w().conformance(result["id"])
        self.assertIn(result["id"], self.derive().s.records)
        self.assertIsNone(c.uncertainty)
        self.assertIn(("OBLIGATION.pem_unavailable_reason", "INCOMPLETE",
                       "closeout_learning is NONE with PEM_UNAVAILABLE while the reader is not UNREADABLE in the "
                       "evaluated state"), hits(self.w(), result["id"]))


class NineReadablePassing(NineReadableBuild):
    """STOPPED (possible defect, L9d slice 4 report). ``pem_unavailable_only_while_unreadable`` (cases_gl_pem:404-410)
    expects, while ``READABLE``, ``{"result": "ADMIT", "passing": "REFUSE", "conformance": "INCOMPLETE"}``; its model
    ``pem_gl.admit`` (:492-498) gives that for the passing judgments of the result's request whether or not the work is
    under review; L9d-R16 reads it as "A reviewer's passing judgment on such a result is refused by template 5 or the
    unclean result's refusal of passing judgments". Production admits both forms below: ``conformance_alone``
    (``admission/legality.py:466-476``) reads only ``result_only`` (``derivation/conformance.py:536-551``: slots,
    outcome and citations, F30), which leaves template 4 out (I1: it is state-dependent), and ``memory_refusals``
    (``legality.py:430-437``, ``:446-452``) reads nothing while no uncertainty is stated. Not repaired here (brief:
    a defect stops the case); each test asserts the case's value and is an expected failure until its owner decides."""

    @unittest.expectedFailure
    def test_the_passing_judgment_in_its_request_is_refused(self) -> None:
        self.publish()
        _, x = self.submitted(ITEM_SLOTS)
        req, bound, own = self.reviewer_request(x, self.verdict(x), slots={**REVIEWER_SLOTS,
                                                                            "closeout_learning": NONE})
        decision = self.admit(req)
        self.assertIn(own["id"], decision.admitted, "the result is admitted")
        self.assertIn(("OBLIGATION.pem_unavailable_reason", "INCOMPLETE",
                       "closeout_learning is NONE with PEM_UNAVAILABLE while the reader is not UNREADABLE in the "
                       "evaluated state"), hits(self.w(), own["id"]))
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",), decision)

    @unittest.expectedFailure
    def test_a_reviewers_passing_judgment_of_its_work_is_refused(self) -> None:
        _, x = self.build_nine()
        req, bound, _ = self.reviewer_request(x, self.verdict(x))
        decision = self.admit(req)
        self.assertNotIn(bound["id"], decision.admitted, decision)


class NineUnreadable(Foreign):
    def test_an_item_owing_no_slot_proceeds_and_integrates(self) -> None:
        """#9's last clause: "an item owing no PEM slot proceeds while memory is unreadable" (L9d-R16): its result
        is admitted, clean, with no uncertainty, and integrates through the real publisher."""

        self.assertEqual(self.derive().s.pem.facts.state, "UNREADABLE")
        self.assertIn(self.item.id, self.ready_ids(), "the item is ready")
        task, _ = self.dispatch(self.item)
        result, x = self.submission(task, slots=ITEM_SLOTS)
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        c = self.w().conformance(result["id"])
        self.assertEqual((c.memory_slots, c.uncertainty, hits(self.w(), result["id"])), (frozenset(), None, set()))
        decision = self.review_and_integrate(result, x)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertEqual(self.derive().s.integrated, {task.envelope["task_id"]: decision.position})


class SeventeenBuild(RecurrenceBuild, Displayed):
    """#17's set-up on the unreadable reader: the recurrence decision dispatched, its principal's ``DECLINE`` stating
    ``PEM_UNAVAILABLE`` refused. No ``test_`` method."""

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
        return self.first

    def open(self) -> bool:
        return self.d.id in {o.id for o in self.w().obligations}


class Seventeen(SeventeenBuild):
    """A10 §7 #17 with the interface and the Dispatcher: "the decision is not answered, human attention is derived and
    shown, and an authenticated acceptance makes it answered while a rejection leaves it open"; A10-R1's redispatch
    (§16.11 (g): "not dispatched again until the human decides or the reader is ``READABLE``"; ``waiting_route``,
    cases_gl_pem:436, ``("WAITING_HUMAN", "READY", "WAITING_READER", "READY")``). The integration half is
    ``test_gate_lift_l7e.Seventeen`` (R114)."""

    def test_shown_then_redispatched_after_an_acceptance(self) -> None:
        decision, res, decline = self.build_seventeen()
        self.assertEqual(dict(decision.refused).get(decline["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(res["id"], decision.admitted)
        self.assertTrue(self.open())
        self.assert_shown(self.a, self.d)
        self.assertNotIn(self.d.id, self.ready_ids(), "WAITING_HUMAN: not dispatched")
        accept, _ = self.decide(self.a.id)
        self.assertIn(self.d.id, self.ready_ids(), "READY after ACCEPT")
        task, brief = self.dispatch(self.d)
        self.assert_opened(task, brief)
        decision, _, decline = self.principal_request(task, PRINCIPAL_NONE, basis=[standing(accept["id"])])
        self.assertIn(decline["id"], decision.admitted, decision)
        self.assertFalse(self.open(), "the redispatched task's cited DECLINE answers the decision")

    def test_a_rejection_waits_for_the_reader(self) -> None:
        self.build_seventeen()
        reject, _ = self.decide(self.a.id, "REJECT")
        self.assertNotIn(self.d.id, self.ready_ids(), "WAITING_READER after REJECT")
        self.assertTrue(self.open())
        self.publish()
        self.assertIn(self.d.id, self.ready_ids(), "READY once the reader reads")
        task, _ = self.dispatch(self.d)
        decision, _, decline = self.principal_request(task, {**CLAIMS,
                                                             "pem_activation": activation(("recurrence", False))})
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
        self.assertIn("agent:fresh-reviewer", self.wf().eligible_judges(self.pa), "the both-texts amendment")
        return self.pa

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

    def dependents_withheld(self) -> None:
        """"a dependent item stays not issuable and a dependent task stays not ready (readiness tested, not only the
        obligation's label)"."""

        w = self.wf()
        self.assertFalse(w.issuable("plan.work.item"))
        self.assertEqual(w.items.all, (), "no task of the item is derived")
        self.assertFalse({o.id for o in w.obligations if o.kind == "DOCUMENT"} & self.ready_ids())

    def dependents_ready(self) -> None:
        w = self.wf()
        self.assertTrue(w.issuable("plan.work.item"))
        (item,) = w.items.all
        self.assertEqual(item.readiness().state, "READY")
        self.assertIn(item.obligation.id, self.ready_ids(), "the Dispatcher offers the dependent task")


class PlanAcceptanceVariant(PlanAcceptanceBuild):
    """A10 §7 #21, ``PLAN_ACCEPTANCE`` variant (L9d-R8; ``records_only_passing_refused_until_human``,
    cases_gl_pem:411: ``{"result": "ADMIT", "passing": "REFUSE", "attention": ...}``; ``waiting_route``)."""

    def test_withheld_until_an_acceptance_then_cited(self) -> None:
        self.build_plan_acceptance()
        decision, acc, res = self.answer()
        self.assertEqual(dict(decision.refused).get(acc["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(res["id"], decision.admitted, "the result is admitted")
        a = self.attention(self.pa.id)
        self.assert_shown(a, self.pa)
        self.assertNotIn(self.pa.id, self.ready_ids())
        self.dependents_withheld()
        accept, _ = self.decide(a.id)
        self.assertIn(self.pa.id, self.ready_ids(), "redispatched after ACCEPT")
        decision, acc, _ = self.answer(basis=[standing(accept["id"])])
        self.assertIn(acc["id"], decision.admitted, decision)
        self.dependents_ready()

    def test_after_a_rejection_withheld_until_the_reader_reads(self) -> None:
        self.build_plan_acceptance()
        self.answer()
        reject, _ = self.decide(self.attention(self.pa.id).id, "REJECT")
        self.assertNotIn(self.pa.id, self.ready_ids())
        decision, acc, _ = self.answer(basis=[standing(reject["id"])], dispatched=False)
        self.assertEqual(dict(decision.refused).get(acc["id"]), ("CONFORMANCE_RESULT",))
        self.dependents_withheld()
        self.publish()
        self.assertIn(self.pa.id, self.ready_ids(), "ready once the reader reads")
        decision, acc, _ = self.answer(slots={**REVIEWER_SLOTS, "pem_activation": []})
        self.assertIn(acc["id"], decision.admitted, decision)
        self.dependents_ready()

    def test_the_control_reader_published_first(self) -> None:
        self.build_plan_acceptance(published=True)
        decision, acc, _ = self.answer(slots={**REVIEWER_SLOTS, "pem_activation": []})
        self.assertEqual(decision.refused, (), decision)
        self.dependents_ready()


MIGRATE_NONE = {**ITEM_SLOTS, "pem_activation": NONE}


class TransitionBuild(Foreign):
    """A ``MIGRATE`` item (so its brief carries the memory section) issued by the Dispatcher in one reader state and
    evaluated in the other. No ``test_`` method."""

    BLOCK = block("MIGRATE")

    def build_unreadable_then_readable(self):
        self.task, self.brief = self.dispatch(self.item)
        self.publish()
        return self.task, self.brief

    def build_readable_then_unreadable(self):
        self.publish()
        self.task, self.brief = self.dispatch(self.item)
        self.move_root(GARBAGE)
        return self.task, self.brief


class ReaderTransitions(TransitionBuild):
    """A10-R1 (A10 §10, register: "(g) makes the evaluated state's reader state count and the brief state the
    issue-time one"), both transitions between the Dispatcher's issue and Admission (§16.11 (g); l3d
    ``ReaderTransitions`` with the issued brief)."""

    def test_unreadable_at_issue_readable_at_admission(self) -> None:
        task, brief = self.build_unreadable_then_readable()
        self.assertIn("Reader state: UNREADABLE (NO_ACCEPTED_PUBLICATION)", section(brief, MEMORY_SECTION))
        result, _ = self.submission(task, slots=MIGRATE_NONE)
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        c = self.w().conformance(result["id"])
        self.assertIsNone(c.uncertainty, "the evaluated state reads: no uncertainty")
        self.assertIn(("OBLIGATION.pem_unavailable_reason", "INCOMPLETE", "pem_activation is NONE with "
                       "PEM_UNAVAILABLE while the reader is not UNREADABLE in the evaluated state"),
                      hits(self.w(), result["id"]))
        self.assert_opened(task, brief)  # the brief stays the issue-time one

    def test_readable_at_issue_unreadable_at_admission(self) -> None:
        task, brief = self.build_readable_then_unreadable()
        self.assertIn("Reader state: READABLE", section(brief, MEMORY_SECTION))
        result, _ = self.submission(task, slots=MIGRATE_NONE)
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        c = self.w().conformance(result["id"])
        self.assertEqual((c.route, c.uncertainty, c.clean), (1, (self.item.id, "UNPARSEABLE"), True))
        self.assert_opened(task, brief)


class RouteTwoBuild(Foreign):
    """A reviewer's records-only result stating the uncertainty (route 2, R27): its passing ``REVIEW`` of ``X`` refused,
    ``REVIEW(X)`` waiting on the human's ``pem.unavailable`` attention. No ``test_`` method."""

    SLOTS = {**REVIEWER_SLOTS, "closeout_learning": NONE}

    def build_route_two(self):
        _, self.x = self.submitted(ITEM_SLOTS)
        self.review_o = self.review_obligation(self.x)
        self.first_task, _ = self.dispatch(self.review_o)
        decision, bound, own = self.reviewer(self.first_task)
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",), decision)
        self.a = self.attention(self.review_o.id)
        return self.a

    def reviewer(self, task, slots=None, basis=()):
        bound = self.bind(self.verdict(self.x, basis=basis), task)
        own = self.bind(record("TASK_RESULT", target={"task": task.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(slots or self.SLOTS)}, basis=list(basis)), task)
        decision = self.admit(self.signed(task, [bound, own]))
        self.finish(task)
        return decision, bound, own

    def answered(self) -> bool:
        return self.w().answer(self.review_o) is not None


class Redispatch(RouteTwoBuild):
    """A10-R1's redispatch, acceptance, rejection, recovery and cause change through the Dispatcher (§16.11 (g)(2):
    "not dispatched again until the human decides or the reader is ``READABLE``"; "After a rejection, the obligation
    waits for a readable reader"; the acceptance "keyed on the obligation and cause, so a re-dispatch reuses it";
    ``waiting_route``, ``human_acceptance_same_cause_same_obligation``, ``no_decision_ready_once_readable``,
    cases_gl_pem:424-440, :686)."""

    def test_accept_then_redispatched(self) -> None:
        a = self.build_route_two()
        self.assertNotIn(self.review_o.id, self.ready_ids())
        accept, _ = self.decide(a.id)
        self.assertIn(self.review_o.id, self.ready_ids())
        task, _ = self.dispatch(self.review_o)
        cite = [standing(accept["id"])]
        decision, bound, own = self.reviewer(task, basis=cite)
        self.assertEqual(set(decision.admitted), {bound["id"], own["id"]}, decision)
        self.assertTrue(self.answered())

    def test_reject_then_the_reader(self) -> None:
        a = self.build_route_two()
        self.decide(a.id, "REJECT")
        self.assertNotIn(self.review_o.id, self.ready_ids(), "waits for a readable reader")
        self.publish()
        self.assertIn(self.review_o.id, self.ready_ids())
        task, _ = self.dispatch(self.review_o)
        decision, bound, _ = self.reviewer(task, slots=REVIEWER_SLOTS)
        self.assertIn(bound["id"], decision.admitted, decision)
        self.assertTrue(self.answered())

    def test_recovery_before_a_human_decision(self) -> None:
        a = self.build_route_two()
        self.publish()
        self.assertIn(self.review_o.id, self.ready_ids(), "ready once the reader reads, no decision needed")
        rec, d = self.decide(a.id)
        self.assertEqual(dict(d.refused).get(rec["id"]), ("OBLIGATION_NOT_DERIVED",), "nothing left to answer")

    def test_a_change_of_cause(self) -> None:
        a = self.build_route_two()
        accept, _ = self.decide(a.id)  # NO_ACCEPTED_PUBLICATION
        task, _ = self.dispatch(self.review_o)
        self.publish()
        self.move_root(GARBAGE)  # UNPARSEABLE now, before the redispatched task's result
        cite = [standing(accept["id"])]
        decision, bound, own = self.reviewer(task, basis=cite)
        self.assertEqual(self.w().conformance(own["id"]).uncertainty, (self.review_o.id, "UNPARSEABLE"))
        self.assertEqual(dict(decision.refused).get(bound["id"]), ("CONFORMANCE_RESULT",), "another cause's")
        b = self.attention(self.review_o.id)
        self.assertNotEqual(b.id, a.id)
        self.assertEqual(b.params, {"cause": "UNPARSEABLE"}, "a new attention keyed on the new cause")
        self.assertNotIn(self.review_o.id, self.ready_ids())


class C7Build(PrincipalF):
    """C33 case B on harness F (l7f ``CaseB``): the principal's ``AMEND`` with a candidate whose result states the
    uncertainty, records-only, then a standing human ``ACCEPT``. No ``test_`` method."""

    def build_c7(self):
        self.o = self.coordinate()
        req, result, amend, x, cand, issued = self.principal(self.o, slots=UNCERTAIN)
        self.assert_records_only(self.put(req), result, amend)
        rec, decision = self.decide(self.attention(self.o.id).id)
        self.assertEqual(decision.refused, ())
        self.accept = rec
        return rec


class C7Citation(C7Build):
    """A10-R3 ("the standing dependency must reach each permissive record relying on the human exception"; plan
    :1079 "each permissive record carries its own such entry ... A result's citation alone admits nothing") and C7's
    standing citation (SD-155, plan C7 (a)) on a route-2 result with a candidate, through the real Admission and
    publisher: each uncited permissive record is refused ``CONFORMANCE_RESULT`` and nothing integrates; both cited,
    the candidate integrates in one entry (I12)."""

    def test_each_permissive_record_cites(self) -> None:
        cite = [standing(self.build_c7()["id"])]
        for name, basis, decision_basis in (("the result alone", cite, ()), ("the decision alone", (), cite),
                                            ("neither", (), ())):
            with self.subTest(name):
                req, result, amend, *_ = self.principal(self.o, files=self.amended(f"Uncited: {name}."),
                                                        slots=UNCERTAIN, basis=basis, decision_basis=decision_basis)
                self.assert_records_only(self.put(req), result, amend)
        req, result, amend, x, *_ = self.principal(self.o, files=self.amended("Cited."), slots=UNCERTAIN, basis=cite,
                                                   decision_basis=cite)
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.section()["integrates"], x)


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
    ``records``. No ``test_`` method."""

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
        decision = self.review_and_integrate(result, x)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        rev = self.derive().s.view.rev("records")
        (self.o,) = [o for o in self.w().obligations if o.kind == "ACCEPT" and o.target.get("subject") == "records"
                     and o.target["rev"] == rev]
        self.assertIn("agent:fresh-reviewer", self.w().eligible_judges(self.o), "check 2: an agent may accept")
        self.assertIn("governing unit records is not valid", self.two().readiness().waiting_on, "check 2: it waits")
        return self.o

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


class SubjectVariant(SubjectBuild):
    """A10 §7 #21, subject ``ACCEPTANCE`` variant with dependents' readiness (L9d-R8: the existing
    ``test_gate_lift_l3d.SubjectAcceptance`` cannot show it, its ``ACCEPT`` lacking a judge at set-up)."""

    def test_withheld_until_an_acceptance_then_cited(self) -> None:
        self.build_subject()
        decision, acc, res = self.answer()
        self.assertEqual(dict(decision.refused).get(acc["id"]), ("CONFORMANCE_RESULT",), decision)
        self.assertIn(res["id"], decision.admitted)
        a = self.attention(self.o.id)
        self.assert_shown(a, self.o)
        self.assertNotIn(self.o.id, self.ready_ids())
        self.assertFalse(self.dependent_ready(), "the dependent task is not ready")
        accept, _ = self.decide(a.id)
        self.assertIn(self.o.id, self.ready_ids())
        decision, acc, _ = self.answer(basis=[standing(accept["id"])])
        self.assertIn(acc["id"], decision.admitted, decision)
        self.assertTrue(self.dependent_ready(), "the cited acceptance acts: the dependent task is ready")

    def test_after_a_rejection_withheld_until_the_reader_reads(self) -> None:
        self.build_subject()
        self.answer()
        reject, _ = self.decide(self.attention(self.o.id).id, "REJECT")
        decision, acc, _ = self.answer(basis=[standing(reject["id"])], dispatched=False)
        self.assertEqual(dict(decision.refused).get(acc["id"]), ("CONFORMANCE_RESULT",))
        self.assertFalse(self.dependent_ready())
        self.publish()
        self.assertIn(self.o.id, self.ready_ids())
        decision, acc, _ = self.answer(slots=REVIEWER_SLOTS)
        self.assertIn(acc["id"], decision.admitted, decision)
        self.assertTrue(self.dependent_ready())

    def test_the_control_reader_published_first(self) -> None:
        self.build_subject(published=True)
        decision, acc, _ = self.answer(slots=REVIEWER_SLOTS)
        self.assertEqual(decision.refused, (), decision)
        self.assertTrue(self.dependent_ready())


# =====================================================================================================================
# T17: #12, #18 and #13


class CloseoutBuild(Foreign):
    """A ``REPAIR`` item (it owes ``closeout_learning``, §16.11 (h)), its memory published, its task issued by the
    Dispatcher, its result answering ``closeout_learning`` with ``ANSWER``. No ``test_`` method."""

    BLOCK = block("REPAIR")
    ANSWER = PROPOSED

    def build_closeout(self):
        self.publish()
        self.root_before = git(self.product, "rev-parse", f"{self.head()}:{ROOT_PATH}")  # the root's blob id
        self.publication = self.derive().s.pem.facts.publication
        task, _ = self.dispatch(self.item)
        self.result, _ = self.submission(task, slots={**ITEM_SLOTS, "closeout_learning": self.ANSWER})
        decision = self.admit(self.signed(task, [self.result]))
        self.assertIn(self.result["id"], decision.admitted, decision)
        self.assertEqual(hits(self.w(), self.result["id"]), set())
        return self.result

    def proposals(self) -> list:
        return [o for o in self.w().obligations if o.kind == "COORDINATE" and o.target.get("pem") == "update_proposed"]

    def assert_nothing_written(self) -> None:
        """"No answer writes, admits or promotes memory" (§16.11 (h)): the root's bytes at the head and the accepted
        publication are unchanged, and nothing integrated."""

        s = self.derive().s
        self.assertEqual(git(self.product, "rev-parse", f"{self.head()}:{ROOT_PATH}"), self.root_before)
        self.assertEqual(s.pem.facts.publication, self.publication)
        self.assertEqual(s.integrated, {})


class UpdateProposed(CloseoutBuild):
    """A10 §7 #12: "``UPDATE_PROPOSED`` derives a principal decision and writes nothing", through the principal
    (``update_proposed_derives_a_decision_and_writes_nothing``, cases_gl_pem:451: kind ``COORDINATE``, key
    ``(pem_update_proposed, result)``, holder the principal, outcomes ``AMEND``/``DECLINE``, nothing written)."""

    def test_a_principal_decision_answered_by_the_principal(self) -> None:
        result = self.build_closeout()
        (o,) = self.proposals()
        self.assertEqual((o.holder, o.target), ("PRINCIPAL", {"pem": "update_proposed", "result": result["id"]}))
        self.assert_nothing_written()
        self.assertIn(o.id, self.ready_ids(), "dispatched to the principal")
        task, _ = self.dispatch(o)
        res = self.bind(record("TASK_RESULT", target={"task": task.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(CLAIMS)}), task)
        decline = self.bind(record("COORDINATION_DECISION", target={"records": [o.id]}, outcome="DECLINE",
                                   fields={"tasks": []}), task)
        decision = self.admit(self.signed(task, [res, decline]))
        self.assertEqual((decision.decision, decision.refused), ("ACCEPT", ()), decision)
        self.assertEqual(self.proposals(), [], "answered")
        self.assert_nothing_written()


class NotMaterial(CloseoutBuild):
    """#12: "``REPAIR`` with ``NOT_MATERIAL`` derives nothing"."""

    ANSWER = NOT_MATERIAL

    def test_derives_nothing(self) -> None:
        self.build_closeout()
        self.assertEqual(self.proposals(), [])
        self.assert_nothing_written()


class MigrationAlone(CloseoutBuild):
    """#12: "``migration`` alone owes no ``closeout_learning``" (``closeout_owed_classes``, cases_gl_pem:441,
    ``(True, True, False, False)``'s third element; ``plans.py:413``); an ``UPDATE_PROPOSED`` given anyway derives no
    decision (S-10 item 10: only the results that owe it)."""

    BLOCK = block("MIGRATE", 'change_intent = ["migration"]')

    def test_owes_none_and_derives_none(self) -> None:
        self.publish()
        self.assertNotIn("closeout_learning", self.w().items.of(self.item.id).required_slots)
        task, _ = self.dispatch(self.item)
        result, _ = self.submission(task, slots={**ITEM_SLOTS, "pem_activation": activation(("migration", False)),
                                                 "closeout_learning": PROPOSED})
        self.assertIn(result["id"], self.admit(self.signed(task, [result])).admitted)
        self.assertNotIn("closeout_learning", self.w().conformance(result["id"]).memory_slots)
        self.assertEqual(self.proposals(), [])


class AmendBuild(PrincipalF):
    """#18 through L7f's path: the principal's ``AMEND`` with its plan change, integrated in one request (I12),
    rewriting only the item's contract. No ``test_`` method."""

    def build_amend(self, extra: str):
        self.publish()
        o = self.coordinate()
        s = self.state()
        self.accepted_rev = s.view.rev("plan.work.item")
        self.before_slots = set(self.wf().items.of(self.item.id).required_slots)
        req, *_ = self.principal(o, files={"plans/work.md": test_lint.plan_text(block(extra=extra))})
        decision = self.put(req)
        self.assertEqual((decision.decision, decision.reasons), ("ACCEPT", ()), decision)
        self.assertIsNotNone(self.section()["integrates"])
        return self.state().plans.amendment_class("plan.work.item", self.accepted_rev)


class MemoryAmendment(AmendBuild):
    """A10 §7 #18: "Adding a term to ``memory.terms`` ... is classified R2; adding a ``memory.bind`` entry or a
    ``change_intent`` value is R1 and removes no required candidate or slot" (``terms_change_r2_bind_and_intent_r1``,
    cases_gl_pem:250; §13.4 as A10 amends it). R2 leaves the item uncovered until a new plan acceptance; R1 keeps it
    issuable (§11.4, §13.4)."""

    def test_a_terms_change_is_r2(self) -> None:
        self.assertEqual(self.build_amend('memory = { terms = ["frozen profile"] }'), "R2")
        w = self.wf()
        self.assertFalse(w.issuable("plan.work.item"))
        self.assertEqual([o.kind for o in w.obligations if o.kind == "PLAN_ACCEPT"], ["PLAN_ACCEPT"])

    def check_r1(self, extra: str) -> None:
        self.assertEqual(self.build_amend(extra), "R1")
        w = self.wf()
        self.assertTrue(w.issuable("plan.work.item"))
        self.assertEqual([o for o in w.obligations if o.kind == "PLAN_ACCEPT"], [])
        (item,) = w.items.all
        self.assertTrue(self.before_slots <= set(item.required_slots), "no required slot removed")

    def test_a_bind_entry_is_r1(self) -> None:
        self.check_r1('memory = { bind = ["FF-001"] }')
        (item,) = self.wf().items.all
        self.assertEqual(self.wf().briefing.memory(item.obligation).candidates.ids, ("FF-001",),
                         "it adds a bound candidate, removing none")

    def test_a_change_intent_is_r1(self) -> None:
        self.check_r1('change_intent = ["rework"]')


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
        return self.task


class NoLessonText(LessonBuild):
    """A10 §7 #13's first clause: "No ledger record, brief section or derived-index entry contains lesson text"
    (§16.11 (i): "never copies lesson text into a record or brief beyond entry identities, digests, enumerations and
    content references"; ``no_lesson_text_in_records_or_briefs``, cases_gl_pem:242), read at the production consumers:
    every admitted entry's bytes and stored objects, the brief ``brief_for`` issued and ``open_task`` reproduces, and
    ``Session.ask("memory", ...)``'s answers."""

    def test_nowhere(self) -> None:
        task = self.build_lessons()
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


def scenario(readable: bool, removed: bool) -> list:
    """The request set's decisions, on a fresh fixture, with every memory template removed or not (the test-time
    library variant of ``test_gate_lift_l3d.Unchanged``: ``legality.memory_refusals`` and
    ``conformance.MEMORY_LEVEL`` patched away)."""

    case = type("Run", (RequestSet,), {"READABLE": readable})()
    patches = (mock.patch("ssds.admission.legality.memory_refusals", return_value=set()),
               mock.patch("ssds.derivation.conformance.MEMORY_LEVEL", ())) if removed else ()
    try:
        for p in patches:
            p.start()
        case.setUp()
        try:
            return case.build_requests()
        except (AssertionError, ValueError) as exc:  # a run that cannot take its next step differs at that step
            return [*case.decisions, ("stopped", type(exc).__name__)]
    finally:
        for p in patches:
            p.stop()
        case.doCleanups()


class MemoryChecksRemoved(unittest.TestCase):
    """A10 §7 #13's second clause, "removing every memory template leaves every non-memory admission decision
    unchanged", over L9d-R7's live request set: harness F with the reader ``READABLE`` and ``UNREADABLE``, so the
    memory templates are live (the existing ``test_gate_lift_l3d.Unchanged`` ran where they are inert, L9d-R7's
    finding). None of these requests owes or carries a memory slot, so no refusal here is a memory template's, and
    every decision must be equal across the four runs: with the templates and without, in either reader state."""

    def test_every_decision_unchanged(self) -> None:
        runs = {(readable, removed): scenario(readable, removed) for readable in (True, False)
                for removed in (False, True)}
        baseline = runs[(True, False)]
        self.assertEqual([d[0] for d in baseline], ["PLAN_ACCEPTANCE", "LEGACY_ACCEPTANCE", "item result 1",
                                                    "REVIEW NO_PASS", "AMEND with CLAIMS", "item result 2",
                                                    "REVIEW PASS", "integrating request"])
        self.assertTrue(all(d[1] == "ACCEPT" for d in baseline), baseline)
        for key, decisions in runs.items():
            with self.subTest(readable=key[0], removed=key[1]):
                self.assertEqual(decisions, baseline)


# =====================================================================================================================
# Slice 7's builders (L9d-R15, N8)


def _builder(name: str, base: type, **attrs) -> type:
    """A configured builder: ``base`` with class attributes, and no ``test_`` method."""

    return type(name, (base,), {"__module__": __name__, **attrs})


#: Every ledger-writing scenario of this slice, for slice 7's replay (L9d-R17): (name, builder class, build method,
#: its keyword arguments). Slice 7 mixes a builder into its own test case, runs ``setUp`` and the build method, and
#: replays the ledger the fixture's ``home`` holds; no builder carries a ``test_`` method. ``RequestSet``'s ledgers are
#: built by ``scenario``'s case (``build_requests``) the same way.
BUILDERS = (
    ("no occasion", _builder("NoOccasionBuild", OccasionBuild, BLOCK=NoOccasion.BLOCK), "build_occasion", {}),
    ("migration", _builder("MigrationBuild", OccasionBuild, BLOCK=Migration.BLOCK, EXPECTED=Migration.EXPECTED),
     "build_occasion", {}),
    ("optimization", _builder("OptimizationBuild", OccasionBuild, BLOCK=Optimization.BLOCK,
                              EXPECTED=Optimization.EXPECTED), "build_occasion", {}),
    ("mature tag", _builder("MatureTagBuild", OccasionBuild, BLOCK=MatureTag.BLOCK, EXPECTED=MatureTag.EXPECTED,
                            extra_policy=MatureTag.extra_policy), "build_occasion", {}),
    ("recurrence", RecurrenceBuild, "build_recurrence", {}),
    ("binding", BindBuild, "build_occasion", {}),
    ("coverage", CoverageBuild, "build_occasion", {}),
    ("revert", RevertBuild, "build_revert", {}),
    ("#9 readable", NineReadableBuild, "build_nine", {}),
    ("#17", SeventeenBuild, "build_seventeen", {}),
    ("#21 plan acceptance", PlanAcceptanceBuild, "build_plan_acceptance", {}),
    ("#21 plan acceptance, published", PlanAcceptanceBuild, "build_plan_acceptance", {"published": True}),
    ("#21 subject", SubjectBuild, "build_subject", {}),
    ("#21 subject, published", SubjectBuild, "build_subject", {"published": True}),
    ("A10-R1 unreadable then readable", TransitionBuild, "build_unreadable_then_readable", {}),
    ("A10-R1 readable then unreadable", TransitionBuild, "build_readable_then_unreadable", {}),
    ("route 2", RouteTwoBuild, "build_route_two", {}),
    ("C7", C7Build, "build_c7", {}),
    ("#12 update proposed", CloseoutBuild, "build_closeout", {}),
    ("#12 not material", _builder("NotMaterialBuild", CloseoutBuild, ANSWER=NOT_MATERIAL), "build_closeout", {}),
    ("#18 terms", AmendBuild, "build_amend", {"extra": 'memory = { terms = ["frozen profile"] }'}),
    ("#18 bind", AmendBuild, "build_amend", {"extra": 'memory = { bind = ["FF-001"] }'}),
    ("#13 lessons", LessonBuild, "build_lessons", {}),
    ("#13 request set, readable", RequestSet, "build_requests", {}),
    ("#13 request set, unreadable", _builder("UnreadableRequestSet", RequestSet, READABLE=False), "build_requests",
     {}),
)


class TheBuildersCarryNoTest(unittest.TestCase):
    """N8: slice 7 imports builders, never test classes, so no inherited ``test_*`` method reruns."""

    def test_no_builder_has_a_test_method(self) -> None:
        for name, cls, method, _ in BUILDERS:
            with self.subTest(name):
                self.assertTrue(callable(getattr(cls, method)))
                self.assertEqual([m for m in dir(cls) if m.startswith("test")], [])
