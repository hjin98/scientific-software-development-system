"""Gate-lift L9c, the integrated-result review: the detailing's derivation-level tests (L9c-R8's T6 human case, T8,
T9 and T10).

Derivation only. Each history is hand-built on a scenario ledger (``_scenario.Scenario``), which admits records
without Admission: T8's and T9's integrations of a part whose ``REVIEW(X)`` was not discharged are reachable only so,
since Admission refuses them (SD-227's integration-time re-read, built in L9b). Admission's own clauses are called on
the derived workflow (``memory_refusals``, ``conformance_alone``); the Admission-level tests are
``test_gate_lift_l9c``. Expected values come from the texts each test cites, never from running the code under test:
- T8: the register's S-10 template-5 row as G2 workplan revision 10 replaces it (SD-227): an item-level review is
  "read on current results (each part's latest integration). Its carried set is therefore empty, and template 5 on
  it requires ``memory_uncertainty`` absent; a carried set that did occur would be refused, failing closed"; L9c-R6:
  reliance read through ``REVIEW(X)``'s own discharge owner, a rebase ``X'``'s frame included; R31 (``RETAINED``).
- T6 (the human case): Manual §5.10 (f), §5.10 (a), §13.7.
- T9: F-S28b and SD-227's row (the brief lists the carried set, so under SD-227 nothing); Manual §16.11 (g)(1).
- T10: Manual §5.10 (b) ("the item revision's write scope"); SD-224 (no raw ``scope``; ``W`` derived from the
  item's own work); F-S24b (``ssds.unclassified`` enters ``W`` only when named; its makers are authors).
"""

from __future__ import annotations

import json
import unittest

from ssds.admission.legality import RETAINED, Retained, conformance_alone, memory_refusals
from ssds.content import UNCLASSIFIED
from ssds.derivation import Workflow, icommit_spec, transformation_of
from ssds.derivation import trial as derive_trial
from ssds.derivation.reattest import revalidate_id
from ssds.derivation.workflow import OPEN, REVIEWER, make
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import admission_body, chain_of, record
from ._scenario import HUMAN, HUMAN_B, agent, content, fresh, judgment, retained_output_units
from .test_briefs import renderer
from .test_gate_lift_l2a import ROOT_PATH, Graph, family
from .test_gate_lift_l2e import GARBAGE, UNAVAILABLE_SLOTS, Flow, issued
from .test_gate_lift_l5g_c27 import amend
from .test_partition import BLOCK, PartFlow
from .test_routes import SLOTS

#: The parts of the memory flow's one item (``write_scope = ["records.md"]``): ``o1`` on ``records``, ``o2`` writing
#: nothing.
MEM_PARTS = [(["o1"], ["records"]), (["o2"], [])]


class MemPartFlow(Flow):
    """``test_gate_lift_l2e.Flow`` (memory published; results carry an issued envelope) with ``PartFlow``'s partition
    and item-level review, and a part's work whose review and integration are each optional (hand-built)."""

    partition = PartFlow.partition
    item_level = PartFlow.item_level
    budget_decision = PartFlow.budget_decision

    def partitioned(self, uncertain_iterations: bool = False) -> None:
        """Three iterations spend the budget (3); the principal's ``PARTITION`` answers its decision. Each is
        ``PARTIAL``, or, with ``uncertain_iterations``, a ``COMPLETE`` candidate stating the reader's unavailability
        (a ``PARTIAL`` result has no evaluated state, so it states no uncertainty) ending on an in-scope ``NO_PASS``."""

        for n in range(3):
            if uncertain_iterations:
                base, cand, x = self.prepare(f"# Records attempt {n}\n")
                self.submit_issued(self.at(), UNAVAILABLE_SLOTS, (base, cand, x))
                self.review(x, cand, "NO_PASS", findings=[{"id": f"attempt {n}", "units": ["records"]}])
            else:
                self.iterate_adverse()
        self.partition(self.budget_decision(self.item()), MEM_PARTS)

    def part_result(self, part, files: dict[str, str], slots=SLOTS, prepared=None) -> tuple[str, str, str]:
        """A part task's result submitting a candidate (``prepared``: ``(base, cand, x)``): (x, cand, result id)."""

        self.counter += 1
        task = f"part-{self.counter}"
        base, cand, x = prepared or self._candidate(files)[:3]
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": slots})
        binding = dict(fresh(agent("maker"), task), obligation=part.obligation.id,
                       item={"unit": "plan.work.item", "rev": self.sc.rev("plan.work.item")})
        result["binding"] = issued(self.sc, binding, self.at())
        result = with_id(result)
        self.sc.admit(result)
        return x, cand, result["id"]

    def part_review(self, x: str, cand: str, uncertainty=None, frame=None) -> dict:
        """An independent agent's passing review of ``X`` with its own result (as ``test_routes.Flow.review``), framed in
        ``X`` or ``frame``, carrying ``uncertainty`` as its ``memory_uncertainty`` when given."""

        self.counter += 1
        task = f"review-{self.counter}"
        actor = agent("checker")
        before, after = self.sc.view(), self.sc.view(cand)
        changed = {u for u in after.structure.units if u not in before.structure.units or before.rev(u) != after.rev(u)}
        changed |= retained_output_units(self.sc.derive().s, x, after)
        fields = {"memory_uncertainty": uncertainty} if uncertainty is not None else None
        rec = judgment("REVIEW", {"transformation": x}, "PASS", actor=actor, actor_class="AGENT",
                       frame=frame or {"transformation": x}, fields=fields, binding=fresh(actor, task),
                       basis=[content(u, after.rev(u)) for u in sorted(changed)]
                       + [content("plan.work.item", self.sc.rev("plan.work.item"))])
        own = record("TASK_RESULT", target={"task": task}, outcome="COMPLETE", actor=actor, actor_class="AGENT",
                     fields={"slots": {"claims": [], "findings": {"none": "NONE_FOUND"}}})
        own["binding"] = fresh(actor, task)
        self.sc.admit(rec, with_id(own))
        return rec

    def w(self):
        return Workflow(self.support())

    def support(self):
        return self.sc.derive(ancestry=Graph(self.sc))

    def tried(self, records: list[dict]):
        """The trial Admission reads a records-only request at the head in (``D_{n+1}``, step 7)."""

        sc = self.sc
        entry = admission_body(sc.position, sc.head, sc.head, records=list(records))
        return derive_trial(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__, entry, None, None,
                            Graph(sc))

    def refusals(self, records: list[dict]) -> set[str]:
        return memory_refusals(records, Workflow(self.tried(records)))

    def alone(self, records: list[dict]) -> list:
        return conformance_alone(records, self.tried(records))


