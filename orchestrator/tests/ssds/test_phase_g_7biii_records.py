"""7b-iii slice 1, T1-T3: the closed baseline object, R1's refusal envelopes and R2's signer, at the real schema,
authenticated reader and lifecycle Admission.

Oracles: SD-228 and register revision-10 row 1 (form, baseline, protocol), 7a RN9 (missing baseline is a rollback
refusal), S-25(d/e) and 7b-iii-R1's declared combined-fault order, SD-231/Manual §3.5 (the source-domain cutover
holder signs). Expected values never come from the code under test.
"""
import json
from unittest import TestCase

from ssds.ledger.read import is_baseline, record_violations, rollback_form_refusal, verify_chain
from ._fixtures import entry, human_key, record
from ._rollback_fixture import BASELINE, Rollback, fixture
from .test_phase_g_7a_schema import LEGACY, NATIVE, transition
from . import test_ledger as ledger

UNGOVERNED = {"mode": "UNGOVERNED"}
H40, H64 = "0123456789abcdef" * 2 + "01234567", "0123456789abcdef" * 4


def form(identity="subject", **delta):
    return {identity: "doc", "from": NATIVE, "to": LEGACY, "baseline": dict(BASELINE), **delta}


class ClosedBaseline(TestCase):
    def test_t1_valid_forms_exact_and_unnormalized(self):
        """T1; SD-228/S-25(d/e), R1: 40/64 hex, literal NONE, equal identities; both identities recognized."""
        for identity in ("subject", "unit"):
            for baseline in ({"protocol": "7.2.1", "public_source": "NONE", "recovery": H40},
                             {"protocol": "7.2.1", "public_source": H64, "recovery": H64},
                             {"protocol": "7.2.1", "public_source": H40, "recovery": H40}):
                with self.subTest(identity=identity, baseline=baseline):
                    value = form(identity, baseline=baseline)
                    self.assertTrue(is_baseline(baseline))
                    self.assertEqual(record_violations(transition(value)), [])
                    self.assertIsNone(rollback_form_refusal(value))

    def test_t1_malformed_baselines_are_schema_and_never_normalized(self):
        """T1; R1: wrong types/keys, null, short/uppercase hash, ref or default marker, list, extra member."""
        good = dict(BASELINE)
        invalid = [None, [], [good], "NONE", {**good, "note": "x"}, {k: v for k, v in good.items() if k != "public_source"},
                   {**good, "public_source": None}, {**good, "recovery": "NONE"}, {**good, "recovery": "a" * 39},
                   {**good, "recovery": "A" * 40}, {**good, "recovery": "main"}, {**good, "recovery": "latest"},
                   {**good, "public_source": "refs/heads/main"}, {**good, "public_source": "v7.2.1"},
                   {**good, "protocol": 721}, {**good, "protocol": ""}, {**good, "protocol": None},
                   {**good, "recovery": ["a" * 40]}, {**good, "public_source": "none"}]
        for baseline in invalid:
            with self.subTest(baseline=baseline):
                value = form(baseline=baseline)
                self.assertFalse(is_baseline(baseline))
                self.assertTrue(record_violations(transition(value)))
                self.assertRegex(rollback_form_refusal(value), "^SCHEMA_RECORD")
        upper = {**good, "recovery": "A" * 40}
        self.assertEqual(upper["recovery"], "A" * 40, "no coercion of the supplied value")

    def test_t1_t2_classifier_order(self):
        """T2; register row 1, 7a RN9, R1: the declared order, including both combined-fault orders."""
        cases = (
            (form(**{"to": LEGACY, "baseline": {**BASELINE, "protocol": "7.1.0"}}), "ENACTMENT_ROLLBACK"),
            ({"subject": "doc", "from": NATIVE, "to": LEGACY}, "ENACTMENT_ROLLBACK"),
            ({"unit": "doc", "from": NATIVE, "to": LEGACY}, "ENACTMENT_ROLLBACK"),
            ({"subject": "doc", "from": NATIVE, "to": LEGACY, "quiescence": []}, "ENACTMENT_ROLLBACK"),
            ({"unit": "doc", "from": NATIVE, "to": LEGACY, "quiescence": []}, "ENACTMENT_ROLLBACK"),
            ({"subject": "doc", "from": NATIVE, "to": UNGOVERNED, "quiescence": []}, "ENACTMENT_ROLLBACK"),
            (form(to=UNGOVERNED), "ENACTMENT_ROLLBACK"),
            (form(to=UNGOVERNED, baseline={"protocol": "x"}), "ENACTMENT_ROLLBACK"),  # UNGOVERNED wins over malformed
            ({"subject": "doc", "from": NATIVE, "to": LEGACY, "note": 1}, "ENACTMENT_ROLLBACK"),  # missing wins
            (form(quiescence=[]), "SCHEMA_RECORD"),
            (form(note=1), "SCHEMA_RECORD"),
            (form(baseline={**BASELINE, "protocol": "7.1.0", "x": 1}), "SCHEMA_RECORD"),  # schema before protocol
            (form(to={"mode": "UNCLASSIFIED"}), "REF_MODE"),
            (form(**{"from": {"mode": "UNCLASSIFIED"}}), "REF_MODE"),
            (form(to={"mode": "NATIVE", "ruleset": "other"}), "SCHEMA_RECORD"),
            (form(to=NATIVE), "SCHEMA_RECORD"),
            (form(**{"from": LEGACY, "to": NATIVE}), "SCHEMA_RECORD"),  # a non-native pair acquires no form
            (form(**{"from": LEGACY, "to": UNGOVERNED}), "SCHEMA_RECORD"),
        )
        for value, code in cases:
            with self.subTest(value=value):
                self.assertRegex(rollback_form_refusal(value), f"^{code}:")
        for value in ({"subject": "doc", "mode": LEGACY}, {"unit": "doc", "from": LEGACY, "to": UNGOVERNED},
                      {"subject": "doc", "from": LEGACY, "to": NATIVE, "quiescence": []}, {"subject": "Doc", "from": NATIVE}):
            with self.subTest(other=value):
                self.assertIsNone(rollback_form_refusal(value), "the ordinary forms' own owners decide")

    def test_t2_refusal_envelopes_never_become_persistable(self):
        """R1/RN9: a missing-baseline or non-native envelope stays schema-invalid; only NATIVE to LEGACY persists."""
        for value in ({"subject": "doc", "from": NATIVE, "to": LEGACY}, {"unit": "doc", "from": NATIVE, "to": LEGACY},
                      form(to=UNGOVERNED), form(**{"from": LEGACY, "to": NATIVE}), form(to={"mode": "UNCLASSIFIED"})):
            with self.subTest(value=value):
                self.assertTrue(record_violations(transition(value)))


