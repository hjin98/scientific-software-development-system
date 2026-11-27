"""Phase G step 8d: a read-only consultation of another SSDS ledger (plan §3.7 8d; Manual §20.3; GR37-GR40;
SD-128).

Two scratch SSDS homes: a producer whose ``guide`` the consumer pins (git pin on the producer's baseline commit,
path ``guide.md``) as its ``EXTERNAL`` unit ``model``. The consumer's Dispatcher reads the producer's witness reports,
then its chain, qualifies its head under the producer's own witness model with no high-water mark, derives it, and
submits one consultation under its issue key. The producer's home and repository stay byte-identical. ``FORK``,
``ROLLBACK`` and ``RETIRED`` qualifications are Phase F's tested owner (``ledger.qualification``); here their mapping
to outcomes is driven through ``currentness``'s result. Since gate-lift L8g the producer's genesis declares the pin's
repository, which the Dispatcher's link check reads before deriving (R169), and each reading outcome records it.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
import unittest
from unittest import mock

from ssds.derivation import F, T, derive
from ssds.dispatcher.consult import WrongLedger, consult, consultation
from ssds.ledger.qualification import Qualification, lineage_witnesses
from ssds.ledger.read import read_chain, with_id

from . import test_admission_genesis, test_ledger
from ._fixtures import commit, record, sshsig
from ._scenario import attested, content
from .test_admission_requests import RequestFixture
from .test_phase_g_step8a import external
from .test_phase_g_step8c_ii import External


def snapshot(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and not p.is_symlink()}


#: The repository the consumer's pin names, which the producer's genesis declares (gate-lift plan L8g, test item 9):
#: since L8g a consultation reads a subject only through that link (R169).
PRODUCER_GIT = "file:///scratch/producer.git"


class ProducerMixin(object):
    """The producer ledger: a ``RequestFixture`` built inside a test, never collected as one (8d's check, N6). Its
    genesis declares ``REPOSITORIES``, ``PRODUCER_GIT`` unless a test names another list (L8g)."""

    REPOSITORIES: tuple[str, ...] | None = (PRODUCER_GIT,)

    def spec(self, **overrides):
        overrides.setdefault("repositories", self.REPOSITORIES)
        return super().spec(**overrides)

    def accept(self, subject: str = "guide", outcome: str = "PASS", supersedes=(), reason=()) -> str:
        from ssds.admission.request import request_message

        d = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees)
        s, scope, rev = d.s.subject_triple(subject)
        acceptance = record("ACCEPTANCE", target={"subject": s, "scope_id": scope, "rev": rev}, outcome=outcome,
                            basis=[content(s, rev)], actor=self.human(), supersedes=list(supersedes),
                            reason=list(reason))
        req = self.request(attested(acceptance), base_position=len(self.entries()) - 1, base_commit=self.head())
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        decision = self.admission.admit(req, self.head())
        self.assertIn(acceptance["id"], decision.admitted, decision)
        return acceptance["id"]

    def head(self) -> str:
        from ssds.admission.engine import Admission

        return Admission.expected_head(self.entries())


class Consultation(External):
    #: L8g's fixture hooks: the producer genesis's list (``None``: none declared) and the consumer pin's overrides
    PRODUCER_REPOSITORIES: tuple[str, ...] | None = (PRODUCER_GIT,)
    PIN: dict = {}

    def setUp(self) -> None:
        from ssds.cli import HomeAccess

        self.producer = type("Producer", (ProducerMixin, RequestFixture),
                             {"runTest": lambda self: None, "REPOSITORIES": self.PRODUCER_REPOSITORIES})()
        self.producer.setUp()
        self.addCleanup(self.producer.doCleanups)
        self.pin = {"git": PRODUCER_GIT, "commit": self.producer.baseline, "path": "guide.md", **self.PIN}
        self.MANIFEST = test_admission_genesis.MANIFEST + external(self.pin)
        super().setUp()
        self.access = HomeAccess(self.producer.home, "demo")
        self.expected = self.access.chain().entries[0].digest

    def reports(self, chain):
        return self.access.witness_reports(lineage_witnesses(chain))

    def run_consult(self, expected: str | None = None, read_chain=None, read_reports=None):
        local = self.state()
        kwargs = dict(expected=expected or self.expected, read_chain=read_chain or self.access.chain,
                      read_reports=read_reports or self.reports,
                      trees=self.producer.trees, recorded_at="2026-11-03T00:00:00Z",
                      governs={"mode": "LEGACY", "protocol": "7.2.1"})
        return consult(local, self.issuer, lambda signed: self.admission.admit(signed, self.baseline), "model",
                       **kwargs)

    def last(self) -> dict:
        d = self.state()
        (rid,) = [r for r in d.s.of_kind("EXTERNAL_CONSULTATION")][-1:]
        return d.s.record(rid)

    def producer_triple(self) -> dict:
        d = derive(self.access.chain(), self.producer.trees)
        s, scope, rev = d.s.subject_triple("guide")
        return {"subject": s, "scope_id": scope, "rev": rev}


class Reading(Consultation):
    def test_accepted_with_the_qualified_head_and_the_triple_read(self) -> None:
        self.producer.accept()
        before = snapshot(self.producer.root)
        decision = self.run_consult()
        self.assertEqual((decision.decision, decision.reasons, decision.refused), ("ACCEPT", (), ()), decision)
        rec = self.last()
        self.assertEqual(rec["outcome"], "ACCEPTED")
        chain = self.access.chain()
        self.assertEqual(rec["fields"]["head"], chain.entries[-1].digest)
        self.assertEqual(rec["fields"]["of"], self.producer_triple())
        self.assertEqual((rec["fields"]["repository"], rec["reason"]), (PRODUCER_GIT, []), "the link checked (L8g)")
        self.assertEqual(rec["fields"]["ledger"], self.expected)
        self.assertTrue(rec["fields"]["checkpoints"], "the file witness's checkpoints")
        self.assertLessEqual(set(rec["fields"]["checkpoints"]), {e.digest for e in chain.entries}, "this ledger's")
        self.assertEqual(snapshot(self.producer.root), before, "the producer's home and repository untouched")
        imported = self.importing(rec["id"])
        self.assertIn(imported["id"], self.as_human(imported).admitted, "the import it supports")
        self.assertEqual(self.state().valid("model"), T)

    def test_not_accepted_before_any_acceptance(self) -> None:
        self.run_consult()
        rec = self.last()
        self.assertEqual((rec["outcome"], rec["fields"]["of"]), ("NOT_ACCEPTED", self.producer_triple()))
        # GR37 and R159 kept (R171's T-G1): a declared repository's NOT_ACCEPTED names the triple read, no reason
        self.assertEqual((rec["fields"]["repository"], rec["reason"]), (PRODUCER_GIT, []))

    def test_superseded_by_its_author_is_not_accepted_and_supersedes(self) -> None:
        acceptance = self.producer.accept()
        self.run_consult()
        first = self.last()
        imported = self.importing(first["id"])
        self.as_human(imported)
        self.producer.accept(outcome="FAIL", supersedes=[acceptance])
        decision = self.run_consult()
        self.assertEqual(decision.reasons, (), decision)
        rec = self.last()
        self.assertEqual((rec["outcome"], rec["supersedes"]), ("NOT_ACCEPTED", [first["id"]]))
        self.assertEqual((self.state().current(imported["id"]), self.state().valid("model")), (F, F))

    def test_a_newer_accepted_revision_leaves_the_pinned_one_accepted(self) -> None:
        """SD-128: a newer revision accepted is not "no longer accepted"."""

        from ssds.admission.engine import Admission

        self.producer.accept()
        pinned = self.producer_triple()  # PG12-Q Q14 14.64: the pinned triple, captured before the newer revision
        (self.producer.product / "guide.md").write_text("# Guide\n\n## Introduction\n\nHello again.\n")
        newer = commit(self.producer.product, "a newer guide")
        Admission(self.producer.home, "demo", self.producer.trees, product=self.producer.product).absorb(
            self.producer.entries(), newer)
        self.producer.accept(reason=["newer"])
        self.run_consult()
        rec = self.last()
        self.assertEqual(rec["outcome"], "ACCEPTED")
        self.assertNotEqual(rec["fields"]["of"], self.producer_triple(), "the pinned, older triple")
        # PG12-Q Q14 14.64 (SD-128; L8h R175): equal to the pinned triple, and ``newer`` names the producer's newer one
        self.assertEqual(rec["fields"]["of"], pinned)
        self.assertEqual(rec["fields"]["newer"], self.producer_triple())


class Mapping(Consultation):
    def test_an_unreached_commit_or_unmatched_path_names_no_triple(self) -> None:
        from ssds.derivation import queries

        self.producer.accept()
        other = derive(self.access.chain(), self.producer.trees)
        head = other.s.n
        self.assertIsNone(queries.consulted(other, {**self.pin, "commit": "f" * 40}, head))
        self.assertIsNone(queries.consulted(other, {**self.pin, "path": "nowhere.md"}, head))
        self.assertEqual(queries.consulted(other, {**self.pin, "path": "src"}, head)["subject"], "code",
                         "a directory: every governed file under it")
        self.assertIsNone(queries.consulted(other, {"doi": "10.1/x", "variant": "v", "locator": "l"}, head))


class States(Consultation):
    def test_each_unqualified_state_maps_and_adverse_ones_supersede(self) -> None:
        self.producer.accept()
        self.run_consult()
        standing = [self.last()["id"]]
        for n, (state, outcome) in enumerate((("UNQUALIFIED", "UNQUALIFIED"), ("INTEGRITY_HALT", "UNQUALIFIED"),
                                              ("FORK", "FORK"), ("ROLLBACK", "ROLLBACK"), ("RETIRED", "RETIRED"))):
            with self.subTest(state), mock.patch("ssds.dispatcher.consult.currentness",
                                                 return_value=Qualification(state)):
                decision = self.run_consult()
                self.assertEqual(decision.reasons + tuple(c for _, cs in decision.refused for c in cs), (), decision)
                rec = self.last()
                self.assertEqual(rec["outcome"], outcome)
                self.assertNotIn("head", rec["fields"])
                self.assertNotIn("newer", rec["fields"])
                self.assertEqual(rec["supersedes"], standing if outcome != "UNQUALIFIED" else [])
                if outcome != "UNQUALIFIED":
                    standing = [rec["id"]]
                else:
                    standing = sorted([*standing, rec["id"]])

    def test_the_wrong_ledger_submits_nothing(self) -> None:
        before = len(self.entries())
        with self.assertRaises(WrongLedger):
            self.run_consult(expected="sha256:" + "0" * 64)
        self.assertEqual(len(self.entries()), before)


class Reads(Consultation):
    """8d's check, B1 and B3: an unreadable chain, a real rollback, and GR40's read order."""

    def test_an_unreadable_chain_records_unqualified_as_stated(self) -> None:
        from ssds.ledger.read import ChainRejected

        def unreadable():
            raise ChainRejected("position 3: invalid signature")

        decision = self.run_consult(read_chain=unreadable)
        self.assertEqual((decision.reasons, decision.refused), ((), ()), decision)
        rec = self.last()
        self.assertEqual((rec["outcome"], rec["fields"]), ("UNQUALIFIED", {"ledger": self.expected, "checkpoints": []}))

    def test_a_real_rollback_is_adverse(self) -> None:
        import dataclasses

        self.producer.accept()
        self.run_consult()
        first = self.last()["id"]
        self.producer.accept(reason=["second"])
        full = self.access.chain()
        rolled = lambda: dataclasses.replace(full, entries=full.entries[:-1])  # noqa: E731 - a replica behind its witnesses
        self.assertEqual(self.run_consult(read_chain=rolled).reasons, ())
        rec = self.last()
        self.assertEqual((rec["outcome"], rec["supersedes"]), ("ROLLBACK", [first]))

    def test_the_reports_are_read_before_the_chain(self) -> None:
        """A producer append between the first chain read and the reports reads as the producer's head, never as a
        rollback: the chain is read again after the reports."""

        self.producer.accept()

        def appending(chain):
            self.producer.accept(reason=["meanwhile"])
            return self.reports(chain)

        self.run_consult(read_reports=appending)
        self.assertEqual(self.last()["outcome"], "ACCEPTED")


class Equivalents(unittest.TestCase):
    """8d's check, B2: the two survivors claimed equivalent were not; each case pinned."""

    def test_a_superseded_acceptance_whose_superseder_is_revoked_is_not_accepted(self) -> None:
        from ssds.derivation import imported_status

        from ._scenario import Scenario, adjudication, challenge, judgment
        from .test_support import TWO, accept

        sc = Scenario(TWO, {"arch.md": "a1\n", "impl.md": "i1\n"})
        first = accept(sc, "arch")
        sc.admit(*attested(first))
        triple = sc.triple("arch")
        second = judgment("ACCEPTANCE", triple, "PASS", actor=first["actor"], basis=list(first["basis"]),
                          supersedes=[first["id"]])
        sc.admit(*attested(second))
        self.assertTrue(imported_status(sc.derive(), triple), "the superseder accepts it")
        c = challenge({"record": second["id"]})
        sc.admit(*attested(c, adjudication(c["id"], "UPHELD")))
        self.assertFalse(imported_status(sc.derive(), triple), "superseded, and its superseder revoked")

    def test_a_composite_and_its_member_on_one_file_name_no_triple(self) -> None:
        from ssds.derivation import consulted

        from ._scenario import Scenario

        nested = '''
    [[unit]]
    id = "outer"
    kind = "D3"
    role = "composite"
    scope = [{ path = "doc.md" }]
    [[unit]]
    id = "inner"
    kind = "D3"
    part_of = "outer"
    scope = [{ path = "doc.md" }]
'''
        sc = Scenario(nested, {"doc.md": "d\n"})
        d = sc.derive()
        self.assertEqual(sorted(u for u in ("outer", "inner") if d.s.view.regions.get(u)), ["inner", "outer"])
        pin = {"git": "file:///x.git", "commit": sc.head, "path": "doc.md"}
        self.assertIsNone(consulted(d, pin, d.s.n), "two subjects with that region: none named")



class Checkpoints(Consultation):
    def test_only_this_ledgers_checkpoints_are_recorded(self) -> None:
        """8d's check, N1: a witness's checkpoint of another ledger is not one this consultation used."""

        from ssds.ledger.qualification import Checkpoint

        self.producer.accept()
        foreign = Checkpoint("other", 1, "sha256:" + "e" * 64, "c" * 40, "ed25519:x", "0" * 128)
        chain = self.access.chain()
        key = chain.entries[-1].entry["host_key_id"]
        forged = Checkpoint("demo", 1, "sha256:" + "f" * 64, "c" * 40, key, "0" * 128)  # this ledger's, unsigned

        def with_extra(chain):
            reports, statements = self.reports(chain)
            return {w: [*(found or []), foreign, forged] for w, found in reports.items()}, statements

        self.run_consult(read_reports=with_extra)
        rec = self.last()
        self.assertEqual(rec["outcome"], "ACCEPTED")
        self.assertFalse({foreign.entry_digest, forged.entry_digest} & set(rec["fields"]["checkpoints"]))
        self.assertTrue(rec["fields"]["checkpoints"])


class MalformedEntries(test_ledger.LedgerFixture):
    """8d's re-check, R-B1 (pre-existing, at the reader): a malformed entry is refused ``ChainRejected``, which a
    consultation records ``UNQUALIFIED``, never another exception that would record nothing (or crash Admission on
    a corrupt copy of its own chain)."""

    raws = test_ledger.ChainVerification.raws
    resigned = test_ledger.ChainVerification.resigned

    def test_refused_not_raised(self) -> None:
        import json

        from ssds.ledger.read import ChainRejected, verify_chain

        raws = self.raws()
        body = json.loads(raws[1].files["entry.json"])
        for name, data in (("an unhashable host key", {**body, "host_key_id": []}),
                           ("another", {**body, "host_key_id": {}}),
                           ("deep nesting", b"[" * 200_000 + b"]" * 200_000),
                           ("an array", b"[1]")):
            with self.subTest(name), self.assertRaises(ChainRejected):
                verify_chain("demo", [raws[0], self.resigned(raws[1], data)])


class ReadFailures(Consultation):
    """8d's re-check: a failure of the reports read or of the second chain read records ``UNQUALIFIED`` too."""

    def test_each_read(self) -> None:
        from ssds.ledger.read import ChainRejected

        def failing_reports(chain):
            raise OSError("witness directory unreadable")

        calls = []

        def second_fails():
            calls.append(1)
            if len(calls) > 1:
                raise ChainRejected("position 2: invalid signature")
            return self.access.chain()

        for n, kwargs in enumerate(({"read_reports": failing_reports}, {"read_chain": second_fails})):
            with self.subTest(sorted(kwargs)):
                self.run_consult(**kwargs)
                self.assertEqual(self.last()["outcome"], "UNQUALIFIED")
