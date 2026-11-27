"""Phase G step 8b: both external kinds' schemas, corrected in place (plan §3.7 8b; SD-127; reading GR37).

``EXTERNAL_ACCEPTANCE`` targets the triple and carries no execution basis. ``EXTERNAL_CONSULTATION`` targets the
local ``EXTERNAL`` subject's triple and carries no basis; its fields depend on its outcome: always ``ledger`` (the
consulted ledger's genesis entry digest) and ``checkpoints``; ``ACCEPTED`` also ``head`` and ``of``; ``NOT_ACCEPTED``
also ``head``, and ``of`` when a triple was identified; ``FORK``, ``ROLLBACK``, ``RETIRED`` and ``UNQUALIFIED``
neither. Each form is closed (D-C7-OBJECTS): an open one is refused at Admission and halts authenticated reading.
Both kinds stay outside ``_ACCEPTED`` until 8c-ii, and F1 refuses them on a real ledger (GR13).

Since L8g (gate-lift plan R170; R159 as confirmed, SD-187) ``ACCEPTED`` and ``NOT_ACCEPTED`` also carry the
``repository`` the link checked, and a ``NOT_ACCEPTED`` naming no triple its one closed reason (``reason_of``).
"""

from __future__ import annotations

import unittest

from ssds.ledger.read import verify_chain, with_id
from ssds.ledger.schema import record_violations

from . import test_ledger
from ._fixtures import record
from .test_phase_f_step9d_i import Realizations
from .test_phase_g_step2a import AtRead as PathsAtRead

D = "sha256:" + "1" * 64
TRIPLE = {"subject": "model", "scope_id": "sha256:" + "2" * 64, "rev": "sha256:" + "3" * 64}
OF = {"subject": "lib", "scope_id": "sha256:" + "4" * 64, "rev": "sha256:" + "5" * 64}
QUALIFIED = {"ledger": D, "checkpoints": [D], "head": "sha256:" + "6" * 64}
REPOSITORY = "https://example.org/lab/lib.git"  # the repository the link checked (L8g, R170)
READ = {**QUALIFIED, "repository": REPOSITORY}
FORMS = {
    "ACCEPTED": {**READ, "of": OF},
    "NOT_ACCEPTED": READ,
    "FORK": {"ledger": D, "checkpoints": []},
    "ROLLBACK": {"ledger": D, "checkpoints": [D]},
    "RETIRED": {"ledger": D, "checkpoints": []},
    "UNQUALIFIED": {"ledger": D, "checkpoints": []},
}


def reason_of(outcome: str, fields: dict) -> list[str]:
    """The record-level reason a form needs (L8g, R170): one closed reason on a NOT_ACCEPTED naming no triple, here
    ``COMMIT_NOT_HELD``; none on every other form."""

    return ["COMMIT_NOT_HELD"] if outcome == "NOT_ACCEPTED" and "of" not in fields else []


def consultation(outcome: str, fields: dict, basis=(), reason=None) -> dict:
    return with_id(record("EXTERNAL_CONSULTATION", target=TRIPLE, outcome=outcome, fields=fields,
                          actor="machinery:dispatcher@" + "k" * 8, actor_class="MACHINERY", basis=list(basis),
                          reason=reason_of(outcome, fields) if reason is None else reason))


def imported(basis=()) -> dict:
    return with_id(record("EXTERNAL_ACCEPTANCE", target=TRIPLE, outcome="IMPORTED", basis=list(basis)))


