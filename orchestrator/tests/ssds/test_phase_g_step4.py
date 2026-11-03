"""Phase G step 4a: dispositions on a quarantined delta (plan §3.4; readings GR23-GR25, GR4 amended; SD-70).

Expected values come from Manual §18.3 (the nine outcomes), §18.4 and catalogue §18.4 ("Admission admits an
INTAKE_DISPOSITION only on an intake object for which an INTAKE obligation has been derived at some position … The
rule concerns targets, never timing"; "Admission refuses an ABSORB of a delta on which an adverse disposition already
stands, so neither order lets enactment outrun a standing objection"), Manual §5.10(d) (an adverse judgment "counts
by existence … needs no independence") and §5.10(e) (the author's reassessment), and readings GR23-GR25; never from
the code under test. QUARANTINE is step 4b's and stays refused here.
"""

from __future__ import annotations

import unittest

from ssds.admission.engine import adoptable, shadow_boundary
from ssds.derivation import derive
from ssds.ledger.read import read_chain, record_violations, with_id

from ._fixtures import record
from ._scenario import OWNER, Scenario, attested, judgment
from .test_admission_requests import RequestFixture, finding
from .test_phase_f_step4c import RecordsOnlyAdoption

OUTCOMES = ("REJECT", "RECONCILE", "SPLIT", "ARCHIVE", "RETAIN_AS_EVIDENCE", "MARK_GENERATED", "DISPOSABLE")


class Adoptable(unittest.TestCase):
    """GR23 and GR25 at the owner (``admission.engine.adoptable``), on a fixture with a quarantined delta."""

    def setUp(self) -> None:
        holder = RecordsOnlyAdoption()
        self.sc = holder.quarantined()
        element = holder.element(self.sc)
        self.target = {"absorption": element["absorption"], "key": ["doc", "scope"]}

    def absorb(self, **extra):
        return judgment("INTAKE_DISPOSITION", self.target, "ABSORB", **extra)

    def test_a_non_independent_objection_blocks(self) -> None:
        """GR23: an unattested human's REJECT counts by existence, as an adverse judgment does."""

        self.assertTrue(adoptable(self.sc.derive(), self.absorb()))
        self.sc.admit(judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER))  # not attested
        self.assertFalse(adoptable(self.sc.derive(), self.absorb()))

    def test_an_objection_in_the_same_request_blocks(self) -> None:
        absorb = self.absorb()
        reject = judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER)
        self.assertFalse(adoptable(self.sc.derive(), absorb, [absorb, reject]))
        self.assertTrue(adoptable(self.sc.derive(), absorb, [absorb, finding()]), "an unrelated record does not")

    def test_the_absorb_that_reassesses_the_objection(self) -> None:
        """GR25: the objection the ABSORB itself supersedes does not block it; Admission step 3 judges its authority.
        Admitted, the objection no longer stands."""

        reject = self.sc.admit(*attested(judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER)))[0]
        self.assertFalse(adoptable(self.sc.derive(), self.absorb()))
        reassessed = self.absorb(actor=OWNER, supersedes=[reject["id"]])
        self.assertTrue(adoptable(self.sc.derive(), reassessed))
        self.sc.admit(*attested(reassessed))
        self.assertFalse(self.sc.derive().j.stands_adverse(reject["id"]))

    def test_another_objection_still_blocks(self) -> None:
        first = self.sc.admit(*attested(judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER)))[0]
        self.sc.admit(judgment("INTAKE_DISPOSITION", self.target, "ARCHIVE", actor="human:SHA256:other"))
        self.assertFalse(adoptable(self.sc.derive(), self.absorb(actor=OWNER, supersedes=[first["id"]])),
                         "two objections by different actors; the ABSORB supersedes one")

    def test_an_objection_superseded_by_another_record_of_the_request_still_blocks(self) -> None:
        first = self.sc.admit(*attested(judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER)))[0]
        second = judgment("INTAKE_DISPOSITION", self.target, "REJECT", actor=OWNER, supersedes=[first["id"]])
        absorb = self.absorb()
        self.assertFalse(adoptable(self.sc.derive(), absorb, [second, absorb]))


