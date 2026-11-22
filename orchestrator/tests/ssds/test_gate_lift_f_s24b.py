"""F-S24b: a work judgment's judged content ``W`` holds every unit its scope covers, in any entry form (Manual §5.10 (b)).

C39's batch 9 routed F-S24b and Codex Astra's check at e68a4a88 confirmed it by a probe
(``qualification/ssds80/C39-DECISION-CHECK-E68A4A88-CODEX.md``): ``W`` was built from ``work & scope`` over the raw
scope entries, so a unit covered by a file-path entry fell out of ``W``, and with it its authors. The probe's five
cases are the first tests here, through the real ledger fixture and ``derive``; the rest pin the containment reading
(the write-scope owner's rule) at the helper, for forms the ledger schema does not yet admit in a binding. The
``FailClosed`` cases are the same-family check of b6cf8417's blockers: unowned content's makers and a deleted unit's
deleter stay among the authors.

Gate-lift L9c (SD-224): an item-level review's ``W`` is read in its item's write scope at ``at``, never the record's
``scope``. These histories have no plan item, so the integrated cases declare item ``k``'s write scope through
``test_judgment.item_scoped`` and their targets carry no ``scope``: the earlier raw-scope form is replaced by SD-224,
the containment expectations unchanged.
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.content import UNCLASSIFIED
from ssds.derivation.state import UNKNOWN
from ssds.derivation.judgment import Judgments, _scope_units
from ssds.ledger.read import transformation_id, with_id

from ._fixtures import admission_body, record, structure_of, tree
from ._scenario import Scenario, agent, fresh, judgment, structure_deltas, submit
from .test_gate_lift_l4c import HEADED, WITH_P
from .test_judgment import FILES, ITEM_SCOPES, UNITS, History, actor, item_scoped, key

_ITEM_SCOPE = item_scoped()  # SD-224: each hand-built history declares item ``k``'s write scope (test_judgment)


def setUpModule() -> None:
    _ITEM_SCOPE.start()


def tearDownModule() -> None:
    _ITEM_SCOPE.stop()
    ITEM_SCOPES.clear()  # the seam's state is this module's only (the same-family check of 88967448, N5)


def _review(h: History, target_kind: str, scope: list[str]) -> str:
    if target_kind == "transformation":
        x = h.candidate({"u": 1}, "A", "k", scope)
        target, frame = {"transformation": x}, {"transformation": x}
    else:
        h.enact("a", "k", {"u": 1}, "A", scope=scope)
        ITEM_SCOPES[key("k")] = list(scope)
        target = {"integrated": "ITEM", "of": key("k"), "at": f"sha256:{h.sc.position - 1:064x}", "changes": []}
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


def _integrated_review(h: History, scope: list[str]) -> dict:
    ITEM_SCOPES[key("k")] = list(scope)
    target = {"integrated": "ITEM", "of": key("k"), "at": f"sha256:{h.sc.position - 1:064x}", "changes": []}
    record_ = judgment("REVIEW", target, "PASS", actor="human:SHA256:reviewer")
    h.sc.admit(record_)
    return record_


def _enact_delete(h: History, path: str, author: str, owner: str, scope: list[str]) -> None:
    """An integrated enactment for item ``k`` that deletes ``path``."""

    sc = h.sc
    base = sc.head
    merged = {p: v for p, v in sc.files.items() if p != path}
    candidate = sc.add_tree(tree(merged, sc.manifest))
    x = transformation_id(base, candidate)
    result = record("TASK_RESULT", target={"task": owner, "candidate": candidate, "transformation": x, "base": base},
                    outcome="COMPLETE", actor=actor(author), actor_class="AGENT", frame={"transformation": x})
    result["binding"] = fresh(actor(author), owner, [actor(author)], write_scope=scope, item_key=key("k"))
    sc.entries.append(admission_body(sc.position, base, candidate, records=[with_id(result)], integrates=x))
    sc.files = merged
    sc.head = candidate


class FailClosed(unittest.TestCase):
    """The same-family check of b6cf8417: two cases the raw entries failed closed on must not now fail open."""

    def test_a_maker_whose_work_wrote_unowned_content_is_not_independent_of_it(self) -> None:
        maker = actor("M")
        for scope in (["u.md", "notes.txt"], ["u", "notes.txt"], ["u", UNCLASSIFIED]):
            with self.subTest(scope=scope):
                h = History()
                h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                x, _, result = submit(h.sc, {"notes.txt": "n1\n"}, maker, "t1")
                result["binding"].update({"write_scope": sorted(scope), "item_key": key("k"), "lineage": [maker]})
                h.sc.entries[-1]["records"] = [with_id(result)]
                review = judgment("REVIEW", {"transformation": x}, "PASS", actor=maker, actor_class="AGENT",
                                  frame={"transformation": x}, binding=fresh(maker, "review-task", [maker]))
                h.sc.admit(review)
                d = h.derive()
                self.assertIn(maker, d.j.judged_authors(review["id"]))
                self.assertIn(maker, d.j.transformation_authors(x))
                self.assertTrue(d.j.nonind(review["id"]))
                self.assertNotIn(UNCLASSIFIED, {u for u, _ in d.j.judged_content(review["id"])} - set(scope))

    def test_another_parts_unowned_content_keeps_its_maker_among_the_authors(self) -> None:
        for scope in (["u.md", "notes.txt"], ["u", UNCLASSIFIED]):
            with self.subTest(scope=scope):
                h = History()
                h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                h.sc.files["notes.txt"] = "n0\n"
                h.sc.integrate({"notes.txt": "n1\n"}, actor("D"), "b-2", lineage=[actor("D")],
                               binding_extra={"write_scope": scope[1:], "item_key": key("k")})
                review = _integrated_review(h, scope)
                d = h.derive()
                self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("D")}))

    def test_unowned_content_outside_the_scope_adds_no_author(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        h.sc.files["notes.txt"] = "n0\n"
        h.sc.integrate({"notes.txt": "n1\n"}, actor("D"), "b-2", lineage=[actor("D")],
                       binding_extra={"write_scope": ["notes.txt"], "item_key": key("k")})
        review = _integrated_review(h, ["u.md"])
        self.assertEqual(h.derive().j.judged_authors(review["id"]), frozenset({actor("A")}))

    def test_an_unowned_change_with_no_recorded_maker_counts_as_unknown(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        h.sc.files["notes.txt"] = "n0\n"
        h.sc.integrate({"notes.txt": "n1\n"}, actor("D"), "b-2", lineage=[actor("D")],
                       binding_extra={"write_scope": ["notes.txt"], "item_key": key("k")})
        review = _integrated_review(h, ["u.md", "notes.txt"])
        with mock.patch.object(Judgments, "_makers", lambda self, transformation: []):  # no maker recorded
            self.assertIn(UNKNOWN, h.derive().j.judged_authors(review["id"]))

    def test_a_deleted_unit_keeps_its_deleter_among_the_authors(self) -> None:
        for scope in (["u.md", "w.md"], ["u", "w"]):
            with self.subTest(form="integrated", scope=scope):
                h = History()
                h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                _enact_delete(h, "w.md", "D", "b", scope[1:])
                review = _integrated_review(h, scope)
                d = h.derive()
                self.assertEqual({u for u, _ in d.j.judged_content(review["id"])}, {"u", "w"})
                self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("D")}))
            with self.subTest(form="transformation, retained", scope=scope):
                h = History()
                _enact_delete(h, "w.md", "D", "b", scope[1:])
                x = h.candidate({"u": 1}, "A", "k", scope)
                review = judgment("REVIEW", {"transformation": x}, "PASS", frame={"transformation": x})
                h.sc.admit(review)
                d = h.derive()
                self.assertEqual({u for u, _ in d.j.judged_content(review["id"])}, {"u", "w"})
                self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("D")}))

    def test_a_file_scoped_judgment_supports_its_unchanged_integration(self) -> None:
        h = History()
        x = h.candidate({"u": 1}, "A", "k", ["u.md"])
        review = judgment("REVIEW", {"transformation": x}, "PASS", frame={"transformation": x})
        h.sc.admit(review)
        d = h.derive()
        self.assertTrue(d.j.supports_integration(review["id"], d.s.n))
        self.assertEqual({u for u, _ in d.j.judged_content(review["id"])}, {"u"})


MF = """
[[unit]]
id = "m"
kind = "D4"
scope = [{ path = "a.md" }, { path = "b.md" }]
[[unit]]
id = "u"
kind = "D4"
scope = [{ path = "u.md" }]
"""
MF_FILES = {"a.md": "a0\n", "b.md": "b0\n", "u.md": "u0\n"}


NO_W = UNITS.replace('''
    [[unit]]
    id = "w"
    kind = "D4"
    scope = [{ path = "w.md" }]
''', "")


def _enact_undeclare(h: History, author: str, scope: list[str], keep_file: bool) -> str:
    """An integrated enactment for item ``k`` that removes ``w``'s declaration, and its file unless ``keep_file``."""

    sc = h.sc
    base = sc.head
    merged = {p: v for p, v in sc.files.items() if keep_file or p != "w.md"}
    candidate = sc.add_tree(tree(merged, NO_W))
    x = transformation_id(base, candidate)
    result = record("TASK_RESULT", target={"task": "b", "candidate": candidate, "transformation": x, "base": base},
                    outcome="COMPLETE", actor=actor(author), actor_class="AGENT", frame={"transformation": x})
    result["binding"] = fresh(actor(author), "b", [actor(author)], write_scope=scope, item_key=key("k"))
    before, after = structure_of(sc.trees[base]), structure_of(sc.trees[candidate])
    sc.entries.append(admission_body(sc.position, base, candidate, records=[with_id(result)], integrates=x,
                                     deltas=structure_deltas(before, after)))
    sc.files, sc.head, sc.manifest, sc.structure = merged, candidate, NO_W, after
    return x


