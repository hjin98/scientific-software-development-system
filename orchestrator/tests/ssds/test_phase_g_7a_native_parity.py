"""N3: real signed /3 versus /4 promotion/restoration, without any cutover record.

The parity oracle is the follow-up's N3 and 7a-R1's inherited /3 mechanisms;
Manual §7.6/§19.4 owns the independent prospective and binding premises.
"""

from unittest import TestCase

from ssds.admission.engine import integration_codes
from ssds.derivation import Support, Workflow
from ssds.derivation.enactment import enactment_preflight
from ssds.derivation.frames import frame_state
from . import test_gate_lift_l8i_integration as carrier
from ._scenario import on_record


class NativeParity(TestCase):
    def trajectory(self, system, *, restore):
        native = {"mode": "NATIVE", "ruleset": system}
        cls = type("NativeParityFixture", (carrier.SignedCarrier,), {
            "SYSTEM": system,
            "MODES": {"*": carrier.UNGOVERNED, "plan.work": native, "s1": native},
        })
        f = cls(methodName="runTest")
        try:
            f.setUp()
            parent = f.acceptance("s1")
            observations = {}

            def accept_and_integrate(label, frame, former=None):
                f.review()
                state = f.state()
                self.assertFalse(frame.cutovers)
                self.assertEqual(frame.structural.tenure_starts, ("p",))
                missing = integration_codes(f.cand, Support(state), f.task.binding(f.integrating_request()))
                self.assertIn("ENACTMENT_MISSING", missing)
                basis = f.source_basis(parent)
                if former is not None:
                    basis = [on_record(former["id"], mode="identity"), *basis]
                accepted = f.acceptance("p", frame=frame, basis=basis)
                state = f.state()
                framed = frame_state(state.h, state.n, f.x, state)
                support = Support(framed)
                proof, = enactment_preflight(Support(state), f.frame())
                self.assertEqual(proof.waiting_for, ())
                self.assertEqual(proof.acceptance, accepted["id"])
                # Normalize only fixture-specific IDs; retain the semantic differences.
                observations[label] = {
                    "run_is_carrier_enactment": framed.runs.rid("p") == (
                        "p", "enactment:" + f.task.envelope["task_id"]),
                    "prospective_acceptance_selected": support.acceptances("p") == [accepted["id"]],
                    "accept_obligation_open": any(o.kind == "ACCEPT" and o.target.get("subject") == "p"
                                                  for o in Workflow(support).obligations),
                    "preflight_waiting_for": proof.waiting_for,
                }
                tenure = f.publish_change()
                admitted = f.derive()
                self.assertEqual(admitted.s.mode_spec("p"), native)
                self.assertEqual(admitted.acceptances("p"), [accepted["id"]])
                self.assertTrue(admitted.binds_tenure(accepted["id"], "p", tenure))
                if former is not None:
                    self.assertFalse(admitted.binds_tenure(former["id"], "p", tenure))
                return accepted, tenure

            frame, _ = f.prepare_change("item", carrier.NESTED, carrier.PROMOTED)
            former, first = accept_and_integrate("promotion", frame)
            if restore:
                f.prepare_change("demote", carrier.PROMOTED, carrier.ABSENT)
                f.review()
                f.publish_change()
                self.assertIsNone(f.state().tenure("p"))
                self.assertEqual(f.derive().acceptances("p"), [])
                frame, _ = f.prepare_change("restore", carrier.ABSENT, carrier.PROMOTED)
                self.assertEqual(frame.restored, ("p",))
                fresh, tenure = accept_and_integrate("restoration", frame, former)
                self.assertEqual(fresh["target"], former["target"])
                self.assertGreater(tenure, first)
            print(system, observations, flush=True)
            return observations
        finally:
            f.doCleanups()

    def test_promotion_preserves_three_system_behavior(self):
        """N3; 7a-R1/R5, Manual §7.6/§19.4: /4's new branch must preserve ordinary /3 promotion."""
        three = self.trajectory("ssds-rules/3", restore=False)
        four = self.trajectory("ssds-rules/4", restore=False)
        self.assertEqual(four, three)

    def test_restoration_preserves_three_system_behavior(self):
        """N3; 7a-R1/R5, Manual §7.6/§19.4: a fresh restored tenure cannot borrow its predecessor."""
        three = self.trajectory("ssds-rules/3", restore=True)
        four = self.trajectory("ssds-rules/4", restore=True)
        self.assertEqual(four["restoration"], three["restoration"])
