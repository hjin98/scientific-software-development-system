"""Phase G step 11e-i: the pilot replay driver on fixtures (plan §3.9, GR59-GR61; SD-108, SD-334, SD-335).

The pilot is 11b's, built from its ``Upstream`` fixture (six replay steps after the baseline), prepared and admitted
by 11c's ``pilot_genesis`` with a fixture key. Expected values come from the map, the ledger and SSDS's own
derivation, never from the tool's report: positions from the ledger's chain, digests from ``perf_harness``'s
``rederive`` run in a new process (13a's measure), the pilot's state from ``clone_boundary`` and Git.
"""

from __future__ import annotations

import ast
import contextlib
import errno
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
from collections import Counter, UserString
from pathlib import Path
from unittest import mock

from ssds.content import read_tree
from ssds.ledger.read import read_chain

from ._fixtures import git
from .test_phase_g_step11b import SCRIPTS, clone_boundary, pilot_replay
from .test_phase_g_step11c import LEDGER, Pilot, _load, listing, pilot_genesis

perf_harness = _load("perf_harness")
pilot_run = _load("pilot_run")


class Admitted(Pilot):
    """11c's pilot, prepared and admitted: the ledger at genesis, the branch at the baseline."""

    def setUp(self) -> None:
        super().setUp()
        self.assertEqual(self.prepare(), 0, self.err + self.out)
        self.assertEqual(self.admit(), 0, self.err + self.out)
        self.line = [row["pilot"] for row in self.rows()[1:]]
        self.reports = self.root / "reports"
        self.reports.mkdir()

    # -- running ---------------------------------------------------------------------------------------------------
    def run_tool(self, argv: list[str], **env: str) -> int:
        out, err = io.StringIO(), io.StringIO()
        with self.env(**env), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = pilot_run.main(argv)
        self.out, self.err = out.getvalue(), err.getvalue()
        return code

    def report_path(self, name: str = "run") -> Path:
        return self.reports / f"{name}-{len(list(self.reports.iterdir()))}.jsonl"

    def replay(self, to: int | None = None, report: Path | None = None, pilot: Path | None = None,
               map_: Path | None = None, **env: str) -> int:
        self.last_report = report or self.report_path()
        return self.run_tool(["replay", "--pilot", str(pilot or self.pilot), "--map", str(map_ or self.map),
                              "--ledger-id", LEDGER, "--report", str(self.last_report),
                              *(["--to", str(to)] if to is not None else [])], **env)

    def lines(self, report: Path | None = None) -> list[dict]:
        return [json.loads(line) for line in (report or self.last_report).read_text().splitlines()]

    def position(self) -> int:
        chain = read_chain(self.pilot_home / "ledgers" / f"{LEDGER}.git", LEDGER)
        return chain.readable_through

    def branch(self) -> str:
        return git(self.pilot, "rev-parse", "refs/heads/pilot")

    def rederive(self) -> Path:
        """``perf_harness rederive`` in a new process: the from-scratch digests of every position."""

        out = self.reports / f"rederive-{len(list(self.reports.iterdir()))}.json"
        env = {k: v for k, v in os.environ.items() if k != "SSDS_HOME"}
        env.update(HOME=str(self.plain_home), GIT_CONFIG_NOSYSTEM="1")
        result = subprocess.run([sys.executable, str(SCRIPTS / "perf_harness.py"), "rederive", "--home",
                                 str(self.pilot_home), "--pilot", str(self.pilot), "--ledger-id", LEDGER,
                                 "--report", str(out)], capture_output=True, text=True, env=env, check=False)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return out

    def summarize(self, reports: list[Path], rederived: Path, out: Path | None = None) -> int:
        self.summary_out = out or self.reports / f"summary-{len(list(self.reports.iterdir()))}.json"
        argv = ["summarize", "--map", str(self.map)]
        for report in reports:
            argv += ["--replay", str(report)]
        return self.run_tool(argv + ["--rederive", str(rederived), "--out", str(self.summary_out)])

    def state(self):
        return listing(self.pilot_home), listing(self.pilot)


class HonestRun(Admitted):
    def test_replay_to_the_end(self) -> None:
        self.assertEqual(self.replay(), 0, self.err + self.out)
        header, *steps, end = self.lines()
        rows = self.rows()[1:]
        self.assertEqual((header["start_index"], header["start_position"], header["branch_advanced"]), (0, 0, False))
        self.assertEqual([s["index"] for s in steps], list(range(1, len(rows))))
        for step in steps:
            with self.subTest(index=step["index"]):
                row = rows[step["index"]]
                self.assertEqual((step["pilot"], step["upstream"]), (row["pilot"], row["upstream"]))
                self.assertEqual((step["absorbed"], step["position"]), (True, step["index"]))
                self.assertIsInstance(step["advance_s"], float)
                for field in ("serve_s", "snapshot_before_s", "snapshot_after_s", "digest_s", "home_bytes",
                              "git_processes", "blobs_read", "rss_kb"):
                    self.assertIn(field, step)
        self.assertEqual(end["outcome"], "done")
        self.assertEqual((self.position(), self.branch()), (len(rows) - 1, rows[-1]["pilot"]))
        head = end["at_head"]
        self.assertEqual(head["position"], len(rows) - 1)
        self.assertEqual(set(head["subjects_by_mode"]), {"UNGOVERNED"})
        self.assertEqual(set(head["subjects_by_reconstruction"]), {"OPAQUE"})
        from ssds.derivation import Consequences, Workflow, derive, reconstruction_status
        from ssds.derivation.queries import intake_proposals

        chain = read_chain(self.pilot_home / "ledgers" / f"{LEDGER}.git", LEDGER)
        support = derive(chain, lambda c: read_tree(self.pilot, c))
        changes = support.s.foreign_changes
        workflow = Workflow(support)
        consequences = Consequences(support)
        proposals = [p for change in changes for p in intake_proposals(workflow, change)]
        subjects = [u for u, unit in support.s.view.structure.units.items() if unit.subject]
        self.assertGreater(len(proposals), 0, "control: the fixture has advisory proposals")
        expected_breakdowns = {
            "subjects_by_mode": dict(Counter(support.s.mode(u) for u in subjects)),
            "subjects_by_reconstruction": dict(Counter(reconstruction_status(support, u).status for u in subjects)),
            "findings_by_code": dict(Counter(f.code for f in consequences.findings)),
            "obligations_by_kind": dict(Counter(o.kind for o in consequences.obligations)),
            "workflow_obligations_by_kind": dict(Counter(o.kind for o in workflow.obligations)),
            "proposals_by_class": dict(Counter(p["class"] for p in proposals)),
            "proposals_by_disposition": dict(Counter(str(p["disposition"]) for p in proposals)),
        }
        self.assertEqual(head, {**expected_breakdowns, "position": len(rows) - 1, "foreign_changes": len(changes)})
        self.assertEqual(head["obligations_by_kind"].get("INTAKE"), len(changes))

        rederived_path = self.rederive()
        self.assertEqual(self.summarize([self.last_report], rederived_path), 0, self.err)
        summary = json.loads(self.summary_out.read_text())
        self.assertEqual(summary["committed"]["at_head"], {
            **expected_breakdowns,
            "subjects": len(subjects),
            "findings": len(consequences.findings),
            "obligations": len(consequences.obligations),
            "foreign_changes": len(changes),
            "proposals": len(proposals),
        })
        self.assertEqual(summary["work_only"]["at_head"],
                         {"position": len(rows) - 1, "foreign_changes": len(changes)})

        rederived = json.loads(rederived_path.read_text())
        scratch = {d["position"]: d["digest"] for d in rederived["digests"]}
        self.assertEqual({s["position"]: s["digest"] for s in steps},
                         {p: d for p, d in scratch.items() if p > 0}, "each step's digest is the from-scratch one")
        self.assertEqual(header["start_digest"], scratch[0])
        ledger = self.pilot_home / "ledgers" / f"{LEDGER}.git"
        genesis = read_chain(ledger, LEDGER).entries[0].commit
        for report in (header, rederived):
            self.assertEqual((report["ledger_id"], report["genesis_commit"]), (LEDGER, genesis))

        self.assertEqual(self.replay(), 0, self.err)
        _, end = self.lines()
        self.assertEqual((end["outcome"], end["steps"]), ("done", 0), "a second replay does nothing")
        self.assertIn("nothing to replay", self.out)


    def test_an_authorized_ref_move_with_reflogs(self) -> None:
        git(self.pilot, "config", "core.logAllRefUpdates", "true")
        before = clone_boundary.snapshot(self.pilot)
        self.assertEqual(self.replay(to=1), 0, self.err)
        after = clone_boundary.snapshot(self.pilot)
        self.assertEqual(self.branch(), self.line[1])
        self.assertIn("file added: logs/refs/heads/pilot", clone_boundary.differences(before, after))
        self.assertEqual(self.replay(to=2), 0, self.err)


