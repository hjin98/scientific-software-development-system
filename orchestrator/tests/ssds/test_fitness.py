"""Manual §26.2 executable architecture fitness, and the shadow-boundary sensor.

The real repository must show no violation. Each discriminator builds a small
synthetic repository that is clean except for one change, and states by hand,
from the Manual's rule, the violations that change must produce; a checker that
accepted the change, or blamed a different rule or file, fails.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from .fitness import COMPONENTS, check

REPO_ROOT = Path(__file__).resolve().parents[3]
PROGRAM_PACKAGE = REPO_ROOT / "orchestrator/src/ssds"
MODEL_STEMS = frozenset({"cases_s5_1", "framework"})

S = "orchestrator/src/ssds"
C = "orchestrator/src/ssds/core"
PYPROJECT = "orchestrator/pyproject.toml"

#: A clean minimal repository: the program package with Core, the components and the root module.
CLEAN: dict[str, str] = {
    PYPROJECT: (
        '[project]\nname = "ssds"\ndependencies = ["typer>=0.12", "python-frontmatter>=1.1"]\n'
        '[project.scripts]\nssds = "ssds.cli:main"\n'
    ),
    f"{S}/__init__.py": 'VERSION = "8.0.0"\n',
    f"{S}/cli.py": (
        "import typer\n"
        "from ssds.core import cli as core_cli\n"
        "from ssds.core.api.v1 import Problem\n"
        "def main():\n    return core_cli.main(typer.Typer())\n"
    ),
    f"{C}/__init__.py": "",
    f"{C}/records.py": "",
    f"{C}/cli.py": "import typer\nfrom .records import *\n",
    f"{C}/application.py": 'ENTRY_POINT_GROUP = "ssds.extensions.v1"\nSTATUS = "ssds.core.discovery"\n',
    f"{C}/api/__init__.py": "",
    f"{C}/api/v1.py": "from ..records import *\n",
    f"{C}/spi/__init__.py": "",
    f"{C}/spi/v1.py": "from ..records import *\n",
    f"{S}/api/__init__.py": "",
    f"{S}/api/v1.py": "from ssds.derivation import *\n",
    f"{S}/spi/__init__.py": "",
    f"{S}/spi/v1.py": "",
    f"{S}/ledger/read.py": "import subprocess\nsubprocess.run(['git', *HARDENED, 'cat-file', '--batch'])\n",
    f"{S}/ledger/qualification.py": "",
    f"{S}/ledger/append.py": "import subprocess\nsubprocess.run(['git', *HARDENED, 'update-ref', 'refs/ssds/ledger/x'])\n",
    f"{S}/ledger/restore.py": "",
    f"{S}/admission/request.py": "",
    f"{S}/admission/genesis.py": (
        "from ssds.ledger import append, qualification\n"
        "from ssds import derivation\n"
        "from ssds.core.api.v1 import DigestRef\n"
    ),
    f"{S}/interface/render.py": "",
    f"{S}/content/model.py": "import frontmatter\nTEXT = b''.decode('utf-8', 'replace')\nKIND = 'commit'\n",
    f"{S}/derivation/strata.py": (
        "from __future__ import annotations\n"
        "import hashlib, json\n"
        "from collections import abc\n"
        "from ..ledger import read\n"
        "from ssds import content, analyzers\n"
    ),
    "orchestrator/tests/__init__.py": "",
    "orchestrator/tests/ssds/__init__.py": "",
    "orchestrator/tests/ssds/test_example.py": '"""Expected values from qualification/ssds80/models/cases_s5_1.py."""\nimport unittest\n',
    **{f"{S}/{component}/__init__.py": "" for component in COMPONENTS},
}


def _git_files(root: Path = REPO_ROOT) -> list[str]:
    """Every tracked or not ignored file, by its exact name (without ``-z`` Git quotes an unusual one)."""

    listed = subprocess.run(  # noqa: S603
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True, check=True,
    )
    return [os.fsdecode(name) for name in listed.stdout.split(b"\0") if name]


def _run(changes: dict[str, str | Path | None]) -> set[tuple[str, str]]:
    """The violations of the clean repository with ``changes``: a text, a link's target, or None for no file."""

    files = {**CLEAN, **changes}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for relative, text in files.items():
            if text is None:
                continue
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(text, Path):
                path.symlink_to(text)
            else:
                path.write_text(text, encoding="utf-8")
        listed = sorted(relative for relative, text in files.items() if text is not None)
        return {(v.code, v.path) for v in check(root, listed, MODEL_STEMS)}


class RealRepositoryTests(unittest.TestCase):
    def test_repository_has_no_fitness_violation(self) -> None:
        stems = frozenset(
            path.stem for path in (REPO_ROOT / "qualification/ssds80/models").glob("*.py")
        )
        violations = check(REPO_ROOT, _git_files(), stems)
        self.assertEqual(violations, [], "\n".join(map(str, violations)))

    def test_files_are_listed_by_their_exact_names(self) -> None:
        names = sorted(["caf\u00e9.py", 'a "quote".py', "two\nlines.py", "plain.py"])
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            for name in names:
                (Path(tmp) / name).write_text("", encoding="utf-8")
            self.assertEqual(sorted(_git_files(Path(tmp))), names)

    def test_every_component_package_exists_so_the_rules_are_not_vacuous(self) -> None:
        for component in (*COMPONENTS, "api", "spi", "core"):
            self.assertTrue((PROGRAM_PACKAGE / component / "__init__.py").is_file(), component)
        self.assertTrue((PROGRAM_PACKAGE / "cli.py").is_file())
        self.assertTrue((PROGRAM_PACKAGE / "__init__.py").is_file(), "one regular package (A7)")
        self.assertGreater(len(list((PROGRAM_PACKAGE / "core").rglob("*.py"))), 10)


