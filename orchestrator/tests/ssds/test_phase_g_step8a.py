"""Phase G step 8a: the pin, an ``EXTERNAL`` unit's one scope term (plan §3.7 8a; Manual §20.1; reading GR35).

A pin is one of catalogue §20.1's four closed forms. It owns no bytes: it resolves to the empty region, takes no part
in the partition tests, overlaps and contains nothing, and its content identity is the pin itself, so ``content`` and
``rev`` change only with the pin. Only an ``EXTERNAL`` unit has one, as its whole scope, and such a unit is neither a
part nor a composite. Execution bases keep the tree-only grammar (review of revision 52, B3). Admitted structure
round-trips a pin (re-check of revision 53, N-B1). Expected values are from §20.1, §1.3-§1.5 and GR35.
"""

from __future__ import annotations

import unittest
from unittest import mock

from ssds.content import parse_scope_term, parse_term, static_errors
from ssds.content.manifest import _Grammar

from ._fixtures import tree, view
from .test_admission_genesis import MANIFEST as GENESIS_MANIFEST, GenesisFixture

MANIFEST = GENESIS_MANIFEST.replace("schema = 1\n", "", 1)  # the fixture adds the schema line

COMMIT = "a" * 40
DIGEST = "sha256:" + "b" * 64
GIT = {"git": "https://example.org/lab/model.git", "commit": COMMIT, "path": "src/model.py"}
FORMS = (GIT, {"package": "pypi:numpy", "version": "1.26.4", "digest": DIGEST},
         {"dataset": DIGEST, "locator": "https://doi.org/10.5281/zenodo.1"},
         {"doi": "10.1000/xyz123", "variant": "2nd edition", "locator": "table 3"})


def toml(pin: dict) -> str:
    return "{ " + ", ".join(f'{k} = "{v}"' for k, v in pin.items()) + " }"


def external(pin: dict = GIT, uid: str = "model", extra: str = "") -> str:
    return f'\n[[unit]]\nid = "{uid}"\nkind = "EXTERNAL"\nscope = [{toml(pin)}]\n{extra}'


FILES = {"guide.md": "# Guide\n\n## Introduction\n\nHello.\n\n## Usage\n\nRun it.\n", "src/tool.py": "x = 1\n"}


def codes(structure) -> set[str]:
    return {e.code for e in static_errors(structure)}


class Grammar(unittest.TestCase):
    def test_each_form_parses_and_round_trips(self) -> None:
        for pin in FORMS:
            with self.subTest(pin=sorted(pin)):
                term = parse_scope_term(pin)
                self.assertTrue(term.is_pin)
                self.assertEqual(term.to_json(), pin)
                self.assertEqual(parse_scope_term(term.to_json()), term)
                reordered = dict(reversed(list(pin.items())))
                self.assertEqual(parse_scope_term(reordered), term, "member order is not identity")
        self.assertTrue(parse_scope_term({**GIT, "commit": "c" * 64}).is_pin, "a SHA-256 commit")

    def test_refused_forms(self) -> None:
        bad = [
            {**GIT, "extra": "x"}, {"git": GIT["git"], "commit": COMMIT},
            {**GIT, "commit": "a" * 39}, {**GIT, "commit": "A" * 40}, {**GIT, "commit": "g" * 40},
            {**GIT, "path": "/etc/passwd"}, {**GIT, "path": "../x"}, {**GIT, "path": ""},
            {**GIT, "git": "https://user:pw@example.org/x.git"}, {**GIT, "git": "https://tok@example.org/x.git"},
            {**GIT, "git": ""}, {**GIT, "git": "x" * 513}, {**GIT, "git": "a\nb"},
            {"package": "numpy", "version": "1.0", "digest": DIGEST},
            *({"package": "pypi:numpy", "version": v, "digest": DIGEST}
              for v in ("^1.0", "~1.0", "1.*", ">=1", "<2", "==1", "1,2", "1 .0")),
            {"package": "pypi:numpy", "version": "1.0", "digest": "md5:" + "b" * 32},
            {"dataset": "b" * 64, "locator": "x"}, {"dataset": DIGEST, "locator": ""},
            {"doi": "11.1/x", "variant": "v", "locator": "l"}, {"doi": "10.1000", "variant": "v", "locator": "l"},
            {"doi": "10.1/x", "variant": "", "locator": "l"}, {"doi": "10.1/x", "variant": 3, "locator": "l"},
            *({**GIT, "commit": "a" * k} for k in (41, 63, 65)),  # check of 8a: only 40 or 64 hex
            {**GIT, "path": "src/a\nb"}, {**GIT, "path": "src/a\x1fb"}, {**GIT, "path": "src/\x85x"},
            {**GIT, "path": "a/" * 2049}, {**GIT, "path": "é" * 2049},  # 4,098 bytes in 2,049 characters
            {**GIT, "git": "https://x\x85y"}, {"dataset": DIGEST, "locator": "a\x9fb"},
        ]  # the 2a paths grammar and C1 control characters (check of 8a, B2)
        for pin in bad:
            with self.subTest(pin=pin), self.assertRaises(_Grammar):
                parse_scope_term(pin)

    def test_execution_bases_keep_the_tree_grammar(self) -> None:
        """B3: ``parse_term``, which recorded execution terms read, still refuses a pin."""

        from ssds.content import recorded_identity

        with self.assertRaises(_Grammar):
            parse_term(GIT)
        with self.assertRaises(_Grammar):
            recorded_identity(tree(FILES, MANIFEST), GIT, ())


