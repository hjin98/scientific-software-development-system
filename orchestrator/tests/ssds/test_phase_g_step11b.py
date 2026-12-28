"""Phase G step 11b: the derived pilot repository, built, advanced and verified on fixtures (plan §3.9, GR44-GR47;
SD-334).

The upstream fixture is written with Git's plumbing so each commit's raw bytes are known exactly: an empty committer
name, a ``-0000`` offset, an ``encoding ISO-8859-1`` header with a Latin-1 message, an unknown header with a
continuation line, a message without a trailing newline, ``gpgsig`` and ``gpgsig-sha256`` signatures, a merge
carrying a ``mergetag``, a gitlink, a ``.ssds`` in a subdirectory, a new top-level region and an empty commit. The
expected pilot bytes are assembled from those same pieces, never from the tool's own parser.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from ssds.admission.genesis import admit_genesis, prepare_genesis
from ssds.content import read_tree
from ssds.content.git import commit_parents
from ssds.derivation import consequences, derive
from ssds.derivation.history import History
from ssds.ledger.read import read_chain

from ._fixtures import git, manifest, sshsig
from .test_phase_g_step11a import Hostile, control_env, run

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def quiet(argv: list[str]) -> int:
    """``pilot_replay.main`` with its report and refusal text kept out of the test output."""

    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return pilot_replay.main(argv)


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # its dataclasses resolve their module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


pilot_replay = _load("pilot_replay")
clone_boundary = sys.modules["clone_boundary"]  # the instance pilot_replay imported

PILOT_MANIFEST = manifest('''
[[unit]]
id = "code"
kind = "D4"
scope = [{ prefix = "src/" }]
''')
WHO = b"Up Stream <up@example.invalid> 1700000000 +0100"
SIGNATURE = b"gpgsig -----BEGIN PGP SIGNATURE-----\n \n iQEzBAABCAAdFiEE\n -----END PGP SIGNATURE-----"
SIGNATURE_256 = b"gpgsig-sha256 -----BEGIN SSH SIGNATURE-----\n U1NIU0lHAAAAAQ\n -----END SSH SIGNATURE-----"
GITLINK = "1234567890abcdef1234567890abcdef12345678"


class Upstream(Hostile):
    """A bare upstream ``source.git`` written with plumbing, an operator ``.ssds`` directory, and output paths.
    Built on 11a's ``Hostile`` so the hostile planting helpers are at hand; the source is planted only where a test
    says so."""

    def setUp(self) -> None:
        super().setUp()
        self.source = self.root / "source.git"
        git(self.root, "init", "--quiet", "--bare", str(self.source))
        self.specs: dict[str, dict] = {}
        r0 = self.make("r0", {"README.md": b"read me\n", "src/a.py": b"a = 1\n"}, [], [b"author " + WHO,
                       b"committer " + WHO], b"root\n")
        c1 = self.make("c1", {"README.md": b"read me\n", "src/a.py": b"a = 1\n", "src/b.py": b"b = 2\n"}, [r0],
                       [b"author " + WHO, b"committer  <nobody@example.invalid> 1700000100 -0000", SIGNATURE],
                       b"empty committer name, -0000, signed\n", dropped=(2,))
        side_files = {"README.md": b"read me\n", "src/a.py": b"a = 1\n", "src/b.py": b"b = 2\n",
                      "doc/x.md": b"# x\n"}
        s1 = self.make("s1", side_files, [c1], [b"author " + WHO, b"committer " + WHO], b"side\n")
        mergetag = (b"mergetag object " + s1.encode() + b"\n type commit\n tag v1\n tagger " + WHO
                    + b"\n \n side tag\n -----BEGIN PGP SIGNATURE-----\n xyz\n -----END PGP SIGNATURE-----")
        m2 = self.make("m2", side_files, [c1, s1], [b"author " + WHO, b"committer " + WHO, mergetag],
                       b"Merge side\n", dropped=(2,))
        c3_files = {**side_files, "src/.ssds": b"a .ssds in a subdirectory\n", "vendor": ("160000", GITLINK)}
        c3 = self.make("c3", c3_files, [m2], [b"author " + WHO, b"committer " + WHO, b"encoding ISO-8859-1",
                       b"x-extra first\n second line"], b"caf\xe9\n")
        c4_files = {**c3_files, "newtop/z.txt": b"z\n", "src/a.py": b"a = 3\n"}
        c4 = self.make("c4", c4_files, [c3], [b"author " + WHO, b"committer " + WHO, SIGNATURE_256],
                       b"no trailing newline", dropped=(2,))
        c5 = self.make("c5", c4_files, [c4], [b"author " + WHO, b"committer " + WHO], b"empty upstream commit\n")
        c6 = self.make("c6", c4_files, [c5], [b"author " + WHO, b"committer " + WHO, b"parent " + r0.encode(),
                       b"x-note keep me"], b"a parent key after the committer is an ordinary header\n")
        self.ids = {"r0": r0, "c1": c1, "s1": s1, "m2": m2, "c3": c3, "c4": c4, "c5": c5, "c6": c6}
        self.line = [r0, c1, m2, c3, c4, c5, c6]
        git(self.source, "update-ref", "refs/heads/main", c6)
        git(self.source, "symbolic-ref", "HEAD", "refs/heads/main")
        self.ssds = self.root / "operator-ssds"
        self.ssds.mkdir()
        (self.ssds / "manifest.toml").write_bytes(PILOT_MANIFEST)
        (self.ssds / "policy.toml").write_text("schema = 1\n")
        self.pilot, self.map = self.root / "pilot.git", self.root / "pilot.map"

    # -- the upstream fixture -----------------------------------------------------------------------------------------
    def tree_of(self, files: dict) -> str:
        top: dict[str, dict] = {}
        for path, value in files.items():
            head, _, rest = path.partition("/")
            if rest:
                top.setdefault(head, {})[rest] = value
            else:
                top[head] = value
        listing = b""
        for name, value in top.items():
            if isinstance(value, dict):
                listing += f"040000 tree {self.tree_of(value)}\t{name}".encode() + b"\0"
            elif isinstance(value, tuple):
                listing += f"{value[0]} {'commit' if value[0] == '160000' else 'blob'} {value[1]}\t{name}".encode() + b"\0"
            else:
                oid = git(self.source, "hash-object", "-w", "--stdin", data=value)
                listing += f"100644 blob {oid}\t{name}".encode() + b"\0"
        return git(self.source, "mktree", "-z", data=listing)

    def make(self, label: str, files: dict, parents: list[str], headers: list[bytes], message: bytes,
             dropped: tuple[int, ...] = ()) -> str:
        """Write one upstream commit from its pieces and keep them, so the expected pilot bytes are assembled
        independently: ``dropped`` names the headers GR44 removes."""

        tree = self.tree_of(files)
        raw = b"tree " + tree.encode() + b"\n" + b"".join(b"parent " + p.encode() + b"\n" for p in parents) \
            + b"".join(h + b"\n" for h in headers) + b"\n" + message
        oid = git(self.source, "hash-object", "-t", "commit", "-w", "--stdin", data=raw)
        self.specs[oid] = {"raw": raw, "files": files, "parents": parents, "message": message,
                           "kept": [h for i, h in enumerate(headers) if i not in dropped]}
        return oid

    def expected_bytes(self, upstream: str, tree: str, parent: str | None) -> bytes:
        spec = self.specs[upstream]
        return (b"tree " + tree.encode() + b"\n" + (b"parent " + parent.encode() + b"\n" if parent else b"")
                + b"".join(h + b"\n" for h in spec["kept"]) + b"\n" + spec["message"])

    # -- running the tool ---------------------------------------------------------------------------------------------
    def build(self, *, head: str | None = None, baseline: str | None = None, pilot: Path | None = None,
              map_: Path | None = None, ssds: Path | None = None, source: Path | None = None) -> int:
        return quiet(["build", "--source", str(source or self.source), "--head", head or self.ids["c6"],
                                  "--baseline", baseline or self.ids["r0"], "--ssds", str(ssds or self.ssds),
                                  "--pilot", str(pilot or self.pilot), "--map", str(map_ or self.map)])

    def advance(self, to: str | None = None, pilot: Path | None = None, map_: Path | None = None) -> int:
        return quiet(["advance", "--pilot", str(pilot or self.pilot), "--map", str(map_ or self.map),
                                  *(["--to", to] if to else [])])

    def verify(self, pilot: Path | None = None, map_: Path | None = None) -> int:
        return quiet(["verify", "--source", str(self.source), "--pilot", str(pilot or self.pilot),
                                  "--map", str(map_ or self.map)])

    def rows(self, map_: Path | None = None) -> list[dict]:
        return [json.loads(line) for line in (map_ or self.map).read_text().splitlines()]

    def head_of(self, pilot: Path | None = None) -> str:
        return git(pilot or self.pilot, "rev-parse", "refs/heads/pilot")

    def ls(self, repo: Path, commit: str) -> list[str]:
        return git(repo, "ls-tree", commit).splitlines()


class Fidelity(Upstream):
    def test_each_pilot_commit_is_the_upstream_bytes_changed_only_as_gr44_states(self) -> None:
        self.assertEqual(self.build(), 0)
        header, *rows = self.rows()
        self.assertEqual([r["upstream"] for r in rows], self.line)
        ssds_tree = header["ssds_tree"]
        previous = None
        for row in rows:
            upstream, pilot = row["upstream"], row["pilot"]
            with self.subTest(upstream=upstream):
                self.assertEqual(subprocess.run(["git", "-C", str(self.source), "cat-file", "commit", upstream],
                                                capture_output=True, check=True).stdout, self.specs[upstream]["raw"],
                                 "control: the fixture's own cat-file")
                pilot_tree = git(self.pilot, "rev-parse", pilot + "^{tree}")
                raw = subprocess.run(["git", "-C", str(self.pilot), "cat-file", "commit", pilot],
                                     capture_output=True, check=True).stdout
                self.assertEqual(raw, self.expected_bytes(upstream, pilot_tree, previous))
                self.assertEqual(sorted(self.ls(self.pilot, pilot)),
                                 sorted(self.ls(self.source, upstream) + [f"040000 tree {ssds_tree}\t.ssds"]),
                                 "the upstream root plus .ssds; subtrees reused by identity")
                self.assertEqual(row["upstream_first_parent"], (self.specs[upstream]["parents"] or [None])[0])
            previous = pilot
        self.assertEqual((header["folded_merges"], header["removed_signatures"], header["removed_mergetags"]),
                         (1, 2, 1))
        self.assertIn(f"160000 commit {GITLINK}\tvendor", self.ls(self.pilot, rows[3]["pilot"]), "(11) the gitlink")
        late = subprocess.run(["git", "-C", str(self.pilot), "cat-file", "commit", rows[6]["pilot"]],
                              capture_output=True, check=True).stdout
        self.assertIn(b"\nparent " + self.ids["r0"].encode() + b"\nx-note keep me\n", late,
                      "B1: a later parent key is kept as an ordinary header")
        self.assertEqual(git(self.pilot, "log", "--format=%P", "-1", rows[6]["pilot"]), rows[5]["pilot"])
        self.assertEqual(rows[6]["upstream_first_parent"], self.ids["c5"])
        self.assertEqual(git(self.pilot, "rev-parse", rows[3]["pilot"] + ":src/.ssds"),
                         git(self.source, "rev-parse", rows[3]["upstream"] + ":src/.ssds"))

    def test_header_edges(self) -> None:
        """Note 4 of revision 68's check: an unterminated header is refused, since rewriting it would add a byte; a
        header ending in a newline with no message line is kept byte for byte."""

        tree, parent = "a" * 40, "b" * 40
        raw = b"tree " + b"c" * 40 + b"\nparent " + b"d" * 40 + b"\nauthor " + WHO + b"\ncommitter " + WHO
        with self.assertRaises(pilot_replay.Refused):
            pilot_replay.pilot_commit_bytes(raw, tree, parent)
        kept = pilot_replay.pilot_commit_bytes(raw + b"\n", tree, parent)
        self.assertEqual(kept.raw, b"tree " + tree.encode() + b"\nparent " + parent.encode() + b"\nauthor " + WHO
                         + b"\ncommitter " + WHO + b"\n")
        self.assertEqual(kept.parents, ("d" * 40,))
        continued = raw.replace(b"\nauthor", b"\n cont\nauthor", 1) + b"\n\nodd\n"
        with self.assertRaises(pilot_replay.Refused, msg="R-B1: Git still reads a parent with a continuation"):
            pilot_replay.pilot_commit_bytes(continued, tree, parent)

    def test_the_pilot_parent_is_checked_as_git_reads_it(self) -> None:
        """R-B1 of revision 69's re-check: whatever the rewrite, a pilot commit Git reads with another parent set
        stops the build."""

        real = pilot_replay.pilot_commit_bytes

        def extra_parent(raw, tree, parent):
            out = real(raw, tree, parent)
            if parent is None:
                return out
            extra = out.raw.replace(b"\nparent " + parent.encode(), b"\nparent " + parent.encode()
                                    + b"\nparent " + self.ids["r0"].encode(), 1)
            return pilot_replay.Rewritten(extra, out.parents, out.signatures, out.mergetags)

        with mock.patch.object(pilot_replay, "pilot_commit_bytes", extra_parent):
            self.assertEqual(self.build(), 2)
        self.assertFalse(self.pilot.exists() or self.map.exists())

    def test_determinism(self) -> None:
        self.assertEqual(self.build(), 0)
        other, other_map = self.root / "again.git", self.root / "again.map"
        self.assertEqual(self.build(pilot=other, map_=other_map), 0)
        self.assertEqual(self.map.read_bytes(), other_map.read_bytes())
        self.assertEqual(self.head_of(), self.head_of(other))
        self.assertEqual(git(self.pilot, "rev-parse", "refs/replay/line"), git(other, "rev-parse", "refs/replay/line"))

    def test_first_parent_folding_and_baselines(self) -> None:
        self.assertEqual(self.build(), 0)
        rows = self.rows()[1:]
        self.assertNotIn(self.ids["s1"], [r["upstream"] for r in rows], "side commits are not replayed")
        merge = rows[2]
        self.assertEqual(merge["upstream"], self.ids["m2"])
        self.assertEqual(git(self.pilot, "rev-parse", merge["pilot"] + ":doc/x.md"),
                         git(self.source, "rev-parse", self.ids["m2"] + ":doc/x.md"), "the merge's tree")
        self.assertEqual(git(self.pilot, "log", "--format=%P", "-1", merge["pilot"]), rows[1]["pilot"], "one parent")
        for label in ("m2", "r0", "c6"):
            with self.subTest(baseline=label):
                pilot, map_ = self.root / f"b-{label}.git", self.root / f"b-{label}.map"
                self.assertEqual(self.build(baseline=self.ids[label], pilot=pilot, map_=map_), 0)
                header, first, *_ = self.rows(map_)
                self.assertEqual(first["upstream"], self.ids[label])
                self.assertEqual(git(pilot, "log", "--format=%P", "-1", first["pilot"]), "", "no parent at the baseline")
                self.assertEqual(header["commits"], len(self.line) - self.line.index(self.ids[label]))

    def test_the_mutants_are_detected(self) -> None:
        """The ``.ssds`` overlay dropped, the merge's second parent followed, and ``commit-tree`` in place of the raw
        route: each fails the fidelity or folding checks above."""

        real_git = pilot_replay.git

        def no_overlay(repository, *args, data=None, **kw):
            if args[:2] == ("mktree", "-z") and data and b"\t.ssds\0" in data:
                data = b"".join(i + b"\0" for i in data.split(b"\0") if i and not i.endswith(b"\t.ssds"))
            return real_git(repository, *args, data=data, **kw)

        with mock.patch.object(pilot_replay, "git", no_overlay):
            self.assertEqual(self.build(pilot=self.root / "m1.git", map_=self.root / "m1.map"), 2,
                             "without the overlay the genesis pre-check refuses (no manifest)")

        def every_parent(repository, head, baseline):
            line = pilot_replay.text(repository, "rev-list", "--reverse", "--topo-order", head).split()
            return line[line.index(baseline):]

        with mock.patch.object(pilot_replay, "first_parent_line", every_parent):
            self.assertEqual(self.build(pilot=self.root / "m2.git", map_=self.root / "m2.map"), 0)
        self.assertIn(self.ids["s1"], [r["upstream"] for r in self.rows(self.root / "m2.map")[1:]],
                      "the folding check sees the side commit")

        def commit_tree(repository, *args, data=None, **kw):
            if args[:3] != ("hash-object", "-t", "commit"):
                return real_git(repository, *args, data=data, **kw)
            header, _, message = data.partition(b"\n\n")
            env = dict(pilot_replay.ENV)
            fields = dict(line.split(b" ", 1) for line in header.split(b"\n") if not line.startswith(b" "))
            for role in (b"author", b"committer"):
                name, email, when = re.fullmatch(rb"(.*) <(.*)> (\d+ [+-]\d{4})", fields[role]).groups()
                upper = role.decode().upper()
                env.update({f"GIT_{upper}_NAME": name.decode("latin-1"), f"GIT_{upper}_EMAIL": email.decode(),
                            f"GIT_{upper}_DATE": "@" + when.decode()})
            parent = ["-p", fields[b"parent"].decode()] if b"parent" in fields else []
            done = subprocess.run(["git", "-C", str(repository), "commit-tree", fields[b"tree"].decode(), *parent],
                                  input=message, capture_output=True, env=env, check=False)
            if done.returncode:
                raise pilot_replay.Refused(done.stderr.decode())
            return done.stdout

        with mock.patch.object(pilot_replay, "git", commit_tree):
            code = self.build(pilot=self.root / "m3.git", map_=self.root / "m3.map")
        self.assertEqual(code, 2, "on Git 2.34.1 the commit-tree route refuses the empty committer name")
        pilot = self.root / "m3-header.git"
        pilot.mkdir()
        pilot_replay.new_bare(pilot)
        with mock.patch.object(pilot_replay, "git", commit_tree):
            # head c5: at c6 the mutant reads the later parent header as a parent, which the parent check refuses
            built = pilot_replay.replay(pilot, self.source, self.ids["c5"], self.ids["c3"],
                                        pilot_replay.read_ssds_directory(self.ssds))
        first = built.rows[0]["pilot"]
        raw = subprocess.run(["git", "-C", str(pilot), "cat-file", "commit", first], capture_output=True,
                             check=True).stdout
        self.assertNotIn(b"x-extra first\n second", raw, "from c3 on, the commit-tree route loses the unknown header")
        self.assertNotEqual(raw, self.expected_bytes(self.ids["c3"], git(pilot, "rev-parse", first + "^{tree}"), None),
                            "(1)'s comparison kills it")


class Refusals(Upstream):
    def assert_refused(self, label: str, **build) -> None:
        with self.subTest(refused=label):
            pilot, map_ = build.pop("pilot", self.root / f"r-{label}.git"), build.pop("map_", self.root / f"r-{label}.map")
            existed = pilot.exists(), map_.exists()
            self.assertEqual(self.build(pilot=pilot, map_=map_, **build), 2)
            self.assertEqual((pilot.exists(), map_.exists()), existed, "a refused build leaves no output")

    def test_an_upstream_root_ssds_entry_of_any_type(self) -> None:
        blob = git(self.source, "hash-object", "-w", "--stdin", data=b"x\n")
        kinds = {"tree": ("040000", "tree", git(self.source, "rev-parse", self.ids["c5"] + "^{tree}")),
                 "blob": ("100644", "blob", blob), "symlink": ("120000", "blob", blob),
                 "gitlink": ("160000", "commit", GITLINK)}
        base = git(self.source, "ls-tree", "-z", self.ids["c6"])
        for kind, (mode, type_, oid) in kinds.items():
            listing = base.encode() + f"{mode} {type_} {oid}\t.ssds".encode() + b"\0"
            tree = git(self.source, "mktree", "-z", data=listing)
            raw = (f"tree {tree}\nparent {self.ids['c6']}\nauthor ".encode() + WHO + b"\ncommitter " + WHO
                   + b"\n\nplants .ssds\n")
            head = git(self.source, "hash-object", "-t", "commit", "-w", "--stdin", data=raw)
            self.assert_refused(f"root-{kind}", head=head)

    def test_a_failed_map_write_leaves_no_output(self) -> None:
        with mock.patch.object(pilot_replay, "map_text", side_effect=OSError("disk full")):
            self.assertEqual(self.build(), 2)
        self.assertFalse(self.pilot.exists() or self.map.exists(), "the partly written map is removed")

    def test_inputs_and_outputs(self) -> None:
        self.assert_refused("off-line baseline", baseline=self.ids["s1"])
        self.assert_refused("ref-name head", head="main")
        bad = {"no-leaves": manifest('[[unit]]\nid = "code"\nkind = "D4"\nscope = [{ prefix = "src/" }]\n',
                                     reserved=False), "unparsed": b"schema = [\n"}
        for label, text in bad.items():
            directory = self.root / f"ssds-{label}"
            shutil.copytree(self.ssds, directory)
            (directory / "manifest.toml").write_bytes(text)
            self.assert_refused(f"manifest {label}", ssds=directory)
        plants = {"symlink": lambda d: (d / "link").symlink_to(d / "policy.toml"),
                  "fifo": lambda d: os.mkfifo(d / "pipe"), "empty dir": lambda d: (d / "empty").mkdir()}
        for label, plant in plants.items():
            directory = self.root / f"ssds-{label.replace(' ', '-')}"
            shutil.copytree(self.ssds, directory)
            plant(directory)
            self.assert_refused(f"--ssds {label}", ssds=directory)
        (self.root / "taken.git").mkdir()
        self.assert_refused("existing pilot", pilot=self.root / "taken.git")
        (self.root / "taken.map").write_text("x\n")
        self.assert_refused("existing map", map_=self.root / "taken.map")
        self.assert_refused("pilot inside the source", pilot=self.source / "pilot.git")
        self.assert_refused("map inside the source", map_=self.source / "pilot.map")

    def test_sources_clone_boundary_refuses(self) -> None:
        def fresh(label: str) -> Path:
            copy = self.root / f"src-{label}.git"
            shutil.copytree(self.source, copy, symlinks=True)
            return copy

        objects = fresh("objects")
        shutil.move(objects / "objects", self.root / "objects-elsewhere")
        (objects / "objects").symlink_to(self.root / "objects-elsewhere")
        heads = fresh("heads")
        shutil.move(heads / "refs" / "heads", self.root / "heads-elsewhere")
        (heads / "refs" / "heads").symlink_to(self.root / "heads-elsewhere")
        fifo = fresh("fifo")
        os.mkfifo(fifo / "pipe")
        grafts = fresh("grafts")
        (grafts / "info").mkdir(exist_ok=True)
        (grafts / "info" / "grafts").write_text(self.ids["c6"] + "\n")
        sha256 = self.root / "src-sha256.git"
        git(self.root, "init", "--quiet", "--bare", "--object-format=sha256", str(sha256))
        for label, source in (("objects link", objects), ("refs/heads link", heads), ("fifo", fifo),
                              ("grafts", grafts), ("sha256", sha256), ("working tree", self.product)):
            self.assert_refused(f"source {label}", source=source)
        self.assertIn("sha256", run(sha256, "rev-parse", "--show-object-format").stdout.decode(), "control")


class Hostility(Upstream):
    """(5) the source is unchanged and nothing fires; (6) the pilot repository is hostile too."""

    def bracketed(self, label: str, action) -> int:
        before = self.root / f"before-{label}.json"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(self.source), "--out", str(before)]),
                             0)
            with self.hostile_home():
                code = action()
            self.assertEqual(clone_boundary.main(["compare", "--repository", str(self.source), "--before",
                                                  str(before)]), 0, f"{label}: the source is unchanged")
        self.assertEqual(self.fired(), [], f"{label}: nothing fires")
        return code

    def template_env(self):
        """A hostile ``HOME`` whose ``~/.gitconfig`` names a template directory and a hooks path, and a
        ``GIT_TEMPLATE_DIR``, each holding a ``reference-transaction`` hook."""

        templates = {}
        for name in ("user-template", "env-template"):
            directory = self.root / name
            self.script(directory / "hooks" / "reference-transaction", f"{name}-hook")
            templates[name] = directory
        user_hooks = self.root / "user-hooks-ref"
        self.script(user_hooks / "reference-transaction", "user-hookspath")
        with (self.user_home / ".gitconfig").open("a") as handle:
            handle.write(f"[init]\n\ttemplateDir = {templates['user-template']}\n"
                         f"[core]\n\thooksPath = {user_hooks}\n")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(HOME=str(self.user_home), GIT_TEMPLATE_DIR=str(templates["env-template"]))
        return env

    def test_build_advance_and_verify_leave_the_hostile_source_unchanged(self) -> None:
        self.plant(self.source, self.root / "hooks-source")
        self.assertEqual(self.bracketed("build", self.build), 0)
        self.assertEqual(self.bracketed("advance", self.advance), 0)
        self.assertEqual(self.bracketed("verify", self.verify), 0)

    def test_a_hostile_pilot_repository_and_operator_environment(self) -> None:
        env = self.template_env()

        def control(label: str, environment: dict) -> Path:
            repo = self.root / f"control-{label}.git"
            subprocess.run(["git", "init", "--quiet", "--bare", str(repo)], env=environment, check=True)
            blob = subprocess.run(["git", "-C", str(repo), "hash-object", "-w", "--stdin"], input=b"x\n",
                                  env=environment, capture_output=True, check=True).stdout.decode().strip()
            subprocess.run(["git", "-C", str(repo), "update-ref", "refs/x", blob], env=environment,
                           capture_output=True, check=False)
            return repo

        control("all", env)
        self.assertEqual(self.fired(), ["user-hookspath"], "control: the user's core.hooksPath fires")
        self.clear()
        control("env-template", {k: v for k, v in env.items() if k != "HOME"})
        self.assertEqual(self.fired(), ["env-template-hook"], "control: GIT_TEMPLATE_DIR's hook is copied and fires")
        self.clear()
        user = control("user-template", {k: v for k, v in env.items() if k != "GIT_TEMPLATE_DIR"})
        self.assertTrue((user / "hooks" / "reference-transaction").exists(), "control: init.templateDir is copied")
        self.clear()
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(self.build(), 0)
        self.assertEqual(self.fired(), [], "build's init, fetch, update-ref, reflog expire and gc fire nothing")
        self.assertFalse((self.pilot / "hooks").exists(), "no template was copied")
        self.plant(self.pilot, self.root / "hooks-pilot")
        run(self.pilot, "update-ref", "refs/control", self.head_of())
        self.assertIn("hook-reference-transaction", self.fired(), "control: the planted pilot hook fires")
        run(self.pilot, "update-ref", "-d", "refs/control")
        self.clear()
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(self.advance(), 0)
            self.assertEqual(self.verify(), 0)
        self.assertEqual(self.fired(), [], "advance and verify fire nothing in a hostile pilot repository")
        with mock.patch.object(pilot_replay, "HARDENED", []), \
                mock.patch.object(pilot_replay, "ENV", {**pilot_replay.ENV, "HOME": str(self.user_home)}), \
                mock.patch.dict(os.environ, env, clear=True):
            self.advance()
        self.assertIn("hook-reference-transaction", self.fired(), "the unhardened mutant is detected")


class Promisor(Upstream):
    """The 11b check's SERIOUS CHALLENGE: a pilot repository configured as a partial clone would start a lazy fetch
    on a missing object, running the promisor remote's ``uploadpack`` command. GR41's ``protocol.allow=never``
    and the empty ``GIT_ALLOW_PROTOCOL`` (Phase H H6R1) stop it, in ``advance``, ``verify`` and SSDS's own readers."""

    def setUp(self) -> None:
        super().setUp()
        self.assertEqual(self.build(), 0)
        uploadpack = self.script(self.root / "bin" / "lazy", "lazy-fetch", run_args=True)
        for key, value in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"),
                           ("remote.origin.promisor", "true"), ("remote.origin.url", f"file://{self.source}"),
                           ("remote.origin.uploadpack", f"{uploadpack} git-upload-pack")):
            git(self.root, "config", "--file", str(self.pilot / "config"), key, value)
        self.missing = "2" * 40

    def test_the_lazy_fetch_runs_nothing(self) -> None:
        run(self.pilot, "cat-file", "-e", self.missing + "^{tree}")
        self.assertIn("lazy-fetch", self.fired(), "control: without the value the lazy fetch runs the program")
        self.clear()
        rows = self.rows()
        rows[0]["ssds_tree"] = self.missing
        forged = self.root / "missing-tree.map"
        forged.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        self.assertEqual(self.verify(map_=forged), 2, "verify reads a missing tree and refuses")
        (self.pilot / "refs" / "replay" / "line").write_text(self.missing + "\n")
        self.assertEqual(self.advance(), 2, "advance walks a missing commit and refuses")
        self.assertIsNone(commit_parents(self.pilot)(self.missing))
        with self.assertRaises(Exception):
            read_tree(self.pilot, self.missing)
        self.assertEqual(self.fired(), [], "nothing runs")
        hardened = list(pilot_replay.HARDENED)
        at = hardened.index("protocol.allow=never")
        del hardened[at - 1: at + 1]
        env = {k: v for k, v in pilot_replay.ENV.items() if k != "GIT_ALLOW_PROTOCOL"}
        with mock.patch.object(pilot_replay, "HARDENED", hardened), mock.patch.object(pilot_replay, "ENV", env):
            self.advance()
        self.assertIn("lazy-fetch", self.fired(), "the mutant without either protection runs it")


