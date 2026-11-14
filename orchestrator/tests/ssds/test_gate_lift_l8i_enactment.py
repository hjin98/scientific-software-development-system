"""Qualify source-scope proof on a real signed native promotion."""

from ssds.content import recorded_identity

from . import test_gate_lift_l8i_integration as carrier
from ._fixtures import record
from ._scenario import attested, content, on_record


class SourceScope(carrier.SignedCarrier):
    def test_signed_acceptance_cannot_rely_on_an_unavailable_execution_context(self):
        held = self.derive().s
        term = {"file": "pkg/a.py"}
        execution = {
            "tree": held.h.head(held.n),
            "context": {"system": "ssds-rules/9", "ignore": [], "analyzers": []},
            "units": [],
            "reads": [[term, recorded_identity(held.view.tree, term, ())]],
            "bounded_by": "UNBOUNDED",
        }
        subject, scope, rev = held.subject_triple("s1")
        verdict = record("ACCEPTANCE", target={"subject": subject, "scope_id": scope, "rev": rev},
                         outcome="PASS", actor=self.human(),
                         basis=[content(subject, rev),
                                {"mode": "execution", "target": execution, "class": "CONSUMER:REALIZATION"}])
        decision = self.by_human(*attested(verdict))
        self.assertIn("STALE_BASIS", dict(decision.refused)[verdict["id"]])
        self.assertNotIn(verdict["id"], self.derive().s.records)

    def test_record_basis_widens_until_the_governing_closure_is_complete(self):
        parent = self.acceptance("s1")
        frame, _ = self.prepare_change("item", carrier.NESTED, carrier.PROMOTED)
        self.review()
        self.acceptance("p", frame=frame, basis=[on_record(parent["id"])])
        self.assertEqual(self.due().enactments[0].waiting_for, ("source scope",))
        self.assert_enactment_missing()

        for classes in (["DEF"], ["DEF", "WARRANT", "GOVERNING"]):
            scope = ["p"]
            completeness = record(
                "COMPLETENESS",
                target={"scope": scope, "classes": classes,
                        "membership": frame.view.membership_digest(scope)},
                outcome="COMPLETE", actor=self.human(), frame={"transformation": self.x},
                basis=[content(unit, frame.view.rev(unit)) for unit in scope],
            )
            verdict = self.by_human(*attested(completeness))
            self.assertIn(completeness["id"], verdict.admitted, verdict)
            accepted = self.acceptance("p", frame=frame, basis=[on_record(parent["id"]), on_record(completeness["id"])])
            if len(classes) == 1:
                self.assertEqual(self.due().enactments[0].waiting_for, ("source scope",))
        self.publish_change()
        self.assertEqual(self.derive().acceptances("p"), [accepted["id"]])
