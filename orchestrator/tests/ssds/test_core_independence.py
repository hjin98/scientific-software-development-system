"""Core works without the SSDS components, and they change none of its prompts (Manual §26.3, §28; catalogue §31.8;
PC-001; SD-56; Phase H H8R5 to H8R7).

The expected prompts are those of the Core of ``fc572611``, the one ratified with Protocol 7.2.1 and older than any
component. ``data/core-prompts-fc572611.json`` keeps one digest for each, taken after :func:`digest_of` replaced what
no two runs share. To make that file again, unpack ``git archive fc572611 orchestrator/src`` into a directory OLD, add
an empty ``platformdirs.py`` to its ``orchestrator/src`` if that package is not installed (that Core uses it only for a
default path, not needed here), and run from ``orchestrator/``::

    PYTHONPATH=src:. python3 -c 'from pathlib import Path; from tests.ssds.test_core_independence import store
    store("sdp_orchestrator.core", Path("OLD/orchestrator/src").resolve())'
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ssds.admission.genesis import AdmissionHome, GenesisSpec, admit_genesis, prepare_genesis
from ssds.content import read_tree

from ._fixtures import GIT_ENV, human_key, sshsig

REPO_ROOT = Path(__file__).resolve().parents[3]
SRC = REPO_ROOT / "orchestrator/src"
RESOURCES = SRC / "ssds/core/resources/protocol"
STORED = Path(__file__).with_name("data") / "core-prompts-fc572611.json"

#: Every packaged profile: its protocol version, and the Git blob ids of its ``profile.json`` and ``prompts.md`` at
#: ``fc572611``. A new protocol minor version adds a line. A patch release of 7.2 changes 7.2's own line and says so
#: in the same commit; no other line may change (Manual §28).
PROFILES = {
    "sdp-protocol-5.16": ("5.16.0", "b3d4257fcd18af7bdb1799b2db742659bb2403fc",
                          "3730b06393843e9c24406a324f981ab4481858da"),
    "ssdp-protocol-6.0": ("6.0.0", "76c53539a985bc8408f8432932e91e5477696db9",
                          "d127b9eb8da165afd905d4c35cc8b7572b201d56"),
    "ssdp-protocol-6.1": ("6.1.0", "c74b4e0f4cc40530710fea21c83268d917f03612",
                          "4e79f1c5c10fb4f867595ba6ade391a6d97020dc"),
    "ssdp-protocol-6.2": ("6.2.0", "6f21ad0592da343db951ffd56d25aa74a881bd8c",
                          "159c58cbac0a8cf66311ddf7e11ad8eb03644e8c"),
    "ssdp-protocol-6.3": ("6.3.0", "bef61c9ed9e1f273770feb01704e648d1fa0720b",
                          "67f3784dcc7ae259472d176498cc9e4556292898"),
    "ssdp-protocol-6.4": ("6.4.0", "a31330f4e39ba6780942dc6d55e597c3582c3936",
                          "148c719aaf0d41f2c4b89ab0e5bcb8922196177f"),
    "ssdp-protocol-6.5": ("6.5.0", "711f563ecb8e2b7ffe78806474f55f9f971366e4",
                          "3779f69ec5d4a0ca435b4d1f364a3783a5f4f592"),
    "ssdp-protocol-6.6": ("6.6.0", "da5c4b5ae8526a3ea04f988066bf4a78f9a304e3",
                          "83a9bf1cff079b77aae63f69bf44f3b8ba052763"),
    "ssdp-protocol-7.0": ("7.0.0", "d9d562c3407162f8aa9ee38626889f924ed200d5",
                          "f90c56b811639491f3c180bf33a59bf1a9ac23f3"),
    "ssdp-protocol-7.1": ("7.1.0", "002338dae03add91edf60113ff112e08af306bb0",
                          "f90c56b811639491f3c180bf33a59bf1a9ac23f3"),
    "ssdp-protocol-7.2": ("7.2.1", "58f6a5eeb0e90d0e0454f0d600dd7a640e95ba55",
                          "f90c56b811639491f3c180bf33a59bf1a9ac23f3"),
}

# -- fixtures whose every byte is fixed: the prompts name their commits ---------------------------------------------

MANIFEST = """schema = 1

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
"""
WORKPLAN = """---
workplan_id: WP
protocol_version: {version}
status: active
target_branch: main
---

Test workplan body.
"""
DATED = {**GIT_ENV, "GIT_AUTHOR_DATE": "2000-01-01T00:00:00+0000", "GIT_COMMITTER_DATE": "2000-01-01T00:00:00+0000"}
#: The value of every input a stage asks its user for. The digest in it is no fingerprint.
SUPPLIED = "the candidate sha256:" + "1" * 64

#: Renders every stage of every packaged profile, or of the ``only`` one named, in both prompt modes, through one
#: ``main`` and in one process.
RENDER = """
import contextlib, io, json, os, sys
from importlib import import_module