def _own_review(h: History, scope: list[str], reviewer: str) -> dict:
    ITEM_SCOPES[key("k")] = list(scope)
    target = {"integrated": "ITEM", "of": key("k"), "at": f"sha256:{h.sc.position - 1:064x}", "changes": []}
    record_ = judgment("REVIEW", target, "PASS", actor=actor(reviewer), actor_class="AGENT",
                       binding=fresh(actor(reviewer), "rv", [actor(reviewer)]))
    h.sc.admit(record_)
    return record_


class RecheckCases(unittest.TestCase):
    """The same-family recheck of 5c9376f6: two paths that still failed open."""

    def test_an_unowned_change_reaching_outside_the_scope_keeps_its_maker(self) -> None:
        two = {"notes.txt": "n1\n", "other.txt": "o1\n"}
        for scope in (["u.md", "notes.txt"], ["u", "notes.txt"]):
            for extra in ({}, {"w.md": "w9\n"}):
                with self.subTest(scope=scope, owned_too=bool(extra)):
                    h = History()
                    h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                    h.sc.integrate({**extra, **two}, actor("D"), "b-2", lineage=[actor("D")],
                                   binding_extra={"write_scope": ["notes.txt", "other.txt"] + (["w"] if extra else []),
                                                  "item_key": key("k")})
                    review = _own_review(h, scope, "D")
                    d = h.derive()
                    self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("D")}))
                    self.assertTrue(d.j.nonind(review["id"]))
                    self.assertNotIn(UNCLASSIFIED, {u for u, _ in d.j.judged_content(review["id"])})

    def test_a_retained_unowned_change_reaching_outside_the_scope_keeps_its_maker(self) -> None:
        h = History()
        h.sc.integrate({"notes.txt": "n1\n", "other.txt": "o1\n"}, actor("D"), "b-2", lineage=[actor("D")],
                       binding_extra={"write_scope": ["notes.txt", "other.txt"], "item_key": key("k")})
        x = h.candidate({"u": 1}, "A", "k", ["u.md", "notes.txt"])
        review = judgment("REVIEW", {"transformation": x}, "PASS", actor=actor("D"), actor_class="AGENT",
                          frame={"transformation": x}, binding=fresh(actor("D"), "rv", [actor("D")]))
        h.sc.admit(review)
        d = h.derive()
        self.assertIn(actor("D"), d.j.transformation_authors(x))
        self.assertTrue(d.j.nonind(review["id"]))

    def test_unowned_content_wholly_outside_the_scope_still_adds_no_author(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        h.sc.integrate({"other.txt": "o1\n"}, actor("D"), "b-2", lineage=[actor("D")],
                       binding_extra={"write_scope": ["other.txt"], "item_key": key("k")})
        review = _own_review(h, ["u.md", "notes.txt"], "D")
        d = h.derive()
        self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A")}))
        self.assertFalse(d.j.nonind(review["id"]))

    def test_a_deleted_unowned_file_in_the_scope_keeps_its_deleter(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        h.sc.integrate({"notes.txt": "n1\n"}, actor("B"), "c", lineage=[actor("B")],
                       binding_extra={"write_scope": ["notes.txt"], "item_key": key("other")})
        _enact_delete(h, "notes.txt", "D", "b", ["notes.txt"])
        review = _own_review(h, ["u.md", "notes.txt"], "D")
        d = h.derive()
        self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("D")}))
        self.assertTrue(d.j.nonind(review["id"]))

    def test_an_owned_change_outside_the_scope_adds_no_author_when_unowned_content_is_named(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        h.sc.integrate({"w.md": "w9\n"}, actor("D"), "b-2", lineage=[actor("D")],
                       binding_extra={"write_scope": ["w"], "item_key": key("k")})
        review = _own_review(h, ["u", UNCLASSIFIED], "D")
        self.assertEqual(h.derive().j.judged_authors(review["id"]), frozenset({actor("A")}))

    def test_a_unit_the_work_undeclared_keeps_its_remover(self) -> None:
        for keep_file in (False, True):
            for scope in (["u.md", "w.md"], ["u", "w"]):
                with self.subTest(keep_file=keep_file, scope=scope):
                    h = History()
                    h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                    _enact_undeclare(h, "D", ["w", "ssds.manifest"], keep_file)
                    review = _own_review(h, scope, "D")
                    d = h.derive()
                    self.assertEqual({u for u, _ in d.j.judged_content(review["id"])}, {"u"})
                    self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("D")}))
                    self.assertTrue(d.j.nonind(review["id"]))

    def test_an_undeclared_unit_outside_the_scope_adds_no_author(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        _enact_undeclare(h, "D", ["w", "ssds.manifest"], False)
        review = _own_review(h, ["u.md"], "D")
        d = h.derive()
        self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A")}))


REPOINT = UNITS.replace('scope = [{ path = "w.md" }]', 'scope = [{ path = "w2.md" }]')


def _repoint(h: History, author: str, scope: list[str], integrate: bool) -> str:
    """A change by ``author`` for item ``k`` that only points ``w`` at ``w2.md`` instead of ``w.md``."""

    sc = h.sc
    base = sc.head
    candidate = sc.add_tree(tree(dict(sc.files), REPOINT))
    x = transformation_id(base, candidate)
    result = record("TASK_RESULT", target={"task": "t1", "candidate": candidate, "transformation": x, "base": base},
                    outcome="COMPLETE", actor=actor(author), actor_class="AGENT", frame={"transformation": x})
    result["binding"] = fresh(actor(author), "t1", [actor(author)], write_scope=sorted(scope), item_key=key("k"))
    if not integrate:
        sc.admit(with_id(result))
        return x
    before, after = structure_of(sc.trees[base]), structure_of(sc.trees[candidate])
    sc.entries.append(admission_body(sc.position, base, candidate, records=[with_id(result)], integrates=x,
                                     deltas=structure_deltas(before, after)))
    sc.head, sc.manifest, sc.structure = candidate, REPOINT, after
    return x


def _own_transformation_review(h: History, x: str, reviewer: str) -> dict:
    record_ = judgment("REVIEW", {"transformation": x}, "PASS", actor=actor(reviewer), actor_class="AGENT",
                       frame={"transformation": x}, binding=fresh(actor(reviewer), "rv", [actor(reviewer)]))
    h.sc.admit(record_)
    return record_


class SecondRecheckCases(unittest.TestCase):
    """The same-family recheck of 304d7537: R1-R3 and the transformation's own removed declaration (Bt)."""

    def test_the_remover_of_a_unit_whose_file_was_deleted_earlier_is_an_author(self) -> None:
        for scope in (["u.md", "w.md"], ["u", "w"]):
            with self.subTest(scope=scope):
                h = History()
                h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                _enact_delete(h, "w.md", "D", "b", ["w"])
                _enact_undeclare(h, "E", ["w", "ssds.manifest"], False)
                review = _own_review(h, scope, "E")
                d = h.derive()
                self.assertIn(actor("E"), d.j.judged_authors(review["id"]))
                self.assertTrue(d.j.nonind(review["id"]))

    def test_content_the_work_wrote_and_then_undeclared_keeps_its_producer_while_its_bytes_stay(self) -> None:
        for keep_file, expected in ((True, {"A", "D", "E"}), (False, {"A", "E"})):
            for scope in (["u.md", "w.md"], ["u", "w"]):
                with self.subTest(keep_file=keep_file, scope=scope):
                    h = History()
                    h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                    h.enact("b", "k", {"w": 9}, "D", scope=["w"])
                    _enact_undeclare(h, "E", ["w", "ssds.manifest"], keep_file)
                    review = _own_review(h, scope, "D")
                    d = h.derive()
                    # with the file deleted, D's content is gone: like superseded content, only its remover authors
                    # the removal (the catalogue's current-content reading)
                    self.assertEqual(d.j.judged_authors(review["id"]), frozenset(actor(a) for a in expected))

    def test_a_declaration_only_move_of_unowned_content_keeps_its_maker_in_both_forms(self) -> None:
        for scope in (["u.md", "w.md"], ["u", "w.md"]):
            for integrate in (True, False):
                with self.subTest(scope=scope, integrated=integrate):
                    h = History()
                    h.sc.integrate({"w2.md": "x\n"}, actor("B"), "c", lineage=[actor("B")],
                                   binding_extra={"write_scope": ["w2.md"], "item_key": key("other")})
                    h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                    x = _repoint(h, "M", ["w", "w.md", "w2.md", "ssds.manifest"] if integrate else scope, integrate)
                    review = _own_review(h, scope, "M") if integrate else _own_transformation_review(h, x, "M")
                    d = h.derive()
                    self.assertIn(actor("M"), d.j.judged_authors(review["id"]))
                    self.assertTrue(d.j.nonind(review["id"]))

    def test_a_transformations_own_removed_declaration_keeps_its_maker(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        x = _undeclare_transformation(h, "M", ["u.md", "w.md"])  # w undeclared, w.md kept
        review = _own_transformation_review(h, x, "M")
        d = h.derive()
        self.assertEqual(d.j.transformation_authors(x), frozenset({actor("A"), actor("M")}))
        self.assertTrue(d.j.nonind(review["id"]))


def _undeclare_transformation(h: History, author: str, scope: list[str]) -> str:
    """A submitted, unintegrated transformation for item ``k`` that removes ``w``'s declaration, keeping the files."""

    sc = h.sc
    base = sc.head
    candidate = sc.add_tree(tree(dict(sc.files), NO_W))
    x = transformation_id(base, candidate)
    result = record("TASK_RESULT", target={"task": "t1", "candidate": candidate, "transformation": x, "base": base},
                    outcome="COMPLETE", actor=actor(author), actor_class="AGENT", frame={"transformation": x})
    result["binding"] = fresh(actor(author), "t1", [actor(author)], write_scope=scope, item_key=key("k"))
    sc.admit(with_id(result))
    return x


class MutantCases(unittest.TestCase):
    """Revision 4's mutant survivors: a removed declaration with no bytes, a kept unit outside the scope, and a
    transformation that undeclares content its own item wrote."""

    def test_a_transformation_removing_a_bytes_free_declaration_keeps_its_maker(self) -> None:
        # w.md was deleted earlier, so removing w's declaration moves no byte: only the removed declaration says so
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        _enact_delete(h, "w.md", "D", "b", ["w"])
        x = _undeclare_transformation(h, "M", ["u.md", "w.md"])
        review = _own_transformation_review(h, x, "M")
        d = h.derive()
        self.assertIn(actor("M"), d.j.transformation_authors(x))
        self.assertTrue(d.j.nonind(review["id"]))

    def test_a_kept_undeclared_unit_outside_the_scope_adds_no_producer(self) -> None:
        for scope in (["u.md"], ["u"]):
            with self.subTest(scope=scope):
                h = History()
                h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                h.enact("b", "k", {"w": 9}, "D", scope=["w"])
                _enact_undeclare(h, "E", ["w", "ssds.manifest"], True)
                review = _own_review(h, scope, "D")
                d = h.derive()
                self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A")}))
                self.assertFalse(d.j.nonind(review["id"]))

    def test_an_earlier_deleter_stays_an_author_when_a_later_change_only_undeclares(self) -> None:
        # the recheck of 02dfdbe9, B1: R1's own input; the absence of w.md is D's work, which E superseded nothing of
        for scope in (["u.md", "w.md"], ["u", "w"]):
            for edited in (False, True):
                with self.subTest(scope=scope, edited_first=edited):
                    h = History()
                    h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                    if edited:
                        h.enact("b", "k", {"w": 9}, "D2", scope=["w"])
                    _enact_delete(h, "w.md", "D", "c", ["w"])
                    _enact_undeclare(h, "E", ["w", "ssds.manifest"], False)
                    review = _own_review(h, scope, "D")
                    d = h.derive()
                    self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("D"), actor("E")}))
                    self.assertTrue(d.j.nonind(review["id"]))
        with self.subTest(outside=True):
            h = History()
            h.enact("a", "k", {"u": 1}, "A", scope=["u"])
            _enact_delete(h, "w.md", "D", "c", ["w"])
            _enact_undeclare(h, "E", ["w", "ssds.manifest"], False)
            review = _own_review(h, ["u.md"], "D")
            self.assertEqual(h.derive().j.judged_authors(review["id"]), frozenset({actor("A")}))

    def test_an_earlier_deleter_stays_an_author_of_a_transformation_that_only_undeclares(self) -> None:
        for scope in (["u.md", "w.md"], ["u", "w"]):
            with self.subTest(scope=scope):
                h = History()
                h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                _enact_delete(h, "w.md", "D", "c", ["w"])
                x = _undeclare_transformation(h, "M", scope)
                review = _own_transformation_review(h, x, "D")
                d = h.derive()
                self.assertEqual(d.j.transformation_authors(x), frozenset({actor("A"), actor("D"), actor("M")}))
                self.assertTrue(d.j.nonind(review["id"]))

    def test_a_transformation_undeclaring_content_its_item_wrote_keeps_the_producer(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u"])
        h.enact("b", "k", {"w": 9}, "D", scope=["w"])
        x = _undeclare_transformation(h, "M", ["u.md", "w.md"])
        review = _own_transformation_review(h, x, "D")
        d = h.derive()
        self.assertEqual(d.j.transformation_authors(x), frozenset({actor("A"), actor("D"), actor("M")}))
        self.assertTrue(d.j.nonind(review["id"]))



_W_ONE = """
    [[unit]]
    id = "w"
    kind = "D4"
    scope = [{ path = "w.md" }]
"""
TWO_FILE_W = UNITS.replace(_W_ONE, _W_ONE.replace('scope = [{ path = "w.md" }]',
                                                   'scope = [{ path = "w.md" }, { path = "w2.md" }]'))


class _TwoFileHistory(History):
    """``History`` with ``w`` declared over two files, ``w.md`` and ``w2.md``."""

    def __init__(self) -> None:
        self.sc = Scenario(TWO_FILE_W, FILES | {"w2.md": "w2a\n"})
        self.count = 0


def _undeclare_two(h: History, author: str, scope: list[str], drop: set[str]) -> None:
    """An integrated enactment for item ``k`` that removes the two-file ``w``'s declaration and deletes ``drop``."""

    sc = h.sc
    base = sc.head
    merged = {p: v for p, v in sc.files.items() if p not in drop}
    candidate = sc.add_tree(tree(merged, NO_W))
    x = transformation_id(base, candidate)
    result = record("TASK_RESULT", target={"task": "e", "candidate": candidate, "transformation": x, "base": base},
                    outcome="COMPLETE", actor=actor(author), actor_class="AGENT", frame={"transformation": x})
    result["binding"] = fresh(actor(author), "e", [actor(author)], write_scope=scope, item_key=key("k"))
    before, after = structure_of(sc.trees[base]), structure_of(sc.trees[candidate])
    sc.entries.append(admission_body(sc.position, base, candidate, records=[with_id(result)], integrates=x,
                                     deltas=structure_deltas(before, after)))
    sc.files, sc.head, sc.manifest, sc.structure = merged, candidate, NO_W, after


class FileByFileCases(unittest.TestCase):
    """The recheck of 7cd1d124, B1v: a removed unit's state survives file by file."""

    def test_an_earlier_deletion_of_one_file_survives_a_change_deleting_another(self) -> None:
        # D deletes w.md; E then removes w's declaration and deletes w2.md: D's deletion still stands
        assert TWO_FILE_W != UNITS
        for scope in (["u", "w"], ["u.md", "w.md", "w2.md"]):
            with self.subTest(scope=scope):
                h = _TwoFileHistory()
                h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                _enact_delete(h, "w.md", "D", "c", ["w"])
                _undeclare_two(h, "E", ["w", "w2.md", "ssds.manifest"], {"w2.md"})
                review = _own_review(h, scope, "D")
                d = h.derive()
                self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("D"), actor("E")}))
                self.assertTrue(d.j.nonind(review["id"]))

    def test_bytes_the_remover_deletes_keep_only_the_remover(self) -> None:
        # D wrote w.md; E removes w's declaration and deletes both files: none of D's content survives
        for scope in (["u", "w"], ["u.md", "w.md", "w2.md"]):
            with self.subTest(scope=scope):
                h = _TwoFileHistory()
                h.enact("a", "k", {"u": 1}, "A", scope=["u"])
                h.enact("b", "k", {"w": 9}, "D", scope=["w"])
                _undeclare_two(h, "E", ["w", "w.md", "w2.md", "ssds.manifest"], {"w.md", "w2.md"})
                review = _own_review(h, scope, "D")
                d = h.derive()
                self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("E")}))
                self.assertFalse(d.j.nonind(review["id"]))

