"""Gate-lift step L2e: dependency identities, the memory templates 1-4, route 2's ``HUMAN_ATTENTION``
(``pem.unavailable``) and the waiting route, and route 1's required review item (gate-lift plan §4.2 L2e, readings
R15 and R17; Manual §16.11 (c) templates, (f), (g) derivation side; §10.3; §14.1).

Expected values come from the texts, cited per test, never from running the code under test:
- Manual §16.11 (c) ("``HARD`` ``OBLIGATION`` templates check that every fired occasion has an answer, that the HAS
  dispositions every candidate the recorded brief listed (§16.4), that its basis identities are the accepted
  publication and overlay of the state it was made in, and its freshness (f)"), (f) (the dependency identity;
  "an entry new since then is not" fresh; "After integration the freshness verdict of the integrated enactment stands
  as decided: later memory reopens no closed work, while the obligation's ordinary terms still follow §10.4"), (g)
  ("the reader state that counts is the one in the state the result is evaluated in"; route 1's required review item;
  route 2's ``HUMAN_ATTENTION`` "keyed on the obligation and the cause"; "not dispatched again until the human decides
  or the reader is ``READABLE``"; "After a rejection, the obligation waits for a readable reader"), §10.3, §14.1.
- S-10 item 5 (``dep(e)``, route states, freshness, when checked, §O-6), item 7 (slot schemas: ``widened_search``),
  item 8 (templates 1-4, the routes, which state fixes the cause) and item 9's ``HUMAN_ATTENTION`` row and waiting
  rule, with the cases of ``qualification/ssds80/models/cases_gl_pem.py`` named per test.
- A10 §7 discriminators #2, #3, #5 (without the rebase), #9, #16 (records-only part), #17 and #21 (derivation parts),
  register rows A10-R1 (derivation part) and A10-R4 (derivation part).

Fixture chains go through ``_scenario.Scenario``, which bypasses Admission (DS-001); L3 builds Admission's half
(gate-lift plan §4.3). The waiting-route tests hold only records Admission would admit
under (g): a route-2 result stating an uncertainty is admitted with its never-lost records, its passing judgments and
decisions refused (absent here) until a standing human acceptance is cited. An issued envelope is stored with the
request that carries the result (``issued``), as Admission stores the binding object (R17).
"""

from __future__ import annotations

import hashlib
import json
import unittest
from types import SimpleNamespace

from ssds.admission.request import binding_object
from ssds.core.api.v1 import canonical_json
from ssds.derivation import Workflow, derive
from ssds.derivation.conformance import MEMORY_LEVEL
from ssds.derivation.pem import (AVAILABLE, QUALIFIERS, UNAVAILABLE, Bindings, dependency_identity,
                                 evidence_availability)
from ssds.derivation.workflow import READY, WAITING
from ssds.ledger.read import with_id

from ._fixtures import chain_of, record
from ._scenario import HUMAN, OWNER, agent, attested, content, fresh, judgment
from .test_briefs import renderer
from .test_gate_lift_l2a import PINNED, REPO, ROOT_PATH, SHADOW_3, TODAY, Graph, family, memory, publish
from .test_gate_lift_l2b import PRINCIPAL, REF, PemFlow, recurrences
from .test_gate_lift_l2c import MemFlow, authority, tagged
from .test_routes import SLOTS

UNSET = object()
NONE = {"none": "PEM_UNAVAILABLE"}
GARBAGE = "not a memory\n"  # absorbed over the root: the reader is UNREADABLE (UNPARSEABLE) there
CLOSEOUT = {"answer": "NOT_MATERIAL", "reasoning": REF}


def activation(*answers: tuple[str, bool]) -> list:
    return [{"occasion": occasion, "activates": on, "reason": REF} for occasion, on in answers]


def issued(sc, binding: dict, at: int) -> dict:
    """``binding`` with its task's envelope, issued at position ``at``, stored with the next entry as Admission stores
    the binding object a bound record's ``binding.envelope`` names (``admission.request.binding_object``; R17)."""

    envelope = {"task_id": binding["task"], "obligation_id": binding["obligation"], "role": binding["role"],
                "contract_revision": {}, "governs": {}, "route": "MANUAL", "lineage_class": "ATTESTED_FRESH",
                "input_sessions": [], "issued_at_position": at, "issue_key_id": "issue-key", "predecessors": [],
                "brief": "sha256:" + "0" * 64}
    data = canonical_json(binding_object({"envelope": envelope, "signature": "signature"}))
    digest = "sha256:" + hashlib.sha256(data).hexdigest()
    sc.objects.setdefault(sc.position, {})[digest] = data
    return {**binding, "envelope": digest}


class Flow(MemFlow):
    """``test_gate_lift_l2c.MemFlow`` (an accepted DOCUMENT item writing ``records.md``, ``design`` governing and
    accepted, memory published after genesis), whose results carry an issued envelope."""

    def __init__(self, *blocks, extra: str = 'change_intent = ["rework"]', **kw) -> None:
        super().__init__(*blocks, extra=extra, **kw)
        self.published = [b(self) if callable(b) else b for b in blocks]

    def at(self) -> int:
        """The current head's position: a task issued now."""

        return self.sc.position - 1

    def facts(self, position: int | None = None):
        return self.sc.derive(position, ancestry=Graph(self.sc)).s.pem.facts

    def republish(self, *blocks, **kw) -> None:
        """A new accepted publication: the memory written (absorbed), then accepted."""

        self.sc.absorb({ROOT_PATH: memory(*(b(self) if callable(b) else b for b in blocks), **kw)})
        publish(self.sc)

    def has(self, at: int, *entries: str, **extra) -> dict:
        """A HAS made in the admitted state at ``at``: its basis identities that state's, one row per entry."""

        f = self.facts(at)
        return {"has": REF, "pem_basis": {"accepted_project_state": "c9", "accepted_pem": f.publication,
                                          "candidate_overlay_semantic_candidate": f.overlay or "NONE"},
                "dispositions": [{"id": e, "disposition": "APPLICABLE"} for e in entries], **extra}

    def prepare(self, text: str = "# Records 1\n") -> tuple[str, str, str]:
        """A candidate made on the current head, before it is submitted: (base, candidate, transformation)."""

        base, cand, x, _ = self._candidate({"records.md": text})
        return base, cand, x

    def submit_issued(self, at: int, slots: dict, prepared=None, outcome: str = "COMPLETE", envelope: bool = True,
                      extra=()) -> str:
        """The item's result, issued at ``at``: with a candidate (``prepared`` or made now), or records-only when
        ``prepared`` is False. ``extra`` records are co-submitted in its request."""

        self.counter += 1
        task = f"task-{self.counter}"
        item = self.item()
        target = {"task": task}
        frame = "ADMITTED"
        if prepared is not False:
            base, cand, x = prepared or self.prepare()
            target, frame = {"task": task, "candidate": cand, "transformation": x, "base": base}, {"transformation": x}
        result = record("TASK_RESULT", target=target, outcome=outcome, actor=agent("maker"), actor_class="AGENT",
                        frame=frame, fields={"slots": slots})
        binding = dict(fresh(agent("maker"), task), obligation=item.obligation.id,
                       item={"unit": "plan.work.item", "rev": self.sc.rev("plan.work.item")})
        result["binding"] = issued(self.sc, binding, at) if envelope else binding
        result = with_id(result)
        self.sc.admit(result, *(x(task) if callable(x) else x for x in extra))
        return result["id"]


def hits(w: Workflow, rid: str, cls: str | None = "INCOMPLETE") -> set[tuple[str, str]]:
    """The memory templates' hits on a result, of class ``cls`` (every class when None)."""

    return {(h.template, h.finding) for h in w.conformance(rid).hits
            if h.template in MEMORY_LEVEL and (cls is None or h.cls == cls)}


def templates(w: Workflow, rid: str) -> set[str]:
    return {t for t, _ in hits(w, rid)}


def attention(w: Workflow) -> list:
    return [o for o in w.of_kind("HUMAN_ATTENTION") if o.target.get("pem") == "unavailable"]


def decide(sc, a, outcome: str, actor: str = HUMAN, actor_class: str = "HUMAN") -> dict:
    """An authenticated human's ``HUMAN_DECISION`` on the attention (S-10 item 9: outcomes ``ACCEPT``/``REJECT``)."""

    rec = judgment("HUMAN_DECISION", {"obligation": a.id}, outcome, actor=actor, actor_class=actor_class)
    sc.admit(rec)
    return rec


#: Every memory slot the rework item's result owes (``pem_activation`` for ``mature_change``, ``closeout_learning``),
#: answered: no activation, so no HAS owed.
OWED = {"pem_activation": activation(("mature_change", False)), "closeout_learning": CLOSEOUT}
UNAVAILABLE_SLOTS = {**SLOTS, "pem_activation": NONE, "closeout_learning": NONE}


# ---------------------------------------------------------------------------------------------------------------
# S-10 item 5: the dependency identity (§16.11 (f))


