"""The ``REVIEW(X)`` family's open members (Codex Astra's review of ``c4b15bea``, B1; stakeholder decision SD-237):
a revoked item review leaves ``REVIEW(X)`` answered, undischarged and with no route. Stopped, not repaired: SD-237
sends the family ("``REVIEW(X)`` answered by a review that cannot discharge it", now with revocation) to Stage S,
under the integration design's I4 owner, before any further additive repair.

Owner of the expected value, never the code under test: Manual §10.3, "no stranded obligation". Each test asserts
only that some route exists after the revocation (a ``REVALIDATE`` derived for one of ``X``'s reviews, ``REVIEW(X)``
answerable again, or an end of ``X``); which route is right is Stage S's, so no test names one. Each is an
``expectedFailure`` until Stage S decides and the repair lands; the premises are asserted before it.

Two histories, through signed Admission on scratch ledgers (no real ledger, F1):
- ``RevokedAlone``: L9e's ``Pass`` fixture; a covering independent ``PASS`` answers ``REVIEW(X)``, then a human's
  ``CHALLENGE`` of it is ``UPHELD`` by an attested human ``ADJUDICATION``, so the review is ``REVOKED`` (§5.3).
- ``RevokedBesideStale``: L9d slice 6's drift; ``R1`` drifts, ``REVALIDATE(R1)`` is derived, a qualifying ``R2``
  bound to it discharges ``REVIEW(X)``; then ``R2`` is revoked the same way. ``_qualifies`` reads no status, so N3's
  short-circuit counts ``R2`` as current and derives nothing for ``R1``.

Another open member, not built here: an independent review that does not cover ``X``'s outputs (the same-family O1
recheck's F1). Not examined: B1's part and partition variants, for the Stage S item (plan revision 190). The "review
answerable" route is weak as a §10.3 oracle (a repair leaving ``REVIEW(X)`` waiting for ever would satisfy it); the
repair's own tests must assert a route that can complete.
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

    @unittest.expectedFailure
    def test_a_route_remains(self) -> None:
        self.build_revoked_alone()
        w = self.workflow()
        self.assert_not_stranded(self.routes(w, self.x, w.items.of(self.task.envelope["obligation_id"])))


class RevokedBesideStale(RevokedBesideStaleBuild):
    def test_the_premise(self) -> None:
        self.build_revoked_beside_stale()
        w = self.w()
        o = self.review_obligation(self.x)
        self.assertEqual(w.s.status1(self.r2), "REVOKED")
        self.assertTrue(w._qualifies(o, self.r2), "_qualifies reads no status")
        self.assertEqual(w.discharge(o), "OPEN")
        self.assertEqual(self.revalidations(w, self.r1), [], "N3's short-circuit counts the revoked R2 as current")

    @unittest.expectedFailure
    def test_a_route_remains(self) -> None:
        self.build_revoked_beside_stale()
        w = self.w()
        item = next(i for i in w.items.all if i.pending is not None and i.pending.transformation == self.x)
        self.assert_not_stranded(self.routes(w, self.x, item))


if __name__ == "__main__":
    unittest.main()