class Advance(Upstream):
    def setUp(self) -> None:
        super().setUp()
        self.assertEqual(self.build(), 0)
        self.pilots = [r["pilot"] for r in self.rows()[1:]]

    def test_one_step_then_to_a_named_commit_then_the_end(self) -> None:
        self.assertEqual(self.head_of(), self.pilots[0])
        self.assertEqual(self.advance(), 0)
        self.assertEqual(self.head_of(), self.pilots[1])
        self.assertEqual(self.advance(to=self.pilots[4]), 0)
        self.assertEqual(self.head_of(), self.pilots[4])
        self.assertEqual(self.advance(), 0)
        self.assertEqual(self.advance(), 0)
        self.assertEqual(self.head_of(), self.pilots[-1])
        self.assertEqual(self.advance(), 2, "already at the last pilot commit")

    def test_refusals(self) -> None:
        self.assertEqual(self.advance(), 0)
        for label, to in (("backward", self.pilots[0]), ("stay", self.pilots[1]), ("upstream", self.ids["c3"]),
                          ("ref name", "refs/replay/line")):
            with self.subTest(refused=label):
                self.assertEqual(self.advance(to=to), 2)
                self.assertEqual(self.head_of(), self.pilots[1])
        off = git(self.pilot, "commit-tree", "-p", self.pilots[1], "-m", "off", self.pilots[2] + "^{tree}")
        self.assertEqual(self.advance(to=off), 2, "sideways")
        edited = self.root / "edited.map"
        rows = self.rows()
        rows[3]["pilot"] = off
        edited.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        self.assertEqual(self.advance(map_=edited), 2, "a map naming a commit off refs/replay/line")
        self.assertEqual(self.head_of(), self.pilots[1])

    def test_the_old_value_check(self) -> None:
        real_git = pilot_replay.git

        def racing(repository, *args, data=None, **kw):
            if args[:3] == ("update-ref", "--no-deref", "refs/heads/pilot"):
                real_git(repository, "update-ref", "refs/heads/pilot", self.pilots[3])  # a concurrent move
            return real_git(repository, *args, data=data, **kw)

        with mock.patch.object(pilot_replay, "git", racing):
            self.assertEqual(self.advance(), 2, "a stale old value is refused")
        self.assertEqual(self.head_of(), self.pilots[3], "the concurrent move stands")
        git(self.pilot, "update-ref", "refs/heads/pilot", self.pilots[0])

        def mutant(repository, *args, data=None, **kw):
            if args[:3] == ("update-ref", "--no-deref", "refs/heads/pilot") and len(args) == 5:
                args = args[:4]
            return racing(repository, *args, data=data, **kw)

        with mock.patch.object(pilot_replay, "git", mutant):
            self.assertEqual(self.advance(), 0)
        self.assertEqual(self.head_of(), self.pilots[1], "the mutant overwrites the concurrent move")