class CarriedBuild:
    """T8's histories. No ``test_`` method."""

    def uncertain_part(self, recorded: bool, refused: bool = False) -> tuple[MemPartFlow, str, dict]:
        """Part ``o1`` integrates a result stating a route-1 uncertainty (the reader ``UNREADABLE``: an absorbed root
        that does not parse), its passing review recording the uncertainty or not, or, ``refused``, a human's
        ``NO_PASS`` of ``X`` in its place, which makes ``REVIEW(X)`` ``REFUSED`` (the same-family check of
        ``88967448``, B1); ``o2`` integrates a clean empty change. Returns (flow, X, the uncertainty)."""

        f = MemPartFlow(family("FF-001"))
        f.partitioned()
        f.sc.absorb({ROOT_PATH: GARBAGE})
        x, cand, rid = f.part_result(f.item().parts[0], {"records.md": "# Part\n"}, UNAVAILABLE_SLOTS)
        c = f.w().conformance(rid)
        self.assertEqual((c.route, c.uncertainty and c.uncertainty[1]), (1, "UNPARSEABLE"), "the premise: route 1")
        found = {"obligation": c.uncertainty[0], "cause": c.uncertainty[1]}
        if refused:
            before, after = f.sc.view(), f.sc.view(cand)
            changed = [u for u in after.structure.units
                       if u not in before.structure.units or before.rev(u) != after.rev(u)]
            f.sc.admit(judgment("REVIEW", {"transformation": x}, "NO_PASS", actor=HUMAN, frame={"transformation": x},
                                basis=[content(u, after.rev(u)) for u in sorted(changed)]
                                + [content("plan.work.item", f.sc.rev("plan.work.item"))]))
        else:
            self.part_verdict = f.part_review(x, cand, found if recorded else None)
        f.integrate(x, cand)
        y, ycand, _ = f.part_result(f.item().parts[1], {})
        f.part_review(y, ycand)
        f.integrate(y, ycand)
        return f, x, found

    def review_x_at_integration(self, f: MemPartFlow) -> str:
        """``REVIEW(X)``'s discharge in the state part ``o1``'s latest integration was validated against."""

        e = f.item().parts[0].latest_integrated
        return f.w().at(e.integrated - 1).discharge(make("REVIEW", {"transformation": e.transformation},
                                                         holder=REVIEWER))

    def rebased_part(self) -> tuple[MemPartFlow, str, str, dict]:
        """Part ``o1``'s ``X`` (route-1 uncertainty) integrates through a rebase ``X'`` (``icommit(X, H)`` after the head
        moved), whose review is framed in ``X'`` and records the uncertainty; ``o2`` as above. Returns (flow, X, X',
        the uncertainty)."""

        f = MemPartFlow(family("FF-001"))
        f.partitioned()
        f.sc.absorb({ROOT_PATH: GARBAGE})
        x, cand, rid = f.part_result(f.item().parts[0], {"records.md": "# Part\n"}, UNAVAILABLE_SLOTS)
        c = f.w().conformance(rid)
        found = {"obligation": c.uncertainty[0], "cause": c.uncertainty[1]}
        f.sc.absorb({"other/a.md": "moved\n"})  # the head moves: X integrates by its rebase
        sc = f.sc
        spec = icommit_spec(transformation_of(sc.derive().s, x), sc.head, sc.trees.__getitem__, ".ssds/manifest.toml",
                            "demo")
        self.assertEqual(spec.branch, "merge", "the premise: a clean rebase")
        sc.trees[spec.commit] = spec.tree
        xr = transformation_id(sc.head, spec.commit)
        frame = {"transformation": xr, "base": sc.head, "candidate": spec.commit, "adopts": [], "rebases": x}
        f.part_review(x, spec.commit, found, frame=frame)  # its basis: the content of X''s candidate
        f.integrate(xr, spec.commit)
        y, ycand, _ = f.part_result(f.item().parts[1], {})
        f.part_review(y, ycand)
        f.integrate(y, ycand)
        return f, x, xr, found

    def item_review(self, target: dict, actor: str = HUMAN, task: str | None = None, uncertainty=None) -> dict:
        """A passing item-level review of ``target``: a human's, unbound, or bound to ``task`` as its reviewer's."""

        fields = {"memory_uncertainty": uncertainty} if uncertainty is not None else None
        if task is None:
            return judgment("REVIEW", dict(target), "PASS", actor=actor, fields=fields)
        return judgment("REVIEW", dict(target), "PASS", actor=actor, actor_class="AGENT", fields=fields,
                        binding=dict(fresh(actor, task), role="REVIEWER"))


