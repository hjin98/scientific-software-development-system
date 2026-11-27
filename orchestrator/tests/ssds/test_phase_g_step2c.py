"""Phase G step 2c: ``INTAKE_CLASSIFICATION`` admitted (plan §3.1 2c; readings GR13, GR15; SD-70, SD-112).

Expected values come from catalogue §3.4's kind row ("observed path set or quarantined delta"; "investigator, or the
static classifier"; "advisory, enacts nothing"), Manual §8.3 step 2 ("every identity, revision, task, obligation,
target and named run exists and matches"), §18.2, catalogue §4.1 (the ``execution`` mode is a realization's), reading
F21 for a delta's identity, and SD-112 (no machinery classification); never from the code under test. The agent
route's acceptance (an Investigator's envelope) is step 2d's, which first derives an obligation an Investigator holds.
"""

from __future__ import annotations

import unittest

from ssds.admission.engine import shadow_boundary
from ssds.derivation import Workflow, derive
from ssds.ledger.read import read_chain, record_violations, with_id

from . import test_phase_f_step9d_iii as harness
from ._fixtures import chain_of, record
from ._scenario import Scenario
from .test_admission_requests import RequestFixture
from .test_phase_f_step4c import AdmissionRequests
from .test_phase_g_step2b import DOC, FILES, digest

GHOST = {"absorption": "sha256:" + "4" * 64, "key": ["guide", "kind"]}


def classification(target: dict, actor: str, actor_class: str = "HUMAN", basis=()) -> dict:
    return with_id({**record("INTAKE_CLASSIFICATION", target=target, outcome="PROPOSED", fields={"kind": "D3"},
                             basis=basis), "actor": actor, "actor_class": actor_class})


class ByAHuman(AdmissionRequests):
    """An authenticated human records directly, under §3.5, not by a role (``derivation/roles.py``)."""

    def test_an_existing_path_set_is_admitted(self) -> None:
        for paths in (["guide.md"], ["src"], ["guide.md", "src/tool.py"]):  # a file, a directory, both
            with self.subTest(paths=paths):
                rec = classification({"paths": paths}, self.f.human())
                decision = self.admit([rec])
                self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))

    def test_a_target_that_does_not_exist_is_refused(self) -> None:
        for name, target in (("an absent path", {"paths": ["no/such.md"]}),
                             ("one absent among present", {"paths": ["guide.md", "gone.md"]}),
                             ("a path prefix that is no directory", {"paths": ["gui"]}),
                             ("an empty path set", {"paths": []}),
                             ("a delta that never existed", GHOST)):
            with self.subTest(name):
                rec = classification(target, self.f.human())
                self.assertEqual(dict(self.admit([rec]).refused).get(rec["id"]), ("REF_TARGET",))

    def test_it_enacts_nothing(self) -> None:
        """Advisory: obligations, validity and ``ok`` are as they were without it."""

        f = self.f

        def derived():
            support = derive(read_chain(f.home.ledger_repository("demo"), "demo"), f.trees)
            subjects = [u for u, unit in support.s.view.structure.units.items() if unit.subject]
            return (sorted(o.id for o in Workflow(support).obligations),
                    {u: (support.valid(u), support.ok(u)) for u in subjects})

        before = derived()
        rec = classification({"paths": ["guide.md"]}, f.human())
        self.assertIn(rec["id"], self.admit([rec]).admitted)
        self.assertEqual(derived(), before)

    def test_an_execution_basis_is_refused(self) -> None:
        """GR15: catalogue §4.1's execution mode is a realization's; an intake record has none."""

        execution = {"mode": "execution", "target": {}, "class": "EXACT"}
        rec = classification({"paths": ["guide.md"]}, self.f.human(), basis=[execution])
        self.assertIn("an intake record carries no execution basis", record_violations(rec))
        self.assertIn("SCHEMA_RECORD", dict(self.admit([rec]).refused)[rec["id"]])
        disposition = with_id({**record("INTAKE_DISPOSITION", target=GHOST, outcome="ABSORB", basis=[execution]),
                               "actor": self.f.human()})
        self.assertIn("an intake record carries no execution basis", record_violations(disposition))
        other = with_id({**record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"},
                                  basis=[execution]), "actor": self.f.human()})
        self.assertNotIn("an intake record carries no execution basis", record_violations(other))


