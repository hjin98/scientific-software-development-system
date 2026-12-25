"""Admission's genesis path on fixture repositories (catalogue §19.9, §21.3, §22.4, §23.3; plan step 6).

The human gate is played by a throwaway key made for the test, signing with
the same ``ssh-keygen -Y sign -n ssds`` command the stakeholder runs. Each
refusal case states the catalogue rule it breaks; the shadow-boundary checks
compare the product repository before and after at run time.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission.genesis import (AdmissionHome, GenesisRefused, GenesisSpec, admit_genesis,
                                    genesis_approval_message, prepare_genesis)
from ssds.content import read_tree
from ssds.core.api.v1 import canonical_json
from ssds.derivation import consequences
from ssds.ledger.qualification import FileWitness, HomeRefused
from ssds.ledger.read import L8I_RULESET, SYSTEM_RULESET, read_chain

from ._fixtures import commit, git, human_key, init_repo, plant_mark, sshsig

MANIFEST = '''schema = 1

[[unit]]
id = "guide"
kind = "D3"
role = "composite"
scope = [{ path = "guide.md" }]

[[unit]]
id = "guide.intro"
subject = false
part_of = "guide"
scope = [{ file = "guide.md", heading = ["Introduction"] }]

[[unit]]
id = "code"
kind = "D4"
scope = [{ prefix = "src/" }]

[[unit]]
id = "ssds.manifest"
kind = "MANIFEST"
scope = [{ file = ".ssds/manifest.toml" }]

[[unit]]
id = "ssds.policy"
kind = "POLICY"
scope = [{ file = ".ssds/policy.toml" }]

[[unit]]
id = "ssds.unclassified"
kind = "UNCLASSIFIED"
scope = [{ prefix = "" }]
'''
GUIDE = "# Guide\n\n## Introduction\n\nHello.\n\n## Usage\n\nRun it.\n"
LEGACY = {"mode": "LEGACY", "protocol": "7.2.1"}


def product_state(repo: Path) -> tuple[str, str, str]:
    """Refs, the object inventory and the working tree status: the shadow boundary's run-time sensor."""

    return (git(repo, "for-each-ref", "--format=%(refname) %(objectname)"),
            git(repo, "count-objects", "-v"), git(repo, "status", "--porcelain", "--ignored"))


