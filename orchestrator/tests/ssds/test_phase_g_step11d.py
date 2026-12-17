"""Phase G step 11d-i: the read-only survey of a bare copy, on fixtures (plan §3.9, GR51-GR52; SD-331 to SD-334).

Every expected value is computed from the fixture's own pieces or with the test's own plain Git commands, never from
the tool's parser. Every run is bracketed: the source's files before and after, and ``clone_boundary``'s snapshot and
compare wherever it accepts the source.
"""

from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import sys
import types
from pathlib import Path
from unittest import mock

from ._fixtures import git
from .test_phase_g_step11a import control_env, run
from .test_phase_g_step11b import SCRIPTS, Upstream, clone_boundary, pilot_replay


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


pilot_survey = _load("pilot_survey")
SOURCE_TEXT = (SCRIPTS / "pilot_survey.py").read_text()

#: GR51's classes, written out here from the plan, not imported from the tool.
CLASS_OF = {**dict.fromkeys((".py", ".pyx", ".pyi"), "python"), ".ipynb": "notebook",
            **dict.fromkeys((".npy", ".npz", ".h5", ".hdf5", ".nc", ".pkl", ".pickle", ".joblib", ".parquet",
                             ".feather", ".mat", ".fits", ".zip", ".gz", ".tar"), "data_or_binary"),
            **dict.fromkeys((".png", ".jpg", ".jpeg", ".gif", ".svg", ".pdf"), "image_or_document")}
CLASSES = ("python", "notebook", "data_or_binary", "image_or_document", "other")
OID = re.compile(r"\b[0-9a-f]{40}\b")
#: GR51's argv shapes, plus 11d-i's discovery guard (F-G11D-1), with every identity written as ``<id>``.
SHAPES = {
    ("rev-parse", "--absolute-git-dir"),
    ("config", "--includes", "--null", "--list"),
    ("rev-parse", "--show-object-format"),
    ("for-each-ref", "--format=%(refname)%00%(objectname)%00%(objecttype)"),
    ("cat-file", "-t", "<id>"),
    ("rev-list", "--first-parent", "--reverse", "<id>"),
    ("cat-file", "--batch"),
    ("ls-tree", "-z", "<id>"),
    ("rev-list", "--objects", "--count", "<id>"),
    ("rev-list", "--objects", "--no-walk", "--count", "<id>"),
    ("ls-tree", "-r", "-l", "-z", "<id>"),
}
DISCOVERY = '    timings["fingerprint"] = time.monotonic() - started\n    check_discovery(source)\n'
NO_PLACE = ("    check_place(repository)\n", "")
SIGNS_BLOCK = "    signs = partial_clone_signs(source)\n    if signs:\n        raise Stopped(signs)\n"


def as_name(raw: bytes):
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"hex": raw.hex()}


def class_of(path: bytes) -> str:
    leaf = path.rsplit(b"/", 1)[-1].decode("latin-1")
    dot = leaf.rfind(".")
    return CLASS_OF.get(leaf[dot:].lower(), "other") if dot > 0 else "other"


def state(root: Path) -> dict:
    """Every entry under ``root``, symlinks not followed: what a run must leave as it found it."""

    found = {".": stat.S_IMODE(root.lstat().st_mode)} if root.exists() else {}
    for directory, names, files in os.walk(root, followlinks=False):
        for entry in names + files:
            path = Path(directory) / entry
            info = path.lstat()
            key = path.relative_to(root).as_posix()
            if stat.S_ISLNK(info.st_mode):
                found[key] = ("link", os.readlink(path))
            elif stat.S_ISREG(info.st_mode):
                found[key] = ("file", info.st_mode, info.st_mtime_ns, path.read_bytes())
            else:
                found[key] = ("dir", info.st_mode)
    return found


def mutant(*replacements: tuple[str, str]):
    """``pilot_survey`` with each ``old`` text replaced once by ``new``."""

    text = SOURCE_TEXT
    for old, new in replacements:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    module = types.ModuleType("pilot_survey_mutant")
    module.__file__ = str(SCRIPTS / "pilot_survey.py")
    exec(compile(text, "pilot_survey_mutant", "exec"), module.__dict__)  # noqa: S102 - the tool's own text, mutated
    return module


@contextlib.contextmanager
def boundary(*replacements: tuple[str, str], also=()):
    """``clone_boundary`` with each ``old`` text replaced once, put in place of the survey's names for it (and of
    those of each survey mutant in ``also``)."""

    text = (SCRIPTS / "clone_boundary.py").read_text()
    for old, new in replacements:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    module = types.ModuleType("clone_boundary_mutant")
    exec(compile(text, "clone_boundary_mutant", "exec"), module.__dict__)  # noqa: S102 - the owner's text, mutated
    module.Refused = clone_boundary.Refused  # the callers catch the real class (N3)
    with contextlib.ExitStack() as stack:
        for survey in (pilot_survey, *also):
            stack.enter_context(mock.patch.object(survey, "check_bare", module.check_bare))
            stack.enter_context(mock.patch.object(survey, "repository_at", module.repository_at))
        yield module


class Guard:
    """Wraps ``pilot_replay.git`` (and the survey's own name for it): records each argv with identities as ``<id>``,
    and every identity fed to ``cat-file --batch`` that is not a commit by the test's own ``cat-file -t``."""

    def __init__(self) -> None:
        self.shapes: set[tuple[str, ...]] = set()
        self.not_commits: list[str] = []
        self.original = pilot_replay.git

    def __call__(self, repository, *args, data=None, **kwargs):
        self.shapes.add(tuple(OID.sub("<id>", a) for a in args))
        if args[:2] == ("cat-file", "--batch"):
            for oid in (data or b"").decode("ascii").split():
                kind = run(Path(repository), "cat-file", "-t", oid).stdout.decode().strip()
                if kind != "commit":
                    self.not_commits.append(f"{oid} {kind}")
        return self.original(repository, *args, data=data, **kwargs)

    @contextlib.contextmanager
    def on(self, *modules):
        with contextlib.ExitStack() as stack:
            for module in (pilot_replay, pilot_survey, *modules):
                stack.enter_context(mock.patch.object(module, "git", self))
            yield self