class Gap(Admitted):
    def test_a_middle_report_left_out(self) -> None:
        reports = []
        for to in (2, 4, None):
            self.assertEqual(self.replay(to=to), 0, self.err)
            reports.append(self.last_report)
        rederived = self.rederive()
        self.assertEqual(self.summarize(reports, rederived), 0, self.err)
        self.assertEqual(self.summarize([reports[0], reports[2]], rederived), 1)
        self.assertIn("a gap or an overlap", self.err)
        self.assertEqual(self.summarize([reports[0], reports[1], reports[1], reports[2]], rederived), 1)

        def write(lines, name):
            out = self.reports / name
            out.write_text("".join(json.dumps(item, sort_keys=True) + "\n" for item in lines))
            return out

        header, step3, step4, end = self.lines(reports[1])
        later = write([{**header, "start_index": 3, "start_position": 3, "start_digest": step3["digest"]}, step4, end],
                      "later.jsonl")
        self.assertEqual(self.summarize([reports[0], later, reports[2]], rederived), 1,
                         "one position later only after a stop whose step the ledger absorbed there")
        self.assertIn("a gap or an overlap", self.err)
        repeated = write([header, step3, step3, step4, end], "repeated.jsonl")
        self.assertEqual(self.summarize([reports[0], repeated, reports[2]], rederived), 1)
        self.assertIn("a step at index 3, position 3 after index 3, position 3", self.err)


class FromScratch(Admitted):
    def setUp(self) -> None:
        super().setUp()
        self.assertEqual(self.replay(to=2), 0, self.err)
        self.first = self.last_report
        self.assertEqual(self.replay(), 0, self.err)
        self.second = self.last_report
        self.rederived = self.rederive()

    def test_joined_reports_equal_the_from_scratch_digests(self) -> None:
        self.assertEqual(self.lines(self.second)[0]["start_position"], 2)
        self.assertEqual(self.summarize([self.first, self.second], self.rederived), 0, self.err)
        committed = json.loads(self.summary_out.read_text())["committed"]
        positions = len(self.line)
        self.assertEqual((committed["positions"], committed["positions_equal"], committed["differing"],
                          committed["steps"], committed["absorbed"]), (positions, positions, 0, positions - 1,
                                                                       positions - 1))

    def edited(self, report: Path, change) -> Path:
        lines = self.lines(report)
        change(lines)
        out = self.reports / f"edited-{len(list(self.reports.iterdir()))}.jsonl"
        out.write_text("".join(json.dumps(item, sort_keys=True) + "\n" for item in lines))
        return out

    def test_a_middle_digest_edited(self) -> None:
        def change(lines):
            lines[2]["digest"] = "sha256:" + "0" * 64

        self.assertEqual(self.summarize([self.first, self.edited(self.second, change)], self.rederived), 1)
        self.assertEqual(json.loads(self.summary_out.read_text())["work_only"]["differing_positions"],
                         [self.lines(self.second)[2]["position"]])

    def test_a_blank_middle_line_is_refused(self) -> None:
        header, records = self.second.read_bytes().split(b"\n", 1)
        self.second.write_bytes(header + b"\n\n" + records)
        self.assertEqual(self.summarize([self.first, self.second], self.rederived), 1, self.err)
        self.assertIn("not a JSON-lines report", self.err)
        self.assertFalse(self.summary_out.exists())

    def test_a_gap_an_overlap_and_an_uncovered_position_are_refused(self) -> None:
        self.assertEqual(self.summarize([self.second], self.rederived), 1, "the first report left out: a gap")
        self.assertIn("not at genesis", self.err)
        self.assertFalse(self.summary_out.exists())
        self.assertEqual(self.summarize([self.first, self.first, self.second], self.rederived), 1, "an overlap")
        self.assertFalse(self.summary_out.exists())

        def cut(lines):
            del lines[-2]

        self.assertEqual(self.summarize([self.first, self.edited(self.second, cut)], self.rederived), 1)
        self.assertEqual(json.loads(self.summary_out.read_text())["committed"]["uncovered"], 1)

    def test_a_continuation_with_another_start_digest(self) -> None:
        def change(lines):
            lines[0]["start_digest"] = "sha256:" + "1" * 64

        self.assertEqual(self.summarize([self.first, self.edited(self.second, change)], self.rederived), 1)
        self.assertIn("another digest", self.err)

    def test_a_continuation_with_another_start_index(self) -> None:
        """Re-check P11: the join is by map index as well as by position."""

        def change(lines):
            lines[0]["start_index"] = 1

        self.assertEqual(self.summarize([self.first, self.edited(self.second, change)], self.rederived), 1)
        self.assertIn("a gap or an overlap", self.err)

    def test_a_report_of_another_ledger_or_map(self) -> None:
        for field, value in (("ledger_id", "other"), ("map_header", {"other": 1})):
            with self.subTest(field=field):
                def change(lines, field=field, value=value):
                    lines[0][field] = value

                self.assertEqual(self.summarize([self.first, self.edited(self.second, change)], self.rederived), 1)
                self.assertIn("another ledger or map", self.err)

    def test_summary_requires_the_map(self) -> None:
        with self.assertRaises(SystemExit) as refused, contextlib.redirect_stderr(io.StringIO()):
            pilot_run.main(["summarize", "--replay", str(self.first), "--rederive", str(self.rederived),
                            "--out", str(self.report_path("summary"))])
        self.assertEqual(refused.exception.code, 2)

    def test_step_and_start_pairs_must_match_the_map(self) -> None:
        for offset, prefix in ((1, ""), (0, "start_")):
            with self.subTest(record=offset):
                def change(lines):
                    lines[offset].update({prefix + key: self.rows()[2][key] for key in ("pilot", "upstream")})

                forged = self.edited(self.second, change)
                self.assertEqual(self.summarize([self.first, forged], self.rederived), 1, self.err)
                self.assertIn("commit pair differs from the map", self.err)
                self.assertFalse(self.summary_out.exists())

    def test_rederive_schema_lineage_and_positions_are_bound(self) -> None:
        changes = {
            "schema": lambda report: report.update(schema="elsewhere"),
            "mode": lambda report: report.update(mode="run"),
            "ledger": lambda report: report.update(ledger_id="elsewhere"),
            "genesis": lambda report: report.update(genesis_commit="1" * 40),
            "duplicate": lambda report: report["digests"].insert(0, dict(report["digests"][0])),
            "reordered": lambda report: report["digests"].reverse(),
            "gap": lambda report: report["digests"].pop(1),
        }
        for label, change in changes.items():
            with self.subTest(label=label):
                report = json.loads(self.rederived.read_text())
                change(report)
                edited = self.report_path(label)
                edited.write_text(json.dumps(report))
                self.assertEqual(self.summarize([self.first, self.second], edited), 1, self.err)
                self.assertFalse(self.summary_out.exists())
        forged = self.edited(self.second, lambda lines: lines[0].update(genesis_commit="2" * 40))
        self.assertEqual(self.summarize([self.first, forged], self.rederived), 1)
        self.assertIn("lineage", self.err)

    def test_committed_summary_ignores_unlisted_fields(self) -> None:
        def plant(lines):
            lines[-1]["at_head"]["example_note"] = "FIXTURE_ONLY"

        report = self.edited(self.second, plant)
        self.assertEqual(self.summarize([self.first, report], self.rederived), 0, self.err)
        summary = json.loads(self.summary_out.read_text())
        self.assertNotIn("example_note", summary["committed"]["at_head"])
        self.assertNotIn("FIXTURE_ONLY", self.out)
        for key in ("ledger_id", "genesis_commit", "map_header"):
            self.assertEqual(summary["work_only"][key], self.lines(self.first)[0][key])
            self.assertNotIn(key, summary["committed"])

        edits = (
            lambda lines: lines[0].update(tool_commit="FIXTURE_ONLY"),
            lambda lines: lines[1].update(serve_s=float("inf")),
            lambda lines: lines[1].update(home_bytes=True),
            lambda lines: lines[-1]["at_head"].update(foreign_changes="FIXTURE_ONLY"),
            lambda lines: lines[-1].update(outcome="FIXTURE_ONLY", step=6, exit=1, absorbed=True, ledger_position=6),
        )
        for edit in edits:
            bad = self.edited(self.second, edit)
            self.assertEqual(self.summarize([self.first, bad], self.rederived), 1)
            self.assertFalse(self.summary_out.exists())
            self.assertNotIn("FIXTURE_ONLY", self.out)

    def test_summary_refuses_unknown_at_head_categories(self) -> None:
        wrong_categories = {
            "subjects_by_mode": "OPAQUE",
            "subjects_by_reconstruction": "UNGOVERNED",
            "findings_by_code": "INTAKE",
            "obligations_by_kind": "COORDINATE",
            "workflow_obligations_by_kind": "REQUALIFY",
            "proposals_by_class": "QUARANTINE",
            "proposals_by_disposition": "TEXT",
        }
        for field, from_another_owner in wrong_categories.items():
            for category in ("FIXTURE_ONLY", from_another_owner):
                with self.subTest(field=field, category=category):
                    def plant(lines):
                        lines[-1]["at_head"][field][category] = 0

                    report = self.edited(self.second, plant)
                    self.assertEqual(self.summarize([self.first, report], self.rederived), 1, self.err)
                    self.assertIn(f"at_head {field} has an unknown category", self.err)
                    self.assertFalse(self.summary_out.exists())

    def test_summary_refuses_a_non_string_at_head_category(self) -> None:
        # JSON object names are strings. Inject the value after parsing to exercise the projection's type guard.
        real_joined = pilot_run.joined

        def joined(*args):
            result = real_joined(*args)
            counts = result["ends"][-1]["at_head"]["subjects_by_mode"]
            # A string-like object can compare equal to an allowed key, so membership alone is insufficient.
            counts[UserString("UNGOVERNED")] = counts.pop("UNGOVERNED")
            return result

        with mock.patch.object(pilot_run, "joined", side_effect=joined):
            self.assertEqual(self.summarize([self.first, self.second], self.rederived), 1, self.err)
        self.assertIn("at_head subjects_by_mode has a non-string category", self.err)
        self.assertFalse(self.summary_out.exists())

    def test_summary_refuses_invalid_at_head_category_counts(self) -> None:
        for count in (True, -1, 1.0, "1"):
            with self.subTest(count=count):
                def plant(lines):
                    lines[-1]["at_head"]["subjects_by_mode"]["UNGOVERNED"] = count

                report = self.edited(self.second, plant)
                self.assertEqual(self.summarize([self.first, report], self.rederived), 1, self.err)
                self.assertIn("subjects_by_mode must be a nonnegative integer", self.err)
                self.assertFalse(self.summary_out.exists())

    def test_summary_refuses_disagreeing_at_head_breakdowns(self) -> None:
        for field in ("subjects_by_reconstruction", "proposals_by_disposition"):
            with self.subTest(field=field):
                def plant(lines):
                    counts = lines[-1]["at_head"][field]
                    counts[next(iter(counts))] += 1

                report = self.edited(self.second, plant)
                self.assertEqual(self.summarize([self.first, report], self.rederived), 1, self.err)
                self.assertIn(f"at_head {field} disagrees with the total", self.err)
                self.assertFalse(self.summary_out.exists())

    def test_summary_out_outside_repositories_and_default_homes(self) -> None:
        for label, out in (("the pilot", self.pilot / "summary.json"),
                           ("a default home", self.plain_home / ".ssds" / "summary.json"),
                           ("SSDS_HOME", self.pilot_home / "summary.json"),
                           ("a missing directory", self.reports / "missing" / "summary.json")):
            with self.subTest(label):
                if label != "a missing directory":
                    out.parent.mkdir(exist_ok=True)
                self.assertEqual(self.summarize([self.first, self.second], self.rederived, out=out), 1)
                self.assertFalse(out.exists())

    def test_summary_never_overwritten(self) -> None:
        out = self.reports / "exists.json"
        out.write_text("{}")
        self.assertEqual(self.summarize([self.first, self.second], self.rederived, out=out), 1)
        self.assertEqual(out.read_text(), "{}")


