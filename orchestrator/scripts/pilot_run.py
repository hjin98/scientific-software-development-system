#!/usr/bin/env python3
"""The pilot ledger's replay, one pilot commit per absorption (Phase G 11e-i; plan GR59-GR62, SD-108, SD-334).

The pilot repository is ``pilot_replay``'s (11b), its ledger admitted by ``pilot_genesis`` (11c) in a dedicated
``SSDS_HOME``. Two subcommands, run by the operator inside an authorized window:

    SSDS_HOME=<pilot home> python orchestrator/scripts/pilot_run.py replay --pilot <pilot repository> --map <map> \\
        --ledger-id <id> --report <new file> [--to <map index>]
    python orchestrator/scripts/pilot_run.py summarize --replay <report> [--replay <report> ...] \\
        --rederive <perf_harness rederive report> --map <map> --out <new file>

``replay`` (GR59-GR61) brackets the whole invocation. It checks the home, admitted ledger and pilot, then for
each step checks the branch at the ledger's expected head, advances it unless a previous run already did, checks
the target, snapshots the pilot, serves and measures through SSDS, and compares the second snapshot. At the final
index a provisional entry gets a bracketed completion pass without a ref move. A final read must show the target
held with no provisional entry before ``done``. Each JSON-lines report record is flushed and synced.

Exit status: 0 done; 1 an SSDS stop or failed absorption or held-position check; 2 a start refusal without a
report; 3 a pilot change in a step or across the invocation, allowing the invocation's own advances; 4 a tool
check refused after report creation; 5 an unexpected exception, with a failed record and traceback if the report
exists. Interrupts are recorded and re-raised after the invocation comparison. A change detected in a step takes
precedence over its interrupt. Stop records report whether the ledger observed the step, read without side effects.

``summarize`` joins replay reports from genesis, comparing every covered position with the independently rederived
positions. GR60 defines the map and ledger lineage binding, joins across stops, and torn-record handling.
``committed`` holds validated counts, sizes, times, outcomes and commit identities under SD-335 (iii), including
at-head category counts keyed by SSDS's closed vocabularies (SD-345). Local binding data and digests stay in
the work directory.

Every Git command in the pilot goes through ``pilot_replay.git`` (GR41), ``clone_boundary`` or the SSDS owners;
this file imports no process module.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
import traceback
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

sys.dont_write_bytecode = True
REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "orchestrator" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import perf_harness  # noqa: E402
from clone_boundary import check_place, differences, entry_fingerprint, repository_at, snapshot  # noqa: E402
from pilot_genesis import (  # noqa: E402
    check_home,
    check_line,
    check_pilot,
    default_homes,
    home_root,
    prepared_source,
)
from pilot_replay import PILOT_BRANCH, Refused, Replay, advance, full_id, read_map, text  # noqa: E402
from ssds.admission.genesis import AdmissionHome  # noqa: E402
from ssds.admission.request import expected_head  # noqa: E402
from ssds.cli import PASS_REFUSALS, Composition  # noqa: E402
from ssds.analyzers.classify import PROPOSAL_DISPOSITIONS, ContentClass  # noqa: E402
from ssds.content import GitReadError, ObjectReadFailed  # noqa: E402
from ssds.derivation.s3 import FindingCode, LedgerObligationKind  # noqa: E402
from ssds.derivation.state import RECONSTRUCTION_STATUSES  # noqa: E402
from ssds.derivation.workflow import OBLIGATION_KINDS as WORKFLOW_OBLIGATION_KINDS  # noqa: E402
from ssds.ledger.qualification import HomeRefused, ResourceExhausted, home_size  # noqa: E402
from ssds.ledger.schema import SUBJECT_MODES  # noqa: E402

TOOL = "ssds-pilot-run/1"
REPORT_SCHEMA = "ssds-pilot-replay-report/1"
SUMMARY_SCHEMA = "ssds-pilot-replay-summary/1"
OBSERVED = "pilot"
#: GR61's exit statuses.
DONE, SSDS_STOP, REFUSED, PILOT_CHANGED, TOOL_STOP, FAILED = 0, 1, 2, 3, 4, 5


class Stopped(Exception):
    def __init__(self, code: int, kind: str, why: str) -> None:
        super().__init__(why)
        self.code, self.kind = code, kind


# -- the ledger, read without side effects (GR59, N1) ------------------------------------------------------------------

def ledger_state(ledger_id: str, pilot: Path) -> dict:
    """The commit the ledger last observed and whether its held chain is current, read as ``_taking_effect`` reads
    the expected head: ``access.chain()``, its readable prefix, ``expected_head``; the qualification from the witness
    reports and the high-water mark, never ``held_head`` (which completes a provisional entry and writes)."""

    composition = Composition(ledger_id, pilot)
    try:
        chain = composition.access.chain()
        entries = chain.entries[: chain.readable_through + 1]
        expected = expected_head(entries, composition.trees, composition.access.ancestry())
        held = composition.admission().qualification(chain)
        return {"expected": expected, "position": len(entries) - 1, "current": held.current,
                "provisional": held.provisional, "held_position": held.head, "state": held.state,
                "genesis_commit": entries[0].commit if entries else None}
    finally:
        composition.close()


def absorbed_now(ledger_id: str, pilot: Path, commit: str) -> dict:
    """Whether the ledger observes ``commit`` now, and at which position, read as the start reads (RN4)."""

    try:
        state = ledger_state(ledger_id, pilot)
    except BaseException:  # noqa: BLE001 - an unreadable ledger proves nothing either way
        return {"absorbed": "unknown"}
    if state["expected"] == commit:
        return {"absorbed": True, "ledger_position": state["position"]}
    return {"absorbed": False}


# -- the start checks (GR59) -------------------------------------------------------------------------------------------

def check_report_place(report: Path, places: list[tuple[str, Path]]) -> None:
    if os.path.lexists(report):
        raise Refused(f"--report {report} exists; a report is never overwritten")
    resolved = report.parent.resolve() / report.name
    for label, place in places:
        place = place.resolve()
        if resolved == place or place in resolved.parents:
            raise Refused(f"--report {report} lies inside {label} {place}")
    for ancestor in resolved.parents:
        if repository_at(ancestor):
            raise Refused(f"--report {report} lies inside the Git repository or working tree {ancestor}")


def start(args: argparse.Namespace) -> dict:
    """Every check of GR59, before anything is written. Returns the run's plan."""

    root = home_root()
    check_home(root, args.ledger_id, {"--pilot": args.pilot, "--map": args.map, "--report": args.report})
    home = AdmissionHome(root)
    prepared_source(args, home)  # Home.check, the pilot's checks, the pilot the one prepared
    if not home.ledger_repository(args.ledger_id).is_dir():
        raise Refused(f"no ledger {args.ledger_id} is admitted in {root}")
    check_place(args.pilot)
    recorded = read_map(args.map)
    rows = recorded.rows
    check_line(args.pilot, rows)
    places = [("the pilot", args.pilot), ("the home", root), *(("the default home", d) for d in default_homes())]
    check_report_place(args.report, places)
    state = ledger_state(args.ledger_id, args.pilot)
    if not state["current"]:
        raise Refused(f"the ledger's held chain is {state['state']}, not current; resolve it before replaying")
    line = [row["pilot"] for row in rows]
    if state["expected"] not in line:
        raise Refused(f"the ledger last observed {state['expected']}, which is not on the map's line")
    here = line.index(state["expected"])
    branch = text(args.pilot, "rev-parse", "--verify", "--quiet", PILOT_BRANCH)
    if branch == line[here]:
        advanced = False
    elif here + 1 < len(line) and branch == line[here + 1]:
        advanced = True  # a stop before the append left the branch one commit ahead (B1)
    else:
        raise Refused(f"{PILOT_BRANCH} at {branch} is neither where the ledger left it ({line[here]}) nor the next "
                      "pilot commit; the replay absorbs one commit at a time")
    last = len(line) - 1
    if args.to is not None:
        first = here if state["provisional"] is not None else here + 1
        if not first <= args.to <= last:
            raise Refused(f"--to {args.to} is not a permitted map index from {here} through {last}")
        last = args.to
    return {"rows": rows, "header": recorded.header, "here": here, "last": last, "advanced": advanced,
            "provisional": state["provisional"], "genesis_commit": state["genesis_commit"]}


