"""SD-286 / C1-N5 at the real genesis preparation and admission owners.

Expected outcomes come from Manual §24.1(2), SD-286 and C1 recheck N1/N2, never a model.
All credential-shaped strings below are deliberately synthetic public test data.
"""

from __future__ import annotations

import hashlib
import json
import tomllib
from unittest import mock

from ssds.admission.checks import ENTROPY_BITS, _entropy, secret_detected
from ssds.admission.genesis import (AdmissionHome, GenesisRefused, admit_genesis,
                                    genesis_approval_message, prepare_genesis)
from ssds.core.api.v1 import canonical_json
from ssds.ledger.qualification import FileWitness
from ssds.ledger.read import read_chain

from ._fixtures import commit, sshsig
from .test_admission_genesis import GenesisFixture, product_state


# C1 public test-seed recipe index 0. The literal public fingerprint is frozen; no private key is generated for it.
HIGH = "human:SHA256:MeONihkupu55OVk8ONkPLluI9OWLr4dGA7d3DEx4MEs"
SYNTHETIC = "ghp_" + "A" * 36
ESCAPED = "ghp_" + "\\u0041" * 36


class ObjectScan(GenesisFixture):
    def prepare_policy(self, text: str):
        (self.product / ".ssds/policy.toml").write_text(text, encoding="utf-8")
        self.baseline = commit(self.product, "synthetic policy fixture")
        return prepare_genesis(self.spec(), self.home, self.trees)

    def assert_no_git_write(self, before, witness):
        self.assertEqual(product_state(self.product), before)
        self.assertFalse(self.home.ledger_repository("demo").exists())
        self.assertEqual(FileWitness(self.home.witness_root).read("demo"), witness)
        self.assertIsNone(self.home.high_water("demo").get())

    def assert_prepare_refused(self, text: str, obj: str = "policy"):
        (self.product / ".ssds/policy.toml").write_text(text, encoding="utf-8")
        self.baseline = commit(self.product, "synthetic refusal fixture")
        before = product_state(self.product)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertEqual(prepared.problems, (f"SECRET_DETECTED in the {obj} object",))
        self.assertIsNone(prepared.digest)
        self.assertIsNone(prepared.genesis)
        self.assertFalse((prepared.workspace / "objects.json").exists())
        self.assertFalse((prepared.workspace / "proposal.json").exists())
        self.assert_no_git_write(before, None)  # no folder is made, so the witness does not answer (Phase H H3R8)

    def test_high_identity_values_admit_unchanged(self):
        self.assertEqual(ENTROPY_BITS, 4.5)
        self.assertGreaterEqual(_entropy(HIGH.split(":")[-1]), ENTROPY_BITS)
        self.assertTrue(secret_detected(f"# {HIGH}"), "the pinned instance reaches the inline threshold")
        self.assertFalse(secret_detected(HIGH), "whole identity values are exempt")
        policy = f'schema = 1\n[domains.D4]\nowner = "{HIGH}"\ngate_holders = ["{HIGH}"]\n'
        prepared = self.prepare_policy(policy)
        self.assertTrue(prepared.valid, prepared.problems)
        before = product_state(self.product)
        admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertEqual(admitted.qualification, "QUALIFIED")
        chain = read_chain(admitted.repository, "demo")
        self.assertIsNone(chain.halt)
        digest = "sha256:" + hashlib.sha256(policy.encode()).hexdigest()
        self.assertEqual(chain.entries[0].objects[digest], policy.encode())
        self.assertEqual(product_state(self.product), before)

    def test_plain_credential_value_refused(self):
        self.assert_prepare_refused(f'schema = 1\n[domains.D4]\nowner = "{SYNTHETIC}"\n')

    def test_escaped_credential_value_refused(self):
        policy = f'schema = 1\n[domains.D4]\nowner = "{ESCAPED}"\n'
        self.assertEqual(tomllib.loads(policy)["domains"]["D4"]["owner"], SYNTHETIC)
        self.assert_prepare_refused(policy)

    def test_raw_credential_in_comment_refused(self):
        self.assertLess(_entropy(SYNTHETIC), ENTROPY_BITS)
        self.assert_prepare_refused(f"schema = 1\n# synthetic credential: {SYNTHETIC}\n")

    def test_high_identity_comment_refused(self):
        self.assert_prepare_refused(f"schema = 1 # {HIGH}\n")

    def test_decoded_entropy_value_refused(self):
        self.assert_prepare_refused(f'schema = 1\n[domains.D4]\nowner = "{HIGH.split(":")[-1]}"\n')

    def test_analyzers_credential_refused(self):
        with mock.patch("ssds.admission.genesis.SYSTEM_ANALYZERS", ("ssds.analyzer.python/1", SYNTHETIC)):
            self.assert_prepare_refused("schema = 1\n", "analyzers")

    def test_string_value_lexical_forms_keep_identity_exemption(self):
        spellings = [f'"{HIGH}"', f"'{HIGH}'", f'"""{HIGH}"""', f"'''{HIGH}'''",
                     '"' + HIGH.replace("M", "\\u004d") + '"', f'"""\n{HIGH}"""',
                     '"""human:SHA256:\\\n  ' + HIGH.split(":")[-1] + '"""']
        for i, value in enumerate(spellings):
            with self.subTest(value=value):
                self.home = AdmissionHome(self.root / f"home-{i}")
                prepared = self.prepare_policy(
                    f'schema = 1\n[domains."D4"]\nowner = {value}\ngate_holders = [\n[{value}],\n]\n')
                self.assertTrue(prepared.valid, prepared.problems)

    def test_quoted_keys_headers_and_comments_are_not_value_exempt(self):
        cases = [f'[domains."{HIGH}"]\nowner = "human:low"',
                 f'[domains.D4]\nowner = {{ "{HIGH}" = "human:low" }}',
                 f'[domains]\n"{HIGH}".owner = "human:low"',
                 f'[domains.D4]\nowner = [\n"{HIGH}", # {HIGH}\n]',
                 # review N1: a key written with escapes decodes to the identity and stays a non-value
                 '[domains."' + "".join(f"\\u{ord(c):04x}" for c in HIGH) + '"]\nowner = "human:low"',
                 # review N3: a quote character inside a comment must not open a string that hides later text
                 f"[domains.D4]\nowner = \"human:low\" # don't\n# {HIGH}\n# it's"]
        for i, extra in enumerate(cases):
            with self.subTest(extra=extra):
                self.home = AdmissionHome(self.root / f"key-home-{i}")
                self.assert_prepare_refused("schema = 1\n" + extra + "\n")

    def test_string_delimiters_do_not_hide_following_comments(self):
        for i, value in enumerate(['"hash # and escaped \\" quote"', "'literal # text'",
                                   '"""multiline # text\nwith quote""""', "'''literal # text'''''"]):
            with self.subTest(value=value):
                self.home = AdmissionHome(self.root / f"delimiter-home-{i}")
                self.assert_prepare_refused(f'schema = 1\n[domains.D4]\nowner = {value} # {HIGH}\n')

    def test_admission_rechecks_the_actual_signed_objects_before_git(self):
        cases = [(f'schema = 1\n[domains.D4]\nowner = "{SYNTHETIC}"\n', [], "policy"),
                 (f'schema = 1\n[domains.D4]\nowner = "{ESCAPED}"\n', [], "policy"),
                 (f'schema = 1 # {SYNTHETIC}\n', [], "policy"),
                 (f'schema = 1 # {HIGH}\n', [], "policy"),
                 ("schema = 1\n", [SYNTHETIC], "analyzers")]
        for i, (policy, analyzers, obj) in enumerate(cases):
            with self.subTest(obj=obj, case=i):
                self.home = AdmissionHome(self.root / f"admission-home-{i}")
                prepared = self.prepare_policy("schema = 1\n")
                self.assertTrue(prepared.valid, prepared.problems)
                workspace = prepared.workspace
                objects = {"policy": policy, "analyzers": analyzers}
                proposal = json.loads((workspace / "proposal.json").read_bytes())
                for name, data in (("policy", policy.encode()), ("analyzers", canonical_json(analyzers))):
                    proposal["ruleset"][name] = "sha256:" + hashlib.sha256(data).hexdigest()
                message = genesis_approval_message(proposal)
                (workspace / "proposal.json").write_bytes(canonical_json(proposal))
                (workspace / "objects.json").write_bytes(canonical_json(objects))
                (workspace / "approval-message.txt").write_bytes(message)
                signature = sshsig(self.private, message)
                before = product_state(self.product)
                with self.assertRaises(GenesisRefused) as refused:
                    admit_genesis(self.home, "demo", signature)
                self.assertEqual(refused.exception.problems, (f"SECRET_DETECTED in the {obj} object",))
                self.assert_no_git_write(before, [])