class CleanSyntheticRepositoryTests(unittest.TestCase):
    def test_the_clean_fixture_is_clean(self) -> None:
        """Positive control: every allowed edge of the fixture is accepted."""

        self.assertEqual(_run({}), set())


class _Discriminator(unittest.TestCase):
    def assertViolations(self, changes: dict[str, str | Path | None], expected: set[tuple[str, str]]) -> None:
        self.assertEqual(_run(changes), expected)

    def assertEach(self, relative: str, codes: str, *texts: str, beside: dict[str, str] | None = None) -> None:
        """Each text alone, as the source file ``relative``, gives exactly the rule ``codes`` for that file."""

        path = f"{S}/{relative}"
        for text in texts:
            with self.subTest(path=relative, text=text):
                self.assertViolations({**(beside or {}), path: text + "\n"}, {(code, path) for code in codes.split()})


class DependencyRuleDiscriminatorTests(_Discriminator):
    """One broken rule per synthetic repository; the expected violations are stated from §26.2."""

    def test_content_may_not_import_the_ledger(self) -> None:
        path = f"{S}/content/model.py"
        self.assertViolations({path: "from ssds.ledger import read\n"}, {("F1", path)})

    def test_analyzers_may_import_only_core_public_api(self) -> None:
        path = f"{S}/analyzers/python.py"
        self.assertViolations({path: "from ssds.core import records\n"}, {("F11", path)})
        self.assertViolations({path: "from ssds.core import cli\n"}, {("F11", path)})

    def test_derivation_may_not_import_ledger_qualification(self) -> None:
        path = f"{S}/derivation/view.py"
        self.assertViolations({path: "from ..ledger import qualification\n"}, {("F2", path)})
        # A declared public module is recognized before its file exists.
        self.assertViolations(
            {path: "from ..ledger import qualification\n", f"{S}/ledger/qualification.py": None}, {("F2", path)}
        )

    def test_derivation_may_not_import_core(self) -> None:
        path = f"{S}/derivation/view.py"
        self.assertViolations({path: "from ssds.core.api.v1 import DigestRef\n"}, {("F2", path)})

    def test_an_import_under_type_checking_still_counts(self) -> None:
        path = f"{S}/derivation/view.py"
        text = "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from ssds.admission import request\n"
        self.assertViolations({path: text}, {("F2", path)})

    def test_only_admission_imports_the_append_api(self) -> None:
        for owner in ("interface", "dispatcher", "derivation", "api"):
            path = f"{S}/{owner}/x.py"
            for writer in ("append", "restore"):
                with self.subTest(owner=owner, writer=writer):
                    self.assertViolations({path: f"import ssds.ledger.{writer} as writer\n"}, {("F3", path)})
        path = f"{S}/cli.py"
        for writer in ("append", "restore"):
            self.assertViolations({path: f"from ssds.ledger import {writer}\n"}, {("F3", path)})

    def test_the_ledger_package_does_not_re_export_append(self) -> None:
        path = f"{S}/ledger/__init__.py"
        for writer in ("append", "restore"):
            self.assertViolations({path: f"from . import {writer}\n"}, {("F3", path)})

    def test_the_ledger_imports_no_other_component(self) -> None:
        path = f"{S}/ledger/store.py"
        self.assertViolations({path: "from ssds import derivation\n"}, {("F3", path)})

    def test_admission_never_imports_dispatcher_or_interface(self) -> None:
        path = f"{S}/admission/validate.py"
        self.assertViolations({path: "from ssds import dispatcher\n"}, {("F4", path)})
        self.assertViolations({path: "from ssds.interface import render\n"}, {("F4", path)})

    def test_dispatcher_uses_only_the_admission_request_api(self) -> None:
        path = f"{S}/dispatcher/schedule.py"
        self.assertViolations({path: "from ssds.admission import request\n"}, set())
        self.assertViolations({path: "import ssds.admission\n"}, {("F11", path)})
        self.assertViolations({path: "from ssds.admission import genesis\n"}, {("F11", path)})

    def test_dispatcher_reads_only_ledger_qualification(self) -> None:
        path = f"{S}/dispatcher/schedule.py"
        self.assertViolations({path: "from ssds.ledger import read\n"}, {("F5", path)})

    def test_interface_never_imports_the_dispatcher(self) -> None:
        path = f"{S}/interface/render.py"
        self.assertViolations({path: "from ssds import dispatcher\n"}, {("F6", path)})

    def test_core_imports_no_component_and_not_the_root_module(self) -> None:
        path = f"{C}/application.py"
        self.assertViolations({path: "import ssds.derivation\n"}, {("F7", path)})
        self.assertViolations({path: "from ssds import cli\n"}, {("F7", path)})
        self.assertViolations({path: "from .. import ledger\n"}, {("F7", path)})
        self.assertViolations({path: "NAME = 'ssds.ledger.append'\n"}, {("F7", path)})
        self.assertViolations({path: "NAME = 'ssds.cli'\n"}, {("F7", path)})

    def test_derivation_reads_no_clock_environment_network_or_process(self) -> None:
        path = f"{S}/derivation/view.py"
        for text in ("import time\n", "from os import environ\n", "import socket\n", "from datetime import datetime\n",
                     "import pathlib\n", "import random\n"):
            with self.subTest(text=text):
                self.assertViolations({path: text}, {("F8", path)})
        self.assertViolations({path: "import subprocess\n"}, {("F8", path), ("B1", path)})

    def test_derivation_performs_no_io_through_builtins(self) -> None:
        path = f"{S}/derivation/view.py"
        self.assertViolations({path: "def f(p):\n    return open(p).read()\n"}, {("F8", path)})

    def test_derivation_names_no_content_reader_l4a(self) -> None:
        """Gate-lift plan §4.6, L4a: the parent reader, ``ancestry`` and ``branch_head`` reach derivation only from its
        caller, as ``read_tree`` does."""

        path = f"{S}/derivation/view.py"
        for name in ("commit_parents", "ancestry", "branch_head"):
            for text in (f"from ssds.content import {name}\n",
                         f"import ssds.content as c\ndef f(r):\n    return c.{name}(r)\n"):
                with self.subTest(text=text):
                    self.assertViolations({path: text}, {("F8", path)})
        self.assertViolations({path: "def f(h):\n    return h.ancestry\n"}, set())  # the History attribute is pure

    def test_derivation_reaches_no_git_reader_through_a_permitted_facade(self) -> None:
        """Review 0e49deb N2: the content facade exposes read_tree; derivation must not use it."""

        path = f"{S}/derivation/view.py"
        for text in ("from ssds.content import read_tree\ndef f(r):\n    return read_tree(r, 'HEAD')\n",
                     "from ssds import content\ndef f(r):\n    return content.read_tree(r, 'HEAD')\n",
                     "from ..ledger.read import read_chain\n",
                     "import ssds.content\ndef f(r):\n    return ssds.content.read_tree(r, 'HEAD')\n",
                     "from ..ledger import read\ndef f(r):\n    return read.read_chain(r, 'demo')\n",
                     "import ssds.content as c\ndef f(r):\n    return c.read_tree(r, 'HEAD')\n"
                     "def g():\n    import collections as c\n    return c.Counter()\n"):
            with self.subTest(text=text):
                self.assertViolations({path: text}, {("F8", path)})
        pure = ("from dataclasses import dataclass\n@dataclass\nclass Snapshot:\n    read_raw: bytes\n"
                "def f(snapshot):\n    return snapshot.read_raw\n")
        self.assertViolations({path: pure}, set())  # Review 517af45 NF1: an unrelated attribute of that name is pure
        unrelated = ("def f():\n    import ssds.content as c\n    return c.TreeView\n"
                     "def g(c):\n    return c.read_raw\n")
        self.assertViolations({path: unrelated}, set())  # Review d8bdfd3 NF6: another scope's binding
        aliased = "import ssds.content as c\nreader = c\nvalue = reader.read_tree\n"
        self.assertViolations({path: aliased}, {("F8", path)})  # d8bdfd3 NF6: an assignment alias
        before_rebinding = "import ssds.content as c\nx = c.read_tree\nc = None\n"
        self.assertViolations({path: before_rebinding}, {("F8", path)})  # b341109 NF7: binding order
        annotated = ("import ssds.content as c\nclass Snapshot:\n    read_raw: bytes\n"
                     "def f(snapshot):\n    c: Snapshot = snapshot\n    return c.read_raw\n")
        self.assertViolations({path: annotated}, set())  # b341109 NF7: an annotated local shadows
        class_local = ("class K:\n    import ssds.content as c\n    def m(self):\n        return c.read_raw\n"
                       "c = object()\n")
        self.assertViolations({path: class_local}, set())  # b341109 NF7: methods do not see the class body
        # Reviews df911c0 and 39fe39b NF8: Python's binding and evaluation order, with the expected outcomes
        # the Review states. A bare annotation binds nothing; a class body runs where it stands; a function
        # may be called before a later rebinding; a name assigned in a function is local to all of it.
        reaches = {
            "annotation_only": "import ssds.content as c\nc: object\nx = c.read_tree\n",
            "class_body_before_rebinding": "import ssds.content as c\nclass K:\n    r = c.read_tree\nc = None\n",
            "called_before_rebinding": "import ssds.content as c\ndef f():\n    return c.read_tree\nf()\nc = None\n",
            # Siblings: defaults, decorators and class bases are evaluated in the enclosing scope at definition.
            "default_argument": "import ssds.content as c\ndef f(r=c.read_tree):\n    return r\n",
            "decorator": "import ssds.content as c\n@c.read_tree\ndef f():\n    pass\n",
            "class_base": "import ssds.content as c\nclass K(c.read_raw):\n    pass\n",
        }
        for name, text in reaches.items():
            with self.subTest(case=name):
                self.assertViolations({path: text}, {("F8", path)})
        local_throughout = "import ssds.content as c\ndef f():\n    x = c.read_tree\n    c = None\n    return x\n"
        self.assertViolations({path: local_throughout}, set())  # NF8: an unbound local, never the module's c

    def test_derivation_imports_no_third_party_module(self) -> None:
        path = f"{S}/derivation/view.py"
        self.assertViolations({path: "import typer\n"}, {("F8", path)})
        self.assertViolations({path: "import yaml\n"}, {("F12", path)})

    def test_program_source_lives_under_orchestrator_src_ssds(self) -> None:
        for stray in ("src/ssds/x.py", "orchestrator/ssds/x.py", "tools/ssds/x.py"):
            with self.subTest(stray=stray):
                self.assertViolations({stray: ""}, {("F9", stray)})

    def test_one_program_distribution(self) -> None:
        path = "tools/pyproject.toml"
        self.assertViolations({path: '[project]\nname = "ssds"\n'}, {("F9", PYPROJECT)})

    def test_one_composition_root(self) -> None:
        text = CLEAN[PYPROJECT] + 'ssds-admin = "ssds.admission.genesis:main"\n'
        self.assertViolations({PYPROJECT: text}, {("F10", PYPROJECT)})
        other = "tools/pyproject.toml"
        self.assertViolations(
            {other: '[project]\nname = "x"\n[project.scripts]\nssds = "x:main"\n'}, {("F10", other)}
        )
        path = f"{S}/admission/genesis.py"
        self.assertViolations({path: "if __name__ == '__main__':\n    pass\n"}, {("F10", path)})
        main = f"{S}/__main__.py"
        self.assertViolations({main: ""}, {("F0", main)})
        core_main = f"{C}/__main__.py"
        self.assertViolations({core_main: ""}, {("F10", core_main)})

    def test_the_program_is_not_an_extension_of_itself(self) -> None:
        text = CLEAN[PYPROJECT] + '[project.entry-points."ssds.extensions.v1"]\nx = "ssds.cli:main"\n'
        self.assertViolations({PYPROJECT: text}, {("F10", PYPROJECT)})

    def test_no_private_cross_module_import(self) -> None:
        path = f"{S}/content/model.py"
        self.assertViolations({path: "from ssds.analyzers import _helper\n"}, {("F11", path)})
        self.assertViolations({path: "from ssds.analyzers.python import imports\n"}, {("F11", path)})

    def test_no_dynamic_import_or_code_execution(self) -> None:
        path = f"{S}/content/model.py"
        self.assertViolations({path: "import importlib\n"}, {("F11", path)})
        self.assertViolations({path: "m = __import__('ssds.ledger.append')\n"}, {("F11", path)})
        self.assertViolations({path: "exec('x = 1')\n"}, {("F11", path)})

    def test_no_component_imports_the_facades_or_the_root_module(self) -> None:
        path = f"{S}/derivation/view.py"
        self.assertViolations({path: "from ssds.api import v1\n"}, {("F12", path)})
        path = f"{S}/admission/x.py"
        self.assertViolations({path: "from ssds import cli\n"}, {("F12", path)})

    def test_the_top_package_imports_nothing(self) -> None:
        path = f"{S}/__init__.py"
        self.assertViolations({path: "from . import derivation\n"}, {("F12", path)})

    def test_only_declared_dependencies(self) -> None:
        path = f"{S}/content/model.py"
        self.assertViolations({path: "import yaml\n"}, {("F12", path)})

    def test_every_module_has_an_owner(self) -> None:
        path = f"{S}/util.py"
        self.assertViolations({path: ""}, {("F0", path)})

    def test_nothing_imports_or_loads_the_stage_s_models(self) -> None:
        test = "orchestrator/tests/ssds/test_example.py"
        self.assertViolations({test: "from qualification.ssds80.models import cases_s5_1\n"}, {("F13", test)})
        self.assertViolations({test: "import cases_s5_1\n"}, {("F13", test)})
        self.assertViolations(
            {test: "import sys\nsys.path.insert(0, 'qualification/ssds80/models')\n"}, {("F13", test)}
        )
        core_test = "orchestrator/tests/test_core_example.py"
        self.assertViolations({core_test: "import framework\n"}, {("F13", core_test)})
        path = f"{S}/derivation/view.py"
        self.assertViolations({path: "import framework\n"}, {("F13", path)})


