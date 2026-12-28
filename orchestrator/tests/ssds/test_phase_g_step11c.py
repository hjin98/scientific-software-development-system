"""Phase G step 11c: the pilot genesis preparer on fixtures (plan §3.9, GR48-GR50; SD-109, SD-333, SD-334).

The pilot repository is 11b's, built from its ``Upstream`` fixture. Expected values come from the inputs: the map's
rows, the operator's key, ``PROTOCOL-RELEASE-STATE.yaml`` read with ``yaml.safe_load``. Every refusal leaves the
pilot home's file tree unchanged and leaves no summary. The default home ``~/.ssds`` is always a scratch directory
here: ``HOME`` and the password database's home directory are both pointed into the test's own folder.
"""

from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import yaml

from ssds.admission.genesis import genesis_digest, prepare_genesis, GenesisSpec, AdmissionHome
from ssds.content import read_tree
from ssds.derivation import ReconstructionStatus, consequences, derive, reconstruction_status
from ssds.ledger.read import human_key_id, read_chain

from ._fixtures import git, human_key, manifest, sshsig
from .test_phase_g_step11a import run
from .test_phase_g_step11b import SCRIPTS, Upstream, clone_boundary, pilot_replay


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


pilot_genesis = _load("pilot_genesis")
REPOSITORY = SCRIPTS.parents[1]
ACCEPTED = yaml.safe_load((REPOSITORY / "PROTOCOL-RELEASE-STATE.yaml").read_text())["accepted_current"]["version"]
LEDGER = "pilot"
UNGOVERNED = {"*": {"mode": "UNGOVERNED"}}


def listing(root: Path):
    """The file tree under ``root``: every path with its type and contents (a link's target). ``None`` if absent."""

    if not os.path.lexists(root):
        return None
    found = {}
    for directory, names, files in os.walk(root, followlinks=False):
        for name in names + files:
            path = Path(directory) / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                found[rel] = ("link", os.readlink(path))
            elif path.is_dir():
                found[rel] = ("dir",)
            else:
                found[rel] = ("file", path.read_bytes())
    return found


class Pilot(Upstream):
    """11b's upstream, a built pilot repository, a dedicated home, the pilot key and a live ledger's key."""

    def setUp(self) -> None:
        super().setUp()
        self.assertEqual(self.build(), 0)
        self.pilot_home = self.root / "pilot-home"
        self.plain_home = self.root / "home"  # HOME: the default home is self.plain_home / ".ssds"
        self.plain_home.mkdir()
        self.pw_home = self.root / "pw-home"  # the password database's home directory
        self.pw_home.mkdir()
        self.pilot_private, self.pilot_public = human_key(self.root, "ssds-pilot")
        self.pubfile = self.root / "ssds-pilot.pub"
        self.live_private, live_public = human_key(self.root, "live-ledger")
        self.livefile = self.root / "live-ledger.pub"
        self.summary = self.root / "summary.json"
        self.out = ""
        self.err = ""

    # -- the environment ---------------------------------------------------------------------------------------------
    @contextlib.contextmanager
    def env(self, home: Path | str | None = None, *, pw: Path | None = None, unset: bool = False, **extra: str):
        values = {"HOME": str(self.plain_home), **extra}
        if not unset:
            values["SSDS_HOME"] = str(self.pilot_home if home is None else home)
        patched = {k: v for k, v in os.environ.items() if k != "SSDS_HOME"}
        patched.update(values)
        record = SimpleNamespace(pw_dir=str(pw or self.pw_home))
        with mock.patch.dict(os.environ, patched, clear=True), \
                mock.patch.object(pilot_genesis.pwd, "getpwuid", return_value=record):
            yield

    def tool(self, argv: list[str]) -> int:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = pilot_genesis.main(argv)
        self.out, self.err = out.getvalue(), err.getvalue()
        return code

    def prepare_argv(self, **change) -> list[str]:
        values = {"--source": self.source, "--pilot": self.pilot, "--map": self.map, "--ssds": self.ssds,
                  "--project": "demo-pilot", "--ledger-id": LEDGER, "--protocol": ACCEPTED,
                  "--public-key": self.pubfile, "--summary": self.summary}
        values.update({"--" + k.replace("_", "-"): v for k, v in change.items() if k != "exclude"})
        argv = ["prepare"]
        for name, value in values.items():
            argv += [name, str(value)]
        for path in change.get("exclude", [self.livefile]):
            argv += ["--exclude-key", str(path)]
        return argv

    def prepare(self, home=None, **change) -> int:
        with self.env(home):
            return self.tool(self.prepare_argv(**change))

    def sign(self) -> Path:
        message = (self.pilot_home / "genesis" / LEDGER / "approval-message.txt").read_bytes()
        path = self.root / f"approval-{len(list(self.root.glob('approval-*')))}.sig"
        path.write_text(sshsig(self.pilot_private, message))
        return path

    def admit(self, pilot: Path | None = None, signature: Path | None = None) -> int:
        with self.env():
            return self.tool(["admit", "--pilot", str(pilot or self.pilot), "--ledger-id", LEDGER,
                              "--signature", str(signature or self.sign())])

    def derive_(self, pilot: Path | None = None) -> int:
        with self.env():
            return self.tool(["derive", "--pilot", str(pilot or self.pilot), "--ledger-id", LEDGER])

    def workspace(self, name: str) -> dict:
        return json.loads((self.pilot_home / "genesis" / LEDGER / name).read_bytes())

    def admitted(self) -> bool:
        return os.path.lexists(self.pilot_home / "ledgers" / f"{LEDGER}.git")

    def other_pilot(self, label: str, policy: bytes | None = None, manifest_bytes: bytes | None = None):
        """A second pilot from the same upstream, with its own ``.ssds`` directory, map and paths."""

        ssds = self.root / f"ssds-{label}"
        shutil.copytree(self.ssds, ssds)
        if policy is not None:
            (ssds / "policy.toml").write_bytes(policy)
        if manifest_bytes is not None:
            (ssds / "manifest.toml").write_bytes(manifest_bytes)
        pilot, map_ = self.root / f"pilot-{label}.git", self.root / f"pilot-{label}.map"
        self.assertEqual(self.build(pilot=pilot, map_=map_, ssds=ssds), 0)
        return pilot, map_, ssds

    def forged(self, label: str, change) -> Path:
        rows = self.rows()
        change(rows)
        path = self.root / f"{label}.map"
        path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        return path

    def fresh(self, label: str) -> Path:
        copy = self.root / f"p-{label}.git"
        shutil.copytree(self.pilot, copy, symlinks=True)
        return copy