class TheDependencyIdentity(unittest.TestCase):
    """``dep(e)`` at the real owner (``Bindings.dependencies``) across publications: S-10 item 5's cases."""

    def deps(self, f: Flow) -> dict:
        return Bindings.of(f.w().d).dependencies

    def test_the_digest(self) -> None:
        """S-10 item 5: ``SHA-256(JCS([record identity, {the root's five qualifiers}, sorted route states]))``."""

        f = Flow(family("FF-001"))
        facts = f.facts()
        entry = facts.base.entries["FF-001"]
        root = facts.base.root
        from ssds.content import jcs

        expected = "sha256:" + hashlib.sha256(jcs([entry.identity, {k: root[k] for k in QUALIFIERS}, []])).hexdigest()
        self.assertEqual(self.deps(f)["FF-001"], expected)
        self.assertEqual(QUALIFIERS, ("memory_schema_version", "coverage_state", "coverage_basis", "accepted_base",
                                      "candidate_overlay"))
        self.assertEqual(dependency_identity("x", root, ["b", "a"]), dependency_identity("x", root, ["a", "b"]),
                         "sorted route states")

    def test_unrelated_entry_change_stales_none(self) -> None:
        """``unrelated_entry_change_stales_none`` (A10 §7 #5's control; refutes ``whole_file``): a publication changing
        SP-001 alone leaves FF-001's identity."""

        f = Flow(family("FF-001"), family("SP-001", "SUCCESS_PATTERN"))
        before = self.deps(f)
        f.republish(family("FF-001"), family("SP-001", "SUCCESS_PATTERN", state="REVIEW_REQUIRED"))
        after = self.deps(f)
        self.assertEqual(after["FF-001"], before["FF-001"])
        self.assertNotEqual(after["SP-001"], before["SP-001"])

    def test_assessment_change_stales_dependants(self) -> None:
        """``assessment_change_stales_dependants`` (A10 §7 #16; refutes ``listed_fields``): only an evidence assessment
        changes, its id, kind, state, routes, tags and lineage unchanged."""

        assessed = lambda verdict: family("FF-001", extra=f"occurrences:\n  - id: O1\n    assessments:\n"  # noqa: E731
                                                            f"      - id: AS01\n        state: {verdict}\n")
        f = Flow(assessed("CONFIRMED"))
        before = self.deps(f)["FF-001"]
        f.republish(assessed("REFUTED"))
        old, new = (Flow(assessed(v)).facts().base.entries["FF-001"] for v in ("CONFIRMED", "REFUTED"))
        self.assertEqual((old.id, old.kind, old.state, old.owners, old.tags, old.lineage),
                         (new.id, new.kind, new.state, new.owners, new.tags, new.lineage), "the listed fields alike")
        self.assertNotEqual(self.deps(f)["FF-001"], before)

    def test_root_qualifiers_stale_every_dependant(self) -> None:
        """``root_qualifier_change_stales_every_dependant``, ``coverage_state_change_stales`` and
        ``unrelated_change_stales_only_with_root_unchanged`` (§O-6): a root qualifier stales every entry."""

        for name, edit in (("accepted_base", lambda t: t.replace("project_state: abc", "project_state: abd")),
                           ("coverage_state", lambda t: t.replace("coverage_state: PARTIAL",
                                                                  "coverage_state: RECONCILED_FOR_DECLARED_SCOPE")),
                           ("coverage_basis", lambda t: t.replace("coverage_basis: bounded", "coverage_basis: wider"))):
            with self.subTest(name):
                f = Flow(family("FF-001"), family("SP-001", "SUCCESS_PATTERN"))
                before = self.deps(f)
                f.sc.absorb({ROOT_PATH: edit(memory(family("FF-001"), family("SP-001", "SUCCESS_PATTERN")))})
                publish(f.sc)
                after = self.deps(f)
                self.assertTrue(all(after[e] != before[e] for e in ("FF-001", "SP-001")))
        f = Flow(family("FF-001"))
        before = self.deps(f)
        f.sc.absorb({ROOT_PATH: memory(family("FF-001")).replace("reconciled_through: x", "reconciled_through: y")})
        publish(f.sc)
        self.assertEqual(self.deps(f), before, "a root field outside the five qualifies nothing")

    def test_route_state_change_stales(self) -> None:
        """``route_state_change_stales``: the owner binding's state is part of the identity; an accepted owner change
        stales it (CURRENT -> STALE), with no memory change at all."""

        from .test_gate_lift_l2d import B as DESIGN_B
        from .test_gate_lift_l2d import change

        f = Flow(authority())
        before = self.deps(f)["PC-001"]
        self.assertEqual(Bindings.of(f.w().d).states, {"PC-001": "CURRENT"})
        change(f.sc, DESIGN_B)
        self.assertEqual(Bindings.of(f.w().d).states, {"PC-001": "STALE"})
        self.assertNotEqual(self.deps(f)["PC-001"], before)

    def test_evidence_route_availability(self) -> None:
        """S-10 item 5: a local evidence route's availability where retained objects decide it (``REVISION:path``
        exists or does not); external routes excluded (E3); an undecided one left out (R15)."""

        f = Flow(family("FF-001"))
        h, n = f.w().s.h, f.at()
        head = f.sc.head
        cases = {f"{REPO}@{head}:records.md": AVAILABLE, f"{REPO}@{head}:nowhere.md": UNAVAILABLE,
                 f"other/repo@{head}:records.md": None, f"{REPO}@{'f' * 40}:records.md": None, "not a route": None}
        for text, expected in cases.items():
            with self.subTest(text):
                self.assertEqual(evidence_availability(h, n, text, (REPO,), False), expected)
        self.assertIsNone(evidence_availability(h, n, f"{REPO}@{head}:records.md", (REPO,), True), "a foreign root's")
        graphless = f.sc.derive().s.h  # no ancestry: no revision is located, so availability is undecided (R15)
        self.assertIsNone(evidence_availability(graphless, n, f"{REPO}@{head}:records.md", (REPO,), False))

    def test_evidence_availability_is_in_the_identity(self) -> None:
        """A decided availability enters ``dep(e)``; an external or undecided route does not (S-10 item 5, R15)."""

        def flow(route: str) -> Flow:
            f = Flow(lambda f: family("FF-001", extra=f"evidence:\n  - {route.format(head=f.sc.head)}\n"))
            return f

        f = flow(f"{REPO}@{{head}}:records.md")
        (entry,) = [e for e in f.w().s.pem.listed if e.id == "FF-001"]
        self.assertEqual(len(entry.base.evidence), 1, "read by the analyzer")
        self.assertTrue(entry.base.evidence[0].startswith(f"{REPO}@") and entry.base.evidence[0].endswith(":records.md"))
        states = Bindings.of(f.w().d).route_states(entry)
        self.assertEqual(states, (f"evidence:{entry.base.evidence[0]}:AVAILABLE",))
        for route in (f"other/repo@{{head}}:records.md", f"{REPO}@{'f' * 40}:records.md"):
            with self.subTest(route):
                g = flow(route)
                (e,) = [x for x in g.w().s.pem.listed if x.id == "FF-001"]
                self.assertEqual(Bindings.of(g.w().d).route_states(e), ())

    def test_in_a_frame_the_shown_version(self) -> None:
        """In a frame an entry the overlay changes has its overlay version's record identity (the version a brief
        shows, marked): the candidate's own memory change is part of the identity there."""

        from .test_gate_lift_l2a import based

        f = Flow(family("FF-001"), family("SP-001", "SUCCESS_PATTERN"))
        overlay = memory(family("FF-001", state="REVIEW_REQUIRED"), family("SP-001", "SUCCESS_PATTERN"),
                         overlay=based(f.sc))
        f.submit_issued(f.at(), {**SLOTS, **OWED}, f._candidate({ROOT_PATH: overlay})[:3])
        w = f.w()
        x = [r for r in w.s.of_kind("TASK_RESULT")][-1]
        framed = w.d.frame_support(w.s.record(x)["target"]["transformation"])
        here, there = Bindings.of(w.d).dependencies, Bindings.of(framed).dependencies
        self.assertEqual(framed.s.pem.facts.state, "READABLE")
        self.assertNotEqual(there["FF-001"], here["FF-001"])
        self.assertEqual(there["SP-001"], here["SP-001"])

    def test_external_owner_routes_are_excluded(self) -> None:
        """S-10 item 5: "External routes are excluded (E3)": an owner route naming another source adds no route
        state, so ``dep(e)`` is its record identity and the qualifiers alone; nor does a foreign root's."""

        f = Flow(lambda f: family("PC-001", "PRESERVATION_CAPABILITY", binding="AUTHORITY_BOUND",
                                  extra=f"authority_owner: other/repo@{f.sc.head}:design.md\n"))
        w = f.w()
        (entry,) = [e for e in w.s.pem.listed if e.id == "PC-001"]
        self.assertEqual(Bindings.of(w.d)._binding_state(entry), "EXTERNAL", "the control: its route is external")
        self.assertEqual(Bindings.of(w.d).route_states(entry), ())
        self.assertEqual(Bindings.of(w.d).dependencies["PC-001"],
                         dependency_identity(entry.base.identity, w.s.pem.facts.base.root, ()))
        g = Flow(authority(), repositories=("another/declared",))  # the root's repository undeclared: foreign
        w = g.w()
        (entry,) = [e for e in w.s.pem.listed if e.id == "PC-001"]
        self.assertTrue(w.s.pem.facts.foreign)
        self.assertEqual(Bindings.of(w.d).route_states(entry), ())

    def test_nested_evidence_routes_are_read(self) -> None:
        """The validator's material-route names (S-10 §O-3's reading): evidence nested under an occurrence's
        assessment, its cause evidence and a maturity obligation are collected, an owner route is not."""

        from ssds.analyzers.pem import evidence_routes

        row = {"evidence": ["a@r:x.md"], "authority_owner": "o@r:owner.md",
               "occurrences": [{"assessments": [{"evidence": ["b@r:y.md"]}], "cause_evidence": ["c@r:z.md"]}],
               "maturity_basis": {"obligations": [{"evidence": ["d@r:w.md", "a@r:x.md"]}]}}
        self.assertEqual(evidence_routes(row), ("a@r:x.md", "b@r:y.md", "c@r:z.md", "d@r:w.md"))
        f = Flow(lambda f: family("FF-001", extra=f"occurrences:\n  - id: O1\n    assessments:\n      - id: AS01\n"
                                                  f"        evidence:\n          - {REPO}@{f.sc.head}:nowhere.md\n"))
        w = f.w()
        (entry,) = [e for e in w.s.pem.listed if e.id == "FF-001"]
        self.assertEqual(Bindings.of(w.d).route_states(entry),
                         (f"evidence:{REPO}@{entry.base.evidence[0].split('@')[1]}:UNAVAILABLE",))

    def test_unreadable_derives_none(self) -> None:
        f = Flow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: GARBAGE})
        self.assertIsNone(self.deps(f))