class Survey(Upstream):
    """11b's upstream fixture with two tags added; a work directory outside every repository for the reports."""

    def setUp(self) -> None:
        super().setUp()
        git(self.source, "tag", "-a", "-m", "annotated", "v1", self.ids["c3"])
        git(self.source, "tag", "light", self.ids["s1"])
        self.work = self.root / "work"
        self.work.mkdir()
        self.snaps = self.root / "snaps"
        self.snaps.mkdir()
        self.runs = 0
        self.target = self.root / "target.txt"
        self.target.write_text("a regular file\n")

    def survey(self, *args: str, source: Path | None = None, out: Path | None = None, module=None):
        """One run, bracketed. Returns the exit code and the report, or ``None`` when no report was written."""

        source = source or self.source
        self.runs += 1
        out = out or self.work / f"report-{self.runs}.json"
        existed = out.exists()
        snap = self.snaps / f"before-{self.runs}.json"
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            bracketed = clone_boundary.main(["snapshot", "--repository", str(source), "--out", str(snap)]) == 0
        before = state(source)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = (module or pilot_survey).main(["survey", "--source", str(source), "--out", str(out), *args])
        self.assertEqual(state(source), before, "(4) the source is unchanged")
        if bracketed:
            with contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertEqual(clone_boundary.main(["compare", "--repository", str(source), "--before", str(snap)]),
                                 0, said.getvalue())
        report = json.loads(out.read_text()) if out.exists() and not existed else None
        return code, report

    def refused(self, *args: str, **kwargs) -> None:
        out = kwargs.pop("out", None) or self.work / f"refused-{self.runs + 1}.json"
        existed = out.exists()
        code, _ = self.survey(*args, out=out, **kwargs)
        self.assertEqual(code, 2)
        if not existed:
            self.assertFalse(os.path.lexists(out), "a refused run leaves no report")

    def objects_elsewhere(self, copy: Path) -> None:
        moved = self.root / f"{copy.name}-objects"
        shutil.move(str(copy / "objects"), str(moved))
        (copy / "objects").symlink_to(moved)

    def copy_source(self, label: str) -> Path:
        copy = self.root / f"{label}.git"
        shutil.copytree(self.source, copy, symlinks=True)
        return copy

    # -- expected values, from the fixture's pieces ------------------------------------------------------------------
    def header_flags(self, commit: str) -> dict:
        header = self.specs[commit]["raw"].split(b"\n\n", 1)[0] + b"\n"
        return {"gpgsig": b"\ngpgsig " in header, "gpgsig_sha256": b"\ngpgsig-sha256 " in header,
                "mergetag": b"\nmergetag " in header}

    def regions(self, files: dict) -> list[dict]:
        found: dict[str, dict] = {}
        for path, value in files.items():
            region = found.setdefault(path.split("/", 1)[0] if "/" in path else "/",
                                      {"files": 0, "bytes": 0, "gitlinks": 0, "classes": dict.fromkeys(CLASSES, 0)})
            if isinstance(value, tuple):
                region["gitlinks"] += 1
                continue
            region["files"] += 1
            region["bytes"] += len(value)
            region["classes"][class_of(path.encode())] += 1
        return [{"region": name, **value} for name, value in sorted(found.items())]

    def count(self, repository: Path, *args: str) -> int:
        return len(run(repository, *args).stdout.splitlines())