@unittest.skipUnless(shutil.which("ssh-keygen"), "ssh-keygen signs the human gate")
class HonestPath(Pilot):
    """(1) prepare, sign, admit, derive; both manifest forms; then one pilot commit absorbed."""

    def check_form(self, pilot: Path, map_: Path, ssds: Path, home: Path, summary: Path, subjects: set[str]) -> None:
        self.pilot_home = home
        self.assertEqual(self.prepare(pilot=pilot, map=map_, ssds=ssds, summary=summary), 0, self.err + self.out)
        rows = self.rows(map_)
        header, row0 = rows[0], rows[1]
        report, proposal, source = self.workspace("report.json"), self.workspace("proposal.json"), \
            self.workspace("source.json")
        self.assertTrue(report["valid"], report["problems"])
        fields = proposal["fields"]
        self.assertEqual(fields["modes"], UNGOVERNED)
        self.assertEqual(fields["baseline_commit"], row0["pilot"])
        self.assertEqual(proposal["governs"], {"mode": "LEGACY", "protocol": ACCEPTED})
        self.assertEqual(fields["trust_roots"]["human_keys"],
                         [{"id": human_key_id(self.pilot_public), "public_key": self.pilot_public}])
        self.assertEqual(fields["trust_roots"]["dispatcher_keys"], [])
        self.assertNotIn("repositories", fields)
        self.assertEqual(source["product_repository"], str(pilot.resolve()))
        shown = json.loads(summary.read_text())
        self.assertEqual(shown["genesis_digest"], genesis_digest(proposal))
        self.assertEqual(shown["genesis_digest"], report["genesis_digest"])
        self.assertEqual(shown["approval_message"], str(home / "genesis" / LEDGER / "approval-message.txt"))
        self.assertEqual(shown["baseline"], {"pilot": row0["pilot"], "upstream": row0["upstream"]})
        self.assertEqual(shown["map"], header)
        self.assertEqual(shown["pilot_repository"], str(pilot.resolve()))
        self.assertEqual((shown["ledger_id"], shown["project"], shown["protocol"]), (LEDGER, "demo-pilot", ACCEPTED))
        self.assertEqual(shown["subjects"], {s: "UNGOVERNED" for s in subjects})
        self.assertEqual(shown["human_key"]["id"], human_key_id(self.pilot_public))
        self.assertEqual((shown["dispatcher_keys"], shown["repositories"]), ([], None))
        self.assertIn(json.dumps(shown, indent=2, sort_keys=True), self.out, "prepare prints the summary")

        self.assertEqual(self.admit(pilot=pilot), 0, self.err + self.out)
        derived = json.loads((home / "genesis" / LEDGER / "derivation.json").read_text())
        self.assertTrue(derived["current_assertion"], derived["assertion_withheld"])
        self.assertEqual(set(derived["subjects"]), subjects)
        chain = read_chain(home / "ledgers" / f"{LEDGER}.git", LEDGER)
        support = derive(chain, lambda c: read_tree(pilot, c))
        for subject in sorted(subjects):
            with self.subTest(subject=subject):
                self.assertEqual(derived["subjects"][subject]["mode"], "UNGOVERNED")
                self.assertEqual(reconstruction_status(support, subject), ReconstructionStatus("OPAQUE"))
        self.assertEqual(self.derive_(pilot=pilot), 0, self.err + self.out)

        from ssds.cli import Composition

        self.assertEqual(self.advance(pilot=pilot, map_=map_), 0)
        with self.env(home):
            served = Composition(LEDGER, pilot).serve("pilot")
        self.assertEqual((served["absorbed"], served["obs"]), (True, rows[2]["pilot"]))

    def test_coarse_regions_plus_the_reserved_leaves(self) -> None:
        leaves = set(pilot_replay.baseline_structure(read_tree(self.pilot, self.rows()[1]["pilot"]),
                                                     ".ssds/manifest.toml").subjects)
        self.assertIn("code", leaves)
        self.check_form(self.pilot, self.map, self.ssds, self.pilot_home, self.summary, leaves)

    def test_the_reserved_leaves_alone(self) -> None:
        pilot, map_, ssds = self.other_pilot("leaves", manifest_bytes=manifest(""))
        subjects = set(pilot_replay.baseline_structure(read_tree(pilot, self.rows(map_)[1]["pilot"]),
                                                       ".ssds/manifest.toml").subjects)
        self.assertNotIn("code", subjects)
        self.check_form(pilot, map_, ssds, self.root / "home-leaves", self.root / "summary-leaves.json", subjects)


