#!/usr/bin/env python3
"""The pilot ledger's replay, one pilot commit per absorption (Phase G 11e-i; plan GR59-GR62, SD-108, SD-334).

The pilot repository is ``pilot_replay``'s (11b), its ledger admitted by ``pilot_genesis`` (11c) in a dedicated
``SSDS_HOME``. Two subcommands, run by the operator inside an authorized window:

    SSDS_HOME=<pilot home> python orchestrator/scripts/pilot_run.py replay --pilot <pilot repository> --map <map> \\
        --ledger-id <id> --report <new file> [--to <map index>]
    python orchestrator/scripts/pilot_run.py summarize --replay <report> [--replay <report> ...] \\
        --rederive <perf_harness rederive report> --out <new file>

``replay`` (GR59-GR61) checks the home, the admitted ledger, the pilot and where the observed branch stands, then
runs one step per pilot commit: the branch checked at the ledger's expected head, ``advance`` one commit (skipped
for a first step a stopped run left already advanced), the pilot's place check and ``clone_boundary``'s snapshot,
``Composition.serve``, the snapshot again and no difference, and the step's record. The report is JSON lines,
created exclusively at the start and flushed after each line, so a stop keeps the steps done; its last line names
the outcome. Exit status: 0 done; 1 SSDS stopped (a pass refusal, a resource stop or an unreadable object anywhere
in a step, or no absorption after a move); 2 a start check refused (no report); 3 the pilot changed around a step's
SSDS reads; 4 one of this tool's own checks refused after the report was created; 5 any other exception, after a
``failed`` line and its traceback. An interrupt or a ``SystemExit`` writes an ``interrupted`` line and is raised
again. Every stop line records whether the ledger absorbed that step, read without side effects.

``summarize`` joins the replay reports from genesis by each header's start map index, position and digest (a
stopped or killed report included, one step later only across a stop; see ``joined``), refuses a gap, an overlap, reports of different ledgers or maps, an ``--out`` inside a
repository or a default home, or a position the rederived list has and the reports do not (exit 1), compares every digest with the
from-scratch one (exit 1 on a difference) and writes the totals. Its ``committed`` part holds only the kinds of
fields the owner's permission allows publishing (SD-335 (iii)): counts, sizes, wall times, class names and commit
identities; the digests stay in the work directory.

Every Git command in the pilot goes through ``pilot_replay.git`` (GR41), ``clone_boundary`` or the SSDS owners;
this file imports no process module.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "orchestrator" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import perf_harness  # noqa: E402
from clone_boundary import check_place, differences, repository_at, snapshot  # noqa: E402
from pilot_genesis import (  # noqa: E402
    check_home,
    check_line,
    check_pilot,
    default_homes,
    home_root,
    prepared_source,
)
from pilot_replay import PILOT_BRANCH, Refused, advance, line_of, read_map, text  # noqa: E402
from ssds.admission.genesis import AdmissionHome  # noqa: E402
from ssds.admission.request import expected_head  # noqa: E402
from ssds.cli import PASS_REFUSALS, Composition  # noqa: E402
from ssds.content import GitReadError, ObjectReadFailed  # noqa: E402
from ssds.ledger.qualification import HomeRefused, ResourceExhausted, home_size  # noqa: E402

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
        return {"expected": expected, "position": len(entries) - 1, "current": bool(held.current),
                "provisional": held.provisional, "state": held.state}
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
        if not isinstance(args.to, int) or not here < args.to <= last:
            raise Refused(f"--to {args.to} is not a map index after the ledger's position {here} (last {last})")
        last = args.to
    return {"rows": rows, "header": recorded.header, "here": here, "last": last, "advanced": advanced,
            "line": line, "position": state["position"]}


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


def one_step(args: argparse.Namespace, plan: dict, index: int, skip_advance: bool, counters) -> dict:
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
            moved = advance(args.pilot, args.map)
            step["advance_s"] = time.perf_counter() - started
            if moved["pilot"] != row["pilot"]:
                raise Refused(f"advance moved to {moved['pilot']}, not step {index}'s {row['pilot']}")
        check_place(args.pilot)
        started = time.perf_counter()
        before = snapshot(args.pilot)
        step["snapshot_before_s"] = time.perf_counter() - started
    except (Refused, HomeRefused, OSError, ValueError) as why:
        raise Stopped(TOOL_STOP, "tool_refused", str(why)) from why
    # Inside the bracket: the serving composition, then the measure on a new one (GR60), each closed before the
    # pilot's second snapshot (review N4, N5); the ledger reads of the re-check, the start, the header and the at-head
    # counts lie outside the step brackets. SSDS's own stops here (a pass refusal, a resource stop, an unreadable
    # object) are classified by ``replay``; whatever stops the step, the pilot is snapshotted again and a change
    # is reported first, as exit 3 naming what it interrupted (re-check RB1).
    try:
        composition = Composition(args.ledger_id, args.pilot)
        try:
            started = time.perf_counter()
            served = composition.serve(OBSERVED)
            step["serve_s"] = time.perf_counter() - started
        finally:
            composition.close()
        step["absorbed"], step["position"] = served["absorbed"], served["position"]
        measuring = Composition(args.ledger_id, args.pilot)
        try:
            measured = perf_harness.position_measures(measuring, counters, reset)
        finally:
            measuring.close()
    except BaseException as why:
        changed = changed_since(args.pilot, before)
        if changed:
            raise Stopped(PILOT_CHANGED, "pilot_changed", f"{'; '.join(changed[:20])} (the step was stopped by "
                                                          f"{type(why).__name__}: {why})") from why
        raise
    started = time.perf_counter()
    changed = changed_since(args.pilot, before)
    step["snapshot_after_s"] = time.perf_counter() - started
    if changed:
        raise Stopped(PILOT_CHANGED, "pilot_changed", "; ".join(changed[:20]))
    if served["absorbed"] is not True or served["obs"] != row["pilot"]:
        raise Stopped(SSDS_STOP, "not_absorbed", f"serve did not absorb {row['pilot']} ({served['obs']})")
    if measured["position"] != served["position"]:
        raise Stopped(SSDS_STOP, "not_absorbed", f"the ledger is at {measured['position']}, the pass said "
                                                 f"{served['position']}")
    step.update(measured)
    step["home_bytes"] = home_size(home_root())
    return step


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


def absorbed_at(args: argparse.Namespace, plan: dict, index: int) -> dict:
    """The stop line's ``absorbed``: for a stop before any move (the header), nothing was to be absorbed."""

    if index <= plan["here"]:
        return {"absorbed": False}
    return absorbed_now(args.ledger_id, args.pilot, plan["rows"][index]["pilot"])