# ---------------------------------------------------------------------------------------------------------------
# S-10 item 8: templates 1-4 at the conformance owner (§16.11 (c), (f), (g))

#: A rework item binding nothing, its terms matching ``SP-001``; ``PC-001`` owner-bound through ``design``.
TERMS = 'change_intent = ["rework"]\nmemory = { terms = ["solver"] }'


def blocks() -> tuple:
    return (authority(), tagged("SP-001", "solver"), tagged("SP-002", "other"))


class TemplateOne(unittest.TestCase):
    """``pem_occasions_answered``: one answer per fired assessment occasion (§16.11 (c))."""

    def run_with(self, answers) -> set[str]:
        f = Flow(family("FF-001"))
        rid = f.submit_issued(f.at(), {**SLOTS, "pem_activation": answers, "closeout_learning": CLOSEOUT})
        return {finding for t, finding in hits(f.w(), rid) if t == "OBLIGATION.pem_occasions_answered"}

    def test_one_answer_per_fired_occasion(self) -> None:
        self.assertEqual(self.run_with(activation(("mature_change", False))), set())

    def test_missing_answer_fails(self) -> None:
        """``missing_answer_fails``: the fired ``mature_change`` unanswered."""

        self.assertEqual(self.run_with(activation(("migration", False))),
                         {"fired occasion mature_change has no answer", "occasion migration did not fire"})

    def test_duplicate_answers_fail(self) -> None:
        """``duplicate_answers_fail``: exactly one answer per fired occasion."""

        self.assertEqual(self.run_with(activation(("mature_change", False), ("mature_change", True))),
                         {"occasion mature_change answered 2 times"})

    def test_a_candidate_only_occasion_is_checked_at_conformance(self) -> None:
        """S-10 item 8: "An occasion fired only on the candidate (revert, restoration) is checked at conformance": a
        candidate restoring ``records.md`` to an earlier admitted revision fires ``revert_restoration`` there."""

        f = Flow(family("FF-001"))
        earlier = f.sc.files["records.md"]
        f.sc.absorb({"records.md": "# Records changed\n"})
        rid = f.submit_issued(f.at(), {**SLOTS, "pem_activation": activation(("mature_change", False)),
                                       "closeout_learning": CLOSEOUT}, f.prepare(earlier))
        self.assertIn(("OBLIGATION.pem_occasions_answered", "fired occasion revert_restoration has no answer"),
                      hits(f.w(), rid))
        rid = f.submit_issued(f.at(), {**SLOTS, "pem_activation": activation(("mature_change", False),
                                                                             ("revert_restoration", False)),
                                       "closeout_learning": CLOSEOUT}, f.prepare(earlier))
        self.assertEqual(hits(f.w(), rid), set())


class TemplateTwo(unittest.TestCase):
    """``has_coverage_basis`` against the recorded brief (R17; A10 §7 #3)."""

    def flow(self, *extra_blocks, extra: str = TERMS) -> Flow:
        return Flow(*blocks(), *extra_blocks, extra=extra)

    def slots(self, has: dict) -> dict:
        return {**SLOTS, "pem_activation": activation(("mature_change", True)), "closeout_learning": CLOSEOUT,
                "historical_applicability": has}

    def test_the_recorded_brief_lists_what_the_dispatcher_rendered(self) -> None:
        f = self.flow()
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001")))
        w = f.w()
        self.assertEqual(w.conformance(rid).recorded, (("PC-001", "SP-001"), 0))
        self.assertEqual(w.conformance(rid).recorded[0], w.briefing.memory(f.item().obligation).candidates.ids)
        self.assertEqual(hits(w, rid), set())

    def test_coverage_against_recorded_brief(self) -> None:
        """``coverage_against_recorded_brief`` (A10 §7 #3): a HAS missing a listed candidate fails; an entry that
        became a candidate after issue is freshness's, not coverage's."""

        f = self.flow()
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001")))
        self.assertEqual({x for x in hits(f.w(), rid) if x[0] == "OBLIGATION.has_coverage_basis"},
                         {("OBLIGATION.has_coverage_basis", "listed candidate SP-001 has no disposition")})
        f = self.flow()
        k = f.at()
        prepared = f.prepare()
        f.republish(*f.published, tagged("SP-003", "solver"))
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001")), prepared)
        self.assertEqual(hits(f.w(), rid), {("OBLIGATION.has_fresh", "SP-003: new since the HAS's basis")})

    def test_a_recomputed_set_is_never_used(self) -> None:
        """Never a recomputed set (§16.11 (c), S-10 item 8): after issue SP-001 stops matching the terms; the recorded
        brief listed it, so the HAS still owes its row. The present brief's set differs, the control."""

        f = self.flow()
        k = f.at()
        prepared = f.prepare()
        f.republish(authority()(f), tagged("SP-001", "elsewhere"), tagged("SP-002", "other"))
        o = f.item().obligation
        self.assertEqual(f.w().briefing.memory(o).candidates.ids, ("PC-001",), "recomputed now: SP-001 gone")
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001")), prepared)
        self.assertIn(("OBLIGATION.has_coverage_basis", "listed candidate SP-001 has no disposition"), hits(f.w(), rid))

    def test_basis_identity(self) -> None:
        """``basis_identity_checks_overlay_and_project_state`` and ``basis_identity_canonical_fields``: the accepted
        publication and overlay identity of the state the HAS was made in (the issue state, R17)."""

        f = self.flow()
        k = f.at()
        good = f.has(k, "PC-001", "SP-001")
        for name, basis, finding in (
                ("another publication", {"accepted_pem": "sha256:" + "1" * 64},
                 f"accepted_pem is not the accepted publication of the state the HAS was made in ({f.facts(k).publication})"),
                ("an overlay", {"candidate_overlay_semantic_candidate": "sha256:" + "2" * 64},
                 "the overlay identity is not that of the state the HAS was made in (NONE)")):
            with self.subTest(name):
                has = {**good, "pem_basis": {**good["pem_basis"], **basis}}
                rid = f.submit_issued(k, self.slots(has))
                self.assertEqual(hits(f.w(), rid), {("OBLIGATION.has_coverage_basis", finding)})
        # the state it was made in, not the evaluated one: a later publication leaves the basis identity right
        prepared = f.prepare()
        f.republish(*f.published, family("FF-009"))
        rid = f.submit_issued(k, self.slots(good), prepared)
        self.assertEqual({x for x in hits(f.w(), rid) if x[0] == "OBLIGATION.has_coverage_basis"}, set())

    def test_the_overlay_of_the_state_it_was_made_in(self) -> None:
        """A candidate's own memory change is its basis's overlay (``candidate_overlay_semantic_candidate``)."""

        from .test_gate_lift_l2a import based

        # the candidate also writes memory, outside its write scope: a VIOLATION, but the memory templates run too
        f = Flow(family("FF-001"), extra='change_intent = ["rework"]\nmemory = { bind = ["FF-001"] }')
        k = f.at()
        overlay_text = memory(family("FF-001"), family("FF-002"), overlay=based(f.sc))
        base, cand, x, _ = f._candidate({"records.md": "# Records 1\n", ROOT_PATH: overlay_text})
        frame_overlay = f.sc.view(cand).rev("pem")
        good = f.has(k, "FF-001")
        has = {**good, "pem_basis": {**good["pem_basis"], "candidate_overlay_semantic_candidate": frame_overlay}}
        rid = f.submit_issued(k, self.slots(has), (base, cand, x))
        self.assertEqual({x_ for x_ in hits(f.w(), rid) if x_[0] == "OBLIGATION.has_coverage_basis"}, set())
        rid = f.submit_issued(k, self.slots(good), (base, cand, x))
        self.assertIn(("OBLIGATION.has_coverage_basis",
                       f"the overlay identity is not that of the state the HAS was made in ({frame_overlay})"),
                      hits(f.w(), rid))

    def test_widened_search_on_a_truncation(self) -> None:
        """S-10 item 7: ``widened_search`` "required iff the brief showed a truncation"."""

        f = Flow(*(tagged(f"SP-{i:03d}", "solver") for i in range(3)), extra=TERMS,
                 pem_policy="match_cap = 2\n")
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "SP-000", "SP-001")))
        self.assertEqual(f.w().conformance(rid).recorded, (("SP-000", "SP-001"), 1))
        self.assertEqual(hits(f.w(), rid), {("OBLIGATION.has_coverage_basis",
                                             "the recorded brief showed a truncation: widened_search is required")})
        rid = f.submit_issued(k, self.slots(f.has(k, "SP-000", "SP-001", widened_search=False)))
        self.assertEqual(hits(f.w(), rid), set())

    def test_no_stored_envelope_fails_closed(self) -> None:
        """R17: without the issued envelope the recorded brief is unknown; coverage and freshness cannot be
        established (never a recomputed set in its place)."""

        f = self.flow()
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001")), envelope=False)
        self.assertEqual(templates(f.w(), rid), {"OBLIGATION.has_coverage_basis", "OBLIGATION.has_fresh"})

    def test_binding_owes_has_assessment_false_does_not(self) -> None:
        """``binding_owes_has_assessment_false_does_not`` (A10 §7 #2): ``memory.bind`` owes the HAS whatever
        ``pem_activation`` says, and the templates judge it; all-false assessments owe none and get no HAS hit."""

        f = Flow(family("FF-001"), extra='change_intent = ["rework"]\nmemory = { bind = ["FF-001"] }')
        k = f.at()
        rid = f.submit_issued(k, {**SLOTS, **OWED})
        w = f.w()
        self.assertIn("historical_applicability", w.conformance(rid).memory_slots)
        self.assertEqual(w.conformance(rid).recorded, (("FF-001",), 0))
        rid = f.submit_issued(k, {**SLOTS, **OWED, "historical_applicability": f.has(k, "FF-001")})
        self.assertEqual(hits(f.w(), rid), set())
        g = Flow(family("FF-001"))
        rid = g.submit_issued(g.at(), {**SLOTS, **OWED})
        self.assertNotIn("historical_applicability", g.w().conformance(rid).memory_slots)
        self.assertEqual(hits(g.w(), rid, None) & {("OBLIGATION.has_fresh", ""), ("OBLIGATION.has_coverage_basis", "")},
                         {("OBLIGATION.has_fresh", ""), ("OBLIGATION.has_coverage_basis", "")}, "run, and clean")


