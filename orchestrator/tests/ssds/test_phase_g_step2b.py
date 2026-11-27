"""Phase G step 2b: intake objects and their ``INTAKE`` obligations (plan §3.1 2b; reading GR14; Phase F review N2).

Expected values come from Manual §18.2 ("INTAKE per delta and per uncovered or foreign change"), §18.5, catalogue
§18.4 (an intake object is "a quarantined delta, or an uncovered or foreign observed change"; for the latter, "the
paths it changed or added"), §10's ``INTAKE(δ)`` row, reading GR14 and 441cf5c N8 as G2 workplan §5.3 and plan §4
transcribe it; never from the code under test.
"""

from __future__ import annotations

import unittest

from ssds.content.tree import Entry

from ._fixtures import absorption_body, chain_of, tree
from ._scenario import Scenario
from .test_s3 import view
from .test_support import TWO

DOC = TWO + '''
    [[unit]]
    id = "doc"
    kind = "D3"
    role = "composite"
    scope = [{ path = "doc.md" }]
    [[unit]]
    id = "doc.a"
    subject = false
    part_of = "doc"
    scope = [{ file = "doc.md", heading = ["A"] }]
'''
FILES = {"arch.md": "a1\n", "impl.md": "i1\n", "doc.md": "# A\nx\n# B\ny\n# C\nz\n"}


def intake(c) -> list[tuple[str, ...]]:
    return sorted(o.about for o in c.obligations if o.kind == "INTAKE")


def digest(sc: Scenario, position: int) -> str:
    return chain_of("demo", sc.entries, sc.objects).entries[position].digest