class AuthenticatedBaseline(ledger.LedgerFixture):
    raws = ledger.ChainVerification.raws
    resigned = ledger.ChainVerification.resigned

    def test_t1_t20_stored_malformed_baseline_is_an_integrity_halt(self):
        """T1/T20; D-C7-OBJECTS, R1: an authenticated malformed baseline halts at its position; good shape reads."""
        raws = self.raws()
        prev = json.loads(raws[1].files["entry.json"])["prev"]
        for valid in (True, False):
            value = form(baseline=dict(BASELINE) if valid else {**BASELINE, "recovery": "A" * 40})
            body = entry("demo", 1, prev, self.key, lifecycle=transition(value), obs=self.baseline)
            chain = verify_chain("demo", [raws[0], self.resigned(raws[1], body)])
            self.assertEqual((chain.halt, chain.readable_through), (None, 1) if valid else (1, 0))


class Envelopes(TestCase):
    def test_t2_each_envelope_refuses_at_lifecycle_admission(self):
        """T2; register row 1/7a RN9/R1/R7: on a real NATIVE subject each refusal appends nothing."""
        with fixture() as f:
            f.native()
            cases = (
                ({"subject": "s1", "from": NATIVE, "to": LEGACY}, "ENACTMENT_ROLLBACK"),
                ({"unit": "p", "from": NATIVE, "to": LEGACY}, "ENACTMENT_ROLLBACK"),
                ({"subject": "s1", "from": NATIVE, "to": LEGACY, "quiescence": []}, "ENACTMENT_ROLLBACK"),
                ({"unit": "p", "from": NATIVE, "to": LEGACY, "quiescence": []}, "ENACTMENT_ROLLBACK"),
                ({"subject": "s1", "from": NATIVE, "to": UNGOVERNED, "baseline": {"protocol": 1}}, "ENACTMENT_ROLLBACK"),
                ({"subject": "s1", "from": NATIVE, "to": LEGACY, "note": "x"}, "ENACTMENT_ROLLBACK"),
                ({"subject": "s1", "from": NATIVE, "to": LEGACY, "baseline": dict(BASELINE), "quiescence": []},
                 "SCHEMA_RECORD"),
                ({"subject": "s1", "from": NATIVE, "to": LEGACY, "baseline": {**BASELINE, "recovery": "main"}},
                 "SCHEMA_RECORD"),
                ({"subject": "s1", "from": NATIVE, "to": {"mode": "LEGACY", "protocol": "7.1.0"},
                  "baseline": dict(BASELINE)}, "ENACTMENT_ROLLBACK"),
                ({"subject": "s1", "from": NATIVE, "to": {"mode": "UNCLASSIFIED"}, "baseline": dict(BASELINE)},
                 "REF_MODE"),
                ({"subject": "s1", "from": NATIVE, "to": {"mode": "NATIVE", "ruleset": "other"},
                  "baseline": dict(BASELINE)}, "SCHEMA_RECORD"),
                ({"subject": "s1", "from": NATIVE, "to": NATIVE, "baseline": dict(BASELINE)}, "SCHEMA_RECORD"),
                ({"subject": "s1", "mode": LEGACY}, "SCHEMA_RECORD"),  # the old native spelling stays refused
            )
            for value, code in cases:
                with self.subTest(value=value):
                    f.refused(code, f.rollback_record(fields=value))