# -- the replay --------------------------------------------------------------------------------------------------------

class Report:
    def __init__(self, path: Path) -> None:
        self.handle = path.open("x", encoding="utf-8")

    def write(self, item: dict) -> None:
        self.handle.write(json.dumps(item, sort_keys=True) + "\n")
        self.handle.flush()
        os.fsync(self.handle.fileno())

    def close(self) -> None:
        self.handle.close()


def header_measures(ledger_id: str, pilot: Path, counters) -> dict:
    composition = Composition(ledger_id, pilot)
    try:
        found = perf_harness.position_measures(composition, counters, perf_harness.reset_peak())
    finally:
        composition.close()
    return {"position": found["position"], "digest": found["digest"]}


def changed_since(pilot: Path, before: dict) -> list[str]:
    """The pilot's differences from ``before``; a second snapshot that is refused is itself a difference."""

    try:
        return differences(before, snapshot(pilot))
    except (Refused, OSError, ValueError) as why:
        return [f"the second snapshot was refused: {why}"]


class ReplayBoundary:
    """The invocation snapshot with only this invocation's ref moves applied (revision 102, SC2)."""

    def __init__(self, pilot: Path) -> None:
        self.pilot = pilot
        self.expected = snapshot(pilot)
        paths = {"refs", "refs/heads", PILOT_BRANCH, "logs", "logs/refs", "logs/refs/heads", f"logs/{PILOT_BRANCH}"}
        if self.expected["head"].strip() == f"ref: {PILOT_BRANCH}":
            paths.add("logs/HEAD")
        self.paths = sorted(paths)

    def move_files(self) -> dict:
        files = {}
        for relative in self.paths:  # parents first: reject links before reading their children
            try:
                files[relative] = entry_fingerprint(self.pilot / relative, relative)
            except FileNotFoundError:
                continue
        return files

    def move(self, map_path: Path, old: str, target: str) -> None:
        files = self.expected["files"]
        old_ref = f"{PILOT_BRANCH} {old} "
        if old_ref not in self.expected["refs"] or self.move_files() != {p: files[p] for p in self.paths if p in files}:
            raise Stopped(PILOT_CHANGED, "pilot_changed", f"{PILOT_BRANCH} or its files changed before advance")
        moved = advance(self.pilot, map_path)
        if (moved["from"], moved["pilot"]) != (old, target):
            raise Refused(f"advance moved from {moved['from']} to {moved['pilot']}, expected {old} to {target}")
        # update-ref can write a loose ref and its reflogs, creating parents if needed.
        # Keep the baseline of existing directories and all unrelated entries.
        for path, entry in self.move_files().items():
            if entry["type"] == "file" or path not in files:
                files[path] = entry
        refs = self.expected["refs"]
        refs[refs.index(old_ref)] = f"{PILOT_BRANCH} {target} "

    def changes(self) -> list[str]:
        return changed_since(self.pilot, self.expected)