def stopped(report: Report, args: argparse.Namespace, plan: dict, index: int, kind: str, code: int,
            why: BaseException | str, cause: BaseException | None = None) -> int:
    """The stop line (GR61): the outcome, the exit status, the step, why, the exception's type and the ledger's
    absorption of the step, read without side effects; nothing is written after it."""

    named = {"type": type(why).__name__} if isinstance(why, BaseException) else \
        {"type": type(cause).__name__} if cause is not None else {}
    why = f"{type(why).__name__}: {why}" if isinstance(why, BaseException) else why
    report.write({"outcome": kind, "exit": code, "step": index, "why": why, **named, **absorbed_at(args, plan, index)})
    print(f"stopped at step {index}: {kind}: {why}", file=sys.stderr)
    return code


def replay(args: argparse.Namespace) -> int:
    args.pilot, args.map, args.report = args.pilot.absolute(), args.map.absolute(), args.report.absolute()
    try:
        plan = start(args)
    except (Refused, HomeRefused, OSError, ValueError) as why:
        print(f"refused: {why}", file=sys.stderr)
        return REFUSED
    except (ResourceExhausted, ObjectReadFailed, GitReadError) as why:  # in the start checks, no report yet (N6)
        print(f"refused: {type(why).__name__}: {why}", file=sys.stderr)
        return REFUSED
    try:
        report = Report(args.report)  # exclusive: a file made since the start check is not overwritten
    except OSError as why:
        print(f"refused: {why}", file=sys.stderr)
        return REFUSED
    counters = perf_harness.Counters()
    index = plan["here"]
    try:
        with counters.installed():
            started = header_measures(args.ledger_id, args.pilot, counters)
            report.write({"schema": REPORT_SCHEMA, "tool": TOOL,
                          "tool_commit": text(REPOSITORY, "rev-parse", "HEAD"), "ledger_id": args.ledger_id,
                          "map_header": plan["header"], "start_index": plan["here"],
                          "start_position": started["position"], "start_digest": started["digest"],
                          "branch_advanced": plan["advanced"], "to": plan["last"]})
            if plan["here"] == plan["last"]:
                report.write({"outcome": "done", "steps": 0, "note": "nothing to replay",
                              "at_head": at_head_counts(args.ledger_id, args.pilot)
                              if plan["last"] == len(plan["line"]) - 1 else None})  # re-check RN5
                print("nothing to replay: the ledger is at the last pilot commit")
                return DONE
            skip = plan["advanced"]
            for index in range(plan["here"] + 1, plan["last"] + 1):
                report.write(one_step(args, plan, index, skip, counters))
                skip = False
            report.write({"outcome": "done", "steps": plan["last"] - plan["here"],
                          "at_head": at_head_counts(args.ledger_id, args.pilot)
                          if plan["last"] == len(plan["line"]) - 1 else None})
            print(f"replayed {plan['last'] - plan['here']} steps to index {plan['last']}")
            return DONE
    except Stopped as stop:
        return stopped(report, args, plan, index, stop.kind, stop.code, str(stop), stop.__cause__)
    except PASS_REFUSALS as why:
        return stopped(report, args, plan, index, "ssds_refused", SSDS_STOP, why)
    except (ResourceExhausted, ObjectReadFailed) as why:  # BaseExceptions, caught by name only (GR61)
        return stopped(report, args, plan, index, "ssds_stopped", SSDS_STOP, why)
    except Refused as why:  # the tool's own checks outside a step (its header's reads)
        return stopped(report, args, plan, index, "tool_refused", TOOL_STOP, why)
    except Exception as why:
        code = stopped(report, args, plan, index, "failed", FAILED, why)
        traceback.print_exc()
        return code
    except BaseException as why:  # an interrupt or an exit: its line, then raised again (no exit status of ours)
        report.write({"outcome": "interrupted", "exit": None, "step": index, "type": type(why).__name__,
                      **absorbed_at(args, plan, index)})
        raise
    finally:
        report.close()