class PilotContents(Upstream):
    def test_only_the_pilot_history(self) -> None:
        self.assertEqual(self.build(), 0)
        for label, oid in self.ids.items():
            with self.subTest(upstream=label):
                self.assertNotEqual(run(self.pilot, "cat-file", "-e", oid).returncode, 0, "no upstream commit object")
        self.assertFalse(os.path.lexists(self.pilot / "FETCH_HEAD"))
        self.assertEqual(git(self.pilot, "for-each-ref", "--format=%(refname)").split(),
                         ["refs/heads/pilot", "refs/replay/line"])
        self.assertEqual(git(self.pilot, "symbolic-ref", "HEAD"), "refs/heads/pilot")
        real_git = pilot_replay.git

        def keep_fetch_head(repository, *args, data=None, **kw):
            if args[:1] == ("reflog",):
                (repository / "FETCH_HEAD").write_text("kept\n")
            return real_git(repository, *args, data=data, **kw)

        with mock.patch.object(pilot_replay, "git", keep_fetch_head):
            self.assertEqual(self.build(pilot=self.root / "m.git", map_=self.root / "m.map"), 0)
        self.assertTrue(os.path.lexists(self.root / "m.git" / "FETCH_HEAD"), "the mutant is seen by this check")


class Verify(Upstream):
    def setUp(self) -> None:
        super().setUp()
        self.assertEqual(self.build(), 0)

    def tampered(self, label: str, change) -> tuple[Path, Path]:
        """A copy whose last pilot commit is rewritten by ``change`` on its raw bytes, with the line and map
        following it, so only the rebuild can tell."""

        pilot, map_ = self.root / f"t-{label}.git", self.root / f"t-{label}.map"
        shutil.copytree(self.pilot, pilot)
        rows = self.rows()
        last = rows[-1]["pilot"]
        raw = subprocess.run(["git", "-C", str(pilot), "cat-file", "commit", last], capture_output=True,
                             check=True).stdout
        changed = change(pilot, raw)
        self.assertNotEqual(changed, raw, f"control: the {label} forgery changes the commit")
        forged = git(pilot, "hash-object", "-t", "commit", "-w", "--stdin", data=changed)
        git(pilot, "update-ref", "refs/replay/line", forged)
        rows[-1]["pilot"] = forged
        map_.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        return pilot, map_

    def test_honest_and_tampered(self) -> None:
        self.assertEqual(self.verify(), 0)

        def blob(pilot: Path, raw: bytes) -> bytes:
            old = raw.split(b"\n", 1)[0][5:].decode()
            entries = git(pilot, "ls-tree", "-z", old).split("\0")
            readme = git(pilot, "hash-object", "-w", "--stdin", data=b"read me!\n")
            listing = "".join(f"100644 blob {readme}\tREADME.md\0" if e.endswith("\tREADME.md") else e + "\0"
                              for e in entries if e)
            return raw.replace(old.encode(), git(pilot, "mktree", "-z", data=listing.encode()).encode(), 1)

        changes = {"blob": blob, "message byte": lambda p, raw: raw.replace(b"a parent key after", b"A parent key after"),
                   "date": lambda p, raw: raw.replace(b"1700000000", b"1700000001", 1)}
        for label, change in changes.items():
            with self.subTest(tampered=label):
                pilot, map_ = self.tampered(label, change)
                self.assertEqual(self.verify(pilot, map_), 1)

    def test_each_check_alone(self) -> None:
        """Note 1 of revision 68's check: the line, the map and the observed branch, each forged on its own."""

        line_only = self.root / "line-only.git"
        shutil.copytree(self.pilot, line_only)
        last = self.rows()[-1]["pilot"]
        forged = git(line_only, "commit-tree", "-p", last, "-m", "extra", last + "^{tree}")
        git(line_only, "update-ref", "refs/replay/line", forged)
        self.assertEqual(self.verify(pilot=line_only), 1, "an honest map with a forged line")
        reformatted = self.root / "reformatted.map"
        reformatted.write_text(self.map.read_text().replace('", "', '","', 1))
        self.assertEqual(self.verify(map_=reformatted), 1, "the map's own text, not a re-serialization")
        off = self.root / "off.git"
        shutil.copytree(self.pilot, off)
        git(off, "update-ref", "refs/heads/pilot", git(off, "commit-tree", "-m", "off", last + "^{tree}"))
        self.assertEqual(self.verify(pilot=off), 1, "the observed branch off the line")

    def test_the_source_branch_moving_changes_nothing(self) -> None:
        git(self.source, "update-ref", "refs/heads/main", self.ids["s1"])
        self.assertEqual(self.verify(), 0)
        self.assertEqual(self.advance(), 0)
        self.assertEqual(self.verify(), 0, "the observed branch may be anywhere on the line")