class TemplateThree(unittest.TestCase):
    """``has_fresh`` (S-10 item 5; §16.11 (f)): checked in the state the result is evaluated in."""

    def slots(self, has: dict) -> dict:
        return {**SLOTS, "pem_activation": activation(("mature_change", True)), "closeout_learning": CLOSEOUT,
                "historical_applicability": has}

    def test_fresh(self) -> None:
        f = Flow(*blocks(), family("FF-001"), extra=TERMS)
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001", "FF-001")))
        self.assertEqual(hits(f.w(), rid), set())

    def test_a_dispositioned_entry_changed_before_integration(self) -> None:
        """A10 §7 #5 (without the rebase) and #16: an accepted change to a dispositioned entry's assessment after the
        result's admission and before integration makes the candidate INCOMPLETE in its frame at the head; an
        unrelated entry's change makes nothing stale. The next iteration's brief names the entry (§16.11 (f))."""

        f = Flow(*blocks(), family("FF-001"), family("FF-002"), extra=TERMS)
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001", "FF-001")))
        self.assertEqual(hits(f.w(), rid), set())
        f.republish(*blocks(), family("FF-001"), family("FF-002", extra="guidance: tighter\n"))
        self.assertEqual(hits(f.w(), rid), set(), "an unrelated entry's change stales none")
        f.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"), family("FF-002", extra="guidance: tighter\n"))
        self.assertEqual(hits(f.w(), rid), {("OBLIGATION.has_fresh", "FF-001: its dependency identity changed since "
                                                                     "the HAS's basis")})
        w = f.w()
        # INCOMPLETE; not a DISCREPANCY, since it arose only after admission (SD-152; test_gate_lift_l3b.SD152)
        self.assertIn("INCOMPLETE", w.conformance(rid).classes)
        brief = renderer(w).brief(f.item().obligation).text
        self.assertIn("FF-001: its dependency identity changed", brief, "the next iteration's brief names it")

    def test_new_candidate_stales(self) -> None:
        """``new_candidate_stales`` (A10 §7 #5; refutes ``dispositioned_only``)."""

        f = Flow(*blocks(), extra=TERMS)
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001")))
        f.republish(*f.published, tagged("SP-003", "solver"))
        self.assertEqual(hits(f.w(), rid), {("OBLIGATION.has_fresh", "SP-003: new since the HAS's basis")})

    def test_unreadable_at_evaluation_not_fresh(self) -> None:
        """``unreadable_at_evaluation_not_fresh`` (§16.11 (g)): the evaluated state decides."""

        f = Flow(*blocks(), extra=TERMS)
        k = f.at()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001")))
        f.sc.absorb({ROOT_PATH: GARBAGE})
        self.assertEqual(templates(f.w(), rid), {"OBLIGATION.has_fresh"})

    def test_unreadable_is_not_fresh_even_with_nothing_to_compare(self) -> None:
        """S-10 item 5: fresh "iff the reader is ``READABLE`` there" first: a HAS dispositioning nothing, with no
        candidate derivable while ``UNREADABLE``, is still not fresh."""

        f = Flow(family("FF-001"))
        k = f.at()
        f.sc.absorb({ROOT_PATH: GARBAGE})
        rid = f.submit_issued(k, self.slots(f.has(k)), prepared=False)
        self.assertIn(("OBLIGATION.has_fresh", "the reader is UNREADABLE (UNPARSEABLE) in the evaluated state: "
                                               "freshness cannot be established (§16.11 (g))"), hits(f.w(), rid))

    def test_integrated_verdict_stands(self) -> None:
        """``integrated_verdict_stands`` ("historical integrated freshness"; refutes ``re_evaluate``, A10-R1): after
        integration a later memory-only advance reopens nothing: the conformance and the discharge stand."""

        f = Flow(*blocks(), family("FF-001"), extra=TERMS)
        k = f.at()
        prepared = f.prepare()
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001", "FF-001")), prepared)
        _, cand, x = prepared
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        w = f.w()
        before = (w.conformance(rid).hits, f.item().route.route, f.item().discharge())
        self.assertEqual(before[1:], ("discharged", "DISCHARGED"))
        f.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"), tagged("SP-003", "solver"))
        w = f.w()
        self.assertEqual((w.conformance(rid).hits, f.item().route.route, f.item().discharge()), before)
        self.assertEqual(f.w().s.pem.facts.state, "READABLE")

    def test_a_later_tag_match_owes_an_integrated_result_nothing(self) -> None:
        """Templates 1-4 are "evaluated with the PEM facts of the state the result is evaluated in" (S-10 item 8): an
        integrated result's occasions and owed slots are read there too, so a later publication whose new entry
        matches the item's terms (``policy:tag_match``, C1) owes it no new answer and reopens nothing."""

        f = Flow(family("FF-001"), extra=TERMS, pem_policy='triggers = ["tag_match"]\n')
        prepared = f.prepare()
        rid = f.submit_issued(f.at(), {**SLOTS, **OWED}, prepared)
        _, cand, x = prepared
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        c = f.w().conformance(rid)
        before = (c.occasions, c.memory_slots, c.hits)
        self.assertNotIn("policy:tag_match", before[0])
        f.republish(family("FF-001"), tagged("SP-009", "solver"))
        self.assertIn("policy:tag_match", f.item().occasions, "the control: the item's occasion fires now")
        c = f.w().conformance(rid)
        self.assertEqual((c.occasions, c.memory_slots, c.hits), before)

    def test_a_later_output_change_takes_its_ordinary_route(self) -> None:
        """§16.11 (f): "the obligation's ordinary terms still follow §10.4": an absorbed change moving the integrated
        output re-dispatches the item as drift, whatever memory holds."""

        f = Flow(*blocks(), family("FF-001"), extra=TERMS)
        k = f.at()
        prepared = f.prepare()
        f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001", "FF-001")), prepared)
        _, cand, x = prepared
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        f.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"))
        f.sc.absorb({"records.md": "# Records rewritten\n"})
        item = f.item()
        self.assertTrue(item.moved)
        self.assertEqual(item.route.route, "re-dispatch")

    def test_records_only_result_at_its_admission(self) -> None:
        """A10 §7 #16's records-only part and S-10 item 5's "for a result without a candidate, at the admitted head
        at admission": a change between issue and admission stales it; one after admission changes nothing."""

        f = Flow(*blocks(), family("FF-001"), extra=TERMS)
        k = f.at()
        f.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"))
        rid = f.submit_issued(k, self.slots(f.has(k, "PC-001", "SP-001", "FF-001")), prepared=False)
        self.assertEqual(hits(f.w(), rid), {("OBLIGATION.has_fresh",
                                             "FF-001: its dependency identity changed since the HAS's basis")})
        g = Flow(*blocks(), family("FF-001"), extra=TERMS)
        k = g.at()
        rid = g.submit_issued(k, self.slots(g.has(k, "PC-001", "SP-001", "FF-001")), prepared=False)
        g.republish(*blocks(), family("FF-001", extra="guidance: tighter\n"))
        self.assertEqual(hits(g.w(), rid), set(), "never re-evaluated after its admission")


