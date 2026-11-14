"""The shared signed fixture system and its versioned execution boundary."""

from copy import deepcopy
from functools import partial
from unittest import TestCase, mock

from ssds.admission.genesis import GenesisRefused, admit_genesis, prepare_genesis
from ssds.derivation import F, T, State, on_minus
from ssds.derivation.history import CheckpointInvalid, History
from ssds.derivation.publication import Undecidable
from ssds.ledger.read import HUMAN_CARRIER_PREFIX, L8I_RULESET, L8KN_RULESET, SYSTEM_RULESET, read_chain, with_id

from . import test_phase_f_step9d_iii as harness
from ._fixtures import admission_body, chain_of, record, sshsig
from .test_admission_genesis import GenesisFixture
from .test_admission_requests import RequestFixture, finding
from .test_gate_lift_l8i_modes import LEGACY, NESTED, NESTED_FILES, UNGOVERNED, scenario
from .test_phase_f_step9f_ii_iii import Fixture, GOOD


class SharedGenesis(GenesisFixture):
    def test_signed_shared_system_is_fixture_only_and_resumes(self):
        proposal = prepare_genesis(self.spec(system=L8KN_RULESET), self.home, self.trees)
        self.assertTrue(proposal.valid, proposal.problems)
        signature = sshsig(self.private, proposal.message)
        with self.assertRaisesRegex(GenesisRefused, "unsupported or disabled"):
            admit_genesis(self.home, "demo", signature)
        self.assertFalse(self.home.ledger_repository("demo").exists())
        admitted = admit_genesis(self.home, "demo", signature, fixture_ruleset=True)
        chain = read_chain(admitted.repository, "demo")
        self.assertIsNone(chain.halt)
        cold = History(chain, self.trees)
        warm = History(chain, self.trees, cold.checkpoint(0))
        self.assertEqual(cold.ruleset(0), warm.ruleset(0))
        self.assertEqual(warm.ruleset(0)["system"], L8KN_RULESET)