class HonestReport(Survey):
    def test_every_field_equals_the_fixtures_own_values(self) -> None:
        r0, m2, c6 = self.ids["r0"], self.ids["m2"], self.ids["c6"]
        with Guard().on() as guard:
            code, report = self.survey("--head", c6, "--at", r0, "--at", m2, "--at", c6)
        self.assertEqual(code, 0)
        self.assertEqual(guard.not_commits, [], "only commits are fed to cat-file --batch")
        self.assertLessEqual(guard.shapes, SHAPES, "argv shapes are drawn only from GR51's list")
        self.assertEqual(set(report), {"schema", "tool", "object_format", "partial_clone_signs", "filesystem", "refs",
                                       "head", "at", "wall_seconds"})
        self.assertEqual((report["object_format"], report["partial_clone_signs"]), ("sha1", []))
        own = run(self.source, "for-each-ref", "--format=%(refname) %(objectname) %(objecttype)").stdout.decode()
        self.assertEqual([[r["name"], r["object"], r["type"]] for r in report["refs"]],
                         [line.split(" ") for line in own.splitlines()])
        self.assertIn(["refs/tags/v1", "tag"], [[r["name"], r["type"]] for r in report["refs"]])
        files = [p for p in self.source.rglob("*") if p.is_file()]
        self.assertEqual(report["filesystem"], {"files": len(files), "bytes": sum(p.stat().st_size for p in files)})

        head = report["head"]
        self.assertEqual((head["commit"], head["length"], head["last_root_ssds"]), (c6, len(self.line), None))
        self.assertEqual(head["objects"], self.count(self.source, "rev-list", "--objects", c6))
        self.assertEqual([c["commit"] for c in head["commits"]], self.line)
        for index, (row, commit) in enumerate(zip(head["commits"], self.line)):
            with self.subTest(commit=commit):
                self.assertEqual(row, {"index": index, "commit": commit, "parents": len(self.specs[commit]["parents"]),
                                       "root_ssds": False, **self.header_flags(commit)})
        self.assertEqual(head["commits"][-1]["parents"], 1, "c6's later parent key is an ordinary header")
        self.assertEqual(head["commits"][2]["parents"], 2)

        expected_folds = {r0: (7, 6, 1, 2, 1), m2: (5, 4, 1, 1, 1), c6: (1, 0, 0, 0, 0)}
        self.assertEqual([a["commit"] for a in report["at"]], [r0, m2, c6])
        for item in report["at"]:
            commit = item["commit"]
            with self.subTest(at=commit):
                files = self.specs[commit]["files"]
                listing = run(self.source, "ls-tree", commit).stdout.decode().splitlines()
                self.assertEqual(item["root_entries"], [{"name": line.split("\t")[1], "mode": line.split(" ")[0],
                                                         "type": line.split(" ")[1]} for line in listing])
                self.assertEqual(item["index"], self.line.index(commit))
                self.assertFalse(item["gitattributes"])
                self.assertEqual(item["regions"], self.regions(files))
                blobs = sorted(((len(v), p) for p, v in files.items() if not isinstance(v, tuple)),
                               key=lambda b: (-b[0], b[1]))
                self.assertEqual(item["largest_blobs"], [{"path": p, "size": s} for s, p in blobs[:10]])
                self.assertEqual(item["tree_bytes"], sum(s for s, _ in blobs))
                self.assertEqual(item["tree_objects"],
                                 self.count(self.source, "rev-list", "--objects", "--no-walk", commit))
                self.assertEqual((item["pilot_commits"], item["steps"], item["folded_merges"],
                                  item["removed_signatures"], item["removed_mergetags"]), expected_folds[commit])
        self.assertEqual([r["region"] for r in report["at"][2]["regions"]], ["/", "doc", "newtop", "src"])
        self.assertEqual(report["at"][2]["regions"][0]["gitlinks"], 1, "the root gitlink in region /")
        timings = report["wall_seconds"]
        self.assertLessEqual({"check_bare", "fingerprint", "refs", "line", "objects_walk", "at"}, set(timings))
        self.assertEqual(set(timings["at"]), {r0, m2, c6})

    def test_without_head_the_refs_only(self) -> None:
        code, report = self.survey()
        self.assertEqual(code, 0)
        self.assertEqual(set(report), {"schema", "tool", "object_format", "partial_clone_signs", "filesystem", "refs",
                                       "wall_seconds"})

    def test_a_second_source_with_every_class_odd_paths_and_one_root_ssds(self) -> None:
        odd = self.root / "odd.git"
        git(self.root, "init", "--quiet", "--bare", str(odd))
        base = {b"a.py": b"a\n", b"n.ipynb": b"{}\n", b"d.H5": b"\x00\x01", b"i.PNG": b"png", b"t.tar.gz": b"gz",
                b"o.txt": b"other\n", b".gitattributes": b"*.bin filter=lfs\n", b"pkg/\xffbad.py": b"bad = 1\n",
                b"pkg/m.pyi": b"m: int\n", b"\xfe/x.json": b"[]\n"}

        def tree(files: dict) -> str:
            top: dict[bytes, dict | bytes] = {}
            for path, data in files.items():
                head, _, rest = path.partition(b"/")
                if rest:
                    top.setdefault(head, {})[rest] = data  # type: ignore[index]
                else:
                    top[head] = data
            listing = b""
            for entry, value in top.items():
                if isinstance(value, dict):
                    listing += b"040000 tree " + tree(value).encode() + b"\t" + entry + b"\0"
                else:
                    listing += b"100644 blob " + git(odd, "hash-object", "-w", "--stdin", data=value).encode() \
                        + b"\t" + entry + b"\0"
            return git(odd, "mktree", "-z", data=listing)

        who = b"O Dd <o@example.invalid> 1700000000 +0000"
        commits, parent, contents = [], None, {}
        for label, files in (("k0", base), ("k1", {**base, b".ssds": b"a root .ssds\n"}),
                             ("k2", {**base, b"o.txt": b"changed text\n"})):
            raw = b"tree " + tree(files).encode() + b"\n" + (b"parent " + parent.encode() + b"\n" if parent else b"") \
                + b"author " + who + b"\ncommitter " + who + b"\n\n" + label.encode() + b"\n"
            parent = git(odd, "hash-object", "-t", "commit", "-w", "--stdin", data=raw)
            commits.append(parent)
            contents[parent] = files
        git(odd, "update-ref", "refs/heads/main", commits[-1])
        code, report = self.survey("--head", commits[-1], *(a for c in commits for a in ("--at", c)), source=odd)
        self.assertEqual(code, 0)
        self.assertEqual([c["root_ssds"] for c in report["head"]["commits"]], [False, True, False])
        self.assertEqual(report["head"]["last_root_ssds"], commits[1])
        for item in report["at"]:
            with self.subTest(at=item["commit"]):
                self.assertTrue(item["gitattributes"])
                files = contents[item["commit"]]
                found: dict = {}
                for path, data in files.items():
                    key = path.split(b"/", 1)[0] if b"/" in path else b"/"
                    region = found.setdefault(key, {"files": 0, "bytes": 0, "gitlinks": 0,
                                                    "classes": dict.fromkeys(CLASSES, 0)})
                    region["files"] += 1
                    region["bytes"] += len(data)
                    region["classes"][class_of(path)] += 1
                self.assertEqual(item["regions"], [{"region": as_name(k), **v} for k, v in sorted(found.items())])
                blobs = sorted(((len(d), p) for p, d in files.items()), key=lambda b: (-b[0], b[1]))
                self.assertEqual(item["largest_blobs"], [{"path": as_name(p), "size": s} for s, p in blobs[:10]])
        root = report["at"][0]["regions"][0]
        self.assertEqual(root["region"], "/")
        self.assertEqual(root["classes"], {"python": 1, "notebook": 1, "data_or_binary": 2, "image_or_document": 1,
                                           "other": 2})
        self.assertIn({"hex": "fe"}, [r["region"] for r in report["at"][0]["regions"]])
        self.assertIn({"path": {"hex": b"pkg/\xffbad.py".hex()}, "size": 8}, report["at"][0]["largest_blobs"])


