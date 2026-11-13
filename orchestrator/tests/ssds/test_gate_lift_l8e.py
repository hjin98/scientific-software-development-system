"""Gate-lift plan L8e: L1c's closed forms (plan §4.10, "L8e detailed", revisions 138-141; readings R150-R160; C36,
stakeholder record item 118, SD-187).

L8e builds formats only, each gated until its consumer, with an explicit gate at each layer:

* a new kind or target stays outside ``_ACCEPTED`` and ``gated`` refuses it ``SCHEMA_UNSUPPORTED``; on a kind whose
  step-2 reader indexes the target (a reconstruction proposal's ``units``, a classification's ``paths``), the target
  is refused ``SCHEMA_UNSUPPORTED`` per record before that reader runs, never a crash;
* ``INTAKE_OFFER``, by name only, is excluded from never-lost salvage; every other never-lost record, a human's
  ``GATE_DECISION REJECT`` and ``ANALYZER_OUTPUT`` included, is salvaged as today (R25, L3, Manual §8.3 step 6);
* each new member on a shape Admission already accepts carries a member guard, a per-record step-2
  ``SCHEMA_UNSUPPORTED`` refusal, so a never-lost carrier in a rejected request is never salvaged, through the
  F1-composed Admission too;
* the unit ``MODE_TRANSITION`` form is refused at ``admit_lifecycle``;
* F1 is unchanged: it refuses kinds outside its frozen ``_BOUNDARY_KINDS``, and passes a boundary kind carrying a new
  member, which Admission refuses.

Each closed form is accepted and each open one refused at its owner (``record_violations``, Admission's step 1
``SCHEMA_RECORD``, ``Policy.parse``, ``admit_lifecycle``), and an admitted open form halts authenticated reading. The
gate tests make the new form schema-valid first, then check which layer refuses it and whether it is retained.
Expected values come from the plan's readings and the texts they cite, never from the code under test.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any

from ssds.admission import engine
from ssds.admission.checks import record_problems
from ssds.admission.engine import Admission, _BOUNDARY_KINDS, _shape, shadow_boundary, target_type
from ssds.admission.request import BoundaryRefused, EntryInvalid
from ssds.derivation import derive
from ssds.derivation.state import Policy, policy_at
from ssds.ledger.read import LIFECYCLE_TIER, read_chain, verify_chain, with_id
from ssds.ledger.schema import record_violations

from . import test_gate_lift_l3c as l3c
from . import test_ledger, test_lint
from . import test_phase_g_step6 as step6
from . import test_phase_g_step8c_ii as step8c
from ._fixtures import entry, record, sshsig
from .test_admission_requests import RequestFixture
from .test_phase_g_step8b import FORMS, OF, TRIPLE

D = "sha256:" + "a" * 64
D2 = "sha256:" + "b" * 64
COMMIT, BASE = "c" * 40, "d" * 40
LOCATOR = "https://example.org/demo.git"
SECRET_LOCATOR = "https://example.org/a?private_token=ghp_" + "A" * 36  # L1a's credential form (GR35)
DISPATCHER = "machinery:dispatcher@" + "k" * 8
EXECUTION = {"mode": "execution", "target": {}, "class": "CONSUMER:REALIZATION"}
ABSORPTION_BASIS = {"mode": "identity", "target": {"absorption": D}, "class": "EXACT"}
LEGACY = {"mode": "LEGACY", "protocol": "7.2.1"}
UNGOVERNED = {"mode": "UNGOVERNED"}
NATIVE = {"mode": "NATIVE", "ruleset": "ssds-rules/1"}
UNCLASSIFIED = {"mode": "UNCLASSIFIED"}


def offer(actor_class="HUMAN", provenance=None, **kw) -> dict:
    """An ``INTAKE_OFFER`` (R151): a human's with its locator by default."""

    actor = {"HUMAN": "human:SHA256:test", "MACHINERY": DISPATCHER, "AGENT": "agent:t-1/1",
             "ADMISSION": "admission:k"}[actor_class]
    rec = record("INTAKE_OFFER", target={"commit": COMMIT, "base": BASE}, actor=actor, actor_class=actor_class, **kw)
    if provenance is None:
        provenance = {"locator": LOCATOR} if actor_class == "HUMAN" else {"task": "t-1"}
    return with_id({**rec, "provenance": provenance or None})


def problems(rec: dict) -> list[str]:
    return record_violations(with_id(rec))


def at_step_one(rec: dict) -> bool:
    """Admission's step 1 at the record level: the closed schema's ``SCHEMA_RECORD`` (catalogue §8.3; F125)."""

    return "SCHEMA_RECORD" in record_problems(with_id(rec), record_violations)


# -- R150, the matchers ------------------------------------------------------------------------------------------


class TheMatchers(unittest.TestCase):
    """R150: ``_shape`` and ``target_type`` match by key subset in order; ``{absorption}`` after ``delta``, ``{offer}``
    added; ``INTAKE_OFFER``'s ``{commit, base}`` has no ``_shape`` entry until L8l."""

    def test_the_shapes(self) -> None:
        """R150: ``engine._shape`` by key subset, in order: ``{absorption}`` after ``delta``, ``{offer}``
        added, and no ``_shape`` entry for ``{commit, base}`` until L8l (N7)."""

        for target, shape in (({"absorption": D}, "absorption"), ({"absorption": D, "key": ["a", "b"]}, "delta"),
                              ({"offer": D}, "offer"), ({"commit": COMMIT, "base": BASE}, None),
                              ({"digest": D}, "content_ref"), ({"paths": ["a"]}, "paths")):
            with self.subTest(target=target):
                self.assertEqual(_shape(target), shape)

    def test_the_intake_target_types(self) -> None:
        """R150: ``target_type`` likewise, ``{absorption}`` after ``delta`` and ``{offer}`` added."""

        for target, kind in (({"absorption": D}, {"absorption"}), ({"absorption": D, "key": ["a", "b"]}, {"delta"}),
                             ({"offer": D}, {"offer"}), ({"digest": D}, {"content_ref"}),
                             ({"paths": ["a"]}, {"paths"})):
            with self.subTest(target=target):
                self.assertEqual(target_type({"target": target}), kind)


# -- R151, INTAKE_OFFER ------------------------------------------------------------------------------------------


class TheOfferAccepted(unittest.TestCase):
    def test_the_dispatchers_form_and_the_humans(self) -> None:
        """R151: the Dispatcher's (R0, ``MACHINERY``) with ``task``; a human's (R3) with ``locator``; no outcome."""

        self.assertEqual(record_violations(offer("MACHINERY", {"task": "t-1"})), [])
        self.assertEqual(record_violations(offer("HUMAN", {"locator": LOCATOR})), [])
        self.assertEqual(record_violations(offer("HUMAN", {"locator": "git@example.org:demo.git"})), [])