def check_step_pilot(pilot: Path, index: int, commit: str) -> None:
    check_place(pilot)
    # The skipped first advance has the same target check (revision 102, resumed branch drift).
    branch = text(pilot, "rev-parse", "--verify", "--quiet", PILOT_BRANCH)
    if branch != commit:
        raise Refused(f"before step {index}: {PILOT_BRANCH} at {branch}, expected {commit}")


@contextmanager
def step_bracket(pilot: Path, times: dict):
    started = time.perf_counter()
    try:
        before = snapshot(pilot)
    except (Refused, OSError, ValueError) as why:
        raise Stopped(TOOL_STOP, "tool_refused", str(why)) from why
    times["snapshot_before_s"] = time.perf_counter() - started
    try:
        yield
    except BaseException as why:
        changed = changed_since(pilot, before)
        if changed:
            raise Stopped(PILOT_CHANGED, "pilot_changed", f"{'; '.join(changed[:20])} (the step was stopped by "
                                                          f"{type(why).__name__}: {why})") from why
        raise
    started = time.perf_counter()
    changed = changed_since(pilot, before)
    times["snapshot_after_s"] = time.perf_counter() - started
    if changed:
        raise Stopped(PILOT_CHANGED, "pilot_changed", "; ".join(changed[:20]))


def serve_pilot(args: argparse.Namespace, times: dict) -> dict:
    composition = Composition(args.ledger_id, args.pilot)
    try:
        started = time.perf_counter()
        served = composition.serve(OBSERVED)
        times["serve_s"] = time.perf_counter() - started
        if "refused" in served:
            raise Stopped(SSDS_STOP, "ssds_refused", served["refused"])
        return served
    finally:
        composition.close()


def one_step(args: argparse.Namespace, plan: dict, index: int, skip_advance: bool, counters,
             boundary: ReplayBoundary) -> dict:
    """One pilot commit: GR59's per-step check, ``advance``, the bracketed ``serve``, the step's record (GR60)."""

    row = plan["rows"][index]
    step: dict = {"index": index, "pilot": row["pilot"], "upstream": row["upstream"]}
    reset = perf_harness.reset_peak()
    try:
        if skip_advance:
            step["advance_s"] = "skipped"
        else:
            expected = ledger_state(args.ledger_id, args.pilot)["expected"]
            branch = text(args.pilot, "rev-parse", "--verify", "--quiet", PILOT_BRANCH)
            if branch != expected or expected != plan["rows"][index - 1]["pilot"]:
                raise Refused(f"before step {index}: {PILOT_BRANCH} at {branch}, the ledger at {expected}")
            started = time.perf_counter()
            boundary.move(args.map, expected, row["pilot"])
            step["advance_s"] = time.perf_counter() - started
        check_step_pilot(args.pilot, index, row["pilot"])
    except (Refused, HomeRefused, OSError, ValueError) as why:
        raise Stopped(TOOL_STOP, "tool_refused", str(why)) from why
    with step_bracket(args.pilot, step):
        served = serve_pilot(args, step)
        step["absorbed"], step["position"] = served["absorbed"], served["position"]
        measuring = Composition(args.ledger_id, args.pilot)
        try:
            measured = perf_harness.position_measures(measuring, counters, reset)
        finally:
            measuring.close()
    if served["absorbed"] is not True or served["obs"] != row["pilot"]:
        raise Stopped(SSDS_STOP, "not_absorbed", f"serve did not absorb {row['pilot']} ({served['obs']})")
    if measured["position"] != served["position"]:
        raise Stopped(SSDS_STOP, "not_absorbed", f"the ledger is at {measured['position']}, the pass said "
                                                 f"{served['position']}")
    step.update(measured)
    step["home_bytes"] = home_size(home_root())
    return step


