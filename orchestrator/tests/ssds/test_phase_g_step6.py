"""Phase G step 6: migration records on fixture ledgers (plan §3.6; readings GR28-GR30, GR9 amended; SC-G2).

6a, D-C7-OBJECTS for the migration fields: ``MODE_TRANSITION.mode`` is closed to Manual §19.1's four modes in the
forms the code already uses (``governs``' ``NATIVE`` and ``LEGACY`` forms, ``UNGOVERNED`` and ``UNCLASSIFIED``
alone; GR28), refused at admission (``record_violations``) and halting authenticated reading (plan §10 D1 (2));
a ``RECONSTRUCTION_PROPOSAL`` carries no ``execution`` basis (catalogue §4.1; GR15's closure). Expected values come
from those texts, never from the code under test.
"""

from __future__ import annotations

import json
import unittest

from ssds.ledger.read import verify_chain, with_id
from ssds.ledger.schema import record_violations

from . import test_ledger
from ._fixtures import entry, record

ACCEPTED = ({"mode": "NATIVE", "ruleset": "ssds-rules/1"}, {"mode": "LEGACY", "protocol": "7.2.1"},
            {"mode": "UNGOVERNED"}, {"mode": "UNCLASSIFIED"})
REFUSED = {
    "an extra member": {"mode": "UNGOVERNED", "protocol": "7.2.1"},
    "LEGACY without protocol": {"mode": "LEGACY"},
    "NATIVE without ruleset": {"mode": "NATIVE"},
    "LEGACY with a ruleset": {"mode": "LEGACY", "ruleset": "ssds-rules/1"},
    "an unknown mode": {"mode": "OPAQUE"},
    "an empty object": {},
    "not an object": "LEGACY",
    "a non-token protocol": {"mode": "LEGACY", "protocol": "7.2.1\n"},
    "a non-token ruleset": {"mode": "NATIVE", "ruleset": "x\n"},
}


def transition(mode) -> dict:
    return with_id(record("MODE_TRANSITION", target=None, fields={"subject": "doc", "mode": mode}))


class TheModeObject(unittest.TestCase):
    def test_the_four_modes_in_their_forms(self) -> None:
        for mode in ACCEPTED:
            with self.subTest(mode=mode):
                self.assertEqual(record_violations(transition(mode)), [])

    def test_every_other_form_is_refused(self) -> None:
        for name, mode in REFUSED.items():
            with self.subTest(name):
                self.assertTrue(any("mode" in p for p in record_violations(transition(mode))),
                                record_violations(transition(mode)))

    def test_a_reconstruction_proposal_carries_no_execution_basis(self) -> None:
        execution = {"mode": "execution", "target": {}, "class": "CONSUMER:REALIZATION"}
        proposal = with_id(record("RECONSTRUCTION_PROPOSAL", target={"units": ["doc"]}, outcome="PROPOSED",
                                  basis=[execution]))
        self.assertIn("a reconstruction proposal carries no execution basis", record_violations(proposal))
        plain = with_id(record("RECONSTRUCTION_PROPOSAL", target={"units": ["doc"]}, outcome="PROPOSED"))
        self.assertNotIn("a reconstruction proposal carries no execution basis", record_violations(plain))


class AtRead(test_ledger.LedgerFixture):
    """An admitted ``MODE_TRANSITION`` whose mode is outside GR28 halts authenticated reading at its position (the
    F125 rule, as for 2a's paths); one inside it reads."""

    raws = test_ledger.ChainVerification.raws
    resigned = test_ledger.ChainVerification.resigned

    def body(self, raws: list, lifecycle: dict) -> dict:
        previous = json.loads(raws[1].files["entry.json"])["prev"]
        return entry("demo", 1, previous, self.key, lifecycle=lifecycle, obs=self.baseline)

    def test_an_open_mode_halts_and_a_closed_one_reads(self) -> None:
        raws = self.raws()
        for name, mode, halts in (("open", {"mode": "LEGACY", "protocol": "7.2.1", "note": "x"}, True),
                                  ("closed", {"mode": "LEGACY", "protocol": "7.2.1"}, False)):
            with self.subTest(name):
                chain = verify_chain("demo", [raws[0], self.resigned(raws[1], self.body(raws, transition(mode)))])
                self.assertEqual((chain.halt, chain.readable_through), ((1, 0) if halts else (None, 1)),
                                 chain.halt_reasons)


if __name__ == "__main__":
    unittest.main()