class TheOfferRefused(unittest.TestCase):
    def test_each_open_form(self) -> None:
        """R151's per-kind clause and the kind's grammar; each is step 1's ``SCHEMA_RECORD``."""

        long = "https://example.org/" + "a" * 500
        cases = {
            "an agent's, with a task": offer("AGENT", {"task": "t-1"}),
            "an agent's, with a locator": offer("AGENT", {"locator": LOCATOR}),
            "Admission's": offer("ADMISSION", {"task": "t-1"}),
            "task on a human record": offer("HUMAN", {"task": "t-1"}),
            "locator on a machinery record": offer("MACHINERY", {"locator": LOCATOR}),
            "both on a human record": offer("HUMAN", {"task": "t-1", "locator": LOCATOR}),
            "both on a machinery record": offer("MACHINERY", {"task": "t-1", "locator": LOCATOR}),
            "neither, a human's": offer("HUMAN", {}),
            "neither, the Dispatcher's": offer("MACHINERY", {}),
            "a locator with a control character": offer("HUMAN", {"locator": LOCATOR + "\n"}),
            "a locator with user information": offer("HUMAN", {"locator": "https://user:pw@example.org/demo.git"}),
            "an over-long locator": offer("HUMAN", {"locator": long + "a" * (513 - len(long))}),
            "an empty locator": offer("HUMAN", {"locator": ""}),
            "a task outside the token grammar": offer("MACHINERY", {"task": "t 1"}),
            "an outcome": offer("HUMAN", outcome="PROPOSED"),
            "an execution basis": offer("HUMAN", basis=[EXECUTION]),
            "the offer's own target as {offer, base}": with_id({**offer(), "target": {"offer": D, "base": BASE}}),
        }
        for name, rec in cases.items():
            with self.subTest(name):
                self.assertTrue(record_violations(rec), name)
                self.assertTrue(at_step_one(rec))
        self.assertIn("an intake record carries no execution basis", record_violations(cases["an execution basis"]),
                      "R151: schema.py's INTAKE_ refusal of an execution basis covers the kind")

    def test_either_member_on_another_kind(self) -> None:
        """R151: on every kind but ``INTAKE_OFFER`` both members are refused."""

        for kind, target, outcome, fields in (("FINDING", {"units": ["guide"]}, None, {"materiality": "ROUTINE"}),
                                              ("TASK_RESULT", {"task": "t-1"}, "COMPLETE", {}),
                                              ("INTAKE_CLASSIFICATION", {"paths": ["a"]}, "PROPOSED", {"kind": "D3"})):
            for member in ({"task": "t-1"}, {"locator": LOCATOR}):
                with self.subTest(kind=kind, member=member):
                    rec = record(kind, target=target, outcome=outcome, fields=fields)
                    self.assertEqual(record_violations(rec), [], "the fixture")
                    self.assertIn("only an INTAKE_OFFER carries a task or a locator in its provenance",
                                  problems({**rec, "provenance": member}))

    def test_a_credential_in_the_locator_is_the_scans_not_the_schemas(self) -> None:
        """R151 (revision 140; Codex B3.1): ``record_problems`` scans the whole record, provenance included."""

        rec = offer("HUMAN", {"locator": SECRET_LOCATOR})
        self.assertEqual(record_violations(rec), [], "the grammar admits it")
        self.assertEqual(record_problems(rec, record_violations), ["SECRET_DETECTED"])
        self.assertEqual(record_problems(offer("HUMAN", {"locator": LOCATOR}), record_violations), [])


# -- R152, TASK_RESULT.offers ------------------------------------------------------------------------------------


def task_result(**fields) -> dict:
    return record("TASK_RESULT", target={"task": "t-1"}, outcome="COMPLETE", fields=fields)


class TheOffers(unittest.TestCase):
    def test_accepted(self) -> None:
        """R152: optional; a non-empty list of unique digests; absent names none (R9)."""

        self.assertEqual(record_violations(task_result()), [])
        self.assertEqual(record_violations(task_result(offers=[D])), [])
        self.assertEqual(record_violations(task_result(offers=[D, D2])), [])

    def test_refused(self) -> None:
        """R152: ``[]``, a repeat and a non-digest are outside ``offers``' grammar."""

        for name, value in (("empty", []), ("a repeat", [D, D]), ("a non-digest", ["sha256:x"]), ("a string", D),
                            ("a commit", [COMMIT])):
            with self.subTest(name):
                self.assertIn("kind field offers outside its grammar", record_violations(task_result(offers=value)))


# -- R153, the {offer} targets -------------------------------------------------------------------------------------


def classification(target) -> dict:
    return record("INTAKE_CLASSIFICATION", target=target, outcome="PROPOSED", fields={"kind": "D3"})


def disposition(target, outcome="REJECT", **fields) -> dict:
    return record("INTAKE_DISPOSITION", target=target, outcome=outcome, fields=fields)


class TheOfferTargets(unittest.TestCase):
    def test_on_both_intake_kinds(self) -> None:
        """R153: ``{offer: is_digest}`` on ``INTAKE_CLASSIFICATION`` and ``INTAKE_DISPOSITION``; the outcome
        restriction is L8l's ``REF_OUTCOME``, not the schema's, so every disposition outcome parses."""

        self.assertEqual(record_violations(classification({"offer": D})), [])
        for outcome in ("ABSORB", "RECONCILE", "SPLIT", "ARCHIVE", "RETAIN_AS_EVIDENCE", "MARK_GENERATED", "REJECT",
                        "DISPOSABLE"):
            with self.subTest(outcome=outcome):
                self.assertEqual(record_violations(disposition({"offer": D}, outcome)), [])

    def test_refused(self) -> None:
        """R153: ``{offer}`` takes exactly a digest; an extra member or a non-digest is refused."""

        for name, target in (("an extra member", {"offer": D, "base": BASE}), ("a non-digest", {"offer": COMMIT})):
            for build in (classification, disposition):
                with self.subTest(name, kind=build.__name__):
                    self.assertTrue(record_violations(build(target)))

    def test_a_quarantine_without_paths_is_the_paths_rule(self) -> None:
        """R153's disclosure (same-family N6): a ``QUARANTINE`` of an offer without paths is ``SCHEMA_RECORD`` first,
        from GR24's existing paths rule, before L8l's ``REF_OUTCOME`` can see it."""

        self.assertIn("a QUARANTINE names paths, and no other disposition does",
                      record_violations(disposition({"offer": D}, "QUARANTINE")))


# -- R154, REVIEW.offer_acceptance -------------------------------------------------------------------------------


def review(target, outcome="PASS", **fields) -> dict:
    frame = {"transformation": target["transformation"]} if "transformation" in target else "ADMITTED"
    return record("REVIEW", target=target, outcome=outcome, frame=frame, fields=fields)


X = {"transformation": D}
INTEGRATED = {"integrated": "ITEM", "of": "t-1", "at": D, "changes": [D]}


class TheOfferAcceptance(unittest.TestCase):
    def test_on_a_pass_of_a_transformation(self) -> None:
        """R154: optional; a non-empty, unique list of paths; only on a PASS of a transformation."""

        self.assertEqual(record_violations(review(X)), [])
        self.assertEqual(record_violations(review(X, offer_acceptance=["docs/a b.md", "src/ü.py"])), [])

    def test_refused(self) -> None:
        """R154: confined to a PASS of a transformation; ``[]``, a repeat and a bad path refused."""

        confined = "only a passing review of a transformation records an offer acceptance"
        for name, rec, why in (
                ("on a NO_PASS", review(X, "NO_PASS", offer_acceptance=["a"]), confined),
                ("on a triple", review(TRIPLE, offer_acceptance=["a"]), confined),
                ("on an integrated target", review(INTEGRATED, offer_acceptance=["a"]), confined),
                ("empty", review(X, offer_acceptance=[]), "kind field offer_acceptance outside its grammar"),
                ("a repeat", review(X, offer_acceptance=["a", "a"]), "kind field offer_acceptance outside its grammar"),
                ("a bad path", review(X, offer_acceptance=["../a"]), "kind field offer_acceptance outside its grammar"),
                ("an absolute path", review(X, offer_acceptance=["/a"]),
                 "kind field offer_acceptance outside its grammar")):
            with self.subTest(name):
                self.assertIn(why, record_violations(rec))
        self.assertEqual(record_violations(review(TRIPLE)), [], "the fixture's triple review is valid")


# -- R155, the status form ---------------------------------------------------------------------------------------


def proposal(target, outcome="PROPOSED", **fields) -> dict:
    return record("RECONSTRUCTION_PROPOSAL", target=target, outcome=outcome, fields=fields)


UNITS = {"units": ["guide"]}


class TheStatusForm(unittest.TestCase):
    def test_accepted(self) -> None:
        """R155: a triple with ``status`` and ``PROPOSED``; the units form unchanged, without one."""

        for status in ("OPAQUE", "PARTIAL", "RECONSTRUCTED"):
            with self.subTest(status=status):
                self.assertEqual(record_violations(proposal(TRIPLE, status=status)), [])
        for outcome in ("PROPOSED", "PROVISIONAL", "UNKNOWN"):
            with self.subTest(outcome=outcome):
                self.assertEqual(record_violations(proposal(UNITS, outcome)), [])

    def test_refused(self) -> None:
        """R155: ``status`` on units, a triple without it, ``PROVISIONAL`` or ``UNKNOWN`` on a triple and
        an unknown status are each step 1's ``SCHEMA_RECORD``."""

        for name, rec in (("status on units", proposal(UNITS, status="PARTIAL")),
                          ("a triple without status", proposal(TRIPLE)),
                          ("PROVISIONAL on a triple", proposal(TRIPLE, "PROVISIONAL", status="PARTIAL")),
                          ("UNKNOWN on a triple", proposal(TRIPLE, "UNKNOWN", status="OPAQUE")),
                          ("an unknown status", proposal(TRIPLE, status="DONE")),
                          ("a lowercase status", proposal(TRIPLE, status="partial"))):
            with self.subTest(name):
                self.assertTrue(record_violations(rec))
                self.assertTrue(at_step_one(rec))