class Forms(unittest.TestCase):
    def test_each_outcomes_form(self) -> None:
        for outcome, fields in FORMS.items():
            with self.subTest(outcome):
                self.assertEqual(record_violations(consultation(outcome, fields)), [])
        self.assertEqual(record_violations(consultation("NOT_ACCEPTED", {**READ, "of": OF})), [],
                         "NOT_ACCEPTED names the triple read when one was identified, with no reason (L8g)")
        self.assertEqual(record_violations(imported([{"mode": "record", "target": {"record": D}, "class": "EXACT"}])),
                         [])

    def test_each_mutation_is_refused(self) -> None:
        bad = {
            "ACCEPTED without of": ("ACCEPTED", READ),
            "ACCEPTED without head": ("ACCEPTED", {"ledger": D, "checkpoints": [], "of": OF, "repository": REPOSITORY}),
            "NOT_ACCEPTED without head": ("NOT_ACCEPTED", {"ledger": D, "checkpoints": [], "repository": REPOSITORY}),
            # L8g (R170): the repository required on both reading outcomes
            "ACCEPTED without repository": ("ACCEPTED", {**QUALIFIED, "of": OF}),
            "NOT_ACCEPTED without repository": ("NOT_ACCEPTED", QUALIFIED),
            "NOT_ACCEPTED naming a triple, without repository": ("NOT_ACCEPTED", {**QUALIFIED, "of": OF}),
            "FORK with a head": ("FORK", {"ledger": D, "checkpoints": [], "head": D}),
            "RETIRED with of": ("RETIRED", {"ledger": D, "checkpoints": [], "of": OF}),
            "UNQUALIFIED with a head": ("UNQUALIFIED", {**QUALIFIED}),
            "without ledger": ("FORK", {"checkpoints": []}),
            "without checkpoints": ("FORK", {"ledger": D}),
            "an extra member": ("FORK", {"ledger": D, "checkpoints": [], "state": "FORK"}),
            "a ledger id, not a digest": ("FORK", {"ledger": "demo", "checkpoints": []}),
            "an open of": ("ACCEPTED", {**READ, "of": {**OF, "note": "x"}}),
            "a checkpoint not a digest": ("FORK", {"ledger": D, "checkpoints": ["x"]}),
            "a head not a digest": ("NOT_ACCEPTED", {**READ, "head": "main"}),  # 8b's check, survivor (a)
        }
        # PG12-Q Q15-15 (L9g.2 account table Q11-Q15 §A4): each mutation's own message from
        # ``ssds.ledger.schema._consultation_problems`` / ``record_violations``, so an earlier member cannot stand in
        head_and_of = "a consultation of a qualified head names it, and an ACCEPTED one the triple read"
        repository = "a consultation of a qualified head names the repository it read (L8g)"
        unqualified = "only a consultation of a qualified head names a head or a triple read"
        message = {
            "ACCEPTED without of": head_and_of, "ACCEPTED without head": head_and_of,
            "NOT_ACCEPTED without head": head_and_of,
            "ACCEPTED without repository": repository, "NOT_ACCEPTED without repository": repository,
            "NOT_ACCEPTED naming a triple, without repository": repository,
            "FORK with a head": unqualified, "RETIRED with of": unqualified, "UNQUALIFIED with a head": unqualified,
            "without ledger": "missing kind fields ['ledger']",
            "without checkpoints": "missing kind fields ['checkpoints']",
            "an extra member": "unknown kind fields ['state']",
            "a ledger id, not a digest": "kind field ledger outside its grammar",
            "an open of": "kind field of outside its grammar",
            "a checkpoint not a digest": "kind field checkpoints outside its grammar",
            "a head not a digest": "kind field head outside its grammar",
        }
        self.assertEqual(set(message), set(bad))
        for name, (outcome, fields) in bad.items():
            with self.subTest(name):
                self.assertTrue(record_violations(consultation(outcome, fields)), name)
                self.assertIn(message[name], record_violations(consultation(outcome, fields)))
        # L8g (R170): a NOT_ACCEPTED naming no triple carries its one reason
        self.assertTrue(record_violations(consultation("NOT_ACCEPTED", READ, reason=[])),
                        "NOT_ACCEPTED without of and without a reason")
        self.assertIn("a NOT_ACCEPTED naming no triple carries its one reason (L8g)",  # PG12-Q Q15-15
                      record_violations(consultation("NOT_ACCEPTED", READ, reason=[])))
        self.assertIn("a consultation carries no basis", record_violations(consultation(
            "ACCEPTED", FORMS["ACCEPTED"], [{"mode": "validity", "target": {"unit": "lib", "rev": D}, "class": "EXACT"}])))

    def test_the_old_external_target_is_gone(self) -> None:
        for kind in ("EXTERNAL_ACCEPTANCE", "EXTERNAL_CONSULTATION"):
            rec = with_id(record(kind, target={"external": "some-body"}, outcome="IMPORTED" if "ACC" in kind[9:]
                                 else "FORK", fields={} if "ACC" in kind[9:] else {"ledger": D, "checkpoints": []}))
            self.assertTrue(record_violations(rec), kind)
            self.assertIn(f"target outside the {kind} target types ['triple']", record_violations(rec))  # Q15-16

    def test_an_import_has_no_fields(self) -> None:
        """8b's check, survivor (b): row 8b's "no fields"."""

        rec = with_id(record("EXTERNAL_ACCEPTANCE", target=TRIPLE, outcome="IMPORTED", fields={"legacy": ["x"]}))
        self.assertTrue(record_violations(rec))
        self.assertIn("unknown kind fields ['legacy']", record_violations(rec))  # PG12-Q Q15-17

    def test_an_import_carries_no_execution_basis(self) -> None:
        execution = {"mode": "execution", "target": {}, "class": "CONSUMER:REALIZATION"}
        self.assertIn("an import carries no execution basis", record_violations(imported([execution])))


