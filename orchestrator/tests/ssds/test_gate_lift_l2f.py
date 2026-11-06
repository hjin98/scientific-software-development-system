"""Gate-lift step L2f: closeout learning and ``pem.update_proposed``; (i)'s limits as negative tests; #24's replay
after discarding caches (gate-lift plan §4.2 L2f, reading R18; Manual §16.11 (h), (i)).

Expected values come from the texts, cited per test, never from running the code under test:
- Manual §16.11 (h) ("An ``UPDATE_PROPOSED`` answer derives a ``COORDINATE`` decision for the plan's principal with
  outcomes ``AMEND`` ... or ``DECLINE`` with a reason. No answer writes, admits or promotes memory"; "``migration``
  alone does not owe it"), (i) ("never copies lesson text into a record or brief beyond entry identities, digests,
  enumerations and content references"; "Only (e), (g) and (h) derive decisions or human attention").
- S-10 item 9's ``pem.update_proposed`` row (target ``{result record}``, holder the item's plan's principal, outcomes
  ``AMEND``, ``DECLINE``) and item 10 (who owes it; what follows), with the cases ``closeout_owed_classes`` and
  ``update_proposed_derives_a_decision_and_writes_nothing`` of ``models/cases_gl_pem.py``.
- A10 §7 #12, #13 (no lesson text in records or caches; the removal of every memory template changes no derived
  obligation outside memory) and #24 at the derivation, conformance and interface owners (R18: "index discarded" is a
  fresh ``History`` with no checkpoint, deriving the same facts as a run from a checkpoint).

The removal of every memory template is a test-time library variant: ``conformance.MEMORY_LEVEL`` patched to ``()``,
never a production flag. Fixture chains go through ``_scenario.Scenario``, which bypasses Admission (DS-001).
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.content import Tree, TreeView
from ssds.derivation import Workflow, conformance, derive, queries
from ssds.derivation.history import History
from ssds.derivation.pem import Bindings

from ._fixtures import chain_of
from .test_briefs import renderer
from .test_gate_lift_l2a import ROOT_PATH, SHADOW_3, TODAY, Graph
from .test_gate_lift_l2b import REF, PemFlow
from .test_gate_lift_l2c import SUMMARY
from .test_gate_lift_l2d import B as DESIGN_B
from .test_gate_lift_l2d import change
from .test_gate_lift_l2e import (GARBAGE, OWED, TERMS, UNAVAILABLE_SLOTS, Flow, activation, attention, blocks)
from .test_routes import SLOTS

PROPOSED = {"answer": "UPDATE_PROPOSED", "reasoning": REF, "proposal": REF}


def proposals(w: Workflow) -> list:
    return [o for o in w.of_kind("COORDINATE") if o.target.get("pem") == "update_proposed"]


class Closeout(PemFlow):
    """``PemFlow`` (one accepted DOCUMENT-like item writing ``records.md``, memory published), its derivation reading
    the commit graph."""

    def w(self) -> Workflow:
        return Workflow(self.sc.derive(ancestry=Graph(self.sc)))


# ---------------------------------------------------------------------------------------------------------------
# S-10 items 9 and 10: closeout learning and pem.update_proposed (§16.11 (h); A10 §7 #12)


class TheOwedClasses(unittest.TestCase):
    """``closeout_owed_classes`` (refutes ``with_migration``) at the conformance owner: ``REPAIR`` and a listed intent
    owe ``closeout_learning``; ``migration`` alone, and an item with neither, do not."""

    def test_closeout_owed_classes(self) -> None:
        for kind, extra, owed in (("REPAIR", "", True), ("DOCUMENT", 'change_intent = ["optimization"]', True),
                                  ("MIGRATE", 'change_intent = ["migration"]', False), ("DOCUMENT", "", False)):
            with self.subTest(kind=kind, extra=extra):
                f = Closeout(kind, extra)
                rid = f.result("# Records 1\n", dict(SLOTS))
                self.assertEqual("closeout_learning" in f.w().conformance(rid).memory_slots, owed)


class UpdateProposed(unittest.TestCase):
    """``update_proposed_derives_a_decision_and_writes_nothing`` (A10 §7 #12)."""

    def test_it_derives_a_principal_decision(self) -> None:
        f = Closeout("REPAIR")
        rid = f.result("# Records 1\n", {**SLOTS, "closeout_learning": PROPOSED})
        w = f.w()
        (o,) = proposals(w)
        self.assertEqual((o.kind, o.target, o.params, o.holder, o.plan),
                         ("COORDINATE", {"pem": "update_proposed", "result": rid}, {}, "PRINCIPAL", "plan.work"))
        self.assertEqual(w.briefing.decision_outcomes(o), ["AMEND", "DECLINE"])
        self.assertIn(o.id, w.binding_index(), "a principal's result may be bound to it")
        brief = renderer(w).brief(o).text
        self.assertIn("allowed AMEND, DECLINE", brief)

    def test_other_answers_derive_nothing(self) -> None:
        """#12: ``REPAIR`` with ``NOT_MATERIAL`` derives nothing; ``NO_UPDATE`` neither."""

        for answer in ("NOT_MATERIAL", "NO_UPDATE"):
            with self.subTest(answer):
                f = Closeout("REPAIR")
                f.result("# Records 1\n", {**SLOTS, "closeout_learning": {"answer": answer, "reasoning": REF}})
                self.assertEqual(proposals(f.w()), [])

    def test_migration_alone_owes_none_so_derives_none(self) -> None:
        """#12: ``migration`` alone owes no ``closeout_learning``; an ``UPDATE_PROPOSED`` given anyway derives no
        decision (S-10 item 10: the results that owe it)."""

        f = Closeout("MIGRATE")
        f.result("# Records 1\n", {**SLOTS, "pem_activation": activation(("migration", False)),
                                    "closeout_learning": PROPOSED})
        self.assertEqual(proposals(f.w()), [])

    def test_answered_once(self) -> None:
        """Answered by the first admitted decision naming it with ``AMEND`` or ``DECLINE``; another outcome answers
        nothing; each later proposing result derives its own decision (keyed on its record)."""

        f = Closeout("REPAIR", budget=5)
        f.result("# Records 1\n", {**SLOTS, "closeout_learning": PROPOSED})
        (o,) = proposals(f.w())
        f.decide(o, "CHALLENGE")
        self.assertEqual(proposals(f.w()), [o])
        f.decide(o, "DECLINE")
        self.assertEqual(proposals(f.w()), [])
        rid = f.result("# Records 2\n", {**SLOTS, "closeout_learning": PROPOSED})
        (p,) = proposals(f.w())
        self.assertEqual(p.target["result"], rid)
        f.decide(p, "AMEND")
        self.assertEqual(proposals(f.w()), [])

    def test_a_prose_amendment_keeps_an_unanswered_proposal(self) -> None:
        """N4 of the check (the ``orphan_decisions`` pattern, RR-8): a prose amendment derives a new item obligation,
        and the proposal of a result bound to the old one stays derived until answered, for that plan's principal."""

        f = Closeout("REPAIR")
        rid = f.result("# Records 1\n", {**SLOTS, "closeout_learning": PROPOSED})
        (o,) = proposals(f.w())
        old = f.item().obligation.id
        f.sc.absorb({"plans/work.md": f.text.replace("Make the solver adaptive.", "Make the solver adaptive, again.")})
        w = f.w()
        self.assertNotIn(old, {i.obligation.id for i in w.items.all}, "the control: no longer derived")
        self.assertEqual(proposals(w), [o])
        self.assertEqual((o.target["result"], o.holder, o.plan), (rid, "PRINCIPAL", "plan.work"))
        f.decide(o, "DECLINE")
        self.assertEqual(proposals(f.w()), [])

    def test_no_answer_writes_admits_or_promotes_memory(self) -> None:
        """#12, §16.11 (h), (i): the accepted publication, its acceptance, the overlay and every entry's record
        identity are the same before the result, after it, and after the decision's answer."""

        f = Closeout("REPAIR")

        def memory_now():
            facts = f.w().s.pem.facts
            return (facts.state, facts.acceptance, facts.publication, facts.overlay,
                    {e: x.identity for e, x in facts.base.entries.items()}, f.sc.files[ROOT_PATH])

        before = memory_now()
        f.result("# Records 1\n", {**SLOTS, "closeout_learning": PROPOSED})
        self.assertEqual(memory_now(), before)
        (o,) = proposals(f.w())
        f.decide(o, "AMEND")
        self.assertEqual(memory_now(), before)

    def test_unpinned_derives_none(self) -> None:
        for analyzers in (TODAY, SHADOW_3):
            with self.subTest(analyzers):
                f = Closeout("REPAIR", analyzers=analyzers)
                f.result("# Records 1\n", {**SLOTS, "closeout_learning": PROPOSED})
                self.assertEqual(proposals(f.w()), [])
        f = Closeout("REPAIR", pem=False)
        f.result("# Records 1\n", {**SLOTS, "closeout_learning": PROPOSED})
        self.assertEqual(proposals(f.w()), [], "no PEM root: E3")


# ---------------------------------------------------------------------------------------------------------------
# (i)'s limits: no lesson text in records or caches; removing every memory template (A10 §7 #13)


def leaks(root, needle: str) -> list[str]:
    """Where ``needle`` appears in the object graph under ``root``, content (trees, views, the caller's test
    objects) left out: derivation's caches and derived objects only."""

    from types import FunctionType, MethodType, ModuleType

    out, seen, stack = [], set(), [(root, "root")]
    raw = needle.encode("utf-8")
    while stack:
        x, path = stack.pop()
        if id(x) in seen or isinstance(x, (type, ModuleType, FunctionType, MethodType, Tree, TreeView)):
            continue
        seen.add(id(x))
        module = type(x).__module__ or ""
        if module.startswith("tests.") or module == "ssds.content.tree":
            continue
        if isinstance(x, str):
            if needle in x:
                out.append(path)
        elif isinstance(x, (bytes, bytearray)):
            if raw in x:
                out.append(path)
        elif isinstance(x, dict):
            for k, v in x.items():
                stack.append((k, f"{path}<key>"))
                stack.append((v, f"{path}[{str(k)[:40]}]"))
        elif isinstance(x, (list, tuple, set, frozenset)):
            stack.extend((v, f"{path}[{i}]") for i, v in enumerate(x))
        elif hasattr(x, "__dict__"):
            stack.append((vars(x), f"{path}.{type(x).__name__}"))
    return out


class NoLessonText(unittest.TestCase):
    """#13 (§16.11 (i)): no derived record, decision, attention, brief, query answer or cache holds lesson text: a
    ledger whose memory carries a summary sentence and family headings, deriving every L2 output."""

    def test_nowhere(self) -> None:
        f = Flow(*blocks(), extra=TERMS)
        k = f.at()
        has = {"has": REF, "pem_basis": {"accepted_project_state": "c9", "accepted_pem": f.facts(k).publication,
                                         "candidate_overlay_semantic_candidate": "NONE"},
               "dispositions": [{"id": "PC-001", "disposition": "APPLICABLE"},
                                {"id": "SP-001", "disposition": "APPLICABLE"}]}
        f.submit_issued(k, {**SLOTS, "pem_activation": activation(("mature_change", True)),
                            "closeout_learning": {"answer": "UPDATE_PROPOSED", "reasoning": REF, "proposal": REF},
                            "historical_applicability": has})
        change(f.sc, DESIGN_B)
        self.assertIn(SUMMARY, f.sc.files[ROOT_PATH], "the control: the memory holds it")
        readable = f.w()
        self.assertEqual(readable.s.pem.facts.state, "READABLE")
        f.sc.absorb({ROOT_PATH: GARBAGE})
        f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared=False)
        w = f.w()
        self.assertTrue(proposals(w) and attention(w), "the fixture derives each L2e/L2f output")
        self.assertTrue(any(o.target.get("pem") == "stale_binding" for o in w.of_kind("COORDINATE")))
        for w in (readable, w):
            with self.subTest(reader=w.s.pem.facts.state):
                outputs = [w.obligations, [renderer(w).brief(o).text for o in w.obligations],
                           queries.memory(w, "design"), queries.memory(w, f.item().obligation.id),
                           [w.conformance(r).view() for r in w.s.of_kind("TASK_RESULT")],
                           Bindings.of(w.d).dependencies, w.s.pem.listed]
                self.assertEqual(leaks(outputs, SUMMARY), [])
                self.assertEqual(leaks(w, SUMMARY), [], "the workflow, its support, state, history and every cache")
                self.assertEqual(leaks(w.s.h, "a lesson"), [], "nor a family heading's text")
                records = [x.record for x in w.s.records.values()]
                self.assertEqual(leaks(records, SUMMARY), [], "no record (machinery writes none)")


