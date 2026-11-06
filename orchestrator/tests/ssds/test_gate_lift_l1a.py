"""Gate-lift plan L1a: the closed forms of the fields L2 produces or reads (plan §4.1, "L1 detailed"; SD-145, SD-146).

D-C7-OBJECTS (Phase F reading F125; Phase G readings GR15, GR28) applied to:

* ``TASK_RESULT.fields.slots``, in E27's value form: a typed value, ``{"none": <reason>}`` with an optional
  ``because``, or ``{"ref": <content reference>}``. SD-145 closes the ``NONE`` reasons: a general slot takes
  ``NONE_FOUND``, ``NONE_MADE`` or ``NOT_APPLICABLE``; the three memory slots only ``PEM_UNAVAILABLE``, exactly. A
  ``none`` or ``ref`` object with any other member is refused, never read as a typed value. The content reference is
  catalogue §3.2's ``{store, digest, media_type, locator?}`` (reading R1). The memory slots are typed as S-10 item 7
  states, with R4's ``pem_basis`` identities and R5's entry-id grammar.
* ``REVIEW.memory_uncertainty {obligation, cause}`` on a passing review, ``cause`` one of S-10 item 1's reader causes
  (SD-146).
* An ``execution``-mode basis entry on a ``TASK_RESULT`` (B3), as GR15 refused it for the intake kinds.
* Genesis ``repositories`` (SD-146): optional; a non-empty list of unique exact locators within GR35's bounds.
* The contract's ``memory {bind?, terms?}`` and ``change_intent`` (R3, R5); policy ``pem_root`` and ``pem.match_cap``.

Each closed form is accepted; each open one is refused at its real owner (``record_violations`` and Admission's step
1 ``SCHEMA_RECORD``; the plan parser and lint; ``Policy.parse`` and the policy readers), and an admitted open form
halts authenticated reading. Expected values come from those texts, never from the code under test.
"""

from __future__ import annotations

import json
import unittest

from ssds.admission.checks import record_problems
from ssds.admission.genesis import prepare_genesis
from ssds.content.plan import ItemFailure, parse_item
from ssds.derivation.conformance import _filled
from ssds.derivation.state import Policy, policy_at
from ssds.ledger.read import verify_chain, with_id
from ssds.ledger.schema import record_violations

from . import test_ledger, test_lint
from ._fixtures import entry, record
from .test_admission_genesis import GenesisFixture

D = "sha256:" + "a" * 64
HOME = {"store": "HOME", "digest": D, "media_type": "text/markdown", "locator": "issues/12"}
LEDGER = {"store": "LEDGER", "digest": D, "media_type": "application/json"}
GENERAL = ("deviations", "unverified_assumptions", "claims", "findings", "null_envelope", "variant_search",
           "tension_search", "choices", "retention", "delegate_returns", "bidirectional", "o1_content",
           "revision_assessments", "audit_conclusion")  # catalogue §13.5's table, typed out from the text
MEMORY = ("pem_activation", "historical_applicability", "closeout_learning")  # S-10 item 7
REASONS = ("NONE_FOUND", "NONE_MADE", "NOT_APPLICABLE")  # SD-145
CAUSES = ("NO_ACCEPTED_PUBLICATION", "ABSENT", "UNPARSEABLE", "UNSUPPORTED_SCHEMA", "PARTIAL_COMPOSITION",
          "CONFLICTING_COMPOSITION")  # S-10 item 1

ACTIVATION = [{"occasion": "migration", "activates": True, "reason": HOME},
              {"occasion": "policy:tag_match", "activates": False, "reason": LEDGER}]  # C1 (SD-147) tightens R8
BASIS = {"accepted_project_state": "sha256:" + "b" * 64, "accepted_pem": "NONE_PROTOCOL_6.2_PRE_PEM",
         "candidate_overlay_semantic_candidate": "NONE"}
HAS = {"has": HOME, "pem_basis": BASIS,
       "dispositions": [{"id": "FF-001", "disposition": "APPLICABLE"}, {"id": "NT-012", "disposition": "NOT_APPLICABLE"},
                        {"id": "PC-100", "disposition": "REVIEW_REQUIRED"}]}
CLOSEOUT = {"answer": "UPDATE_PROPOSED", "reasoning": HOME, "proposal": LEDGER}
TYPED = {"pem_activation": ACTIVATION, "historical_applicability": HAS, "closeout_learning": CLOSEOUT}


def result(slots, basis=()) -> dict:
    return record("TASK_RESULT", target={"task": "t-1"}, outcome="COMPLETE", fields={"slots": slots}, basis=basis)