class Refusals(Pilot):
    """(2) each refusal before any effect: the home's file tree is unchanged and no summary is written."""

    def assert_refused(self, label: str, home=None, *, code: int = 2, summary: Path | None = None,
                       reason: str | None = None, **change) -> None:
        where = Path(home) if home is not None else self.pilot_home
        before = listing(where)
        summary = summary or self.summary
        existed = os.path.lexists(summary)
        got = self.prepare(home, summary=summary, **change)
        self.assertEqual(got, code, f"{label}: {self.out} {self.err}")
        self.assertEqual(listing(where), before, f"{label}: the home's file tree is unchanged")
        self.assertEqual(os.path.lexists(summary), existed, f"{label}: no summary")
        if reason is not None:
            self.assertIn(reason, self.err, f"{label}: refused for its own reason")

    def test_the_home_is_set(self) -> None:
        for label, value in (("unset", None), ("empty", "")):
            with self.subTest(label):
                with self.env(value, unset=value is None):
                    self.assertEqual(self.tool(self.prepare_argv()), 2)
                self.assertIn("SSDS_HOME", self.err)
                self.assertFalse(self.summary.exists())
        garbage = self.root / "garbage-first.pub"
        garbage.write_text("not a key\n")
        with self.env(unset=True):
            self.assertEqual(self.tool(self.prepare_argv(public_key=garbage, protocol="0.0.0")), 2)
        self.assertIn("SSDS_HOME", self.err, "GR48's checks come before the key and protocol checks")

    def test_the_default_home_equal_inside_or_containing(self) -> None:
        for label, base in (("HOME", self.plain_home), ("password database", self.root / "other-pw")):
            default = base / ".ssds"
            default.mkdir(parents=True, exist_ok=True)
            (default / "genesis").mkdir(exist_ok=True)
            homes = {"equal": default, "inside": default / "pilot", "containing": base}
            for case, home in homes.items():
                with self.subTest(source=label, case=case):
                    pw = self.pw_home if label == "HOME" else base
                    before = listing(base)
                    with self.env(home, pw=pw):
                        self.assertEqual(self.tool(self.prepare_argv()), 2, self.out)
                    self.assertIn("default home", self.err)
                    self.assertEqual(listing(base), before)
                    self.assertFalse(self.summary.exists())

    def test_a_link_to_the_default_home(self) -> None:
        default = self.plain_home / ".ssds"
        default.mkdir()
        link = self.root / "link-home"
        link.symlink_to(default)
        self.assert_refused("a symlink to the default home", link)
        self.assertIn("default home", self.err)

    def test_the_same_directory_by_device_and_inode(self) -> None:
        """A second path to the default home that ``resolve`` does not unmask (a bind mount, which no fixture can
        make): ``Path.resolve`` is mocked to leave it as it is."""

        default = self.plain_home / ".ssds"
        default.mkdir()
        bind = self.root / "bind-home"
        bind.symlink_to(default)
        original = Path.resolve

        def resolve(path, strict=False):
            if path == bind or bind in path.parents:
                return path
            return original(path, strict=strict)

        alias = self.root / "alias-home"  # a second path to the directory holding the default home
        alias.symlink_to(self.plain_home)
        original_resolve = resolve

        def resolve_both(path, strict=False):
            if path == alias or alias in path.parents:
                return path
            return original_resolve(path, strict=strict)

        with mock.patch.object(Path, "resolve", resolve_both):
            self.assert_refused("the same directory by device and inode", bind,
                                reason="is (the same directory by device and inode)")
            self.assert_refused("inside it by device and inode", bind / "pilot",
                                reason="lies inside (by device and inode)")
            self.assert_refused("containing it by device and inode", alias, reason="contains (by device and inode)")
            with mock.patch.object(pilot_genesis, "_identity", lambda path: None):
                self.prepare(bind)
            self.assertNotIn("default home", self.err, "the mutant without the comparison does not see it")

    def test_another_ledgers_entry(self) -> None:
        entries = {("ledgers",): "other.git", ("witness",): "other", ("genesis",): "other", ("state",): "other",
                   ("keys", "admission"): "other.ed25519", ("keys", "dispatcher"): "other.ed25519"}
        for parts, name in entries.items():
            with self.subTest(directory="/".join(parts)):
                home = self.root / ("home-" + "-".join(parts))
                place = home.joinpath(*parts)
                place.mkdir(parents=True)
                if name.endswith(".ed25519"):
                    (place / name).write_bytes(b"key\n")
                else:
                    (place / name).mkdir()
                self.assert_refused(f"another ledger in {parts}", home)
                self.assertIn("another ledger", self.err)

    @unittest.skipUnless(shutil.which("ssh-keygen"), "ssh-keygen signs the human gate")
    def test_an_existing_ledger_or_witness(self) -> None:
        self.assertEqual(self.prepare(), 0, self.err)
        self.assertEqual(self.admit(), 0, self.err + self.out)
        report = (self.pilot_home / "genesis" / LEDGER / "report.json").read_bytes()
        self.assert_refused("prepare after admit", summary=self.root / "again.json", reason="pilot.git exists")
        self.assertEqual((self.pilot_home / "genesis" / LEDGER / "report.json").read_bytes(), report)
        witness_only = self.root / "home-witness"
        folder = witness_only / "witness" / LEDGER
        folder.mkdir(parents=True)
        (folder / "a file").touch()
        self.assert_refused("a witness of this ledger", witness_only, summary=self.root / "w.json",
                            reason=f"witness/{LEDGER} exists")
        (folder / "a file").unlink()  # an empty one is what a stopped preparation leaves (Phase H H3R8)
        self.assertEqual(self.prepare(witness_only, summary=self.root / "w.json"), 0, self.err)

    def test_inputs_inside_the_home(self) -> None:
        h = self.root / "h-summary"
        h.mkdir()
        self.assert_refused("--summary in the home", h, summary=h / "s.json")
        h = self.root / "h-map"
        h.mkdir()
        shutil.copy(self.map, h / "pilot.map")
        self.assert_refused("--map in the home", h, map=h / "pilot.map")
        h = self.root / "h-ssds"
        shutil.copytree(self.ssds, h / "ssds")
        self.assert_refused("--ssds in the home", h, ssds=h / "ssds")
        h = self.root / "h-pilot"
        h.mkdir()
        self.assertEqual(self.build(pilot=h / "pilot.git", map_=self.root / "h-pilot.map"), 0)
        self.assert_refused("--pilot in the home", h, pilot=h / "pilot.git", map=self.root / "h-pilot.map")

    def test_the_summary_place(self) -> None:
        for label, place in (("the source", self.source / "s.json"), ("the pilot", self.pilot / "s.json"),
                             ("the --ssds directory", self.ssds / "s.json")):
            with self.subTest(label):
                self.assert_refused(f"--summary in {label}", summary=place)
                self.assertIn(label, self.err)
        exists = self.root / "exists.json"
        exists.write_text("kept\n")
        self.assert_refused("an existing summary", summary=exists)
        self.assertEqual(exists.read_text(), "kept\n")

    def test_the_summary_in_a_default_home(self) -> None:
        for label, base in (("HOME", self.plain_home), ("password database", self.pw_home)):
            with self.subTest(label):
                (base / ".ssds").mkdir()
                self.assert_refused(f"--summary in the default home from {label}", summary=base / ".ssds" / "s.json",
                                    reason="the default home")

    def test_the_temporary_directory_inside_the_pilot_or_source(self) -> None:
        self.pilot_home.mkdir()
        (self.plain_home / ".ssds").mkdir()
        for label, place in (("the pilot", self.pilot), ("the source", self.source),
                             ("the SSDS home", self.pilot_home), ("the default home", self.plain_home / ".ssds")):
            with self.subTest(label), mock.patch.object(tempfile, "tempdir", str(place)):
                self.assert_refused(f"the temporary directory in {label}", reason=f"inside {label}")

    def test_the_temporary_directory_is_not_probed(self) -> None:
        """``gettempdir`` writes a probe file into the directory it tests; the check reads the candidate without it."""

        with mock.patch.object(tempfile, "tempdir", None), \
                mock.patch.object(tempfile, "gettempdir", side_effect=AssertionError("probed")), \
                mock.patch.dict(os.environ, {"TMPDIR": str(self.pilot)}):
            before = clone_boundary.fingerprint(self.pilot)
            self.assert_refused("TMPDIR in the pilot, unprobed", reason="inside the pilot")
            self.assertEqual(clone_boundary.fingerprint(self.pilot), before)

    def test_no_accepted_version(self) -> None:
        with mock.patch.object(pilot_genesis, "accepted_protocol", side_effect=SystemExit("no accepted_current")):
            self.assert_refused("no accepted-current version", reason="no accepted_current")

    def test_the_operator_directory_one_byte_away(self) -> None:
        changed = self.root / "ssds-changed"
        shutil.copytree(self.ssds, changed)
        (changed / "policy.toml").write_bytes((changed / "policy.toml").read_bytes() + b"\n")
        self.assert_refused("--ssds one byte away", ssds=changed)
        self.assertIn("ssds_tree", self.err)

    def test_an_edited_map(self) -> None:
        other = self.ids["s1"]
        cases = {
            "ssds_tree": lambda rows: rows[0].update(ssds_tree="3" * 40),
            "upstream-row-0": lambda rows: rows[1].update(upstream=other),
            "upstream-later-row": lambda rows: rows[4].update(upstream=other),
        }
        for label, change in cases.items():
            with self.subTest(label):
                self.assert_refused(f"a map with an edited {label}", map=self.forged(label, change))

    def test_the_branch_moved(self) -> None:
        self.assertEqual(self.advance(), 0)
        self.assert_refused("refs/heads/pilot past the baseline")
        self.assertIn("not the baseline", self.err)

    def test_pilots_clone_boundary_refuses(self) -> None:
        cases = {}
        for name in ("objects/info/alternates", "info/grafts", "shallow"):
            copy = self.fresh(name.replace("/", "-"))
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            (copy / name).write_text("\n")
            cases[name] = copy
        top = self.fresh("top-link")
        (top / "link").symlink_to(self.root)
        cases["a top-level symlink"] = top
        objects = self.fresh("objects-link")
        shutil.move(objects / "objects", self.root / "elsewhere-objects")
        (objects / "objects").symlink_to(self.root / "elsewhere-objects")
        cases["objects is a symlink"] = objects
        inner = self.fresh("inner-link")
        (inner / "refs" / "heads" / "link").symlink_to(self.root / "outside.txt")
        cases["an inner symlink"] = inner
        nonbare = self.root / "nonbare"
        git(self.root, "clone", "--quiet", str(self.pilot), str(nonbare))
        cases["a non-bare pilot"] = nonbare
        clone_boundary.check_bare(inner)  # control: check_bare alone accepts the inner symlink
        for label, pilot in cases.items():
            with self.subTest(label):
                self.assert_refused(label, pilot=pilot)

    def test_the_protocol(self) -> None:
        self.assert_refused("--protocol differing", protocol="0.0.0")
        self.assertIn("accepted-current", self.err)

    def test_the_keys(self) -> None:
        self.pubfile.write_text(self.pilot_public + "\n")
        recommented = self.root / "recommented.pub"
        recommented.write_text(" ".join(self.pilot_public.split()[:2]) + " another-comment\n")
        self.assertNotEqual(recommented.read_text().strip(), self.pilot_public)
        self.assert_refused("the key under another comment", exclude=[self.livefile, recommented])
        self.assertIn("GR7", self.err)
        two = self.root / "two.pub"
        two.write_text(self.pilot_public + "\n" + self.livefile.read_text())
        empty = self.root / "empty.pub"
        empty.write_text("\n")
        garbage = self.root / "garbage.pub"
        garbage.write_text("ssh-ed25519 not-base64 x\n")
        for label, path in (("two lines", two), ("empty", empty), ("garbage", garbage)):
            with self.subTest(public=label):
                self.assert_refused(f"a public key file with {label}", public_key=path)
            with self.subTest(exclude=label):
                self.assert_refused(f"an --exclude-key with {label}", exclude=[path])
        with self.env(), self.assertRaises(SystemExit) as stopped, \
                contextlib.redirect_stderr(io.StringIO()):
            pilot_genesis.main(self.prepare_argv(exclude=[]))
        self.assertEqual(stopped.exception.code, 2, "--exclude-key is required")
        self.assertFalse(os.path.lexists(self.pilot_home))

    def test_the_defence_in_depth_checks_alone(self) -> None:
        """A passing ``verify`` implies the line and the baseline ``.ssds`` checks; each is still checked alone."""

        self.assertEqual(pilot_replay.verify(self.source, self.pilot, self.map), [])
        recorded = pilot_replay.read_map(self.map)
        pilot_genesis.check_line(self.pilot, recorded.rows)
        with self.assertRaises(pilot_replay.Refused):
            pilot_genesis.check_line(self.pilot, recorded.rows[:-1])
        baseline, tree = recorded.rows[0]["pilot"], recorded.header["ssds_tree"]
        pilot_genesis.check_baseline_ssds(self.pilot, baseline, tree)
        with self.assertRaises(pilot_replay.Refused):
            pilot_genesis.check_baseline_ssds(self.pilot, baseline, "4" * 40)