class Static(unittest.TestCase):
    def structure(self, manifest: str):
        return view(tree(FILES, manifest)).structure

    def test_an_external_unit_with_its_pin_is_well_formed(self) -> None:
        self.assertEqual(codes(self.structure(MANIFEST + external())), set())

    def test_refused_declarations(self) -> None:
        cases = {
            "EXTERNAL_SCOPE": [MANIFEST + '\n[[unit]]\nid = "model"\nkind = "EXTERNAL"\nscope = [{ path = "x.md" }]\n',
                               MANIFEST + f'\n[[unit]]\nid = "model"\nkind = "EXTERNAL"\nscope = [{toml(GIT)}, {toml(FORMS[2])}]\n'],
            "PIN_KIND": [MANIFEST + f'\n[[unit]]\nid = "model"\nkind = "D4"\nscope = [{toml(GIT)}]\n'],
            "EXTERNAL_MEMBERSHIP": [MANIFEST + external(extra='role = "composite"\n'),
                                    MANIFEST + external(extra='part_of = "guide"\n')],
        }
        for code, manifests in cases.items():
            for manifest in manifests:
                with self.subTest(code=code):
                    self.assertIn(code, codes(self.structure(manifest)))

    def test_pins_never_overlap(self) -> None:
        self.assertEqual(codes(self.structure(MANIFEST + external() + external(uid="other"))), set())


class Region(unittest.TestCase):
    def test_two_external_units_and_an_empty_prefix_are_well_formed(self) -> None:
        """B2: empty regions are not a coincidence."""

        manifest = MANIFEST + external() + external(FORMS[1], "lib") \
            + '\n[[unit]]\nid = "data"\nkind = "D4"\nscope = [{ prefix = "data/" }]\n'
        v = view(tree(FILES, manifest))
        self.assertEqual([f for f in v.integrity_findings if f.code == "REGION_OVERLAP"], [])
        for uid in ("model", "lib"):
            self.assertEqual(v.regions[uid], (), uid)
            self.assertTrue(v.structure.units[uid].subject)

    def test_it_owns_no_bytes(self) -> None:
        a, b = view(tree(FILES, MANIFEST)), view(tree(FILES, MANIFEST + external()))
        self.assertEqual(a.unclassified_owned, b.unclassified_owned)
        self.assertEqual(a.regions["code"], b.regions["code"])
        owners = lambda v: {path: tuple(seg.owner for seg in segs) for path, segs in v.ownership.items()}  # noqa: E731
        self.assertEqual(owners(a), owners(b), "no path gains an owner (the manifest's own bytes grow)")
        self.assertFalse(any(seg.owner == "model" for segs in b.ownership.values() for seg in segs))

    def test_content_follows_the_pin_alone(self) -> None:
        a = view(tree(FILES, MANIFEST + external()))
        changed = view(tree({**FILES, "guide.md": "# Changed\n", "src/tool.py": "x = 2\n"}, MANIFEST + external()))
        self.assertEqual((a.content("model"), a.rev("model")), (changed.content("model"), changed.rev("model")))
        other = view(tree(FILES, MANIFEST + external({**GIT, "commit": "c" * 40})))
        self.assertNotEqual(a.content("model"), other.content("model"))
        self.assertNotEqual(a.rev("model"), other.rev("model"))
        self.assertNotEqual(a.scope_id("model"), other.scope_id("model"))

    def test_never_absent(self) -> None:
        v = view(tree(FILES, MANIFEST + external()))
        self.assertIsNotNone(v.initial_regions["model"])
        self.assertNotIn("model", {f.unit for f in v.integrity_findings})