def slot_problems(slots) -> list[str]:
    return record_violations(result(slots))


def refused_at_step_one(rec: dict) -> bool:
    """Admission's step 1 at the record level: the closed schema's code (catalogue §8.3; F125)."""

    return "SCHEMA_RECORD" in record_problems(rec, record_violations)


SLOTS_OUTSIDE = "kind field slots outside its grammar"


class TheSlotsAccepted(unittest.TestCase):
    def test_each_general_reason_on_each_general_slot_with_and_without_because(self) -> None:
        for slot in GENERAL:
            for reason in REASONS:
                for value in ({"none": reason}, {"none": reason, "because": HOME}, {"none": reason, "because": LEDGER}):
                    with self.subTest(slot=slot, value=value):
                        self.assertEqual(slot_problems({slot: value}), [])

    def test_a_content_reference_on_a_general_slot(self) -> None:
        for slot in GENERAL:
            for ref in (HOME, LEDGER, {"store": "REPO", "digest": D, "media_type": "text/plain"},
                        {"store": "RUNNER", "digest": D, "media_type": "application/json", "locator": "run/1"}):
                with self.subTest(slot=slot, ref=ref):
                    self.assertEqual(slot_problems({slot: {"ref": ref}}), [])

    def test_the_older_slots_typed_payloads_are_closed_by_l1b(self) -> None:
        # L1b (SD-153) closed them; an empty value is still read as unanswered (E27; the model's
        # unanswered_is_a_gap_not_none), and any other open value is refused. L3a's tests hold the closed forms.
        for value in ([], {}, None, ""):
            with self.subTest(value=value):
                self.assertEqual(slot_problems({"claims": value}), [])
        for value in ("text", 3, {"because": HOME}, {"anything": {"nested": [1, 2]}}, [{"claim": "c", "records": []}]):
            with self.subTest(value=value):
                self.assertEqual(slot_problems({"claims": value}), [SLOTS_OUTSIDE])

    def test_pem_unavailable_on_each_memory_slot(self) -> None:
        for slot in MEMORY:
            for value in ({"none": "PEM_UNAVAILABLE"}, {"none": "PEM_UNAVAILABLE", "because": HOME}):
                with self.subTest(slot=slot, value=value):
                    self.assertEqual(slot_problems({slot: value}), [])

    def test_the_memory_slots_typed_forms(self) -> None:
        self.assertEqual(slot_problems(TYPED), [])
        for value in ({**HAS, "widened_search": True}, {**HAS, "widened_search": False}, {**HAS, "dispositions": []}):
            with self.subTest(value=value):
                self.assertEqual(slot_problems({"historical_applicability": value}), [])
        for answer in ("NOT_MATERIAL", "NO_UPDATE"):
            with self.subTest(answer=answer):
                self.assertEqual(slot_problems({"closeout_learning": {"answer": answer, "reasoning": HOME}}), [])

    def test_every_slot_at_once_and_none_at_all(self) -> None:
        self.assertEqual(slot_problems({**{s: {"none": "NONE_FOUND"} for s in GENERAL}, **TYPED}), [])
        self.assertEqual(slot_problems({}), [])
        self.assertEqual(record_violations(record("TASK_RESULT", target={"task": "t-1"}, outcome="COMPLETE")), [])

    def test_an_empty_value_is_admitted_on_every_slot_and_read_as_unanswered(self) -> None:
        # E27 ("a missing, null or empty value is empty") and SD-145 ("An unanswered part stays empty"): an unanswered
        # slot, memory slots included, is admitted and is INCOMPLETE at conformance, never refused (L1a check, B1)
        for slot in sorted(set(GENERAL) | set(MEMORY)):
            for empty in (None, "", [], {}):
                with self.subTest(slot=slot, empty=empty):
                    self.assertEqual(slot_problems({slot: empty}), [])
                    self.assertFalse(_filled(slot, empty))