class AtAdmission(RequestFixture):
    """The real Admission: a foreign manifest change absorbed, its delta disposed of by a human."""

    def setUp(self) -> None:
        from ssds.admission.engine import Admission

        from ._fixtures import commit

        super().setUp()
        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('kind = "D3"', 'kind = "D2"', 1))
        self.observed = commit(self.product, "a foreign change to the manifest")
        self.real = Admission(self.home, "demo", self.trees, product=self.product)
        self.submit([with_id({**finding(), "actor": self.human()})])
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        absorption, _ = s.current_delta(("guide", "kind"))
        self.target = {"absorption": absorption, "key": ["guide", "kind"]}

    def submit(self, records):
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(records, base_position=len(self.entries()) - 1, base_commit=self.observed)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return self.real.admit(req, self.observed)

    def disposition(self, outcome: str, target=None, fields=None, **extra) -> dict:
        return with_id({**record("INTAKE_DISPOSITION", target=target or self.target, outcome=outcome,
                                 fields=fields or {}, **extra), "actor": self.human()})

    def test_each_outcome_on_a_delta_is_admitted(self) -> None:
        for outcome in OUTCOMES:
            with self.subTest(outcome):
                rec = self.disposition(outcome)
                decision = self.submit([rec])
                self.assertIn(rec["id"], decision.admitted, (decision.reasons, decision.refused))

    def test_a_delta_that_never_existed(self) -> None:
        """53669a5 B3 (iii): a disposition of what was never an intake object is refused."""

        ghost = {"absorption": "sha256:" + "4" * 64, "key": ["guide", "kind"]}
        rec = self.disposition("REJECT", ghost)
        self.assertEqual(dict(self.submit([rec]).refused).get(rec["id"]), ("REF_TARGET",))

    def test_paths_belong_to_quarantine_alone(self) -> None:
        on_reject = self.disposition("REJECT", fields={"paths": ["guide.md"]})
        self.assertIn("a QUARANTINE names paths, and no other disposition does", record_violations(on_reject))
        self.assertIn("SCHEMA_RECORD", dict(self.submit([on_reject]).refused)[on_reject["id"]])
        bare = self.disposition("QUARANTINE")
        self.assertIn("SCHEMA_RECORD", dict(self.submit([bare]).refused)[bare["id"]])
        named = self.disposition("QUARANTINE", fields={"paths": [".ssds/manifest.toml"]})
        self.assertEqual(dict(self.submit([named]).refused).get(named["id"]), ("SCHEMA_UNSUPPORTED",), "step 4b's")

    def test_a_reassessment_by_another_actor_or_unattested_is_refused(self) -> None:
        """GR25 cannot be abused: Admission step 3 admits a supersession only by the author or the owner, and
        independent (``_supersession_authorized``)."""

        reject = self.disposition("REJECT")
        self.assertIn(reject["id"], self.submit([reject]).admitted)
        absorb = with_id({**record("INTAKE_DISPOSITION", target=self.target, outcome="ABSORB",
                                   supersedes=[reject["id"]]), "actor": self.human()})
        decision = self.submit([absorb])
        self.assertNotIn(absorb["id"], decision.admitted, "the author, unattested")
        self.assertIn("AUTH_SUPERSEDES", dict(decision.refused).get(absorb["id"], ()))
        request, (bound,) = self.bound([record("INTAKE_DISPOSITION", target=self.target, outcome="ABSORB",
                                               supersedes=[reject["id"]])], base_commit=self.observed)
        decision = self.real.admit(request, self.observed)  # a reviewer agent, not the objection's author
        self.assertNotIn(bound["id"], decision.admitted)
        self.assertIn("AUTH_SUPERSEDES", dict(decision.refused).get(bound["id"], ()), (decision.reasons, decision.refused))


class TheBoundary(unittest.TestCase):
    """GR13: the real shadow ledger still refuses every disposition but SD-69's adoption."""

    def test_every_other_outcome_is_refused_there(self) -> None:
        delta = {"absorption": "sha256:" + "4" * 64, "key": ["ssds.manifest", "kind"]}
        for outcome in OUTCOMES + ("QUARANTINE",):
            with self.subTest(outcome):
                fields = {"paths": [".ssds/manifest.toml"]} if outcome == "QUARANTINE" else {}
                rec = record("INTAKE_DISPOSITION", target=delta, outcome=outcome, fields=fields)
                request = {"binding": None, "claims": [], "base_position": 0, "base_commit": "0" * 40,
                           "candidates": [], "adopted_deltas": [], "records": [rec], "objects": {}}
                self.assertIn("beyond SD-69", shadow_boundary(request))


if __name__ == "__main__":
    unittest.main()