class Admitted(unittest.TestCase):
    """N-B1: admitted structure round-trips a pin, and a fixture genesis declaring one derives."""

    def test_structure_round_trips(self) -> None:
        from ssds.content import decl_from_json, decl_to_json

        decl = view(tree(FILES, MANIFEST + external())).structure.decl
        self.assertEqual(decl_from_json(decl_to_json(decl)), decl)

    def test_a_fixture_genesis_with_an_external_unit_derives(self) -> None:
        from ._scenario import Scenario

        sc = Scenario(MANIFEST + external() + external(FORMS[1], "lib"), FILES)
        s = sc.derive().s
        self.assertIn("model", s.view.structure.units)
        self.assertEqual(s.view.structure.kind("model"), "EXTERNAL")
        self.assertEqual(s.view.regions["model"], ())
        self.assertTrue(s.s0.well_formed("model") and s.s0.well_formed("lib"), "B2: no coincidence, not ill formed")
        self.assertFalse(s.s0.absent_term("model"), "never ABSENT: no AUTH_ILL_FORMED from it")


class ExecutionBasis(unittest.TestCase):
    """Check of 8a, B1: a run whose closure reaches an EXTERNAL unit would read outside the tree; external reads
    are not built (plan §3.7), so the basis builder yields nothing and nothing may run."""

    def test_a_closure_reaching_an_external_unit_has_no_basis(self) -> None:
        from ssds.derivation import execution_basis

        from . import test_assessment as ta
        from .test_phase_f_step9f_ii_i import complete

        pinned = '\n    [[unit]]\n    id = "lib"\n    kind = "EXTERNAL"\n    scope = [' + toml(FORMS[1]) + ']\n'
        depends = "# ssds:rel EVIDENCES code\n# ssds:rel EXECUTION_DEPENDS_ON lib\ndef check():\n    return 1\n"
        with mock.patch.object(ta, "UNITS", ta.UNITS + pinned), mock.patch.object(ta, "SPEC", depends):
            r = ta.Runs()
        for scope in (["code"], ["spec"], ["lib"]):
            complete(r, scope)
        d = r.sc.derive()
        self.assertTrue(d.s.s0.well_formed("lib"))
        self.assertIsNone(execution_basis(d, "spec", ["code"], "ci"))
        with mock.patch.object(ta, "UNITS", ta.UNITS + pinned):
            plain = ta.Runs()
        for scope in (["code"], ["spec"]):
            complete(plain, scope)
        self.assertIsNotNone(execution_basis(plain.sc.derive(), "spec", ["code"], "ci"), "a closure not reaching it")

    def test_an_unbounded_closure_reaching_it_has_no_basis_either(self) -> None:
        """Re-check R-B1: with no completeness judgment the closure widens to the whole tree; the relation still
        reaches the external unit, so nothing runs."""

        from ssds.derivation import execution_basis

        from . import test_assessment as ta

        pinned = '\n    [[unit]]\n    id = "lib"\n    kind = "EXTERNAL"\n    scope = [' + toml(FORMS[1]) + ']\n'
        depends = "# ssds:rel EVIDENCES code\n# ssds:rel EXECUTION_DEPENDS_ON lib\ndef check():\n    return 1\n"
        with mock.patch.object(ta, "UNITS", ta.UNITS + pinned), mock.patch.object(ta, "SPEC", depends):
            r = ta.Runs()
        self.assertIsNone(execution_basis(r.sc.derive(), "spec", ["code"], "ci"))
        with mock.patch.object(ta, "UNITS", ta.UNITS + pinned):
            plain = ta.Runs()
        basis = execution_basis(plain.sc.derive(), "spec", ["code"], "ci")
        self.assertEqual(basis["bounded_by"], "UNBOUNDED", "an unrelated unbounded run still runs")

    def test_a_bounding_scope_holding_it_is_no_read(self) -> None:
        """A completeness judgment whose scope holds the external unit bounds the closure; the unit is recorded by
        its revision with no tree terms, and the run is not refused."""

        from ssds.derivation import execution_basis

        from . import test_assessment as ta
        from .test_phase_f_step9f_ii_i import complete

        pinned = '\n    [[unit]]\n    id = "lib"\n    kind = "EXTERNAL"\n    scope = [' + toml(FORMS[1]) + ']\n'
        with mock.patch.object(ta, "UNITS", ta.UNITS + pinned):
            r = ta.Runs()
        units = sorted(r.sc.derive().s.view.structure.units)
        complete(r, units)
        d = r.sc.derive()
        basis = execution_basis(d, "spec", ["code"], "ci")
        self.assertIsNotNone(basis)
        (entry,) = [u for u in basis["units"] if u["unit"] == "lib"]
        self.assertEqual((entry["rev"], entry["terms"]), (d.s.view.rev("lib"), []))