class ShadowBoundarySensorTests(_Discriminator):
    """G2 workplan §5.1 item 2: only the ledger append moves a ref or writes Git objects."""

    def test_writing_git_subcommands_appear_only_in_the_append(self) -> None:
        path = f"{S}/ledger/read.py"
        self.assertViolations({path: "ARGS = ['git', *HARDENED, 'push']\n"}, {("B1", path)})
        path = f"{S}/content/git.py"
        self.assertViolations({path: "ARGS = ['git', *HARDENED, 'update-ref']\n"}, {("B1", path)})
        self.assertViolations({path: "ARGS = ['git', *HARDENED, '-C', 'repo', 'push']\n"}, {("B1", path)})
        self.assertViolations({path: "run(repo, ['hash-object', '-w'])\n"}, {("B1", path)})
        self.assertViolations({path: "run(repo, ['cat-file', '--batch'])\n"}, set())

    def test_only_content_and_ledger_start_processes(self) -> None:
        path = f"{S}/admission/genesis.py"
        self.assertViolations({path: "import subprocess\n"}, {("B1", path)})
        self.assertViolations({path: "import os\nos.system('git push')\n"}, {("B1", path)})


    def test_phase_f_named_exceptions_and_nothing_else(self) -> None:
        """Phase F plan §2's four named modules, and the rerun-commit writer ``dispatcher.effects`` (SD-164; gate-lift
        plan §4.7, R64), may start a process; only three of them, beside the ledger append, may run a writing Git
        subcommand: ``admission.publish``, built at L7a (the integration ref's compare-and-swap, ``F_k`` and ``C_n``;
        the integration design I9), the Git-envelope transport and ``dispatcher.effects``. A near-miss name or another
        module of the same owner may not."""

        for module in ("admission/publish.py", "interface/envelope.py", "dispatcher/runner.py", "dispatcher/harness.py",
                       "dispatcher/effects.py"):
            self.assertViolations({f"{S}/{module}": "import subprocess\n"}, set())
        for module in ("admission/publish.py", "interface/envelope.py", "dispatcher/effects.py"):
            self.assertViolations({f"{S}/{module}": "import subprocess\nARGS = ['git', *HARDENED, 'update-ref']\n"}, set())
        for module in ("dispatcher/runner.py", "dispatcher/harness.py"):
            path = f"{S}/{module}"
            self.assertViolations({path: "import subprocess\nARGS = ['git', *HARDENED, 'push']\n"}, {("B1", path)})
        for module in ("admission/publisher.py", "admission/request.py", "interface/commands.py", "dispatcher/issue.py"):
            path = f"{S}/{module}"
            self.assertViolations({path: "import subprocess\n"}, {("B1", path)})

    def test_a_writing_subcommand_after_an_expanded_argument(self) -> None:
        """Phase H H6R2: the shared options, which are expanded, do not hide the subcommand from B1."""

        path = f"{S}/content/git.py"
        for options in ("'-c', 'core.hooksPath=/dev/null'", "*HARDENED"):
            with self.subTest(options=options):
                found = _run({path: f"ARGS = ['git', '-C', repo, {options}, 'update-ref', r]\n"})
                self.assertEqual({v for v in found if v[0] == "B1"}, {("B1", path)})

    def test_every_git_command_holds_the_shared_options(self) -> None:
        """Phase H H6R2: outside Core, a runner cannot start Git without H6R1's options."""

        for module in ("ledger/read.py", "content/git.py", "admission/publish.py", "interface/envelope.py"):
            path = f"{S}/{module}"
            with self.subTest(module=module):
                self.assertViolations({path: "ARGS = ['git', 'cat-file', '--batch']\n"}, {("B2", path)})
                self.assertViolations({path: "ARGS = ('git', '-C', repo, *options, 'cat-file')\n"}, {("B2", path)})
                for shared in ("HARDENED", "_NO_REPLACE"):
                    self.assertViolations({path: f"ARGS = ['git', '-C', repo, *{shared}, 'cat-file']\n"}, set())
        self.assertViolations({f"{C}/records.py": "ARGS = ['git', 'cat-file']\n"}, set())