#: Refused slot maps, each with its reason; every one is outside ``slots``' grammar and is ``SCHEMA_RECORD``.
REFUSED_SLOTS = {
    "an unknown slot": {"x": 1},
    "a slot outside §13.5 spelled like one": {"Claims": {"none": "NONE_FOUND"}},
    "slots not an object": ["claims"],
    "a fixture's NO_DEVIATION": {"deviations": {"none": "NO_DEVIATION"}},
    "an empty reason": {"findings": {"none": ""}},
    "a lowercase reason": {"findings": {"none": "none_found"}},
    "a reason not a string": {"findings": {"none": 1}},
    "a null reason": {"findings": {"none": None}},
    "PEM_UNAVAILABLE on a general slot": {"findings": {"none": "PEM_UNAVAILABLE"}},
    "a general reason on a memory slot": {"closeout_learning": {"none": "NONE_FOUND"}},
    "NOT_APPLICABLE on a memory slot": {"pem_activation": {"none": "NOT_APPLICABLE"}},
    "a lowercase PEM_UNAVAILABLE": {"pem_activation": {"none": "pem_unavailable"}},
    "a padded PEM_UNAVAILABLE": {"pem_activation": {"none": "PEM_UNAVAILABLE "}},
    "a none with an extra member": {"findings": {"none": "NONE_FOUND", "x": 1}},
    "a none and a ref together": {"findings": {"none": "NONE_FOUND", "ref": HOME}},
    "a because without a none": {"findings": {"ref": HOME, "because": HOME}},
    "a free-string because": {"retention": {"none": "NOT_APPLICABLE", "because": "see notes"}},
    "a digest-only because": {"retention": {"none": "NOT_APPLICABLE", "because": {"digest": D}}},
    "a ref with an extra member": {"findings": {"ref": HOME, "x": 1}},
    "a free-string ref": {"claims": {"ref": "notes.md"}},
    "a digest-only ref": {"claims": {"ref": {"digest": D}}},
    "a ref to an unknown store": {"claims": {"ref": {"store": "WIKI", "digest": D, "media_type": "text/markdown"}}},
    "a ref with a member outside §3.2": {"claims": {"ref": {**LEDGER, "path": "x"}}},
    "a ref missing its media type": {"claims": {"ref": {"store": "HOME", "digest": D}}},
    "a ref with a short digest": {"claims": {"ref": {**LEDGER, "digest": "sha256:abc"}}},
    "a ref on a memory slot": {"historical_applicability": {"ref": HOME}},
    # pem_activation
    "an activation not a list": {"pem_activation": ACTIVATION[0]},
    "an activation missing its reason": {"pem_activation": [{"occasion": "migration", "activates": True}]},
    "an activation of the binding occasion, which no answer carries": {"pem_activation": [{**ACTIVATION[0], "occasion": "binding"}]},
    "an activation with an extra member": {"pem_activation": [{**ACTIVATION[0], "note": "x"}]},
    "an activation whose activates is a string": {"pem_activation": [{**ACTIVATION[0], "activates": "yes"}]},
    "an activation whose activates is an integer": {"pem_activation": [{**ACTIVATION[0], "activates": 1}]},
    "an activation with an empty occasion": {"pem_activation": [{**ACTIVATION[0], "occasion": ""}]},
    "an activation with an unknown occasion": {"pem_activation": [{**ACTIVATION[0], "occasion": "rework"}]},
    "an activation with an empty policy trigger": {"pem_activation": [{**ACTIVATION[0], "occasion": "policy:"}]},
    "an activation of a trigger policy cannot name (C1)": {"pem_activation": [{**ACTIVATION[0], "occasion": "policy:solver"}]},
    "an activation with a case-variant occasion": {"pem_activation": [{**ACTIVATION[0], "occasion": "Migration"}]},
    "an activation with a free-string reason": {"pem_activation": [{**ACTIVATION[0], "reason": "because"}]},
    # historical_applicability
    "a HAS missing its basis": {"historical_applicability": {k: v for k, v in HAS.items() if k != "pem_basis"}},
    "a HAS missing its reference": {"historical_applicability": {k: v for k, v in HAS.items() if k != "has"}},
    "a HAS missing its dispositions": {"historical_applicability": {k: v for k, v in HAS.items()
                                                                     if k != "dispositions"}},
    "a HAS with an extra member": {"historical_applicability": {**HAS, "summary": "x"}},
    "a HAS with a free-string reference": {"historical_applicability": {**HAS, "has": "has.md"}},
    "a basis with an alias member": {"historical_applicability": {**HAS, "pem_basis": {**BASIS, "accepted_base": "x"}}},
    "a basis missing its overlay": {"historical_applicability": {
        **HAS, "pem_basis": {k: v for k, v in BASIS.items() if k != "candidate_overlay_semantic_candidate"}}},
    "a basis with an empty identity": {"historical_applicability": {**HAS, "pem_basis": {**BASIS, "accepted_pem": ""}}},
    "a basis identity not a string": {"historical_applicability": {**HAS, "pem_basis": {**BASIS, "accepted_pem": None}}},
    "a disposition id of two digits": {"historical_applicability": {
        **HAS, "dispositions": [{"id": "FF-01", "disposition": "APPLICABLE"}]}},
    "a disposition id of four digits": {"historical_applicability": {
        **HAS, "dispositions": [{"id": "FF-0001", "disposition": "APPLICABLE"}]}},
    "a disposition id of an unknown family": {"historical_applicability": {
        **HAS, "dispositions": [{"id": "XX-001", "disposition": "APPLICABLE"}]}},
    "a disposition id in lower case": {"historical_applicability": {
        **HAS, "dispositions": [{"id": "ff-001", "disposition": "APPLICABLE"}]}},
    "a disposition id with a trailing newline": {"historical_applicability": {
        **HAS, "dispositions": [{"id": "FF-001\n", "disposition": "APPLICABLE"}]}},
    "an unknown disposition": {"historical_applicability": {
        **HAS, "dispositions": [{"id": "FF-001", "disposition": "MAYBE"}]}},
    "a disposition with its reason": {"historical_applicability": {
        **HAS, "dispositions": [{"id": "FF-001", "disposition": "APPLICABLE", "reason": "x"}]}},
    "dispositions not a list": {"historical_applicability": {**HAS, "dispositions": {"FF-001": "APPLICABLE"}}},
    "widened_search not a boolean": {"historical_applicability": {**HAS, "widened_search": "yes"}},
    # closeout_learning
    "an unknown closeout answer": {"closeout_learning": {"answer": "MAYBE", "reasoning": HOME}},
    "an update proposed without its proposal": {"closeout_learning": {"answer": "UPDATE_PROPOSED", "reasoning": HOME}},
    "a proposal on NO_UPDATE": {"closeout_learning": {"answer": "NO_UPDATE", "reasoning": HOME, "proposal": HOME}},
    "a proposal on NOT_MATERIAL": {"closeout_learning": {"answer": "NOT_MATERIAL", "reasoning": HOME, "proposal": HOME}},
    "a closeout missing its reasoning": {"closeout_learning": {"answer": "NO_UPDATE"}},
    "a closeout with a free-string reasoning": {"closeout_learning": {"answer": "NO_UPDATE", "reasoning": "x"}},
    "a closeout with a free-string proposal": {"closeout_learning": {**CLOSEOUT, "proposal": "x"}},
    "a closeout with an extra member": {"closeout_learning": {**CLOSEOUT, "note": "x"}},
}