@unittest.skipUnless(shutil.which("ssh-keygen"), "ssh-keygen signs the human gate")
class AdmitAndDerive(Pilot):
    """(2) for ``admit`` and ``derive``: nothing is admitted in any refusal."""

    def setUp(self) -> None:
        super().setUp()
        self.assertEqual(self.prepare(), 0, self.err)

    def test_another_pilot_path(self) -> None:
        copy = self.root / "copy.git"
        shutil.copytree(self.pilot, copy)
        self.assertEqual(self.admit(pilot=copy), 2)
        self.assertIn("not the pilot prepared", self.err)
        self.assertFalse(self.admitted())

    def test_the_branch_moved_before_admit(self) -> None:
        self.assertEqual(self.advance(), 0)
        self.assertEqual(self.admit(), 2)
        self.assertIn("not the baseline", self.err)
        self.assertFalse(self.admitted())

    def test_a_stale_proposal(self) -> None:
        signature = self.sign()
        pilot, map_, ssds = self.other_pilot("bad-policy", policy=b"schema = [\n")
        self.assertEqual(self.prepare(pilot=pilot, map=map_, ssds=ssds, summary=self.root / "s2.json"), 1)
        self.assertFalse((self.root / "s2.json").exists(), "a refused genesis leaves no summary")
        self.assertFalse(self.workspace("report.json")["valid"])
        self.assertEqual(self.admit(signature=signature), 2)
        self.assertIn("not a valid report", self.err)
        self.assertFalse(self.admitted())

    def test_a_report_naming_another_digest(self) -> None:
        path = self.pilot_home / "genesis" / LEDGER / "report.json"
        report = json.loads(path.read_text())
        path.write_text(json.dumps({**report, "genesis_digest": "sha256:" + "0" * 64}))
        self.assertEqual(self.admit(), 2)
        self.assertFalse(self.admitted())

    def test_a_linked_genesis_directory(self) -> None:
        workspace = self.pilot_home / "genesis" / LEDGER
        moved = self.root / "moved-workspace"
        shutil.move(workspace, moved)
        workspace.symlink_to(moved)
        with mock.patch.object(pilot_genesis.json, "loads", side_effect=AssertionError("read")) as loads:
            self.assertEqual(self.admit(signature=self.root / "unused.sig"), 2)
        loads.assert_not_called()
        self.assertIn("symbolic link", self.err)
        self.assertFalse(self.admitted())

    def test_a_link_planted_in_the_pilot(self) -> None:
        link = self.pilot / "refs" / "heads" / "link"
        link.symlink_to(self.root / "outside.txt")
        self.assertEqual(self.admit(), 2)
        self.assertIn("symlink in the clone", self.err)
        self.assertFalse(self.admitted())
        link.unlink()
        self.assertEqual(self.admit(), 0, self.err + self.out)
        link.symlink_to(self.root / "outside.txt")
        self.assertEqual(self.derive_(), 2)
        self.assertIn("symlink in the clone", self.err)

    def test_derive_with_another_pilot_path(self) -> None:
        self.assertEqual(self.admit(), 0, self.err + self.out)
        copy = self.root / "copy.git"
        shutil.copytree(self.pilot, copy)
        self.assertEqual(self.derive_(pilot=copy), 2)
        self.assertIn("not the pilot prepared", self.err)