def require_held(args: argparse.Namespace, commit: str, position: int) -> None:
    state = ledger_state(args.ledger_id, args.pilot)
    if (state["expected"], state["position"], state["held_position"]) != (commit, position, position) \
            or not state["current"] or state["provisional"] is not None:
        raise Stopped(SSDS_STOP, "not_held", f"expected position {position} held with no provisional entry; "
                                             f"readable {state['position']}, held {state['held_position']}, "
                                             f"{state['state']}, provisional {state['provisional']}")


def complete_final(args: argparse.Namespace, index: int, row: dict, position: int) -> dict:
    """Finish a final provisional append through Admission with no ref move (revision 102, SC1)."""

    try:
        check_step_pilot(args.pilot, index, row["pilot"])
    except (Refused, OSError, ValueError) as why:
        raise Stopped(TOOL_STOP, "tool_refused", str(why)) from why
    completion = {"completion": True, "index": index, "position": position,
                  "pilot": row["pilot"], "upstream": row["upstream"]}
    with step_bracket(args.pilot, completion):
        served = serve_pilot(args, completion)
        if (served["obs"], served["position"]) != (row["pilot"], position) or served["absorbed"] is not False:
            raise Stopped(SSDS_STOP, "not_held", f"the completion pass did not stay at position {position}")
        require_held(args, row["pilot"], position)
    return completion


def at_head_counts(ledger_id: str, pilot: Path) -> dict:
    """Row 11's counts at the last position (GR60): subjects by mode and reconstruction status, findings by code,
    obligations by kind, foreign changes, and the classifier's advisory proposals by class and disposition (step 3's
    query, through ``intake_object``'s ``{"change": ...}`` branch, its one consumer). No path is kept."""

    from ssds.derivation import Consequences, Workflow, derive, reconstruction_status
    from ssds.derivation.queries import intake_object

    composition = Composition(ledger_id, pilot)
    try:
        chain = composition.access.chain()
        support = derive(chain, composition.trees, ancestry=composition.access.ancestry(),
                         parents=composition.parents())
        view = Consequences(support)
        s = view.s
        structure = s.view.structure
        subjects = sorted(u for u, unit in structure.units.items() if unit.subject)
        w = Workflow(support)
        classes, dispositions = Counter(), Counter()
        for change in s.foreign_changes:
            for proposal in intake_object(w, {"change": change.absorption})["proposals"]:
                classes[str(proposal.get("class"))] += 1
                dispositions[str(proposal.get("disposition"))] += 1
        return {
            "position": s.n,
            "subjects_by_mode": dict(Counter(str(s.mode(u)) for u in subjects)),
            "subjects_by_reconstruction": dict(Counter(str(reconstruction_status(support, u).status)
                                                       for u in subjects)),
            "findings_by_code": dict(Counter(f.code for f in view.findings)),
            "obligations_by_kind": dict(Counter(o.kind for o in view.obligations)),
            "workflow_obligations_by_kind": dict(Counter(o.kind for o in w.obligations)),
            "foreign_changes": len(s.foreign_changes),
            "proposals_by_class": dict(classes),
            "proposals_by_disposition": dict(dispositions),
        }
    finally:
        composition.close()