class TheSlotsRefused(unittest.TestCase):
    def test_each_open_form_is_refused_at_its_owner(self) -> None:
        for name, slots in REFUSED_SLOTS.items():
            with self.subTest(name):
                rec = result(slots)
                self.assertIn(SLOTS_OUTSIDE, record_violations(rec))
                self.assertTrue(refused_at_step_one(rec))

    def test_a_refused_slot_beside_valid_ones_is_still_refused(self) -> None:
        self.assertIn(SLOTS_OUTSIDE, slot_problems({**TYPED, "claims": [], "findings": {"none": "NO_DEVIATION"}}))

    def test_an_execution_basis_on_a_task_result(self) -> None:
        # B3: the execution mode is a realization's recorded execution basis (catalogue §4.1); a task result has none
        execution = {"mode": "execution", "target": {}, "class": "CONSUMER:REALIZATION"}
        rec = result({}, basis=[execution])
        self.assertIn("a task result carries no execution basis", record_violations(rec))
        self.assertTrue(refused_at_step_one(rec))
        content = {"mode": "content", "target": {"unit": "doc", "rev": D}, "class": "EXACT"}
        self.assertEqual(record_violations(result({}, basis=[content])), [])


def review(outcome: str = "PASS", **fields) -> dict:
    return record("REVIEW", target={"subject": "doc", "scope_id": D, "rev": D}, outcome=outcome, fields=fields)


class TheMemoryUncertainty(unittest.TestCase):
    def test_each_cause_on_a_passing_review(self) -> None:
        for cause in CAUSES:
            with self.subTest(cause):
                self.assertEqual(record_violations(review(memory_uncertainty={"obligation": "o-1", "cause": cause})), [])
        self.assertEqual(record_violations(review()), [], "optional")
        self.assertEqual(record_violations(review("NO_PASS")), [])

    def test_each_open_form_is_refused(self) -> None:
        good = {"obligation": "o-1", "cause": "ABSENT"}
        cases = {
            "on a NO_PASS": review("NO_PASS", memory_uncertainty=good),
            "an extra member": review(memory_uncertainty={**good, "note": "x"}),
            "missing its cause": review(memory_uncertainty={"obligation": "o-1"}),
            "missing its obligation": review(memory_uncertainty={"cause": "ABSENT"}),
            "an unknown cause": review(memory_uncertainty={**good, "cause": "UNREADABLE"}),
            "a lowercase cause": review(memory_uncertainty={**good, "cause": "absent"}),
            "an obligation outside the token grammar": review(memory_uncertainty={**good, "obligation": "o 1"}),
            "an empty obligation": review(memory_uncertainty={**good, "obligation": ""}),
            "not an object": review(memory_uncertainty="ABSENT"),
            "null": review(memory_uncertainty=None),
            "an unknown REVIEW field": review(memory={"x": 1}),
        }
        for name, rec in cases.items():
            with self.subTest(name):
                self.assertTrue(record_violations(rec))
                self.assertTrue(refused_at_step_one(rec))