class ScopeReached(unittest.TestCase):
    """Second re-check of 8a, R-B1 (reading (a)): a read is what the specification and its claims reach through
    ``EXEC`` relations. A unit taken in through a bounding scope is not run, so its own ``EXEC`` dependency on an
    ``EXTERNAL`` unit is no read of this run; the closure records that unit by its ``rev`` with no tree terms."""

    def test_a_scope_reached_units_dependency_is_no_read(self) -> None:
        from ssds.derivation import execution_basis

        from . import test_assessment as ta
        from .test_phase_f_step9f_ii_i import complete

        units = ta.UNITS + ('\n    [[unit]]\n    id = "helper"\n    kind = "D4"\n    scope = [{ path = "h.py" }]\n'
                            '\n    [[unit]]\n    id = "lib"\n    kind = "EXTERNAL"\n    scope = [' + toml(FORMS[1]) + ']\n')
        real = ta.Scenario

        def with_helper(manifest, files, **kw):
            return real(manifest, {**files, "h.py": "# ssds:rel EXECUTION_DEPENDS_ON lib\nh = 1\n"}, **kw)

        with mock.patch.object(ta, "UNITS", units), mock.patch.object(ta, "Scenario", with_helper):
            r = ta.Runs()
        d = r.sc.derive()
        self.assertIn("lib", d.s.s0.prerequisites("helper", frozenset({"EXEC"})), "the fixture: helper depends on lib")
        complete(r, sorted(d.s.view.structure.units))
        d = r.sc.derive()
        basis = execution_basis(d, "spec", ["code"], "ci")
        self.assertIsNotNone(basis, "helper is reached by scope, not run")
        self.assertEqual({u["unit"]: u["terms"] for u in basis["units"]}["lib"], [])


class Secrets(GenesisFixture):
    """§25.4 for pins entering the ledger (check of 8a, B3): genesis structure is scanned as adopted deltas are."""

    LEAKED = {"dataset": DIGEST, "locator": "https://data.example.org/x?token=ghp_" + "A1b2C3d4E5" * 4}

    def test_genesis_refuses_a_credential_in_a_pin(self) -> None:
        import json

        from ssds.admission.genesis import genesis_violations, prepare_genesis

        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        record = json.loads((prepared.workspace / "proposal.json").read_bytes())
        record["fields"]["approval"] = {"key_id": "none", "signature": ""}
        for pin, flagged in ((FORMS[2], False), (self.LEAKED, True)):
            with self.subTest(flagged=flagged):
                record["fields"]["structure"]["units"]["lib"] = {"kind": "EXTERNAL", "role": "leaf", "subject": True,
                                                                 "scope": [pin]}
                self.assertEqual("SECRET_DETECTED in a pin" in genesis_violations(record), flagged)
        del record["fields"]["structure"]["units"]["lib"]
        record["fields"]["structure"]["units"]["data"] = {
            "kind": "D4", "role": "leaf", "subject": True,
            "scope": [{"path": "data/CMIP6_tas_Amon_GFDL-ESM4_r1i1p1f1_gn.nc"}]}  # high-entropy, but a path
        self.assertNotIn("SECRET_DETECTED in a pin", genesis_violations(record), "a tree-only genesis: unchanged (R-B3)")

    def test_an_adopted_delta_is_scanned(self) -> None:
        from ssds.admission.checks import secret_detected

        self.assertTrue(secret_detected({"adopted_deltas": [{"value": [self.LEAKED]}]}))
        self.assertFalse(secret_detected({"adopted_deltas": [{"value": [p]} for p in FORMS]}))


class Unchanged(unittest.TestCase):
    """N9: tree-only manifests read exactly as before (parse_scope_term defers to parse_term)."""

    def test_tree_terms_parse_alike(self) -> None:
        for raw in ({"path": "a.md"}, {"prefix": "src/"}, {"prefix": ""}, {"file": "a.md"},
                    {"file": "a.md", "heading": ["A"]}, {"file": "a.py", "symbol": "f"}, {"file": "a.md", "anchor": "x"}):
            self.assertEqual(parse_scope_term(raw), parse_term(raw))
        with mock.patch("ssds.content.manifest.parse_pin", side_effect=AssertionError("a pin was read")):
            view(tree(FILES, MANIFEST)).structure


if __name__ == "__main__":
    unittest.main()
