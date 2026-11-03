"""Phase G step 9, narrowed by SD-129 (plan §3.8): two repairs to binding health (§17.4; readings F92, F117).

(i) An ``AVAILABLE`` signed by a machinery key later declared compromised from a position at or before its admission
no longer restores a realization's standing: a restoring use is permissive, so F89 (e) applies to it as ``trusted``
applies it to an observation. An ``UNAVAILABLE`` is adverse and is read whoever signed it.

(ii) A machinery ``AVAILABILITY`` on a digest the ledger stores is refused ``AUTH_ACTOR``: a ``LEDGER`` object is
always available (Manual §21.4), and no runner could restore an evaluated outcome it had marked unavailable. A
human's record is unchanged.

(iii), the exact supplementary group list, is in ``test_phase_f_step9g_iii.py``. SD-82's periodic check is not built
(SD-129). Expected values are from §17.4, §21.4, F89 (e), F92 and SD-129.
"""

from __future__ import annotations

from ._fixtures import record, sshsig
from . import test_phase_f_step9d_iii as harness

LOG = "sha256:" + "7" * 64  # a RUNNER-store artifact the realization needs, which the ledger does not store
RUNNER_REF = {"store": "RUNNER", "digest": LOG, "media_type": "text/plain"}


class Fixture(harness.AdmittedRuns):
    def setUp(self) -> None:
        super().setUp()
        self.real = self.realize(self.tree("T0"), harness.GOOD, refs=[RUNNER_REF])
        self.assertTrue(self.derive().a.standing(self.real["id"]), "the fixture")

    def report(self, outcome: str, digest: str = LOG, key=None, n: int = 0) -> tuple[str, tuple]:
        """A designated runner's report: ``key`` (the custodian's, by default) signs it; ``n`` varies its id."""

        key = key or self.custodian
        name = "custody" if key is self.custodian else "runner"
        rec = record("AVAILABILITY", target={"digest": digest}, outcome=outcome, actor=f"machinery:{name}@{key.key_id}",
                     actor_class="MACHINERY", **({"reason": [str(n)]} if n else {}))
        decision = self.admission.admit(key.sign(self.request([rec])), self.head())
        return rec["id"], tuple(sorted(set(dict(decision.refused).get(rec["id"], ())) | set(decision.reasons)))

    def human_report(self, outcome: str, digest: str = LOG) -> str:
        rec = record("AVAILABILITY", target={"digest": digest}, outcome=outcome, actor=self.human(),
                     actor_class="HUMAN")
        self.admit_human(rec)
        return rec["id"]

    def compromise(self, key, from_position: int) -> None:
        rec = record("KEY_LIFECYCLE", target=None, actor=self.human(),
                     fields={"action": "COMPROMISED", "key": key.trust_root(), "from_position": from_position})
        self.admission.admit_lifecycle(rec, sshsig(self.private, self.admission.lifecycle_message(rec)), self.head())

    def standing(self) -> bool:
        return self.derive().a.standing(self.real["id"])


class CompromisedRestorer(Fixture):
    """SD-129 (i)."""

    def test_a_compromised_keys_available_does_not_restore(self) -> None:
        self.assertEqual(self.report("UNAVAILABLE")[1], ())
        self.assertFalse(self.standing())
        rid, codes = self.report("AVAILABLE")
        self.assertEqual(codes, ())
        self.assertTrue(self.standing(), "restored while the key is trusted")
        self.compromise(self.custodian, self.derive().s.position_of(rid))
        self.assertFalse(self.standing(), "the AVAILABLE is not read: unavailable again")
        self.assertTrue(self.derive().a.unavailable_needed(self.real["id"]))

    def test_a_compromise_after_it_leaves_it_read(self) -> None:
        self.report("UNAVAILABLE")
        rid, _ = self.report("AVAILABLE")
        self.compromise(self.custodian, self.derive().s.position_of(rid) + 1)
        self.assertTrue(self.standing(), "admitted before the compromised position: still read")

    def test_a_compromised_keys_unavailable_is_still_read(self) -> None:
        rid, _ = self.report("UNAVAILABLE")
        self.compromise(self.custodian, self.derive().s.position_of(rid))
        self.assertFalse(self.standing(), "adverse: read whoever signed it")
        self.human_report("AVAILABLE")
        self.assertTrue(self.standing(), "a human's later AVAILABLE restores it")

    def test_another_keys_available_still_restores(self) -> None:
        """Only the compromised key's record is dropped: the runner's own later report restores it."""

        self.report("UNAVAILABLE")
        rid, _ = self.report("AVAILABLE")
        self.compromise(self.custodian, self.derive().s.position_of(rid))
        self.assertFalse(self.standing())
        self.assertEqual(self.report("AVAILABLE", key=self.runner)[1], ())
        self.assertTrue(self.standing())


class LedgerStored(Fixture):
    """SD-129 (ii)."""

    def test_a_runners_report_on_the_evaluated_outcome_is_refused(self) -> None:
        evaluated = self.real["fields"]["evaluated"]
        for outcome in ("UNAVAILABLE", "AVAILABLE"):
            for key in (self.runner, self.custodian):
                self.assertEqual(self.report(outcome, evaluated, key)[1], ("AUTH_ACTOR",), (outcome, key.key_id))
        self.assertTrue(self.standing(), "nothing admitted, nothing capped")

    def test_a_runners_report_on_a_runner_artifact_is_admitted(self) -> None:
        self.assertEqual(self.report("UNAVAILABLE")[1], ())
        self.assertEqual(self.report("UNAVAILABLE", "sha256:" + "8" * 64, n=1)[1], (), "a digest nothing names")

    def test_a_humans_report_is_unchanged(self) -> None:
        self.human_report("UNAVAILABLE", self.real["fields"]["evaluated"])
        self.assertFalse(self.standing(), "F92 as before for a human")

    def test_co_submitted_with_its_realization(self) -> None:
        """The outcome the same request stores counts as stored."""

        import hashlib

        from ssds.core.api.v1 import canonical_json

        text = canonical_json({"x": 3, "x_verdict": "PASS"}).decode()
        digest = "sha256:" + hashlib.sha256(text.encode()).hexdigest()
        rec = record("AVAILABILITY", target={"digest": digest}, outcome="UNAVAILABLE",
                     actor=f"machinery:runner@{self.runner.key_id}", actor_class="MACHINERY")
        original = self.admit_runner

        def with_report(*records, objects=None):
            decision = self.admission.admit(self.runner.sign(self.request([*records, rec], objects)), self.head())
            self.assertEqual(dict(decision.refused).get(rec["id"]), ("AUTH_ACTOR",), decision)
            return decision

        self.admit_runner = with_report
        try:
            self.realize(self.tree("T0"), {"x": 3, "x_verdict": "PASS"})
        finally:
            self.admit_runner = original


if __name__ == "__main__":
    import unittest

    unittest.main()