class ForeignChanges(unittest.TestCase):
    def test_one_obligation_per_foreign_change_keyed_by_its_absorption(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.absorb({"impl.md": "i2\n"})
        sc.absorb({"notes/new.txt": "n\n", "arch.md": "a2\n"})
        c = view(sc)
        self.assertEqual(intake(c), [("change", digest(sc, 1)), ("change", digest(sc, 2))])
        first, second = c.s.foreign_changes
        self.assertEqual((first.position, first.paths, first.removed), (1, ("impl.md",), ()))
        self.assertEqual((second.position, second.paths, second.removed), (2, ("arch.md", "notes/new.txt"), ()))

    def test_uncovered_paths_are_flagged_not_separate_objects(self) -> None:
        """GR14: one obligation per foreign change; its paths that ``ssds.unclassified`` owns are flagged (GR2)."""

        sc = Scenario(DOC, FILES)
        sc.absorb({"notes/new.txt": "n\n", "arch.md": "a2\n"})
        c = view(sc)
        (change,) = c.s.foreign_changes
        self.assertEqual(c.s.uncovered(change), ("notes/new.txt",))
        self.assertEqual(len([o for o in c.obligations if o.kind == "INTAKE"]), 1)
        self.assertIn("1 uncovered", next(o.detail for o in c.obligations if o.kind == "INTAKE"))

    def test_an_absorption_that_moves_no_path_derives_none(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.absorb({})  # the same tree
        c = view(sc)
        self.assertEqual((c.s.foreign_changes, intake(c)), ((), []))

    def test_a_removal_is_a_foreign_change_whose_paths_are_kept_apart(self) -> None:
        sc = Scenario(DOC, FILES)
        del sc.files["impl.md"]
        sc.absorb({})
        c = view(sc)
        (change,) = c.s.foreign_changes
        self.assertEqual((change.paths, change.removed), ((), ("impl.md",)))
        self.assertEqual(intake(c), [("change", digest(sc, 1))])

    def test_an_admitted_entry_is_no_foreign_change(self) -> None:
        """Only ``ABSORPTION`` entries in Phase G (GR14: an integration's uncovered paths wait for the gate lift)."""

        sc = Scenario(DOC, FILES)
        sc.admit()
        self.assertEqual(view(sc).s.foreign_changes, ())
        # PG12-Q Q12 row 2b-13c (S-24 ``records_only_admission_is_not_intake``; SD-221): and no INTAKE at all
        self.assertEqual(intake(view(sc)), [])

    def test_a_position_sees_only_the_changes_through_it(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.absorb({"impl.md": "i2\n"})
        sc.absorb({"arch.md": "a2\n"})
        self.assertEqual(intake(view(sc, 1)), [("change", digest(sc, 1))])


class WhatIsNoForeignChange(unittest.TestCase):
    """GR14 as built: a fencing absorption observes SSDS's own published head (catalogue §22.3); a path admitted
    structure declares ungoverned maps to no effective leaf (§18.2)."""

    def test_a_fencing_absorption_derives_none(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.files["impl.md"] = "i2\n"
        fenced = sc.add_tree(tree(sc.files, sc.manifest))
        # obs_k = B_n, the section's base (gate-lift plan R77; the fixture once observed the fence commit itself)
        sc.entries.append(dict(absorption_body(sc.position, sc.head),
                               absorption={"fence": {"base": sc.head, "fence_commit": fenced}}))
        sc.head = fenced
        c = view(sc)
        self.assertEqual(c.s.h.head(1), fenced, "the fold moved the head")
        self.assertEqual((c.s.foreign_changes, intake(c)), ((), []))

    def test_an_ungoverned_path_is_no_foreign_change(self) -> None:
        sc = Scenario('[governed]\nignore = ["build/"]\n' + DOC, FILES)
        sc.absorb({"build/out.o": "o\n"})
        self.assertEqual(view(sc).s.foreign_changes, ())
        sc.absorb({"build/out.o": "o2\n", "impl.md": "i2\n"})
        (change,) = view(sc).s.foreign_changes
        self.assertEqual(change.paths, ("impl.md",))
        del sc.files["build/out.o"]
        sc.absorb({})  # removing an ungoverned path is no foreign change either
        self.assertEqual(len(view(sc).s.foreign_changes), 1)

    def test_a_mode_only_change_is_a_foreign_change(self) -> None:
        """§1.5: the tree entry is mode and bytes."""

        sc = Scenario(DOC, FILES)
        sc.absorb({"impl.md": Entry("100755", b"i1\n")})
        (change,) = view(sc).s.foreign_changes
        self.assertEqual(change.paths, ("impl.md",))


class StructuralOnly(unittest.TestCase):
    """441cf5c N8 (plan §4): a foreign change to structural declarations only, the semantic revision unchanged: it
    is absorbed; each changed key is a quarantined delta classified governance-neutral or governance-affecting;
    every subject in ``aff(Q)`` has ``ok = F``; one ``INTAKE`` per delta; the subject's revision, and so its
    revision assessments, unchanged. The change itself is also a foreign change (GR14), whose one path is the
    manifest."""

    def run_variant(self, manifest: str):
        sc = Scenario(DOC, FILES)
        self.assertTrue(view(sc).support.ok("doc"), "the fixture is well formed before the change")
        before = sc.rev("doc")
        sc.manifest = manifest
        sc.absorb({})
        c = view(sc)
        return sc, c, before

    def test_governance_neutral(self) -> None:
        sc, c, before = self.run_variant(DOC.replace('scope = [{ file = "doc.md", heading = ["A"] }]',
                                                     'scope = [{ file = "doc.md", heading = ["A"] }, '
                                                     '{ file = "doc.md", heading = ["C"] }]'))
        self.check(sc, c, before, affecting=False)

    def test_governance_affecting(self) -> None:
        sc, c, before = self.run_variant(DOC.replace('    subject = false\n    part_of = "doc"',
                                                     '    kind = "D2"\n    part_of = "doc"'))
        self.check(sc, c, before, affecting=True)

    def check(self, sc: Scenario, c, before: str, affecting: bool) -> None:
        quarantine = sorted(c.s.s0.quarantine)
        self.assertTrue(quarantine)
        absorption = digest(sc, 1)
        self.assertEqual({c.s.s0.governance_affecting(k) for k in quarantine} == {False}, not affecting)
        expected = [("change", absorption)] + [("delta", absorption, *k) for k in quarantine]
        self.assertEqual(intake(c), sorted(expected), "one INTAKE per delta, and one for the change")
        (change,) = c.s.foreign_changes
        self.assertEqual(change.paths, (".ssds/manifest.toml",))
        self.assertEqual(c.s.cur("doc"), before, "the subject's revision is unchanged")
        affected = c.s.s0.affected_subjects
        self.assertEqual("doc" in affected, affecting)
        for subject in affected:
            self.assertFalse(c.support.ok(subject))
        if not affecting:
            self.assertTrue(c.support.ok("doc"))


class DeltaKeying(unittest.TestCase):
    def test_a_delta_is_keyed_by_the_absorption_that_began_its_run(self) -> None:
        """F21: a later absorption that leaves the key's value alone does not re-key it; one that changes the
        value again starts a new run."""

        sc = Scenario(DOC, FILES)
        first = DOC.replace('scope = [{ file = "doc.md", heading = ["A"] }]',
                            'scope = [{ file = "doc.md", heading = ["A"] }, { file = "doc.md", heading = ["C"] }]')
        sc.manifest = first
        sc.absorb({})
        sc.absorb({"impl.md": "i2\n"})
        keys = lambda c: {o.about[1] for o in c.obligations if o.kind == "INTAKE" and o.about[0] == "delta"}
        self.assertEqual(keys(view(sc)), {digest(sc, 1)})
        sc.manifest = DOC.replace('scope = [{ file = "doc.md", heading = ["A"] }]',
                                  'scope = [{ file = "doc.md", heading = ["B"] }]')
        sc.absorb({})
        self.assertEqual(keys(view(sc)), {digest(sc, 3)})

    def test_an_unparsed_manifest_keys_its_deltas_without_an_absorption(self) -> None:
        """F21: no absorption began the run of an unparsed manifest's keys, so the delta's absorption is empty."""

        sc = Scenario(DOC, FILES)
        sc.manifest = "schema = [\n"  # the scenario writes the manifest from this text; this one does not parse
        sc.absorb({})
        c = view(sc)
        deltas = [o.about for o in c.obligations if o.kind == "INTAKE" and o.about[0] == "delta"]
        self.assertTrue(deltas)
        self.assertEqual({d[1] for d in deltas}, {""})
        # PG12-Q Q12 row 2b-11: an unparsed observed declaration quarantines every key of the admitted Σ
        # (catalogue §1.6; ``S0.quarantine``), read at position 0, not from the quarantine under test
        self.assertEqual({tuple(d[2:]) for d in deltas}, set(sc.derive(0).s.view.structure.decl))


if __name__ == "__main__":
    unittest.main()