job = json.load(sys.stdin)
if job["source"] is not None:
    sys.path.insert(0, job["source"])
main = import_module(job["root"]).main
core = import_module(job["core"])
profiles, packaged = import_module(job["core"] + ".profile"), import_module(job["core"] + ".protocol_source")
prompts = {}
for profile in [job["only"]] if job["only"] else profiles.available_profile_ids():
    os.chdir(job["repositories"][profile])
    for stage in packaged.resolve_packaged(profile).snapshot.descriptor.stages:
        options = [] if stage.workplan_policy.value == "disallowed" else ["--workplan", "WP"]
        for given in stage.inputs:
            if given.first_class_source == "first_task":
                options += ["--task", job["supplied"]]
            elif given.ownership.value == "required_user" and given.first_class_source is None:
                options += ["--input", given.name + "=" + job["supplied"]]
        for mode in ("local", "web"):
            sys.argv = ["ssds", stage.stage.stage_key, "--prompt-mode", mode, *options, *job["options"]]
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = main()
            prompts["/".join((profile, stage.stage.stage_key, mode))] = [code, out.getvalue(), err.getvalue()]
json.dump({"prompts": prompts, "only": job["only"], "core": core.__file__,
           "loaded": sorted(name for name in sys.modules if name.split(".")[0] == "ssds")}, sys.stdout)