def replay(args: argparse.Namespace) -> int:
    args.pilot, args.map, args.report = args.pilot.absolute(), args.map.absolute(), args.report.absolute()
    try:
        boundary = ReplayBoundary(args.pilot)  # before any start ledger reads (revision 102, SC2)
    except (Refused, OSError, ValueError) as why:
        print(f"refused: {why}", file=sys.stderr)
        return REFUSED
    try:
        plan = start(args)
        report = Report(args.report)  # exclusive even if created since the start check
    except BaseException as why:
        changed = boundary.changes()
        if changed:
            print(f"pilot_changed: {'; '.join(changed[:20])} (the start was stopped by "
                  f"{type(why).__name__}: {why})", file=sys.stderr)
        if isinstance(why, (KeyboardInterrupt, SystemExit)):
            raise
        if changed:
            return PILOT_CHANGED
        if isinstance(why, (Refused, HomeRefused, OSError, ValueError, ResourceExhausted, ObjectReadFailed,
                            GitReadError)):
            print(f"refused: {type(why).__name__}: {why}", file=sys.stderr)
            return REFUSED
        if not isinstance(why, Exception):
            raise
        traceback.print_exc()
        return FAILED

    index = plan["here"]
    header_written = False
    try:
        try:
            counters = perf_harness.Counters()
            with counters.installed():
                started = header_measures(args.ledger_id, args.pilot, counters)
                position = started["position"]
                row = plan["rows"][index]
                report.write({"schema": REPORT_SCHEMA, "tool": TOOL,
                              "tool_commit": text(REPOSITORY, "rev-parse", "HEAD"), "ledger_id": args.ledger_id,
                              "genesis_commit": plan["genesis_commit"], "map_header": plan["header"],
                              "start_index": index, "start_position": position, "start_digest": started["digest"],
                              "start_pilot": row["pilot"], "start_upstream": row["upstream"],
                              "branch_advanced": plan["advanced"], "to": plan["last"]})
                header_written = True
                skip = plan["advanced"]
                if index == plan["last"] and plan["provisional"] is not None:
                    report.write(complete_final(args, index, row, position))
                for index in range(plan["here"] + 1, plan["last"] + 1):
                    step = one_step(args, plan, index, skip, counters, boundary)
                    report.write(step)
                    position, skip = step["position"], False
                count = index - plan["here"]
                at_head = at_head_counts(args.ledger_id, args.pilot) if index == len(plan["rows"]) - 1 else None
                require_held(args, plan["rows"][index]["pilot"], position)  # even a no-op must hold (revision 102, SC1)
        except Stopped as stop:
            problem = (stop.code, stop.kind, stop)
        except PASS_REFUSALS as why:
            problem = (SSDS_STOP, "ssds_refused", why)
        except (ResourceExhausted, ObjectReadFailed) as why:
            problem = (SSDS_STOP, "ssds_stopped", why)
        except Refused as why:
            problem = (TOOL_STOP, "tool_refused", why)
        except Exception as why:
            problem = (FAILED, "failed", why)
        except BaseException as why:
            problem = (None, "interrupted", why)
        else:
            problem = None

        # After the header, a stop can name an already observed commit even if no step advanced.
        # Keep the stop's read inside the invocation comparison (revision 102, SC2).
        if problem is None:
            absorbed = {"absorbed": True, "ledger_position": position}  # require_held confirmed it
        elif header_written:
            absorbed = absorbed_now(args.ledger_id, args.pilot, plan["rows"][index]["pilot"])
        else:
            absorbed = {"absorbed": False}  # a headerless stop covers no step
        changed = boundary.changes()
        if changed and (problem is None or problem[0] != PILOT_CHANGED):
            why = "; ".join(changed[:20])
            if problem is not None:
                why += f" (the run was stopped by {problem[1]}: {problem[2]})"
            report.write({"outcome": "pilot_changed", "exit": PILOT_CHANGED, "step": index, "why": why, **absorbed})
            print(f"stopped at step {index}: pilot_changed: {why}", file=sys.stderr)
            if problem is not None and problem[0] is None:
                raise problem[2]
            return PILOT_CHANGED
        if problem is not None:
            code, kind, reason = problem
            cause = reason.__cause__ if isinstance(reason, Stopped) else reason
            why = str(reason) if isinstance(reason, Stopped) else f"{type(reason).__name__}: {reason}"
            report.write({"outcome": kind, "exit": code, "step": index, "why": why, **absorbed,
                          **({"type": type(cause).__name__} if cause is not None else {})})
            if code is None:
                raise reason
            print(f"stopped at step {index}: {kind}: {why}", file=sys.stderr)
            if code == FAILED:
                traceback.print_exception(reason)
            return code

        report.write({"outcome": "done", "steps": count, "at_head": at_head,
                      **({"note": "nothing to replay"} if count == 0 and plan["provisional"] is None else {})})
        if count:
            print(f"replayed {count} steps to index {index}")
        elif plan["provisional"] is not None:
            print(f"completed the provisional entry at index {index}")
        else:
            print("nothing to replay: the ledger is at the last pilot commit")
        return DONE
    finally:
        report.close()


# -- the summary -------------------------------------------------------------------------------------------------------

STOP_EXITS = {"ssds_refused": SSDS_STOP, "ssds_stopped": SSDS_STOP, "not_absorbed": SSDS_STOP,
              "not_held": SSDS_STOP, "pilot_changed": PILOT_CHANGED, "tool_refused": TOOL_STOP,
              "failed": FAILED, "interrupted": None}