class AMovedRootReopensNothing(unittest.TestCase):
    """B1 of L2e/L2f's check: whether memory is owed is read in the state the result is evaluated in (§14.1: for a
    result without a candidate, "the PEM facts of the admitted head at its admission"; S-10 items 5 and 8): a later
    deletion of the root file (R14's default: no PEM root) neither retires an owed slot nor an open decision."""

    def test_an_item_result(self) -> None:
        f = Flow(family("FF-001"))
        rid = f.submit_issued(f.at(), dict(SLOTS), prepared=False)  # owed pem_activation and closeout left empty
        c = f.w().conformance(rid)
        before = (c.classes, c.memory_slots, f.item().route.route, c.hits)
        self.assertIn("INCOMPLETE", before[0])
        self.assertTrue(before[2].startswith("COORDINATE:conformance:"))
        self.assertTrue({h.template for h in before[3]} >= set(MEMORY_LEVEL), "the templates ran")
        del f.sc.files[ROOT_PATH]
        f.sc.absorb({})
        w = f.w()
        self.assertIsNone(w.s.pem.named, "the control: no PEM root now")
        c = w.conformance(rid)
        self.assertEqual((c.classes, c.memory_slots, f.item().route.route, c.hits), before)

    def test_a_principals_result(self) -> None:
        """The same for a coordination result bound to a recurrence decision (its system contract's slots)."""

        f = PemFlow(budget=5)
        for n in (1, 2):
            f.result(f"# Records {n}\n", {"claims": []}, "PARTIAL")
        (found,) = recurrences(f.w(), "template")
        rid = principal_result(f, found, {"claims": []})
        before = f.w().conformance(rid).hits
        self.assertIn(("OBLIGATION.slots_filled", "required slot pem_activation is empty or missing"),
                      {(h.template, h.finding) for h in before})
        del f.sc.files[ROOT_PATH]
        f.sc.absorb({})
        w = f.w()
        self.assertIsNone(w.s.pem.named)
        self.assertEqual(w.conformance(rid).hits, before)


    def delete_root(self, f) -> None:
        del f.sc.files[ROOT_PATH]
        f.sc.absorb({})

    def test_an_open_update_proposal(self) -> None:
        """An unanswered ``pem.update_proposed`` stays derived: whether its result owed ``closeout_learning`` is read
        where that result is evaluated (S-10 item 10)."""

        f = Flow(family("FF-001"))
        f.submit_issued(f.at(), {**SLOTS, **OWED, "closeout_learning": {"answer": "UPDATE_PROPOSED", "reasoning": REF,
                                                                         "proposal": REF}}, prepared=False)
        proposal = lambda w: [o for o in w.of_kind("COORDINATE") if o.target.get("pem") == "update_proposed"]  # noqa
        before = proposal(f.w())
        self.assertEqual(len(before), 1)
        self.delete_root(f)
        w = f.w()
        self.assertIsNone(w.s.pem.named)
        self.assertEqual(proposal(w), before)

    def test_route_ones_required_review_item(self) -> None:
        """An integrated route-1 result's uncertainty and the review item it gives its work's review stand, its
        cause read in the frame its integration fixed (S-10 item 8)."""

        from ssds.derivation.workflow import make

        f = Flow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: GARBAGE})
        base, cand, x = f.prepare()
        rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, (base, cand, x))
        f.integrate(x, cand)
        review = make("REVIEW", {"transformation": x})
        found = {"obligation": f.item().obligation.id, "cause": "UNPARSEABLE"}
        w = f.w()
        before = (w.conformance(rid).uncertainty, w.briefing.memory_uncertainties(review))
        self.assertEqual(before, ((found["obligation"], "UNPARSEABLE"), [found]))
        self.delete_root(f)
        w = f.w()
        self.assertIsNone(w.s.pem.named)
        self.assertEqual((w.conformance(rid).uncertainty, w.briefing.memory_uncertainties(review)), before)

    def test_an_answered_judgment_obligation_gets_no_attention(self) -> None:
        """The attention is derived only while its obligation is open: a ``PLAN_ACCEPT`` the human answered (here
        ``REJECTED``, so the plan stays uncovered and the obligation derived) gets none while the reader is still
        unreadable."""

        f = ReviewerResult.Unaccepted()
        (pa,) = f.w().of_kind("PLAN_ACCEPT")
        f.sc.absorb({ROOT_PATH: GARBAGE})
        ReviewerResult().reviewer(f, pa)
        self.assertEqual(len(attention(f.w())), 1)
        objective, item = f.sc.rev("plan.work.objective"), f.sc.rev("plan.work.item")
        f.sc.admit(*attested(judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "REJECTED", actor=OWNER,
                                      basis=[content("plan.work.objective", objective),
                                             content("plan.work.item", item, "PLAN_CONTROL")],
                                      # keys in canonical order, as a record read from the ledger carries them
                                      fields={"objective": {"rev": objective, "unit": "plan.work.objective"},
                                              "items": [{"rev": item, "unit": "plan.work.item"}]})))
        w = f.w()
        self.assertEqual([o.id for o in w.of_kind("PLAN_ACCEPT")], [pa.id], "the control: still derived")
        self.assertIsNotNone(w.answer(pa), "and answered")
        self.assertEqual(w.s.pem.facts.state, "UNREADABLE")
        self.assertEqual(attention(w), [])

    def test_a_discharged_item_gets_no_attention(self) -> None:
        """A discharged item's later route-2 result stating an uncertainty derives no attention."""

        f = Flow(family("FF-001"))
        base, cand, x = f.prepare()
        f.submit_issued(f.at(), {**SLOTS, **OWED}, (base, cand, x))
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        f.sc.absorb({ROOT_PATH: GARBAGE})
        rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared=False)
        w = f.w()
        self.assertEqual(f.item().discharge(), "DISCHARGED", "the control: discharged")
        self.assertEqual(w.conformance(rid).uncertainty, (f.item().obligation.id, "UNPARSEABLE"))
        self.assertEqual(w.conformance(rid).route, 2)
        self.assertEqual(attention(w), [])

class TemplateFour(unittest.TestCase):
    """``pem_unavailable_reason`` (A10 §7 #9; ``pem_unavailable_only_while_unreadable``)."""

    def test_refused_while_readable(self) -> None:
        f = Flow(family("FF-001"))
        rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS)
        self.assertEqual(hits(f.w(), rid), {
            ("OBLIGATION.pem_unavailable_reason", f"{slot} is NONE with PEM_UNAVAILABLE while the reader is not "
                                                  "UNREADABLE in the evaluated state")
            for slot in ("closeout_learning", "pem_activation")})
        self.assertIsNone(f.w().conformance(rid).uncertainty, "no uncertainty is stated")
        self.assertEqual(attention(f.w()), [])

    def test_accepted_while_unreadable(self) -> None:
        for cause, text in (("UNPARSEABLE", GARBAGE), ("UNSUPPORTED_SCHEMA", memory(family("FF-001"), schema="2"))):
            with self.subTest(cause):
                f = Flow(family("FF-001"))
                f.sc.absorb({ROOT_PATH: text})
                rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS)
                w = f.w()
                self.assertEqual(hits(w, rid), set())
                self.assertTrue(w.conformance(rid).clean)
                self.assertEqual(w.conformance(rid).uncertainty, (f.item().obligation.id, cause))

    def test_a_carried_slot_owed_by_nothing(self) -> None:
        """Template 4 judges a memory slot the result carries though it owes none: ``PEM_UNAVAILABLE`` while
        ``READABLE`` is no corroborated claim, owed or not."""

        f = Flow(family("FF-001"), extra="")
        rid = f.submit_issued(f.at(), {**SLOTS, "pem_activation": NONE})
        w = f.w()
        self.assertEqual(w.conformance(rid).memory_slots, frozenset(), "owed: none")
        self.assertEqual(templates(w, rid), {"OBLIGATION.pem_unavailable_reason"})

    def test_an_item_owing_no_slot_proceeds(self) -> None:
        """A10 §7 #9: an item owing no PEM slot proceeds while memory is unreadable."""

        f = Flow(family("FF-001"), extra="")
        f.sc.absorb({ROOT_PATH: GARBAGE})
        w = f.w()
        self.assertEqual(f.item().readiness().state, READY)
        rid = f.submit_issued(f.at(), SLOTS)
        self.assertEqual(f.w().conformance(rid).memory_slots, frozenset())
        self.assertEqual(hits(f.w(), rid, None), set(), "no memory template runs")
        self.assertTrue(f.w().conformance(rid).clean)
        del w



