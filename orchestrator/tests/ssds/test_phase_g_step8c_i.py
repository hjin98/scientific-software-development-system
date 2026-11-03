"""Phase G step 8c-i: the Dispatcher's consultation binding (plan §3.7 8c-i; Manual §25.1, §25.2; reading GR39).

A ``dispatcher`` binding, ``{key, signature}``, by an issue key in force and never declared compromised, signs the
request; it authenticates only ``EXTERNAL_CONSULTATION`` records whose actor is ``machinery:dispatcher@<that key>``.
Every other kind, actor or class under it is ``AUTH_ACTOR``; no human or runner binding carries a consultation. The
request and envelope signature domains stay apart. The real Admission refuses an authenticated consultation of a
subject that is not ``EXTERNAL`` ``REF_TARGET`` (8c-ii), not as unauthenticated.
"""

from __future__ import annotations

from ssds.admission.authenticate import NOT_AUTHENTICATED, authenticate
from ssds.derivation import trust_roots
from ssds.ledger.read import with_id

from ._fixtures import record, sshsig
from .test_admission_requests import RequestFixture
from .test_phase_f_step9a import RunnerKey
from .test_phase_g_step8b import FORMS, TRIPLE


class Binding(RequestFixture):
    def consultation(self, key=None, kind="EXTERNAL_CONSULTATION", actor_class="MACHINERY", actor=None) -> dict:
        actor = actor or f"machinery:dispatcher@{key or self.issuer.key_id}"
        if kind == "EXTERNAL_CONSULTATION":
            return with_id(record(kind, target=TRIPLE, outcome="FORK", fields=FORMS["FORK"], actor=actor,
                                  actor_class=actor_class))
        return with_id(record(kind, target={"digest": "sha256:" + "6" * 64}, outcome="UNAVAILABLE", actor=actor,
                              actor_class=actor_class))

    def signed(self, records, issuer=None) -> dict:
        return (issuer or self.issuer).sign(self.request(records, base_position=len(self.entries()) - 1))

    def authenticated(self, req):
        return authenticate(req, req["records"], trust_roots(self.entries()), len(self.entries()) - 1)

    def test_authenticated(self) -> None:
        rec = self.consultation()
        found = self.authenticated(self.signed([rec]))
        self.assertTrue(found.ok)
        self.assertEqual(found.refused, ())

    def test_only_its_own_consultations(self) -> None:
        other = RunnerKey()
        cases = {
            "another kind": self.consultation(kind="AVAILABILITY"),
            "another key's actor": self.consultation(key=other.key_id),
            "another component": self.consultation(actor=f"machinery:runner@{self.issuer.key_id}"),
            "a human class": self.consultation(actor_class="HUMAN"),
            "a bound record": with_id({**self.consultation(), "binding": {"task": "t", "obligation": "o",
                                                                           "role": "REVIEWER", "lineage": [],
                                                                           "lineage_class": "UNKNOWN",
                                                                           "envelope": "sha256:" + "7" * 64}}),
        }  # the last: a self-declared task binding would plant attribution (8c-i's check, B1)
        for name, rec in cases.items():
            with self.subTest(name):
                found = self.authenticated(self.signed([rec]))
                self.assertTrue(found.ok)
                self.assertEqual(dict(found.refused).get(rec["id"]), ("AUTH_ACTOR",))

    def test_a_retired_compromised_or_foreign_key_authenticates_nothing(self) -> None:
        rec = self.consultation()
        runner = RunnerKey()
        self.lifecycle("REGISTER", runner.trust_root())
        forged = self.request([rec], base_position=len(self.entries()) - 1)
        forged["binding"] = {"dispatcher": runner.sign(forged)["binding"]["runner"]}
        self.assertEqual(self.authenticated(forged), NOT_AUTHENTICATED, "a runner key is no issue key")
        issued = self.issue()
        envelope_signed = self.signed([rec])
        envelope_signed["binding"]["dispatcher"]["signature"] = issued.signature
        self.assertEqual(self.authenticated(envelope_signed), NOT_AUTHENTICATED, "an envelope signature never verifies")
        extra = self.signed([rec])
        extra["binding"]["dispatcher"]["note"] = "x"
        self.assertEqual(self.authenticated(extra), NOT_AUTHENTICATED, "the binding is closed")
        retiring = self.issuer_at("retiring")
        self.lifecycle("REGISTER", retiring.trust_root())
        self.assertTrue(self.authenticated(self.signed([self.consultation(retiring.key_id)], retiring)).ok)
        self.lifecycle("RETIRE", retiring.trust_root(), outstanding=[])
        self.assertEqual(self.authenticated(self.signed([self.consultation(retiring.key_id)], retiring)),
                         NOT_AUTHENTICATED, "retired")
        self.lifecycle("COMPROMISED", self.issuer.trust_root(), from_position=len(self.entries()))
        self.assertEqual(self.authenticated(self.signed([rec])), NOT_AUTHENTICATED, "compromised")

    def triple(self) -> dict:
        from .test_phase_f_step4b import derive_state

        subject, scope, rev = derive_state(self).subject_triple("guide")
        return {"subject": subject, "scope_id": scope, "rev": rev}

    def test_the_signature_domains_and_a_human_key(self) -> None:
        """8c-i's check: a request signature used as an envelope's is refused; a human key id is never an issue key."""

        issued = self.issue()
        request_signature = self.signed([self.consultation()])["binding"]["dispatcher"]["signature"]
        enveloped = RequestFixture.signed(self, issued, [self.bind(self.consultation(), issued)])
        enveloped["binding"]["signature"] = request_signature
        self.assertEqual(self.authenticated(enveloped), NOT_AUTHENTICATED)
        as_human = self.signed([self.consultation()])
        as_human["binding"]["dispatcher"]["key"] = self.human()
        self.assertEqual(self.authenticated(as_human), NOT_AUTHENTICATED)

    def test_an_envelope_bound_consultation_is_refused(self) -> None:
        """8c-i's check: under a task's envelope an agent's consultation is no role's kind."""

        issued = self.issue()
        rec = self.bind(with_id({**self.consultation(), "target": self.triple()}), issued)
        decision = self.admission.admit(RequestFixture.signed(self, issued, [rec]), self.baseline)
        self.assertNotIn(rec["id"], decision.admitted)
        self.assertIn("AUTH_ROLE_KIND", set(decision.reasons) | set(dict(decision.refused).get(rec["id"], ())), decision)

    def test_no_human_or_runner_binding_carries_one(self) -> None:
        from ssds.admission.request import request_message

        human = self.consultation(actor=self.human(), actor_class="HUMAN")
        req = self.request([human], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        found = self.authenticated(req)
        self.assertTrue(found.ok)
        self.assertEqual(dict(found.refused).get(human["id"]), None, "authentication admits a human's own record")
        runner = RunnerKey()
        self.lifecycle("REGISTER", runner.trust_root())
        mine = self.consultation(actor=f"machinery:dispatcher@{runner.key_id}")
        found = self.authenticated(runner.sign(self.request([mine], base_position=len(self.entries()) - 1)))
        self.assertEqual(dict(found.refused).get(mine["id"]), ("AUTH_ACTOR",), "not a runner kind")

    def test_the_real_admission_gates_it_after_authenticating(self) -> None:
        rec = with_id({**self.consultation(), "target": self.triple()})
        decision = self.admission.admit(self.signed([rec]), self.baseline)
        codes = set(decision.reasons) | set(dict(decision.refused).get(rec["id"], ()))
        self.assertIn("REF_TARGET", codes, decision)  # guide is not EXTERNAL (8c-ii; before it, SCHEMA_UNSUPPORTED)
        self.assertFalse(codes & {"AUTH_ENVELOPE", "AUTH_ACTOR"}, decision)


if __name__ == "__main__":
    import unittest

    unittest.main()