class ADeltaAtAdmission(RequestFixture):
    """A classification of a real quarantined delta, through Admission end to end (plan §3.1 2c): a foreign change
    to the manifest is absorbed (§8.6), and the delta it began is then classified."""

    def human_request(self, records, head: str) -> dict:
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(records, base_position=len(self.entries()) - 1, base_commit=head)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def test_the_current_delta_is_admitted(self) -> None:
        from ssds.admission.engine import Admission

        from ._fixtures import commit
        from .test_admission_requests import finding

        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('kind = "D3"', 'kind = "D2"', 1))
        observed = commit(self.product, "a foreign change to the manifest")
        admission = Admission(self.home, "demo", self.trees, product=self.product)
        admission.admit(self.human_request([with_id({**finding(), "actor": self.human()})], observed), observed)
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        current = s.current_delta(("guide", "kind"))
        self.assertIsNotNone(current, "the absorbed change quarantined guide's kind")
        # PG12-Q Q12 row 2c-7: the real delta, by value: the absorption that began its run and the observed value (F21)
        absorption = next(e.digest for e in read_chain(self.home.ledger_repository("demo"), "demo").entries
                          if e.entry["entry_kind"] == "ABSORPTION")
        self.assertEqual(current, (absorption, "D2"))
        rec = classification({"absorption": current[0], "key": ["guide", "kind"]}, self.human())
        decision = admission.admit(self.human_request([rec], observed), observed)
        self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))


class ByAnotherRole(RequestFixture):
    def test_a_role_whose_template_lacks_the_kind(self) -> None:
        """A reviewer's envelope: the role template (catalogue §12.3) does not list the kind."""

        rec = classification({"paths": ["guide.md"]}, self.human())
        request, (bound,) = self.bound([rec])
        refused = dict(self.admit(request).refused)
        self.assertEqual(refused.get(bound["id"]), ("AUTH_ROLE_KIND", "OBLIGATION_RESULT_MISSING"), "and alone, with no result (C11)")


class ByMachinery(harness.AdmittedRuns):
    def test_machinery_is_refused(self) -> None:
        """SD-112: no key binding admits a machinery classification; a designated runner's key carries only its
        observation kinds."""

        # a path of this fixture's tree, so validation (§8.3 step 2) passes and authentication (step 3) judges it
        rec = classification({"paths": ["a.py"]}, f"machinery:runner@{self.runner.key_id}", "MACHINERY")
        decision = self.admission.admit(self.runner.sign(self.request([rec])), self.head())
        self.assertEqual(dict(decision.refused).get(rec["id"]), ("AUTH_ACTOR",))
        self.assertNotIn(rec["id"], decision.admitted)