#: Where the forms below stand: the Interface, Admission, derivation, and a module that starts Git but writes nothing.
VIEW, CHECKS, PURE, GIT = "interface/render.py", "admission/validate.py", "derivation/view.py", "content/git.py"
#: The option lists of ``content/git.py``, as that module binds them.
OPTIONS = "_NO_REPLACE = ['-c', 'core.useReplaceRefs=false']\n_PINNED = ['-c', 'core.quotePath=true']\n"

#: A module that derivation's package gives out as a name of its own.
QUERIES = {f"{S}/derivation/__init__.py": "from . import queries\n", f"{S}/derivation/queries.py": ""}


class EvasionTests(_Discriminator):
    """Phase H plan H8R2: other spellings of what the rules forbid, each one change to the clean repository."""

    def test_dynamic_code_by_any_name(self) -> None:
        self.assertEach(
            VIEW, "F11",
            "import importlib",
            "from importlib import import_module",
            "X = __import__('ssds.dispatcher')",
            "exec('import ssds.dispatcher')",
            "eval('1')",
            "compile('1', 'x', 'eval')",
            "load = __import__\nX = load('ssds.dispatcher')",
            "run = exec\nrun('import ssds.dispatcher')",
            "import builtins\nX = builtins.__import__('ssds.dispatcher')",
            "from builtins import exec as run\nrun('1')",
            "import builtins\ngetattr(builtins, 'ex' + 'ec')('1')",
            "X = __builtins__['__import__']('ssds.dispatcher')",
            "import pkgutil\nX = pkgutil.resolve_name('ssds.dispatcher')",
            "import runpy\nrunpy.run_module('ssds.dispatcher')",
            "import sys\nX = sys.modules['ssds.dispatcher']",
            "from sys import modules\nX = modules['ssds.dispatcher']",
            "from sys import *\nX = modules['ssds.dispatcher']",
            "X = __loader__.load_module('ssds.interface.render')",
            "X = __spec__.loader",
            "import pickle\nX = pickle.loads(b'cssds.dispatcher\\nJournal\\n.')",
            "import marshal",
            "import shelve",
            "import zipimport",
        )

    def test_every_static_import_form(self) -> None:
        self.assertEach(
            VIEW, "F6",
            "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from ssds import dispatcher",
            "if False:\n    from ssds import dispatcher",
            "def f():\n    try:\n        import ssds.dispatcher as d\n    except ImportError:\n        d = None",
            "from .. import dispatcher as d",
        )
        self.assertEach(VIEW, "F6 F11", "from ssds.dispatcher import *")  # the owner, and every name of it
        self.assertEach(VIEW, "F3 F11", "from ssds import ledger\ndef f():\n    return ledger.append.append_entry")
        self.assertEach(CHECKS, "F11", "from ssds.ledger.signatures import verify", "from ssds.ledger.read import _git")

    def test_an_attribute_chain_is_an_import_of_the_module_it_reaches(self) -> None:
        self.assertEach(VIEW, "F6", "import ssds\ndef f():\n    return ssds.dispatcher.Journal")
        self.assertEach(VIEW, "F3",
                        "import ssds.ledger.qualification\ndef f():\n    return ssds.ledger.append.append_entry")
        self.assertEach(CHECKS, "F11", "from ssds.ledger import read as reader\ndef f():\n    return reader._git",
                        "from ssds.core.api import v1\nX = v1._parse")
        self.assertEach(PURE, "F11", "import ssds.content as c\ndef f():\n    return c.git.run",
                        beside={f"{S}/{GIT}": ""})
        # Every internal module, not one by name: the reach at ``derivation.attention`` (finding F-H8-1) and any other.
        self.assertEach(VIEW, "F11", "from ssds import derivation\nX = derivation.strata.KINDS",
                        "from ssds import derivation\nX = derivation.attention.NINE_KINDS",
                        beside={f"{S}/derivation/attention.py": ""})
        self.assertEach("core/application.py", "F7", "import ssds\ndef f():\n    return ssds.ledger",
                        "import ssds\ndef f():\n    return ssds.derivation.queries",
                        beside=QUERIES)

    def test_a_module_that_its_package_gives_out_is_judged_as_the_package(self) -> None:
        """It is no internal of it, but who may not import the package may not reach the module either."""

        python = {f"{S}/analyzers/__init__.py": "from . import python\n", f"{S}/analyzers/python.py": ""}
        self.assertEach(VIEW, "F6", "import ssds\ndef f():\n    return ssds.analyzers.python.parse", beside=python)
        self.assertEach("ledger/read.py", "F3", "import ssds\ndef f():\n    return ssds.derivation.queries.status", beside=QUERIES)
        self.assertViolations({f"{S}/{VIEW}": "from ssds import derivation\nX = derivation.queries.status\n", **QUERIES}, set())

    def test_core_names_no_component_in_a_string(self) -> None:
        self.assertEach("core/application.py", "F7",
                        "import importlib\ndef f():\n    return importlib.import_module('ssds.ledger')")

    def test_a_public_module_does_not_give_the_writer_on(self) -> None:
        request = f"{S}/admission/request.py"
        for text in ("from ssds.admission import request as rq\ndef f():\n    return rq.append_entry\n",
                     "from ssds.admission.request import append_entry\n"):
            with self.subTest(text=text):
                self.assertViolations(
                    {f"{S}/{VIEW}": text, request: "from ssds.ledger.append import append_entry\n"}, {("F3", request)})
        self.assertEach("admission/request.py", "F3", "from ssds.ledger import append",
                        "import ssds.ledger.read\nadd = ssds.ledger.append.append_entry",
                        "from ssds.ledger.append import AppendFailed, append_entry")
        self.assertEach("ledger/qualification.py", "F3", "from .restore import restore_ref")

    def test_nothing_comes_through_another_owners_module(self) -> None:
        self.assertEach(VIEW, "F11", "from ssds.ledger.qualification import *")
        self.assertEach(VIEW, "F11", "from ssds.ledger.qualification import subprocess as sp",
                        beside={f"{S}/ledger/qualification.py": "import subprocess\n"})
        self.assertEach(CHECKS, "F11", "from ssds.ledger import append as ap\nap.subprocess.run(['x'])",
                        "from ssds.ledger.append import subprocess as sp", "from ssds.ledger.read import os")
        self.assertEach(PURE, "F11", "from ssds.content import *")

    def test_processes_by_any_name(self) -> None:
        self.assertEach(
            CHECKS, "B1",
            "import subprocess",
            "import subprocess as sp",
            "import os\nos.system('git push')",
            "import os as o\no.system('git push')",
            "from os import system\nsystem('git push')",
            "from os import *",
            "import os\nf = os.system\nf('git push')",
            "import posix\nposix.system('git push')",
            "import _posixsubprocess",
            "import asyncio\nasyncio.create_subprocess_exec('git', 'push')",
            "from asyncio import create_subprocess_shell as start",
            "from concurrent.futures import ProcessPoolExecutor",
            "import ctypes\nctypes.CDLL(None).system(b'git push')",
        )

    def test_the_subcommand_of_an_argument_list(self) -> None:
        """The ordinary word ``fetch`` is refused as a list's subcommand and nowhere else."""

        for body in (
            "_git(repo, ['push'])",
            "A = ['git', *_NO_REPLACE]\nA += ['push']",
            "A = ['git', *_NO_REPLACE, 'push']",
            "A = ['git', *_NO_REPLACE, '-C', x, 'push']",
            # Only the reading of the options finds these six.
            "_git(repo, ['-c', 'gc.auto=0', 'fetch'])",
            "A = ['git', *_NO_REPLACE, '--git-dir', x, 'fetch']",
            "A = ['git', *_NO_REPLACE, '--work-tree', x, 'fetch']",
            "A = ['git', *_NO_REPLACE, '--namespace', x, 'fetch']",
            "A = ['git', *_NO_REPLACE, f'--git-dir={x}', 'fetch']",
            "A = ['/usr/bin/git', 'fetch']",
            "A = ['git', *_NO_REPLACE, f'-C{x}', 'fetch']",  # a formatted option holds its value
            "A = ['git', *_NO_REPLACE, 'fetch']",
            "A = ('git', *_NO_REPLACE, 'fetch')",  # a tuple is an argument list too
            "_git(repo, [*_PINNED, 'fetch'])",
            "A = ['git', *_NO_REPLACE, '-C', repo, 'fetch']",
        ):
            self.assertEach(GIT, "B1", OPTIONS + body)

    def test_a_word_of_git_alone_is_refused_wherever_it_stands(self) -> None:
        for body in (
            "GIT = 'git'\nA = [GIT, 'push']",
            "A = ['git', *_NO_REPLACE]\nA.append('push')",
            "SUB = 'update-ref'\nA = ['git', *_NO_REPLACE, SUB]",
            "run('update-ref', 'x')",
            "C = {'w': 'commit-tree'}",
        ):
            self.assertEach(GIT, "B1", OPTIONS + body)
        self.assertEach(GIT, "", "'push'", "def f():\n    'push'")  # a docstring is no such string

    def test_the_added_subcommands(self) -> None:
        for word in ("checkout-index", "config", "fast-import", "fetch-pack", "filter-branch", "index-pack",
                     "pack-objects", "pack-refs", "prune-packed", "repack", "send-pack", "unpack-objects",
                     "update-server-info"):
            self.assertEach(GIT, "B1", f"{OPTIONS}A = ['git', *_NO_REPLACE, '{word}', 'x']")

    def test_derivation_io_by_any_name(self) -> None:
        self.assertEach(PURE, "F8", "import time", "open('/x')", "o = open\no('/x')", "f = [print, input]",
                        "def f(open):\n    return open('/x')")  # a call counts whoever binds the name, as before
        self.assertEach(PURE, "F11", "import builtins\nbuiltins.open('/x')")

    def test_entries_and_files(self) -> None:
        self.assertEach(CHECKS, "F10", "if '__main__' == __name__:\n    pass",
                        "if __name__ in ('__main__',):\n    pass")
        for path, content, code in (
            ("orchestrator/setup.py", "from setuptools import setup\nsetup()\n", "F10"),
            ("orchestrator/setup.cfg", "[options.entry_points]\nconsole_scripts =\n    ssds2 = x:main\n", "F10"),
            (f"{S}/content/fast.so", "x", "F9"),
            (f"{S}/content/rules.txt", "import subprocess\n", "F9"),
            (f"{S}/content/linked", Path("/tmp"), "F9"),
            (f"{S}/content/linked.py", Path("__init__.py"), "F9"),
            ("orchestrator/src/alias.txt", Path("target.txt"), "F9"),
            (f"{S}/content/dangling.py", Path("nowhere.py"), "F9"),
        ):
            with self.subTest(path=path):
                self.assertViolations({path: content}, {(code, path)})

    def test_what_only_looks_like_one_of_them(self) -> None:
        """A parameter named ``os``, a piece of a formatted text, and data that Core carries."""

        for path, text in ((CHECKS, "def label(os):\n    return os.system\n"),
                           (CHECKS, "import platform as os\nlabel = os.system()\n"),
                           (GIT, OPTIONS + "def label(n):\n    return f'push{n}'\n"),
                           (CHECKS, "def label(n):\n    return f'__main__{n}'\n"),
                           ("core/resources/data.py", "import ssds.ledger\n"),
                           ("core/resources/template.py", "{{ name }} = {% x %}\n"),
                           ("core/resources/nested/pyproject.toml", "{% template %}\n"),
                           ("core/resources/nested/pyproject.toml", "[project]\nname = 'ssds'\n")):
            with self.subTest(path=path, text=text):
                self.assertViolations({f"{S}/{path}": text}, set())
        self.assertEach(CHECKS, "B1 F11", "from ssds.core.config import os\ndef f():\n    return os.system")
        self.assertEach(CHECKS, "B1", "from shutil import os\ndef f():\n    return os.system",
                        "from shutil import os as o\ndef f():\n    return o.system")
        self.assertViolations({f"{S}/core/resources/pyproject.toml": Path("/tmp")}, {("F9", f"{S}/core/resources/pyproject.toml")})
        self.assertEach(CHECKS, "F10", "def f(n):\n    return f'{n == \"__main__\"}'")

    def test_a_link_is_reported_and_not_read(self) -> None:
        data = f"{S}/core/resources/template.py"
        for path in (f"{S}/core/document.py", f"{S}/core/pyproject.toml", f"{S}/content/pyproject.toml"):
            with self.subTest(path=path):
                up = "resources" if "/core/" in path else "../core/resources"
                self.assertViolations({data: "{% template %}\n", path: Path(f"{up}/template.py")}, {("F9", path)})

    def test_models_and_dependencies(self) -> None:
        self.assertEach(PURE, "F13", "import framework")
        self.assertEach("content/model.py", "F13", "P = 'qualification/ssds80/models'")
        self.assertEach("content/model.py", "F12", "import requests", "from ssds.api import v1")

    def test_honest_forms(self) -> None:
        """What the program may write, close to the forms above."""

        self.assertEach(
            VIEW, "",
            "import ssds.ledger.qualification\nX = ssds.ledger.qualification.Home",
            "import ssds.core.api.v1\nX = ssds.core.api.v1.DigestRef",
            "from ssds.derivation import inspect",
            "import ssds\nX = ssds.__file__",
            "import asyncio\nasyncio.start_server",
            "import re\nX = re.compile('x')",
        )
        self.assertEach(VIEW, "", "from ssds import derivation\nX = derivation.queries.QueryError",
                        beside=QUERIES)
        self.assertEach("core/application.py", "", "import ssds\nX = ssds.VERSION")
        for body in (
            "A = ['git', *_NO_REPLACE, 'cat-file', 'commit', x]",
            "A = ['git', *_NO_REPLACE, *_PINNED, '-C', r, 'cat-file']",
            "KINDS = ('blob', 'tree', 'commit', 'tag')",
            "KIND = 'commit'\nTEXT = b''.decode('utf-8', 'replace')",
        ):
            self.assertEach(GIT, "", OPTIONS + body)
        self.assertEach("dispatcher/runner.py", "", "A = (name, 'commit')",
                        "A = ['make', '-j', '4', 'clean'], ['docker', '--host', h, 'pull', i]")
        self.assertEach(CHECKS, "", "from concurrent.futures import ThreadPoolExecutor")
        self.assertEach(PURE, "", "def f(open, input):\n    return open, input")
        self.assertEach("admission/request.py", "", "from ssds.ledger.append import AppendFailed")
        self.assertViolations({f"{S}/content/py.typed": "", f"{C}/resources/x.txt": ""}, set())