@unittest.skipUnless(shutil.which("ssh-keygen"), "ssh-keygen signs the human gate")
class Unchanged(Pilot):
    """(3) ``clone_boundary`` snapshots of the pilot and the source compare equal around each subcommand."""

    def bracket(self, label: str, action) -> int:
        snaps = {}
        for name, repo in (("pilot", self.pilot), ("source", self.source)):
            snaps[name] = self.root / f"{label}-{name}.json"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(repo), "--out",
                                                      str(snaps[name])]), 0)
        code = action()
        for name, repo in (("pilot", self.pilot), ("source", self.source)):
            with contextlib.redirect_stdout(io.StringIO()) as shown:
                self.assertEqual(clone_boundary.main(["compare", "--repository", str(repo), "--before",
                                                      str(snaps[name])]), 0, f"{label}: {shown.getvalue()}")
        return code

    def test_prepare_admit_and_derive(self) -> None:
        self.assertEqual(self.bracket("prepare", self.prepare), 0, self.err)
        signature = self.sign()
        self.assertEqual(self.bracket("admit", lambda: self.admit(signature=signature)), 0, self.err + self.out)
        self.assertEqual(self.bracket("derive", self.derive_), 0, self.err + self.out)


@unittest.skipUnless(shutil.which("ssh-keygen"), "ssh-keygen signs the human gate")
class Hostility(Pilot):
    """(4) 11a's repository-local vectors and the partial-clone configuration planted in the pilot, and a hostile
    ``HOME``: nothing fires under ``prepare``, ``admit`` or ``derive``."""

    def test_nothing_fires(self) -> None:
        self.plant(self.pilot, self.root / "hooks-pilot")
        uploadpack = self.script(self.root / "bin" / "lazy", "lazy-fetch", run_args=True)
        for key, value in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"),
                           ("remote.origin.promisor", "true"), ("remote.origin.url", f"file://{self.source}"),
                           ("remote.origin.uploadpack", f"{uploadpack} git-upload-pack")):
            git(self.root, "config", "--file", str(self.pilot / "config"), key, value)
        run(self.pilot, "update-ref", "refs/control", self.head_of())
        run(self.pilot, "cat-file", "-e", "2" * 40 + "^{tree}")
        fired = self.fired()
        for marker in ("hook-reference-transaction", "lazy-fetch"):
            self.assertIn(marker, fired, f"control: {marker} fires without the hardening")
        run(self.pilot, "update-ref", "-d", "refs/control")
        self.clear()
        hostile = {"HOME": str(self.user_home)}
        self.assertIn("packObjectsHook", (self.user_home / ".gitconfig").read_text())
        self.assertIn("fsmonitor", (self.user_home / ".gitconfig").read_text())
        with self.hostile_home():
            with self.env(**hostile):
                self.assertEqual(self.tool(self.prepare_argv()), 0, self.err + self.out)
            signature = self.sign()
            with self.env(**hostile):
                self.assertEqual(self.tool(["admit", "--pilot", str(self.pilot), "--ledger-id", LEDGER,
                                            "--signature", str(signature)]), 0, self.err + self.out)
                self.assertEqual(self.tool(["derive", "--pilot", str(self.pilot), "--ledger-id", LEDGER]), 0,
                                 self.err + self.out)
        self.assertEqual(self.fired(), [], "nothing fires")