class RemovingTheMemoryTemplates(unittest.TestCase):
    """#13: removing every memory template (``MEMORY_LEVEL`` patched to ``()``, a library variant) changes no derived
    obligation outside memory: none at all where every memory template holds; and, where one fails, only the
    obligations about that result's own work."""

    @staticmethod
    def derived(f: Flow) -> dict:
        w = f.w()
        return {o.id: (o.kind, o.holder, w.readiness(o).state, w.discharge(o) if o.kind not in ("COORDINATE",) else "")
                for o in w.obligations}

    def both(self, f: Flow) -> tuple[dict, dict]:
        with_templates = self.derived(f)
        with mock.patch.object(conformance, "MEMORY_LEVEL", ()):
            without = self.derived(f)
        return with_templates, without

    def test_unchanged_where_every_template_holds(self) -> None:
        f = Flow(*blocks(), extra=TERMS)
        k = f.at()
        f.submit_issued(k, {**SLOTS, **OWED})
        f.submit_issued(k, {**SLOTS, **OWED}, prepared=False)
        with_templates, without = self.both(f)
        self.assertEqual(with_templates, without)
        w = f.w()
        self.assertTrue(any(h.template in conformance.MEMORY_LEVEL for r in w.s.of_kind("TASK_RESULT")
                            for h in w.conformance(r).hits), "the control: the templates ran")

    def test_a_failing_template_changes_only_its_results_work(self) -> None:
        f = Flow(*blocks(), extra=TERMS)
        prepared = f.prepare()
        bad = f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared)  # PEM_UNAVAILABLE while READABLE: template 4
        with_templates, without = self.both(f)
        self.assertNotEqual(with_templates, without, "the control: removal changes something")
        about = {f.item().obligation.id} | {o for o, v in {**with_templates, **without}.items()
                                             if v[0] in ("REVIEW", "COORDINATE")}
        differing = {o for o in set(with_templates) | set(without) if with_templates.get(o) != without.get(o)}
        self.assertTrue(differing <= about, differing - about)
        w = f.w()
        for o in w.obligations:
            if o.kind == "REVIEW":
                self.assertEqual(o.target, {"transformation": prepared[2]})
            if o.kind == "COORDINATE":
                self.assertEqual(o.target.get("conformance"), bad)

    def test_work_owing_no_memory_gets_no_memory_hit(self) -> None:
        f = Flow(*blocks(), extra="")
        f.submit_issued(f.at(), dict(SLOTS))
        w = f.w()
        (rid,) = w.s.of_kind("TASK_RESULT")
        hits = w.conformance(rid).hits
        with mock.patch.object(conformance, "MEMORY_LEVEL", ()):
            self.assertEqual(f.w().conformance(rid).hits, hits)
        self.assertFalse(any(h.template in conformance.MEMORY_LEVEL for h in hits))


