"""Phase G step 2a: the ``paths`` grammar (plan §3.1 2a; Manual §25.4; Phase F review 8230421 N3).

Expected values come from Manual §25.4 ("Paths are repository-contained, validated relative paths") and the plan's
2a row, which lists each refused form and sets the delegated limit; never from the code under test. The grammar
is a record grammar, so it refuses at admission (``SCHEMA_RECORD``) and halts authenticated reading (§10 D1 (2)).
"""

from __future__ import annotations

import json
import unittest

from ssds.ledger.read import record_violations, verify_chain, with_id
from ssds.ledger.schema import PATH_BYTES, is_path

from ._fixtures import entry, record
from . import test_ledger
from .test_admission_requests import RequestFixture

ACCEPTED = ["guide.md", "docs/guide.md", "a b/c d.txt", "données/étude.csv", "x" * PATH_BYTES, ".ssds/manifest.toml",
            "a..b", "...", "dir"]
REFUSED = {"empty": "", "absolute": "/etc/passwd", "parent component": "a/../b", "leading parent": "../a",
           "current component": "./a", "inner current component": "a/./b", "empty component": "a//b",
           "trailing slash": "a/", "backslash": "a\\b", "NUL": "a\x00b", "newline": "a\nb", "final newline": "a\n",
           "DEL": "a\x7fb", "C1 control": "a\x85b", "lone surrogate": "a\ud800b", "over the limit": "x" * (PATH_BYTES + 1),
           "over the limit in bytes": "é" * (PATH_BYTES // 2 + 1)}
DELTA = {"absorption": "sha256:" + "ab" * 32, "key": ["ssds.manifest", "kind"]}


def classification(paths: list) -> dict:
    return record("INTAKE_CLASSIFICATION", target={"paths": paths}, outcome="PROPOSED", fields={"kind": "DOC"})


def disposition(paths: list) -> dict:
    """A QUARANTINE, the one outcome whose ``paths`` have a meaning (plan GR24, step 4a)."""

    return record("INTAKE_DISPOSITION", target=DELTA, outcome="QUARANTINE", fields={"paths": paths})


class Grammar(unittest.TestCase):
    def test_each_form(self) -> None:
        self.assertEqual(PATH_BYTES, 4096, "PG 2a's limit, transcribed (PG12-Q Q12 row 2a-1)")
        for path in ACCEPTED:
            with self.subTest(accepted=path[:40]):
                self.assertTrue(is_path(path))
        for name, path in REFUSED.items():
            with self.subTest(refused=name):
                self.assertFalse(is_path(path))
        for value in (None, 7, ["a"], b"a"):
            with self.subTest(not_a_string=value):
                self.assertFalse(is_path(value))

    def test_both_sites_use_it(self) -> None:
        """A ``paths`` target and an ``INTAKE_DISPOSITION``'s ``paths`` field, the two sites 2a names."""

        for make in (classification, disposition):
            with self.subTest(make.__name__):
                self.assertEqual(record_violations(make(["a b/c.txt"])), [])
                self.assertTrue(record_violations(make(["a/../b"])))
                self.assertTrue(record_violations(make(["ok.md", "/abs"])))  # one bad path refuses the set


class AtAdmission(RequestFixture):
    def test_a_path_outside_the_grammar_is_a_schema_refusal(self) -> None:
        for make in (classification, disposition):
            for name, path in REFUSED.items():
                if name == "lone surrogate":  # not encodable as a request: canonical JSON refuses it first
                    continue
                with self.subTest(kind=make.__name__, refused=name):
                    rec = make([path])
                    refused = dict(self.admit(self.request([rec])).refused)
                    self.assertIn("SCHEMA_RECORD", refused[rec["id"]])

    def test_an_accepted_path_is_not_a_schema_refusal(self) -> None:
        for make in (classification, disposition):
            with self.subTest(make.__name__):
                rec = make(["a b/données.csv"])
                refused = dict(self.admit(self.request([rec])).refused)
                self.assertIn(rec["id"], refused)  # refused for another reason today (SCHEMA_UNSUPPORTED, REF_DELTA)
                self.assertNotIn("SCHEMA_RECORD", refused[rec["id"]])
                # PG12-Q Q12 row 2a-4: by step 2's order both end at the target check (an absent path; a delta
                # that never began), ``engine.classification_target_exists`` / the ``delta_began`` branch
                self.assertEqual(refused[rec["id"]], ("REF_TARGET",))


class AtRead(test_ledger.LedgerFixture):
    """An admitted record whose path is outside the grammar halts authenticated reading at its position, with no
    grandfathering (the F125 rule, applied to 2a)."""

    raws = test_ledger.ChainVerification.raws  # the helpers alone, not that class's tests
    resigned = test_ledger.ChainVerification.resigned

    def body(self, raws: list, records: list) -> dict:
        previous = json.loads(raws[1].files["entry.json"])["prev"]
        admitted = {"request_id": "sha256:" + "1" * 64, "decision": "ACCEPT", "reasons": [],
                    "base_commit": self.baseline, "admitted_commit": self.baseline, "adopted_deltas": [],
                    "integrates": None, "refused": []}
        return entry("demo", 1, previous, self.key, kind="ADMISSION", obs=self.baseline, admission=admitted,
                           records=records)

    def test_a_path_outside_the_grammar_halts(self) -> None:
        raws = self.raws()
        for make in (classification, disposition):
            for name in ("absolute", "parent component", "backslash", "newline"):
                with self.subTest(kind=make.__name__, refused=name):
                    body = self.body(raws, [with_id(make([REFUSED[name]]))])
                    chain = verify_chain("demo", [raws[0], self.resigned(raws[1], body)])
                    self.assertEqual((chain.halt, chain.readable_through), (1, 0), chain.halt_reasons)
                    reason = {"classification": "target outside the INTAKE_CLASSIFICATION target types",
                              "disposition": "kind field paths outside its grammar"}[make.__name__]
                    self.assertTrue(any(reason in p for p in chain.halt_reasons), chain.halt_reasons)

    def test_an_accepted_path_reads(self) -> None:
        raws = self.raws()
        for make in (classification, disposition):
            with self.subTest(make.__name__):
                body = self.body(raws, [with_id(make(["a b/données.csv"]))])
                self.assertIsNone(verify_chain("demo", [raws[0], self.resigned(raws[1], body)]).halt)


if __name__ == "__main__":
    unittest.main()