class SharedExecution(Fixture):
    def spec(self, **overrides):
        return super().spec(system=L8KN_RULESET, **overrides)

    def setUp(self):
        with mock.patch.object(harness, "admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def test_runner_pins_shared_system_and_basis_dispatch_stays_exact(self):
        executor = self.executor(GOOD)
        job, = [job for job in executor.runs(self.derive()) if job.obligation.kind == "REALIZE"]
        decision = executor.run(self.derive(), job)
        self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
        rid, = decision.admitted
        after = self.derive()
        execution = after.s.record(rid)["fields"]["execution"]
        self.assertEqual(execution["context"]["system"], L8KN_RULESET)
        self.assertGreater(after.current(rid), F)
        for system, expected in ((SYSTEM_RULESET, T), (L8I_RULESET, F), (L8KN_RULESET, T)):
            with self.subTest(system=system):
                basis = {**execution, "context": {**execution["context"], "system": system}}
                self.assertIs(on_minus(basis, self.trees(basis["tree"]), after.s.analyzer_set), True)
                entry = {"mode": "execution", "class": "CONSUMER:REALIZATION", "target": basis}
                self.assertEqual(after.sat(entry, after.values.__getitem__), expected)

    def assert_relabelled_execution_refused(self, system, code):
        executor = self.executor(GOOD)
        job, = [job for job in executor.runs(self.derive()) if job.obligation.kind == "REALIZE"]

        def relabelled(request):
            rec, = deepcopy(request["records"])
            rec["fields"]["execution"]["context"]["system"] = system
            signed = self.runner.sign({**request, "binding": None, "records": [with_id(rec)]})
            return self.admission.admit(signed, self.head())

        executor.submit = relabelled
        decision = executor.run(self.derive(), job)
        self.assertIn(code, decision.refused[0][1], decision)

    def test_runner_cannot_relabel_as_initial_system(self):
        self.assert_relabelled_execution_refused(SYSTEM_RULESET, "REF_EXECUTION")

    def test_runner_cannot_relabel_as_l8i(self):
        self.assert_relabelled_execution_refused(L8I_RULESET, "REF_EXECUTION")

    def test_runner_cannot_relabel_as_unknown(self):
        self.assert_relabelled_execution_refused("ssds-rules/unknown", "SCHEMA_UNSUPPORTED")


class EarlierExecution(Fixture):
    def spec(self, **overrides):
        return super().spec(system=L8I_RULESET, **overrides)

    def setUp(self):
        with mock.patch.object(harness, "admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def test_l8i_does_not_give_currency_to_newer_basis(self):
        executor = self.executor(GOOD)
        job, = [job for job in executor.runs(self.derive()) if job.obligation.kind == "REALIZE"]
        decision = executor.run(self.derive(), job)
        rid, = decision.admitted
        after = self.derive()
        execution = after.s.record(rid)["fields"]["execution"]
        basis = {**execution, "context": {**execution["context"], "system": L8KN_RULESET}}
        self.assertIs(on_minus(basis, self.trees(basis["tree"]), after.s.analyzer_set), True)
        entry = {"mode": "execution", "class": "CONSUMER:REALIZATION", "target": basis}
        self.assertEqual(after.sat(entry, after.values.__getitem__), F)

    def test_l8i_runner_does_not_recognize_newer_context(self):
        SharedExecution.assert_relabelled_execution_refused(self, L8KN_RULESET, "SCHEMA_UNSUPPORTED")


class SharedReplay(TestCase):
    def test_system_switches_withhold_position_cold_and_warm(self):
        for old, new in ((L8I_RULESET, L8KN_RULESET), (L8KN_RULESET, L8I_RULESET)):
            with self.subTest(old=old, new=new):
                sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=old)
                prior = sc.derive().s.h
                fields = {"system": new, "policy": prior.ruleset(0)["policy"], "analyzers": []}
                sc.lifecycle(record("RULESET_ADOPTION", target=None, fields=fields))
                chain = chain_of("demo", sc.entries, sc.objects)
                for cached in (None, prior.checkpoint(0)):
                    history = History(chain, sc.trees.__getitem__, cached)
                    self.assertEqual(history.ruleset(0)["system"], old)
                    with self.assertRaisesRegex(Undecidable, "position 1 cannot change"):
                        State(history, 1)
                    with self.assertRaisesRegex(CheckpointInvalid, "position 1 cannot change"):
                        history.checkpoint_key(1)

    def test_same_system_adoption_replays(self):
        sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=L8KN_RULESET)
        prior = sc.derive().s.h
        fields = {"system": L8KN_RULESET, "policy": prior.ruleset(0)["policy"], "analyzers": []}
        sc.lifecycle(record("RULESET_ADOPTION", target=None, fields=fields))
        chain = chain_of("demo", sc.entries, sc.objects)
        for cached in (None, prior.checkpoint(0)):
            history = History(chain, sc.trees.__getitem__, cached)
            self.assertEqual(history.ruleset(1), fields)

    def test_unit_form_without_a_pending_carrier_withholds_the_position(self):
        sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=L8KN_RULESET)
        prior = sc.derive().s.h
        fields = {"unit": "p", "from": LEGACY, "to": UNGOVERNED}
        sc.lifecycle(record("MODE_TRANSITION", target=None, fields=fields))
        chain = chain_of("demo", sc.entries, sc.objects)
        for cached in (None, prior.checkpoint(0)):
            history = History(chain, sc.trees.__getitem__, cached)
            self.assertEqual(history.mode(0, "s1"), LEGACY)
            with self.assertRaisesRegex(Undecidable, "unsupported unit mode transition at position 1"):
                State(history, 1)
            with self.assertRaisesRegex(Undecidable, "unsupported unit mode transition at position 1"):
                history.checkpoint(1)

    def test_mode_transition_cannot_ride_in_admission_records(self):
        sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=L8KN_RULESET)
        prior = sc.derive().s.h
        fields = {"unit": "p", "from": LEGACY, "to": UNGOVERNED}
        transition = record("MODE_TRANSITION", target=None, fields=fields)
        sc.entries.append(admission_body(1, sc.head, sc.head, records=[transition]))
        chain = chain_of("demo", sc.entries, sc.objects)
        for cached in (None, prior.checkpoint(0)):
            history = History(chain, sc.trees.__getitem__, cached)
            with self.assertRaisesRegex(Undecidable, "mode transitions require a lifecycle entry at position 1"):
                State(history, 1)
            with self.assertRaisesRegex(CheckpointInvalid, "mode transitions require a lifecycle entry at position 1"):
                history.checkpoint_key(1)

    def test_legacy_exit_without_approval_withholds_the_position(self):
        sc = scenario(NESTED, NESTED_FILES, {"s1": LEGACY}, system=L8KN_RULESET)
        prior = sc.derive().s.h
        fields = {"subject": "s1", "mode": UNGOVERNED}
        sc.lifecycle(record("MODE_TRANSITION", target=None, fields=fields))
        chain = chain_of("demo", sc.entries, sc.objects)
        for cached in (None, prior.checkpoint(0)):
            history = History(chain, sc.trees.__getitem__, cached)
            self.assertEqual(history.mode(0, "s1"), LEGACY)
            with self.assertRaisesRegex(Undecidable, "unsupported subject mode transition at position 1"):
                State(history, 1)


    def test_subject_record_cannot_enable_native_during_replay(self):
        sc = scenario(NESTED, NESTED_FILES, {"s1": UNGOVERNED}, system=L8KN_RULESET)
        first = sc.derive().s.h
        fields = {"subject": "s1", "mode": {"mode": "NATIVE", "ruleset": L8KN_RULESET}}
        sc.lifecycle(record("MODE_TRANSITION", target=None, fields=fields))
        chain = chain_of("demo", sc.entries, sc.objects)
        for cached in (None, first.checkpoint(0)):
            history = History(chain, sc.trees.__getitem__, cached)
            with self.assertRaisesRegex(Undecidable, "cutover or a rollback"):
                State(history, 1)


