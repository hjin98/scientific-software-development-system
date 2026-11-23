"""7a slice 1, T2/T15: signed activation and exact inherited dispatch."""

from functools import partial
from unittest import TestCase, mock

from ssds.admission.genesis import GenesisRefused, admit_genesis, prepare_genesis
from ssds.derivation import State
from ssds.derivation.attention import active as attention_active
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.publication import Undecidable
from ssds.derivation.realization import context_system_available
from ssds.ledger.read import CUTOVER_RULESET, L8I_RULESET, L8KN_RULESET, SYSTEM_RULESET, read_chain
from . import test_admission_genesis as genesis
from . import test_gate_lift_l8m_admission as attention
from . import test_gate_lift_l9e_suspension as suspension
from ._fixtures import chain_of, record, sshsig
from .test_gate_lift_l8i_modes import LEGACY, NESTED, NESTED_FILES, scenario
from .test_phase_g_7a_schema import fields

SYSTEMS = (SYSTEM_RULESET, L8I_RULESET, L8KN_RULESET, CUTOVER_RULESET)


class SignedGenesis(genesis.GenesisFixture):
    def test_four_is_signed_fixture_only_default_is_one(self):
        """T2/T14; SD-229 and R1: explicit fixture opt-in; production default stays /1."""
        self.assertEqual(self.spec().system, SYSTEM_RULESET)
        proposal = prepare_genesis(self.spec(system=CUTOVER_RULESET), self.home, self.trees)
        self.assertTrue(proposal.valid, proposal.problems)
        signature = sshsig(self.private, proposal.message)
        with self.assertRaisesRegex(GenesisRefused, "unsupported or disabled"):
            admit_genesis(self.home, "demo", signature)
        self.assertFalse(self.home.ledger_repository("demo").exists())
        admitted = admit_genesis(self.home, "demo", signature, fixture_ruleset=True)
        chain = read_chain(admitted.repository, "demo")
        cold = History(chain, self.trees)
        warm = History(chain, self.trees, cold.checkpoint(0))
        self.assertEqual(cold.ruleset(0), warm.ruleset(0))
        self.assertEqual(warm.ruleset(0)["system"], CUTOVER_RULESET)

    def test_checkpoint_activation_is_bound_to_signed_genesis(self):
        """T2/T15; SD-229/R1 and §5.9: a rechecksummed cache body cannot select or drop /4."""
        import json
        from ssds.derivation.history import _digest
        for old, new in [(s, CUTOVER_RULESET) for s in SYSTEMS[:3]] + [(CUTOVER_RULESET, s) for s in SYSTEMS[:3]]:
            with self.subTest(old=old, new=new):
                f = genesis.GenesisFixture(methodName="runTest")
                try:
                    f.setUp()
                    proposal = prepare_genesis(f.spec(system=old), f.home, f.trees)
                    admitted = admit_genesis(f.home, "demo", sshsig(f.private, proposal.message), fixture_ruleset=True)
                    chain = read_chain(admitted.repository, "demo")
                    cold = History(chain, f.trees)
                    cache = cold.checkpoint(0)
                    self.assertEqual(History(chain, f.trees, cache).ruleset(0)["system"], old)
                    payload = json.loads(cache)
                    payload["body"]["ruleset"][0]["system"] = new
                    payload["digest"] = _digest(payload["body"])
                    with self.assertRaisesRegex(CheckpointInvalid, "cutover activation.*genesis"):
                        History(chain, f.trees, json.dumps(payload).encode())
                finally:
                    f.doCleanups()

    def test_collection_factory_is_still_three_only(self):
        """T2; R1: L8l's factory must refuse /4; scratch composition is separate."""
        from ssds.admission.request import fixture_collection_admission
        p = prepare_genesis(self.spec(system=CUTOVER_RULESET), self.home, self.trees)
        admit_genesis(self.home, "demo", sshsig(self.private, p.message), fixture_ruleset=True)
        with self.assertRaisesRegex(Exception, "/3 shadow fixture"):
            fixture_collection_admission(self.home.root, "demo", self.trees, self.product, None, None, None, "refs/heads/fixture", self.product)