# -- the summary -------------------------------------------------------------------------------------------------------

def read_lines(path: Path) -> list[dict]:
    try:
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    except (OSError, ValueError) as why:
        raise Refused(f"{path} is not a JSON-lines report: {why}") from None


def joined(reports: list[Path]) -> dict:
    """The reports joined from genesis by position and map index (GR60, as revision 101 amends it). Each report's
    header gives the map index the ledger observed at its start, read without side effects, with that position and
    its digest; then its steps, each one index and one position after the last. A continuation starts:
    - where the reports before it end, at the same index and position with an equal digest (RN2); or
    - one index and one position later, only when the report before did not end ``done`` (a stop, or no last line:
      a killed process) and its stop line, if any, does not say the step was not absorbed, nor name another
      position. The continuation's own start read shows the ledger observing that step's commit, and its header's
      digest is compared like any step's; counted as a join across a stop (build check B1, re-check RB2, C1).
    Refused: a first report not at genesis, a gap, an overlap, an index or position out of step, and reports of
    different ledgers or maps (N2). A report holding only a stop line (stopped before its header) covers nothing."""

    digests: dict[int, str] = {}
    steps: list[dict] = []
    found = {"ends": [], "stops": [], "tool_commits": set(), "across_stops": 0, "unterminated": 0, "headerless": 0}
    identity = last_index = previous_end = None
    for path in reports:
        lines = read_lines(path)
        if len(lines) == 1 and set(lines[0]) >= {"outcome", "exit", "step", "absorbed"} \
                and lines[0]["outcome"] != "done" and lines[0]["absorbed"] is False and "schema" not in lines[0]:
            found["headerless"] += 1  # stopped before its header: no position covered (re-check RN4, SN6)
            found["stops"].append(lines[0]["outcome"])
            continue
        if not lines or lines[0].get("schema") != REPORT_SCHEMA:
            raise Refused(f"{path} is not a replay report")
        header, *body = lines
        end = body[-1] if body and "outcome" in body[-1] else None
        if end is None:
            found["unterminated"] += 1
        key = (header["ledger_id"], json.dumps(header["map_header"], sort_keys=True))
        if identity is None:
            identity = key
        elif key != identity:
            raise Refused(f"{path} is a report of another ledger or map than the reports before it")
        index, position, digest = header["start_index"], header["start_position"], header["start_digest"]
        if not digests:
            if (index, position) != (0, 0):
                raise Refused(f"the first report starts at index {index}, position {position}, not at genesis")
        else:
            last = max(digests)
            if (index, position) == (last_index, last):
                if digests[last] != digest:
                    raise Refused(f"{path} starts at position {position} with another digest than the report "
                                  "before")
            elif (index, position) == (last_index + 1, last + 1) and across(previous_end, index, position):
                found["across_stops"] += 1
            else:
                raise Refused(f"{path} starts at index {index}, position {position}; the reports before it end at "
                              f"index {last_index}, position {last}: a gap or an overlap")
        digests[position], last_index = digest, index
        for step in body[:-1] if end is not None else body:
            if (step.get("index"), step.get("position")) != (last_index + 1, max(digests) + 1):
                raise Refused(f"{path}: a step at index {step.get('index')}, position {step.get('position')} after "
                              f"index {last_index}, position {max(digests)}")
            digests[step["position"]], last_index = step["digest"], step["index"]
            steps.append(step)
        previous_end = end if end is not None else {"outcome": None}
        found["ends"].append(end)
        if end is not None and end["outcome"] != "done":
            found["stops"].append(end["outcome"])
        found["tool_commits"].add(header["tool_commit"])
    found.update(digests=digests, steps=steps)
    return found