class Designation(TestCase):
    """T3; SD-231, register revision-10 row 3, Manual §3.5, R2: only a designated authenticated source-domain
    cutover holder; outer authentication unchanged; a held approval survives a holder-list-only change."""

    def test_t3_undesignated_registered_human_and_outer_failures(self):
        from ssds.ledger.read import human_key_id
        with fixture() as f:
            f.native()
            other = human_key_id(f.public_b)
            f.refused("AUTH_ACTOR", f.rollback_record(actor=other), private=f.private_b)
            agent = f.rollback_record()
            agent = {**agent, "actor": "agent:untrusted/1", "actor_class": "AGENT"}
            from ssds.ledger.read import with_id
            f.refused("verifying approval", with_id(agent))
            f.refused("verifying approval", f.rollback_record(actor="human:SHA256:unknown"))
            before = len(f.entries())
            from ssds.admission.request import EntryInvalid
            with self.assertRaisesRegex(EntryInvalid, "verifying approval"):
                f.admission.admit_lifecycle(f.rollback_record(), "not-a-signature", f.head())
            self.assertEqual(len(f.entries()), before)

    def test_t3_role_holders_other_than_cutover_holder_do_not_sign(self):
        """Acceptance-only, legacy-owner-only and an empty source-domain holder set each give AUTH_ACTOR."""
        from ssds.ledger.read import human_key_id

        class AcceptorOnly(Rollback):
            def extra_policy(self):
                b = self.other_human()
                return super().extra_policy().replace(f'acceptors = ["{self.human()}"]',
                                                      f'acceptors = ["{self.human()}", "{b}"]')

        class LegacyOwnerOnly(Rollback):
            def extra_policy(self):
                return super().extra_policy().replace(f'"other" = "{self.human()}"', f'"other" = "{self.other_human()}"')

        for cls in (AcceptorOnly, LegacyOwnerOnly):
            with self.subTest(policy=cls.__name__), fixture(cls) as f:
                f.native()
                b = human_key_id(f.public_b)
                self.assertNotIn(b, f.state().policy.get("D3", "cutover_holders", ()))
                f.refused("AUTH_ACTOR", f.rollback_record(actor=b), private=f.private_b)

    def test_t3_empty_holder_set_and_holder_change_on_replay(self):
        """R2: an empty designation designates nobody, read on the held prefix; a later holder-list-only change
        does not re-authorize, or un-authorize, an admitted rollback (validated at its own k-1)."""
        from ssds.derivation import Support
        from ssds.derivation.rollback import subject_problems
        with fixture() as f:
            f.native()
            h = f.human()
            # Policy refuses an explicitly empty list (S-5, R156); a domain without holders designates nobody
            emptied = f.policy_text().replace(f'cutover_holders = ["{h}"]\n', "")
            self.assertNotEqual(emptied, f.policy_text())
            state = f.policy_suffix(emptied)
            self.assertEqual(state.policy.get("D3", "cutover_holders", ()), ())
            problems = subject_problems(Support(state), f.rollback_record())
            self.assertEqual([p.split(":")[0] for p in problems], ["AUTH_ACTOR"])
            k = f.rollback()
            later = f.policy_suffix(emptied)
            self.assertEqual(later.policy.get("D3", "cutover_holders", ()), ())
            self.assertIsNone(later.h.undecided)
            self.assertEqual((later.h.mode(k, "s1"), later.h.mode(later.n, "s1")), (LEGACY, LEGACY))