# -- R156, R158, R159: policy --------------------------------------------------------------------------------------


def parse(text: str) -> Policy:
    return Policy.parse(("schema = 1\n" + text).encode())


class ThePolicy(unittest.TestCase):
    def test_each_key_present_and_absent(self) -> None:
        """R156's ``[domains.<D>] cutover_holders``, R158's ``[identity] designated``, R159's ``[external]
        reconsult_after``; absent: no additional designation, A11's default, and no value (L8h's)."""

        policy = parse('[domains.D3]\ncutover_holders = ["human:SHA256:a", "human:SHA256:b"]\n'
                       '[identity]\ndesignated = ["human:SHA256:a"]\n[external]\nreconsult_after = 3\n')
        self.assertEqual(policy.get("D3", "cutover_holders"), ["human:SHA256:a", "human:SHA256:b"])
        self.assertEqual(policy.identity_designated, ("human:SHA256:a",))
        self.assertEqual(policy.reconsult_after, 3)
        self.assertEqual(parse("[external]\nreconsult_after = 1\n").reconsult_after, 1)
        plain = parse("")
        self.assertEqual(plain.get("D3", "cutover_holders", None), None)
        self.assertIsNone(plain.identity_designated, "absent: any authenticated human under the trust roots (A11)")
        self.assertIsNone(plain.reconsult_after)
        self.assertIsNone(parse("[identity]\n[external]\n").identity_designated)
        self.assertIsNone(Policy.parse(None).reconsult_after)

    def test_each_open_form_is_refused(self) -> None:
        """R156, R158, R159: unknown keys, a wrong type, an empty list, a repeated designation,
        ``reconsult_after`` 0 or ``true``, each raised by ``Policy.parse`` (``ValueError``)."""

        cases = {
            "an unknown top-level table": "[externals]\nreconsult_after = 3\n",
            "an unknown identity key": '[identity]\ndesignated = ["human:SHA256:a"]\nholders = ["human:SHA256:b"]\n',
            "an unknown external key": "[external]\nreconsult_after = 3\nwindow = 2\n",
            "an unknown domain key": '[domains.D3]\ncutover_holder = ["human:SHA256:a"]\n',
            "cutover_holders empty": "[domains.D3]\ncutover_holders = []\n",
            "cutover_holders a string": '[domains.D3]\ncutover_holders = "human:SHA256:a"\n',
            "cutover_holders naming an agent": '[domains.D3]\ncutover_holders = ["agent:t-1/1"]\n',
            "cutover_holders naming a class": '[domains.D3]\ncutover_holders = ["class:HUMAN"]\n',
            "cutover_holders not strings": "[domains.D3]\ncutover_holders = [1]\n",
            "designated empty": "[identity]\ndesignated = []\n",
            "designated a repeat": '[identity]\ndesignated = ["human:SHA256:a", "human:SHA256:a"]\n',
            "designated naming machinery": '[identity]\ndesignated = ["machinery:dispatcher@k"]\n',
            "designated a string": '[identity]\ndesignated = "human:SHA256:a"\n',
            "identity not a table": 'identity = "human:SHA256:a"\n',
            "reconsult_after 0": "[external]\nreconsult_after = 0\n",
            "reconsult_after true": "[external]\nreconsult_after = true\n",
            "reconsult_after negative": "[external]\nreconsult_after = -1\n",
            "reconsult_after a float": "[external]\nreconsult_after = 2.0\n",
            "reconsult_after a string": '[external]\nreconsult_after = "2"\n',
            "external not a table": "external = 3\n",
        }
        for name, text in cases.items():
            with self.subTest(name):
                with self.assertRaises(ValueError):
                    parse(text)

    def test_an_adopted_policy_holding_an_open_key_reads_as_none(self) -> None:
        """R156, R158, R159 with L1a's precedent: an adopted policy holding an open key reads as None at the shared
        reader's safe side, ``state.policy_at``; a closed one reads."""

        for text in ("[external]\nreconsult_after = 0\n", "[identity]\ndesignated = []\n",
                     "[domains.D3]\ncutover_holders = []\n"):
            with self.subTest(text):
                d = test_lint.scenario(test_lint.item_block(), policy="schema = 1\n" + text, designated=False).derive()
                self.assertIsNone(policy_at(d.s.h, d.s.n))
        closed = test_lint.scenario(test_lint.item_block(), policy="schema = 1\n[external]\nreconsult_after = 2\n"
                                    '[identity]\ndesignated = ["human:SHA256:a"]\n').derive()
        self.assertEqual(policy_at(closed.s.h, closed.s.n).reconsult_after, 2)


# -- R157, MODE_TRANSITION, LEGACY_RELEASE and B3 ---------------------------------------------------------------


def lifecycle(kind: str, **fields) -> dict:
    return record(kind, target=None, fields=fields)


class TheUnitFormSchema(unittest.TestCase):
    def test_accepted(self) -> None:
        """R157: ``{unit, from, to}`` between different non-NATIVE modes; the 6b subject form unchanged."""

        for a, b in ((UNGOVERNED, LEGACY), (LEGACY, UNGOVERNED), (UNCLASSIFIED, LEGACY), (LEGACY, UNCLASSIFIED),
                     (LEGACY, {"mode": "LEGACY", "protocol": "8.0"})):
            with self.subTest(a=a, b=b):
                self.assertEqual(record_violations(lifecycle("MODE_TRANSITION", unit="code", **{"from": a, "to": b})),
                                 [])
        for mode in (NATIVE, LEGACY, UNGOVERNED, UNCLASSIFIED):
            with self.subTest(mode=mode):
                self.assertEqual(record_violations(lifecycle("MODE_TRANSITION", subject="code", mode=mode)), [])

    def test_refused(self) -> None:
        """R157: a mix of forms, ``from == to`` and NATIVE on either side are ``SCHEMA_RECORD``."""

        cases = {
            "a mix of forms": {"subject": "code", "mode": LEGACY, "unit": "code"},
            "the subject with from and to": {"subject": "code", "from": UNGOVERNED, "to": LEGACY},
            "the unit with a mode": {"unit": "code", "mode": LEGACY},
            "the unit without to": {"unit": "code", "from": UNGOVERNED},
            "every member": {"subject": "code", "mode": LEGACY, "unit": "code", "from": UNGOVERNED, "to": LEGACY},
            "no member": {},
            "from == to": {"unit": "code", "from": LEGACY, "to": LEGACY},
            "NATIVE as from": {"unit": "code", "from": NATIVE, "to": LEGACY},
            "NATIVE as to": {"unit": "code", "from": UNGOVERNED, "to": NATIVE},
            "an open mode": {"unit": "code", "from": UNGOVERNED, "to": {"mode": "LEGACY"}},
            "a unit outside the grammar": {"unit": "Code", "from": UNGOVERNED, "to": LEGACY},
        }
        for name, fields in cases.items():
            with self.subTest(name):
                rec = lifecycle("MODE_TRANSITION", **fields)
                self.assertTrue(record_violations(rec))
                self.assertTrue(at_step_one(rec))


class TheLegacyReleaseAndB3(unittest.TestCase):
    def test_the_scope(self) -> None:
        """R157: ``scope`` is non-empty and unique (R3's and R9's precedent)."""

        self.assertEqual(record_violations(lifecycle("LEGACY_RELEASE", scope=["code"])), [])
        self.assertEqual(record_violations(lifecycle("LEGACY_RELEASE", scope=["code", "guide"])), [])
        for scope in ([], ["code", "code"], ["Code"]):
            with self.subTest(scope=scope):
                self.assertIn("kind field scope outside its grammar", record_violations(lifecycle("LEGACY_RELEASE",
                                                                                                 scope=scope)))

    def test_no_execution_basis_on_any_lifecycle_kind(self) -> None:
        """R157's B3: catalogue §4.1 confines the mode to a realization's execution part; every lifecycle kind, the 6b
        subject form included, refuses it, and a non-execution basis is not this refusal."""

        message = "a lifecycle record carries no execution basis"
        for kind in sorted(LIFECYCLE_TIER):
            with self.subTest(kind=kind):
                self.assertIn(message, record_violations(record(kind, target=None, basis=[EXECUTION])))
        subject_form = record("MODE_TRANSITION", target=None, fields={"subject": "code", "mode": LEGACY},
                              basis=[EXECUTION])
        self.assertEqual(record_violations(subject_form), [message])
        content = {"mode": "content", "target": {"unit": "code", "rev": D}, "class": "EXACT"}
        self.assertEqual(record_violations(record("MODE_TRANSITION", target=None, basis=[content],
                                                  fields={"subject": "code", "mode": LEGACY})), [])


