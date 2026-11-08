"""Gate-lift plan L6: the repairs of its whole-delta same-family check (plan §4.8, revision 86; R86, R91, A8, I10's
"an earlier decision stands"; the per-derive cost). Each test follows a probe of that check
(``/tmp/claude-1000/samefam-l6final/probes/``, scratch) and fails on ``272bd109``.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation import Workflow
from ssds.derivation.reports import Reports

from . import test_gate_lift_l6d as l6d
from .test_gate_lift_l6d import human
from .test_routes import Flow


class Repairs(unittest.TestCase):
    def test_a_fenced_then_reapplied_amend_answers_the_revert(self) -> None:
        """B1, R86's wait: "answered ACCEPT and its re-application pending" waits only until the re-application;
        then the re-applied change is read (SD-178's check), not left pending forever."""

        f, n, base, cand = l6d.NonItem().fenced_plan_change()
        f.sc.absorb({})
        f.sc.entries[-1]["obs"] = cand
        f.sc.head = cand
        f.sc.files = {p: e.data.decode() for p, e in f.sc.trees[cand].items() if p != ".ssds/manifest.toml"}
        commits = {"fences": {f.sc.entries[n + 1]["absorption"]["fence"]["fence_commit"]}, "edges": [(base, cand)]}

        def ancestry(a: str, b: str) -> bool:
            return a == b or any(a == x and (b == y or b in commits["fences"]) for x, y in commits["edges"])

        w = lambda: Workflow(f.sc.derive(ancestry=ancestry))  # noqa: E731
        late = lambda: [o for o in w().obligations if o.kind == "COORDINATE" and "late" in o.target]  # noqa: E731
        f.sc.admit(human(Reports(w()).late_attention(n).id, "REJECT"))
        (revert,) = late()
        _, change = f.decide(revert, "AMEND", plan_change={"notes.txt": "reverted\n"})
        before = f.sc.head
        f.integrate(*change)
        m = f.sc.position - 1
        commits["edges"].append((before, f.sc.head))
        commits["fences"].add(f.sc.fence(m))
        f.sc.refused()
        f.sc.admit(human(Reports(w()).fence_attention(m).id, "ACCEPT"))
        self.assertEqual(w().readiness(late()[0]).state, "WAITING", "its re-application is pending")
        (reapply,) = [o for o in w().obligations if o.kind == "COORDINATE" and "reapply" in o.target]
        _, change = f.decide(reapply, "AMEND", plan_change={"notes.txt": "reverted again\n"})
        f.integrate(*change)
        self.assertEqual(late(), [], "the re-applied change answers the revert")

    def test_a_records_only_late_reject_derives_nothing(self) -> None:
        """B2, A8: a records-only admission has nothing to revert; its late decision derives nothing further."""

        f = Flow()
        head = f.sc.head
        f.sc.admit()  # records-only: C_n = B_n
        n = f.sc.position - 1
        rewrite = f.sc.absorb({"records.md": "# Records\nforeign rewrite\n"})
        f.sc.observe(head)  # the head returns: late

        def ancestry(a: str, b: str) -> bool:
            return a == b or (rewrite not in (a, b))

        w = lambda: Workflow(f.sc.derive(ancestry=ancestry))  # noqa: E731
        self.assertIn(n, Reports(w())._late)
        f.sc.admit(human(Reports(w()).late_attention(n).id, "REJECT"))
        self.assertEqual([o for o in w().obligations if o.kind == "COORDINATE" and "late" in o.target], [])

    def test_a_reapply_survives_a_later_late_publication(self) -> None:
        """B3, I10: "a fence decision already admitted before an ABA return reaches C_n keeps its consequences, as
        ordinary work ... The late publication is a new event with its own decision"."""

        f, n, base, cand = l6d.NonItem().fenced_plan_change()
        fence = f.sc.entries[n + 1]["absorption"]["fence"]["fence_commit"]
        ancestry = lambda a, b: a == b or (a == base and b in (cand, fence))  # noqa: E731
        w = lambda: Workflow(f.sc.derive(ancestry=ancestry))  # noqa: E731
        f.sc.admit(human(Reports(w()).fence_attention(n).id, "ACCEPT"))
        f.sc.absorb({})
        f.sc.entries[-1]["obs"] = cand
        f.sc.head = cand
        obligations = w().obligations
        self.assertTrue([o for o in obligations if o.kind == "COORDINATE" and "reapply" in o.target])
        self.assertIn(Reports(w()).late_attention(n).id, {o.id for o in obligations})

    def test_one_classification_per_derive(self) -> None:
        """B4: publication is classified once per history and position, whatever the number of readers."""

        from unittest import mock

        from ssds.derivation import publication

        t = l6d.Fenced()
        t.settle()
        t.decide_fence("REJECT")
        head = len(t.f.sc.entries) - 1
        built = []
        original = publication.Publication.__init__

        def counting(self, history, position=None):
            built.append(position)
            original(self, history, position)

        with mock.patch.object(publication.Publication, "__init__", counting):
            w = t.w()
            for o in w.obligations:
                w.readiness(o)
        self.assertEqual(built.count(head), 1, "one classification at the head, not one per item or reader")

if __name__ == "__main__":
    unittest.main()
