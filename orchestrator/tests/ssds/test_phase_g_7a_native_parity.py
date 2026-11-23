"""N3: /4 promotion/restoration owner properties, without any cutover record.

Catalogue §10.2 (SD-25) fixes the frame/named/admitted run identity. Manual
§7.5, catalogue §7.4-§7.6 and 7a-R5 fix prospective ACC; §19.4 excludes an
ended tenure's acceptance. Built /3 values are not an oracle for these rules.
"""

from unittest import TestCase

from ssds.admission.engine import integration_codes
from ssds.derivation import Support, Workflow
from ssds.derivation.enactment import enactment_preflight
from ssds.derivation.frames import frame_state
from . import test_gate_lift_l8i_integration as carrier
from ._scenario import on_record


class NativeParity(TestCase):
    def trajectory(self, *, restore):
        system = "ssds-rules/4"
        native = {"mode": "NATIVE", "ruleset": system}
        cls = type("NativeParityFixture", (carrier.SignedCarrier,), {
            "SYSTEM": system,
            "MODES": {"*": carrier.UNGOVERNED, "plan.work": native, "s1": native},
        })
        f = cls(methodName="runTest")
        try:
            f.setUp()
            parent = f.acceptance("s1")
            def accept_and_integrate(frame, former=None):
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
                # §10.2: admission names the frame run, which integration must preserve.
                frame_run = framed.runs.rid("p")
                named_run = framed.runs.named(accepted["id"], "p")
                self.assertEqual(frame_run, ("p", "enactment:" + f.task.envelope["task_id"]))
                self.assertEqual(frame_run, named_run)
                # Manual §7.5 and R5: the prospective witness already acts in this frame.
                frame_acc = support.acceptances("p")
                self.assertEqual(frame_acc, [accepted["id"]])
                self.assertFalse(any(o.kind == "ACCEPT" and o.target.get("subject") == "p"
                                     for o in Workflow(support).obligations))
                if former is not None:
                    self.assertNotIn(former["id"], frame_acc)
                tenure = f.publish_change()
                admitted = f.derive()
                self.assertEqual(admitted.s.mode_spec("p"), native)
                self.assertEqual(admitted.s.runs.rid("p"), frame_run)
                self.assertEqual(admitted.s.runs.named(accepted["id"], "p"), named_run)
                self.assertTrue(admitted.s.runs.in_run(accepted["id"], "p"))
                self.assertEqual(admitted.acceptances("p"), [accepted["id"]])
                self.assertEqual(admitted.acceptances("p"), frame_acc)
                self.assertTrue(admitted.binds_tenure(accepted["id"], "p", tenure))
                if former is not None:
                    self.assertNotIn(former["id"], admitted.acceptances("p"))
                    self.assertFalse(admitted.binds_tenure(former["id"], "p", tenure))
                return accepted, tenure

            frame, _ = f.prepare_change("item", carrier.NESTED, carrier.PROMOTED)
            former, first = accept_and_integrate(frame)
            if restore:
                f.prepare_change("demote", carrier.PROMOTED, carrier.ABSENT)
                f.review()
                f.publish_change()
                self.assertIsNone(f.state().tenure("p"))
                self.assertEqual(f.derive().acceptances("p"), [])
                frame, _ = f.prepare_change("restore", carrier.ABSENT, carrier.PROMOTED)
                self.assertEqual(frame.restored, ("p",))
                fresh, tenure = accept_and_integrate(frame, former)
                self.assertEqual(fresh["target"], former["target"])
                self.assertGreater(tenure, first)
        finally:
            f.doCleanups()

    def test_promotion_frame_run_and_acceptance_survive_integration(self):
        """N3; catalogue §10.2/SD-25, §7.4-§7.6, Manual §7.5, R5: /4 frame rid/ACC equal integration's."""
        self.trajectory(restore=False)

    def test_restoration_frame_uses_fresh_run_and_acceptance(self):
        """N3; catalogue §10.2/§7.6/§19.4, Manual §7.5, R5: /4 frame/admitted rid/ACC agree, excluding old j."""
        self.trajectory(restore=True)