class RecordedLimitTests(_Discriminator):
    """Phase H plan H8R3: forbidden forms the sensor does not see. No limit is wanted; a test that fails here says that
    one has changed, and the plan's list with it."""

    def test_1_built_at_run_time(self) -> None:
        self.assertEach("core/application.py", "",
                        "import importlib\ndef f():\n    return importlib.import_module('ssds.' + 'ledger')")
        self.assertEach(CHECKS, "", "import os\ngetattr(os, 'system')('git push')")
        self.assertEach(PURE, "", "import ssds.content as c\ndef f():\n    return getattr(c, 'read_tree')")
        self.assertEach(GIT, "", OPTIONS + "A = ['git', *_NO_REPLACE, 'update' + '-ref']")
        self.assertEach("content/model.py", "", "P = ('qualification', 'ssds80', 'models')")

    def test_2_reflection_over_live_objects(self) -> None:
        self.assertEach(VIEW, "", "X = ().__class__.__base__.__subclasses__()")
        self.assertEach(CHECKS, "", "import os\nos.__dict__['system']('git push')")

    def test_3_an_object_handed_over_at_run_time(self) -> None:
        self.assertEach(PURE, "", "def f(read_tree, repository):\n    return read_tree(repository, 'HEAD')")

    def test_4_two_steps_of_re_export(self) -> None:
        self.assertViolations({f"{S}/admission/engine.py": "from ssds.ledger.append import append_entry\n",
                               f"{S}/admission/request.py": "from .engine import append_entry\n",
                               f"{S}/{VIEW}": "from ssds.admission.request import append_entry\n"}, set())
        self.assertEach(CHECKS, "", "from ssds.ledger import read as reader\nX = reader.signatures",
                        beside={f"{S}/ledger/read.py": "from . import signatures\n", f"{S}/ledger/signatures.py": ""})

    def test_5_a_second_name(self) -> None:
        self.assertEach(VIEW, "", "import ssds\ns = ssds\nX = s.dispatcher")
        self.assertEach(CHECKS, "", "import shutil\nshutil.os.system('git push')")
        self.assertEach(PURE, "", "from dataclasses import sys as s\nE = s.modules['os'].environ",
                        "import dataclasses as d\nE = d.sys.modules['os'].environ",
                        "from json import codecs\ncodecs.open('/x')")
        self.assertEach(GIT, "", OPTIONS + "A = ['git', *_NO_REPLACE]\nA.append('commit')")

    def test_6_an_ordinary_git_word_outside_a_list_or_a_command_in_another_form(self) -> None:
        for body in ("_git(repo, 'commit')", "GIT = 'git'\nA = [GIT, 'commit']", "A = 'git push'.split()",
                     "A = [b'git', b'push']", "A = 'cd r && git push'",
                     "A = ['git', *_NO_REPLACE, '-c', 'alias.x=push', 'x']"):
            self.assertEach(GIT, "", OPTIONS + body)

    def test_7_the_tables_are_finite(self) -> None:
        for body in ("'bundle', 'create'", "'stage', 'x'", "'merge-tree', '--write-tree'"):
            self.assertEach(GIT, "", f"{OPTIONS}A = ['git', *_NO_REPLACE, {body}]")
        self.assertEach(VIEW, "", "import code\ncode.InteractiveInterpreter().runsource('1')",
                        "import webbrowser\nwebbrowser.open('x')", "import timeit\ntimeit.timeit('1')")
        self.assertEach(PURE, "", "import typing\ntyping.get_type_hints(f)")

    def test_8_outside_the_parsed_sources(self) -> None:
        self.assertViolations({f"{C}/resources/x.txt": "import ssds.ledger\n"}, set())
        self.assertViolations({"orchestrator/scripts/x.py": "import subprocess, ssds.ledger.append\n"}, set())


if __name__ == "__main__":
    unittest.main()