def genesis(**extra) -> dict:
    fields = {"project": "demo-project", "ledger_id": "demo", "location": {}, "trust_roots": {}, "witnesses": {},
              "structure": {}, "modes": {}, "baseline_commit": "c" * 40, "deployment_class": "LOCAL_TRUST",
              "manifest_path": ".ssds/manifest.toml", "policy_path": ".ssds/policy.toml", "approval": {}, **extra}
    return record("GENESIS", target=None, fields=fields)


class TheGenesisRepositories(unittest.TestCase):
    def test_absent_and_the_accepted_lists(self) -> None:
        self.assertEqual(record_violations(genesis()), [])
        for repositories in (["https://github.com/hjin98/scientific-software-development-system"],
                             ["hjin98/scientific-software-development-system"],
                             ["git@github.com:hjin98/a.git", "https://example.org/a"],
                             ["https://example.org/a", "https://example.org/a/", "HTTPS://EXAMPLE.ORG/a"],  # exact
                             ["x" * 512]):
            with self.subTest(repositories=repositories):
                self.assertEqual(record_violations(genesis(repositories=repositories)), [])

    def test_each_open_form_is_refused(self) -> None:
        cases = {
            "an empty list (absent is the one spelling of none declared)": [],
            "a repeated locator": ["https://example.org/a", "https://example.org/a"],
            "an empty locator": [""],
            "an over-long locator": ["x" * 513],
            "a control character": ["https://example.org/a\n"],
            "a C1 control character": ["https://example.org/\x85a"],
            "URL user information": ["https://user:token@example.org/a"],
            "URL user information without a password": ["ssh://git@example.org/a"],
            "not a list": "https://example.org/a",
            "a non-string locator": [1],
            "null": None,
        }
        for name, repositories in cases.items():
            with self.subTest(name):
                rec = genesis(repositories=repositories)
                self.assertIn("kind field repositories outside its grammar", record_violations(rec))


class TheGenesisRepositoriesPrepared(GenesisFixture):
    """Admission's genesis path carries the declared list exactly, and leaves the field out when none is declared."""

    def test_prepared_with_absent_and_refused(self) -> None:
        plain = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(plain.valid, plain.problems)
        self.assertNotIn("repositories", plain.genesis["fields"])
        declared = prepare_genesis(self.spec(ledger_id="demo-two", repositories=("https://example.org/a/",)),
                                   self.home, self.trees)
        self.assertTrue(declared.valid, declared.problems)
        self.assertEqual(declared.genesis["fields"]["repositories"], ["https://example.org/a/"])
        for name, repositories in (("empty", ()), ("user information", ("https://u:p@example.org/a",))):
            with self.subTest(name):
                refused = prepare_genesis(self.spec(ledger_id=f"demo-{name.split()[0]}", repositories=repositories),
                                          self.home, self.trees)
                self.assertFalse(refused.valid)
                self.assertTrue(any("repositories" in p for p in refused.problems), refused.problems)


class TheGenesisRepositoriesScanned(unittest.TestCase):
    """A locator that passes the grammar but carries a credential is refused when the signed genesis is admitted, by
    the secret scan GR35 runs over pins (genesis_violations), which prepare_genesis leaves to that step."""

    def test_a_credential_in_a_locator(self) -> None:
        from ssds.admission.genesis import genesis_violations

        secret = ["https://example.org/a?private_token=ghp_" + "A" * 36]
        self.assertEqual(record_violations(genesis(repositories=secret)), [], "the grammar admits it")
        self.assertIn("SECRET_DETECTED in a repository locator", genesis_violations(genesis(repositories=secret)))
        self.assertNotIn("SECRET_DETECTED in a repository locator",
                         genesis_violations(genesis(repositories=["https://example.org/a"])))


