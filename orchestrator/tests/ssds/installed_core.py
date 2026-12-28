"""Core as installed, with the SSDS components deleted from the installed program (Manual §26.3; Phase H H8R5, H8R8).

This module builds the program and installs it, which needs the Python package index. So it is not named ``test_…``:
the ordinary suite neither runs it nor reports it as passed. In a fresh environment, from ``orchestrator/``::

    PYTHONPATH=src:. python -m unittest tests.ssds.installed_core
"""

from __future__ import annotations

import unittest
from pathlib import Path

from .. import test_installed_product as installed
from .test_core_independence import PromptFixture, loaded_components, remove_components

LAUNCHER = "#!{python}\nimport sys\n\nfrom ssds.core.cli import main\n\nsys.exit(main())\n"


class InstalledCoreAlone(installed.InstalledProductTests):
    """Core's installed-product cases once more, with the components gone from both environments and Core's own
    ``main`` behind both console scripts, so that a case that still reached the composed program would fail. The
    composed program's prompts are taken from the wheel before the deletion, Core's own after it."""

    # Their subject is the composition root.
    test_wheel_declares_the_console_script = None
    test_zero_install_launcher_runs_from_outside_the_checkout = None
    test_zero_install_launcher_matches_installed_cli_semantics = None
    test_zero_install_launcher_propagates_structured_failures = None
    test_zero_install_launcher_wins_over_a_stale_installed_copy = None

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.fixture = PromptFixture(cls.root / "prompts")
        cls.composed = cls.render(composed=True)
        for python, script in ((cls.venv_python, cls.ssds), (cls.sdist_python, cls.sdist_ssds)):
            package = Path(cls.output(python, "import ssds; print(ssds.__file__)")).resolve().parent
            if not package.is_relative_to(python.parents[1].resolve()):
                raise AssertionError(f"{package} is not installed in {python.parents[1]}")
            remove_components(package)
            script.write_text(LAUNCHER.format(python=python), encoding="utf-8")
        cls.alone = cls.render(composed=False)

    @classmethod
    def render(cls, *, composed: bool) -> dict:
        return cls.fixture.render("ssds.core", source=None, composed=composed, python=str(cls.venv_python))

    @staticmethod
    def output(python: Path, code: str) -> str:
        result = installed._run([str(python), "-I", "-c", code])
        if result.returncode != 0:
            raise AssertionError(result.stderr)
        return result.stdout.strip()

    def test_both_environments_hold_core_alone(self) -> None:
        for python in (self.venv_python, self.sdist_python):
            with self.subTest(python=python):
                self.assertEqual(self.output(python, "import pkgutil, ssds;"
                                                     " print([m.name for m in pkgutil.iter_modules(ssds.__path__)])"),
                                 "['core']")

    def test_the_installed_program_renders_the_prompts_of_fc572611(self) -> None:
        self.assertIn("ssds.dispatcher", self.composed["loaded"])
        self.assertEqual(self.fixture.differences(self.composed), {})

    def test_installed_core_alone_renders_the_prompts_of_fc572611(self) -> None:
        self.assertEqual(loaded_components(self.alone), [])
        self.assertEqual(self.fixture.differences(self.alone), {})

    def test_the_prompts_came_from_the_wheel(self) -> None:
        for rendered in (self.composed, self.alone):
            core = Path(rendered["core"]).resolve()
            self.assertTrue(core.is_relative_to(self.venv_python.parents[1].resolve()), core)


if __name__ == "__main__":
    unittest.main()
