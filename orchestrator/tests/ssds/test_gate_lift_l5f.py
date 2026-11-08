"""Gate-lift plan L5f, its first piece: the one reader of a realization's reads (plan §4.7, R65, R66; catalogue §8.3
step 8, "its realizations' execution bases or readings read a unit the request changes"; SD-72, SD-167).

``reads_units`` serves step 8 (its affected set, L5e) and F42 (records-only adoptions). The populations differ and
are the callers': every admitted realization for F42, current or not, complete or not.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.derivation import reads_units
from ssds.ledger.read import with_id

from ._fixtures import record
from ._scenario import OWNER, Scenario, judgment
from .test_lint import FILES, MANIFEST


def closed(execution: dict) -> dict:
    """A basis in its closed form (F96) with the given reads: R66 reads a malformed one as every unit (K3)."""

    return {"tree": "0" * 40, "context": {"system": "ssds-rules/1", "ignore": [], "analyzers": []},
            "bounded_by": "UNBOUNDED", **execution}


def realization(sc: Scenario, execution: dict, outcome: str = "COMPLETE", *, raw: bool = False) -> str:
    rec = with_id(record("REALIZATION", target={"spec": {"unit": "tests.conv", "rev": sc.rev("tests.conv")}, "claim": []},
                         outcome=outcome, actor="machinery:runner-ci@ed25519:test", actor_class="MACHINERY",
                         fields={"execution": execution if raw else closed(execution), "configuration": {}}))
    sc.admit(rec)
    return rec["id"]


def unit_entry(unit: str, *terms: dict) -> dict:
    return {"unit": unit, "rev": "sha256:" + "0" * 64, "terms": [[t, "sha256:" + "1" * 64] for t in terms]}


class Reads(unittest.TestCase):
    def setUp(self) -> None:
        self.sc = Scenario(MANIFEST, dict(FILES))

    def reads(self, rid: str, *units: str) -> bool:
        return reads_units(self.sc.derive().s, rid, set(units))

    def test_a_recorded_unit_entry(self) -> None:
        rid = realization(self.sc, {"units": [unit_entry("src", {"prefix": "src/"})], "reads": []})
        self.assertTrue(self.reads(rid, "src"))
        self.assertFalse(self.reads(rid, "records"), "no intersection")

    def test_a_recorded_term_sharing_a_path_with_the_unit_s_scope(self) -> None:
        """A term recorded under another unit's name still reads the head unit whose scope shares its path."""

        rid = realization(self.sc, {"units": [unit_entry("old-name", {"path": "records.md"})], "reads": []})
        self.assertTrue(self.reads(rid, "records"))

    def test_a_prefix_term_reads_the_paths_under_it(self) -> None:
        rid = realization(self.sc, {"units": [unit_entry("x", {"prefix": "src/"})], "reads": []})
        self.assertTrue(self.reads(rid, "src"))
        rid2 = realization(self.sc, {"units": [unit_entry("y", {"path": "src/solver.py"})], "reads": []})
        self.assertTrue(self.reads(rid2, "src"), "src's prefix scope contains it")

    def test_a_whole_tree_widening_reads_every_unit(self) -> None:
        rid = realization(self.sc, {"units": [], "widened": [[{"tracked": "*"}, "sha256:" + "2" * 64]], "reads": []})
        self.assertTrue(self.reads(rid, "records"))
        self.assertTrue(self.reads(rid, "design"))

    def test_an_assessment_reading_reads_its_unit(self) -> None:
        rid = realization(self.sc, {"units": [], "reads": []})
        self.assertFalse(self.reads(rid, "tests.conv"))
        self.sc.admit(judgment("EVIDENCE_ASSESSMENT", {"realization": rid, "obligation": "o1"}, "PASS", actor=OWNER,
                               fields={"mode": "ORDINARY", "reading": {"unit": "tests.conv",
                                                                       "rev": self.sc.rev("tests.conv")}}))
        self.assertTrue(self.reads(rid, "tests.conv"))

    def test_a_malformed_basis_reads_every_unit(self) -> None:
        """R66: fails closed."""

        rid = realization(self.sc, {"units": [{"unit": "src"}], "reads": []})  # no terms
        self.assertTrue(self.reads(rid, "design"))

    def test_a_basis_missing_its_closed_members_reads_every_unit(self) -> None:
        """R66, F96 (L5's Codex check K3): an empty execution, and one with reads but no tree, context or bound."""

        for execution in ({}, {"units": [], "reads": []}):
            rid = realization(self.sc, execution, outcome="INCOMPLETE", raw=True)
            self.assertTrue(self.reads(rid, "design"), execution)
        self.assertFalse(self.reads(realization(self.sc, {"units": [], "reads": []}), "design"), "the closed control")

    def test_an_incomplete_realization_reads_as_any_other(self) -> None:
        """SD-72's population is every admitted realization; the reader does not filter it."""

        rid = realization(self.sc, {"units": [unit_entry("src", {"prefix": "src/"})], "reads": [],
                                    "incomplete": "CRASHED"}, outcome="INCOMPLETE")
        self.assertTrue(self.reads(rid, "src"))

    def test_nothing_is_read_from_an_empty_set(self) -> None:
        rid = realization(self.sc, {"units": [], "widened": [[{"tracked": "*"}, "sha256:" + "2" * 64]], "reads": []})
        self.assertFalse(self.reads(rid))