class Refusals(Survey):
    def test_each_refusal_leaves_no_report_and_the_source_unchanged(self) -> None:
        c6 = self.ids["c6"]
        self.refused(source=self.twin)
        self.refused(source=self.twin / ".git")
        for label, plant in (
                ("alternates", lambda c: (c / "objects" / "info").mkdir(exist_ok=True)
                 or (c / "objects" / "info" / "alternates").write_text(str(self.clone / "objects") + "\n")),
                ("grafts", lambda c: (c / "info").mkdir(exist_ok=True) or (c / "info" / "grafts").write_text(c6 + "\n")),
                ("shallow", lambda c: (c / "shallow").write_text(c6 + "\n")),
                ("inner-symlink", lambda c: (c / "objects" / "info").mkdir(exist_ok=True)
                 or (c / "objects" / "info" / "note").symlink_to(self.target)),
                ("objects-symlink", self.objects_elsewhere)):
            with self.subTest(label):
                copy = self.copy_source(label)
                plant(copy)
                self.refused("--head", c6, source=copy)
        top = self.root / "top-symlink.git"
        top.symlink_to(self.copy_source("top-target"))
        self.refused(source=top)
        sha256 = self.root / "sha256.git"
        git(self.root, "init", "--quiet", "--bare", "--object-format=sha256", str(sha256))
        self.refused(source=sha256)
        existing = self.work / "existing.json"
        existing.write_text("keep\n")
        self.refused(out=existing)
        self.assertEqual(existing.read_text(), "keep\n")
        self.refused(out=self.source / "report.json")
        self.refused(out=self.source / "refs" / "report.json")
        scratch = self.root / "scratch-tree"
        git(self.root, "init", "--quiet", str(scratch))
        (scratch / "deep").mkdir()
        self.refused(out=scratch / "report.json")
        self.refused(out=scratch / "deep" / "report.json")
        self.refused(out=self.clone / "report.json")
        (self.clone / "sub").mkdir()
        self.refused(out=self.clone / "sub" / "report.json")
        shutil.rmtree(self.clone / "sub")
        self.refused(out=self.work / "missing-dir" / "report.json")
        tree = git(self.source, "rev-parse", c6 + "^{tree}")
        blob = git(self.source, "rev-parse", c6 + ":README.md")
        tag = git(self.source, "rev-parse", "refs/tags/v1")
        for args in (("--head", "refs/heads/main"), ("--head", "main"), ("--head", c6[:12]), ("--head", c6.upper()),
                     ("--head", tree), ("--head", blob), ("--head", tag), ("--head", "0" * 40),
                     ("--head", c6, "--at", "main"), ("--head", c6, "--at", self.ids["r0"][:7]),
                     ("--head", c6, "--at", self.ids["s1"]), ("--at", self.ids["r0"])):
            with self.subTest(args=args):
                self.refused(*args)

    def preflight(self, source: Path, module=None) -> int:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return (module or pilot_survey).main(["preflight", "--source", str(source)])

    def test_git_must_take_the_source_itself(self) -> None:
        """F-G11D-1 and its repair (revision 78): with an invalid ``HEAD`` Git climbs to an enclosing repository and
        answers for it. ``clone_boundary``'s snapshot does (the owner's exposure, open); ``preflight`` and the survey
        refuse a source inside any repository, and the survey also asks Git which repository it takes."""

        outer = self.root / "outer"
        git(self.root, "init", "--quiet", "--initial-branch=main", str(outer))
        git(outer, "commit", "--quiet", "--allow-empty", "-m", "outer")
        inner = outer / "copy.git"
        shutil.copytree(self.source, inner)
        (inner / "HEAD").write_text("not a ref\n")
        self.assertEqual(run(inner, "rev-parse", "--absolute-git-dir").stdout.decode().strip(), str(outer / ".git"),
                         "control: Git climbs")
        snap = self.snaps / "climb.json"
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(inner), "--out", str(snap)]), 2,
                             "the owner's check (revision 80)")
        with boundary(NO_PLACE) as unplaced:
            self.assertEqual(unplaced.main(["snapshot", "--repository", str(inner), "--out", str(snap)]), 0)
        self.assertIn(f"refs/heads/main {git(outer, 'rev-parse', 'HEAD')} ", json.loads(snap.read_text())["refs"],
                      "control: without the place check the snapshot reads the enclosing repository (F-G11D-1)")
        self.assertEqual(self.preflight(inner), 2)
        self.refused(source=inner)
        with boundary(NO_PLACE):
            self.assertEqual(self.survey(source=inner)[0], 2, "without the place check, the discovery guard refuses")
        self.assertEqual(self.survey(source=inner, module=mutant((DISCOVERY, DISCOVERY.split("\n")[0] + "\n")))[0],
                         2, "without the discovery guard, the place check refuses")
        unguarded = mutant((DISCOVERY, DISCOVERY.split("\n")[0] + "\n"))
        with boundary(NO_PLACE, also=(unguarded,)):
            code, report = self.survey(source=inner, module=unguarded)
        self.assertEqual(code, 0, "without both, the survey reports the enclosing repository")
        self.assertEqual([r["object"] for r in report["refs"]], [git(outer, "rev-parse", "HEAD")])

    def test_a_valid_copy_inside_a_repository_is_refused(self) -> None:
        """The place check alone: Git takes the copy itself, but the copy lies inside a working tree."""

        outer = self.root / "outer-valid"
        git(self.root, "init", "--quiet", str(outer))
        inner = outer / "copy.git"
        shutil.copytree(self.source, inner)
        self.assertEqual(self.preflight(inner), 2)
        self.refused(source=inner)
        with boundary(NO_PLACE):
            self.assertEqual(self.survey(source=inner)[0], 0, "the mutant without it surveys the copy")
            self.assertEqual(self.preflight(inner), 0)

    def test_every_caller_refuses_a_clone_inside_a_repository(self) -> None:
        """Revision 80: the place check is ``check_bare``'s, so ``clone_boundary``'s snapshot, ``pilot_replay``'s
        source and pilot checks and ``pilot_genesis``'s pilot check refuse alike."""

        pilot_genesis = sys.modules.get("pilot_genesis") or _load("pilot_genesis")
        outer = self.root / "outer-callers"
        git(self.root, "init", "--quiet", str(outer))
        inner = outer / "copy.git"
        shutil.copytree(self.source, inner)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(clone_boundary.main(["snapshot", "--repository", str(inner), "--out",
                                                  str(self.snaps / "callers.json")]), 2)
        for label, call in (("check_source", lambda: pilot_replay.check_source(inner)),
                            ("check_pilot", lambda: pilot_genesis.check_pilot(inner))):
            with self.subTest(label), self.assertRaisesRegex(pilot_replay.Refused, "lies inside the Git repository"):
                call()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = pilot_replay.main(["build", "--source", str(inner), "--head", self.ids["c6"], "--baseline",
                                      self.ids["r0"], "--ssds", str(self.ssds), "--pilot", str(self.root / "p.git"),
                                      "--map", str(self.root / "p.map")])
        self.assertEqual(code, 2)
        self.assertFalse((self.root / "p.git").exists())

    def test_build_refuses_a_pilot_with_a_repository_above_it(self) -> None:
        """Revision 81 (the revision 80 check's B1): ``build`` checks the new pilot's place before creating it, so it
        never writes a pilot that ``advance``, ``verify`` and 11c's ``check_pilot`` refuse."""

        tree = self.root / "pilot-tree"
        git(self.root, "init", "--quiet", str(tree))
        pilot, map_ = tree / "pilot.git", self.root / "placed.map"

        def build() -> int:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return pilot_replay.main(["build", "--source", str(self.source), "--head", self.ids["c6"],
                                          "--baseline", self.ids["r0"], "--ssds", str(self.ssds), "--pilot",
                                          str(pilot), "--map", str(map_)])

        self.assertEqual(build(), 2)
        self.assertFalse(pilot.exists() or map_.exists(), "no pilot and no map")
        with mock.patch.object(pilot_replay, "check_place", lambda path: None):
            self.assertEqual(build(), 0, "the mutant without the check builds it")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(pilot_replay.main(["advance", "--pilot", str(pilot), "--map", str(map_)]), 2,
                             "and every later step refuses it")

    def test_the_place_check_walks_every_resolved_ancestor(self) -> None:
        """RN1, RN2: a valid copy two levels below a working tree's top, reached directly and through a symlinked
        parent whose unresolved path holds no repository."""

        outer = self.root / "outer-deep"
        git(self.root, "init", "--quiet", str(outer))
        (outer / "sub").mkdir()
        deep = outer / "sub" / "copy.git"
        shutil.copytree(self.source, deep)
        link = self.root / "via-link"
        link.symlink_to(outer / "sub")
        for source in (deep, link / "copy.git"):
            with self.subTest(source=str(source.relative_to(self.root))):
                self.assertEqual(self.preflight(source), 2)
                self.refused(source=source)
        walk = "    for directory in repository.resolve().parents:\n"
        with boundary((walk, "    for directory in repository.resolve().parents[:1]:\n")):
            self.assertEqual(self.survey(source=deep)[0], 0, "the nearest-parent mutant is detected")
        with boundary((walk, "    for directory in repository.parents:\n")):
            self.assertEqual(self.survey(source=link / "copy.git")[0], 0, "the unresolved-path mutant is detected")

    def test_preflight_passes_a_clean_copy_and_refuses_what_check_bare_does(self) -> None:
        self.assertEqual(self.preflight(self.source), 0)
        self.assertEqual(self.preflight(self.twin), 2)
        link = self.copy_source("pre-link")
        (link / "objects" / "info").mkdir(exist_ok=True)
        (link / "objects" / "info" / "note").symlink_to(self.target)
        self.assertEqual(self.preflight(link), 2, "fingerprint")
        alternates = self.copy_source("pre-alternates")
        (alternates / "objects" / "info").mkdir(exist_ok=True)
        (alternates / "objects" / "info" / "alternates").write_text(str(self.clone / "objects") + "\n")
        self.assertEqual(self.preflight(alternates), 2, "check_bare (RN3)")
        without = mutant(("def preflight(source: Path) -> None:\n    check_bare(source)\n",
                          "def preflight(source: Path) -> None:\n"))
        self.assertEqual(self.preflight(alternates, module=without), 0, "the mutant without check_bare is detected")
        self.assertFalse(list(self.work.iterdir()), "preflight writes nothing")

    def test_a_source_path_that_is_not_ascii(self) -> None:
        """N2: Git's answer is compared as bytes, not decoded as ASCII."""

        place = self.root / "dönnées"
        place.mkdir()
        copy = place / "copy.git"
        shutil.copytree(self.source, copy)
        self.assertEqual(self.preflight(copy), 0)
        self.assertEqual(self.survey("--head", self.ids["c6"], source=copy)[0], 0)

    def test_every_clause_of_the_repository_rule(self) -> None:
        """N3, N5: a gitfile, a ``.git`` symlink, a bare repository whose ``HEAD`` is a dangling symlink, and one with
        ``commondir`` in place of ``objects``, each above ``--out`` and above the source."""

        def gitfile(d: Path) -> None:
            (d / ".git").write_text(f"gitdir: {self.clone}\n")

        def git_link(d: Path) -> None:  # dangling: a live link is caught by the HEAD clause as well
            (d / ".git").symlink_to(d / "elsewhere")

        def dangling(d: Path) -> None:
            (d / "HEAD").symlink_to(d / "nowhere")
            (d / "objects").mkdir()

        def common(d: Path) -> None:
            (d / "HEAD").write_text("ref: refs/heads/main\n")
            (d / "commondir").write_text(str(self.clone) + "\n")

        for label, plant, clause in (
                ("gitfile", gitfile, "marker.is_file() or "), ("git-symlink", git_link, "marker.is_symlink() or "),
                ("dangling-head", dangling, 'os.path.lexists(directory / "HEAD")'),
                ("commondir", common, '("objects", "commondir")')):
            with self.subTest(label):
                place = self.root / f"rule-{label}"
                place.mkdir()
                plant(place)
                self.refused(out=place / "report.json")
                copy = place / "copy.git"
                shutil.copytree(self.source, copy)
                self.refused(source=copy)
                weakened = {"marker.is_file() or ": "", "marker.is_symlink() or ": "",
                            'os.path.lexists(directory / "HEAD")': '(directory / "HEAD").is_file()',
                            '("objects", "commondir")': '("objects",)'}[clause]
                with boundary((clause, weakened)):
                    code, _ = self.survey(out=place / "mutant.json")
                self.assertEqual(code, 0, f"the mutant without the {label} clause writes inside it")