class GenesisFixture(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.product = init_repo(self.root / "product")
        (self.product / ".ssds").mkdir()
        (self.product / ".ssds" / "manifest.toml").write_text(MANIFEST)
        (self.product / ".ssds" / "policy.toml").write_text("schema = 1\n")  # ssds.policy's file (§1.8)
        (self.product / "guide.md").write_text(GUIDE)
        (self.product / "src").mkdir()
        (self.product / "src" / "tool.py").write_text("import os\n")
        self.baseline = commit(self.product, "baseline")
        self.home = AdmissionHome(self.root / "ssds-home")
        self.private, self.public = human_key(self.root)

    def trees(self, commit_id: str):
        return read_tree(self.product, commit_id)

    def spec(self, **overrides) -> GenesisSpec:
        values = dict(project="demo-project", ledger_id="demo", product_repository=self.product,
                      baseline_commit=self.baseline, human_keys=(self.public,), protocol="7.2.1",
                      modes={"guide": LEGACY, "*": {"mode": "UNGOVERNED"}}, recorded_at="2026-10-19T00:00:00Z")
        values.update(overrides)
        return GenesisSpec(**values)  # type: ignore[arg-type]


class Admission(GenesisFixture):
    def test_prepare_sign_admit_then_derive(self) -> None:
        before = product_state(self.product)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        self.assertEqual(prepared.message, f"ssds genesis {prepared.digest}\n".encode("ascii"))
        report = json.loads(prepared.report.read_bytes())
        self.assertEqual((report["valid"], report["genesis_digest"]), (True, prepared.digest))
        self.assertFalse(self.home.ledger_repository("demo").exists(), "nothing is published before the gate")
        self.assertEqual(FileWitness(self.home.witness_root).read("demo"), [])

        admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertEqual(admitted.qualification, "QUALIFIED")
        self.assertEqual(admitted.genesis_digest, prepared.digest)
        chain = read_chain(admitted.repository, "demo")
        self.assertIsNone(chain.halt)
        self.assertEqual(len(chain.entries), 1)
        self.assertEqual(chain.entries[0].digest, admitted.entry_digest)
        self.assertEqual(len(FileWitness(self.home.witness_root).read("demo")), 1, "the witness acknowledged it")
        self.assertEqual(self.home.high_water("demo").get().entry_digest, admitted.entry_digest)

        view = consequences(chain, self.trees)
        self.assertTrue(view.current_assertion, view.assertion_withheld)
        self.assertEqual(view.s.h.ruleset(0)["system"], SYSTEM_RULESET)
        self.assertEqual(view.s.mode("guide"), "LEGACY")
        self.assertEqual(view.s.mode("code"), "UNGOVERNED", "a subject without its own mode takes \"*\"")
        self.assertEqual(sorted(view.s.view.structure.units), ["code", "guide", "guide.intro", "ssds.manifest", "ssds.policy",
                                                                   "ssds.unclassified"])
        self.assertFalse(view.s.s0.quarantine, "Σ_0 is the baseline manifest")

        self.assertEqual(product_state(self.product), before, "nothing is written to the product repository")
        refs = git(admitted.repository, "for-each-ref", "--format=%(refname)").split()
        self.assertEqual(refs, ["refs/ssds/ledger/demo"], "the append touches only the ledger ref")
        for path in (self.home.ledger_repository("demo"), self.home.witness_root, self.home.admission_key("demo")):
            self.assertTrue(path.is_relative_to(self.home.root))

    def test_signed_fixture_genesis_selects_the_activated_ruleset(self) -> None:
        prepared = prepare_genesis(self.spec(system=L8I_RULESET), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        with self.assertRaisesRegex(GenesisRefused, "unsupported or disabled"):
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertFalse(self.home.ledger_repository("demo").exists())
        admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message), fixture_ruleset=True)
        chain = read_chain(admitted.repository, "demo")
        self.assertIsNone(chain.halt)
        self.assertEqual(consequences(chain, self.trees).s.h.ruleset(0)["system"], L8I_RULESET)

    def test_fixture_opt_in_cannot_select_a_system_for_the_approval(self) -> None:
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        original = sshsig(self.private, prepared.message)
        proposal = prepared.workspace / "proposal.json"
        record = json.loads(proposal.read_bytes())
        record["ruleset"]["system"] = L8I_RULESET
        proposal.write_bytes(canonical_json(record))
        message_file = prepared.workspace / "approval-message.txt"
        message_file.write_bytes(genesis_approval_message(record))
        with self.assertRaisesRegex(GenesisRefused, "signature does not verify"):
            admit_genesis(self.home, "demo", original, fixture_ruleset=True)
        record["ruleset"]["system"] = "ssds-rules/unsupported"
        proposal.write_bytes(canonical_json(record))
        message = genesis_approval_message(record)
        message_file.write_bytes(message)
        with self.assertRaisesRegex(GenesisRefused, "unsupported or disabled"):
            admit_genesis(self.home, "demo", sshsig(self.private, message), fixture_ruleset=True)
        self.assertFalse(self.home.ledger_repository("demo").exists())

    def test_a_second_genesis_for_the_same_ledger_is_refused(self) -> None:
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        again = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(any("already exists" in p for p in again.problems), again.problems)
        with self.assertRaises(GenesisRefused):
            admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))