def across(end: dict | None, index: int, position: int) -> bool:
    """Whether the report before, ending with ``end``, may be continued one step later: it did not end ``done``,
    and its stop line, if it read the ledger, found that step absorbed at that position (or could not read)."""

    if end is None or end.get("outcome") == "done":
        return False
    if "step" in end and end["step"] != index:
        return False
    if end.get("absorbed") is False:
        return False
    return end.get("absorbed") is not True or end.get("ledger_position") == position


def summarize(args: argparse.Namespace) -> int:
    try:
        places = [("the default home", d) for d in default_homes()]  # review N3
        if os.environ.get("SSDS_HOME"):
            places.append(("SSDS_HOME", Path(os.environ["SSDS_HOME"])))  # re-check RN6
        check_report_place(args.out, places)
        found = joined(args.replay)
        digests, steps = found["digests"], found["steps"]
        rederived = json.loads(args.rederive.read_text(encoding="utf-8"))
        if rederived.get("mode") != "rederive":
            raise Refused(f"{args.rederive} is not a perf_harness rederive report")
        scratch = {item["position"]: item["digest"] for item in rederived["digests"]}
    except (Refused, OSError, ValueError, KeyError, TypeError) as why:
        print(f"refused: {why}", file=sys.stderr)
        return 1
    uncovered = sorted(set(scratch) - set(digests))
    extra = sorted(set(digests) - set(scratch))
    differing = sorted(p for p in set(digests) & set(scratch) if digests[p] != scratch[p])

    def total(field: str) -> float:
        return round(sum(step.get(field, 0) for step in steps if isinstance(step.get(field), (int, float))), 6)

    last = found["ends"][-1] or {}
    committed = {
        "reports": len(args.replay), "joins_across_stops": found["across_stops"],
        "unterminated_reports": found["unterminated"], "headerless_reports": found["headerless"],
        "stops": dict(Counter(found["stops"])),
        "tool_commits": sorted(found["tool_commits"]),
        "positions": len(scratch), "positions_equal": len(scratch) - len(differing) - len(uncovered),
        "uncovered": len(uncovered), "unmatched": len(extra), "differing": len(differing),
        "steps": len(steps), "absorbed": sum(step.get("absorbed") is True for step in steps),
        "first_commit": {"pilot": steps[0]["pilot"], "upstream": steps[0]["upstream"]} if steps else None,
        "last_commit": {"pilot": steps[-1]["pilot"], "upstream": steps[-1]["upstream"]} if steps else None,
        "advance_s": total("advance_s"), "serve_s": total("serve_s"), "digest_s": total("digest_s"),
        "snapshot_s": round(total("snapshot_before_s") + total("snapshot_after_s"), 6),
        "max_step_serve_s": max((s["serve_s"] for s in steps if "serve_s" in s), default=0),
        "max_step_peak_rss_kb": max((s.get("peak_rss_kb") or 0 for s in steps), default=0),
        "git_processes": int(total("git_processes")), "blobs_read": int(total("blobs_read")),
        "blob_bytes_read": int(total("blob_bytes_read")),
        "home_bytes": steps[-1].get("home_bytes") if steps else None,
        "at_head": last.get("at_head"),
    }
    summary = {"schema": SUMMARY_SCHEMA, "committed": committed,
               "work_only": {"differing_positions": differing, "uncovered_positions": uncovered,
                             "unmatched_positions": extra, "reports": [str(p) for p in args.replay]}}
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
    s.add_argument("--out", required=True, type=Path)
    s.set_defaults(run=summarize)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