# -- R158, the identities ----------------------------------------------------------------------------------------


class TheIdentities(unittest.TestCase):
    def test_accepted(self) -> None:
        """R158: ``REPOSITORY_IDENTITY`` non-empty; ``PROJECT_FORK`` with a list, or with ``[]`` (revision 139)."""

        self.assertEqual(record_violations(lifecycle("REPOSITORY_IDENTITY", repositories=[LOCATOR])), [])
        self.assertEqual(record_violations(lifecycle("PROJECT_FORK", project="p", repositories=[LOCATOR])), [])
        self.assertEqual(record_violations(lifecycle("PROJECT_FORK", project="p", repositories=[])), [])

    def test_refused(self) -> None:
        """R158: an absent list on either kind, ``[]`` on ``REPOSITORY_IDENTITY``, a repeat and a bad
        locator are refused."""

        cases = {
            "an absent list on REPOSITORY_IDENTITY": lifecycle("REPOSITORY_IDENTITY"),
            "an absent list on PROJECT_FORK": lifecycle("PROJECT_FORK", project="p"),
            "[] on REPOSITORY_IDENTITY": lifecycle("REPOSITORY_IDENTITY", repositories=[]),
            "a repeat on REPOSITORY_IDENTITY": lifecycle("REPOSITORY_IDENTITY", repositories=[LOCATOR, LOCATOR]),
            "a repeat on PROJECT_FORK": lifecycle("PROJECT_FORK", project="p", repositories=[LOCATOR, LOCATOR]),
            "a bad locator on REPOSITORY_IDENTITY": lifecycle("REPOSITORY_IDENTITY", repositories=[LOCATOR + "\n"]),
            "a bad locator on PROJECT_FORK": lifecycle("PROJECT_FORK", project="p",
                                                       repositories=["https://u:p@example.org/x"]),
            "a string on PROJECT_FORK": lifecycle("PROJECT_FORK", project="p", repositories=LOCATOR),
        }
        for name, rec in cases.items():
            with self.subTest(name):
                self.assertTrue(record_violations(rec))


# -- R159, the consultation --------------------------------------------------------------------------------------


def consultation(outcome: str, reason=(), **extra) -> dict:
    return record("EXTERNAL_CONSULTATION", target=TRIPLE, outcome=outcome, fields={**FORMS[outcome], **extra},
                  actor=DISPATCHER, actor_class="MACHINERY", reason=reason)


NOT_HELD = "COMMIT_NOT_HELD"
NEWER = {**OF, "rev": "sha256:" + "9" * 64}


def without_repository(rec: dict) -> dict:
    return with_id({**rec, "fields": {k: v for k, v in rec["fields"].items() if k != "repository"}})


class TheConsultation(unittest.TestCase):
    def test_accepted(self) -> None:
        """R159 as L8g requires it (R170, moved at L8g's test item 9): ``repository`` on ACCEPTED and NOT_ACCEPTED;
        exactly one closed reason on a NOT_ACCEPTED without ``of``, none on one naming ``of``; ``newer`` on
        ACCEPTED."""

        for outcome in ("ACCEPTED", "NOT_ACCEPTED"):
            for extra in ({}, {"repository": LOCATOR}):
                with self.subTest(outcome=outcome, extra=extra):
                    reason = [NOT_HELD] if outcome == "NOT_ACCEPTED" else []
                    self.assertEqual(record_violations(consultation(outcome, reason, **extra)), [])
        for reason in ("REPOSITORY_NOT_DECLARED", "COMMIT_NOT_HELD", "NO_SINGLE_SUBJECT"):
            with self.subTest(reason=reason):
                self.assertEqual(record_violations(consultation("NOT_ACCEPTED", [reason])), [])
                self.assertEqual(record_violations(consultation("NOT_ACCEPTED", [reason], repository=LOCATOR)), [])
        self.assertEqual(record_violations(consultation("NOT_ACCEPTED", of=OF)), [], "of named: no reason (GR37)")
        self.assertEqual(record_violations(consultation("ACCEPTED", newer=NEWER)), [])
        for outcome in ("FORK", "ROLLBACK", "RETIRED", "UNQUALIFIED"):
            with self.subTest(outcome=outcome):
                self.assertEqual(record_violations(consultation(outcome)), [], "as today")

    def test_refused(self) -> None:
        """R159: ``repository`` on the other four outcomes; an unknown reason, one on ACCEPTED or with
        ``of``, two reasons; ``newer`` elsewhere, equal to ``of`` or of another subject."""

        cases = {f"repository on {o}": consultation(o, repository=LOCATOR)
                 for o in ("FORK", "ROLLBACK", "RETIRED", "UNQUALIFIED")}
        cases.update({
            "a bad repository": consultation("ACCEPTED", repository="https://u:p@example.org/x"),
            "an unknown reason": consultation("NOT_ACCEPTED", ["again"]),
            "a report reason": consultation("NOT_ACCEPTED", ["DEFECT"]),
            "a reason on ACCEPTED": consultation("ACCEPTED", [NOT_HELD]),
            "a reason with of": consultation("NOT_ACCEPTED", [NOT_HELD], of=OF),
            "a reason on FORK": consultation("FORK", [NOT_HELD]),
            "two reasons": consultation("NOT_ACCEPTED", [NOT_HELD, "NO_SINGLE_SUBJECT"]),
            "the reason twice": consultation("NOT_ACCEPTED", [NOT_HELD, NOT_HELD]),
            "newer on NOT_ACCEPTED": consultation("NOT_ACCEPTED", newer=NEWER),
            "newer on a NOT_ACCEPTED naming of": consultation("NOT_ACCEPTED", of=OF, newer=NEWER),
            "newer on FORK": consultation("FORK", newer=NEWER),
            "newer equal to of": consultation("ACCEPTED", newer=OF),
            "newer of another subject": consultation("ACCEPTED", newer={**NEWER, "subject": "model"}),
            "newer not a triple": consultation("ACCEPTED", newer={"subject": "lib"}),
            # L8g (R170): required since the link is built
            "ACCEPTED without repository": without_repository(consultation("ACCEPTED")),
            "NOT_ACCEPTED without repository": without_repository(consultation("NOT_ACCEPTED", [NOT_HELD])),
            "NOT_ACCEPTED naming of, without repository": without_repository(consultation("NOT_ACCEPTED", of=OF)),
            "NOT_ACCEPTED without of and without a reason": consultation("NOT_ACCEPTED"),
        })
        for name, rec in cases.items():
            with self.subTest(name):
                self.assertTrue(record_violations(rec))
                self.assertTrue(at_step_one(rec))


# -- R160, {absorption} --------------------------------------------------------------------------------------------


class TheAbsorption(unittest.TestCase):
    def test_accepted(self) -> None:
        """R160: on ``INTAKE_DISPOSITION``, and as an ``identity`` basis type."""

        self.assertEqual(record_violations(disposition({"absorption": D})), [])
        self.assertEqual(record_violations(disposition({"absorption": D}, "ABSORB")), [])
        self.assertEqual(record_violations(record("FINDING", target={"units": ["guide"]}, basis=[ABSORPTION_BASIS],
                                                  fields={"materiality": "ROUTINE"})), [])

    def test_refused(self) -> None:
        """R160: ``{absorption, extra}``, an absorption on a classification, and ``{digest}`` on a
        disposition (``content_ref`` removed) are ``SCHEMA_RECORD``."""

        for name, rec in (("{absorption, extra}", disposition({"absorption": D, "extra": 1})),
                          ("a non-digest", disposition({"absorption": COMMIT})),
                          ("on INTAKE_CLASSIFICATION", classification({"absorption": D})),
                          ("{digest} on a disposition: content_ref removed", disposition({"digest": D}, "ABSORB")),
                          ("{absorption, extra} as an identity basis",
                           record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"},
                                  basis=[{**ABSORPTION_BASIS, "target": {"absorption": D, "extra": 1}}]))):
            with self.subTest(name):
                self.assertTrue(record_violations(rec))
                self.assertTrue(at_step_one(rec))
        self.assertEqual(record_violations(record("AVAILABILITY", target={"digest": D}, outcome="AVAILABLE")), [],
                         "AVAILABILITY keeps content_ref")