# ---------------------------------------------------------------------------------------------------------------
# S-10 item 8's routes, item 9's HUMAN_ATTENTION row and the waiting rule (§16.11 (g), §10.3)


def principal_result(f, decision, slots: dict, decline: bool = False, basis=()) -> str:
    """The principal's records-only result on ``decision``; its ``DECLINE`` co-submitted only when Admission would
    admit it (``decline``), citing ``basis``."""

    f.counter += 1
    task = f"coord-{f.counter}"
    binding = fresh(PRINCIPAL, task, obligation=decision.id, role="PRINCIPAL")
    result = record("TASK_RESULT", target={"task": task}, outcome="COMPLETE", actor=PRINCIPAL, actor_class="AGENT",
                    fields={"slots": slots})
    result["binding"] = binding
    result = with_id(result)
    records = [result]
    if decline:
        records.insert(0, judgment("COORDINATION_DECISION", {"records": [decision.id]}, "DECLINE", actor=PRINCIPAL,
                                   actor_class="AGENT", binding=binding, fields={"tasks": []}, basis=list(basis)))
    f.sc.admit(*records)
    return result["id"]


def standing(rid: str) -> dict:
    return {"mode": "standing", "target": {"record": rid}, "class": "EXACT"}


class TheRoutePredicate(unittest.TestCase):
    """``route_predicate`` (refutes ``candidate_only``): route 1 iff the result carries a candidate and its request
    carries no passing judgment or principal decision of its task; route 2 for every other result."""

    def test_route_predicate(self) -> None:
        f = Flow(family("FF-001"))
        k = f.at()
        with_candidate = f.submit_issued(k, {**SLOTS, **OWED})
        records_only = f.submit_issued(k, {**SLOTS, **OWED}, prepared=False)
        decided = f.submit_issued(k, {**SLOTS, **OWED}, extra=(lambda task: judgment(
            "COORDINATION_DECISION", {"records": ["sha256:" + "9" * 64]}, "DECLINE", actor=agent("maker"),
            actor_class="AGENT", binding=fresh(agent("maker"), task), fields={"tasks": []}),))
        w = f.w()
        self.assertEqual([w.conformance(r).route for r in (with_candidate, records_only, decided)], [1, 2, 2])


class APassingJudgmentMakesRouteTwo(unittest.TestCase):
    def test_a_co_submitted_passing_judgment(self) -> None:
        """S-10 item 8, (g)(1): route 1 needs a result that "carries no passing judgment or principal decision": a
        passing judgment of its task co-submitted makes it route 2; an adverse one does not."""

        f = Flow(family("FF-001"))
        k = f.at()

        def judged(outcome: str):
            return lambda task: judgment("ACCEPTANCE", f.sc.triple("design"), outcome, actor=agent("maker"),
                                         actor_class="AGENT", binding=fresh(agent("maker"), task),
                                         basis=[content("design", f.sc.rev("design"))])

        passing_ = f.submit_issued(k, {**SLOTS, **OWED}, extra=(judged("PASS"),))
        adverse = f.submit_issued(k, {**SLOTS, **OWED}, extra=(judged("FAIL"),))
        w = f.w()
        self.assertEqual([w.conformance(r).route for r in (passing_, adverse)], [2, 1])


class RouteTwoWithACandidate(unittest.TestCase):
    """S-10 item 8: "A coordination result whose ``AMEND`` decision brings its plan-unit candidate is therefore route
    2"; "On route 2, the cause in the admitted head at the result's admission keys ``HUMAN_ATTENTION``": the frame's
    cause (its candidate breaks the root) is not the one; and its review carries no required review item."""

    def test_route_two_cause(self) -> None:
        f = Flow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: memory(*f.published, schema="2")})  # the admitted head: UNSUPPORTED_SCHEMA
        base, cand, x, _ = f._candidate({"records.md": "# Records 1\n", ROOT_PATH: GARBAGE})  # its frame: UNPARSEABLE
        rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, (base, cand, x), extra=(lambda task: judgment(
            "COORDINATION_DECISION", {"records": ["sha256:" + "9" * 64]}, "DECLINE", actor=agent("maker"),
            actor_class="AGENT", binding=fresh(agent("maker"), task), fields={"tasks": []}),))
        w = f.w()
        c = w.conformance(rid)
        self.assertEqual((c.route, c.uncertainty), (2, (f.item().obligation.id, "UNSUPPORTED_SCHEMA")))
        self.assertEqual([a.params for a in attention(w)], [{"cause": "UNSUPPORTED_SCHEMA"}])

    def test_no_review_item_on_route_two(self) -> None:
        f = Flow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: GARBAGE})
        prepared = f.prepare()
        f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared, extra=(lambda task: judgment(
            "COORDINATION_DECISION", {"records": ["sha256:" + "9" * 64]}, "DECLINE", actor=agent("maker"),
            actor_class="AGENT", binding=fresh(agent("maker"), task), fields={"tasks": []}),))
        w = f.w()
        reviews = [o for o in w.of_kind("REVIEW") if o.target.get("transformation") == prepared[2]]
        self.assertTrue(reviews, "REVIEW(X) is derived on its clean conformance")
        self.assertEqual([w.briefing.memory_uncertainties(o) for o in reviews], [[]])
        self.assertEqual(len(attention(w)), 1, "the human's instead")


class TheWaitingRoute(unittest.TestCase):
    """``waiting_route`` (S-10 item 9: "While a route-2 uncertainty is unaccepted, the obligation is waiting on the
    human and is not dispatched. After ``ACCEPT`` it is ready ... After ``REJECT``, or with no decision, it is ready
    again once the reader is ``READABLE``; no route to that is derived"), ``records_only_passing_refused_until_human``
    (the attention keyed on obligation and cause), at the item obligation of a records-only result."""

    def stated(self, text: str = GARBAGE) -> tuple[Flow, str]:
        f = Flow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: text})
        rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared=False)
        return f, rid

    def recover(self, f: Flow) -> None:
        f.sc.absorb({ROOT_PATH: memory(*f.published)})

    def test_attention_keyed_on_obligation_and_cause(self) -> None:
        f, rid = self.stated()
        w = f.w()
        o = f.item().obligation
        (a,) = attention(w)
        self.assertEqual((a.target, a.params, a.holder), ({"pem": "unavailable", "obligation": o.id},
                                                         {"cause": "UNPARSEABLE"}, "HUMAN"))
        from ssds.derivation.obligations import obligation_id

        self.assertEqual(a.id, obligation_id("HUMAN_ATTENTION", {"pem": "unavailable", "obligation": o.id},
                                             {"cause": "UNPARSEABLE"}), "catalogue §10.2's identity")
        self.assertTrue(w.conformance(rid).clean, "the result itself is admitted and clean")
        readiness = f.item().readiness()
        self.assertEqual(readiness.state, WAITING)
        self.assertIn(f"memory unavailable (UNPARSEABLE): waits on the human's decision on {a.id}", readiness.waiting_on)
        self.assertIn(a, w.of_kind("HUMAN_ATTENTION"), "shown")
        self.assertIn(a.id, renderer(w).brief(a).text, "the human's brief renders it")

    def test_after_accept_ready(self) -> None:
        f, _ = self.stated()
        (a,) = attention(f.w())
        decide(f.sc, a, "ACCEPT")
        self.assertEqual(attention(f.w()), [])
        self.assertEqual(f.item().readiness().state, READY, "ready although the reader is still UNREADABLE")
        self.assertEqual(f.facts().state, "UNREADABLE")

    def test_after_reject_waits_for_a_readable_reader(self) -> None:
        f, _ = self.stated()
        (a,) = attention(f.w())
        decide(f.sc, a, "REJECT")
        self.assertEqual(attention(f.w()), [], "answered; no route to a readable reader is derived")
        readiness = f.item().readiness()
        self.assertEqual(readiness.state, WAITING)
        self.assertTrue(any("rejected" in r for r in readiness.waiting_on))
        self.recover(f)
        self.assertEqual(f.item().readiness().state, READY)

    def test_the_latest_answer_counts(self) -> None:
        """A ``REJECT`` and then an ``ACCEPT``: the standing answer is the latest, so the obligation is ready."""

        f, _ = self.stated()
        (a,) = attention(f.w())
        decide(f.sc, a, "REJECT")
        self.assertEqual(f.item().readiness().state, WAITING)
        decide(f.sc, a, "ACCEPT")
        self.assertEqual(f.item().readiness().state, READY)

    def test_recovery_before_a_human_decision(self) -> None:
        """A10-R1: the reader recovers before the human decides: ready again, the attention no longer derived."""

        f, _ = self.stated()
        self.assertEqual(len(attention(f.w())), 1)
        self.recover(f)
        self.assertEqual(f.facts().state, "READABLE")
        self.assertEqual(attention(f.w()), [])
        self.assertEqual(f.item().readiness().state, READY)

    def test_only_an_accept_or_reject_by_a_human_answers(self) -> None:
        f, _ = self.stated()
        (a,) = attention(f.w())
        decide(f.sc, a, "ACKNOWLEDGE")
        self.assertEqual(attention(f.w()), [a])
        self.assertEqual(f.item().readiness().state, WAITING)

    def test_only_a_human_answers(self) -> None:
        """S-10 item 9: holder human; only an authenticated human's decision answers (§12.5)."""

        f, _ = self.stated()
        (a,) = attention(f.w())
        decide(f.sc, a, "ACCEPT", actor=agent("principal"), actor_class="AGENT")
        self.assertEqual(attention(f.w()), [a])
        self.assertEqual(f.item().readiness().state, WAITING)

    def test_a_change_of_cause(self) -> None:
        """A10-R1 and §O-12: an acceptance binds one uncertainty (its cause) for one obligation; the next result
        stating another cause derives a new attention and waits again."""

        f, _ = self.stated()
        (a,) = attention(f.w())
        decide(f.sc, a, "ACCEPT")
        f.sc.absorb({ROOT_PATH: memory(*f.published, schema="2")})
        f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared=False)
        (b,) = attention(f.w())
        self.assertEqual(b.params, {"cause": "UNSUPPORTED_SCHEMA"})
        self.assertNotEqual(a.id, b.id)
        self.assertEqual(f.item().readiness().state, WAITING)
        f.sc.absorb({ROOT_PATH: GARBAGE})
        f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared=False)
        w = f.w()
        self.assertEqual(attention(w), [], "the same cause as the accepted one: answered (latch-like, §O-12)")
        self.assertNotIn(f.item().obligation.id, w.memory_waits)  # (its budget of 3 is now spent: the principal's)

    def test_both_reader_transitions_between_issue_and_evaluation(self) -> None:
        """A10-R1, §16.11 (g): "the brief states the state at issue ... that evaluation decides"."""

        f = Flow(family("FF-001"))
        k = f.at()
        self.assertEqual(f.facts(k).state, "READABLE")
        f.sc.absorb({ROOT_PATH: GARBAGE})
        rid = f.submit_issued(k, UNAVAILABLE_SLOTS, prepared=False)
        self.assertEqual(f.w().conformance(rid).uncertainty, (f.item().obligation.id, "UNPARSEABLE"))
        g = Flow(family("FF-001"))
        g.sc.absorb({ROOT_PATH: GARBAGE})
        k = g.at()
        self.assertEqual(g.facts(k).state, "UNREADABLE")
        self.recover(g)
        rid = g.submit_issued(k, UNAVAILABLE_SLOTS, prepared=False)
        self.assertEqual(templates(g.w(), rid), {"OBLIGATION.pem_unavailable_reason"})
        self.assertEqual((g.w().conformance(rid).uncertainty, attention(g.w())), (None, []))