TIMINGS = ("advance_s", "serve_s", "digest_s", "snapshot_before_s", "snapshot_after_s")
STEP_COUNTS = ("git_processes", "blobs_read", "blob_bytes_read", "home_bytes")
HEAD_BREAKDOWNS = {
    "subjects_by_mode": SUBJECT_MODES,
    "subjects_by_reconstruction": RECONSTRUCTION_STATUSES,
    "findings_by_code": frozenset(FindingCode),
    "obligations_by_kind": frozenset(LedgerObligationKind),
    "workflow_obligations_by_kind": WORKFLOW_OBLIGATION_KINDS,
    "proposals_by_class": frozenset(ContentClass),
    "proposals_by_disposition": frozenset(map(str, PROPOSAL_DISPOSITIONS)),
}


def read_lines(path: Path) -> tuple[list[dict], bool]:
    """Only newline-terminated records belong to the report (revision 102, Blocker 2)."""

    try:
        *complete, tail = path.read_bytes().split(b"\n")
        lines = [json.loads(line) for line in complete]
        if not all(isinstance(item, dict) for item in lines):
            raise ValueError("a record is not an object")
        return lines, bool(tail)
    except (OSError, ValueError) as why:
        raise Refused(f"{path} is not a JSON-lines report: {why}") from None


def integer(value, field: str) -> int:
    if type(value) is not int or value < 0:
        raise Refused(f"{field} must be a nonnegative integer")
    return value


def seconds(value, field: str) -> float:
    if type(value) not in (int, float) or value < 0 or not math.isfinite(value):
        raise Refused(f"{field} must be a finite nonnegative time")
    return float(value)


def commit_id(value, field: str) -> str:
    if not isinstance(value, str):
        raise Refused(f"{field} must be a full commit identity")
    return full_id(value, field)


def digest_id(value) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", value):
        raise Refused("a position's digest is not a SHA-256 identity")
    return value


def lineage(item: dict) -> tuple[str, str]:
    ledger_id = item["ledger_id"]
    if not isinstance(ledger_id, str) or not ledger_id:
        raise Refused("a report has no ledger id")
    return ledger_id, commit_id(item["genesis_commit"], "genesis_commit")


def check_pair(row: dict, record: dict, prefix: str = "") -> None:
    if any(record.get(prefix + key) != commit_id(row[key], key) for key in ("pilot", "upstream")):
        raise Refused(f"commit pair differs from the map at index {row['index']}")


def check_stop(end: dict) -> None:
    if not {"outcome", "exit", "step", "absorbed"} <= end.keys():
        raise Refused("a stop line is missing outcome, exit, step or absorbed")
    outcome, code, absorbed = end["outcome"], end["exit"], end["absorbed"]
    if outcome not in STOP_EXITS or code != STOP_EXITS[outcome] or (code is not None and type(code) is not int):
        raise Refused("a stop line has an invalid outcome or exit")
    integer(end["step"], "stop step")
    if absorbed is True:
        integer(end.get("ledger_position"), "stop ledger_position")
    elif absorbed is not False and absorbed != "unknown":
        raise Refused("a stop line has an invalid absorbed value")


def across(end: dict | None, index: int, position: int) -> bool:
    """The preceding report has a torn or missing end, or a stop consistent with this continuation."""

    if end is None:
        return True
    if end.get("outcome") == "done":
        return False
    check_stop(end)  # a present stop must name the joined step (revision 102, Blocker 2)
    return end["step"] == index and (end["absorbed"] == "unknown" or
                                     (end["absorbed"] is True and end["ledger_position"] == position))


def step_measures(step: dict) -> dict:
    """Project only the typed measures that feed the summary (revision 102, Blocker 3)."""

    values = {key: integer(step[key], key) for key in STEP_COUNTS}
    if step["peak_rss_kb"] is not None:
        values["peak_rss_kb"] = integer(step["peak_rss_kb"], "peak_rss_kb")
    for key in TIMINGS:
        if key != "advance_s" or step[key] != "skipped":
            values[key] = seconds(step[key], key)
    return values