def _scenario_review(files: dict[str, str], scope: list[str], manifest: str | None = None):
    sc = Scenario(MF, dict(MF_FILES))
    x, _, result = submit(sc, files, agent("maker"), "t", manifest=manifest)
    result["binding"].update({"write_scope": scope, "item_key": key("k"), "lineage": [agent("maker")]})
    sc.entries[-1]["records"] = [with_id(result)]
    review = judgment("REVIEW", {"transformation": x}, "PASS", frame={"transformation": x})
    sc.admit(review)
    d = sc.derive()
    return d, review["id"]


class StructureCases(unittest.TestCase):
    """Both sides of the write-scope owner's rule, and the reviewer's probes 1-3 and 6 of b6cf8417."""

    def test_a_unit_the_work_creates_in_a_covered_file_is_judged(self) -> None:
        created = MF + '[[unit]]\nid = "n"\nkind = "D4"\nscope = [{ path = "n.md" }]\n'
        d, rid = _scenario_review({"n.md": "n1\n", "u.md": "u1\n"}, ["n.md", "u.md"], manifest=created)
        self.assertEqual({u for u, _ in d.j.judged_content(rid)}, {"n", "u"})

    def test_a_unit_moved_in_from_outside_the_scope_is_not_inside_and_fails_closed(self) -> None:
        moved = MF.replace('scope = [{ path = "u.md" }]', 'scope = [{ path = "v.md" }]')
        d, rid = _scenario_review({"v.md": "u1\n"}, ["v.md"], manifest=moved)
        self.assertEqual(d.j.judged_content(rid), frozenset())
        # Manual §5.10 (b), (f), F-S24b check b6cf8417 N2 / SC-F1: a structure move leaves
        # unpieced content; SD-247's clean empty-work exception must not erase its UNKNOWN fallback.
        self.assertIn(UNKNOWN, d.j.judged_authors(rid))
        self.assertIn(UNKNOWN, d.j.transformation_authors(d.s.record(rid)["target"]["transformation"]))
        self.assertTrue(d.j.nonind(rid), "unknown authorship is never independent of an agent")
        d, rid = _scenario_review({"v.md": "u1\n"}, ["v.md", "u.md"], manifest=moved)
        self.assertEqual({u for u, _ in d.j.judged_content(rid)}, {"u"})

    def test_a_unit_only_partly_covered_is_not_inside(self) -> None:
        d, rid = _scenario_review({"a.md": "a1\n", "u.md": "u1\n"}, ["a.md", "u.md"])
        self.assertEqual({u for u, _ in d.j.judged_content(rid)}, {"u"})
        d, rid = _scenario_review({"a.md": "a1\n", "u.md": "u1\n"}, ["a.md", "b.md", "u.md"])
        self.assertEqual({u for u, _ in d.j.judged_content(rid)}, {"m", "u"})

    def test_retained_same_work_by_file_and_another_scope_excluded(self) -> None:
        h = History()
        h.enact("a", "k", {"u": 1}, "A", scope=["u.md"])
        h.enact("tmpl", "k", {"x": 3}, "F", scope=["x.md"])
        x = h.candidate({"v": 1}, "C", "k", ["u.md", "v.md"])
        review = judgment("REVIEW", {"transformation": x}, "PASS", frame={"transformation": x})
        h.sc.admit(review)
        d = h.derive()
        self.assertEqual({u for u, _ in d.j.judged_content(review["id"])}, {"u", "v"})
        self.assertEqual(d.j.judged_authors(review["id"]), frozenset({actor("A"), actor("C")}))

    def test_an_empty_judged_content_keeps_the_scope_units_and_names_for_the_policy_units(self) -> None:
        h = History()
        x = h.candidate({"v": 1}, "C", "k", ["u.md", "newunit"])
        review = judgment("REVIEW", {"transformation": x}, "PASS", frame={"transformation": x})
        h.sc.admit(review)
        d = h.derive()
        self.assertEqual(d.j.judged_content(review["id"]), frozenset())
        self.assertEqual(set(d.j._policy_units(d.s.record(review["id"]))), {"u", "u.md", "newunit"})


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

    def test_a_unit_undeclared_in_the_judged_state_is_not_judged(self) -> None:
        sc = Scenario('[[unit]]\nid = "u"\nkind = "D4"\nscope = [{ path = "u.md" }]\n', {"u.md": "u0\n"})
        view = sc.view()
        self.assertNotIn("gone", view.structure.units)
        for entries in (["gone"], ["u.md"], None):
            with self.subTest(entries=entries):
                self.assertEqual(_scope_units(view, view, {"gone"}, entries), set())

    def test_unowned_content_is_judged_only_when_named(self) -> None:
        sc = Scenario("", {"notes.txt": "n\n"})
        view = sc.view()
        self.assertIn(UNCLASSIFIED, view.structure.units)
        self.assertEqual(_scope_units(view, view, {UNCLASSIFIED}, ["notes.txt"]), set())
        self.assertEqual(_scope_units(view, view, {UNCLASSIFIED}, [UNCLASSIFIED]), {UNCLASSIFIED})


if __name__ == "__main__":
    unittest.main()