# ---------------------------------------------------------------------------------------------------------------
# #24: replay after discarding caches (R18), at the derivation, conformance and interface owners


class Replay(unittest.TestCase):
    """A10 §7 #24 and R18: a fresh ``History`` with no checkpoint derives the same PEM facts, dependency identities,
    binding states, memory-template hits, attention, waits, decisions and rendered text as a run resumed from a
    checkpoint, and as a second fresh run."""

    def flow(self) -> Flow:
        f = Flow(*blocks(), extra=TERMS)
        k = f.at()
        has = {"has": REF, "pem_basis": {"accepted_project_state": "c9", "accepted_pem": f.facts(k).publication,
                                         "candidate_overlay_semantic_candidate": "NONE"},
               "dispositions": [{"id": "PC-001", "disposition": "APPLICABLE"}]}
        f.submit_issued(k, {**SLOTS, "pem_activation": activation(("mature_change", True)),
                            "closeout_learning": {"answer": "UPDATE_PROPOSED", "reasoning": REF, "proposal": REF},
                            "historical_applicability": has})
        change(f.sc, DESIGN_B)
        f.sc.absorb({ROOT_PATH: GARBAGE})
        f.submit_issued(f.at(), UNAVAILABLE_SLOTS, prepared=False)
        return f

    @staticmethod
    def everything(w: Workflow) -> dict:
        b = Bindings.of(w.d)
        results = sorted(w.s.of_kind("TASK_RESULT"))
        return {
            "facts": w.s.pem.facts, "deps": b.dependencies, "states": dict(b.states),
            "obligations": [(o, w.readiness(o)) for o in w.obligations], "waits": w.memory_waits,
            "unavailable": w.unavailable,
            "conformance": [(w.conformance(r).hits, w.conformance(r).uncertainty, w.conformance(r).recorded,
                             w.conformance(r).route) for r in results],
            "briefs": [renderer(w).brief(o).text for o in w.obligations],
            "memory": [queries.memory(w, "design"), queries.memory(w, "records")],
        }

    def test_replay_identical(self) -> None:
        f = self.flow()
        chain, trees, graph = chain_of("demo", f.sc.entries, f.sc.objects), f.sc.trees.__getitem__, Graph(f.sc)
        fresh = Workflow(derive(chain, trees, ancestry=graph))
        first = self.everything(fresh)
        self.assertTrue(first["unavailable"] and first["waits"] and any(
            o.target.get("pem") == "update_proposed" for o, _ in first["obligations"]), "the fixture derives each")
        for k in (2, len(f.sc.entries) // 2, len(f.sc.entries) - 1):
            with self.subTest(checkpoint=k):
                checkpoint = History(chain, trees, ancestry=graph).checkpoint(k)
                resumed = Workflow(derive(chain, trees, checkpoint=checkpoint, ancestry=graph))
                self.assertEqual(self.everything(resumed), first)
        again = Workflow(derive(chain, trees, ancestry=graph))
        self.assertEqual(self.everything(again), first, "a second fresh run")


if __name__ == "__main__":
    unittest.main()