def joined(reports: list[Path], recorded: Replay, identity: tuple[str, str]) -> dict:
    """Join from genesis by position and map index. A one-position join across a stop rests on
    the continuation's own start read; the independent rederive supplies the comparison (GR60)."""

    digests: dict[int, str] = {}
    steps: list[dict] = []
    found = {"ends": [], "stops": [], "tool_commits": set(), "across_stops": 0, "unterminated": 0,
             "headerless": 0, "torn_tails": 0}
    last_index = last_position = previous_end = None
    for path in reports:
        lines, torn = read_lines(path)
        found["torn_tails"] += torn
        if torn and not lines:
            found["unterminated"] += 1
            found["headerless"] += 1
            continue
        if len(lines) == 1 and "schema" not in lines[0] and lines[0].get("absorbed") is False:
            check_stop(lines[0])
            found["headerless"] += 1
            found["unterminated"] += torn
            found["stops"].append(lines[0]["outcome"])
            continue
        if not lines or lines[0].get("schema") != REPORT_SCHEMA:
            raise Refused(f"{path} is not a replay report")
        header, *body = lines
        end = body.pop() if body and "outcome" in body[-1] else None
        if end is not None and end["outcome"] != "done":
            check_stop(end)
            found["stops"].append(end["outcome"])
        found["unterminated"] += end is None or torn
        if lineage(header) != identity or header["map_header"] != recorded.header:
            raise Refused(f"{path} is a report of another ledger or map (lineage or map header differs)")
        index = integer(header["start_index"], "start_index")
        position = integer(header["start_position"], "start_position")
        digest = digest_id(header["start_digest"])
        if not digests:
            if (index, position) != (0, 0):
                raise Refused(f"the first report starts at index {index}, position {position}, not at genesis")
        elif (index, position) == (last_index, last_position):
            if digests[last_position] != digest:
                raise Refused(f"{path} starts at position {position} with another digest than the report before")
        elif (index, position) == (last_index + 1, last_position + 1) and across(previous_end, index, position):
            found["across_stops"] += 1
        else:
            raise Refused(f"{path} starts at index {index}, position {position}; the reports before it end at "
                          f"index {last_index}, position {last_position}: a gap or an overlap")
        if index >= len(recorded.rows):
            raise Refused(f"start index {index} is not on the map")
        check_pair(recorded.rows[index], header, "start_")
        digests[position], last_index, last_position = digest, index, position
        for offset, step in enumerate(body):
            index = integer(step["index"], "step index")
            position = integer(step["position"], "step position")
            if step.get("completion") is True:
                if offset != 0 or len(body) != 1 or index != header["to"] or (index, position) != (
                        header["start_index"], header["start_position"]):
                    raise Refused("a completion pass must be the only pass at the planned final position")
                check_pair(recorded.rows[index], step)
                continue
            if (index, position) != (last_index + 1, last_position + 1) or index >= len(recorded.rows):
                raise Refused(f"{path}: a step at index {index}, position {position} after "
                              f"index {last_index}, position {last_position}")
            if step.get("absorbed") is not True:
                raise Refused(f"{path}: step {index} did not record an absorption")
            check_pair(recorded.rows[index], step)
            digests[position], last_index, last_position = digest_id(step["digest"]), index, position
            steps.append(step_measures(step))
        previous_end = end
        found["ends"].append(end)
        found["tool_commits"].add(commit_id(header["tool_commit"], "tool_commit"))
    if not digests:
        raise Refused("no replay report has a header; no position is covered")
    found.update(digests=digests, steps=steps, last_index=last_index)
    return found


def read_rederived(path: Path) -> tuple[tuple[str, str], dict[int, str]]:
    rederived = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rederived, dict) or rederived.get("schema") != perf_harness.REPORT_SCHEMA \
            or rederived.get("mode") != "rederive":
        raise Refused(f"{path} is not a perf_harness rederive report of this schema")
    entries = rederived["digests"]
    if not isinstance(entries, list) or not entries:
        raise Refused(f"{path} has no rederived positions")
    scratch = {}
    for position, item in enumerate(entries):
        if not isinstance(item, dict) or integer(item.get("position"), "rederived position") != position:
            raise Refused(f"{path}: rederived positions must be unique and ordered from zero")
        scratch[position] = digest_id(item["digest"])
    return lineage(rederived), scratch


def head_projection(end: dict | None) -> tuple[dict | None, dict | None]:
    """Project at-head totals and category counts keyed by their owning SSDS vocabularies (SD-345)."""

    head = end.get("at_head") if end is not None and end.get("outcome") == "done" else None
    if head is None:
        return None, None
    if not isinstance(head, dict):
        raise Refused("at_head must be an object")
    breakdowns = {}
    for key, vocabulary in HEAD_BREAKDOWNS.items():
        counts = head[key]
        if not isinstance(counts, dict):
            raise Refused(f"at_head {key} must be a count by category")
        if any(not isinstance(label, str) for label in counts):
            raise Refused(f"at_head {key} has a non-string category")
        if any(label not in vocabulary for label in counts):
            raise Refused(f"at_head {key} has an unknown category")
        breakdowns[key] = {label: integer(count, key) for label, count in counts.items()}
    foreign_changes = integer(head["foreign_changes"], "foreign_changes")
    totals = {
        "subjects": sum(breakdowns["subjects_by_mode"].values()),
        "findings": sum(breakdowns["findings_by_code"].values()),
        "obligations": sum(breakdowns["obligations_by_kind"].values()),
        "foreign_changes": foreign_changes,
        "proposals": sum(breakdowns["proposals_by_class"].values()),
    }
    for key, total in (("subjects_by_reconstruction", "subjects"), ("proposals_by_disposition", "proposals")):
        if sum(breakdowns[key].values()) != totals[total]:
            raise Refused(f"at_head {key} disagrees with the total")
    return {**totals, **breakdowns}, {
        "position": integer(head["position"], "at_head position"), "foreign_changes": foreign_changes,
    }