class SignedEnvelope(RequestFixture):

    def spec(self, **overrides):
        modes = {"guide": {"mode": "NATIVE", "ruleset": self.SYSTEM}, "*": UNGOVERNED}
        return super().spec(system=self.SYSTEM, **{**overrides, "modes": modes})

    def setUp(self):
        with mock.patch("tests.ssds.test_admission_requests.admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def issue_named(self, task, governs):
        obligation = self.obligation()
        return self.issuer.issue(
            task_id=task, obligation_id=obligation, role="REVIEWER",
            contract_revision=self.contract_of(obligation), governs=governs,
            route="HARNESS", issued_at_position=len(self.entries()) - 1,
        )

class SharedSignedEnvelope(SignedEnvelope):
    SYSTEM = L8KN_RULESET

    def test_shared_namespace_is_reserved_to_the_human_carrier(self):
        issued = self.issue_named(HUMAN_CARRIER_PREFIX + "a" * 64, LEGACY)
        report = self.bind(finding(), issued)
        decision = self.admit(self.signed(issued, [report]))
        self.assertIn("AUTH_ENVELOPE", decision.reasons)
        self.assertEqual(decision.admitted, ())

    def test_shared_native_envelope_cannot_name_the_l8i_system(self):
        issued = self.issue_named("task-signed-under-wrong-system", {"mode": "NATIVE", "ruleset": L8I_RULESET})
        report = self.bind(finding(), issued)
        decision = self.admit(self.signed(issued, [report]))
        self.assertIn("AUTH_VERSION", decision.reasons)
        self.assertEqual(decision.admitted, ())


class EarlierSignedEnvelope(SignedEnvelope):
    SYSTEM = L8I_RULESET

    def test_earlier_envelope_namespace_retains_its_prior_meaning(self):
        issued = self.issue_named(HUMAN_CARRIER_PREFIX + "a" * 64, LEGACY)
        report = self.bind(finding(), issued)
        decision = self.admit(self.signed(issued, [report]))
        self.assertIn(report["id"], decision.admitted, decision)