"""


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, env=DATED,
                          check=True).stdout.strip()


class PromptFixture:
    """One repository per profile, with a workplan bound to its version and a known remote; the configuration Core
    alone is given; and an SSDS home with the same configuration, resource limits and each repository's ledger."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.repositories = {profile: self._repository(profile, version)
                             for profile, (version, _, _) in PROFILES.items()}
        projects = "schema_version = 1\n" + "".join(
            f'\n[projects."{profile}"]\nrepo = "{repository}"\nprotocol_profile = "{profile}"\n'
            for profile, repository in self.repositories.items())
        self.config = self.root / "config.toml"
        self.config.write_text(projects, encoding="utf-8")
        self.home = self.root / "home"
        self._genesis()
        (self.home / "config.toml").write_text(projects + '\n[resources]\nblob_budget = "512M"\n', encoding="utf-8")

    def _repository(self, profile: str, version: str) -> Path:
        repository = self.root / profile
        for path, text in {".ssds/manifest.toml": MANIFEST, ".ssds/policy.toml": "schema = 1\n",
                           "workplans/active/WP.md": WORKPLAN.format(version=version)}.items():
            (repository / path).parent.mkdir(parents=True, exist_ok=True)
            (repository / path).write_text(text, encoding="utf-8")
        git(repository, "init", "--quiet", "--initial-branch=main", "--object-format=sha1")
        git(repository, "add", "-A")
        git(repository, "commit", "--quiet", "-m", "baseline")
        git(repository, "remote", "add", "origin", "https://example.invalid/owner/repo.git")
        git(repository, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(repository, "branch", "--quiet", "--set-upstream-to=origin/main")
        return repository

    def _genesis(self) -> None:
        home = AdmissionHome(self.home)
        private, public = human_key(self.root)
        for profile, repository in self.repositories.items():
            prepared = prepare_genesis(
                GenesisSpec(project=profile, ledger_id=profile, product_repository=repository,
                            baseline_commit=git(repository, "rev-parse", "HEAD"), human_keys=(public,),
                            protocol="7.2.1", modes={"*": {"mode": "UNGOVERNED"}}),
                home, lambda commit, repository=repository: read_tree(repository, commit))
            admit_genesis(home, profile, sshsig(private, prepared.message))

    def render(self, core: str, *, source: Path | None, composed: bool = False, only: str | None = None,
               python: str = sys.executable) -> dict:
        """What the ``main`` of ``core``'s own command module renders, or, ``composed``, the composition root's, which
        finds its configuration in the SSDS home. ``source`` is a source tree; with None, ``python``'s installed one."""

        environment = {k: v for k, v in GIT_ENV.items() if k != "PYTHONPATH"}
        environment |= {"HOME": str(self.root), "SSDS_HOME": str(self.home if composed else self.root / "absent")}
        job = {"source": None if source is None else str(source), "root": "ssds.cli" if composed else core + ".cli",
               "core": core, "only": only, "supplied": SUPPLIED,
               "options": [] if composed else ["--config", str(self.config)],
               "repositories": {profile: str(path) for profile, path in self.repositories.items()}}
        result = subprocess.run([python, "-I", "-B", "-c", RENDER], input=json.dumps(job), capture_output=True,
                                text=True, cwd=self.root, env=environment, timeout=600, check=False)
        if result.returncode != 0:
            raise AssertionError(result.stderr)
        return json.loads(result.stdout)

    def differences(self, rendered: dict) -> dict[str, str]:
        """Each prompt that is not the stored one, with the first thing wrong in it."""

        stored = {key: digest for key, digest in json.loads(STORED.read_text(encoding="utf-8")).items()
                  if rendered["only"] in (None, key.split("/")[0])}
        found = {}
        for key in sorted(stored.keys() | rendered["prompts"].keys()):
            if key not in stored or key not in rendered["prompts"]:
                found[key] = "not stored" if key not in stored else "not rendered"
                continue
            code, prompt, errors = rendered["prompts"][key]
            if code != 0 or errors:
                found[key] = f"exit code {code}: {errors}"
                continue
            try:
                if digest_of(prompt, self.repositories[key.split("/")[0]]) != stored[key]:
                    found[key] = "text"
            except ValueError as exc:
                found[key] = str(exc)
        return found


RUN_ID = re.compile(r'^(?:RUN_ID = |  "run_id": ")([^",\n]*)', re.M)
FINGERPRINT = re.compile(r'^(PROMPT_FINGERPRINT = |  "prompt_fingerprint": ")([^",\n]*)', re.M)


def digest_of(prompt: str, repository: Path) -> str:
    """The digest of a prompt without the three things that no two runs share: its run id, its fingerprint on its two
    lines, and the fixture's path. The first two are checked before they are replaced."""

    runs = set(RUN_ID.findall(prompt))
    if len(runs) != 1 or not re.fullmatch("run-[0-9a-f]{32}", run := runs.pop()):
        raise ValueError("run id")
    placed = [value for _, value in FINGERPRINT.findall(prompt)]
    blank = FINGERPRINT.sub(r"\g<1>sha256:" + "0" * 64, prompt)
    if placed != ["sha256:" + hashlib.sha256(blank.encode("utf-8")).hexdigest()] * 2:
        raise ValueError("fingerprint")
    text = blank.replace(run, "<run id>").replace(str(repository), "<repository>")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def store(core: str, source: Path) -> None:
    """Write the stored digests again, from the Core package ``core`` in the source tree ``source``."""

    with tempfile.TemporaryDirectory() as tmp:
        fixture = PromptFixture(Path(tmp))
        prompts = fixture.render(core, source=source)["prompts"]
        digests = {}
        for key, (code, prompt, errors) in prompts.items():
            if code != 0 or errors:
                raise AssertionError(f"{key}: exit code {code}: {errors}")
            digests[key] = digest_of(prompt, fixture.repositories[key.split("/")[0]])
    STORED.write_text(json.dumps(digests, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def remove_components(package: Path) -> None:
    """Delete everything in the package ``ssds`` except ``__init__.py`` and ``core/``."""

    for path in package.iterdir():
        if path.name not in ("__init__.py", "core"):
            shutil.rmtree(path) if path.is_dir() else path.unlink()


def loaded_components(rendered: dict) -> list[str]:
    return [name for name in rendered["loaded"] if name != "ssds" and name.split(".")[1] != "core"]


class CoreAlone(unittest.TestCase):
    def test_cores_own_modules_pass_with_the_components_absent(self) -> None:
        """All of Core's test modules but the installed-product one, whose subject is the installed program."""

        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp).resolve() / "copy"
            listed = subprocess.run(["git", "-C", str(REPO_ROOT), "ls-files", "-z"], capture_output=True, text=True,
                                    check=True).stdout
            for path in filter(None, listed.split("\0")):
                (copy / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO_ROOT / path, copy / path)
            package = copy / "orchestrator/src/ssds"
            remove_components(package)
            git(copy, "init", "--quiet")

            environment = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
            seen = subprocess.run(
                [sys.executable, "-B", "-c", "import ssds, ssds.core; print(ssds.__file__); print(ssds.core.__file__)"],
                capture_output=True, text=True, cwd=copy, env={**environment, "PYTHONPATH": str(package.parent)},
                check=False)
            self.assertEqual(seen.stdout.splitlines(),
                             [str(package / "__init__.py"), str(package / "core/__init__.py")], seen.stderr)
            self.assertEqual(sorted(path.name for path in package.iterdir()), ["__init__.py", "core"])

            modules = sorted(f"tests.{path.stem}" for path in (copy / "orchestrator/tests").glob("test_*.py"))
            modules.remove("tests.test_installed_product")
            run = subprocess.run([sys.executable, str(copy / "orchestrator/scripts/run_core_tests.py"), "-j", "3",
                                  *modules], capture_output=True, text=True, cwd=copy, env=environment, check=False)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_every_packaged_profile_keeps_its_bytes(self) -> None:
        def blob(path: Path) -> str:
            data = path.read_bytes()
            return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

        files = {str(path.relative_to(RESOURCES)): blob(path) for path in RESOURCES.rglob("*") if path.is_file()}
        self.assertEqual(files, {f"{profile}/{name}": identity for profile, (_, *identities) in PROFILES.items()
                                 for name, identity in zip(("profile.json", "prompts.md"), identities)})


class Prompts(unittest.TestCase):
    CURRENT = "ssdp-protocol-7.2"  # the one profile rendered where a change shows in any of them

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.fixture = PromptFixture(Path(cls.tmp.name) / "fixture")
        cls.alone = cls.fixture.render("ssds.core", source=SRC)

    def changed(self, path: str, old: str, new: str) -> Path:
        """A copy of the program's sources with one change."""

        source = Path(self.tmp.name) / self.id().rsplit(".", 1)[1]
        shutil.copytree(SRC, source, ignore=shutil.ignore_patterns("__pycache__"))
        text = (source / path).read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1)
        (source / path).write_text(text.replace(old, new), encoding="utf-8")
        return source

    def test_core_alone_renders_the_prompts_of_fc572611(self) -> None:
        self.assertEqual(len(self.alone["prompts"]), 238)
        self.assertEqual(self.fixture.differences(self.alone), {})

    def test_core_alone_loads_no_component(self) -> None:
        """Also what Core would import, fail to find and pass over: here the components are present."""

        self.assertEqual(self.alone["core"], str(SRC / "ssds/core/__init__.py"))
        self.assertEqual(loaded_components(self.alone), [])

    def test_the_composed_program_renders_the_same_prompts(self) -> None:
        composed = self.fixture.render("ssds.core", source=SRC, composed=True)
        self.assertIn("ssds.dispatcher", composed["loaded"])
        self.assertEqual(self.fixture.differences(composed), {})

    def test_a_fingerprint_of_another_text_is_refused(self) -> None:
        source = self.changed("ssds/core/render.py", 'placeholder_form.encode("utf-8")',
                              '(placeholder_form + " ").encode("utf-8")')
        found = self.fixture.differences(self.fixture.render("ssds.core", source=source))
        self.assertEqual((len(found), set(found.values())), (238, {"fingerprint"}))

    def test_a_change_in_core_shows_in_both_arms(self) -> None:
        source = self.changed("ssds/core/render.py", '"Respond normally first. Your', '"Respond normally first: Your')
        for composed in (False, True):
            with self.subTest(composed=composed):
                rendered = self.fixture.render("ssds.core", source=source, composed=composed, only=self.CURRENT)
                self.assertEqual(self.fixture.differences(rendered), dict.fromkeys(rendered["prompts"], "text"))
                self.assertEqual(len(rendered["prompts"]), 22)

    def test_a_stage_command_replaced_by_the_root_shows_in_the_composed_arm_only(self) -> None:
        source = self.changed("ssds/cli.py", 'compose(("core", core_cli.app.registered_commands)',
                              'compose(("core", map(_replaced, core_cli.app.registered_commands))')
        root = source / "ssds/cli.py"
        text = root.read_text(encoding="utf-8")
        root.write_text(text.replace("\napp = compose(", '''
def _replaced(info):
    import functools

    @functools.wraps(info.callback)
    def command(**options):
        info.callback(**options)
        print("One more line.")

    return CommandInfo(name=info.name, callback=command) if info.name == "review" else info


app = compose(''', 1), encoding="utf-8")
        composed, alone = (self.fixture.render("ssds.core", source=source, composed=composed, only=self.CURRENT)
                           for composed in (True, False))
        self.assertEqual(sorted(self.fixture.differences(composed)),
                         [f"{self.CURRENT}/review/local", f"{self.CURRENT}/review/web"])
        self.assertEqual(self.fixture.differences(alone), {})

    def test_another_digest_in_a_prompt_is_part_of_its_text(self) -> None:
        repository = self.fixture.repositories[self.CURRENT]
        prompt = self.alone["prompts"][f"{self.CURRENT}/verification/local"][1]
        fingerprint = FINGERPRINT.search(prompt).group(2)
        self.assertEqual(prompt.count("1" * 64), 1)
        moved = prompt.replace("1" * 64, "2" * 64)
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            digest_of(moved, repository)
        blank = moved.replace(fingerprint, "sha256:" + "0" * 64)
        renewed = blank.replace("sha256:" + "0" * 64, "sha256:" + hashlib.sha256(blank.encode("utf-8")).hexdigest())
        self.assertNotEqual(digest_of(renewed, repository), digest_of(prompt, repository))


if __name__ == "__main__":
    unittest.main()
