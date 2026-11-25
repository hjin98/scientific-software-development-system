"""F-W2 / SD-247: an empty derived task scope judges no sibling content (Manual §5.10 (b), (f)).

Signed Admission and the real scratch publisher exercise partition, review, integration, currency and reach.
The underived principal control also uses signed Admission. No real ledger, network or model-derived oracle.
"""
from __future__ import annotations

import json
from dataclasses import replace
import unittest

from ssds.derivation import Workflow, derive
from ssds.derivation.context import derived_context, producing_context
from ssds.derivation.state import UNKNOWN
from ssds.derivation.workflow import make
from ssds.dispatcher.requests import integration_request
from ssds.ledger.read import transformation_id, with_id

from . import test_gate_lift_l7f as l7f
from . import test_gate_lift_l9c as l9c
from ._fixtures import admission_body, chain_of, record, structure_of, tree
from ._scenario import agent, fresh, judgment, retained_output_units, structure_deltas
from .test_gate_lift_l8b import partition_spent
from .test_judgment import History, key
from .test_routes import Flow


class EmptyPart(l9c.ItemLevelBuild):
    def test_empty_item_review_has_no_authors_or_content_minimum(self):
        """SD-247 applies to the item-level obligation too; SD-46's minimum is vacuous for empty W."""
        partition_spent(self)
        self.work_part(0, {})
        self.work_part(1, {})
        o = self.item_review()
        self.assertEqual(self.w().judged_authors(o), frozenset(), "SD-247: no outputs or judged authors")
        got, review, _ = self.by_reviewer(o, self.item_verdict(o.target, basis=[]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertEqual(w.d.j.judged_content(review["id"]), frozenset())
        self.assertEqual(w.d.j.judged_authors(review["id"]), frozenset())
        self.assertFalse(w.d.j.nonind(review["id"]))
        self.assertTrue(w.covers_judged_content(review["id"]))
        self.assertEqual(w.items.all[0].discharge(), "DISCHARGED", "Manual §13.7: the item-level review passes")

    def empty_review(self):
        partition_spent(self)
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe sibling.\n"})
        part = self.w().items.all[0].parts[1]
        self.issued1 = self.issue_for(part.obligation)
        result, self.x1 = self.part_result(self.issued1, {})
        got = self.put(self.signed(self.issued1, [result]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertEqual(derived_context(w.s, result), ((), w.items.all[0].key), "SD-247: derived empty share")
        self.assertEqual(w.d.j._context(self.x1), ((), w.items.all[0].key))
        self.assertEqual(retained_output_units(w.s, self.x1, w.s.view), set(),
                         "Manual §5.10 (b): the empty task scope retains no sibling output")
        o = self.review_obligation(self.x1)
        self.assertEqual(w.judged_authors(o), frozenset(), "SD-247: judge selection has no authors to exclude")
        req, review, _ = self.reviewer_request(self.x1, self.verdict(self.x1, basis=[]), slots=l9c.NONE_FOUND)
        got = self.put(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        j = w.d.j
        self.assertEqual(j.judged_content(review["id"]), frozenset(), "Manual §5.10 (b): task's write scope")
        self.assertEqual(j.judged_authors(review["id"]), frozenset(), "SD-247: no pieces, no authors")
        self.assertFalse(j.nonind(review["id"]), "Manual §5.10 (f), SD-247: this fresh review is independent")
        self.assertTrue(w.covers_outputs(review["id"], self.x1), "SD-46: every unit of empty W, vacuously")
        self.assertTrue(w._qualifies(o, review["id"]))
        self.assertEqual(w.discharge(o), "DISCHARGED")
        got = self.put(integration_request(self.issued1, result["target"]["candidate"],
                                           len(self.entries()) - 1, self.head()))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        self.assertEqual(self.w().items.all[0].parts[1].discharge(), "DISCHARGED", "I6: empty part integrates")
        return review["id"]

    def test_empty_part_integrates_and_stays_discharged_when_sibling_moves(self):
        review = self.empty_review()
        self.foreign({"records.md": "# Records\nMoved by someone else.\n"})
        self.assertEqual(self.put(self.human_request_at_head(), set_ref=False).decision, "ACCEPT")
        w = self.w()
        self.assertTrue(w.d.j.supports_integration(review, w.s.n), "SD-247: the empty W is unchanged by drift")
        self.assertEqual([p.discharge() for p in w.items.all[0].parts], ["OPEN", "DISCHARGED"],
                         "Manual §10.4 + §5.10 (b): only the sibling's judged output moved")
        self.issued0, self.x0 = self.work_part(0, {"records.md": "# Records\nThe sibling, again.\n"})
        w = self.w()
        self.assertTrue(w.d.j.supports_integration(review, w.s.n),
                        "Manual §5.10 (b): sibling content outside the empty scope cannot stale W")
        self.assertEqual([p.discharge() for p in w.items.all[0].parts], ["DISCHARGED", "DISCHARGED"],
                         "Manual §10.4: no judged output of the empty part moved")

    def test_adverse_empty_review_reaches_only_its_own_target(self):
        own = self.empty_review()
        sibling = next(r for r in self.w().s.of_kind("REVIEW")
                       if self.w().s.record(r)["target"].get("transformation") == self.x0)
        adverse = record("REVIEW", target={"transformation": self.x1}, frame={"transformation": self.x1},
                         outcome="NO_PASS", actor=self.human())
        got = self.human_put(adverse)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        j = self.w().d.j
        self.assertEqual(j.judged_content(adverse["id"]), frozenset())
        # Manual §5.10 (c): an empty W objection reaches only its own target, never a sibling.
        self.assertTrue(j.same_work(adverse["id"], own))
        self.assertFalse(j.same_work(adverse["id"], sibling))
        self.assertTrue(j.reaches_target(adverse["id"], "REVIEW", {"transformation": self.x1}))
        self.assertFalse(j.reaches_target(adverse["id"], "REVIEW", {"transformation": self.x0}))
        self.assertFalse(j.vetoed(sibling))


class Underived(l7f.CaseB):
    def test_principal_without_derived_scope_stays_unbounded(self):
        result, x, _ = self.first()
        w = self.wf()
        self.assertNotIn("write_scope", result["binding"], "the signed principal authors no scope")
        pieces, _, _ = w.d.j._transformation_work(x, None)
        self.assertIn("plan.work.item", {u for u, _ in pieces}, "SD-247: underived stays unbounded, fail-closed")
        self.assertEqual(w.d.j.transformation_authors(x), frozenset(result["binding"]["lineage"]),
                         "Manual §5.10 (b), (f): the recorded producing session remains excluded")
        self.assertEqual(producing_context(w.s, result), ((x, None, None), ()), "R41 + SD-247")
        self.assertEqual(w.d.j._context(x), (None, None))

    def test_explicit_empty_authored_scope_stays_unbounded(self):
        """SD-247: an authored [] is not a derived empty share; R41 retains the underived fallback."""
        _, result, amend, x, cand, issued = self.principal(self.o, slots=l7f.UNCERTAIN)
        result["binding"]["write_scope"] = []
        result = with_id(result)
        req = self.signed(issued, [result, amend], extra={"candidates": [cand]})
        self.assert_records_only(self.put(req), result, amend)
        j = self.wf().d.j
        self.assertEqual(producing_context(j.s, result), ((x, None, None), ()))
        self.assertIn("plan.work.item", {u for u, _ in j._transformation_work(x, None)[0]},
                      "SD-247: explicit authored emptiness stays unbounded")
        self.assertEqual(j.transformation_authors(x), frozenset(result["binding"]["lineage"]),
                         "Manual §5.10 (f): the producing session remains excluded")


class EmptyReviewPolicy(EmptyPart):
    """SD-248 / item 144: use distinct plan and default owners to discriminate F-W2 N4."""

    def extra_policy(self):
        return super().extra_policy() + (f'\n[domains.plan]\nowner = "{self.human()}"\n'
                                        '[domains.""]\nowner = "human:SHA256:default"\n')

    def test_empty_part_uses_plan_owner_and_nonempty_review_keeps_its_domain(self):
        rid = self.empty_review()
        w = self.w()
        j = w.d.j
        self.assertEqual(w.s.view.structure.domain(w.items.all[0].plan), "plan")
        self.assertEqual(j.domain_of(w.s.record(rid)), "plan", "SD-248: the producing obligation's domain")
        self.assertEqual(j.owner(w.s.record(rid)), self.human(), "SD-248: not the default owner")
        sibling = next(r for r in w.s.of_kind("REVIEW")
                       if w.s.record(r)["target"].get("transformation") == self.x0)
        self.assertTrue(j.judged_content(sibling), "nonempty control")
        self.assertIsNone(j.domain_of(w.s.record(sibling)),
                          "Manual §5.10 (e): EVIDENCE_RECORD content has no D1-D4 or plan domain")
        self.assertEqual(j.owner(w.s.record(sibling)), "human:SHA256:default")

    def test_empty_item_review_uses_plan_owner(self):
        partition_spent(self)
        self.work_part(0, {})
        self.work_part(1, {})
        o = self.item_review()
        got, review, _ = self.by_reviewer(o, self.item_verdict(o.target, basis=[]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        w = self.w()
        self.assertFalse(w.d.j.judged_content(review["id"]))
        self.assertEqual(w.d.j.domain_of(review), w.domain_of(o), "SD-248: same domain as the obligation")
        self.assertEqual(w.d.j.owner(review), self.human(), "SD-248: plan owner, not default")

    def changed_plan_domain_workflow(self):
        """Derivation-only kind migration: today's Admission cannot release an old domain (F16).

        Extend the signed fixture history below the derivation owner, without mocking historical
        resolution. This qualifies Judgments on that history, not Admission of a kind migration.
        """
        w = self.w()
        manifest = self.text(".ssds/manifest.toml")
        old = 'id = "plan.work"\nkind = "PLAN"'
        self.assertEqual(manifest.count(old), 1)
        moved = self.candidate_on(self.head(), {
            ".ssds/manifest.toml": manifest.replace(old, 'id = "plan.work"\nkind = "D3"')})
        before, after = w.s.view.structure, structure_of(self.trees(moved))
        n = w.s.n + 1
        body = admission_body(n, self.head(), moved, deltas=structure_deltas(before, after),
                              integrates=transformation_id(self.head(), moved))
        entry = replace(chain_of("demo", [body]).entries[0], position=n, digest="sha256:" + "ef" * 32)
        # Keep every original digest/object: target.at and stored task envelopes name them.
        chain = replace(w.s.h.chain, entries=(*w.s.h.chain.entries, entry))
        changed = Workflow(derive(chain, self.trees))
        self.assertEqual(changed.s.view.structure.domain("plan.work"), "D3")
        return changed

    def test_empty_part_domain_uses_issue_position_after_plan_domain_changes(self):
        """SD-248 / Manual §5.10(e): producing obligation at issue, not the changed head (N1)."""
        rid = self.empty_review()
        position = self.issued1.envelope["issued_at_position"]
        w = self.changed_plan_domain_workflow()
        historical = Workflow.historical(w.s.h, position)
        self.assertLess(position, w.s.n)
        self.assertEqual(historical.s.view.structure.domain("plan.work"), "plan")
        self.assertFalse(w.d.j.judged_content(rid), "SD-248: W stays empty")
        self.assertEqual(w.d.j.domain_of(w.s.record(rid)), "plan", "SD-248: issue-position plan domain")
        self.assertEqual(w.d.j.owner(w.s.record(rid)), self.human(), "SD-248: historical plan policy domain")

    def test_empty_item_domain_uses_target_at_after_plan_domain_changes(self):
        """SD-248 / Manual §5.10(e): integrated ITEM at target.at, not the changed head (N1)."""
        partition_spent(self)
        self.work_part(0, {})
        self.work_part(1, {})
        o = self.item_review()
        got, review, _ = self.by_reviewer(o, self.item_verdict(o.target, basis=[]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        at = review["target"]["at"]
        w = self.changed_plan_domain_workflow()
        position = w.d.j._position_of_state(at)
        self.assertIsNotNone(position)
        self.assertLess(position, w.s.n)
        self.assertEqual(Workflow.historical(w.s.h, position).s.view.structure.domain("plan.work"), "plan")
        self.assertFalse(w.d.j.judged_content(review["id"]), "SD-248: W stays empty")
        self.assertEqual(w.d.j.domain_of(review), "plan", "SD-248: target.at plan domain")
        self.assertEqual(w.d.j.owner(review), self.human(), "SD-248: historical plan policy domain")


# Inherited tests keep their original modules and owners; these classes borrow fixture machinery only.
for _class, _base in ((EmptyPart, l9c.ItemLevelBuild), (Underived, l7f.CaseB), (EmptyReviewPolicy, EmptyPart)):
    for _name in dir(_base):
        if _name.startswith("test_") and _name not in _class.__dict__:
            setattr(_class, _name, None)
del _class, _base


class EmptyWorkControls(unittest.TestCase):
    def test_integrated_empty_scope_has_no_authors_and_no_content_minimum(self):
        h = History()
        x = h.enact("a", "k", {"u": 1}, "A")
        review = judgment("REVIEW", {"integrated": "JOINT_INVARIANT", "of": "inv-empty",
                                    "at": f"sha256:{h.sc.position - 1:064x}", "changes": [x], "scope": []},
                          "PASS", actor=agent("reviewer"))
        h.sc.admit(review)
        w = Workflow(h.derive())
        self.assertEqual(w.d.j.judged_content(review["id"]), frozenset(), "Manual §5.10 (b): invariant scope")
        self.assertEqual(w.d.j.judged_authors(review["id"]), frozenset(), "SD-247 covers work judgments")
        self.assertTrue(w.covers_judged_content(review["id"]), "SD-46: empty W is covered without content reads")

    def test_unknown_authorship_outside_empty_work_stays_fail_closed(self):
        j = History().derive().j
        self.assertEqual(j._authors_of([]), frozenset({UNKNOWN}), "non-work empty input retains fail-closed reading")
        self.assertEqual(j._authors_of([("missing", "sha256:" + "0" * 64)]), frozenset({UNKNOWN}),
                         "Manual §5.10 (b): unresolvable piece has unknown authors")
        self.assertEqual(j._authors_of([("u", j.s.view.rev("u"))]), frozenset({UNKNOWN}),
                         "Manual §5.10 (b): legacy content has no admitted authoring record")


class UnderivedWorkControls(unittest.TestCase):
    """B1: legacy/hand-built targets bypass today's Admission target refusals, but not derivation's fail-closed rule.

    These tests run the real W, authorship and classification owners, without test_judgment's item-scope seam.
    Expected UNKNOWN is SD-247's never-derived control and Manual §5.10 (f)'s unknown-authorship exclusion.
    """

    def assert_unknown_review(self, h, target):
        review = judgment("REVIEW", target, "PASS", actor=agent("A"))
        h.sc.admit(review)
        j = h.derive().j
        self.assertEqual(j.judged_content(review["id"]), frozenset())
        self.assertEqual(j.judged_authors(review["id"]), frozenset({UNKNOWN}),
                         "SD-247: unresolved W is not a derived empty W")
        self.assertTrue(j.nonind(review["id"]), "Manual §5.10 (f): UNKNOWN never disjoint from agent lineage")
        return j

    def test_unresolved_item_stays_unknown(self):
        h = History()
        h.enact("a", "k", {"u": 1}, "A")
        target = {"integrated": "ITEM", "of": key("k"), "at": f"sha256:{h.sc.position - 1:064x}", "changes": []}
        j = self.assert_unknown_review(h, target)
        self.assertIsNone(j._item_scope(target, h.sc.position - 2), "SD-247: no item is not an empty item")

    def test_never_submitted_transformation_stays_unknown(self):
        h = History()
        h.enact("a", "k", {"u": 1}, "A")
        x = "sha256:" + "ab" * 32
        j = self.assert_unknown_review(h, {"transformation": x})
        self.assertEqual(j.transformation_authors(x), frozenset({UNKNOWN}), "pre-review selection also fails closed")

    def test_unresolved_integrated_state_stays_unknown(self):
        h = History()
        x = h.enact("a", "k", {"u": 1}, "A")
        self.assert_unknown_review(h, {"integrated": "JOINT_INVARIANT", "of": "inv", "at": "sha256:" + "cd" * 32,
                                       "changes": [x], "scope": ["u"]})

    def test_transformation_without_base_position_stays_unknown(self):
        h = History()
        h.candidate({"u": 1}, "A", "k", ["u"])
        result = h.sc.entries[-1]["records"][0]
        result["target"]["base"] = "f" * 40  # a tree never observed in this prefix
        x = transformation_id(result["target"]["base"], result["target"]["candidate"])
        result["target"]["transformation"] = x
        result["frame"] = {"transformation": x}
        h.sc.entries[-1]["records"] = [with_id(result)]
        j = self.assert_unknown_review(h, {"transformation": x})
        self.assertEqual(j.transformation_authors(x), frozenset({UNKNOWN}))

    def test_conflicted_recomputed_work_stays_unknown(self):
        h = History()
        x = h.candidate({"u": 1}, "A", "k", ["u"])
        h.enact("foreign", "other", {"u": 2}, "B")
        j = h.derive().j
        self.assertEqual(j._transformation_work(x, j.s.n), (frozenset(), {}, frozenset({UNKNOWN})),
                         "Manual §7.4 + SD-247: no merged frame supplies no derived W")

    def test_item_obligation_keeps_unpieced_maker_and_unknown(self):
        """N2: a real item owns a moved-unit integration; its old path retains unowned bytes (SC-F1 interim).

        Hand-built integration with real structural deltas; no mock of item lookup, W or obligation authorship.
        It is not a claim that today's Admission allows this out-of-scope structural change.
        """
        f = Flow()
        sc, item = f.sc, f.item()
        base = sc.head
        moved = sc.manifest.replace('scope = [{ path = "records.md" }]',
                                    'scope = [{ path = "moved/records.md" }]')
        self.assertNotEqual(moved, sc.manifest)
        files = {**sc.files, "moved/records.md": "Moved.\n"}
        cand = sc.add_tree(tree(files, moved))
        x = transformation_id(base, cand)
        result = record("TASK_RESULT", target={"task": "move", "base": base, "candidate": cand, "transformation": x},
                        outcome="COMPLETE", actor=agent("maker"), actor_class="AGENT", frame={"transformation": x})
        result["binding"] = dict(fresh(agent("maker"), "move"), obligation=item.obligation.id,
                                 item_key=item.key, write_scope=["records.md"])
        sc.admit(with_id(result))
        before, after = structure_of(sc.trees[base]), structure_of(sc.trees[cand])
        sc.entries.append(admission_body(sc.position, base, cand, integrates=x, deltas=structure_deltas(before, after)))
        sc.head, sc.files, sc.manifest, sc.structure = cand, files, moved, after
        w = f.w()
        at = w.s.h.chain.entries[-1].digest
        target = {"integrated": "ITEM", "of": item.key, "at": at, "changes": [at]}
        self.assertIsNotNone(w.item_of_target(target), "the real item resolver must own this target")
        self.assertEqual(w.d.j._target_work(json.dumps(target, sort_keys=True)),
                         (frozenset(), {}, frozenset({agent("maker")})), "moved content has a maker but no W piece")
        o = make("REVIEW", target)
        self.assertEqual(w.judged_authors(o), frozenset({agent("maker"), UNKNOWN}),
                         "SC-F1 interim + SD-247: unpieced work is not clean empty work")
        self.assertEqual(w.eligible_judges(o), (), "Manual §5.10 (f): unknown authorship bars an agent reviewer")


if __name__ == "__main__":
    unittest.main()