class Dispatch(TestCase):
    def test_old_systems_cannot_read_new_subject_form_cold_or_warm(self):
        """T2/T15; R2: unsupported before the old fold, never KeyError or a source-mode effect."""
        for system in SYSTEMS[:3]:
            sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=system)
            prior = sc.derive().s.h
            sc.lifecycle(record("MODE_TRANSITION", target=None, fields=fields(subject="s1")))
            chain = chain_of("demo", sc.entries, sc.objects)
            for cached in (None, prior.checkpoint(0)):
                history = History(chain, sc.trees.__getitem__, cached)
                self.assertEqual(history.mode(0, "s1"), LEGACY)
                with self.assertRaisesRegex(Undecidable, "subject cutover is unsupported at position 1"):
                    State(history, 1)

    def test_ruleset_switches_to_and_from_four_are_not_upgrades(self):
        """T2; SD-229: no in-place /4 adoption, including checkpoint-key derivation."""
        for old, new in [(s, CUTOVER_RULESET) for s in SYSTEMS[:3]] + [(CUTOVER_RULESET, s) for s in SYSTEMS[:3]]:
            sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=old)
            prior = sc.derive().s.h
            sc.lifecycle(record("RULESET_ADOPTION", target=None, fields={"system": new,
                                "policy": prior.ruleset(0)["policy"], "analyzers": []}))
            chain = chain_of("demo", sc.entries, sc.objects)
            for cached in (None, prior.checkpoint(0)):
                history = History(chain, sc.trees.__getitem__, cached)
                with self.assertRaisesRegex(Undecidable, "cannot change to or from"):
                    State(history, 1)
                with self.assertRaises(CheckpointInvalid):
                    history.checkpoint_key(1)

    def test_attention_and_execution_dispatch_are_versioned(self):
        """T2/T15; R1: /3 inherited on /4; preserve the entire old context matrix."""
        historical = ({SYSTEM_RULESET, L8I_RULESET}, {SYSTEM_RULESET, L8I_RULESET},
                      {SYSTEM_RULESET, L8KN_RULESET}, {SYSTEM_RULESET, L8KN_RULESET, CUTOVER_RULESET})
        observation = ({SYSTEM_RULESET}, {SYSTEM_RULESET, L8I_RULESET},
                       {SYSTEM_RULESET, L8I_RULESET, L8KN_RULESET}, {CUTOVER_RULESET})
        for i, evaluated in enumerate(SYSTEMS):
            sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=evaluated)
            self.assertEqual(attention_active(sc.derive().s), i >= 2)
            for recorded in (*SYSTEMS, "ssds-rules/unknown"):
                self.assertEqual(context_system_available(recorded, evaluated), recorded in historical[i])
                self.assertEqual(context_system_available(recorded, evaluated, new_observation=True), recorded in observation[i])


class Rules4:
    RULES = CUTOVER_RULESET
    MODES = {"*": {"mode": "NATIVE", "ruleset": CUTOVER_RULESET}}
    GOVERNS = {"mode": "NATIVE", "ruleset": CUTOVER_RULESET}

    def spec(self, **overrides):
        return super().spec(**{"system": CUTOVER_RULESET, **overrides})


class Answers4(Rules4, attention.Ledger3):
    def test_held_head_hd_atomic_refusal_and_salvage(self):
        """T2; R186 inherited by R1: invalid HD refuses all HDs, report salvaged on /4."""
        attention.Duplicates.test_a_refused_member_refuses_every_human_decision(self)


class Suspension4(Rules4, suspension.Signed3):
    def test_question_suspends_and_decisions_resume_same_task(self):
        """T2; R189/R193 inherited by R1: blocking question gates same-task new attempt."""
        suspension.Trigger3.test_decided_before_the_pass_suspends_and_resumes_as_attempt_2(self)

    def test_serious_challenge_suspends(self):
        """T2; R193 inherited by R1: serious challenge selects /3 blocking-report branch."""
        suspension.Trigger3.test_a_serious_nonblocking_challenge_suspends(self)