# -- the gates at the real Admission -----------------------------------------------------------------------------


class Ledger(RequestFixture):
    """A ``RequestFixture`` ledger (``guide`` NATIVE): human-signed requests, its replayed chain, F1's composition."""

    def human_request(self, records):
        from ssds.admission.request import request_message

        req = self.request(list(records), base_position=len(self.entries()) - 1)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return req

    def as_human(self, rec: dict) -> dict:
        return with_id({**rec, "actor": self.human(), "actor_class": "HUMAN"})

    def replayed(self) -> set[str]:
        return set(derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s.records)

    def f1(self) -> Admission:
        """The F1-composed Admission: the real shadow ledger's entry policy on a fixture ledger."""

        return Admission(self.home, "demo", self.trees, entry_policy=shadow_boundary)

    def triple(self, subject: str = "guide") -> dict:
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        subject, scope, rev = s.subject_triple(subject)
        return {"subject": subject, "scope_id": scope, "rev": rev}

    def kept(self, admission, records) -> tuple:
        """The decision, and which records are admitted and on the replayed chain."""

        decision = admission.admit(self.human_request(records), self.baseline)
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        self.assertIsNone(chain.halt)
        on = self.replayed()
        return decision, {r["id"] for r in records if r["id"] in decision.admitted}, {r["id"] for r in records
                                                                                    if r["id"] in on}


class TheTargetGates(Ledger):
    """L8e's gate before the readers (same-family B1(a)): a triple-target status record and an ``{offer}``
    classification are refused ``SCHEMA_UNSUPPORTED`` per record at the real Admission, with no crash; F1 refuses
    the kinds, outside its frozen set; the new disposition targets keep the delta-disposition special case."""

    def test_a_triple_status_record_and_an_offer_classification(self) -> None:
        """R155's triple, R153's ``{offer}`` and R160's ``{absorption}``, schema-valid, refused per record at the real
        Admission before any reader indexes them (no ``KeyError``), and neither admitted nor on the chain: the first
        three ``SCHEMA_UNSUPPORTED``; the ``{absorption}`` disposition, whose gate L8f lifted, by its own step-2 branch
        (R162): ``REF_TARGET``, since ``D`` is no foreign change of this ledger."""

        for name, rec, code in (
                ("a triple status record", self.as_human(proposal(self.triple(), status="PARTIAL")),
                 "SCHEMA_UNSUPPORTED"),
                ("an {offer} classification", self.as_human(classification({"offer": D})), "SCHEMA_UNSUPPORTED"),
                ("an {offer} disposition", self.as_human(disposition({"offer": D})), "SCHEMA_UNSUPPORTED"),
                ("an {absorption} disposition", self.as_human(disposition({"absorption": D})), "REF_TARGET")):
            with self.subTest(name):
                self.assertEqual(record_violations(rec), [], "schema-valid first")
                decision, admitted, on = self.kept(self.admission, [rec])
                self.assertEqual(decision.decision, "REJECT")
                self.assertEqual(dict(decision.refused).get(rec["id"]), (code,))
                self.assertEqual((admitted, on), (set(), set()))

    def test_the_old_forms_are_admitted_as_today(self) -> None:
        """R155 and R153: the units proposal and the path classification are admitted as today."""

        decision, admitted, _ = self.kept(self.admission, [self.as_human(proposal({"units": ["guide.intro"]}))])
        self.assertEqual((decision.decision, len(admitted)), ("ACCEPT", 1), decision)
        rec = self.as_human(classification({"paths": ["guide.md"]}))
        decision, admitted, _ = self.kept(self.admission, [rec])
        self.assertEqual((decision.decision, admitted), ("ACCEPT", {rec["id"]}), decision)

    def test_f1_refuses_the_new_kinds_and_the_new_dispositions(self) -> None:
        """R151, R153, R155, R157, R158, R160 and item 1: F1 refuses kinds outside ``_BOUNDARY_KINDS``, asserted for
        the new kinds; its delta-disposition
        special case is kept."""

        for kind in ("INTAKE_OFFER", "REPOSITORY_IDENTITY", "RECONSTRUCTION_PROPOSAL", "INTAKE_CLASSIFICATION",
                     "PROJECT_FORK", "MODE_TRANSITION"):
            with self.subTest(kind=kind):
                self.assertNotIn(kind, _BOUNDARY_KINDS)
        for rec in (self.as_human(offer()), self.as_human(proposal(self.triple(), status="OPAQUE")),
                    self.as_human(classification({"offer": D}))):
            with self.subTest(kind=rec["kind"]):
                self.assertIn("later phase", shadow_boundary(self.human_request([rec])))
                with self.assertRaises(BoundaryRefused):
                    self.f1().admit(self.human_request([rec]), self.baseline)
        for target in ({"offer": D}, {"absorption": D}):
            for outcome in ("ABSORB", "REJECT"):
                with self.subTest(target=target, outcome=outcome):
                    self.assertIn("beyond SD-69",
                                  shadow_boundary(self.human_request([self.as_human(disposition(target, outcome))])))


class TheSalvageExclusion(Ledger):
    """L8e (same-family B1(c); revision 141): ``INTAKE_OFFER`` is excluded from salvage by name; other never-lost
    records outside ``_ACCEPTED`` stay salvaged (R25, L3, Manual §8.3 step 6)."""

    def gate_reject(self) -> dict:
        return self.as_human(record("GATE_DECISION", target={"gate": "g", "subject": self.triple(), "core": D},
                                    outcome="REJECT", fields={"adequacy": "ADEQUATE", "qualification": "UNQUALIFIED"}))

    def finding(self) -> dict:
        return self.as_human(record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"}))

    def test_a_humans_offer_in_a_rejected_request_is_not_salvaged(self) -> None:
        """R151 with L8e's salvage exclusion: a human's schema-valid offer, outside ``_ACCEPTED``, is
        refused ``SCHEMA_UNSUPPORTED`` and never salvaged."""

        rec = self.as_human(offer())
        self.assertEqual(record_violations(rec), [], "schema-valid first")
        decision, admitted, on = self.kept(self.admission, [rec])
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)))
        self.assertEqual(dict(decision.refused).get(rec["id"]), ("SCHEMA_UNSUPPORTED",))
        self.assertEqual((admitted, on), (set(), set()))

    def test_an_offer_beside_a_finding_leaves_only_the_finding(self) -> None:
        """R151 and revision 141's probe: an offer beside a never-lost ``FINDING`` leaves only the finding."""

        rec, report = self.as_human(offer()), self.finding()
        decision, admitted, on = self.kept(self.admission, [rec, report])
        self.assertEqual(decision.decision, "REJECT")
        self.assertEqual((admitted, on), ({report["id"]}, {report["id"]}))

    def test_a_humans_gate_reject_in_a_rejected_request_is_still_salvaged(self) -> None:
        """R151, revision 141's regression: a ``GATE_DECISION REJECT``, outside ``_ACCEPTED``, never-lost by its adverse
        outcome, in a request refused ``SCHEMA_UNSUPPORTED``, is still admitted."""

        rec = self.gate_reject()
        decision, admitted, on = self.kept(self.admission, [rec])
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)))
        self.assertEqual((admitted, on), ({rec["id"]}, {rec["id"]}))

    def test_a_humans_analyzer_output_stays_as_it_is(self) -> None:
        """R151 (L8e's salvage exclusion is by name): the same pre-existing artefact for an ``ANALYZER_OUTPUT``
        (outcome-less, outside ``_ACCEPTED``) is left as it is, routed to its code owner and disclosed at L10: still
        salvaged."""

        rec = self.as_human(record("ANALYZER_OUTPUT", target={"analyzer": "x", "inputs": []}, fields={"output": D}))
        decision, admitted, on = self.kept(self.admission, [rec])
        self.assertEqual(decision.decision, "REJECT")
        self.assertEqual((admitted, on), ({rec["id"]}, {rec["id"]}))

    def test_a_credential_in_a_humans_locator_is_secret_detected_at_admission(self) -> None:
        """R151 (revision 140; Codex B3.1): refused ``SECRET_DETECTED`` by ``record_problems``' scan at Admission."""

        rec = self.as_human(offer("HUMAN", {"locator": SECRET_LOCATOR}))
        decision, admitted, _ = self.kept(self.admission, [rec])
        self.assertEqual(dict(decision.refused).get(rec["id"]), ("SECRET_DETECTED",), "the scan's, not the schema's")
        self.assertEqual(admitted, set())