class RecurrenceDecline(unittest.TestCase):
    """A10 §7 #17 (derivation part; ``coordination_decline_answers_nothing``): a non-floor recurrence decision
    answered by a records-only principal ``DECLINE`` whose memory slot carries a corroborated ``PEM_UNAVAILABLE``: the
    ``DECLINE`` is refused (absent here), so the decision is not answered; attention is derived and shown; the decision
    waits. An acceptance, then a cited ``DECLINE``, answers it; a rejection leaves it open and waiting."""

    def stated(self) -> tuple[PemFlow, object]:
        f = PemFlow(budget=5)
        for n in (1, 2):
            f.result(f"# Records {n}\n", {"claims": []}, "PARTIAL")
        (found,) = recurrences(f.w(), "template")
        f.sc.absorb({ROOT_PATH: GARBAGE})
        principal_result(f, found, {"claims": [], "pem_activation": NONE})
        return f, found

    def test_unanswered_attention_waiting(self) -> None:
        f, found = self.stated()
        w = f.w()
        self.assertEqual(recurrences(w, "template"), [found], "not answered")
        (a,) = attention(w)
        self.assertEqual((a.target["obligation"], a.params["cause"]), (found.id, "UNPARSEABLE"))
        self.assertEqual(w.readiness(found).state, WAITING)

    def test_an_acceptance_then_a_cited_decline_answers_it(self) -> None:
        f, found = self.stated()
        (a,) = attention(f.w())
        hd = decide(f.sc, a, "ACCEPT")
        w = f.w()
        self.assertEqual((attention(w), w.readiness(found).state), ([], READY))
        principal_result(f, found, {"claims": [], "pem_activation": NONE}, decline=True, basis=[standing(hd["id"])])
        self.assertEqual(recurrences(f.w(), "template"), [], "answered")

    def test_no_attention_once_the_decision_is_answered_otherwise(self) -> None:
        """N2 of the check: the attention is the route of a waiting obligation, so it is derived only while that
        obligation is derived and open: the human answering the decision directly retires it."""

        f, found = self.stated()
        self.assertEqual(len(attention(f.w())), 1)
        f.sc.admit(judgment("COORDINATION_DECISION", {"records": [found.id]}, "DECLINE", fields={"tasks": []}))
        w = f.w()
        self.assertEqual(recurrences(w, "template"), [], "answered by the human")
        self.assertEqual(attention(w), [])
        self.assertEqual(w.s.pem.facts.state, "UNREADABLE", "the reader still unreadable")

    def test_a_rejection_leaves_it_open(self) -> None:
        f, found = self.stated()
        (a,) = attention(f.w())
        decide(f.sc, a, "REJECT")
        w = f.w()
        self.assertEqual(recurrences(w, "template"), [found])
        self.assertEqual(w.readiness(found).state, WAITING)


class ReviewerResult(unittest.TestCase):
    """A10 §7 #21 (derivation part): a records-only reviewer result on ``PLAN_ACCEPT`` whose memory slot carries a
    corroborated ``PEM_UNAVAILABLE``: the result admitted, its passing ``PLAN_ACCEPTANCE`` refused (absent here),
    attention shown on the obligation, the obligation waiting, the dependent item not issuable and its task not
    ready (readiness tested). After the human accepts, the next result citing the decision and its acceptance act."""

    class Unaccepted(PemFlow):
        def accept_plan(self, basis=()):  # the plan stays unaccepted at construction
            if not getattr(self, "go", False):
                return None
            sc = self.sc
            objective, item = sc.rev("plan.work.objective"), sc.rev("plan.work.item")
            acceptance = judgment("PLAN_ACCEPTANCE", {"units": ["plan.work"]}, "ACCEPTED", actor=OWNER,
                                  basis=[content("plan.work.objective", objective),
                                         content("plan.work.item", item, "PLAN_CONTROL"), *basis],
                                  fields={"objective": {"unit": "plan.work.objective", "rev": objective},
                                          "items": [{"unit": "plan.work.item", "rev": item}]})
            sc.admit(*attested(acceptance))
            return acceptance

    def reviewer(self, f, o) -> str:
        f.counter += 1
        task = f"review-{f.counter}"
        result = record("TASK_RESULT", target={"task": task}, outcome="COMPLETE", actor=agent("reviewer"),
                        actor_class="AGENT", fields={"slots": {"claims": [], "findings": {"none": "NONE_FOUND"},
                                                               "pem_activation": NONE}})
        result["binding"] = fresh(agent("reviewer"), task, obligation=o.id, role="REVIEWER")
        result = with_id(result)
        f.sc.admit(result)
        return result["id"]

    def test_the_dependent_item_and_task(self) -> None:
        f = self.Unaccepted()
        (pa,) = f.w().of_kind("PLAN_ACCEPT")
        before = f.w().readiness(pa)
        f.sc.absorb({ROOT_PATH: GARBAGE})
        self.reviewer(f, pa)
        w = f.w()
        (a,) = attention(w)
        self.assertEqual(a.target["obligation"], pa.id)
        readiness = w.readiness(pa)
        self.assertEqual(readiness.state, WAITING)
        self.assertIn(f"memory unavailable (UNPARSEABLE): waits on the human's decision on {a.id}", readiness.waiting_on)
        self.assertNotIn(readiness.waiting_on[0], before.waiting_on, "the memory wait is new")
        self.assertFalse(w.issuable("plan.work.item"), "the dependent item is not issuable")
        self.assertEqual(w.items.all, (), "and no task of it is derived, so none is ready")
        hd = decide(f.sc, a, "ACCEPT")
        self.assertEqual(f.w().readiness(pa).waiting_on, before.waiting_on, "ready as before the uncertainty")
        self.reviewer(f, pa)
        f.go = True
        f.accept_plan(basis=[standing(hd["id"])])
        w = f.w()
        self.assertTrue(w.issuable("plan.work.item"))
        self.assertEqual(f.item().readiness().state, READY, "the dependent task is ready")

    def test_after_a_rejection_it_waits_for_the_reader(self) -> None:
        f = self.Unaccepted()
        (pa,) = f.w().of_kind("PLAN_ACCEPT")
        f.sc.absorb({ROOT_PATH: GARBAGE})
        self.reviewer(f, pa)
        (a,) = attention(f.w())
        decide(f.sc, a, "REJECT")
        self.assertTrue(any("rejected" in r for r in f.w().readiness(pa).waiting_on))
        f.sc.absorb({ROOT_PATH: memory()})
        self.assertFalse(any("memory" in r for r in f.w().readiness(pa).waiting_on))