class AtRead(test_ledger.LedgerFixture):
    """An admitted consultation outside its form halts authenticated reading at its position (F125); one inside reads."""

    raws = test_ledger.ChainVerification.raws
    resigned = test_ledger.ChainVerification.resigned
    body = PathsAtRead.body

    def test_an_open_form_halts_and_a_closed_one_reads(self) -> None:
        raws = self.raws()
        for name, rec, halts in (("open", consultation("FORK", {"ledger": D, "checkpoints": [], "x": 1}), True),
                                 ("closed", consultation("FORK", FORMS["FORK"]), False)):
            with self.subTest(name):
                chain = verify_chain("demo", [raws[0], self.resigned(raws[1], self.body(raws, [rec]))])
                self.assertEqual((chain.halt, chain.readable_through), ((1, 0) if halts else (None, 1)),
                                 chain.halt_reasons)


class RecordedTerms(object):
    """8b's check, Q4 (pre-existing since Phase F 9d-i): a realization whose recorded execution term is outside the
    tree grammar (a pin among them) is refused ``SCHEMA_RECORD`` by Admission, which raised while reading it before."""

    PIN = {"git": "https://example.org/r.git", "commit": "a" * 40, "path": "src/x.py"}

    def cases(self):
        from .test_phase_f_step4b import derive_state

        s = derive_state(self)
        unit = next(iter(s.view.structure.units))
        for term in (self.PIN, {"foo": 1}):
            pair = [[term, "sha256:" + "0" * 64]]
            yield {"units": [{"unit": unit, "rev": s.view.rev(unit), "terms": pair}]}
            yield {"reads": pair}
            yield {"widened": pair}

    def test_refused_not_raised(self) -> None:
        for execution in self.cases():
            with self.subTest(execution=sorted(execution)):
                self.assertIn("SCHEMA_RECORD", self.codes(self.realization(**execution)))


class RecordedTermsAtAdmission(RecordedTerms, Realizations):
    pass


class Gated(unittest.TestCase):
    """8b left both kinds outside ``_ACCEPTED`` (review of revision 52, B4); 8c-ii accepts them on the triple. F1
    refuses them on a real ledger throughout (GR13)."""

    def test_accepted_since_8c_ii_and_refused_at_the_boundary(self) -> None:
        from ssds.admission.engine import _ACCEPTED, _BOUNDARY_KINDS
        from ssds.admission.request import shadow_boundary

        for kind in ("EXTERNAL_ACCEPTANCE", "EXTERNAL_CONSULTATION"):
            self.assertEqual(_ACCEPTED[kind], {"triple"})
            self.assertNotIn(kind, _BOUNDARY_KINDS)
        request = {"binding": None, "claims": [], "base_position": 0, "base_commit": "c", "candidates": [],
                   "adopted_deltas": [], "objects": {}, "records": [consultation("FORK", FORMS["FORK"])]}
        self.assertIn("later phase", shadow_boundary(request) or "")


if __name__ == "__main__":
    unittest.main()