class TheBoundary(unittest.TestCase):
    """GR13: the real shadow ledger's boundary stays at Phase F's set, whatever Phase G admits elsewhere."""

    def request(self, records, adopted=()):
        return {"binding": None, "claims": [], "base_position": 0, "base_commit": "0" * 40, "candidates": [],
                "adopted_deltas": list(adopted), "records": list(records), "objects": {}}

    def test_a_classification_is_refused_there(self) -> None:
        rec = classification({"paths": ["guide.md"]}, "human:SHA256:test")
        self.assertIn("later phase", shadow_boundary(self.request([rec])))

    def test_dispositions_beyond_sd69_are_refused_there(self) -> None:
        delta = {"absorption": "sha256:" + "4" * 64, "key": ["ssds.manifest", "kind"]}
        adopted = [{**delta, "value": "MANIFEST"}]
        reject = record("INTAKE_DISPOSITION", target=delta, outcome="REJECT")
        absorb = record("INTAKE_DISPOSITION", target=delta, outcome="ABSORB")
        content = record("INTAKE_DISPOSITION", target={"digest": "sha256:" + "5" * 64}, outcome="ABSORB")
        self.assertIn("beyond SD-69", shadow_boundary(self.request([reject], adopted)))
        self.assertIn("beyond SD-69", shadow_boundary(self.request([reject])), "a disposition adopting nothing")
        self.assertIn("beyond SD-69", shadow_boundary(self.request([absorb])), "an ABSORB adopting nothing")
        self.assertIn("beyond SD-69", shadow_boundary(self.request([content])))
        # gate-lift plan R160: the content form F1 still refuses is outside the schema too (content_ref removed)
        self.assertIn("target outside the INTAKE_DISPOSITION target types ['delta', 'offer', 'absorption']",
                      record_violations(content))
        self.assertIsNone(shadow_boundary(self.request([absorb], adopted)), "SD-69's own adoption passes")


class DeltaExistence(unittest.TestCase):
    """Reading F21 at the owner (``State.delta_began``): a delta is the absorption that began a run of the key's
    observed value, current or not; an unparsed previous manifest ends a run as a different value does."""

    A = 'scope = [{ file = "doc.md", heading = ["A"] }]'

    def state(self, sc: Scenario):
        return derive(chain_of("demo", sc.entries, sc.objects), sc.trees.__getitem__).s

    def test_a_later_run_and_a_historic_one(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.manifest = DOC.replace(self.A, self.A[:-1] + ', { file = "doc.md", heading = ["C"] }]')
        sc.absorb({})                                   # A1 quarantines ("doc.a", "scope")
        sc.absorb({"impl.md": "i2\n"})                  # leaves the value alone
        sc.manifest = DOC.replace(self.A, 'scope = [{ file = "doc.md", heading = ["B"] }]')
        sc.absorb({})                                   # A3 changes it again, still quarantined
        s, key = self.state(sc), ("doc.a", "scope")
        self.assertTrue(s.delta_began(digest(sc, 3), key), "the current run's delta")
        self.assertTrue(s.delta_began(digest(sc, 1), key), "an earlier run's delta, historic")
        self.assertFalse(s.delta_began(digest(sc, 2), key), "an absorption inside a run began none")
        self.assertFalse(s.delta_began(digest(sc, 1), ("doc.a", "kind")), "a key that absorption did not quarantine")
        self.assertFalse(s.delta_began("sha256:" + "9" * 64, key), "no such entry")

    def test_an_unparsed_previous_manifest_ends_the_run(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.manifest = "schema = [\n"
        sc.absorb({})
        sc.manifest = DOC.replace(self.A, 'scope = [{ file = "doc.md", heading = ["B"] }]')
        sc.absorb({})
        self.assertTrue(self.state(sc).delta_began(digest(sc, 2), ("doc.a", "scope")))
        self.assertFalse(self.state(sc).delta_began(digest(sc, 1), ("doc.a", "scope")), "an unparsed manifest")

    def test_a_run_back_to_the_admitted_value_is_no_delta(self) -> None:
        """A2 restores Σ's value: a new run of the observed value, but not quarantined, so no delta."""

        sc = Scenario(DOC, FILES)
        sc.manifest = DOC.replace(self.A, 'scope = [{ file = "doc.md", heading = ["B"] }]')
        sc.absorb({})
        sc.manifest = DOC
        sc.absorb({})
        s, key = self.state(sc), ("doc.a", "scope")
        self.assertTrue(s.delta_began(digest(sc, 1), key))
        self.assertFalse(s.delta_began(digest(sc, 2), key))

    def test_an_admission_entry_is_no_delta(self) -> None:
        sc = Scenario(DOC, FILES)
        sc.admit()
        self.assertFalse(self.state(sc).delta_began(digest(sc, 1), ("doc.a", "scope")))


if __name__ == "__main__":
    unittest.main()