class PartialClone(Survey):
    """(3) A partial copy is a stop, and the stop reads no object, so nothing runs."""

    def setUp(self) -> None:
        super().setUp()
        git(self.source, "config", "uploadpack.allowFilter", "true")
        self.partial = self.root / "partial.git"
        made = run(self.root, "clone", "--quiet", "--bare", "--filter=blob:none", f"file://{self.source}",
                   str(self.partial))
        self.assertEqual(made.returncode, 0, made.stderr)
        self.full = self.root / "full.git"
        git(self.root, "clone", "--quiet", "--bare", str(self.source), str(self.full))
        (self.full / "objects" / "pack").mkdir(parents=True, exist_ok=True)
        self.readme = git(self.source, "rev-parse", self.ids["r0"] + ":README.md")

    def own_signs(self, repository: Path) -> list[dict]:
        listing = run(repository, "config", "--file", str(repository / "config"), "--name-only", "--list")
        keys = [k for k in listing.stdout.decode().splitlines()
                if k == "extensions.partialclone" or k.startswith("remote.") and k.endswith((".promisor",
                                                                                               ".partialclonefilter"))]
        return [{"config": k} for k in keys] + [{"file": f"objects/pack/{p.name}"}
                                                 for p in sorted((repository / "objects" / "pack").glob("*.promisor"))]

    def test_a_filtered_clone_stops_with_its_signs_alone(self) -> None:
        code, report = self.survey("--head", self.ids["c6"], "--at", self.ids["r0"], source=self.partial)
        self.assertEqual(code, 3)
        self.assertEqual(set(report), {"schema", "stop", "partial_clone_signs"})
        self.assertEqual(report["partial_clone_signs"], self.own_signs(self.partial))
        kinds = {next(iter(s.values())).split("/")[-1].rsplit(".", 1)[-1] for s in report["partial_clone_signs"]}
        self.assertEqual(kinds, {"promisor", "partialclonefilter"}, "Git 2.34.1: the remote keys and a .promisor pack")

    def test_each_sign_alone_stops(self) -> None:
        for label, plant, sign in (
                ("extension", ("extensions.partialClone", "origin"), {"config": "extensions.partialclone"}),
                ("promisor", ("remote.x.promisor", "true"), {"config": "remote.x.promisor"}),
                ("bare-key", None, {"config": "remote.x.promisor"}),
                ("filter", ("remote.x.partialclonefilter", "blob:none"), {"config": "remote.x.partialclonefilter"}),
                ("file", "pack-0000.promisor", {"file": "objects/pack/pack-0000.promisor"}),
                ("worktree-config", "config.worktree", {"config": "remote.y.promisor"})):
            with self.subTest(label):
                copy = self.root / f"sign-{label}.git"
                shutil.copytree(self.full, copy)
                if isinstance(plant, tuple):
                    git(self.root, "config", "--file", str(copy / "config"), *plant)
                elif plant is None:
                    with (copy / "config").open("a") as handle:
                        handle.write('[remote "x"]\n\tpromisor\n')
                elif plant == "config.worktree":
                    git(self.root, "config", "--file", str(copy / "config"), "core.repositoryformatversion", "1")
                    git(self.root, "config", "--file", str(copy / "config"), "extensions.worktreeConfig", "true")
                    (copy / "config.worktree").write_text('[remote "y"]\n\tpromisor = true\n')
                    local = mutant(('"config", "--includes"', '"config", "--local", "--includes"'))
                    self.assertEqual(self.survey(source=copy, module=local)[0], 0, "N1: --local misses it")
                else:
                    (copy / "objects" / "pack" / plant).write_bytes(b"")
                code, report = self.survey("--head", self.ids["c6"], source=copy)
                self.assertEqual((code, report), (3, {"schema": pilot_survey.SCHEMA, "stop": "partial clone",
                                                      "partial_clone_signs": [sign]}))
        code, _ = self.survey(source=self.full)
        self.assertEqual(code, 0, "control: the full clone has no sign")

    def test_a_tag_at_a_filtered_out_blob(self) -> None:
        (self.partial / "refs" / "tags").mkdir(parents=True, exist_ok=True)
        (self.partial / "refs" / "tags" / "blobtag").write_text(self.readme + "\n")
        control = run(self.partial, "-c", "protocol.allow=never", "for-each-ref", "--format=%(objecttype)",
                      env=control_env(GIT_NO_REPLACE_OBJECTS="1"))
        self.assertEqual(control.returncode, 128, "control: listing the ref types reads the missing blob")
        code, report = self.survey(source=self.partial)
        self.assertEqual((code, set(report)), (3, {"schema", "stop", "partial_clone_signs"}))
        late = mutant((SIGNS_BLOCK, ""), ('    timings["refs"] = time.monotonic() - started\n',
                                          '    timings["refs"] = time.monotonic() - started\n' + SIGNS_BLOCK))
        code, report = self.survey(source=self.partial, module=late)
        self.assertEqual((code, report), (2, None), "the mutant reading the signs after the refs is refused instead")

    def test_the_stop_runs_neither_marker(self) -> None:
        uploadpack = self.script(self.root / "bin" / "lazy", "lazy-fetch", run_args=True)
        git(self.root, "config", "--file", str(self.partial / "config"), "remote.origin.uploadpack",
            f"{uploadpack} git-upload-pack")
        helper_bin = self.root / "helper-bin"
        self.script(helper_bin / "git-remote-x", "remote-helper", body="exit 1\n")
        helper = self.root / "helper.git"
        shutil.copytree(self.full, helper)
        for key, value in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "x"),
                           ("remote.x.promisor", "true"), ("remote.x.vcs", "x"), ("remote.x.url", "x::nowhere")):
            git(self.root, "config", "--file", str(helper / "config"), key, value)
        path = f"{helper_bin}{os.pathsep}{os.environ['PATH']}"
        with self.hostile_home(), mock.patch.dict(clone_boundary.ENV, {"PATH": path}):
            self.assertEqual(self.survey("--head", self.ids["c6"], "--at", self.ids["r0"], source=self.partial)[0], 3)
            self.assertEqual(self.survey("--head", self.ids["c6"], source=helper)[0], 3)
        self.assertEqual(self.fired(), [], "nothing runs")
        run(self.partial, "cat-file", "-e", self.readme)
        run(helper, "cat-file", "-e", "3" * 40, env=control_env(PATH=path))
        self.assertEqual(self.fired(), ["lazy-fetch", "remote-helper"], "controls: each marker runs without GR41")

    def test_the_filesystem_checks_come_before_the_signs(self) -> None:
        via_commondir = self.copy_source("via-commondir")
        (via_commondir / "commondir").write_text(str(self.partial) + "\n")
        via_objects = self.copy_source("via-objects")
        shutil.rmtree(via_objects / "objects")
        (via_objects / "objects").symlink_to(self.partial / "objects")
        early = mutant((SIGNS_BLOCK, ""), ("    timings: dict = {}\n", "    timings: dict = {}\n" + SIGNS_BLOCK))
        for source in (via_commondir, via_objects):
            with self.subTest(source.name):
                self.refused(source=source)
                code, report = self.survey(source=source, module=early)
                self.assertEqual(code, 3, "the mutant reading the signs first stops on the other repository's")
                self.assertTrue(report["partial_clone_signs"])