class AtRead(test_ledger.LedgerFixture):
    """An admitted record holding an open slot payload or an open ``memory_uncertainty`` halts authenticated reading
    at its position, with no grandfathering (the F125 rule, as for 2a's paths and 6a's modes); a closed one reads."""

    raws = test_ledger.ChainVerification.raws
    resigned = test_ledger.ChainVerification.resigned

    def body(self, raws: list, records: list) -> dict:
        previous = json.loads(raws[1].files["entry.json"])["prev"]
        admitted = {"request_id": "sha256:" + "1" * 64, "decision": "ACCEPT", "reasons": [],
                    "base_commit": self.baseline, "admitted_commit": self.baseline, "adopted_deltas": [],
                    "integrates": None, "refused": []}
        return entry("demo", 1, previous, self.key, kind="ADMISSION", obs=self.baseline, admission=admitted,
                     records=records)

    def check(self, rec: dict, halts: bool, reason: str) -> None:
        if not hasattr(self, "_raws"):
            self._raws = self.raws()  # one genesis per ledger: each case re-signs entry 1 over the same chain
        raws = self._raws
        chain = verify_chain("demo", [raws[0], self.resigned(raws[1], self.body(raws, [with_id(rec)]))])
        self.assertEqual((chain.halt, chain.readable_through), ((1, 0) if halts else (None, 1)), chain.halt_reasons)
        if halts:
            self.assertTrue(any(reason in p for p in chain.halt_reasons), chain.halt_reasons)

    def test_an_open_slot_payload_halts_and_a_closed_one_reads(self) -> None:
        for name, slots, halts in (("an open none", {"deviations": {"none": "NO_DEVIATION"}}, True),
                                   ("an open ref", {"claims": {"ref": "notes.md"}}, True),
                                   ("an open memory slot", {"closeout_learning": {"answer": "NO_UPDATE"}}, True),
                                   ("closed", {"deviations": {"none": "NONE_MADE"}, **TYPED}, False)):
            with self.subTest(name):
                self.check(result(slots), halts, SLOTS_OUTSIDE)

    def test_an_open_memory_uncertainty_halts_and_a_closed_one_reads(self) -> None:
        for name, value, halts in (("open", {"obligation": "o-1", "cause": "ABSENT", "note": "x"}, True),
                                   ("closed", {"obligation": "o-1", "cause": "ABSENT"}, False)):
            with self.subTest(name):
                self.check(review(memory_uncertainty=value), halts, "kind field memory_uncertainty outside its grammar")


# -- the contract (R3, R5) ---------------------------------------------------------------------------------------


def contract_item(extra_contract: str):
    return parse_item(test_lint.item_block(extra_contract=extra_contract).encode("utf-8"))


ACCEPTED_CONTRACTS = {
    'memory = { bind = ["PEM"] }': (("PEM",), (), ()),
    'memory = { bind = ["FF-001", "SP-002", "DS-003", "PC-004", "NT-005"] }':
        (("FF-001", "SP-002", "DS-003", "PC-004", "NT-005"), (), ()),
    'memory = { terms = ["solver", "adaptive step"] }': ((), ("solver", "adaptive step"), ()),
    'memory = { bind = ["PEM"], terms = ["solver"] }': (("PEM",), ("solver",), ()),
    'change_intent = ["rework", "replacement", "consolidation", "optimization", "scaling", "migration", "revert", '
    '"restoration"]': ((), (), ("rework", "replacement", "consolidation", "optimization", "scaling", "migration",
                                "revert", "restoration")),
    'memory = { bind = ["FF-001"] }\nchange_intent = ["revert"]': (("FF-001",), (), ("revert",)),
    "": ((), (), ()),
}
REFUSED_CONTRACTS = {
    "an empty memory": "memory = {}",
    "memory not a table": 'memory = "PEM"',
    "an unknown memory key": 'memory = { bind = ["PEM"], note = "x" }',
    "an empty bind": "memory = { bind = [] }",
    "a bind mixing PEM and ids": 'memory = { bind = ["PEM", "FF-001"] }',
    "a bind with PEM twice": 'memory = { bind = ["PEM", "PEM"] }',
    "a repeated id": 'memory = { bind = ["FF-001", "FF-001"] }',
    "an id of two digits": 'memory = { bind = ["FF-01"] }',
    "an id of four digits": 'memory = { bind = ["FF-0001"] }',
    "an id of an unknown family": 'memory = { bind = ["XX-001"] }',
    "a lowercase pem": 'memory = { bind = ["pem"] }',
    "a bind not a list": 'memory = { bind = "PEM" }',
    "a non-string id": "memory = { bind = [1] }",
    "empty terms": "memory = { terms = [] }",
    "an empty term": 'memory = { terms = [""] }',
    "a repeated term": 'memory = { terms = ["solver", "solver"] }',
    "a non-string term": "memory = { terms = [1] }",
    "an empty change_intent": "change_intent = []",
    "an unknown intent": 'change_intent = ["refactor"]',
    "a capitalized intent": 'change_intent = ["Rework"]',
    "a repeated intent": 'change_intent = ["revert", "revert"]',
    "change_intent not a list": 'change_intent = "revert"',
}


