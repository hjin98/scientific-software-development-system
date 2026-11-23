"""Revision 11 row 1, SD-241/245: the lost passing REVIEW(X) family's completing routes.
P1 and P2 keep their original answers, derive REVALIDATE(review), and complete through signed
Admission on scratch ledgers. The adverse item-level leg remains stopped under SD-243.
"""

from __future__ import annotations

import unittest

from ._fixtures import record
from . import test_gate_lift_l9d_memory_integration as mi
from . import test_gate_lift_l9e as l9e


class Revocation:
    """A human's ``CHALLENGE`` of ``rid``, then an attested human ``ADJUDICATION UPHELD`` of it, each through signed
    Admission (§5.3: "an upheld one removes its force permanently"). No ``test_`` method."""

    def human_signed(self, records) -> None:
        from ssds.admission.request import request_message

        from ._fixtures import sshsig

        req = self.request(list(records), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        got = self.admit(req)
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)

    def revoke(self, rid: str) -> None:
        challenge = record("CHALLENGE", target={"record": rid}, actor=self.human(),
                           fields={"blocking": True, "serious": False, "inquiry": "CONFIRMATORY"})
        self.human_signed([challenge])
        upheld = record("ADJUDICATION", target={"record": challenge["id"]}, outcome="UPHELD", actor=self.human())
        attested = record("NON_AUTHORSHIP_ATTESTATION", target={"record": upheld["id"]}, outcome="NOT_AUTHOR",
                          actor=self.human())
        self.human_signed([upheld, attested])

    def complete_review(self, route, x, basis, fields=None):
        issued = self.issue_for(route)
        verdict = self.bind(record("REVIEW", target={"transformation": x}, frame={"transformation": x},
                                   outcome="PASS", basis=list(basis), fields=fields), issued)
        from .test_gate_lift_l9c import NONE_FOUND
        own = self.bind(record("TASK_RESULT", target={"task": issued.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": dict(NONE_FOUND)}), issued)
        got = self.admit(self.signed(issued, [verdict, own]))
        self.assertEqual((got.decision, got.refused), ("ACCEPT", ()), got)
        return verdict

    def routes(self, w, x: str, item) -> dict:
        """§10.3's routes out of a revoked review: what derivation offers after it."""

        review = next(o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": x})
        return {"revalidations": [o.target for o in w.obligations if o.kind == "REVALIDATE"],
                "review answerable": w.readiness(review).state != "ANSWERED",
                "end": item.candidate_end}

    def assert_not_stranded(self, routes: dict) -> None:
        self.assertTrue(routes["revalidations"] or routes["review answerable"] or routes["end"] is not None,
                        f"§10.3: no stranded obligation; {routes}")


class RevokedAloneBuild(Revocation, l9e.Reports, l9e.Pass):
    """No ``test_`` method of its own."""

    def build_revoked_alone(self):
        self.review()
        w = self.workflow()
        review_o = next(o for o in w.obligations if o.kind == "REVIEW" and o.target == {"transformation": self.x})
        self.revoked = w.answer(review_o)
        self.revoke(self.revoked)
        self.review_o = review_o
        return self


class RevokedBesideStaleBuild(Revocation, mi.DriftBuild):
    """No ``test_`` method of its own."""

    def build_revoked_beside_stale(self):
        x, self.r1 = self.drifted()
        (revalidate,) = self.revalidations(self.w(), self.r1)
        r2, got = self.review_request(revalidate, x)
        self.assertIn(r2["id"], got.admitted, got)
        self.assertEqual(self.w().discharge(self.review_obligation(x)), "DISCHARGED", "the premise: R2 discharges")
        self.revoke(r2["id"])
        self.x, self.r2 = x, r2["id"]
        return self


for _cls in (RevokedAloneBuild, RevokedBesideStaleBuild):
    for _name in [n for n in dir(_cls) if n.startswith("test_")]:
        setattr(_cls, _name, None)  # the fixtures' own tests run in their modules


class RevokedAlone(RevokedAloneBuild):
    def test_the_premise(self) -> None:
        self.build_revoked_alone()
        w = self.workflow()
        self.assertEqual(w.s.status1(self.revoked), "REVOKED")
        self.assertEqual(w.answer(self.review_o), self.revoked, "the revoked review still answers REVIEW(X)")
        self.assertEqual(w.discharge(self.review_o), "OPEN", "and cannot discharge it")
        got = self.composed().admit(self.integrating_request())
        self.assertEqual((got.decision, got.reasons), ("REJECT", ("OBLIGATION_PREDICATE_UNMET",)), got)

    def test_a_route_remains(self) -> None:
        self.build_revoked_alone()
        w = self.workflow()
        (route,) = [o for o in w.obligations if o.kind == "REVALIDATE" and o.target == {"record": self.revoked}]
        self.assertEqual(w.readiness(route).state, "READY")
        carried = w.briefing.carried(route)
        self.assertEqual({c["kind"] for c in carried}, {"CHALLENGE", "ADJUDICATION"})
        self.complete_review(route, self.x, w.s.record(self.revoked)["basis"])
        self.assertEqual(self.workflow().discharge(self.review_o), "DISCHARGED")
        self.assertEqual(self.composed().admit(self.integrating_request()).decision, "ACCEPT")

    def test_revoked_after_integration_takes_route_6(self):
        # SD-40, S-30 control: no recovery for an integrated X, ordinary re-dispatch.
        o = self.review()
        rid = self.workflow().answer(o)
        self.assertEqual(self.composed().admit(self.integrating_request()).decision, "ACCEPT")
        self.revoke(rid)
        w = self.workflow()
        self.assertFalse([o for o in w.obligations if o.kind == "REVALIDATE"])
        self.assertNotIn(o.id, {x.id for x in w.obligations})
        self.assertEqual(w.items.all[0].route.route, "re-dispatch")


class RevokedBesideStale(RevokedBesideStaleBuild):
    def test_the_premise(self) -> None:
        self.build_revoked_beside_stale()
        w = self.w()
        o = self.review_obligation(self.x)
        self.assertEqual(w.s.status1(self.r2), "REVOKED")
        self.assertTrue(w._qualifies(o, self.r2), "_qualifies reads no status")
        self.assertEqual(w.discharge(o), "OPEN")
        # SD-241, revision 11 row 1: revoked R2 no longer suppresses stale R1.
        self.assertEqual(len(self.revalidations(w, self.r1)), 1)

    def test_a_route_remains(self) -> None:
        self.build_revoked_beside_stale()
        w = self.w()
        routes = [o for o in w.obligations if o.kind == "REVALIDATE" and
                  o.target["record"] in (self.r1["id"], self.r2)]
        self.assertEqual({o.target["record"] for o in routes}, {self.r1["id"], self.r2})
        chosen = next(o for o in routes if o.target == {"record": self.r1["id"]})
        self.assertEqual({c["kind"] for c in w.briefing.carried(chosen)}, {"CHALLENGE", "ADJUDICATION"})
        self.assertEqual(w.readiness(chosen).state, "READY", "SD-241: the completing route is dispatchable")
        r3, got = self.review_request(chosen, self.x)
        self.assertIn(r3["id"], got.admitted, got)
        w = self.w()
        self.assertEqual(w.discharge(self.review_obligation(self.x)), "DISCHARGED")
        self.assertFalse([o for o in w.obligations if o.kind == "REVALIDATE" and
                          o.target["record"] in (self.r1["id"], self.r2)], "the first qualifying re-review ends both")
        issued = next(i for i in self.issued if i.envelope["task_id"] == self.drifted_result["binding"]["task"])
        from ssds.dispatcher.requests import integration_request
        got = self.admission.admit(integration_request(issued, self.drifted_result["target"]["candidate"],
                                                       w.s.n, self.head()), self.head())
        self.assertEqual(got.decision, "ACCEPT", got)


if __name__ == "__main__":
    unittest.main()