class Hostility(Survey):
    def test_no_marker_fires(self) -> None:
        self.plant(self.source, self.root / "hooks-source")
        with self.hostile_home():
            code, _ = self.survey("--head", self.ids["c6"], "--at", self.ids["r0"], "--at", self.ids["c6"])
        self.assertEqual(code, 0)
        self.assertEqual(self.fired(), [], "(5) no repository-local or user-level vector runs")


class NoContent(Survey):
    TOKENS = ("ZQBLOB", "ZQMSG", "ZQBODY", "ZQAUTHOR", "ZQCOMMITTER", "ZQHDRNAME", "ZQHDRVALUE", "ZQTAGMSG",
              "ZQTAGGER")

    def test_no_content_reaches_the_report(self) -> None:
        tokens = self.root / "tokens.git"
        git(self.root, "init", "--quiet", "--bare", str(tokens))
        commits, parent = [], None
        for index in range(3):
            blob = git(tokens, "hash-object", "-w", "--stdin", data=f"ZQBLOB {index}\n".encode())
            tree = git(tokens, "mktree", "-z", data=f"100644 blob {blob}\tf.txt".encode() + b"\0")
            raw = (f"tree {tree}\n" + (f"parent {parent}\n" if parent else "")
                   + f"author ZQAUTHOR{index} <a@example.invalid> 1700000000 +0000\n"
                   + f"committer ZQCOMMITTER{index} <c@example.invalid> 1700000000 +0000\n"
                   + f"x-zqhdrname-{index} ZQHDRVALUE{index}\n\nZQMSG{index} subject\n\nZQBODY{index}\n").encode()
            parent = git(tokens, "hash-object", "-t", "commit", "-w", "--stdin", data=raw)
            commits.append(parent)
        tag = git(tokens, "mktag", data=(f"object {commits[0]}\ntype commit\ntag ann\n"
                                         "tagger ZQTAGGER <t@example.invalid> 1700000000 +0000\n\nZQTAGMSG\n").encode())
        git(tokens, "update-ref", "refs/heads/main", commits[2])
        git(tokens, "update-ref", "refs/heads/middle", commits[1])
        git(tokens, "update-ref", "refs/tags/ann", tag)
        argv = ("--head", commits[2], *(a for c in commits for a in ("--at", c)))
        with Guard().on() as guard:
            code, report = self.survey(*argv, source=tokens)
        self.assertEqual(code, 0)
        self.assertEqual(guard.not_commits, [])
        written = json.dumps(report).upper()
        for token in self.TOKENS:
            self.assertNotIn(token, written)
        self.assertEqual(report["head"]["length"], 3, "control: the commits were read")

        subject = mutant(('        found.append({"parents": parents,',
                          '        found.append({"subject": raw.split(b"\\n\\n", 1)[1][:20].decode(), "parents": parents,'),
                         ('"root_ssds": ssds,', '"root_ssds": ssds, "subject": header["subject"],'))
        _, leaked = self.survey(*argv, source=tokens, module=subject)
        self.assertIn("ZQMSG", json.dumps(leaked), "the mutant writing a subject is detected")
        blob_fed = mutant(('    out = git(source, "cat-file", "--batch",',
                           '    git(source, "cat-file", "--batch", data=(git(source, "ls-tree", "-r", commits[0])'
                           '.split()[2] + b"\\n"))\n    out = git(source, "cat-file", "--batch",'))
        with Guard().on(blob_fed) as guard:
            self.survey(*argv, source=tokens, module=blob_fed)
        self.assertTrue(guard.not_commits, "the guard sees a blob fed to cat-file --batch")