class TheContract(unittest.TestCase):
    def test_each_closed_form_parses(self) -> None:
        for text, (bind, terms, intent) in ACCEPTED_CONTRACTS.items():
            with self.subTest(text):
                item = contract_item(text)
                self.assertNotIsInstance(item, ItemFailure, item)
                self.assertEqual((item.contract.memory_bind, item.contract.memory_terms, item.contract.change_intent),
                                 (bind, terms, intent))

    def test_each_open_form_is_a_grammar_failure(self) -> None:
        for name, text in REFUSED_CONTRACTS.items():
            with self.subTest(name):
                item = contract_item(text)
                self.assertIsInstance(item, ItemFailure)
                self.assertEqual(item.reason, "GRAMMAR", item.detail)

    def test_a_plan_revision_with_an_open_memory_fails_closed_at_lint(self) -> None:
        # the reader: lint reports the item's parse failure, so the item has no contract to accept or dispatch
        for name in ("a bind mixing PEM and ids", "an empty memory", "an unknown intent"):
            with self.subTest(name):
                codes = test_lint.codes(test_lint.item_block(extra_contract=REFUSED_CONTRACTS[name]))
                self.assertIn("PARSE", codes)
                d = test_lint.scenario(test_lint.item_block(extra_contract=REFUSED_CONTRACTS[name])).derive()
                self.assertIsInstance(d.s.plans.items["plan.work.item"][1].parsed, ItemFailure)
        self.assertEqual(test_lint.findings(test_lint.item_block(extra_contract='memory = { bind = ["FF-001"] }\n'
                                                                                'change_intent = ["revert"]')), set(),
                         "lint checks the grammar only: whether FF-001 exists is plan acceptance's judgment")

    def test_a_memory_change_is_classified_by_the_s10_rule(self) -> None:
        # L1a's reading R11 (any memory or intent change R2) is replaced at L2b by S-10 item 7's rule (Manual §13.4,
        # A10 §7 #18): a terms change is R2, an added intent R1, a removed binding R2. The full cases are in
        # test_gate_lift_l2b.TheAmendmentRule.
        amended = test_lint.Tightening.amended  # its fixture only; it reads nothing from its instance
        base = test_lint.item_block(extra_contract='memory = { bind = ["PEM"] }')
        self.assertEqual(amended(None, base, base), "R1")  # type: ignore[arg-type]
        for after, expected in (('memory = { bind = ["PEM"], terms = ["x"] }', "R2"),
                                ('memory = { bind = ["PEM"] }\nchange_intent = ["revert"]', "R1"), ("", "R2")):
            with self.subTest(after):
                after_block = test_lint.item_block(extra_contract=after)
                self.assertEqual(amended(None, base, after_block), expected)  # type: ignore[arg-type]


# -- policy (R2; SD-146) -------------------------------------------------------------------------------------------

ROOT = '[pem_root]\nsubject = "pem"\nroot = "pem.root"\npartitions = ["pem.families", "pem.notices"]\n'


