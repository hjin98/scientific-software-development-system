"""F-S24b: a work judgment's judged content ``W`` holds every unit its scope covers, in any entry form (Manual §5.10 (b)).

C39's batch 9 routed F-S24b and Codex Astra's check at e68a4a88 confirmed it by a probe
(``qualification/ssds80/C39-DECISION-CHECK-E68A4A88-CODEX.md``): ``W`` was built from ``work & scope`` over the raw
scope entries, so a unit covered by a file-path entry fell out of ``W``, and with it its authors. The probe's five
cases are the first tests here, through the real ledger fixture and ``derive``; the rest pin the containment reading
(the write-scope owner's rule) at the helper, for forms the ledger schema does not yet admit in a binding.
"""

from __future__ import annotations

import unittest

from ssds.content import UNCLASSIFIED
from ssds.derivation.judgment import _scope_units
from ssds.ledger.read import with_id

from ._scenario import Scenario, agent, judgment, submit
from .test_gate_lift_l4c import HEADED, WITH_P
from .test_judgment import History, actor, key


def _review(h: History, target_kind: str, scope: list[str]) -> str:
    if target_kind == "transformation":
        x = h.candidate({"u": 1}, "A", "k", scope)
        target, frame = {"transformation": x}, {"transformation": x}
    else:
        h.enact("a", "k", {"u": 1}, "A", scope=scope)
        target = {"integrated": "ITEM", "of": key("k"), "at": f"sha256:{h.sc.position - 1:064x}", "changes": [],
                  "scope": scope}
        frame = "ADMITTED"
    record = judgment("REVIEW", target, "PASS", actor="human:SHA256:reviewer", frame=frame)
    h.sc.admit(record)
    return record["id"]


class ThroughDerivation(unittest.TestCase):
    """Codex's probe cases, both work-target forms."""

    def test_a_unit_named_by_its_file_is_judged_with_its_author(self) -> None:
        for target_kind in ("transformation", "integrated"):
            for scope in (["u"], ["u.md"]):
                with self.subTest(target=target_kind, scope=scope):
                    h = History()
                    rid = _review(h, target_kind, scope)
                    d = h.derive()
                    self.assertEqual({u for u, _ in d.j.judged_content(rid)}, {"u"})
                    self.assertEqual(d.j.judged_authors(rid), frozenset({actor("A")}))

    def test_a_mixed_scope_keeps_both_authors(self) -> None:
        h = History()
        h.enact("a", "k", {"v": 1}, "B", scope=["v"])
        x = h.candidate({"u": 1}, "A", "k", ["u.md", "v"])
        record = judgment("REVIEW", {"transformation": x}, "PASS", frame={"transformation": x})
        h.sc.admit(record)
        d = h.derive()
        self.assertEqual({u for u, _ in d.j.judged_content(record["id"])}, {"u", "v"})
        self.assertEqual(d.j.judged_authors(record["id"]), frozenset({actor("A"), actor("B")}))

    def test_a_covered_unit_the_work_did_not_change_is_not_judged(self) -> None:
        h = History()
        h.enact("other", "j", {"w": 7}, "H", scope=["w"])
        x = h.candidate({"u": 1}, "A", "k", ["u.md", "w.md"])
        record = judgment("REVIEW", {"transformation": x}, "PASS", frame={"transformation": x})
        h.sc.admit(record)
        d = h.derive()
        self.assertEqual({u for u, _ in d.j.judged_content(record["id"])}, {"u"})
        self.assertEqual(d.j.judged_authors(record["id"]), frozenset({actor("A")}))

    def test_a_composite_scope_holds_its_part_and_a_part_scope_not_its_composite(self) -> None:
        for scope, expected in ((["notes"], {"notes", "p"}), (["p"], {"p"})):
            with self.subTest(scope=scope):
                sc = Scenario(WITH_P, dict(HEADED))
                x, _, result = submit(sc, {"notes.md": "# N\nn\n# P\np2\n"}, agent("maker"), "t")
                result["binding"].update({"write_scope": scope, "item_key": key("k"), "lineage": [agent("maker")]})
                sc.entries[-1]["records"] = [with_id(result)]
                record = judgment("REVIEW", {"transformation": x}, "PASS", frame={"transformation": x})
                sc.admit(record)
                d = sc.derive()
                self.assertEqual({u for u, _ in d.j.judged_content(record["id"])}, expected)
                self.assertEqual(d.j.judged_authors(record["id"]), frozenset({agent("maker")}))


class ContainmentReading(unittest.TestCase):
    """The helper's rule for forms the binding grammar does not admit yet (a prefix, a nested path)."""

    def test_prefix_and_nested_path_entries(self) -> None:
        sc = Scenario('[[unit]]\nid = "u"\nkind = "D4"\nscope = [{ path = "src/u.md" }]\n', {"src/u.md": "u0\n"})
        view = sc.view()
        for entries, expected in ((["src/"], {"u"}), (["src/u.md"], {"u"}), (["src/other.md"], set()),
                                  (["u"], {"u"}), ([], set())):
            with self.subTest(entries=entries):
                self.assertEqual(_scope_units(view, view, {"u"}, entries), expected)
        self.assertEqual(_scope_units(view, view, {"u"}, None), {"u"})

    def test_unowned_content_is_judged_only_when_named(self) -> None:
        sc = Scenario("", {"notes.txt": "n\n"})
        view = sc.view()
        self.assertIn(UNCLASSIFIED, view.structure.units)
        self.assertEqual(_scope_units(view, view, {UNCLASSIFIED}, ["notes.txt"]), set())
        self.assertEqual(_scope_units(view, view, {UNCLASSIFIED}, [UNCLASSIFIED]), {UNCLASSIFIED})


if __name__ == "__main__":
    unittest.main()