class Mutants(Survey):
    def test_the_checks_mutants_are_killed(self) -> None:
        c6 = self.ids["c6"]
        alternates = self.copy_source("m-alternates")
        (alternates / "objects" / "info").mkdir(exist_ok=True)
        (alternates / "objects" / "info" / "alternates").write_text(str(self.clone / "objects") + "\n")
        inner = self.copy_source("m-inner")
        (inner / "objects" / "info").mkdir(exist_ok=True)
        (inner / "objects" / "info" / "note").symlink_to(self.target)
        scratch = self.root / "m-scratch"
        git(self.root, "init", "--quiet", str(scratch))
        existing = self.work / "m-existing.json"
        existing.write_text("keep\n")
        tree = git(self.source, "rev-parse", c6 + "^{tree}")
        for label, replacements, run_args, kwargs in (
                ("fingerprint dropped", [("    files = fingerprint(source)\n", "    files = {}\n")], (),
                 {"source": inner}),
                ("check_bare dropped", [("    started = time.monotonic()\n    check_bare(source)\n",
                                         "    started = time.monotonic()\n")], (), {"source": alternates}),
                ("out not exclusive", [("    if os.path.lexists(out):\n", "    if False:\n"),
                                       ('out.open("x")', 'out.open("w")')], (), {"out": existing}),
                ("repository check dropped", [("    for directory in (parent, *parent.parents):\n        if repository_at(directory):",
                                               "    for directory in (parent, *parent.parents):\n        if False:")], (),
                 {"out": scratch / "r.json"}),
                ("head commit check dropped", [('    if text(source, "cat-file", "-t", head) != "commit":',
                                                '    if False:')], ("--head", tree), {})):
            with self.subTest(label):
                self.refused(*run_args, **kwargs)
                code, _ = self.survey(*run_args, module=mutant(*replacements), **kwargs)
                self.assertNotEqual(code, 2, f"the mutant ({label}) is not refused")
        self.assertNotEqual(existing.read_text(), "keep\n", "the non-exclusive mutant overwrote the file")

    def test_the_outside_check_is_covered_by_the_repository_rule(self) -> None:
        """An equivalent mutant, recorded rather than contrived: every source that passes ``check_bare`` holds
        ``HEAD`` and ``objects/``, so a path inside it is refused by the repository rule as well."""

        without = mutant(("    outside(source, out)\n", ""))
        for out in (self.source / "r.json", self.source / "refs" / "r.json"):
            with self.subTest(out=out.name):
                self.refused(out=out)
                self.assertEqual(self.survey(out=out, module=without)[0], 2)
                self.assertFalse(out.exists())

    def test_a_report_created_meanwhile_is_never_overwritten(self) -> None:
        out = self.work / "race.json"

        def then_created(source, path):
            original(source, path)
            path.write_text("someone else's\n")

        def quiet_main(module) -> int:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return module.main(["survey", "--source", str(self.source), "--out", str(out)])

        original = pilot_survey.check_out
        before = state(self.source)
        with mock.patch.object(pilot_survey, "check_out", then_created):
            self.assertEqual(quiet_main(pilot_survey), 2)
        self.assertEqual(state(self.source), before, "(4) the source is unchanged")
        self.assertEqual(out.read_text(), "someone else's\n")
        out.unlink()
        overwriting = mutant(('out.open("x")', 'out.open("w")'))
        with mock.patch.object(overwriting, "check_out", then_created):
            self.assertEqual(quiet_main(overwriting), 0, "the mutant overwrites")
        self.assertNotEqual(out.read_text(), "someone else's\n")

    def test_a_failed_write_leaves_no_report(self) -> None:
        """N8: a write failing partway (a full disk, say) removes the file this run created."""

        out = self.work / "full-disk.json"
        real_open = Path.open

        class Full:
            def __init__(self, handle):
                self.handle = handle

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                self.handle.close()

            def write(self, data):
                self.handle.write(data[:10])
                raise OSError(28, "No space left on device")

        def opener(path, mode="r", *args, **kwargs):
            handle = real_open(path, mode, *args, **kwargs)
            return Full(handle) if path == out and mode == "x" else handle

        with mock.patch.object(Path, "open", opener):
            self.assertEqual(self.survey(out=out)[0], 2)
        self.assertFalse(out.exists())
        keeping = mutant(("        out.unlink()  # this run created it: a partial report is never left\n", ""))
        with mock.patch.object(Path, "open", opener):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(keeping.main(["survey", "--source", str(self.source), "--out", str(out)]), 2)
        self.assertTrue(out.exists(), "the mutant leaves a partial report")

    def test_each_sign_mutant_is_killed(self) -> None:
        full = self.root / "m-full.git"
        git(self.root, "clone", "--quiet", "--bare", str(self.source), str(full))
        (full / "objects" / "pack").mkdir(parents=True, exist_ok=True)
        for label, plant, replacement in (
                ("extension", ("extensions.partialClone", "o"), ('variable == b"partialclone"', 'False')),
                ("promisor", ("remote.x.promisor", "true"), ('(b"promisor", b"partialclonefilter")',
                                                             '(b"partialclonefilter",)')),
                ("filter", ("remote.x.partialclonefilter", "blob:none"),
                 ('(b"promisor", b"partialclonefilter")', '(b"promisor",)')),
                ("file", None, ('if item.endswith(b".promisor"):', 'if False:'))):
            with self.subTest(label):
                copy = self.root / f"m-sign-{label}.git"
                shutil.copytree(full, copy)
                if plant:
                    git(self.root, "config", "--file", str(copy / "config"), *plant)
                else:
                    (copy / "objects" / "pack" / "pack-1.promisor").write_bytes(b"")
                self.assertEqual(self.survey(source=copy)[0], 3)
                self.assertEqual(self.survey(source=copy, module=mutant(replacement))[0], 0)