class Structure(unittest.TestCase):
    """(4) structural: no process module, Git only through the hardened owners, two names from shadow_genesis."""

    @staticmethod
    def problems(source: str) -> list[str]:
        """What the tool may not do: a process module, a plain import of a script module (whose other names, such
        as ``shadow_genesis.resolve_commit``, would then be reachable), any name but ``accepted_protocol`` and
        ``write_derivation`` from ``shadow_genesis``, any mention of ``resolve_commit`` or ``subprocess``, a literal
        Git command, or an ``os`` process call."""

        found = []
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".")[0] in ("subprocess", "pty", "multiprocessing", "shadow_genesis",
                                                     "pilot_replay", "clone_boundary", "importlib"):
                        found.append(f"import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                names = {a.name for a in node.names}
                if node.module in ("subprocess", "pty", "multiprocessing", "importlib"):
                    found.append(f"from {node.module}")
                if node.module == "shadow_genesis" and names != {"accepted_protocol", "write_derivation"}:
                    found.append(f"from shadow_genesis import {sorted(names)}")
            elif isinstance(node, ast.Name) and node.id in ("resolve_commit", "subprocess", "__import__"):
                found.append(node.id)
            elif isinstance(node, ast.Attribute):
                if node.attr in ("resolve_commit", "subprocess"):
                    found.append(node.attr)
                if isinstance(node.value, ast.Name) and node.value.id == "os" \
                        and node.attr.startswith(("system", "popen", "exec", "spawn", "fork")):
                    found.append(f"os.{node.attr}")
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                if node.value.strip() == "git" or "resolve_commit" in node.value:
                    found.append(repr(node.value))
        return found

    def test_imports_and_calls(self) -> None:
        source = (SCRIPTS / "pilot_genesis.py").read_text()
        self.assertEqual(self.problems(source), [])
        imported = {a.name for node in ast.walk(ast.parse(source)) if isinstance(node, ast.ImportFrom)
                    and node.module == "pilot_replay" for a in node.names}
        self.assertTrue({"git", "text"} <= imported)
        anchor = "def branch_of(pilot: Path) -> str:\n    return text(pilot, "
        self.assertIn(anchor, source)
        mutants = {
            "plain import and resolve_commit": source.replace("import argparse\n", "import argparse\nimport shadow_genesis\n")
            .replace(anchor, "def branch_of(pilot: Path) -> str:\n    return shadow_genesis.resolve_commit(pilot, PILOT_BRANCH)\n"
                     "    return text(pilot, "),
            "resolve_commit from shadow_genesis": source.replace("import accepted_protocol, write_derivation",
                                                                 "import accepted_protocol, resolve_commit, write_derivation"),
            "subprocess": source.replace("import argparse\n", "import argparse\nimport subprocess\n"),
            "getattr": source.replace(anchor, "def branch_of(pilot: Path) -> str:\n    getattr(sys.modules['shadow_genesis'], "
                                      "'resolve_commit')(pilot, PILOT_BRANCH)\n    return text(pilot, "),
        }
        for label, mutant in mutants.items():
            with self.subTest(label):
                self.assertNotEqual(mutant, source)
                self.assertNotEqual(self.problems(mutant), [], f"the structural check sees {label}")

    def test_importing_shadow_genesis_and_the_tool_runs_no_git(self) -> None:
        import subprocess

        with mock.patch.object(subprocess, "run", side_effect=AssertionError("ran")), \
                mock.patch.object(subprocess, "Popen", side_effect=AssertionError("ran")):
            for name in ("shadow_genesis", "pilot_genesis"):
                spec = importlib.util.spec_from_file_location(f"fresh_{name}", SCRIPTS / f"{name}.py")
                spec.loader.exec_module(importlib.util.module_from_spec(spec))  # type: ignore[union-attr]

    def test_the_default_homes_read_both_sources(self) -> None:
        import pwd

        with mock.patch.dict(os.environ, {"HOME": "/nonexistent/h"}):
            homes = pilot_genesis.default_homes()
        self.assertEqual(homes, [Path("/nonexistent/h/.ssds"), Path(pwd.getpwuid(os.getuid()).pw_dir) / ".ssds"])


@unittest.skipUnless(shutil.which("ssh-keygen"), "ssh-keygen signs the human gate")
class Mutants(Pilot):
    """Each mutant of a check, and the case that kills it: under the mutant the case is no longer refused before
    any effect."""

    def killed(self, label: str, patch, run) -> None:
        """Under the mutant its case is no longer refused by a check here."""

        with patch:
            code = run()
        self.assertNotEqual(code, 2, f"{label}: the mutant is not refused by its case ({self.err})")

    def changes_home(self, label: str, home: Path, patch, **change) -> None:
        before = listing(home)
        with patch:
            self.prepare(home, **change)
        self.assertNotEqual(listing(home), before, f"{label}: under the mutant the home changes")

    def test_the_kill_checks_discriminate(self) -> None:
        """Control: with no mutant, both kill checks fail on their cases, so a passing kill is the mutant's."""

        home = self.root / "home-control"
        (home / "ledgers" / "other.git").mkdir(parents=True)
        with self.assertRaises(AssertionError):
            self.killed("no mutant", contextlib.nullcontext(), lambda: self.prepare(home))
        with self.assertRaises(AssertionError):
            self.changes_home("no mutant", self.pilot_home, contextlib.nullcontext(), protocol="0.0.0")

    def test_the_home_relation_mutants(self) -> None:
        default = self.plain_home / ".ssds"
        default.mkdir()
        for label, home in (("same", default), ("inside", default / "pilot"), ("contains", self.plain_home)):
            with self.subTest(label):
                self.killed(label, mock.patch.object(pilot_genesis, label, lambda *a: None),
                            lambda home=home, label=label: self.prepare(home, summary=self.root / f"s-{label}.json"))

    def test_the_scan_mutants(self) -> None:
        home = self.root / "home-other"
        (home / "ledgers" / "other.git").mkdir(parents=True)
        self.killed("the other-ledger scan", mock.patch.object(pilot_genesis, "check_only_this_ledger",
                                                               lambda *a: None),
                    lambda: self.prepare(home, summary=self.root / "s-other.json"))
        self.assertEqual(self.prepare(summary=self.root / "first.json"), 0, self.err)
        self.assertEqual(self.admit(), 0, self.err + self.out)
        # the genesis owner refuses it then, and writes nothing over the signed attempt's files (Phase H H7R1)
        self.killed("the existing-ledger scan", mock.patch.object(pilot_genesis, "check_no_ledger_yet", lambda *a: None),
                    lambda: self.prepare(summary=self.root / "again.json"))

    def test_the_pilot_and_input_mutants(self) -> None:
        inner = self.fresh("inner-mutant")
        (inner / "refs" / "heads" / "link").symlink_to(self.root / "outside.txt")
        self.killed("fingerprint", mock.patch.object(pilot_genesis, "fingerprint", lambda *a: {}),
                    lambda: self.prepare(self.root / "h1", summary=self.root / "s-h1.json", pilot=inner))

        def no_outside(summary, places):
            if os.path.lexists(summary):
                raise pilot_replay.Refused("exists")

        self.killed("--summary's outside checks", mock.patch.object(pilot_genesis, "check_summary_place",
                                                                    no_outside),
                    lambda: self.prepare(self.root / "h2", pilot=self.fresh("summary-mutant"),
                                        summary=self.root / "p-summary-mutant.git" / "s.json"))
        changed = self.root / "ssds-mutant"
        shutil.copytree(self.ssds, changed)
        (changed / "policy.toml").write_bytes(b"schema = 1\n\n")
        self.killed("the ssds_tree comparison", mock.patch.object(pilot_genesis, "check_ssds_tree", lambda *a: None),
                    lambda: self.prepare(self.root / "h3", summary=self.root / "s-h3.json", ssds=changed))
        forged = self.forged("upstream-mutant", lambda rows: rows[4].update(upstream=self.ids["s1"]))
        self.killed("verify", mock.patch.object(pilot_genesis, "check_verified", lambda *a: None),
                    lambda: self.prepare(self.root / "h4", summary=self.root / "s-h4.json", map=forged))
        recommented = self.root / "recommented.pub"
        recommented.write_text(" ".join(self.pilot_public.split()[:2]) + " another-comment\n")
        self.killed("the key exclusion", mock.patch.object(pilot_genesis, "check_not_excluded", lambda *a: None),
                    lambda: self.prepare(self.root / "h5", summary=self.root / "s-h5.json", exclude=[recommented]))

        def by_text(key_id, excluded):
            for path, _ in excluded:
                if path.read_text().strip() == self.pilot_public:
                    raise pilot_replay.Refused("excluded")

        self.killed("the key exclusion by text", mock.patch.object(pilot_genesis, "check_not_excluded", by_text),
                    lambda: self.prepare(self.root / "h6", summary=self.root / "s-h6.json", exclude=[recommented]))
        self.killed("the protocol comparison", mock.patch.object(pilot_genesis, "check_protocol", lambda p: p),
                    lambda: self.prepare(self.root / "h7", summary=self.root / "s-h7.json", protocol="0.0.0"))
        made = []
        real_temporary = tempfile.TemporaryDirectory

        def recording(*args, **kwargs):
            made.append(real_temporary(*args, **kwargs))
            return made[-1]

        with mock.patch.object(tempfile, "tempdir", str(self.pilot)), \
                mock.patch.object(tempfile, "TemporaryDirectory", recording):
            self.prepare(self.root / "h9", summary=self.root / "s-h9.json")
            self.assertEqual(made, [], "control: refused before any scratch directory is made")
            with mock.patch.object(pilot_genesis, "check_scratch_place", lambda *a: None):
                self.prepare(self.root / "h9", summary=self.root / "s-h9.json")
        self.assertTrue(any(self.pilot.resolve() in Path(t.name).resolve().parents for t in made),
                        "under the mutant verify's rebuild is made inside the pilot, where clone_boundary cannot see it")
        self.assertEqual(self.advance(), 0)
        self.killed("the branch-at-baseline check", mock.patch.object(pilot_genesis, "check_branch",
                                                                      lambda *a: None),
                    lambda: self.prepare(self.root / "h8", summary=self.root / "s-h8.json"))

    def test_the_report_digest_mutant(self) -> None:
        self.assertEqual(self.prepare(), 0, self.err)
        signature = self.sign()
        pilot, map_, ssds = self.other_pilot("bad-policy-mutant", policy=b"schema = [\n")
        self.assertEqual(self.prepare(pilot=pilot, map=map_, ssds=ssds, summary=self.root / "s2.json"), 1)
        self.killed("admit's report check", mock.patch.object(pilot_genesis, "check_report", lambda *a: None),
                    lambda: self.admit(signature=signature))
        self.assertTrue(self.admitted(), "under the mutant the stale proposal is admitted")

    def test_refusing_only_after_prepare_genesis(self) -> None:
        original = pilot_genesis.precheck_prepare

        def late(args):
            root = Path(os.environ["SSDS_HOME"])
            spec = GenesisSpec(project=args.project, ledger_id=args.ledger_id,
                               product_repository=args.pilot.resolve(), baseline_commit=self.rows()[1]["pilot"],
                               human_keys=(self.pilot_public,), protocol=args.protocol, modes=UNGOVERNED)
            prepare_genesis(spec, AdmissionHome(root), lambda c: read_tree(args.pilot, c))
            return original(args)

        self.changes_home("refusing after prepare_genesis", self.pilot_home,
                                mock.patch.object(pilot_genesis, "precheck_prepare", late), protocol="0.0.0")


if __name__ == "__main__":
    unittest.main()
