"""F-GR29 append guard on a pre-/3 system (adopted from the Claude cross-family review of dad381ee, N1).

Phase G 6b's opted-in whole-subject MODE_TRANSITION on the RequestFixture genesis (not /3). Owner: Manual §19.4,
catalogue §8.3 step 4(b). Expect a BLOCKED subject's transition refused FREEZE_SOURCE with no append, and the
same transition admitted while CLEAR. Kills the mutant that moves the check inside the /3 block.
"""

from __future__ import annotations

import unittest

from ssds.ledger.read import with_id

from .test_phase_g_step6 import LEGACY, Guard, _requests
from ._scenario import challenge


class Pre3Freeze(Guard, _requests()):
    def derive(self):
        from ssds.derivation import derive
        from ssds.ledger.read import read_chain

        return derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)

    def block(self, subject):
        from ssds.admission.request import request_message
        from ._fixtures import sshsig

        s, scope, rev = self.derive().s.subject_triple(subject)
        ch = challenge({"subject": s, "scope_id": scope, "rev": rev}, actor=self.human())
        req = self.request([ch], base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        decision = self.admission.admit(req, self.baseline)
        return ch["id"], decision

    def test_system_and_blocked_refused(self) -> None:
        from ssds.admission.engine import EntryInvalid
        from ssds.derivation.state import triple_key

        s = self.derive().s
        system = s.h.ruleset(s.n)["system"]
        self.assertNotIn(system, ("ssds-rules/3", "ssds-rules/4"))  # the guard is not /3-gated (review N1)
        cid, decision = self.block("code")
        s = self.derive().s
        status = s.status1(triple_key(*s.subject_triple("code")))
        self.assertEqual(status, "BLOCKED")
        before = len(self.entries())
        tenure = self.derive().s.tenure("code")
        with self.assertRaisesRegex(EntryInvalid, "FREEZE_SOURCE:") as caught:
            self.transition(self.opted(), "code", LEGACY)
        self.assertEqual(len(self.entries()), before)
        self.assertEqual(self.derive().s.mode("code"), "UNGOVERNED")
        # PG12-Q Q13 B-21: tenure unchanged on refusal, and the token leads the one reason (I-1's form)
        self.assertEqual(self.derive().s.tenure("code"), tenure)
        self.assertEqual(str(caught.exception), "the lifecycle record cannot be admitted: "
                                                "[\"FREEZE_SOURCE: the subject's current triple is frozen\"]")

    def test_clear_admitted(self) -> None:
        position = self.transition(self.opted(), "code", LEGACY)
        self.assertEqual(self.derive().s.tenure("code"), position)


if __name__ == "__main__":
    unittest.main()