class Structure(Survey):
    def test_imports_and_forbidden_options(self) -> None:
        tree = ast.parse(SOURCE_TEXT)
        imported: dict[str, set[str]] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.setdefault(alias.name, set())
            elif isinstance(node, ast.ImportFrom):
                imported.setdefault(node.module or "", set()).update(a.name for a in node.names)
        self.assertEqual(imported["clone_boundary"], {"check_bare", "fingerprint", "outside", "repository_at"})
        self.assertEqual(imported["pilot_replay"], {"Refused", "check_object_format", "full_id", "git", "text"})
        for module in imported:
            self.assertNotIn(module.split(".")[0], ("subprocess", "pty", "multiprocessing", "ssds", "importlib"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "os":
                self.assertNotRegex(node.attr, r"^(system|popen|exec|spawn|fork)")
        strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
        for forbidden in ("--show-signature", "--textconv", "--filters", "%(contents", "--pretty", "-p"):
            self.assertFalse([s for s in strings if s == forbidden or s.startswith(forbidden + "=")
                              or forbidden.startswith("%") and forbidden in s], forbidden)
        rev_list = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and len(n.args) > 1
                    and isinstance(n.args[1], ast.Constant) and n.args[1].value == "rev-list"]
        self.assertTrue(rev_list)
        for call in rev_list:
            options = {a.value for a in call.args[2:] if isinstance(a, ast.Constant)}
            self.assertLessEqual(options, {"--first-parent", "--reverse", "--objects", "--no-walk", "--count"})

    def test_check_source_keeps_one_owner_of_the_object_format(self) -> None:
        sha256 = self.root / "own-sha256.git"
        git(self.root, "init", "--quiet", "--bare", "--object-format=sha256", str(sha256))
        calls = []
        with mock.patch.object(pilot_replay, "check_object_format", side_effect=lambda r: calls.append(r)):
            pilot_replay.check_source(self.source)
        self.assertEqual(calls, [self.source])
        with self.assertRaises(pilot_replay.Refused):
            pilot_replay.check_object_format(sha256)
        replay_text = (SCRIPTS / "pilot_replay.py").read_text()
        self.assertEqual(replay_text.count('"--show-object-format"'), 1)
        self.assertNotIn("--show-object-format", SOURCE_TEXT)
