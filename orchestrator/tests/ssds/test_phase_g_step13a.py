"""Phase G step 13a: the measurement harness at a tiny size (plan §3.10, GR54 and its amendment; SD-342).

The harness runs in-process over a synthetic upstream of a few files and a few commits. Expected values come from the
inputs: the shape's numbers, the map the build writes, the home's chain. The default home ``~/.ssds`` is a scratch
directory here: ``HOME`` and the password database's home directory point into the test's own folder, as in 11c.
Every absorption entry carries the run's own ``incarnation_id`` and host key, so two independent runs agree on the
upstream, the map and genesis's position (same key), and the digest list is compared by re-deriving one home
(GR54 amended).
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from ._fixtures import human_key
from .test_phase_g_step11b import SCRIPTS
from .test_phase_g_step11c import _load, listing

perf_harness = sys.modules.get("perf_harness") or _load("perf_harness")
SHAPE = ["--files", "40", "--megabytes", "0.1", "--commits", "7", "--baseline-index", "1", "--merge-every", "3",
         "--seed", "5"]
STEP_FIELDS = {"index", "position", "digest", "digest_s", "git_processes", "blobs_read", "blob_bytes_read",
               "peak_rss_kb", "rss_kb"}
MOVED_FIELDS = STEP_FIELDS | {"advance_s", "pilot", "serve_s", "absorbed"}


class Harness(unittest.TestCase):
    root: Path

    @classmethod
    def setUpClass(cls) -> None:
        cls.root = Path(tempfile.mkdtemp(prefix="ssds-13a-")).resolve()
        cls.plain_home = cls.root / "home"
        cls.plain_home.mkdir()
        _, cls.live_public = human_key(cls.root, "live-ledger")
        cls.live = cls.root / "live-ledger.pub"
        cls.code, cls.out, cls.err = cls.tool(["run", "--work", str(cls.root / "w1"), "--report",
                                               str(cls.root / "r1.json"), "--exclude-key", str(cls.live), *SHAPE])
        cls.report = json.loads((cls.root / "r1.json").read_text()) if cls.code == 0 else None

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.root, ignore_errors=True)

    @classmethod
    def tool(cls, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        environment = {k: v for k, v in os.environ.items() if k != "SSDS_HOME"}
        environment["HOME"] = str(cls.plain_home)
        with mock.patch.dict(os.environ, environment, clear=True), \
                mock.patch.object(sys.modules["pilot_genesis"].pwd, "getpwuid",
                                  return_value=SimpleNamespace(pw_dir=str(cls.root / "pw-home"))), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = perf_harness.main(argv)
        return code, out.getvalue(), err.getvalue()

    def setUp(self) -> None:
        self.assertEqual(self.code, 0, self.err + self.out)

    # -- the report --------------------------------------------------------------------------------------------------
    def test_the_report_fields(self) -> None:
        report = self.report
        self.assertEqual(report["schema"], "ssds-perf-harness-report/1")
        self.assertEqual(report["shape"], {"files": 40, "total_bytes": 100000, "commits": 7, "baseline_index": 1,
                                           "merge_every": 3, "seed": 5})
        self.assertEqual(set(report["environment"]), {"python", "git", "machine", "cpus", "memory_kb"})
        self.assertEqual(set(report["phases"]), {"upstream_s", "build_s", "build_counts", "prepare_s", "admit_s",
                                                 "genesis_counts"})
        self.assertFalse(report["replay_profiled"])
        self.assertIn("this process", report["memory_scope"])
        for name in ("profile_top", "import_ssds_cli_s", "home_bytes", "children_peak_rss_kb", "totals"):
            self.assertIn(name, report)
        self.assertGreater(report["import_ssds_cli_s"], 0)
        self.assertGreater(report["home_bytes"], 0)
        self.assertTrue(0 < len(report["profile_top"]) <= 30)
        self.assertEqual(set(report["profile_top"][0]), {"function", "calls", "own_s", "cumulative_s"})

    def test_one_step_per_pilot_commit(self) -> None:
        steps = self.report["steps"]
        rows = [json.loads(line) for line in (self.root / "w1" / "pilot.map").read_text().splitlines()][1:]
        self.assertEqual(len(rows), 7 - 1)  # the first-parent line from the baseline index
        self.assertEqual(len(steps), len(rows))
        self.assertEqual(set(steps[0]), STEP_FIELDS)
        for index, step in enumerate(steps):
            with self.subTest(step=index):
                self.assertEqual((step["index"], step["position"]), (index, index))
                self.assertRegex(step["digest"], r"^sha256:[0-9a-f]{64}$")
                if index:
                    self.assertEqual(set(step), MOVED_FIELDS)
                    self.assertTrue(step["absorbed"])
                    self.assertEqual(step["pilot"], rows[index]["pilot"])
        self.assertEqual(self.report["digests"], [{"position": s["position"], "digest": s["digest"]} for s in steps])
        totals = self.report["totals"]
        self.assertEqual((totals["steps"], totals["absorbed"]), (len(rows) - 1, len(rows) - 1))
        self.assertEqual(totals["last_digest"], steps[-1]["digest"])

    def test_the_counters_count(self) -> None:
        totals = self.report["totals"]
        self.assertGreater(totals["git_processes"], 0)
        self.assertGreater(totals["blobs_read"], 0)
        self.assertGreater(totals["blob_bytes_read"], 0)
        self.assertIsNotNone(self.report["steps"][1]["rss_kb"])

    def test_the_wrappers_are_removed(self) -> None:
        import ssds.content.git as content_git

        init, cat = subprocess.Popen.__init__, content_git._cat_blobs
        read = content_git.TreeReader._read
        counters = perf_harness.Counters()
        with counters.installed():
            self.assertIsNot(subprocess.Popen.__init__, init)
            self.assertIsNot(content_git.TreeReader._read, read)
            subprocess.run(["git", "--version"], capture_output=True, check=True)
            subprocess.run([sys.executable, "-c", "pass"], check=True)
        self.assertIs(subprocess.Popen.__init__, init)
        self.assertIs(content_git._cat_blobs, cat)
        self.assertIs(content_git.TreeReader._read, read)
        self.assertEqual(counters.take()["git_processes"], 1)  # git counted, python not

    # -- the synthetic upstream --------------------------------------------------------------------------------------
    def test_the_upstream_shape(self) -> None:
        upstream = self.report["upstream"]
        self.assertEqual(upstream["line"], 7)
        self.assertEqual(upstream["merges"], len([i for i in range(1, 7) if i % 3 == 0]))
        source = self.root / "w1" / "upstream.git"
        line = perf_harness.pilot_replay.text(source, "rev-list", "--first-parent", "--reverse", "main").split()
        self.assertEqual((line[-1], line[1]), (upstream["head"], upstream["baseline"]))
        first = perf_harness.pilot_replay.text(source, "ls-tree", "-r", "--name-only", line[0]).split("\n")
        self.assertEqual(len(first), 40)
        self.assertEqual({p.split("/")[0] for p in first if "/" in p}, set(perf_harness.directories()))
        self.assertEqual(len([p for p in first if "/" not in p]), perf_harness.ROOT_FILES)
        merges = perf_harness.pilot_replay.text(source, "rev-list", "--merges", "--count", "main")
        self.assertEqual(int(merges), upstream["merges"])

    def test_the_operator_ssds(self) -> None:
        manifest = (self.root / "w1" / "operator-ssds" / "manifest.toml").read_text()
        for index, area in enumerate(perf_harness.directories()):
            self.assertIn(f'id = "area_{index:02d}"\nkind = "D4"\nscope = [{{ prefix = "{area}/" }}]', manifest)
        for leaf in ("ssds.manifest", "ssds.policy", "ssds.unclassified"):
            self.assertIn(f'id = "{leaf}"', manifest)

    # -- determinism (GR54 amended) ----------------------------------------------------------------------------------
    def test_rederive_reproduces_the_run_and_reads_only(self) -> None:
        self.assertTrue(self.report["rederive"]["equal"])
        home, pilot = self.root / "w1" / "home", self.root / "w1" / "pilot.git"
        before = (listing(home), listing(pilot))
        lists = []
        for name in ("d1.json", "d2.json"):
            code, out, err = self.tool(["rederive", "--home", str(home), "--pilot", str(pilot), "--report",
                                        str(self.root / name)])
            self.assertEqual(code, 0, err + out)
            lists.append(json.loads((self.root / name).read_text())["digests"])
        self.assertEqual(lists[0], lists[1])
        self.assertEqual(lists[0], self.report["digests"])
        self.assertEqual((listing(home), listing(pilot)), before, "rederive writes nothing")

    def test_the_digest_uses_the_composition_derivation(self) -> None:
        """GR54 amended: the composition's trees, the ledger's ancestry and the pilot's parents (build check N1)."""

        import ssds.derivation as derivation
        from ssds.cli import Composition

        seen = []
        real = derivation.consequences

        def recording(chain, trees, *rest, **options):
            seen.append((trees, options))
            return real(chain, trees, *rest, **options)

        with perf_harness.ssds_home(self.root / "w1" / "home"):
            composition = Composition("pilot", self.root / "w1" / "pilot.git")
            with mock.patch.object(derivation, "consequences", recording):
                found = perf_harness.digest_of(composition.access.chain(), composition)
        self.assertEqual(found, self.report["digests"][-1])
        (trees, options), = seen
        self.assertEqual(trees, composition.trees)
        self.assertEqual(set(options), {"ancestry", "parents"})
        self.assertIsNotNone(options["ancestry"])
        self.assertIsNotNone(options["parents"])
        head = self.report["steps"][-1]["pilot"]
        self.assertEqual(options["parents"](head), tuple(perf_harness.pilot_replay.text(
            self.root / "w1" / "pilot.git", "rev-list", "--no-walk", "--parents", head).split()[1:]))

    def test_rederive_refuses_a_chain_with_a_halt(self) -> None:
        import dataclasses
        import ssds.cli as cli

        real = cli.read_chain
        for change in ({"halt": 1}, {"unreadable": 2}):
            with self.subTest(change=change), mock.patch.object(
                    cli, "read_chain", lambda *a, **k: dataclasses.replace(real(*a, **k), **change)):
                self.refused(["rederive", "--home", str(self.root / "w1" / "home"), "--pilot",
                              str(self.root / "w1" / "pilot.git"), "--report", str(self.root / "halt.json")],
                             created=[self.root / "halt.json"])

    def test_rederive_reads_only_a_pilot_home(self) -> None:
        """Build check B1: never the default home, never a home with another ledger, never a report inside the home
        or the pilot; each refused before anything is read."""

        home, pilot = self.root / "w1" / "home", self.root / "w1" / "pilot.git"
        default = self.plain_home / ".ssds"
        (default / "ledgers").mkdir(parents=True, exist_ok=True)
        shared = self.root / "shared-home"
        (shared / "ledgers" / "live.git").mkdir(parents=True, exist_ok=True)
        cases = {"the default home": (default, self.root / "b1.json"),
                 "inside the default home": (default / "inner", self.root / "b2.json"),
                 "containing the default home": (self.plain_home, self.root / "b3.json"),
                 "another ledger": (shared, self.root / "b4.json"),
                 "a report in the home": (home, home / "b5.json"),
                 "a report in the pilot": (home, pilot / "b6.json")}
        with mock.patch.object(perf_harness, "rederive_digests", side_effect=AssertionError("read")) as reader:
            for label, (where, report) in cases.items():
                with self.subTest(label):
                    self.refused(["rederive", "--home", str(where), "--pilot", str(pilot), "--report", str(report)],
                                 created=[report])
            reader.assert_not_called()
        self.refused(["rederive", "--home", str(home), "--pilot", str(pilot), "--report", str(self.root / "b7.json"),
                      "--ledger-id", "../x"], created=[self.root / "b7.json"])

    def test_rederive_with_another_pilot(self) -> None:
        """An SSDS owner's refusal (the pilot lacks the ledger's baseline) exits 2, not 3 (re-check RN1)."""

        other = self.root / "other-pilot.git"
        other.mkdir(exist_ok=True)
        if not (other / "HEAD").exists():
            perf_harness.pilot_replay.new_bare(other)
        self.refused(["rederive", "--home", str(self.root / "w1" / "home"), "--pilot", str(other), "--report",
                      str(self.root / "o1.json")], created=[self.root / "o1.json"])

    def test_run_refuses_the_default_home(self) -> None:
        default = self.plain_home / ".ssds"
        default.mkdir(exist_ok=True)
        self.refused(["run", "--work", str(default / "w"), "--report", str(self.root / "b8.json"), "--exclude-key",
                      str(self.live), *SHAPE], created=[default / "w", self.root / "b8.json"])
        self.refused(["run", "--work", str(self.root / "b9"), "--report", str(default / "r.json"), "--exclude-key",
                      str(self.live), *SHAPE], created=[self.root / "b9", default / "r.json"])

    def test_a_failure_is_not_a_refusal(self) -> None:
        with mock.patch.object(perf_harness, "build_upstream", side_effect=OSError("no space left on device")):
            code, out, err = self.tool(["run", "--work", str(self.root / "f1"), "--report",
                                        str(self.root / "f1.json"), "--exclude-key", str(self.live), *SHAPE])
        self.assertEqual(code, 3, err + out)
        self.assertIn("failed: no space left on device", err)

    def test_profiling_the_replay(self) -> None:
        code, out, err = self.tool(["run", "--work", str(self.root / "p1"), "--report", str(self.root / "p1.json"),
                                    "--exclude-key", str(self.live), "--profile-replay", *SHAPE])
        self.assertEqual(code, 0, err + out)
        report = json.loads((self.root / "p1.json").read_text())
        self.assertTrue(report["replay_profiled"])
        functions = " ".join(row["function"] for row in report["profile_replay_top"])
        self.assertTrue(report["profile_replay_top"] and report["rederive"]["equal"], functions)

    def test_a_second_run_of_the_same_seed(self) -> None:
        key = self.root / "w1" / "keys" / "ssds-perf"
        code, out, err = self.tool(["run", "--work", str(self.root / "w2"), "--report", str(self.root / "r2.json"),
                                    "--exclude-key", str(self.live), "--key", str(key), *SHAPE])
        self.assertEqual(code, 0, err + out)
        second = json.loads((self.root / "r2.json").read_text())
        self.assertEqual(second["upstream"], self.report["upstream"])
        self.assertEqual((self.root / "w2" / "pilot.map").read_text().splitlines()[1:],
                         (self.root / "w1" / "pilot.map").read_text().splitlines()[1:])
        self.assertEqual(second["digests"][0], self.report["digests"][0], "genesis under the same key")
        self.assertTrue(second["rederive"]["equal"])

    def test_another_seed_builds_another_upstream(self) -> None:
        other = perf_harness.Generator(perf_harness.Shape(40, 100000, 7, 1, 3, 6)).initial()
        same = perf_harness.Generator(perf_harness.Shape(40, 100000, 7, 1, 3, 5)).initial()
        again = perf_harness.Generator(perf_harness.Shape(40, 100000, 7, 1, 3, 5)).initial()
        self.assertEqual(same, again)
        self.assertNotEqual(same, other)

    # -- refusals ----------------------------------------------------------------------------------------------------
    def refused(self, argv: list[str], *, created: list[Path]) -> None:
        code, out, err = self.tool(argv)
        self.assertEqual(code, 2, err + out)
        self.assertIn("refused:", err)
        for path in created:
            self.assertFalse(os.path.lexists(path), path)

    def test_an_existing_output(self) -> None:
        existing = self.root / "existing"
        existing.mkdir(exist_ok=True)
        report = self.root / "existing.json"
        report.write_text("kept\n")
        self.refused(["run", "--work", str(existing), "--report", str(self.root / "x1.json"), "--exclude-key",
                      str(self.live), *SHAPE], created=[self.root / "x1.json"])
        self.refused(["run", "--work", str(self.root / "x2"), "--report", str(report), "--exclude-key",
                      str(self.live), *SHAPE], created=[self.root / "x2"])
        self.assertEqual(report.read_text(), "kept\n")
        self.refused(["rederive", "--home", str(self.root / "w1" / "home"), "--pilot",
                      str(self.root / "w1" / "pilot.git"), "--report", str(report)], created=[])
        self.assertEqual(report.read_text(), "kept\n")

    def test_an_output_inside_a_repository(self) -> None:
        repository = self.root / "a-repository"
        repository.mkdir(exist_ok=True)
        subprocess.run(["git", "init", "--quiet", str(repository)], check=True)
        self.refused(["run", "--work", str(repository / "w"), "--report", str(self.root / "x3.json"),
                      "--exclude-key", str(self.live), *SHAPE], created=[repository / "w", self.root / "x3.json"])
        self.refused(["run", "--work", str(self.root / "x4"), "--report", str(repository / "r.json"),
                      "--exclude-key", str(self.live), *SHAPE], created=[self.root / "x4", repository / "r.json"])
        self.refused(["rederive", "--home", str(self.root / "w1" / "home"), "--pilot",
                      str(self.root / "w1" / "pilot.git"), "--report", str(repository / "d.json")],
                     created=[repository / "d.json"])

    def test_a_bad_shape_or_key(self) -> None:
        self.refused(["run", "--work", str(self.root / "x5"), "--report", str(self.root / "x5.json"),
                      "--exclude-key", str(self.live), "--files", "5"], created=[self.root / "x5"])
        self.refused(["run", "--work", str(self.root / "x6"), "--report", str(self.root / "x6.json"),
                      "--exclude-key", str(self.live), *SHAPE[:6], "--baseline-index", "6"],
                     created=[self.root / "x6"])
        self.refused(["run", "--work", str(self.root / "x7"), "--report", str(self.root / "x7.json"),
                      "--exclude-key", str(self.live), "--key", str(self.root / "no-such-key"), *SHAPE],
                     created=[self.root / "x7"])

    def test_the_throwaway_key_is_excluded_by_genesis(self) -> None:
        """``pilot_genesis`` itself refuses an excluded key, so the harness can never run under a live key."""

        key = self.root / "w1" / "keys" / "ssds-perf"
        code, out, err = self.tool(["run", "--work", str(self.root / "x8"), "--report", str(self.root / "x8.json"),
                                    "--exclude-key", str(key.with_name("ssds-perf.pub")), "--key", str(key), *SHAPE])
        self.assertEqual(code, 2, err + out)
        self.assertIn("prepare exited 2", err)
        self.assertFalse(os.path.lexists(self.root / "x8.json"))


if __name__ == "__main__":
    unittest.main()