class TheSalvageOfAnIntakeJudgment(RequestFixture):
    """The exclusion is by name, not by the intake class: on a real foreign change's delta (Phase G step 4a's fixture),
    a human's adverse ``INTAKE_DISPOSITION`` beside the human's offer, in a request rejected ``SCHEMA_UNSUPPORTED``,
    is still salvaged, and the offer is not."""

    def setUp(self) -> None:
        from ._fixtures import commit
        from .test_admission_requests import finding

        super().setUp()
        manifest = self.product / ".ssds" / "manifest.toml"
        manifest.write_text(manifest.read_text().replace('kind = "D3"', 'kind = "D2"', 1))
        self.observed = commit(self.product, "a foreign change to the manifest")
        self.real = Admission(self.home, "demo", self.trees, product=self.product)
        self.submit([with_id({**finding(), "actor": self.human()})])
        s = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s
        absorption, _ = s.current_delta(("guide", "kind"))
        self.target = {"absorption": absorption, "key": ["guide", "kind"]}

    def submit(self, records):
        from ssds.admission.request import request_message

        req = self.request(records, base_position=len(self.entries()) - 1, base_commit=self.observed)
        req["binding"] = {"human": {"actor": self.human(), "signature": sshsig(self.private, request_message(req))}}
        return self.real.admit(req, self.observed)

    def test_an_adverse_disposition_beside_an_offer(self) -> None:
        """R151 (revision 141): ``INTAKE_OFFER`` by name; a human's ``REJECT`` of a delta stays never-lost and is
        salvaged from the rejected request (R25, Manual §8.3 step 6)."""

        reject = with_id({**disposition(self.target), "actor": self.human()})
        rec = with_id({**offer(), "actor": self.human()})
        decision = self.submit([reject, rec])
        self.assertEqual((decision.decision, decision.reasons), ("REJECT", ("SCHEMA_UNSUPPORTED",)))
        self.assertEqual(decision.admitted, (reject["id"],))
        self.assertEqual(dict(decision.refused).get(rec["id"]), ("SCHEMA_UNSUPPORTED",))
        records = derive(read_chain(self.home.ledger_repository("demo"), "demo"), self.trees).s.records
        self.assertIn(reject["id"], records)
        self.assertNotIn(rec["id"], records)


class TheMemberGuards(Ledger):
    """L8e's member guards (revision 140; both re-checks' B1): a per-record step-2 ``SCHEMA_UNSUPPORTED``, so a
    never-lost carrier (a human's ``FINDING`` and ``REVIEW NO_PASS``, each with an ``{absorption}`` identity basis) in a
    rejected request is absent from ``admitted`` and from the replayed chain, through the F1-composed Admission too;
    F1 passes it, since it checks the kind only."""

    def carriers(self, basis, n: int = 0) -> dict:
        """The two never-lost carriers; ``n`` varies their ``recorded_at``, so each composition submits its own."""

        made = {"FINDING": record("FINDING", target={"units": ["guide"]}, fields={"materiality": "ROUTINE"},
                                  basis=basis),
                "REVIEW NO_PASS": record("REVIEW", target=self.triple(), outcome="NO_PASS", basis=basis)}
        return {name: self.as_human({**rec, "recorded_at": f"2026-10-19T00:00:0{n}Z"}) for name, rec in made.items()}

    def test_the_old_form_carriers_are_admitted(self) -> None:
        """R160's control: the carriers without an ``{absorption}`` basis are admitted, plain and F1."""

        for n, composition in enumerate(("plain", "F1")):
            for name, rec in self.carriers([], n).items():
                with self.subTest(composition=composition, carrier=name):
                    admission = self.admission if composition == "plain" else self.f1()
                    decision, admitted, on = self.kept(admission, [rec])
                    self.assertEqual((decision.decision, admitted, on), ("ACCEPT", {rec["id"]}, {rec["id"]}), decision)

    def test_an_absorption_identity_basis_is_refused_per_record(self) -> None:
        """R160's member guard (L8f): an ``{absorption}`` identity basis on a never-lost carrier is
        refused per record ``SCHEMA_UNSUPPORTED``, neither admitted nor replayed, plain and F1-composed; F1 passes
        it."""

        for composition in ("plain", "F1"):
            for name, rec in self.carriers([ABSORPTION_BASIS]).items():
                with self.subTest(composition=composition, carrier=name):
                    self.assertEqual(record_violations(rec), [], "schema-valid first")
                    self.assertIsNone(shadow_boundary(self.human_request([rec])), "F1 does not refuse it")
                    admission = self.admission if composition == "plain" else self.f1()
                    decision, admitted, on = self.kept(admission, [rec])
                    self.assertEqual(decision.decision, "REJECT")
                    self.assertEqual(dict(decision.refused).get(rec["id"]), ("SCHEMA_UNSUPPORTED",))
                    self.assertEqual((admitted, on), (set(), set()), "neither admitted nor salvaged")

    def test_the_guarded_carrier_beside_an_admissible_finding(self) -> None:
        """R160's guard refuses its record alone: the request is rejected, and its other never-lost record
        salvaged."""

        guarded = self.carriers([ABSORPTION_BASIS])["REVIEW NO_PASS"]
        plain = self.as_human(record("FINDING", target={"units": ["guide"]}, fields={"materiality": "MATERIAL"}))
        decision, admitted, on = self.kept(self.f1(), [guarded, plain])
        self.assertEqual(decision.decision, "REJECT")
        self.assertEqual((admitted, on), ({plain["id"]}, {plain["id"]}))


class TheConsultationGuards(step8c.External):
    """R159's members at the real Admission, the Dispatcher's signed consultation. Inverted at L8g (test item 9;
    R170): ``repository`` and the three reasons are lifted with their consumers, so a consultation carrying them
    (the local pin's ``repository``, a reason on a NOT_ACCEPTED naming no triple) is admitted, and Admission checks
    the pin (``REF_TARGET``); ``newer`` stays refused per record ``SCHEMA_UNSUPPORTED`` until L8h."""

    def with_fields(self, rec: dict, **fields) -> dict:
        return with_id({**rec, "fields": {**rec["fields"], **fields}})

    def test_the_lifted_members_are_admitted(self) -> None:
        """L8g (R170): ACCEPTED and NOT_ACCEPTED carrying ``repository`` and, on the NOT_ACCEPTED naming no triple,
        its reason, are admitted; a ``repository`` other than the local pin's is ``REF_TARGET``."""

        # the adverse one first: with nothing standing it supersedes exactly nothing (8c-ii); ACCEPTED supersedes none
        adverse = self.consultation("NOT_ACCEPTED")
        self.assertEqual((adverse["fields"]["repository"], adverse["reason"]), (step8c.GIT["git"], [NOT_HELD]))
        self.assertEqual(self.dispatch(adverse), (True, ()))
        self.assertEqual(self.dispatch(self.consultation()), (True, ()))
        self.assertEqual(self.dispatch(self.with_fields(self.consultation(n=1), repository=LOCATOR)),
                         (False, ("REF_TARGET",)))

    def test_each_guarded_member(self) -> None:
        """R159's member guard kept at L8g: ``newer`` (L8h) on a schema-valid, Dispatcher-signed consultation is
        refused per record ``SCHEMA_UNSUPPORTED`` and never on the chain."""

        accepted = self.consultation()
        newer = {**accepted["fields"]["of"], "rev": "sha256:" + "9" * 64}
        cases = {
            "newer on ACCEPTED": self.with_fields(accepted, newer=newer),
        }
        for name, rec in cases.items():
            with self.subTest(name):
                self.assertEqual(record_violations(rec), [], "schema-valid first")
                req = self.request([rec], base_position=len(self.entries()) - 1)
                decision = self.admission.admit(self.issuer.sign(req), self.baseline)
                # the record's own step-2 refusal, not gated's request-level reason (revision 140)
                self.assertEqual((decision.decision, decision.reasons), ("REJECT", ()))
                self.assertEqual(dict(decision.refused).get(rec["id"]), ("SCHEMA_UNSUPPORTED",))
                self.assertNotIn(rec["id"], self.state().s.records)