class CarriedSet(CarriedBuild, unittest.TestCase):
    """T8 (template 5 on item-level reviews; L9c-R6)."""

    def test_t8_a_carried_set_that_did_occur_refuses_every_passing_item_review(self) -> None:
        """SD-227's row: "a carried set that did occur would be refused, failing closed": the part's latest
        integration's current result states a route-1 uncertainty and ``REVIEW(X)`` was not discharged in the state
        its integration was validated against, so the uncertainty is carried; a passing item-level review is refused
        whether or not it carries the member (no single object records a list), a human's unbound one included, with
        its bytes retained (R31); in its reviewer's request the request's other passing judgments and principal
        decisions are refused too (R28's result-only templates)."""

        f, x, found = self.uncertain_part(recorded=False)
        w, target = f.w(), f.item().item_level_target
        self.assertIsNotNone(target, "the premise: every required part has integrated")
        self.assertEqual(w.item_level_carried(target), [found])
        for member in (None, found):
            with self.subTest(member=member):
                human = self.item_review(target, uncertainty=member)
                self.assertEqual(f.refusals([human]), {human["id"]})
                got = f.alone([human])
                self.assertEqual(got, [(human["id"], RETAINED)])
                self.assertIsInstance(got[0][1], Retained)
        bound = self.item_review(target, actor=agent("integrator"), task="il-9")
        own = with_id({**record("TASK_RESULT", target={"task": "il-9"}, outcome="COMPLETE", actor=agent("integrator"),
                                actor_class="AGENT", fields={"slots": {"claims": [], "findings": {"none": "NONE_FOUND"}}}),
                       "binding": dict(fresh(agent("integrator"), "il-9"), role="REVIEWER")})
        other = judgment("COORDINATION_DECISION", {"records": ["sha256:" + "a" * 64]}, "AMEND", actor=agent("integrator"),
                         actor_class="AGENT", fields={"tasks": []})
        self.assertEqual(f.refusals([bound, other]), {bound["id"]}, "without its task's result: itself only")
        self.assertEqual(f.refusals([bound, own, other]), {bound["id"], other["id"]},
                         "in its reviewer's request: the request's other permissive records too")

    def test_t8_a_refused_review_x_carries_the_uncertainty(self) -> None:
        """L9c-R6: carried unless ``REVIEW(X)`` was discharged in the integrating state; a ``REFUSED`` one is not
        (the integration's own criterion, ``DISCHARGED`` or ``DISCHARGED_PROVISIONAL``: the same-family check of
        ``88967448``, B1), so a passing item-level review is refused, failing closed (SD-227's row)."""

        f, x, found = self.uncertain_part(recorded=False, refused=True)
        self.assertEqual(self.review_x_at_integration(f), "REFUSED", "the premise")
        target = f.item().item_level_target
        self.assertEqual(f.w().item_level_carried(target), [found])
        human = self.item_review(target)
        self.assertEqual(f.refusals([human]), {human["id"]})

    def test_t8_c_reliance_is_read_in_the_integrating_state(self) -> None:
        """L9c-R6: reliance is the integration's, read in the state it was validated against, never at the head
        (the same-family check of ``88967448``, N2): the recorded review is revoked after integration (§5.3: an
        upheld challenge removes its force), so ``REVIEW(X)`` is no longer discharged at the head, and the
        uncertainty is still not carried."""

        f, x, found = self.uncertain_part(recorded=True)
        challenge = judgment("CHALLENGE", {"record": self.part_verdict["id"]}, None, actor=HUMAN,
                             fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"})
        f.sc.admit(challenge)
        upheld = judgment("ADJUDICATION", {"record": challenge["id"]}, "UPHELD", actor=HUMAN_B)
        f.sc.admit(upheld, judgment("NON_AUTHORSHIP_ATTESTATION", {"record": upheld["id"]}, "NOT_AUTHOR",
                                    actor=HUMAN_B))
        w = f.w()
        self.assertEqual(w.s.status1(self.part_verdict["id"]), "REVOKED", "the premise")
        self.assertNotIn(w.discharge(make("REVIEW", {"transformation": x}, holder=REVIEWER)),
                         ("DISCHARGED", "DISCHARGED_PROVISIONAL"), "the premise: not discharged at the head")
        self.assertEqual(self.review_x_at_integration(f), "DISCHARGED", "the premise")
        self.assertEqual(w.item_level_carried(f.item().item_level_target), [])

    def test_t8_a_reliance_recorded_carries_nothing(self) -> None:
        """L9c-R6: the uncertainty is not carried when ``REVIEW(X)`` was discharged in the state ``X``'s integration
        was validated against, here by a passing review recording it (SD-225, SD-227); template 5 then requires the
        member absent: absent is admitted, present is refused (SD-227's row)."""

        f, x, found = self.uncertain_part(recorded=True)
        w, target = f.w(), f.item().item_level_target
        self.assertEqual(w.item_level_carried(target), [])
        absent, present = self.item_review(target), self.item_review(target, uncertainty=found)
        self.assertEqual(f.refusals([absent]), set())
        self.assertEqual(f.alone([absent]), [])
        self.assertEqual(f.refusals([present]), {present["id"]})

    def test_t8_b_a_rebase_frames_recorded_review_carries_nothing(self) -> None:
        """L9c-R6 (the same-family check's N9): reliance is read through ``REVIEW(X)``'s own discharge owner, whose
        answers include a review in a rebase ``X'``'s frame (L4b), never a second search; so a part integrated
        through ``X'``, whose review in ``X'``'s frame recorded the uncertainty, carries nothing, and the passing
        item-level review is admitted."""

        f, x, xr, found = self.rebased_part()
        w, target = f.w(), f.item().item_level_target
        self.assertIsNotNone(target)
        latest = f.item().parts[0].latest_integrated
        self.assertIn(latest.transformation, (x, xr), "the premise: o1's latest integration is X's rebase")
        self.assertEqual(w.item_level_carried(target), [])
        human = self.item_review(target)
        self.assertEqual(f.refusals([human]), set())


class HumanAuthorBuild:
    """T6's human case. No ``test_`` method."""

    def human_made(self) -> PartFlow:
        """``test_partition.partitioned_and_worked``'s split, its first part's content made by an authenticated human
        (``HUMAN``), its second by an agent; each reviewed by an independent agent and integrated."""

        f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        part = f.item().parts[0]
        f.counter += 1
        task = f"part-{f.counter}"
        base, cand, x, _ = f._candidate({"records.md": "# Records by a human\n"})
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=HUMAN, actor_class="HUMAN", frame={"transformation": x},
                        fields={"slots": SLOTS})
        result["binding"] = dict(fresh(HUMAN, task), obligation=part.obligation.id, item_key=part.key,
                                 write_scope=list(part.share[3]),
                                 item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
        f.sc.admit(with_id(result))
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        f.work_part(f.item().parts[1], {"notes/a.md": "a done\n", "notes/b.md": "b done\n"})
        return f


class HumanAuthor(HumanAuthorBuild, unittest.TestCase):
    def test_t6_a_human_authors_passing_item_review_answers_nothing(self) -> None:
        """Manual §5.10 (f): a record with a requirement is independent only when its judge is not among the authors
        of the judged content, a human with no ``NON_AUTHORSHIP_ATTESTATION`` included; §5.10 (a): classified at
        admission; §13.7: an item-level review's independence is measured over the item's work's authors. So the
        human author's passing item-level review is ``nonind``, answers nothing, and the item stays ``OPEN``; a human
        who authored none of it answers it (the control)."""

        f = self.human_made()
        item = f.item()
        self.assertEqual(([p.discharge() for p in item.parts], item.route.route),
                         (["DISCHARGED", "DISCHARGED"], "item-level-review"), "the premise")
        w = f.w()
        self.assertIn(HUMAN, self.authors(f, item.item_level_target), "the premise: the human made judged content")
        verdict = f.item_level("PASS", actor=HUMAN)
        w = f.w()
        (o,) = [o for o in w.obligations if o.kind == "REVIEW" and "integrated" in o.target]
        self.assertTrue(w.d.j.nonind(verdict["id"]))
        self.assertIsNone(w.answer(o))
        self.assertEqual(f.item().discharge(), OPEN)
        control = self.human_made()
        verdict = control.item_level("PASS", actor=HUMAN_B)
        w = control.w()
        self.assertFalse(w.d.j.nonind(verdict["id"]))
        self.assertEqual(control.item().discharge(), "DISCHARGED")

    @staticmethod
    def authors(f, target) -> frozenset:
        judged, producers, makers = f.w().d.j._target_work(json.dumps(target, sort_keys=True))
        return frozenset().union(*producers.values(), makers)


class BriefBuild:
    """T9's history. No ``test_`` method."""

    def reattest(self, f: MemPartFlow, part, x: str, cand: str, base: str, first: str) -> str:
        """The re-attestation of ``first``: a result bound to ``REVALIDATE(first)``'s identity submitting exactly
        ``X`` (R46; ``reattest``'s chain), stating no uncertainty."""

        f.counter += 1
        task = f"reattest-{f.counter}"
        rec = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                     outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x},
                     fields={"slots": SLOTS})
        binding = dict(fresh(agent("maker"), task), obligation=revalidate_id(first, part.obligation.id),
                       item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
        rec["binding"] = issued(f.sc, binding, f.at())
        rec = with_id(rec)
        f.sc.admit(rec)
        return rec["id"]

    def history(self) -> tuple[MemPartFlow, dict, list[str], list[str], str]:
        """The reader ``UNREADABLE`` throughout (an absorbed root that does not parse):
        - the item's three pre-partition iterations, each a candidate stating the reader's unavailability, ended by
          an in-scope ``NO_PASS``;
        - part ``o1``'s first result, stating a route-1 uncertainty, superseded by a re-attestation stating none
          before ``X`` integrates, with no review of ``X`` (hand-built: Admission refuses that integration);
        - part ``o1``'s later candidate (another ``X``), stating one, submitted after its integration and never
          integrated.
        Returns (flow, the item-level target, the pre-partition results, the parts' uncertain results, the
        re-attestation)."""

        f = MemPartFlow(family("FF-001"))
        f.sc.absorb({ROOT_PATH: GARBAGE})
        f.partitioned(uncertain_iterations=True)
        before = [e.result for e in f.item().enactments if e.result]
        part = f.item().parts[0]
        base = f.sc.head
        x, cand, first = f.part_result(part, {"records.md": "# Part\n"}, UNAVAILABLE_SLOTS)
        current = self.reattest(f, part, x, cand, base, first)
        f.integrate(x, cand)
        y, ycand, _ = f.part_result(f.item().parts[1], {})
        f.part_review(y, ycand)
        f.integrate(y, ycand)
        part = next(p for p in f.item().parts if p.obligation.id == part.obligation.id)
        _, _, later = f.part_result(part, {"records.md": "# Part, again\n"}, UNAVAILABLE_SLOTS)
        return f, f.item().item_level_target, before, [first, later], current


class Brief(BriefBuild, unittest.TestCase):
    def test_t9_the_item_level_brief_lists_no_enactment_outside_the_carried_set(self) -> None:
        """F-S28b, SD-227's row ("read on current results (each part's latest integration)"): the brief lists the
        carried set (L9c-R7), so neither the item's pre-partition iterations, nor a part's unintegrated candidate,
        nor a first result a re-attestation superseded before integration is listed, though the last two state a
        route-1 uncertainty (an ended iteration has no evaluated state, so it states none at the head); the rendered
        brief has no "Required review items" section (§16.11 (g)(1))."""

        f, target, before, uncertain, current = self.history()
        w = f.w()
        self.assertIsNotNone(target, "the premise: every required part has integrated")
        self.assertEqual(len(before), 3, "the premise: the item's own pre-partition iterations")
        self.assertEqual(w.current_result(f.item().parts[0].latest_integrated.transformation), current,
                         "the premise: the re-attestation is X's current result")
        self.assertIsNone(w.conformance(current).uncertainty, "the premise: it states none")
        for rid in uncertain:
            c = w.conformance(rid)
            self.assertEqual((c.route, c.uncertainty and c.uncertainty[1]), (1, "UNPARSEABLE"),
                             f"the premise: {rid} states a route-1 uncertainty")
        o = make("REVIEW", target, holder=REVIEWER, plan=f.item().plan)
        self.assertEqual(w.briefing.memory_uncertainties(o), [])
        self.assertNotIn("Required review items", dict(renderer(w).brief(o).sections))


class ScopeBuild:
    """T10's histories. No ``test_`` method."""

    def worked(self, stray: bool = False) -> PartFlow:
        """``test_partition.partitioned_and_worked``'s split (``o1`` on ``records``; ``o2``, ``o3`` on ``notes.a``,
        ``notes.b``), the second part's change also writing unowned content (``notes/c.md``, inside the item's
        ``notes/`` write scope and no unit's) when ``stray``, made by ``agent("stray")``."""

        f = PartFlow()
        f.spend(f.item().obligation)
        f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
        f.work_part(f.item().parts[0], {"records.md": "# Records done\n"})
        part = f.item().parts[1]
        if not stray:
            f.work_part(part, {"notes/a.md": "a done\n", "notes/b.md": "b done\n"})
            return f
        f.counter += 1
        task = f"part-{f.counter}"
        base, cand, x, _ = f._candidate({"notes/a.md": "a done\n", "notes/b.md": "b done\n", "notes/c.md": "c\n"})
        result = record("TASK_RESULT", target={"task": task, "candidate": cand, "transformation": x, "base": base},
                        outcome="COMPLETE", actor=agent("stray"), actor_class="AGENT", frame={"transformation": x},
                        fields={"slots": SLOTS})
        result["binding"] = dict(fresh(agent("stray"), task), obligation=part.obligation.id, item_key=part.key,
                                 write_scope=list(part.share[3]),
                                 item={"unit": "plan.work.item", "rev": f.sc.rev("plan.work.item")})
        f.sc.admit(with_id(result))
        f.review(x, cand, "PASS")
        f.integrate(x, cand)
        return f

    @staticmethod
    def work(f: PartFlow, target: dict):
        return f.w().d.j._target_work(json.dumps(target, sort_keys=True))


class Scope(ScopeBuild, unittest.TestCase):
    def test_t10_a_raw_scope_is_never_read(self) -> None:
        """SD-224 (an ``ITEM`` target carries no ``scope``; ``W`` is derived), L9c-R3: an admitted ``ITEM`` record
        carrying a raw ``scope`` (hand-built: step 2 refuses one) has the ``W``, units and policy units of the same
        record without it; and a record naming no item of the work has an empty ``W`` and no units at all (the
        fallback to raw ``scope`` removed)."""

        f = self.worked()
        target = f.item().item_level_target
        plain = f.item_level("PASS")
        scoped_target = {**target, "scope": ["records", "design"]}
        scoped = judgment("REVIEW", scoped_target, "PASS", actor=agent("integrator"), actor_class="AGENT",
                          binding=fresh(agent("integrator"), "il-scoped"))
        nowhere_target = {**target, "of": "sha256:" + "9" * 64, "scope": ["design"]}
        nowhere = judgment("REVIEW", nowhere_target, "PASS", actor=agent("integrator"), actor_class="AGENT",
                           binding=fresh(agent("integrator"), "il-nowhere"))
        f.sc.admit(scoped, nowhere)
        j = f.w().d.j
        self.assertEqual(self.work(f, scoped_target), self.work(f, target))
        self.assertEqual({u for u, _ in self.work(f, target)[0]}, {"records", "notes.a", "notes.b"},
                         "the premise: W is the item's three units")
        self.assertEqual(j._own_units(scoped)[0], j._own_units(plain)[0])
        self.assertNotIn("design", j.judged_units(scoped))
        self.assertEqual(j._policy_units(scoped), j._policy_units(plain))
        self.assertEqual(self.work(f, nowhere_target)[0], frozenset())
        self.assertEqual((j._policy_units(nowhere), j.judged_units(nowhere), j.domain_of(nowhere)), ([], [], None))

    def test_t10_unowned_content_is_outside_w_and_its_maker_an_author(self) -> None:
        """F-S24b, SC-F1's interim: ``ssds.unclassified`` is inside ``W`` only when the scope names it, which the item's
        write scope does not; the maker of the work's unowned change within the scope is an author of the judged
        content (``_unpieced_makers``), so no maker is independent of content its work wrote."""

        f = self.worked(stray=True)
        target = f.item().item_level_target
        judged, producers, makers = self.work(f, target)
        self.assertNotIn(UNCLASSIFIED, {u for u, _ in judged})
        self.assertIn(agent("stray"), makers)
        verdict = f.item_level("PASS")
        self.assertIn(agent("stray"), f.w().d.j.judged_authors(verdict["id"]))

    def test_t10_the_write_scope_is_the_items_at_at(self) -> None:
        """Manual §5.10 (b): the scope is "the item revision's write scope", the revision whose integrated result the
        target names (``at``), never the head's: an R1 tightening after ``at`` (a still-valid split kept, C27) leaves
        the unowned change it now excludes inside ``W``'s scope, so its maker stays an author; the same tightening
        before a part re-integrates narrows the scope of the newer target, whose maker is then not one."""

        f = self.worked(stray=True)
        target = f.item().item_level_target
        tight = 'write_scope = ["records.md", "notes/a.md", "notes/b.md"]'
        amend(f, BLOCK.replace('write_scope = ["records.md", "notes/"]', tight))
        self.assertIsNotNone(f.item().partition, "the premise: the tightening keeps the split")
        self.assertIn(agent("stray"), self.work(f, target)[2], "the scope at at: notes/c.md inside it")
        f.sc.absorb({"notes/a.md": "a drifted\n"})  # o2's output moved: it re-dispatches
        part = next(p for p in f.item().parts if p.share[2] == frozenset({"o2", "o3"}))
        f.work_part(part, {"notes/a.md": "a redone\n"})
        newer = f.item().item_level_target
        self.assertNotEqual(newer, target, "the premise: a newer integrated result")
        self.assertNotIn(agent("stray"), self.work(f, newer)[2], "the tightened scope: notes/c.md outside it")


class SameKeyCopiesBuild:
    """Two accepted plans whose items share a work key (Manual §13.4; §5.10 (b): work copied across items or plans),
    with different write scopes: ``plan.<copy>.item`` on ``records.md`` only, unpartitioned; ``plan.work.item`` on
    ``records.md`` and ``notes/``, partitioned, both parts worked and integrated. Codex's review of ``fb6961cc``, B1,
    its reproduction B. No ``test_`` method."""

    def copies(self, copy: str, both: bool = False) -> PartFlow:
        from ._scenario import OWNER, Scenario, attested
        from .test_partition import FILES, MANIFEST, NOTES, plan

        units = MANIFEST[:MANIFEST.index('    [[unit]]\n    id = "src"')].replace("plan.work", f"plan.{copy}") \
            .replace("plans/work.md", f"plans/{copy}.md")
        narrow = plan() if both else plan().replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["records.md"]')

        class Copies(PartFlow):
            def __init__(self) -> None:
                self.sc = Scenario(units + MANIFEST + NOTES, {**FILES, "plans/work.md": plan(),
                                                              f"plans/{copy}.md": narrow, "notes/a.md": "a\n",
                                                              "notes/b.md": "b\n"})
                self.accept_plan()
                sc = self.sc
                objective = {"unit": f"plan.{copy}.objective", "rev": sc.rev(f"plan.{copy}.objective")}
                item = {"unit": f"plan.{copy}.item", "rev": sc.rev(f"plan.{copy}.item")}
                sc.admit(*attested(judgment("PLAN_ACCEPTANCE", {"units": [f"plan.{copy}"]}, "ACCEPTED", actor=OWNER,
                                            basis=[content(objective["unit"], objective["rev"]),
                                                   content(item["unit"], item["rev"], "PLAN_CONTROL")],
                                            fields={"objective": objective, "items": [item]})))
                self.counter = 0
                self.which = "plan.work.item"

            def item(self):
                return next(i for i in self.w().items.all if i.unit == self.which)

        f = Copies()
        for unit in ("plan.work.item", f"plan.{copy}.item") if both else ("plan.work.item",):
            f.which = unit
            tag = unit.split(".")[1]
            f.spend(f.item().obligation)
            f.partition(f.budget_decision(f.item()), [(["o1"], ["records"]), (["o2", "o3"], ["notes.a", "notes.b"])])
            f.work_part(f.item().parts[0], {"records.md": f"# Records {tag}\n"})
            f.work_part(f.item().parts[1], {"notes/a.md": f"a {tag}\n", "notes/b.md": f"b {tag}\n"})
        f.which = "plan.work.item"
        w = f.w()
        self.assertEqual(len({i.key for i in w.items.all}), 1, "the premise: one work key")
        self.assertEqual(sorted(i.unit for i in w.items.all), sorted(["plan.work.item", f"plan.{copy}.item"]))
        self.assertEqual([list(w.s.plans.item_lint(i.unit)) for i in w.items.all], [[], []], "both lint clean")
        return f


class SameKeyCopies(SameKeyCopiesBuild, unittest.TestCase):
    """B1 at derivation: the item a target names is resolved by its integrations, whichever plan sorts first."""

    def test_the_target_names_its_own_item(self) -> None:
        """§8.3 step 2 and §13.7 (the derived review's target matches, PASS and NO_PASS); §5.10 (b): ``W`` is the
        item revision's write scope, here ``records.md`` and ``notes/``; the authors, the brief's item and the records
        read the same item; the copy owns none of its records (§10.4's objections are the item's own); a target naming
        no integration is no item's."""

        import json as json_

        from ssds.admission.engine import item_level_target_ok

        for copy in ("aaa", "zzz"):
            with self.subTest(copy=copy):
                f = self.copies(copy)
                w, target = f.w(), f.item().item_level_target
                self.assertEqual(f.item().route.route, "item-level-review")
                self.assertEqual(w.item_of_target(target).unit, "plan.work.item")
                for outcome in ("PASS", "NO_PASS"):
                    self.assertTrue(item_level_target_ok(w.d, judgment("REVIEW", target, outcome, actor=HUMAN)),
                                    outcome)
                units = sorted(u for u, _ in w.d.j._target_work(json_.dumps(target, sort_keys=True))[0])
                self.assertEqual(units, ["notes.a", "notes.b", "records"])
                (o,) = [o for o in w.obligations if o.kind == "REVIEW" and o.target == target]
                self.assertEqual(w.judged_authors(o), frozenset({agent("maker")}))
                work = w.briefing.work(o)  # the brief's item, plan and written units (§16.5)
                self.assertEqual((work.plan, sorted(work.written)), (f.item().plan, ["notes.a", "notes.b", "records"]))
                adverse = f.item_level("NO_PASS")
                w = f.w()
                copy_item = next(i for i in w.items.all if i.unit == f"plan.{copy}.item")
                self.assertEqual((copy_item._item_level_records, f.item()._item_level_records),
                                 ([], [adverse["id"]]))
                # a target naming no integration (a hand-built ``changes: []``) is no item's: fail closed
                bare = judgment("REVIEW", {**target, "changes": []}, "NO_PASS", actor=HUMAN)
                f.sc.admit(bare)
                w = f.w()
                self.assertIsNone(w.item_of_target(bare["target"]))
                self.assertEqual(w.d.j._target_work(json_.dumps(bare["target"], sort_keys=True))[0], frozenset())
                self.assertNotIn(bare["id"], f.item()._item_level_records)


class BothCopies(SameKeyCopiesBuild, unittest.TestCase):
    """Both same-key items partitioned and integrated, each with its own target (the same-family check of
    ``85be79bc``, N2 and N5)."""

    def test_each_target_is_its_own_items(self) -> None:
        """§3.4 type 3 and §13.7: a target names one item's integrated result; a target mixing the two items'
        integrations names neither (it is no derived result); each item's records are its own."""

        from ssds.admission.engine import item_level_target_ok

        for copy in ("aaa", "zzz"):
            with self.subTest(copy=copy):
                f = self.copies(copy, both=True)
                w = f.w()
                targets = {i.unit: i.item_level_target for i in w.items.all}
                self.assertNotEqual(*targets.values())
                for unit, target in targets.items():
                    self.assertEqual([i.unit for i in w.items.all if i.owns_target(target)], [unit])
                    self.assertTrue(item_level_target_ok(w.d, judgment("REVIEW", target, "PASS", actor=HUMAN)))
                original, other = targets["plan.work.item"], targets[f"plan.{copy}.item"]
                mixed = {**original, "changes": sorted(set(original["changes"]) | set(other["changes"]))}
                self.assertEqual([i.unit for i in w.items.all if i.owns_target(mixed)], [])
                reviews = {}
                for unit in targets:
                    f.which = unit
                    reviews[unit] = f.item_level("NO_PASS", findings=[{"part": 0, "units": ["records"]}])["id"]
                w = f.w()
                self.assertEqual({i.unit: i._item_level_records for i in w.items.all},
                                 {u: [r] for u, r in reviews.items()})

    def test_the_carried_set_reads_the_targets_own_parts(self) -> None:
        """L9c-R6: the carried set reads the current results of the parts of the item the target names, never a
        same-key copy's. A spy on ``current_result`` records which transformations it reads."""

        from unittest import mock

        for copy in ("aaa", "zzz"):
            with self.subTest(copy=copy):
                f = self.copies(copy, both=True)
                w = f.w()
                item = f.item()
                own = {p.latest_integrated.transformation for p in item.parts}
                asked: list[str] = []
                real = type(w).current_result

                def spy(self_, x, *args, **kw):
                    asked.append(x)
                    return real(self_, x, *args, **kw)

                with mock.patch.object(type(w), "current_result", spy):
                    self.assertEqual(w.item_level_carried(item.item_level_target), [])
                self.assertEqual(set(asked), own)


class RTightening(unittest.TestCase):
    """An R1 tightening that drops an integrated part keeps the item's own item-level review its own (the same-family
    check of ``85be79bc``, RB1): R1 keeps the work key and the obligation (§13.4), so the dropped part's integration
    is still this item's work, and a finding naming it counts as naming no part, the principal's to decide (E32,
    E-R5; B9: a finding is never lost)."""

    def test_rb1_an_r1_tightening_keeps_the_items_own_review(self) -> None:
        from .test_partition import partitioned_and_worked

        f = partitioned_and_worked()
        target = f.item().item_level_target
        adverse = f.item_level("NO_PASS", findings=[{"part": 1, "units": ["notes.a"]}])
        amend(f, BLOCK.replace('write_scope = ["records.md", "notes/"]', 'write_scope = ["records.md"]'))
        item, w = f.item(), f.w()
        self.assertEqual(item.key, target["of"], "the premise: R1 keeps the work key")
        self.assertEqual(len(item._all_parts), 1, "the premise: the tightening dropped the notes part")
        self.assertEqual(w.item_of_target(target).unit, item.unit)
        self.assertIn(adverse["id"], item._item_level_records)
        self.assertEqual((item.no_part_objections, item.no_part_condition), ([adverse["id"]], True))


if __name__ == "__main__":
    unittest.main()