class WorkNotYetDone(unittest.TestCase):
    """SD-173 (C29 (a); plan §4.7, re-check F5): a check, realization or assessment not yet made is a wait in every
    reader, never an unmet obligation; a completed failing assessment is decided and stays a DISCREPANCY."""

    def classes(self, outcome: str | None):
        from ssds.derivation.conformance import DISCREPANCY, INCOMPLETE  # noqa: F401
        from .test_conformance import accepted_plan, conformance, realize, submit

        sc = accepted_plan()
        _, cand, result = submit(sc, {"src/solver.py": "def step():\n    return 2\n"})
        if outcome is not None:
            realize(sc, cand, outcome=outcome)
        c = conformance(sc, result)[1]
        evidence = [h for h in c.hits if h.template == "OBLIGATION.required_evidence" and h.cls != "CLEAN"]
        return c.classes, evidence

    def test_unrealized_evidence_waits(self) -> None:
        classes, evidence = self.classes(None)
        self.assertEqual(classes, {"INCOMPLETE"})
        self.assertTrue(evidence and all(h.waits for h in evidence))

    def test_a_failing_assessment_is_decided(self) -> None:
        classes, evidence = self.classes("FAIL")
        self.assertIn("DISCREPANCY", classes, "COMPLETE with a decided unmet obligation")
        self.assertTrue(evidence and not any(h.waits for h in evidence))

    def test_a_passing_assessment_is_clean(self) -> None:
        classes, evidence = self.classes("PASS")
        self.assertEqual(evidence, [])


class MalformedHistoryThroughAdmission(unittest.TestCase):
    """R66 through real Admission (L5's Codex check K3): an admitted historical realization whose execution basis is
    empty holds a records-only adoption ``SCHEMA_UNSUPPORTED``, where the same run on a non-intersecting unit would
    not (``test_gate_lift_l5g.RecordsOnlyAdoption``'s fixture, its basis replaced)."""

    def test_an_empty_basis_refuses_the_adoption(self) -> None:
        from unittest.mock import patch

        from . import test_gate_lift_l5g as g

        original = g.judgment

        def historical(*args, **kw):
            r = original(*args, **kw)
            return with_id({**r, "fields": {**r["fields"], "execution": {}}}) if r["kind"] == "REALIZATION" else r

        f = g.RecordsOnlyAdoption()
        f.setUp()
        try:
            with patch.object(g, "judgment", historical):
                decision, before, after, key, _ = f.adoption_with_read(False)  # the unit it names would not intersect
            self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)))
            self.assertEqual(after.s.h.sigma(after.s.n)[key], before.s.h.sigma(before.s.n)[key])
        finally:
            f.tearDown()
            f.doCleanups()


if __name__ == "__main__":
    unittest.main()