class StartRefusals(Admitted):
    """(3) Each check of GR59 alone: exit 2, no report, and the ledger, the pilot and the home unchanged."""

    def refused(self, label: str, **kwargs) -> None:
        before = self.state()
        report = kwargs.pop("report", None) or self.report_path("refused")
        existed = report.exists()
        code = self.replay(report=report, **kwargs)
        with self.subTest(label):
            self.assertEqual(code, 2, f"{label}: {self.err}{self.out}")
            self.assertIn("refused", self.err)
            if not existed:
                self.assertFalse(report.exists(), label)
            self.assertEqual(self.state(), before, label)

    def test_each_start_check(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        with self.env(unset=True), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(pilot_run.main(["replay", "--pilot", str(self.pilot), "--map", str(self.map),
                                             "--ledger-id", LEDGER, "--report", str(self.reports / "u.jsonl")]), 2)
        self.assertFalse((self.reports / "u.jsonl").exists(), "SSDS_HOME unset")

        default = self.plain_home / ".ssds"
        shutil.copytree(self.pilot_home, default)
        out, err = io.StringIO(), io.StringIO()
        with self.env(default), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(pilot_run.main(["replay", "--pilot", str(self.pilot), "--map", str(self.map),
                                             "--ledger-id", LEDGER, "--report", str(self.reports / "d.jsonl")]), 2)
        self.assertIn("default", err.getvalue())
        shutil.rmtree(default)

        other = self.pilot_home / "ledgers" / "other.git"
        other.mkdir()
        self.refused("a second ledger in the home")
        other.rmdir()

        moved = self.root / "elsewhere.git"
        shutil.copytree(self.pilot, moved, symlinks=True)
        self.refused("a pilot differing from source.json", pilot=moved)

        alternates = self.pilot / "objects" / "info" / "alternates"
        alternates.parent.mkdir(exist_ok=True)
        alternates.write_text(str(moved / "objects") + "\n")
        self.refused("a pilot refused by check_bare")
        alternates.unlink()

        link = self.pilot / "objects" / "info" / "planted-link"
        link.symlink_to("/dev/null")
        self.refused("a pilot refused by fingerprint (a link)")
        link.unlink()

        git(self.root, "init", "--quiet", str(self.root))
        self.refused("a pilot inside a working tree")
        shutil.rmtree(self.root / ".git")

        line = git(self.pilot, "rev-parse", "refs/replay/line")
        git(self.pilot, "update-ref", "refs/replay/line", self.line[-2])
        self.refused("refs/replay/line edited")
        git(self.pilot, "update-ref", "refs/replay/line", line)

        git(self.pilot, "update-ref", "refs/heads/pilot", self.line[2])
        self.refused("the branch moved two commits past the ledger")
        self.assertIn("one commit at a time", self.err)
        git(self.pilot, "update-ref", "refs/heads/pilot", self.line[0])

        witness = self.pilot_home / "witness"
        saved = self.root / "witness-saved"
        shutil.copytree(witness, saved)
        for path in sorted(witness.rglob("*"), reverse=True):
            if path.is_file():
                path.write_text("")
        before = self.state()
        self.assertEqual(self.replay(report=self.reports / "q.jsonl"), 2)
        self.assertFalse((self.reports / "q.jsonl").exists(), "a held chain not current")
        self.assertEqual(self.state(), before)
        shutil.rmtree(witness)
        shutil.copytree(saved, witness)

        existing = self.reports / "existing.jsonl"
        existing.write_text("x\n")
        self.refused("an existing report", report=existing)
        self.assertEqual(existing.read_text(), "x\n")
        self.refused("a report inside the pilot", report=self.pilot / "r.jsonl")
        self.refused("a report inside the home", report=self.pilot_home / "r.jsonl")
        default.mkdir()
        self.refused("a report inside the default home from HOME", report=default / "r.jsonl")
        default.rmdir()
        (self.pw_home / ".ssds").mkdir()
        self.refused("a report inside the default home from the password database",
                     report=self.pw_home / ".ssds" / "r.jsonl")
        (self.pw_home / ".ssds").rmdir()
        worktree = self.root / "worktree"
        git(self.root, "init", "--quiet", str(worktree))
        self.refused("a report inside a working tree", report=worktree / "r.jsonl")
        self.refused("--to off the map", to=len(self.line))
        self.refused("--to not after the ledger", to=0)

        from ssds.content import GitReadError, ObjectReadFailed

        for failure in (GitReadError("unreadable (a test)"), ObjectReadFailed("vanished (a test)")):
            with mock.patch.object(pilot_run, "ledger_state", side_effect=failure):
                self.refused(f"the ledger unreadable at the start: {type(failure).__name__}")

        raced, real_start = self.reports / "raced.jsonl", pilot_run.start

        def start(args):
            plan = real_start(args)
            raced.write_text("made by another process\n")
            return plan

        with mock.patch.object(pilot_run, "start", start):
            self.assertEqual(self.replay(report=raced), 2, "the report is created exclusively")
        self.assertEqual(raced.read_text(), "made by another process\n")

        self.assertEqual(self.replay(), 0, "after every refusal the honest run still passes: " + self.err)


class Stops(Admitted):
    """(4) Each stop: the last line names it, the step and whether the ledger absorbed it; nothing after it; the
    exit status of GR61; and a later ``replay`` resumes to the end."""

    def stop_line(self, code: int, kind: str, step: int, absorbed: bool, actual: int) -> dict:
        self.assertEqual(actual, code, self.err + self.out)
        end = self.lines()[-1]
        self.assertEqual((end["outcome"], end["step"], end["absorbed"]), (kind, step, absorbed), end)
        self.assertEqual(self.position(), step if absorbed else step - 1, "nothing absorbed after the stop")
        return end

    def resumes(self, skipped: bool, across: int = 0, stops: int = 1) -> dict:
        """The later ``replay`` resumes to the end, and ``summarize`` joins the stopped report and the resumed one
        and finds every position equal to the from-scratch digests (review B1); ``across`` is 1 when the stop's
        step was absorbed, its position first derived by the resumed report's header."""

        stopped = self.last_report
        self.assertEqual(self.replay(), 0, self.err + self.out)
        header, first, *_ = self.lines()
        self.assertEqual(header["branch_advanced"], skipped)
        self.assertEqual(first["advance_s"] == "skipped", skipped)
        self.assertEqual(self.position(), len(self.line) - 1)
        self.assertEqual(self.summarize([stopped, self.last_report], self.rederive()), 0, self.err + self.out)
        committed = json.loads(self.summary_out.read_text())["committed"]
        self.assertEqual((committed["joins_across_stops"], committed["positions_equal"], committed["uncovered"],
                          committed["reports"], sum(committed["stops"].values())),
                         (across, len(self.line), 0, 2, stops))
        return committed

    @contextlib.contextmanager
    def at_step(self, step: int, action):
        """``action`` runs just before ``advance`` of ``step``."""

        real, calls = pilot_run.advance, []

        def wrapped(*args, **kwargs):
            calls.append(1)
            if len(calls) == step:
                action()
            return real(*args, **kwargs)

        with mock.patch.object(pilot_run, "advance", wrapped):
            yield

    @contextlib.contextmanager
    def before_check(self, step: int, action):
        """``action`` runs just before step ``step``'s re-check reads the ledger (the start's read is the first)."""

        real, calls = pilot_run.ledger_state, []

        def wrapped(*args, **kwargs):
            calls.append(1)
            if len(calls) == step + 1:
                action()
            return real(*args, **kwargs)

        with mock.patch.object(pilot_run, "ledger_state", wrapped):
            yield

    @contextlib.contextmanager
    def serving(self, step: int, wrapper):
        real, calls = pilot_run.Composition.serve, []

        def serve(composition, name, *rest):
            calls.append(1)
            if len(calls) == step:
                return wrapper(real, composition, name, *rest)
            return real(composition, name, *rest)

        with mock.patch.object(pilot_run.Composition, "serve", serve):
            yield

    def test_branch_rewritten_before_the_step_bracket(self) -> None:
        """The step refuses before serve; the whole-run comparison reports the persistent ref change first."""

        real, calls = pilot_run.check_place, []

        def place(pilot):
            calls.append(1)
            if len(calls) == 4:  # the start's, then steps 1 to 3
                tree = git(self.pilot, "rev-parse", self.line[3] + "^{tree}")
                off = git(self.pilot, "commit-tree", tree, "-m", "off the line")
                git(self.pilot, "update-ref", "refs/heads/pilot", off)
            return real(pilot)

        with mock.patch.object(pilot_run, "check_place", place):
            end = self.stop_line(3, "pilot_changed", 3, False, self.replay())
        self.assertIn("tool_refused: before step 3", end["why"])
        git(self.pilot, "update-ref", "refs/heads/pilot", self.line[3])
        self.resumes(skipped=True)

    def test_pilot_changed_and_serve_refused(self) -> None:
        """A change inside the bracket is reported first, as exit 3, even when it also made ``serve`` refuse."""

        def rewrite(real, composition, name, *rest):
            tree = git(self.pilot, "rev-parse", self.line[3] + "^{tree}")
            git(self.pilot, "update-ref", "refs/heads/pilot", git(self.pilot, "commit-tree", tree, "-m", "off"))
            return real(composition, name, *rest)

        with self.serving(3, rewrite):
            end = self.stop_line(3, "pilot_changed", 3, False, self.replay())
        self.assertIn("stopped by Refused", end["why"])
        git(self.pilot, "update-ref", "refs/heads/pilot", self.line[3])
        self.resumes(skipped=True)

    def test_resource_stop_before_the_append(self) -> None:
        def cap():
            size = pilot_run.home_size(self.pilot_home)
            os.environ["SSDS_DISK_CAP"] = str(size + 1024)
            os.environ["SSDS_DISK_FLOOR"] = "0"
            from ssds.ledger import qualification

            qualification.reset_resources()

        with mock.patch.dict(os.environ, {}), self.at_step(3, cap):
            self.stop_line(1, "ssds_stopped", 3, False, self.replay())
        self.assertIn("ResourceExhausted", self.lines()[-1]["why"])
        from ssds.ledger import qualification

        qualification.reset_resources()
        self.assertEqual(self.branch(), self.line[3], "the branch is one ahead of the ledger")
        self.resumes(skipped=True)

    def test_an_observed_branch_log_failure_stops_after_the_absorption(self) -> None:
        path = self.pilot_home / "state" / LEDGER / "observed-ref.jsonl"
        real = os.write

        def write(fd, data):
            if os.readlink(f"/proc/self/fd/{fd}") == str(path):
                raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
            return real(fd, data)

        with mock.patch.object(os, "write", write):
            end = self.stop_line(1, "ssds_refused", 1, True, self.replay())
        self.assertIn("entry 1 was admitted", end["why"])
        self.assertIn("observed-ref.jsonl", end["why"])
        self.assertIn(os.strerror(errno.ENOSPC), end["why"])
        self.assertEqual(self.replay(), 0, self.err + self.out)

    def test_halt_after_the_append(self) -> None:
        """Step 3's entry is appended but its checkpoint is not distributed: Admission halts with the entry
        provisional. The ledger observed step 3, so the resumed run does not skip ``advance``; its start accepts the
        chain whose only gap is this host's provisional entry, and its first ``serve`` completes it (RN3)."""

        from ssds.admission import engine

        armed, real = [], engine.Admission.distribute

        def distribute(admission, *args, **kwargs):
            if armed == [1]:
                armed.append(2)
                return None  # the checkpoint never reaches a witness
            return real(admission, *args, **kwargs)

        with self.at_step(3, lambda: armed.append(1)), mock.patch.object(engine.Admission, "distribute", distribute):
            self.stop_line(1, "ssds_refused", 3, True, self.replay())
        self.assertIn("AdmissionHalted", self.lines()[-1]["why"])
        state = pilot_run.ledger_state  # read as the start reads it
        with self.env():
            found = state(LEDGER, self.pilot)
        self.assertEqual((found["current"], found["provisional"], found["expected"]), (True, 3, self.line[3]))
        self.assertEqual(self.lines()[-1]["ledger_position"], 3)
        self.resumes(skipped=False, across=1)

    def test_final_provisional(self) -> None:
        """The final append is real, but its first witness distribution is withheld (revision 102, SC1)."""

        from ssds.admission.engine import Admission

        last = len(self.line) - 1
        real = Admission.distribute

        def distribute(admission, entry, chain, **more):
            if entry.position != last:
                return real(admission, entry, chain, **more)

        with mock.patch.object(Admission, "distribute", distribute):
            self.stop_line(1, "ssds_refused", last, True, self.replay())
        stopped = self.last_report
        with self.env():
            self.assertEqual(pilot_run.ledger_state(LEDGER, self.pilot)["provisional"], last)
        before = clone_boundary.snapshot(self.pilot)
        with mock.patch.object(pilot_run, "advance", side_effect=AssertionError("completion moved the ref")):
            self.assertEqual(self.replay(), 0, self.err)
        _, completion, end = self.lines()
        self.assertEqual((completion["completion"], completion["position"], end["outcome"], end["steps"]),
                         (True, last, "done", 0))
        for key in ("snapshot_before_s", "snapshot_after_s", "serve_s"):
            self.assertIsInstance(completion[key], float)
        self.assertEqual(clone_boundary.differences(before, clone_boundary.snapshot(self.pilot)), [])
        with self.env():
            state = pilot_run.ledger_state(LEDGER, self.pilot)
        self.assertEqual((state["position"], state["held_position"], state["provisional"]), (last, last, None))
        self.assertEqual(self.derive_(), 0, self.err)
        derived = json.loads((self.pilot_home / "genesis" / LEDGER / "derivation.json").read_text())
        self.assertEqual((derived["current_assertion"], derived["position"]), (True, last))
        self.assertEqual(self.summarize([stopped, self.last_report], self.rederive()), 0, self.err)
        committed = json.loads(self.summary_out.read_text())["committed"]
        self.assertEqual(committed["joins_across_stops"], 1)
        self.assertEqual(committed["last_commit"], {key: self.rows()[-1][key] for key in ("pilot", "upstream")})

    def test_final_provisional_at_explicit_bound(self) -> None:
        from ssds.admission.engine import Admission

        real = Admission.distribute

        def distribute(admission, entry, chain, **more):
            if entry.position != 2:
                return real(admission, entry, chain, **more)

        with mock.patch.object(Admission, "distribute", distribute):
            self.stop_line(1, "ssds_refused", 2, True, self.replay(to=2))
            before = self.state()
            stopped = self.stop_line(1, "ssds_refused", 2, True, self.replay(to=2))
            self.assertEqual(stopped["ledger_position"], 2)
            self.assertEqual(self.state(), before)
        self.assertEqual(self.replay(to=2), 0, self.err)
        _, completion, end = self.lines()
        self.assertEqual((completion["position"], end["steps"], end["at_head"]), (2, 0, None))
        self.assertEqual((self.position(), self.branch()), (2, self.line[2]))

    def test_invocation_checks_before_start_and_after_interrupt(self) -> None:
        real, snapshots = pilot_run.snapshot, []

        def observe(pilot):
            snapshots.append(pilot)
            return real(pilot)

        def interrupt(*args):
            self.assertEqual(snapshots, [self.pilot])
            (self.pilot / "objects" / "info" / "interrupt-sentinel").write_text("fixture")
            raise KeyboardInterrupt

        stderr = io.StringIO()
        report = self.report_path()
        with mock.patch.object(pilot_run, "snapshot", observe), mock.patch.object(pilot_run, "start", interrupt), \
                self.env(), contextlib.redirect_stderr(stderr), self.assertRaises(KeyboardInterrupt):
            pilot_run.main(["replay", "--pilot", str(self.pilot), "--map", str(self.map), "--ledger-id", LEDGER,
                            "--report", str(report)])
        self.assertEqual(snapshots, [self.pilot, self.pilot])
        self.assertIn("pilot_changed", stderr.getvalue())
        self.assertIn("interrupt-sentinel", stderr.getvalue())
        self.assertFalse(report.exists())

    def test_done_requires_the_last_position_held(self) -> None:
        # Withdrawal after the ordinary step is measured leaves the final assertion unqualified.
        real = pilot_run.at_head_counts

        def withdraw(*args):
            counts = real(*args)
            for path in (self.pilot_home / "witness").rglob("*"):
                if path.is_file():
                    path.write_text("")
            return counts

        with mock.patch.object(pilot_run, "at_head_counts", withdraw):
            end = self.stop_line(1, "not_held", len(self.line) - 1, True, self.replay())
        self.assertIn("held with no provisional entry", end["why"])

    def test_final_held_stop_on_no_op_reports_the_observed_position(self) -> None:
        self.assertEqual(self.replay(), 0, self.err)
        last = len(self.line) - 1
        real = pilot_run.ledger_state
        reads = 0

        def state(*args):
            nonlocal reads
            reads += 1
            observed = real(*args)
            if reads == 2:  # the final held read, after the start read
                return {**observed, "current": False}
            return observed

        before = self.state()
        with mock.patch.object(pilot_run, "ledger_state", state):
            stopped = self.stop_line(1, "not_held", last, True, self.replay())
        self.assertEqual(stopped["ledger_position"], last)
        self.assertEqual(self.state(), before)

    def test_unbracketed_read_mutation(self) -> None:
        real = pilot_run.header_measures

        def measure(*args):
            found = real(*args)
            (self.pilot / "objects" / "info" / "fixture-sentinel").write_text("fixture")
            return found

        with mock.patch.object(pilot_run, "header_measures", measure):
            self.assertEqual(self.replay(to=1), 3, self.err)
        end = self.lines()[-1]
        self.assertEqual((end["outcome"], end["exit"], end["absorbed"]), ("pilot_changed", 3, True))
        self.assertIn("fixture-sentinel", end["why"])

    def test_invocation_rejects_a_ref_file_rewrite_after_advance(self) -> None:
        real = pilot_run.at_head_counts
        loose_ref = self.pilot / "refs" / "heads" / "pilot"

        def touch(*args):
            counts = real(*args)
            info = loose_ref.stat()
            os.utime(loose_ref, ns=(info.st_atime_ns, info.st_mtime_ns + 1_000_000_000))
            return counts

        with mock.patch.object(pilot_run, "at_head_counts", touch):
            self.stop_line(3, "pilot_changed", len(self.line) - 1, True, self.replay())
        self.assertEqual(self.branch(), self.line[-1])
        self.assertIn("file changed: refs/heads/pilot", self.lines()[-1]["why"])

    def test_invocation_rejects_a_reflog_write_before_advance(self) -> None:
        git(self.pilot, "config", "core.logAllRefUpdates", "true")
        self.assertEqual(self.replay(to=1), 0, self.err)
        reflog = self.pilot / "logs" / "refs" / "heads" / "pilot"
        self.assertTrue(reflog.is_file())
        real = pilot_run.ledger_state
        reads = 0

        def state(*args):
            nonlocal reads
            reads += 1
            observed = real(*args)
            if reads == 2:  # step 2's read before advance and before its first snapshot
                with reflog.open("ab") as handle:
                    handle.write(b"fixture reflog write\n")
            return observed

        with mock.patch.object(pilot_run, "ledger_state", state):
            stopped = self.stop_line(3, "pilot_changed", 2, False, self.replay(to=2))
        self.assertEqual(stopped["exit"], 3)
        self.assertEqual(self.branch(), self.line[1])

    def test_start_read_mutation_takes_precedence_over_refusal(self) -> None:
        real = pilot_run.ledger_state

        def mutate(*args):
            real(*args)
            (self.pilot / "objects" / "info" / "start-sentinel").write_text("fixture")
            raise pilot_replay.Refused("start refusal after ledger read")

        with mock.patch.object(pilot_run, "ledger_state", mutate):
            self.assertEqual(self.replay(), 3, self.err)
        self.assertFalse(self.last_report.exists())
        self.assertIn("pilot_changed", self.err)
        self.assertIn("start-sentinel", self.err)
        self.assertIn("start refusal after ledger read", self.err)
        self.assertEqual(self.position(), 0)

    def test_invocation_brackets_the_exit_five_absorption_read(self) -> None:
        real = pilot_run.absorbed_now

        def mutate(*args):
            absorbed = real(*args)
            (self.pilot / "objects" / "info" / "stop-sentinel").write_text("fixture")
            return absorbed

        def fail(*args):
            raise KeyError("unexpected")

        with self.serving(1, fail), mock.patch.object(pilot_run, "absorbed_now", mutate):
            end = self.stop_line(3, "pilot_changed", 1, False, self.replay())
        self.assertIn("stop-sentinel", end["why"])
        self.assertIn("failed: ", end["why"])

    def test_branch_drift_after_resume_start(self) -> None:
        real = pilot_run.header_measures
        git(self.pilot, "update-ref", "refs/heads/pilot", self.line[1])

        def drift(*args):
            found = real(*args)
            git(self.pilot, "update-ref", "refs/heads/pilot", self.line[2])
            return found

        with mock.patch.object(pilot_run, "header_measures", drift):
            end = self.stop_line(3, "pilot_changed", 1, False, self.replay())
        self.assertIn("tool_refused: before step 1", end["why"])
        self.assertEqual(self.branch(), self.line[2])

    def test_resumed_step_refusal_with_unchanged_invocation_snapshot(self) -> None:
        real = pilot_run.text
        git(self.pilot, "update-ref", "refs/heads/pilot", self.line[1])
        branch_reads = []

        def text(repository, *args):
            found = real(repository, *args)
            if repository == self.pilot and args[-1] == "refs/heads/pilot":
                branch_reads.append(found)
                if len(branch_reads) == 2:
                    return self.line[2]  # changed only for the guard's read, no persistent pilot mutation
            return found

        with mock.patch.object(pilot_run, "text", text):
            self.stop_line(4, "tool_refused", 1, False, self.replay())

    def test_pilot_changed_during_a_step(self) -> None:
        planted = self.pilot / "objects" / "info" / "planted"

        def write(real, composition, name, *rest):
            found = real(composition, name, *rest)
            planted.parent.mkdir(exist_ok=True)
            planted.write_text("x")
            return found

        with self.serving(2, write):
            self.stop_line(3, "pilot_changed", 2, True, self.replay())
        planted.unlink()
        self.resumes(skipped=False, across=1)

    def test_pilot_changed_during_the_measure(self) -> None:
        """The step's measure reads the pilot too, so it is inside the bracket (review N4)."""

        planted = self.pilot / "objects" / "info" / "planted"
        real, calls = pilot_run.perf_harness.position_measures, []

        def measures(*args, **kwargs):
            calls.append(1)
            if len(calls) == 3:
                planted.parent.mkdir(exist_ok=True)
                planted.write_text("x")
            return real(*args, **kwargs)

        with mock.patch.object(pilot_run.perf_harness, "position_measures", measures):
            self.stop_line(3, "pilot_changed", 2, True, self.replay())
        planted.unlink()
        self.resumes(skipped=False, across=1)

    def test_not_absorbed_after_a_move(self) -> None:
        def nothing(real, composition, name, *rest):
            return {"absorbed": False, "obs": self.line[2], "position": 1}

        with self.serving(2, nothing):
            self.stop_line(1, "not_absorbed", 2, False, self.replay())
        self.resumes(skipped=True)

    def test_the_tools_own_check_mid_run(self) -> None:
        saved = self.map.read_text()

        def edit():
            lines = saved.splitlines()
            row = json.loads(lines[4])
            row["pilot"] = "f" * 40
            lines[4] = json.dumps(row, sort_keys=True)
            self.map.write_text("\n".join(lines) + "\n")

        with self.at_step(3, edit):
            end = self.stop_line(4, "tool_refused", 3, False, self.replay())
        self.assertEqual(end["type"], "Refused", "re-check RN1: the refusal's type is named")
        self.assertTrue(self.last_report.exists(), "the report is kept")
        self.map.write_text(saved)
        self.resumes(skipped=False)

    def test_the_branch_moved_between_steps(self) -> None:
        """The per-step re-check: the branch moved one commit ahead before step 3's ``advance`` is refused before
        ``advance`` moves it further, so the resume finds it one ahead and skips ``advance``."""

        with self.before_check(3, lambda: git(self.pilot, "update-ref", "refs/heads/pilot", self.line[3])):
            self.stop_line(3, "pilot_changed", 3, False, self.replay())
        self.assertIn("tool_refused: before step 3", self.lines()[-1]["why"])
        self.assertEqual(self.lines()[-2]["index"], 2, "control: step 2 was done before the move")
        self.assertEqual(self.branch(), self.line[3])
        self.resumes(skipped=True)

    def test_a_resource_stop_in_the_measure(self) -> None:
        """B2: a resource stop outside ``serve`` (here the step's measure, after the absorption) is exit 1 and an
        ``ssds_stopped`` line, not a failure."""

        from ssds.ledger.qualification import ResourceExhausted

        real, calls = pilot_run.perf_harness.position_measures, []

        def measures(*args, **kwargs):
            calls.append(1)
            if len(calls) == 3:  # the header's, step 1's, then step 2's
                raise ResourceExhausted("the memory ceiling (a test)")
            return real(*args, **kwargs)

        with mock.patch.object(pilot_run.perf_harness, "position_measures", measures):
            end = self.stop_line(1, "ssds_stopped", 2, True, self.replay())
        self.assertEqual(end["type"], "ResourceExhausted")
        self.resumes(skipped=False, across=1)

    def measure_stop(self, step: int = 2, then=None):
        """The step's measure raises ``ResourceExhausted`` (after its ``serve`` absorbed); ``then`` runs first."""

        from ssds.ledger.qualification import ResourceExhausted

        real, calls = pilot_run.perf_harness.position_measures, []

        def measures(*args, **kwargs):
            calls.append(1)
            if len(calls) == step + 1:
                if then is not None:
                    then()
                raise ResourceExhausted("the memory ceiling (a test)")
            return real(*args, **kwargs)

        return mock.patch.object(pilot_run.perf_harness, "position_measures", measures)

    def test_pilot_changed_before_a_stop_in_the_measure(self) -> None:
        """Re-check RB1 (P22): a change made in the step and a stop in its measure: the second snapshot is still
        taken and the change is reported first."""

        planted = self.pilot / "objects" / "info" / "planted"

        def plant():
            planted.parent.mkdir(exist_ok=True)
            planted.write_text("x")

        with self.measure_stop(then=plant):
            end = self.stop_line(3, "pilot_changed", 2, True, self.replay())
        self.assertIn("ResourceExhausted", end["why"])
        planted.unlink()
        self.resumes(skipped=False, across=1)

    def test_a_refused_second_snapshot(self) -> None:
        """Re-check SN8: a step that leaves the pilot refusable (a link planted in it) is reported as a change."""

        link = self.pilot / "objects" / "info" / "planted-link"

        def plant():
            link.parent.mkdir(exist_ok=True)
            link.symlink_to("/dev/null")

        with self.measure_stop(then=plant):
            end = self.stop_line(3, "pilot_changed", 2, True, self.replay())
        self.assertIn("the second snapshot was refused", end["why"])
        link.unlink()
        self.resumes(skipped=False, across=1)

    def test_a_stop_whose_absorption_cannot_be_read(self) -> None:
        """Re-check RB2 (P21): the stop line's own ledger read stops too (``absorbed`` unknown); the resumed run's
        start read joins the step."""

        from ssds.ledger.qualification import ResourceExhausted

        real = pilot_run.ledger_state
        armed = []

        def state(*args, **kwargs):
            if armed:
                raise ResourceExhausted("the memory ceiling again (a test)")
            return real(*args, **kwargs)

        with self.measure_stop(then=lambda: armed.append(1)), mock.patch.object(pilot_run, "ledger_state", state):
            self.assertEqual(self.replay(), 1, self.err)
        end = self.lines()[-1]
        self.assertEqual((end["outcome"], end["step"], end["absorbed"]), ("ssds_stopped", 2, "unknown"))
        self.assertEqual(self.position(), 2)
        self.resumes(skipped=False, across=1)

    def test_killed_between_the_append_and_the_steps_line(self) -> None:
        """Re-check RN3 (P9): no stop line at all after an absorbed step."""

        with self.measure_stop():
            self.assertEqual(self.replay(), 1)
        killed = self.last_report
        killed.write_text("".join(line + "\n" for line in killed.read_text().splitlines()[:-1]))
        self.assertEqual(self.resumes(skipped=False, across=1, stops=0)["unterminated_reports"], 1)

    def test_torn_tail(self) -> None:
        with self.measure_stop():
            self.assertEqual(self.replay(), 1)
        stopped = self.last_report
        complete = stopped.read_bytes().rsplit(b"\n", 2)[0] + b"\n"
        self.assertEqual(self.replay(), 0, self.err)
        resumed = self.last_report
        rederived = self.rederive()
        for tail in (b'{"index": 2, "absorbed": tr', b'{"fragment": "\xc3', b'{"outcome":"done"}'):
            with self.subTest(tail=tail):
                stopped.write_bytes(complete + tail)
                self.assertEqual(self.summarize([stopped, resumed], rederived), 0, self.err)
                committed = json.loads(self.summary_out.read_text())["committed"]
                self.assertEqual((committed["torn_tails"], committed["unterminated_reports"],
                                  committed["joins_across_stops"]), (1, 1, 1))
        stopped.write_bytes(complete + b"broken\npartial")
        self.assertEqual(self.summarize([stopped, resumed], rederived), 1)
        self.assertIn("not a JSON-lines report", self.err)

    def test_a_join_across_refused_when_the_stop_said_otherwise(self) -> None:
        with self.measure_stop():
            self.assertEqual(self.replay(), 1)
        stopped = self.last_report
        self.assertEqual(self.replay(), 0, self.err)
        resumed = self.last_report
        rederived = self.rederive()
        lines = self.lines(stopped)
        for label, change in (("not absorbed", {"absorbed": False}), ("another position", {"ledger_position": 9}),
                              ("another step", {"step": 3})):
            with self.subTest(label):
                edited = self.reports / f"edited-{label.replace(' ', '-')}.jsonl"
                edited.write_text("".join(json.dumps(item, sort_keys=True) + "\n"
                                          for item in lines[:-1] + [{**lines[-1], **change}]))
                self.assertEqual(self.summarize([edited, resumed], rederived), 1)
                self.assertIn("a gap or an overlap", self.err)
        stop = lines[-1]
        for field in ("outcome", "exit", "step", "absorbed"):
            edited = self.report_path("incomplete-stop")
            edited.write_text("".join(json.dumps(item) + "\n" for item in
                                      [*lines[:-1], {k: v for k, v in stop.items() if k != field}]))
            self.assertEqual(self.summarize([edited, resumed], rederived), 1, field)
            self.assertFalse(self.summary_out.exists())
        forged = self.reports / "forged.jsonl"
        header, *rest = self.lines(resumed)
        forged.write_text("".join(json.dumps(item, sort_keys=True) + "\n"
                                  for item in [{**header, "start_index": 1}] + rest))
        self.assertEqual(self.summarize([stopped, forged], rederived), 1, "P11: a forged start index")

    def test_a_measured_position_other_than_the_pass(self) -> None:
        real, calls = pilot_run.perf_harness.position_measures, []

        def measures(*args, **kwargs):
            calls.append(1)
            found = real(*args, **kwargs)
            return {**found, "position": found["position"] + 1} if len(calls) == 3 else found

        with mock.patch.object(pilot_run.perf_harness, "position_measures", measures):
            end = self.stop_line(1, "not_absorbed", 2, True, self.replay())
        self.assertIn("the ledger is at 3", end["why"])
        self.resumes(skipped=False, across=1)

    def test_the_tools_refusal_before_the_header(self) -> None:
        """Re-check RN4 and the untested exit 4 outside a step: the report holds only its stop line; ``summarize``
        counts it as covering nothing."""

        real = pilot_run.text

        def refusing(repository, *args, **kwargs):
            if Path(repository) == pilot_run.REPOSITORY:
                raise pilot_replay.Refused("the tool's commit cannot be read (a test)")
            return real(repository, *args, **kwargs)

        with mock.patch.object(pilot_run, "text", refusing):
            self.assertEqual(self.replay(), 4, self.err)
        (only,) = self.lines()
        self.assertEqual((only["outcome"], only["exit"], only["step"], only["absorbed"], only["type"]),
                         ("tool_refused", 4, 0, False, "Refused"))
        stopped = self.last_report
        self.assertEqual(self.replay(), 0, self.err)
        self.assertEqual(self.summarize([stopped, self.last_report], self.rederive()), 0, self.err)
        committed = json.loads(self.summary_out.read_text())["committed"]
        self.assertEqual((committed["headerless_reports"], committed["positions_equal"]), (1, len(self.line)))

    def test_headerless_only(self) -> None:
        from ssds.content import ObjectReadFailed

        with mock.patch.object(pilot_run, "header_measures", side_effect=ObjectReadFailed("fixture")):
            self.assertEqual(self.replay(), 1, self.err)
        self.assertEqual(self.summarize([self.last_report], self.rederive()), 1, self.err)
        self.assertIn("no replay report has a header", self.err)
        self.assertFalse(self.summary_out.exists())

    def test_the_at_head_counts_recorded_by_a_rerun(self) -> None:
        """Re-check RN5: a stop in the at-head counts; a rerun at the end records them."""

        from ssds.ledger.qualification import ResourceExhausted

        with mock.patch.object(pilot_run, "at_head_counts", side_effect=ResourceExhausted("a test")):
            end = self.stop_line(1, "ssds_stopped", len(self.line) - 1, True, self.replay())
        self.assertEqual(end["ledger_position"], len(self.line) - 1)
        stopped = self.last_report
        self.assertEqual(self.replay(), 0, self.err)
        self.assertEqual(self.lines()[-1]["at_head"]["position"], len(self.line) - 1)
        self.assertEqual(self.summarize([stopped, self.last_report], self.rederive()), 0, self.err)
        self.assertIsNotNone(json.loads(self.summary_out.read_text())["committed"]["at_head"])

    def test_an_unreadable_object_at_the_step_composition(self) -> None:
        from ssds.content import ObjectReadFailed

        armed, real = [], pilot_run.Composition.__init__

        def init(composition, *args, **kwargs):
            if armed == [1]:
                armed.append(2)
                raise ObjectReadFailed("a blob vanished (a test)")
            real(composition, *args, **kwargs)

        with self.at_step(2, lambda: armed.append(1)), mock.patch.object(pilot_run.Composition, "__init__", init):
            end = self.stop_line(1, "ssds_stopped", 2, False, self.replay())
        self.assertEqual(end["type"], "ObjectReadFailed")
        self.resumes(skipped=True)

    def test_an_interrupt(self) -> None:
        def interrupt(real, composition, name, *rest):
            raise KeyboardInterrupt

        with self.serving(2, interrupt), self.assertRaises(KeyboardInterrupt):
            self.replay()
        end = self.lines()[-1]
        self.assertEqual((end["outcome"], end["exit"], end["type"], end["step"], end["absorbed"]),
                         ("interrupted", None, "KeyboardInterrupt", 2, False))
        self.resumes(skipped=True)

    def test_another_commit_observed(self) -> None:
        """The pass absorbed, but not this step's commit: the ``obs`` check stops it (the only guard on a resumed
        first step, whose ``advance`` is skipped)."""

        def other(real, composition, name, *rest):
            return {**real(composition, name, *rest), "obs": self.line[1]}

        with self.serving(2, other):
            self.stop_line(1, "not_absorbed", 2, True, self.replay())
        self.resumes(skipped=False, across=1)

    def test_an_unexpected_exception(self) -> None:
        def broken(real, composition, name, *rest):
            raise KeyError("unexpected")

        with self.serving(2, broken):
            code = self.replay()
        self.assertEqual(code, 5)
        end = self.lines()[-1]
        self.assertEqual((end["outcome"], end["type"], end["step"], end["absorbed"]), ("failed", "KeyError", 2, False))
        self.assertIn("KeyError", self.err)
        self.resumes(skipped=True)

    def test_a_killed_run(self) -> None:
        """A report with no last line (the process killed) still joins by the positions it covered."""

        self.assertEqual(self.replay(to=3), 0, self.err)
        killed = self.last_report
        killed.write_text("".join(line + "\n" for line in killed.read_text().splitlines()[:-1]))
        self.assertEqual(self.replay(), 0, self.err)
        self.assertEqual(self.summarize([killed, self.last_report], self.rederive()), 0, self.err)
        committed = json.loads(self.summary_out.read_text())["committed"]
        self.assertEqual((committed["unterminated_reports"], committed["positions_equal"]), (1, len(self.line)))


class Hostility(Admitted):
    """(5) 11a's repository-local vectors planted in the pilot, and a hostile ``HOME``: nothing fires."""

    def test_nothing_fires(self) -> None:
        self.plant(self.pilot, self.root / "hooks-pilot")
        run_ = __import__("tests.ssds.test_phase_g_step11a", fromlist=["run"]).run
        run_(self.pilot, "update-ref", "refs/control", self.head_of())
        self.assertIn("hook-reference-transaction", self.fired(), "control")
        run_(self.pilot, "update-ref", "-d", "refs/control")
        self.clear()
        with self.hostile_home():
            self.assertEqual(self.replay(HOME=str(self.user_home)), 0, self.err + self.out)
        self.assertEqual(self.fired(), [], "nothing fires")


class Publication(Admitted):
    """(6) Tokens in a commit message, an author name and a blob reach neither the report nor the summary."""

    TOKENS = (b"TOKENMESSAGEQX", b"TOKENAUTHORQX", b"TOKENBLOBQX")

    def build(self, **kwargs) -> int:
        if "head" not in kwargs:
            files = {"README.md": b"read me\n", "src/a.py": b"a = 3\n", "src/b.py": b"b = 2\n", "doc/x.md": b"# x\n",
                     "newtop/z.txt": b"z\n", "secret.txt": b"TOKENBLOBQX\n"}
            who = b"TOKENAUTHORQX <t@example.invalid> 1700000500 +0000"
            kwargs["head"] = self.make("t1", files, [self.ids["c6"]], [b"author " + who, b"committer " + who],
                                       b"TOKENMESSAGEQX\n")
        return super().build(**kwargs)

    def test_no_content_reaches_the_reports(self) -> None:
        last = subprocess.run(["git", "-C", str(self.pilot), "cat-file", "commit", self.line[-1]],
                              capture_output=True, check=True).stdout
        self.assertIn(b"TOKENMESSAGEQX", last, "control: the tokens are in the pilot")
        self.assertIn(b"TOKENAUTHORQX", last)
        self.assertEqual(self.replay(), 0, self.err)
        report = self.last_report.read_bytes()
        self.assertEqual(self.summarize([self.last_report], self.rederive()), 0, self.err)
        summary = self.summary_out.read_bytes()
        for token in self.TOKENS:
            self.assertNotIn(token, report)
            self.assertNotIn(token, summary)
            self.assertNotIn(token.decode(), self.out)
        committed = json.loads(summary)["committed"]

        def strings(value):
            if isinstance(value, dict):
                for k, v in value.items():
                    yield k
                    yield from strings(v)
            elif isinstance(value, list):
                for v in value:
                    yield from strings(v)
            elif isinstance(value, str):
                yield value

        for text in strings(committed):
            self.assertFalse(text.startswith("/"), f"no local path: {text}")
            self.assertNotIn("sha256:", text, "no digest in the committed part")


class DerivationReader(Admitted):
    """(7) ``pilot_genesis derive`` reads through a composition: one ``cat-file --batch`` per repository, and the
    report equals the one the eager ``read_tree`` gives."""

    def test_one_reader_per_repository_and_an_equal_report(self) -> None:
        """With 13d's subtree sharing off, one pinned ``cat-file --batch`` per repository, as 11e-i stated. With it on
        (the default), each repository's ``TreeReader`` may add 13d's two auxiliary readers (§3.12): at most one more
        ``--batch`` and one ``--batch-check`` per repository, over the same repositories, still not a process per
        tree. Both reports equal the eager one (revision 120, the inherited premise adapted)."""

        from ssds.content.git import TreeReader

        self.assertEqual(self.replay(), 0, self.err)

        def counted(sharing: bool) -> tuple[Counter, Counter, int, dict]:
            counters, batches, checks = perf_harness.Counters(), Counter(), Counter()
            real = None  # the counters' own ``__init__``, so their count sees every launch (revision 120's check)

            def count(process, args, *rest, **kwargs):
                if isinstance(args, (list, tuple)) and "cat-file" in args \
                        and args[1] == "-C" and "protocol.allow=never" in args:
                    repository = args[2]  # any reader of ``content.git``; the ledger's reader puts its options first
                    if "--batch" in args:
                        batches[repository] += 1
                    elif "--batch-check" in args:
                        checks[repository] += 1
                real(process, args, *rest, **kwargs)

            with counters.installed():
                real = subprocess.Popen.__init__
                with mock.patch.object(subprocess.Popen, "__init__", count), \
                        mock.patch.object(TreeReader, "SHARING", sharing):
                    self.assertEqual(self.derive_(), 0, self.err + self.out)
            written = json.loads((self.pilot_home / "genesis" / LEDGER / "derivation.json").read_text())
            return batches, checks, counters.take()["git_processes"], written

        batches, checks, lazy_off, written_off = counted(False)
        self.assertEqual(set(batches.values()), {1}, f"one persistent tree reader per repository: {batches}")
        self.assertEqual(checks, Counter(), "no auxiliary reader with sharing off")
        self.assertIn(str(self.pilot.resolve()), batches)
        shared_batches, shared_checks, lazy, written = counted(True)
        self.assertEqual(set(shared_batches), set(batches), "the same repositories")
        self.assertLessEqual(max(shared_batches.values()), 2, f"the primary and 13d's trees reader: {shared_batches}")
        self.assertLessEqual(set(shared_checks), set(batches))
        self.assertLessEqual(max(shared_checks.values(), default=0), 1, f"13d's meta reader: {shared_checks}")
        self.assertEqual(written, written_off)
        shadow = sys.modules["shadow_genesis"]
        counters = perf_harness.Counters()
        with self.env(), counters.installed():
            eager = shadow.derivation_report(pilot_genesis.AdmissionHome(self.pilot_home), LEDGER, self.pilot.resolve())
        self.assertEqual(written, json.loads(json.dumps(eager, sort_keys=True)))
        eager_processes = counters.take()["git_processes"]
        self.assertGreater(lazy, 0, "the counters saw the command's launches")
        self.assertLess(lazy_off, eager_processes, "fewer Git processes than the eager reader, sharing off")
        self.assertLess(lazy, eager_processes, "fewer Git processes than the eager reader, sharing on")


class GenesisStops(Admitted):
    """N8: ``pilot_genesis derive`` (and ``admit``, through the same ``derived``) stopped by an SSDS limit exits 1,
    not with a traceback; the memory ceiling below this process's resident size stops it at the composition."""

    def test_a_resource_stop_exits_1(self) -> None:
        from ssds.ledger import qualification

        qualification.reset_resources()
        try:
            with self.env(SSDS_MEMORY_CEILING="1M"):
                code = self.tool(["derive", "--pilot", str(self.pilot), "--ledger-id", LEDGER])
        finally:
            qualification.reset_resources()
        self.assertEqual(code, 1, self.err + self.out)
        self.assertIn("stopped: ", self.err)
        self.assertEqual(self.derive_(), 0, "after the stop the command passes again: " + self.err)


class Structure(unittest.TestCase):
    def test_every_workflow_obligation_kind_is_in_the_vocabulary(self) -> None:
        """SD-345: a kind a producer can make but the vocabulary lacks would refuse the real pilot's summary
        (revision 104, cross-family check XN1)."""

        import importlib

        from ssds.derivation import workflow

        source = Path(workflow.__file__).resolve().parents[1]
        calls = 0
        for path in sorted(source.rglob("*.py")):
            module = importlib.import_module("ssds." + ".".join(path.relative_to(source).with_suffix("").parts))
            for node in ast.walk(ast.parse(path.read_text())):
                if not (isinstance(node, ast.Call) and node.args and (
                        (isinstance(node.func, ast.Name) and node.func.id == "make")
                        or (isinstance(node.func, ast.Attribute) and node.func.attr == "make"))):
                    continue
                calls += 1
                kind = node.args[0]
                where = f"{path.name}:{node.lineno}"
                if isinstance(kind, ast.Constant):
                    self.assertIn(kind.value, workflow.OBLIGATION_KINDS, where)
                elif isinstance(kind, ast.Name):
                    self.assertIn(getattr(module, kind.id), workflow.OBLIGATION_KINDS, where)
                elif ast.unparse(kind) == "self.item.kind":  # the plan grammar limits an item's kind
                    self.assertLessEqual(workflow.ITEM_KINDS, workflow.OBLIGATION_KINDS, where)
                else:
                    self.fail(f"{where}: a make() kind this test cannot resolve: {ast.unparse(kind)}")
        self.assertGreaterEqual(calls, 50, "the scan found the producers")

    def test_no_process_module(self) -> None:
        tree = ast.parse((SCRIPTS / "pilot_run.py").read_text())
        found = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                found += [a.name for a in node.names if a.name.split(".")[0] in ("subprocess", "pty", "multiprocessing")]
            elif isinstance(node, ast.ImportFrom) and node.module in ("subprocess", "pty", "multiprocessing"):
                found.append(node.module)
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "os" \
                    and node.attr.startswith(("system", "popen", "exec", "spawn", "fork")):
                found.append(f"os.{node.attr}")
            elif isinstance(node, ast.Constant) and node.value == "git":
                found.append("a literal git command")
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