def summarize(args: argparse.Namespace) -> int:
    try:
        places = [("the default home", d) for d in default_homes()]  # review N3
        if os.environ.get("SSDS_HOME"):
            places.append(("SSDS_HOME", Path(os.environ["SSDS_HOME"])))  # re-check RN6
        check_report_place(args.out, places)
        recorded = read_map(args.map)
        identity, scratch = read_rederived(args.rederive)
        found = joined(args.replay, recorded, identity)
        at_head, work_at_head = head_projection(found["ends"][-1])
        digests, steps = found["digests"], found["steps"]
        uncovered = sorted(set(scratch) - set(digests))
        extra = sorted(set(digests) - set(scratch))
        differing = sorted(p for p in set(digests) & set(scratch) if digests[p] != scratch[p])

        def total(*fields: str) -> float:
            return round(seconds(sum(step.get(key, 0) for step in steps for key in fields), "total time"), 6)

        def pair(index: int) -> dict | None:
            if found["last_index"] == 0:
                return None
            return {key: commit_id(recorded.rows[index][key], key) for key in ("pilot", "upstream")}

        committed = {
            "reports": len(args.replay), "joins_across_stops": found["across_stops"],
            "unterminated_reports": found["unterminated"], "headerless_reports": found["headerless"],
            "torn_tails": found["torn_tails"], "stops": dict(Counter(found["stops"])),
            "tool_commits": sorted(found["tool_commits"]),
            "positions": len(scratch), "positions_equal": len(scratch) - len(differing) - len(uncovered),
            "uncovered": len(uncovered), "unmatched": len(extra), "differing": len(differing),
            "steps": len(steps), "absorbed": len(steps),
            "first_commit": pair(1), "last_commit": pair(found["last_index"]),
            "advance_s": total("advance_s"), "serve_s": total("serve_s"), "digest_s": total("digest_s"),
            "snapshot_s": total("snapshot_before_s", "snapshot_after_s"),
            "max_step_serve_s": max((step["serve_s"] for step in steps), default=0),
            "max_step_peak_rss_kb": max((step.get("peak_rss_kb", 0) for step in steps), default=0),
            "git_processes": sum(step["git_processes"] for step in steps),
            "blobs_read": sum(step["blobs_read"] for step in steps),
            "blob_bytes_read": sum(step["blob_bytes_read"] for step in steps),
            "home_bytes": steps[-1]["home_bytes"] if steps else None,
            "at_head": at_head,
        }
    except (Refused, OSError, ValueError, KeyError, TypeError, OverflowError) as why:
        print(f"refused: {why}", file=sys.stderr)
        return 1
    summary = {"schema": SUMMARY_SCHEMA, "committed": committed,
               "work_only": {"differing_positions": differing, "uncovered_positions": uncovered,
                             "unmatched_positions": extra, "reports": [str(p) for p in args.replay],
                             "ledger_id": identity[0], "genesis_commit": identity[1],
                             "map_header": recorded.header, "at_head": work_at_head}}
    try:
        with args.out.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    except OSError as why:
        print(f"refused: {why}", file=sys.stderr)
        return 1
    print(json.dumps(committed, indent=2, sort_keys=True))
    if uncovered or extra or differing:
        print(f"from scratch differs: {len(differing)} positions differ, {len(uncovered)} uncovered, "
              f"{len(extra)} unmatched", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("replay", help="absorb the pilot line one commit at a time, bracketed")
    for name in ("--pilot", "--map", "--report"):
        r.add_argument(name, required=True, type=Path)
    r.add_argument("--ledger-id", required=True)
    r.add_argument("--to", type=int, help="the last map index to replay to")
    r.set_defaults(run=replay)
    s = sub.add_parser("summarize", help="join the replay reports and compare with the from-scratch digests")
    s.add_argument("--replay", required=True, type=Path, action="append")
    s.add_argument("--rederive", required=True, type=Path)
    s.add_argument("--map", required=True, type=Path)
    s.add_argument("--out", required=True, type=Path)
    s.set_defaults(run=summarize)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