class RouteOne(unittest.TestCase):
    """§16.11 (g)(1), S-10 item 8 (``pem_unavailable_only_while_unreadable``'s second half): a result carrying a
    candidate states its uncertainty to the review of its work, as a required review item with its cause read in the
    transformation's frame; no attention, no waiting; ``REVIEW(X)`` derived on its clean conformance."""

    def test_a_required_review_item(self) -> None:
        f = Flow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: GARBAGE})
        prepared = f.prepare()
        rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared)
        w = f.w()
        c = w.conformance(rid)
        self.assertEqual((c.route, c.uncertainty, c.clean), (1, (f.item().obligation.id, "UNPARSEABLE"), True))
        self.assertEqual(attention(w), [])
        self.assertEqual(w.memory_waits, {})
        (review,) = [o for o in w.of_kind("REVIEW") if o.target.get("transformation") == prepared[2]]
        self.assertEqual(w.briefing.memory_uncertainties(review),
                         [{"obligation": f.item().obligation.id, "cause": "UNPARSEABLE"}])
        text = dict(renderer(w).brief(review).sections)["Required review items"]
        self.assertIn(f.item().obligation.id, text)
        self.assertIn("UNPARSEABLE", text)
        self.assertNotIn("Required review items", dict(renderer(w).brief(f.item().obligation).sections))

    def test_the_cause_is_the_frames(self) -> None:
        """S-10 item 8: "On route 1, the cause in the frame of the transformation the review judges": a candidate
        that itself breaks the root (its frame UNPARSEABLE) over a readable admitted head."""

        f = Flow(family("FF-001"))
        base, cand, x, _ = f._candidate({"records.md": "# Records 1\n", ROOT_PATH: GARBAGE})
        rid = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, (base, cand, x))
        w = f.w()
        self.assertEqual(f.facts().state, "READABLE")
        self.assertEqual(w.conformance(rid).uncertainty, (f.item().obligation.id, "UNPARSEABLE"))

    def test_an_item_level_review_skips_an_accepted_uncertainty(self) -> None:
        """SD-227 (the S-10 template-5 row as G2 workplan revision 10 replaces it): an item-level review "carries only
        the work it judges, read on current results (each part's latest integration)". This item is not partitioned,
        so it has no part and the brief lists nothing, accepted or not. Re-decided at gate-lift L9c (L9c-R7, F-S28b):
        the earlier expectation, each enactment's uncertainty unless a passing review records it, is SD-227's to
        replace; ``test_gate_lift_l9c_derivation`` covers parts' results."""

        from ssds.derivation.workflow import make

        for accepted in (True, False):
            with self.subTest(accepted=accepted):
                f = Flow(family("FF-001"))
                f.sc.absorb({ROOT_PATH: GARBAGE})
                base, cand, x = f.prepare()
                f.submit_issued(f.at(), UNAVAILABLE_SLOTS, (base, cand, x))
                item = f.item()
                found = {"obligation": item.obligation.id, "cause": "UNPARSEABLE"}
                fields = {"memory_uncertainty": found} if accepted else None
                f.sc.admit(judgment("REVIEW", {"transformation": x}, "PASS", actor=agent("checker"),
                                    actor_class="AGENT", frame={"transformation": x}, fields=fields,
                                    basis=[content("records", f.sc.rev("records", cand))]))
                f.integrate(x, cand)
                w = f.w()
                level = make("REVIEW", {"integrated": "ITEM", "of": f.item().key})
                self.assertEqual(w.briefing.memory_uncertainties(level), [])

    def test_no_review_item_without_an_uncertainty(self) -> None:
        f = Flow(family("FF-001"))
        prepared = f.prepare()
        f.submit_issued(f.at(), {**SLOTS, **OWED}, prepared)
        w = f.w()
        (review,) = [o for o in w.of_kind("REVIEW") if o.target.get("transformation") == prepared[2]]
        self.assertEqual(w.briefing.memory_uncertainties(review), [])
        self.assertNotIn("Required review items", dict(renderer(w).brief(review).sections))


# ---------------------------------------------------------------------------------------------------------------
# R15's second guarding test, Admission's template-2 half


class TheIssuedBriefAgreesWithTemplateTwo(unittest.TestCase):
    """Plan §4.2 R15: "on a fixture with resolvable routes, ``brief_for``'s candidate set equals Admission's
    template-2 set and the interface's" (L2c built the interface half). Template 2's set is the recorded brief's
    (``Conformance.recorded``, R17); the route names a later head, so it resolves only through the commit graph."""

    def ids(self, text: str) -> list[str]:
        section = text.split("## Project Engineering Memory (§16.11)", 1)[1].split("\n## ", 1)[0]
        return [json.loads(line.split(": ", 1)[1].rsplit("; binding", 1)[0])["id"]
                for line in section.splitlines() if line.startswith("- ")]

    def test_brief_for_equals_template_two_and_the_interface(self) -> None:
        from ssds.dispatcher.schedule import Task, brief_for
        from ssds.interface.render import Renderer

        f = Flow(tagged("SP-001", "solver"), extra=TERMS, publish_=False)
        sc = f.sc
        sc.absorb({"other/a.md": "later\n"})
        from .test_gate_lift_l2d import bound

        sc.absorb({ROOT_PATH: memory(bound("PC-001", f"{REPO}@{sc.head}:design.md"), tagged("SP-001", "solver"))})
        publish(sc)
        chain, graph = chain_of("demo", sc.entries, sc.objects), Graph(sc)
        o = f.item().obligation
        held = SimpleNamespace(head=len(sc.entries) - 1, head_digest="sha256:" + "e" * 64)
        doctrine = lambda source, path: None  # noqa: E731
        issued_ = brief_for(chain, sc.trees.__getitem__, held, Task("task-1", o.id, o.kind, o.holder, {}), "HARNESS",
                            doctrine, ancestry=graph).decode()
        w = Workflow(derive(chain, sc.trees.__getitem__, ancestry=graph))
        interface = Renderer(w, {"label": "QUALIFIED", "position": held.head, "digest": held.head_digest},
                             doctrine).brief(o).text
        rid = f.submit_issued(held.head, {**SLOTS, **OWED})
        recorded = f.w().conformance(rid).recorded
        self.assertEqual(self.ids(issued_), list(recorded[0]))
        self.assertEqual(self.ids(interface), list(recorded[0]))
        self.assertEqual(sorted(recorded[0]), ["PC-001", "SP-001"], "the owner-bound route resolved")


# ---------------------------------------------------------------------------------------------------------------
# the real-ledger argument, extended to L2e's outputs (plan §4.2 "Real ledgers")


class TheRealLedgerArgumentForL2e(unittest.TestCase):
    """A fixture ledger with today's genesis analyzer digest, and with ``ssdp-shadow-3``'s recorded one, derives no
    dependency identity, no memory-template hit, no ``HUMAN_ATTENTION`` (``pem.unavailable``), no wait and no required
    review item, even with a published memory, a rework item, an unreadable root and results answering every memory
    slot ``NONE``/``PEM_UNAVAILABLE`` and with a HAS. The same ledger pinned is the control."""

    def outputs(self, analyzers: str) -> dict:
        f = Flow(*blocks(), extra=TERMS, analyzers=analyzers)
        k = f.at()
        has = f.submit_issued(k, {**SLOTS, "pem_activation": activation(("mature_change", True)),
                                  "closeout_learning": CLOSEOUT,
                                  "historical_applicability": {**HAS_FIXED, "dispositions": []}})
        deps = Bindings.of(f.w().d).dependencies
        f.sc.absorb({ROOT_PATH: GARBAGE})
        prepared = f.prepare()
        candidate = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared)
        # REVIEW(X) is derived while X is the item's pending candidate (gate-lift R47, L4d), so its review items are
        # read before the obligation's later result makes another iteration the latest
        w0 = f.w()
        reviews = [o for o in w0.of_kind("REVIEW") if o.target.get("transformation") == prepared[2]]
        review_items = [w0.briefing.memory_uncertainties(r) for r in reviews]
        records_only = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared=False)  # the obligation's last result
        w = f.w()
        return {"deps": deps, "hits": {r: hits(w, r, None) for r in (has, records_only, candidate)},
                "attention": attention(w), "waits": w.memory_waits,
                "uncertainty": [w.conformance(r).uncertainty for r in (records_only, candidate)],
                "review_items": review_items}

    def test_nothing_on_an_unpinned_ledger(self) -> None:
        for digest in (TODAY, SHADOW_3):
            with self.subTest(digest):
                out = self.outputs(digest)
                self.assertIsNone(out["deps"])
                self.assertEqual([v for v in out["hits"].values() if v], [])
                self.assertEqual((out["attention"], out["waits"], out["uncertainty"]), ([], {}, [None, None]))
                self.assertEqual([x for x in out["review_items"] if x], [])
        pinned = self.outputs(PINNED)
        self.assertTrue(pinned["deps"])
        self.assertTrue(all(pinned["hits"].values()))
        self.assertEqual(len(pinned["attention"]), 1)
        self.assertEqual(len(pinned["waits"]), 1)
        self.assertTrue(all(pinned["uncertainty"]))
        self.assertTrue(pinned["review_items"] and all(pinned["review_items"]))


HAS_FIXED = {"has": REF, "pem_basis": {"accepted_project_state": "c9", "accepted_pem": "r",
                                       "candidate_overlay_semantic_candidate": "NONE"}}


if __name__ == "__main__":
    unittest.main()