class RealConsumer(Upstream):
    """(9) genesis at the first pilot commit, then ``advance`` and ``Composition.serve`` absorb each later one."""

    def test_genesis_and_absorption_of_each_pilot_commit(self) -> None:
        from ssds.cli import Composition

        self.assertEqual(self.build(), 0)
        pilots = [r["pilot"] for r in self.rows()[1:]]

        def trees(commit_id: str):
            return read_tree(self.pilot, commit_id)

        prepared = prepare_genesis(self.spec(product_repository=self.pilot, baseline_commit=pilots[0],
                                             modes={"*": {"mode": "UNGOVERNED"}}), self.home, trees)
        self.assertTrue(prepared.valid, prepared.problems)
        admit_genesis(self.home, "demo", sshsig(self.private, prepared.message))
        with mock.patch("ssds.cli.ssds_home", return_value=self.home.root):
            for target in pilots[1:]:
                with self.subTest(pilot=target):
                    self.assertEqual(self.advance(), 0)
                    report = Composition("demo", self.pilot).serve("pilot")
                    self.assertEqual((report["absorbed"], report["obs"]), (True, target))
        chain = read_chain(self.home.ledger_repository("demo"), "demo")
        view = consequences(chain, trees)
        self.assertTrue(view.current_assertion, view.assertion_withheld)
        self.assertIn("newtop/z.txt", view.s.view.unclassified_owned, "a new top-level region falls to it")
        self.assertNotIn("src/a.py", view.s.view.unclassified_owned)

        fresh = derive(chain, trees)
        for k in (1, len(chain.entries) // 2, len(chain.entries) - 1):
            with self.subTest(checkpoint=k):
                resumed = derive(chain, trees, checkpoint=History(chain, trees).checkpoint(k))
                self.assertEqual(projection(resumed), projection(fresh))


def projection(derived) -> tuple:
    from ssds.derivation import Consequences

    c = Consequences(derived)
    return (sorted(c.s.view.structure.units), sorted(c.s.view.unclassified_owned), c.current_assertion,
            c.s.s0.quarantine, sorted(map(repr, c.findings)), sorted(map(repr, c.obligations)))


if __name__ == "__main__":
    unittest.main()