class Refusals(GenesisFixture):
    def test_a9_a_genesis_without_the_unclassified_leaf_is_refused(self) -> None:
        """Manual §1.8 as amended by A9 (SD-61): every governed byte has an owner."""

        without = MANIFEST[: MANIFEST.index('\n[[unit]]\nid = "ssds.unclassified"')] + "\n"
        (self.product / ".ssds" / "manifest.toml").write_text(without)
        self.assertRefused("RESERVED_LEAF ssds.unclassified", baseline_commit=commit(self.product, "no unclassified leaf"))
        narrowed = MANIFEST.replace('scope = [{ prefix = "" }]', 'scope = [{ prefix = "docs/" }]')
        (self.product / ".ssds" / "manifest.toml").write_text(narrowed)
        self.assertRefused("ssds.unclassified", baseline_commit=commit(self.product, "a narrowed leaf"))
        for leaf in ("ssds.manifest", "ssds.policy"):  # reading F18: all three of §1.8's leaves
            start = MANIFEST.index(f'[[unit]]\nid = "{leaf}"')
            dropped = MANIFEST[:start] + MANIFEST[MANIFEST.index("[[unit]]", start + 1):]
            (self.product / ".ssds" / "manifest.toml").write_text(dropped)
            self.assertRefused(f"RESERVED_LEAF {leaf}", baseline_commit=commit(self.product, f"no {leaf}"))

    def test_a9_admission_refuses_a_genesis_record_without_the_leaf(self) -> None:
        from ssds.admission.genesis import genesis_violations
        from ssds.content import decl_from_json, decl_to_json

        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        record = json.loads((prepared.workspace / "proposal.json").read_bytes())
        decl = {k: v for k, v in decl_from_json(record["fields"]["structure"]).items() if k[0] != "ssds.unclassified"}
        record["fields"]["structure"] = decl_to_json(decl)
        record["fields"]["approval"] = {"key_id": "none", "signature": ""}
        self.assertTrue(any(p.startswith("RESERVED_LEAF ssds.unclassified") for p in genesis_violations(record)))

    def assertRefused(self, fragment: str, **overrides) -> None:
        prepared = prepare_genesis(self.spec(**overrides), self.home, self.trees)
        self.assertFalse(prepared.valid)
        self.assertTrue(any(fragment in p for p in prepared.problems), prepared.problems)
        self.assertIsNone(prepared.digest, "a refused genesis offers nothing to sign")
        self.assertTrue(prepared.workspace is None or not (prepared.workspace / "proposal.json").exists())
        self.assertFalse(self.home.ledger_repository("demo").exists(), "a refused genesis publishes nothing")

    def test_only_legacy_or_ungoverned_modes(self) -> None:
        self.assertRefused("only LEGACY or UNGOVERNED", modes={"guide": {"mode": "NATIVE", "ruleset": "ssds-rules/1"},
                                                               "*": {"mode": "UNGOVERNED"}})
        self.assertRefused("only LEGACY or UNGOVERNED", modes={"guide": LEGACY, "*": {"mode": "NATIVE"}})

    def test_every_declaration_is_validated(self) -> None:
        self.assertRefused("does not declare as a subject", modes={"guide.intro": LEGACY, "*": {"mode": "UNGOVERNED"}})
        self.assertRefused("no default mode", modes={"guide": LEGACY})
        self.assertRefused("names no protocol", modes={"guide": {"mode": "LEGACY"}, "*": {"mode": "UNGOVERNED"}})

    def test_static_checks_of_the_baseline_structure(self) -> None:
        (self.product / ".ssds" / "manifest.toml").write_text(MANIFEST.replace('kind = "D4"\n', ""))
        broken = commit(self.product, "subject without kind")
        prepared = prepare_genesis(self.spec(baseline_commit=broken), self.home, self.trees)
        self.assertFalse(prepared.valid)
        self.assertIsNone(prepared.digest)
        (self.product / ".ssds" / "manifest.toml").write_text("schema = [\n")
        self.assertRefused("does not parse", baseline_commit=commit(self.product, "unparsable"))
        (self.product / ".ssds" / "manifest.toml").unlink()
        self.assertRefused("no unit manifest", baseline_commit=commit(self.product, "no manifest"))

    def test_every_newly_declared_term_resolves(self) -> None:
        """Review 0e49deb A-B4: no file or span unit is declared over nothing (catalogue §1.9)."""

        extra = {
            "missing file": '[{ path = "missing.md" }]',
            "missing heading": '[{ file = "guide.md", heading = ["Nowhere"] }]',
            "missing symbol": '[{ file = "src/tool.py", symbol = "absent" }]',
            "missing anchor": '[{ file = "guide.md", anchor = "absent" }]',
        }
        for name, scope in extra.items():
            with self.subTest(name):
                (self.product / ".ssds" / "manifest.toml").write_text(
                    MANIFEST + f'\n[[unit]]\nid = "docs"\nkind = "D3"\nscope = {scope}\n')
                self.assertRefused("TERM_ABSENT docs", baseline_commit=commit(self.product, name))
        (self.product / "empty.md").write_text("")
        (self.product / ".ssds" / "manifest.toml").write_text(
            MANIFEST + '\n[[unit]]\nid = "docs"\nkind = "D3"\nscope = [{ path = "empty.md" }]\n'
            '\n[[unit]]\nid = "later"\nkind = "D4"\nscope = [{ prefix = "later/" }]\n')
        prepared = prepare_genesis(self.spec(baseline_commit=commit(self.product, "empty file, empty prefix")),
                                   self.home, self.trees)
        self.assertTrue(prepared.valid, "an empty file is present, and a prefix is exempt from the presence check")

    def test_trust_roots_and_witness_reachability(self) -> None:
        self.assertRefused("no human key", human_keys=())
        self.assertRefused("human key", human_keys=("ssh-rsa AAAA not-ed25519",))
        self.assertRefused("witness model", deployment_class="TEAM")
        self.home.root.mkdir(parents=True, exist_ok=True)
        if self.home.witness_root.is_dir():
            self.home.witness_root.rmdir()
        self.home.witness_root.write_text("a file, not a witness directory\n")
        self.assertRefused("not a directory")  # Review df911c0 A-B12: the Home check refuses before reachability

    def test_a_ledger_id_never_directs_a_write_outside_the_home(self) -> None:
        """Review 0e49deb A-B3: the id is checked before any path is built or anything is written."""

        outside = self.root / "outside"
        for ledger_id in ("../../escaped", "/abs/olute", "a/b", "..", "Upper"):
            with self.subTest(ledger_id=ledger_id):
                prepared = prepare_genesis(self.spec(ledger_id=ledger_id), self.home, self.trees)
                self.assertFalse(prepared.valid)
                self.assertIsNone(prepared.report)
                self.assertTrue(any("not a ledger id" in p for p in prepared.problems), prepared.problems)
                with self.assertRaises(GenesisRefused):
                    admit_genesis(self.home, ledger_id, "signature")
        self.assertFalse(self.home.root.exists(), "a refused id creates nothing, not even the home")
        self.assertFalse((self.root / "escaped").exists())
        outside.mkdir()
        self.home.root.mkdir(parents=True)
        (self.home.root / "genesis").symlink_to(outside, target_is_directory=True)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertFalse(prepared.valid)
        self.assertTrue(any("outside the SSDS home" in p or "symbolic link" in p for p in prepared.problems),
                                prepared.problems)
        self.assertEqual(list(outside.iterdir()), [], "a symbolic link does not carry a write out of the home")

    def test_a_symbolic_link_at_a_file_never_carries_a_write_out_of_the_home(self) -> None:
        """Review 517af45 A-B3: every file written is checked, not only its directory."""

        sentinel = self.root / "sentinel.txt"
        for name in ("report.json", "proposal.json", "approval-message.txt"):
            with self.subTest(name=name):
                sentinel.write_text("untouched\n")
                workspace = self.home.root / "genesis" / "demo"
                workspace.mkdir(parents=True, exist_ok=True)
                for existing in workspace.iterdir():
                    existing.unlink()
                (workspace / name).symlink_to(sentinel)
                prepared = prepare_genesis(self.spec(), self.home, self.trees)
                self.assertFalse(prepared.valid)
                self.assertTrue(any("outside the SSDS home" in p or "symbolic link" in p for p in prepared.problems),
                                prepared.problems)
                self.assertEqual(sentinel.read_text(), "untouched\n")
                with self.assertRaises(GenesisRefused):
                    admit_genesis(self.home, "demo", "signature")
                (workspace / name).unlink()
        inside = self.home.root / "inside.txt"
        inside.write_text("home file\n")
        workspace = self.home.root / "genesis" / "demo"
        (workspace / "report.json").symlink_to(inside)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(any("symbolic link" in p for p in prepared.problems), "a link is refused even into the home")
        self.assertEqual(inside.read_text(), "home file\n")
        (workspace / "report.json").unlink()
        state = self.home.root / "state" / "demo"
        state.mkdir(parents=True)
        (state / "high-water.json").symlink_to(sentinel)
        self.assertFalse(prepare_genesis(self.spec(), self.home, self.trees).valid)
        self.assertEqual(sentinel.read_text(), "untouched\n")

    def test_no_symbolic_link_anywhere_in_the_operator_tree(self) -> None:
        """Review 137b763 A-B3: one rule for the family; Git writes included, the product never touched."""

        before = product_state(self.product)
        outside = self.root / "outside"
        outside.mkdir()

        def bare_ledger_with(link: str, target: Path) -> Path:
            repository = self.home.root / "ledgers" / "demo.git"
            repository.mkdir(parents=True)
            subprocess.run(["git", "init", "--quiet", "--bare", str(repository)], check=True)
            moved = repository / link
            if moved.is_dir():
                shutil.rmtree(moved)
            moved.symlink_to(target, target_is_directory=True)
            return repository

        cases = {
            "objects outside": ("objects", outside),
            "refs outside": ("refs", outside),
            "refs into the product": ("refs", self.product / ".git" / "refs"),
        }
        for name, (link, target) in cases.items():
            with self.subTest(name):
                repository = bare_ledger_with(link, target)
                prepared = prepare_genesis(self.spec(), self.home, self.trees)
                self.assertFalse(prepared.valid)
                self.assertTrue(any("already exists" in p or "symbolic link" in p for p in prepared.problems),
                                prepared.problems)
                shutil.rmtree(repository)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        signature = sshsig(self.private, prepared.message)
        bare_ledger_with("refs", self.product / ".git" / "refs")  # appears between the gate and the append
        with self.assertRaises(GenesisRefused):
            admit_genesis(self.home, "demo", signature)
        shutil.rmtree(self.home.root / "ledgers" / "demo.git")
        for component in ("witness", "state"):
            with self.subTest(component=component):
                target = self.home.root / component
                kept = self.root / f"kept-{component}"
                if target.exists():
                    target.rename(kept)
                target.symlink_to(outside, target_is_directory=True)
                with self.assertRaises(GenesisRefused):
                    admit_genesis(self.home, "demo", signature)
                target.unlink()
                if kept.exists():
                    kept.rename(target)
        (self.home.root / "witness" / "planted").symlink_to(outside)
        with self.assertRaises(GenesisRefused):
            admit_genesis(self.home, "demo", signature)
        (self.home.root / "witness" / "planted").unlink()
        self.assertEqual(list(outside.iterdir()), [], "nothing was written outside the home")
        self.assertEqual(product_state(self.product), before, "nothing was written to the product")
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED", "the clean control")
        self.assertEqual(product_state(self.product), before)

    def test_operator_files_are_published_never_written_through(self) -> None:
        """Review d8bdfd3 A-B8: a hard link at an operator file never carries the write to its other name."""

        before = product_state(self.product)
        guide = (self.product / "guide.md").read_bytes()
        workspace = self.home.root / "genesis" / "demo"
        workspace.mkdir(parents=True)
        os.link(self.product / "guide.md", workspace / "report.json")
        state = self.home.root / "state" / "demo"
        state.mkdir(parents=True)
        os.link(self.product / "guide.md", state / "writer.lock")  # Phase H HR6: locked, never written
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertEqual(admitted.qualification, "QUALIFIED")
        self.assertEqual((self.product / "guide.md").read_bytes(), guide, "the product file keeps its bytes")
        self.assertEqual(product_state(self.product), before)
        self.assertEqual(json.loads((workspace / "report.json").read_bytes())["valid"], True, "the name was replaced")
        self.assertEqual(os.stat(workspace / "report.json").st_nlink, 1)
        self.assertEqual(json.loads((state / "high-water.json").read_bytes())["position"], 0)

    def test_a_stored_mark_refuses_the_genesis_before_any_git_write(self) -> None:
        """Phase H HR6: a mark for this ledger id says the ledger existed here; one that does not parse is no "no mark"."""

        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        signature = sshsig(self.private, prepared.message)
        store = self.home.high_water("demo")
        for plant in (lambda: plant_mark(store, 4, "sha256:" + "4" * 64), lambda: store.path.write_bytes(b"{}"),
                      lambda: (store.path.unlink(), os.link(self.product / "guide.md", store.path))):
            plant()
            held = store.path.read_bytes()
            with self.assertRaisesRegex(GenesisRefused, "high-water mark"):
                admit_genesis(self.home, "demo", signature)
            self.assertFalse(self.home.ledger_repository("demo").exists())
            self.assertEqual(store.path.read_bytes(), held)
        store.path.unlink()
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")

    def test_the_home_lies_outside_every_repository(self) -> None:
        """Review d8bdfd3 A-B10: a home inside the product worktree is refused before anything is created."""

        before = product_state(self.product)
        inside = AdmissionHome(self.product / "operator-state")
        prepared = prepare_genesis(self.spec(), inside, self.trees)
        self.assertFalse(prepared.valid)
        self.assertTrue(any("outside every repository" in p for p in prepared.problems), prepared.problems)
        self.assertFalse((self.product / "operator-state").exists())
        self.assertEqual(product_state(self.product), before)
        bare = self.root / "bare.git"
        subprocess.run(["git", "init", "--quiet", "--bare", str(bare)], check=True)
        self.assertFalse(prepare_genesis(self.spec(), AdmissionHome(bare / "home"), self.trees).valid, "nor in a bare one")
        marker_only = self.root / "plain"
        (marker_only / ".git").mkdir(parents=True)  # an empty .git directory is not a repository
        self.assertTrue(prepare_genesis(self.spec(ledger_id="plain"), AdmissionHome(marker_only / "home"), self.trees).valid)
        outside = self.root / "real-home"
        outside.mkdir()
        (self.root / "linked-home").symlink_to(outside, target_is_directory=True)
        linked = prepare_genesis(self.spec(), AdmissionHome(self.root / "linked-home"), self.trees)
        self.assertTrue(linked.valid, linked.problems)

    def test_no_repository_inside_the_operator_tree(self) -> None:
        """Review b341109 A-B12: a repository nested at an operator write location is refused before any write."""

        for location in ("genesis/demo", "state/demo", "genesis", "keys/admission"):
            with self.subTest(location=location):
                nested = init_repo(self.home.root / location)
                (nested / "report.json").write_text("tracked\n")
                commit(nested, "a tracked output")
                before = product_state(nested)
                prepared = prepare_genesis(self.spec(), self.home, self.trees)
                self.assertFalse(prepared.valid)
                self.assertTrue(any("is a repository" in p for p in prepared.problems), prepared.problems)
                self.assertEqual((nested / "report.json").read_text(), "tracked\n")
                self.assertEqual(product_state(nested), before)
                shutil.rmtree(self.home.root)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(prepared.valid, "the clean control")
        admitted = admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        self.assertEqual(admitted.qualification, "QUALIFIED", "the ledger's own repository is allowed")
        self.home.check("demo")

    def assertNoOperatorEffect(self, *names: str) -> None:
        for name in names:
            self.assertFalse((self.home.root / name).exists(), f"{name} was created before the refusal")

    def lock(self, directory: Path, mode: int) -> None:
        """Set a restrictive mode, restored at cleanup so the temporary tree can be removed."""

        directory.chmod(mode)
        self.addCleanup(lambda: directory.exists() and directory.chmod(0o700))

    def test_a_nested_witness_repository_or_in_home_link_is_refused_when_readable(self) -> None:
        """Review df911c0 A-B12, the readable controls: both collisions refuse before any operator effect."""

        nested = init_repo(self.home.root / "witness" / "demo")
        (nested / "sentinel.txt").write_text("product\n")
        commit(nested, "a product")
        before = product_state(nested)
        self.assertRefused("is a repository")
        self.assertEqual(product_state(nested), before)
        shutil.rmtree(nested)
        other = init_repo(self.home.root / "projects" / "app")
        (other / "sentinel.txt").write_text("product\n")
        commit(other, "another product")
        before = product_state(other)
        (self.home.root / "witness" / "demo").symlink_to(other, target_is_directory=True)
        self.assertRefused("symbolic link")
        self.assertEqual(product_state(other), before)
        self.assertNoOperatorEffect("genesis", "keys", "state", "ledgers")

    @unittest.skipIf(os.geteuid() == 0, "root lists every directory; the injected failures below cover this run")
    def test_an_operator_tree_that_cannot_be_read_whole_is_refused(self) -> None:
        """Review df911c0 A-B12: a directory the check cannot list hides a nested repository or a link.

        Plain permissions, no hostile actor: ``witness`` at mode 0300 is traversable but not listable. The
        check refuses before any workspace, key, state or ledger directory exists and before any change to
        the nested product, whether the misconfiguration precedes preparation or appears after the gate.
        """

        witness = self.home.root / "witness"
        nested = init_repo(witness / "demo")
        (nested / "sentinel.txt").write_text("product\n")
        commit(nested, "a product")
        before = product_state(nested)
        self.lock(witness, 0o300)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertFalse(prepared.valid)
        self.assertTrue(any("cannot be listed" in p for p in prepared.problems), prepared.problems)
        self.assertNoOperatorEffect("genesis", "keys", "state", "ledgers")
        self.assertEqual(product_state(nested), before)

        witness.chmod(0o700)
        shutil.rmtree(nested)
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        self.assertTrue(prepared.valid, prepared.problems)
        signature = sshsig(self.private, prepared.message)
        nested = init_repo(witness / "demo")  # appears between the gate and the append
        (nested / "sentinel.txt").write_text("product\n")
        commit(nested, "a product")
        before = product_state(nested)
        witness.chmod(0o300)
        with self.assertRaises(GenesisRefused) as refused:
            admit_genesis(self.home, "demo", signature)
        self.assertTrue(any("cannot be listed" in p for p in refused.exception.problems), refused.exception.problems)
        self.assertNoOperatorEffect("ledgers")
        self.assertEqual([p.name for p in (self.home.root / "state" / "demo").iterdir()], ["writer.lock"],
                         "of the preparation; the refused admission left nothing (Phase H H7R1)")
        self.assertEqual(product_state(nested), before, "no checkpoint entered the nested product")

        witness.chmod(0o700)
        shutil.rmtree(nested)
        (self.home.root / "projects").mkdir()
        other = init_repo(self.home.root / "projects" / "app")
        (other / "sentinel.txt").write_text("product\n")
        commit(other, "another product")
        before = product_state(other)
        (witness / "demo").symlink_to(other, target_is_directory=True)  # the in-home-link sibling
        witness.chmod(0o300)
        with self.assertRaises(GenesisRefused):
            admit_genesis(self.home, "demo", signature)
        self.assertNoOperatorEffect("ledgers")
        self.assertEqual([p.name for p in (self.home.root / "state" / "demo").iterdir()], ["writer.lock"],
                         "of the preparation; the refused admission left nothing (Phase H H7R1)")
        self.assertEqual(product_state(other), before)
        witness.chmod(0o700)
        (witness / "demo").unlink()
        (witness / "demo").mkdir()  # as the preparation left it: an admission never makes it (Phase H H3R8)
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED", "the clean control")
        self.assertEqual(product_state(other), before)

    @unittest.skipIf(os.geteuid() == 0, "root lists every directory; the injected failures below cover this run")
    def test_every_used_tree_is_read_whole(self) -> None:
        """Review df911c0 A-B12 siblings: an unlistable (0300) or unsearchable (0600) directory in any used tree
        refuses, though it hides only a link out of the home."""

        outside = self.root / "outside"
        outside.mkdir()
        for tree in ("genesis/demo", "state/demo", "keys/admission", "ledgers/demo.git", "witness"):
            for mode, fragment in ((0o300, "cannot be listed"), (0o600, "cannot be examined")):
                with self.subTest(tree=tree, mode=oct(mode)):
                    hidden = self.home.root / tree / "hidden"
                    hidden.mkdir(parents=True)
                    (hidden / "planted").symlink_to(outside, target_is_directory=True)
                    hidden.chmod(mode)
                    try:
                        with self.assertRaises(HomeRefused) as refused:
                            self.home.check("demo")
                        self.assertIn(fragment, str(refused.exception))
                        prepared = prepare_genesis(self.spec(), self.home, self.trees)
                        self.assertFalse(prepared.valid)
                        self.assertTrue(any(fragment in p for p in prepared.problems), prepared.problems)
                    finally:
                        hidden.chmod(0o700)
                        shutil.rmtree(self.home.root)
        self.assertEqual(list(outside.iterdir()), [], "nothing was written outside the home")

    def test_a_failure_to_read_any_used_tree_refuses(self) -> None:
        """Review df911c0 A-B12 at the lower boundary, under any user: listing or examining fails in each used tree.

        The operating system's directory listing and ``lstat`` are made to fail at one named path; the real
        check above them must refuse rather than certify what it did not read.
        """

        trees = ("genesis/demo", "state/demo", "keys/admission", "ledgers/demo.git", "witness")
        real_scandir, real_lstat = os.scandir, os.lstat
        for tree in trees:
            hidden = self.home.root / tree / "hidden"
            hidden.mkdir(parents=True)
            (hidden / "data").write_text("x\n")
        for tree in trees:
            hidden = self.home.root / tree / "hidden"
            for name, target, fragment in (("scandir", hidden, "cannot be listed"),
                                           ("lstat", hidden / "data", "cannot be examined")):
                def failing(path, *args, _real=real_scandir if name == "scandir" else real_lstat, _target=target,
                            **kwargs):
                    if Path(path) == _target:
                        raise PermissionError(13, "Permission denied", str(path))
                    return _real(path, *args, **kwargs)

                with self.subTest(tree=tree, call=name), mock.patch.object(os, name, failing):
                    with self.assertRaises(HomeRefused) as refused:
                        self.home.check("demo")
                    self.assertIn(fragment, str(refused.exception))
        self.home.check("demo")  # every tree reads whole: the same layout passes

    def test_only_directories_and_regular_files_in_the_operator_tree(self) -> None:
        """Review df911c0 A-B12, classification: an entry that is neither file nor directory refuses."""

        (self.home.root / "state" / "demo").mkdir(parents=True)
        os.mkfifo(self.home.root / "state" / "demo" / "pipe")
        self.assertRefused("neither a file nor a directory")

    def test_an_unreadable_baseline_or_policy(self) -> None:
        self.assertRefused("cannot be read", baseline_commit="0" * 40)
        (self.product / ".ssds" / "policy.toml").write_text("schema = 2\n")
        self.assertRefused("policy", baseline_commit=commit(self.product, "bad policy"))

    def test_the_gate_refuses_another_key_other_bytes_and_a_changed_proposal(self) -> None:
        prepared = prepare_genesis(self.spec(), self.home, self.trees)
        intruder, _ = human_key(self.root, "intruder")
        for name, signature in (("another key", sshsig(intruder, prepared.message)),
                                ("other bytes", sshsig(self.private, prepared.message + b"x")),
                                ("another namespace", sshsig(self.private, prepared.message, namespace="git"))):
            with self.subTest(name):
                with self.assertRaises(GenesisRefused):
                    admit_genesis(self.home, "demo", signature)
                self.assertFalse(self.home.ledger_repository("demo").exists())
        signature = sshsig(self.private, prepared.message)
        proposal = prepared.workspace / "proposal.json"
        original = proposal.read_bytes()
        proposal.write_bytes(original.replace(b'"demo-project"', b'"other-project"'))
        with self.assertRaises(GenesisRefused):
            admit_genesis(self.home, "demo", signature)
        self.assertFalse(self.home.ledger_repository("demo").exists())
        proposal.write_bytes(original)
        self.assertEqual(admit_genesis(self.home, "demo", signature).qualification, "QUALIFIED")


if __name__ == "__main__":
    unittest.main()