class ThePolicy(unittest.TestCase):
    def test_the_closed_tables(self) -> None:
        policy = Policy.parse(("schema = 1\n" + ROOT + "[pem]\nmatch_cap = 5\n").encode())
        self.assertEqual(policy.pem_root, {"subject": "pem", "root": "pem.root",
                                           "partitions": ("pem.families", "pem.notices")})
        self.assertEqual(policy.match_cap, 5)
        empty = Policy.parse(b'schema = 1\n[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = []\n')
        self.assertEqual(empty.pem_root["partitions"], ())
        plain = Policy.parse(b"schema = 1\n")
        self.assertIsNone(plain.pem_root, "absent: L2's default reading (R2), nothing built here")
        self.assertEqual(plain.match_cap, 10, "the default cap")
        self.assertEqual(Policy.parse(b"schema = 1\n[pem]\n").match_cap, 10)
        self.assertEqual(Policy.parse(None).match_cap, 10)

    def test_each_open_form_is_refused(self) -> None:
        cases = {
            "a pem_root missing its partitions": '[pem_root]\nsubject = "pem"\nroot = "pem"\n',
            "a pem_root missing its subject": '[pem_root]\nroot = "pem"\npartitions = []\n',
            "a pem_root missing its root": '[pem_root]\nsubject = "pem"\npartitions = []\n',
            "a pem_root with an extra key": ROOT + 'path = "PROJECT-ENGINEERING-MEMORY.md"\n',
            "a subject outside the unit grammar": '[pem_root]\nsubject = "Pem Root"\nroot = "pem"\npartitions = []\n',
            "a root not a string": '[pem_root]\nsubject = "pem"\nroot = 1\npartitions = []\n',
            "partitions a string": '[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = "pem"\n',
            "partitions a table": '[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = { a = "pem" }\n',
            "a partition outside the unit grammar": '[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = ["a b"]\n',
            "a repeated partition": '[pem_root]\nsubject = "pem"\nroot = "pem"\npartitions = ["pem.a", "pem.a"]\n',
            "pem_root not a table": 'pem_root = "pem"\n',
            "a cap of zero": "[pem]\nmatch_cap = 0\n",
            "a negative cap": "[pem]\nmatch_cap = -1\n",
            "a boolean cap": "[pem]\nmatch_cap = true\n",
            "a string cap": '[pem]\nmatch_cap = "10"\n',
            "a float cap": "[pem]\nmatch_cap = 10.0\n",
            "an unknown pem key": "[pem]\nmatch_cap = 3\nwiden = true\n",
            "pem not a table": "pem = 3\n",
        }
        for name, text in cases.items():
            with self.subTest(name):
                with self.assertRaises(ValueError):
                    Policy.parse(("schema = 1\n" + text).encode())

    def test_an_adopted_policy_with_an_open_pem_root_fails_closed_at_its_readers(self) -> None:
        open_root = "schema = 1\n" + ROOT + 'note = "x"\n'
        d = test_lint.scenario(test_lint.item_block(), policy=open_root, designated=False).derive()
        self.assertIsNone(policy_at(d.s.h, d.s.n), "the shared reader's safe side: no policy")
        with self.assertRaises(ValueError):
            d.s.policy  # noqa: B018 - the state's own reader refuses it
        closed = test_lint.scenario(test_lint.item_block(), policy="schema = 1\n" + ROOT).derive()
        self.assertIsNotNone(policy_at(closed.s.h, closed.s.n))
        self.assertEqual(closed.s.policy.pem_root["root"], "pem.root")


# -- conformance's _filled (§13.5; E27 closed by SD-145) -----------------------------------------------------------


class Filled(unittest.TestCase):
    def test_the_closed_forms_are_filled(self) -> None:
        for slot, value in ([("findings", {"none": r}) for r in REASONS]
                            + [("retention", {"none": "NOT_APPLICABLE", "because": HOME}), ("claims", {"ref": HOME}),
                               ("claims", [{"claim": {"store": "HOME", "digest": "sha256:" + "c" * 64, "media_type": "text/markdown"}, "records": []}])]
                            + [(s, {"none": "PEM_UNAVAILABLE"}) for s in MEMORY] + list(TYPED.items())):
            with self.subTest(slot=slot, value=value):
                self.assertTrue(_filled(slot, value))

    def test_pem_unavailable_by_exact_equality(self) -> None:
        for reason in ("PEM_UNAVAILABLE ", "pem_unavailable", "Pem_Unavailable", "PEM_UNAVAILABLE\n", "PEM-UNAVAILABLE"):
            with self.subTest(reason=reason):
                self.assertFalse(_filled("pem_activation", {"none": reason}))
        self.assertTrue(_filled("pem_activation", {"none": "PEM_UNAVAILABLE"}))
        self.assertFalse(_filled("findings", {"none": "PEM_UNAVAILABLE"}), "a general slot never takes it")

    def test_the_open_forms_and_the_empties_are_not_filled(self) -> None:
        for slot, value in (("findings", {"none": "NO_DEVIATION"}), ("findings", {"none": "BOGUS", "x": 1}),
                            ("findings", {"ref": HOME, "x": 1}), ("findings", {"none": "none_found"}),
                            ("claims", {"ref": "notes.md"}), ("claims", {"ref": {"digest": D}}),
                            ("retention", {"none": "NOT_APPLICABLE", "because": "see notes"}),
                            ("closeout_learning", {"none": "NONE_FOUND"}), ("historical_applicability", {"ref": HOME}),
                            ("closeout_learning", {"answer": "UPDATE_PROPOSED", "reasoning": HOME}),
                            ("pem_activation", []), ("claims", None), ("claims", ""), ("claims", []),
                            ("claims", {}), ("unknown_slot", [1])):
            with self.subTest(slot=slot, value=value):
                self.assertFalse(_filled(slot, value))


if __name__ == "__main__":
    unittest.main()
