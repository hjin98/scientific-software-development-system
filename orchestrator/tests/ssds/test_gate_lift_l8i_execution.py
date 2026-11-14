"""The activated execution context through required evidence, runner and Admission."""

from copy import deepcopy
from functools import partial
from unittest import mock

from ssds.admission.genesis import admit_genesis
from ssds.derivation import F, T, on_minus
from ssds.ledger.read import L8I_RULESET, SYSTEM_RULESET, with_id

from . import test_phase_f_step9d_iii as harness
from .test_phase_f_step9f_ii_iii import Fixture, GOOD


class ActivatedExecution(Fixture):
    def spec(self, **overrides):
        return super().spec(system=L8I_RULESET, **overrides)

    def setUp(self):
        with mock.patch.object(harness, "admit_genesis", partial(admit_genesis, fixture_ruleset=True)):
            super().setUp()

    def test_required_run_pins_the_evaluated_system_and_keeps_both_readers(self):
        executor = self.executor(GOOD)
        job, = [job for job in executor.runs(self.derive()) if job.obligation.kind == "REALIZE"]
        self.assertIsNone(job.held)
        decision = executor.run(self.derive(), job)
        self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
        rid, = decision.admitted
        after = self.derive()
        execution = after.s.record(rid)["fields"]["execution"]
        self.assertEqual(execution["context"]["system"], L8I_RULESET)
        self.assertGreater(after.current(rid), F)
        self.assertEqual(self.realizes(), [])
        for system, expected in ((SYSTEM_RULESET, True), (L8I_RULESET, True), ("ssds-rules/9", None)):
            with self.subTest(system=system):
                basis = {**execution, "context": {**execution["context"], "system": system}}
                self.assertIs(on_minus(basis, self.trees(basis["tree"]), after.s.analyzer_set), expected)
                entry = {"mode": "execution", "class": "CONSUMER:REALIZATION", "target": basis}
                self.assertEqual(after.sat(entry, after.values.__getitem__), T if expected else F)

    def test_a_signed_runner_cannot_relabel_an_activated_execution_as_historical(self):
        executor = self.executor(GOOD)
        job, = [job for job in executor.runs(self.derive()) if job.obligation.kind == "REALIZE"]

        def relabelled(req):
            rec, = deepcopy(req["records"])
            rec["fields"]["execution"]["context"]["system"] = SYSTEM_RULESET
            rec = with_id(rec)
            return self.admission.admit(self.runner.sign({**req, "binding": None, "records": [rec]}), self.head())

        executor.submit = relabelled
        decision = executor.run(self.derive(), job)
        self.assertIn("REF_EXECUTION", decision.refused[0][1])
        self.assertTrue(self.realizes())