class TheResultAndReviewGuards(l3c.PlanLedger):
    """R152's ``TASK_RESULT.offers`` and R154's ``REVIEW.offer_acceptance`` (L8l) on otherwise admissible records:
    the item task's submitting result, and a reviewer's ``PASS`` of ``X`` with its own result (L3c's fixture)."""

    def setUp(self) -> None:
        super().setUp()
        self.accept_plan()
        self.o = self.item_obligation()

    def offered(self, rec: dict, issued, **fields) -> dict:
        return self.bind(with_id({**rec, "fields": {**rec["fields"], **fields}}), issued)

    def test_offers_on_a_submitting_result(self) -> None:
        """R152's member guard (L8l): ``offers`` on an otherwise admissible submitting result is
        refused per record ``SCHEMA_UNSUPPORTED``; the old form is admitted."""

        issued = self.issue_for(self.o)
        result, _ = self.submission(issued)
        guarded = self.offered(result, issued, offers=[D])
        self.assertEqual(record_violations(guarded), [], "schema-valid first")
        decision = self.admit(self.signed(issued, [guarded]))
        self.assertEqual(decision.decision, "REJECT")
        self.assertEqual(dict(decision.refused).get(guarded["id"]), ("SCHEMA_UNSUPPORTED",))
        self.assertNotIn(guarded["id"], self.derive().s.records)
        again = self.issue_for(self.o)
        result, _ = self.submission(again)
        decision = self.admit(self.signed(again, [result]))
        self.assertEqual((decision.decision, decision.admitted), ("ACCEPT", (result["id"],)), "the old form")

    def review_of(self, x: str) -> tuple:
        """A reviewer's ``PASS`` of ``x`` in its frame and the reviewer's own result (L3c's fixture)."""

        from ._scenario import content

        (review_o,) = [o for o in self.w().obligations if o.kind == "REVIEW" and o.target.get("transformation") == x]
        reviewer = self.issue_for(review_o)
        rev = self.derive().s.h.view(len(self.entries()) - 1).rev("plan.work.item")
        verdict = self.bind(record("REVIEW", target={"transformation": x}, outcome="PASS", frame={"transformation": x},
                                   basis=[content("plan.work.item", rev)]), reviewer)
        own = self.bind(record("TASK_RESULT", target={"task": reviewer.envelope["task_id"]}, outcome="COMPLETE",
                               fields={"slots": {"claims": [{"claim": l3c.REF}], "findings": {"none": "NONE_FOUND"}}}),
                        reviewer)
        return reviewer, verdict, own

    def test_offer_acceptance_on_a_pass_of_x(self) -> None:
        """R154's member guard (L8l): ``offer_acceptance`` on an otherwise admissible reviewer's
        ``PASS`` of ``X`` is refused per record ``SCHEMA_UNSUPPORTED``; the old form is admitted with its result."""

        issued = self.issue_for(self.o)
        result, x = self.submission(issued)
        self.assertEqual(self.admit(self.signed(issued, [result])).decision, "ACCEPT")
        reviewer, verdict, own = self.review_of(x)
        guarded = self.offered(verdict, reviewer, offer_acceptance=["records.md"])
        self.assertEqual(record_violations(guarded), [], "schema-valid first")
        decision = self.admit(self.signed(reviewer, [guarded, own]))
        self.assertEqual(decision.decision, "REJECT")
        self.assertEqual(dict(decision.refused).get(guarded["id"]), ("SCHEMA_UNSUPPORTED",))
        self.assertNotIn(guarded["id"], self.derive().s.records)
        reviewer, verdict, own = self.review_of(x)
        decision = self.admit(self.signed(reviewer, [verdict, own]))
        self.assertEqual((decision.decision, set(decision.admitted)), ("ACCEPT", {verdict["id"], own["id"]}),
                         "the old form")


# -- the lifecycle gates -----------------------------------------------------------------------------------------


class TheLifecycleGates(step6.Guard, RequestFixture):
    """R157: the unit form, schema-valid, is refused at ``admit_lifecycle`` through the opted-in composition, the
    head and entry count unchanged and later replay intact; the 6b subject form is admitted as today. R158: both
    identity kinds were refused by ``admit_lifecycle`` until L8g opted them in (R167), on compositions naming them."""

    def state(self):
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        return chain, derive(chain, self.trees)

    def signed_lifecycle(self, admission, kind: str, **fields) -> int:
        rec = record(kind, target=None, actor=self.human(), fields=fields)
        self.assertEqual(record_violations(rec), [], "schema-valid first")
        return admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), self.baseline)

    def test_the_unit_form_is_refused_and_the_subject_form_admitted(self) -> None:
        """R157: a signed, schema-valid unit form through the opted-in composition is refused at
        ``admit_lifecycle``; the head and entry count are unchanged, replay succeeds, and the 6b form is admitted."""

        admission = self.opted()
        before = [e.digest for e in self.entries()]
        with self.assertRaises(EntryInvalid) as refused:
            self.signed_lifecycle(admission, "MODE_TRANSITION", unit="code", **{"from": UNGOVERNED, "to": LEGACY})
        self.assertIn("unit MODE_TRANSITION", str(refused.exception))
        self.assertEqual([e.digest for e in self.entries()], before, "the head and the entry count unchanged")
        chain, d = self.state()
        self.assertIsNone(chain.halt)
        self.assertEqual(d.s.mode("code"), "UNGOVERNED", "replay succeeds; nothing moved")
        position = self.transition(admission, "code", LEGACY)
        self.assertEqual(position, len(before))
        self.assertEqual(self.state()[1].s.mode("code"), "LEGACY", "the 6b subject form, through the opt-in")

    def test_the_identity_kinds_are_refused(self) -> None:
        """R158, moved at L8g (test item 9; R167): ``REPOSITORY_IDENTITY`` and ``PROJECT_FORK`` stay refused by
        ``admit_lifecycle`` on the plain and the 6b-opted compositions, which do not name them; the composition naming
        them admits both since L8g opted them in."""

        wide = Admission(self.home, "demo", self.trees,
                         lifecycle_kinds=frozenset({"MODE_TRANSITION", "REPOSITORY_IDENTITY", "PROJECT_FORK"}))
        kinds = (("REPOSITORY_IDENTITY", {"repositories": [LOCATOR]}),
                 ("PROJECT_FORK", {"project": "p", "repositories": []}))
        before = len(self.entries())
        for admission in (self.admission, self.opted()):
            for kind, fields in kinds:
                with self.subTest(kind=kind):
                    with self.assertRaisesRegex(EntryInvalid, "not admitted through this path"):
                        self.signed_lifecycle(admission, kind, **fields)
        self.assertEqual(len(self.entries()), before)
        for n, (kind, fields) in enumerate(kinds):
            with self.subTest(kind=kind, composition="wide"):
                self.assertEqual(self.signed_lifecycle(wide, kind, **fields), before + n)

    def test_genesis_carries_no_basis(self) -> None:
        """R157's B3 (same-family N4): ``GENESIS`` meets the lifecycle rule by construction."""

        genesis = read_chain(self.home.ledger_repository("demo"), "demo").genesis
        self.assertEqual(genesis["basis"], [])
        self.assertEqual(record_violations(genesis), [])


class TheLifecycleMemberGuard(step6.Guard, RequestFixture):
    """R160's member guard on the lifecycle entry path (gate-lift plan revision 144; both L8e build checks' blocker):
    an ``{absorption}`` identity basis rides on any lifecycle kind, and F1 passes a lifecycle record it composes for
    by kind. A human-signed ``KEY_LIFECYCLE`` (plain and F1-composed) and the opted-in subject ``MODE_TRANSITION``
    carrying it are refused at ``admit_lifecycle`` with ``EntryInvalid``, the head and entry count unchanged and replay
    intact; their old forms are admitted as today. Ported from the build checks' probes."""

    def head(self) -> list[str]:
        return [e.digest for e in self.entries()]

    def replays(self) -> Any:
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        self.assertIsNone(chain.halt)
        return derive(chain, self.trees)

    def key(self, name: str, basis=()) -> dict:
        return record("KEY_LIFECYCLE", target=None, actor=self.human(), basis=list(basis),
                      fields={"action": "REGISTER", "key": self.issuer_at(name).trust_root()})

    def signed(self, admission, rec: dict) -> int:
        return admission.admit_lifecycle(rec, sshsig(self.private, admission.lifecycle_message(rec)), self.baseline)

    def test_a_key_lifecycle_with_an_absorption_basis(self) -> None:
        """R160 (revision 144): refused on the plain and the F1-composed Admission, before any append."""

        for n, admission in enumerate((self.admission, Admission(self.home, "demo", self.trees,
                                                                 entry_policy=shadow_boundary))):
            with self.subTest(f1=bool(n)):
                rec = self.key(f"guarded-{n}", [ABSORPTION_BASIS])
                self.assertEqual(record_violations(rec), [], "schema-valid first")
                before = self.head()
                with self.assertRaises(EntryInvalid) as refused:
                    self.signed(admission, rec)
                self.assertIn("member guard", str(refused.exception))
                self.assertEqual(self.head(), before, "the head and the entry count unchanged")
                self.assertNotIn(rec["id"], self.replays().s.records)

    def test_the_old_form_key_lifecycle_is_admitted(self) -> None:
        """R160's control: the same record without the basis is admitted, F1-composed, as today."""

        admission = Admission(self.home, "demo", self.trees, entry_policy=shadow_boundary)
        before = len(self.entries())
        self.assertEqual(self.signed(admission, self.key("plain")), before)
        self.assertEqual(len(self.entries()), before + 1)
        self.replays()

    def test_the_opted_in_subject_transition_with_an_absorption_basis(self) -> None:
        """R160 (revision 144): the opted-in 6b subject form carrying the basis is refused, the mode unmoved; the old
        form is then admitted through the same composition."""

        admission = self.opted()
        rec = record("MODE_TRANSITION", target=None, actor=self.human(), basis=[ABSORPTION_BASIS],
                     fields={"subject": "code", "mode": LEGACY})
        self.assertEqual(record_violations(rec), [], "schema-valid first")
        before = self.head()
        with self.assertRaises(EntryInvalid) as refused:
            self.signed(admission, rec)
        self.assertIn("member guard", str(refused.exception))
        self.assertEqual(self.head(), before)
        self.assertEqual(self.replays().s.mode("code"), "UNGOVERNED", "nothing moved")
        self.assertEqual(self.transition(admission, "code", LEGACY), len(before))
        self.assertEqual(self.replays().s.mode("code"), "LEGACY")


class TheGenesisMemberGuard(unittest.TestCase):
    """R160's member guard on the genesis entry path (revision 144's audit): a prepared genesis is built with an empty
    basis, so only a proposal changed in the workspace, and approved as changed, could carry an ``{absorption}``
    identity basis; ``admit_genesis`` refuses it and creates no ledger."""

    def setUp(self) -> None:
        from .test_admission_genesis import GenesisFixture

        self.fixture = type("Fixture", (GenesisFixture,), {"runTest": lambda _: None})()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def prepared(self, basis) -> str:
        """The prepared proposal, its basis replaced and its approval message rewritten to match; the signature."""

        from ssds.admission.genesis import genesis_approval_message, prepare_genesis
        from ssds.core.api.v1 import canonical_json

        f = self.fixture
        prepared = prepare_genesis(f.spec(), f.home, f.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        workspace = f.home.workspace("demo")
        genesis = {**json.loads((workspace / "proposal.json").read_bytes()), "basis": list(basis)}
        message = genesis_approval_message(genesis)
        (workspace / "proposal.json").write_bytes(canonical_json(genesis))
        (workspace / "approval-message.txt").write_bytes(message)
        return sshsig(f.private, message)

    def test_an_absorption_basis_is_refused_and_the_plain_one_admitted(self) -> None:
        """R160 (revision 144): the edited genesis is refused ``GenesisRefused``, no ledger created; unedited, admitted."""

        from ssds.admission.genesis import GenesisRefused, admit_genesis

        f = self.fixture
        signature = self.prepared([ABSORPTION_BASIS])
        with self.assertRaises(GenesisRefused) as refused:
            admit_genesis(f.home, "demo", signature)
        self.assertTrue(any("member guard" in p for p in refused.exception.problems), refused.exception.problems)
        self.assertFalse(f.home.ledger_repository("demo").exists())
        admitted = admit_genesis(f.home, "demo", self.prepared([]))
        self.assertEqual(read_chain(admitted.repository, "demo").genesis["basis"], [])


# -- at read -----------------------------------------------------------------------------------------------------


class AtRead(test_ledger.LedgerFixture):
    """Item 5: a fixture chain holding an open form halts authenticated reading at its position (the F125 rule, as
    L1a's slots and 6a's modes); the closed form reads."""

    raws = test_ledger.ChainVerification.raws
    resigned = test_ledger.ChainVerification.resigned

    def admitted(self, raws: list, records: list) -> dict:
        previous = json.loads(raws[1].files["entry.json"])["prev"]
        section = {"request_id": "sha256:" + "1" * 64, "decision": "ACCEPT", "reasons": [],
                   "base_commit": self.baseline, "admitted_commit": self.baseline, "adopted_deltas": [],
                   "integrates": None, "refused": []}
        return entry("demo", 1, previous, self.key, kind="ADMISSION", obs=self.baseline, admission=section,
                     records=records)

    def lifecycle_entry(self, raws: list, rec: dict) -> dict:
        previous = json.loads(raws[1].files["entry.json"])["prev"]
        return entry("demo", 1, previous, self.key, lifecycle=rec, obs=self.baseline)

    def check(self, body: dict, halts: bool) -> None:
        chain = verify_chain("demo", [self._raws[0], self.resigned(self._raws[1], body)])
        self.assertEqual((chain.halt, chain.readable_through), ((1, 0) if halts else (None, 1)), chain.halt_reasons)

    def test_each_open_form_halts_and_its_closed_form_reads(self) -> None:
        """R151-R160 at read (item 5): each open form halts authenticated reading at its position; its
        closed form reads."""

        self._raws = self.raws()
        records = (
            ("R151", offer("HUMAN", {"locator": LOCATOR, "task": "t-1"}), offer("HUMAN", {"locator": LOCATOR})),
            ("R152", task_result(offers=[]), task_result(offers=[D])),
            ("R153", classification({"offer": D, "base": BASE}), classification({"offer": D})),
            ("R154", review(X, "NO_PASS", offer_acceptance=["a"]), review(X, offer_acceptance=["a"])),
            ("R155", proposal(UNITS, status="PARTIAL"), proposal(TRIPLE, status="PARTIAL")),
            ("R159", consultation("ACCEPTED", [NOT_HELD]), consultation("NOT_ACCEPTED", [NOT_HELD])),
            ("R160", disposition({"digest": D}, "ABSORB"), disposition({"absorption": D})),
        )
        for reading, open_form, closed in records:
            for name, rec, halts in (("open", open_form, True), ("closed", closed, False)):
                with self.subTest(reading=reading, form=name):
                    self.check(self.admitted(self._raws, [with_id(rec)]), halts)
        lifecycles = (
            ("R157 unit form", lifecycle("MODE_TRANSITION", unit="code", **{"from": LEGACY, "to": LEGACY}),
             lifecycle("MODE_TRANSITION", unit="code", **{"from": UNGOVERNED, "to": LEGACY})),
            ("R157 B3", record("MODE_TRANSITION", target=None, basis=[EXECUTION],
                               fields={"subject": "code", "mode": LEGACY}),
             lifecycle("MODE_TRANSITION", subject="code", mode=LEGACY)),
            ("R157 LEGACY_RELEASE", lifecycle("LEGACY_RELEASE", scope=[]), lifecycle("LEGACY_RELEASE", scope=["code"])),
            ("R158", lifecycle("REPOSITORY_IDENTITY", repositories=[]),
             lifecycle("REPOSITORY_IDENTITY", repositories=[LOCATOR])),
        )
        for reading, open_form, closed in lifecycles:
            for name, rec, halts in (("open", open_form, True), ("closed", closed, False)):
                with self.subTest(reading=reading, form=name):
                    self.check(self.lifecycle_entry(self._raws, with_id(rec)), halts)


# -- the design models -------------------------------------------------------------------------------------------


class TheDesignModels(unittest.TestCase):
    """Item 6: L8e changes no model (revision 139); the G2 Stage S models run unchanged, in their own process."""

    def test_they_run(self) -> None:
        """Item 6 (revision 139: no model changes): ``run_models.py`` exits 0."""

        script = Path(__file__).resolve().parents[3] / "qualification" / "ssds80" / "models" / "run_models.py"
        if not script.is_file():
            self.skipTest("the qualification models are not in this checkout")
        done = subprocess.run([sys.executable, "-I", str(script)], capture_output=True, text=True, timeout=600,
                              env=dict(os.environ), check=False)
        self.assertEqual(done.returncode, 0, done.stdout[-2000:] + done.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
