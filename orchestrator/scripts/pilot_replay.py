#!/usr/bin/env python3
"""The derived pilot repository: an upstream first-parent line replayed with an SSDS structure (Phase G 11b; plan
GR44-GR47, SD-334).

SSDS takes a structure only from the in-tree ``.ssds/manifest.toml`` (Manual §1.2), and an upstream repository has
none. This operator tool writes a separate bare repository whose commits are the upstream commits on one
first-parent line, each with a ``.ssds`` directory added at its root. SSDS then observes the pilot repository,
never the upstream one. Three subcommands:

    python orchestrator/scripts/pilot_replay.py build --source <bare repository> --head <commit> \\
        --baseline <commit> --ssds <directory> --pilot <new bare repository> --map <new file>
    python orchestrator/scripts/pilot_replay.py advance --pilot <repository> --map <file> [--to <pilot commit>]
    python orchestrator/scripts/pilot_replay.py verify --source <bare repository> --pilot <repository> --map <file>

``build`` writes one pilot commit for ``--baseline`` and for each later commit on ``--head``'s first-parent line
(GR44). A pilot commit's raw bytes are the upstream commit's raw bytes with three changes only: the ``tree`` line
names the upstream root plus ``.ssds``; the ``parent`` lines become the one previous pilot commit (none at the
baseline); and ``gpgsig``, ``gpgsig-sha256`` and ``mergetag`` headers are removed with their continuation lines.
``refs/heads/pilot`` starts at the baseline's pilot commit; the whole line is kept under ``refs/replay/line``.
The map file (GR45) is JSON lines: a header, then one line per pilot commit naming both identities.

``advance`` moves ``refs/heads/pilot`` one pilot commit forward, or to ``--to``, never backward and never off
``refs/replay/line``, with Git's old-value check. ``verify`` rebuilds from the head and baseline recorded in the map
and compares every identity (GR46). A pilot repository that fails ``verify`` is not observed.

The source is only read (GR5), and every Git command, in the source or the pilot repository, runs with GR41's
environment and command-line values. ``build`` and ``verify`` refuse a source that ``clone_boundary``'s checks
refuse (GR47). Exit status: 0 done, 1 ``verify`` found a difference, 2 refused.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

sys.dont_write_bytecode = True
REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "orchestrator" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from clone_boundary import (ENV, HARDENED, REFUSED_FILES, Refused, check_bare, check_place,  # noqa: E402
                            fingerprint, outside)
from ssds.content import DEFAULT_MANIFEST_PATH, read_tree  # noqa: E402
from ssds.derivation.baseline import baseline_structure  # noqa: E402

TOOL = "ssds-pilot-replay/1"
SCHEMA = "ssds-pilot-map/1"
PILOT_BRANCH = "refs/heads/pilot"
LINE_REF = "refs/replay/line"
FETCH_REF = "refs/replay/fetch"
#: Removed with their continuation lines: they would not verify, and ``mergetag`` refers to the folded side.
DROPPED_HEADERS = (b"gpgsig", b"gpgsig-sha256", b"mergetag")
SIGNATURES = (b"gpgsig", b"gpgsig-sha256")
_OID = re.compile(r"[0-9a-f]{40}")

__all__ = ["REFUSED_FILES", "Refused", "advance", "build", "check_object_format", "main", "pilot_commit_bytes",
           "verify"]


def git(repository: Path, *args: str, data: bytes | None = None, local_fetch: bool = False) -> bytes:
    """One Git command in ``repository`` under GR41's environment and command-line values. ``HARDENED`` allows no
    transport; ``local_fetch`` allows the local one for ``replay``'s single fetch, into a repository this tool has
    just created (``build``'s pilot or ``verify``'s scratch rebuild), and nothing else."""

    allow = ["-c", "protocol.file.allow=always"] if local_fetch else []
    env = {**ENV, "GIT_ALLOW_PROTOCOL": "file"} if local_fetch else ENV
    result = subprocess.run(["git", "-C", str(repository), *HARDENED, *allow, *args],  # noqa: S603 - fixed argv
                            input=data, capture_output=True, check=False, env=env)
    if result.returncode != 0:
        raise Refused(f"git {args[0]} failed in {repository}: {result.stderr.decode('utf-8', 'replace').strip()}")
    return result.stdout


def text(repository: Path, *args: str) -> str:
    return git(repository, *args).decode("ascii").strip()


def full_id(value: str, label: str) -> str:
    if not _OID.fullmatch(value):
        raise Refused(f"{label} must be a full 40-character commit identity, never a ref name: {value!r}")
    return value


# -- the .ssds tree --------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class SsdsFile:
    path: tuple[str, ...]
    executable: bool
    data: bytes


def read_ssds_directory(directory: Path) -> list[SsdsFile]:
    """Regular files and directories only (GR44): a symlink, a special file or an empty directory is refused."""

    if directory.is_symlink() or not directory.is_dir():
        raise Refused(f"--ssds {directory} is not a directory")
    files: list[SsdsFile] = []

    def walk(path: Path, prefix: tuple[str, ...]) -> None:
        names = sorted(os.listdir(path))
        if not names:
            raise Refused(f"empty directory in --ssds: {'/'.join(prefix) or '.'}")
        for name in names:
            child = path / name
            info = child.lstat()
            relative = (*prefix, name)
            if stat.S_ISDIR(info.st_mode):
                walk(child, relative)
            elif stat.S_ISREG(info.st_mode):
                files.append(SsdsFile(relative, bool(info.st_mode & stat.S_IXUSR), child.read_bytes()))
            else:
                kind = "symlink" if stat.S_ISLNK(info.st_mode) else "special file"
                raise Refused(f"{kind} in --ssds: {'/'.join(relative)}")

    walk(directory, ())
    return files


def write_ssds_tree(repository: Path, files: list[SsdsFile]) -> str:
    """The ``.ssds`` tree: blobs written with ``hash-object --no-filters`` from standard input (no path, so no
    attribute or filter applies), mode ``100755`` or ``100644`` from the executable bit, trees with ``mktree``."""

    def tree(prefix: tuple[str, ...]) -> str:
        listing: list[bytes] = []
        children: set[str] = set()
        for item in files:
            if item.path[: len(prefix)] != prefix:
                continue
            rest = item.path[len(prefix):]
            if len(rest) == 1:
                oid = _blob(repository, item.data)
                listing.append(f"{'100755' if item.executable else '100644'} blob {oid}\t{rest[0]}".encode() + b"\0")
            else:
                children.add(rest[0])
        for name in sorted(children):
            listing.append(f"040000 tree {tree((*prefix, name))}\t{name}".encode() + b"\0")
        return git(repository, "mktree", "-z", data=b"".join(listing)).decode("ascii").strip()

    return tree(())


def _blob(repository: Path, data: bytes) -> str:
    return git(repository, "hash-object", "-t", "blob", "-w", "--no-filters", "--stdin", data=data) \
        .decode("ascii").strip()


def read_ssds_tree(repository: Path, tree_id: str) -> list[SsdsFile]:
    """The files of a ``.ssds`` tree already in ``repository`` (``verify`` rebuilds from the pilot's own)."""

    files = []
    for item in git(repository, "ls-tree", "-r", "-z", "--full-tree", tree_id).split(b"\0"):
        if not item:
            continue
        meta, _, path = item.partition(b"\t")
        mode, kind, oid = meta.decode("ascii").split(" ")
        if kind != "blob" or mode not in ("100644", "100755"):
            raise Refused(f"the pilot's .ssds tree holds a {mode} {kind} at {path.decode('utf-8', 'replace')}")
        files.append(SsdsFile(tuple(path.decode("utf-8").split("/")), mode == "100755",
                              git(repository, "cat-file", "blob", oid)))
    return files


# -- one pilot commit --------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Rewritten:
    raw: bytes
    parents: tuple[str, ...]
    signatures: int
    mergetags: int


def pilot_commit_bytes(raw: bytes, tree: str, parent: str | None) -> Rewritten:
    """GR44: ``raw`` with the ``tree`` line replaced, its ``parent`` lines replaced by ``parent`` (none when
    ``None``), and ``gpgsig``, ``gpgsig-sha256`` and ``mergetag`` headers removed with their continuation lines.
    Every other byte is kept, the message included."""

    end = raw.find(b"\n\n")
    if end < 0 and not raw.endswith(b"\n"):
        raise Refused("an upstream commit's header is unterminated; rewriting it would add a byte GR44 does not list")
    header, message = (raw, b"") if end < 0 else (raw[: end + 1], raw[end + 1:])
    lines = header.split(b"\n")[:-1] if header.endswith(b"\n") else header.split(b"\n")
    fields: list[list[bytes]] = []
    for line in lines:
        if line.startswith(b" ") and fields:
            fields[-1].append(line)
        else:
            fields.append([line])
    if not fields or not fields[0][0].startswith(b"tree ") or len(fields[0]) != 1:
        raise Refused("an upstream commit does not begin with its tree line")
    # Git reads the parents only from the lines directly after the tree line; a later ``parent`` key is an ordinary
    # header, kept like any other (11b check, B1).
    rest = fields[1:]
    parents = []
    while rest and rest[0][0].startswith(b"parent "):
        if len(rest[0]) != 1:  # Git would still read the parent; keeping the line would keep the upstream parent
            raise Refused("an upstream commit's parent line has a continuation line")
        parents.append(rest.pop(0)[0][len(b"parent "):].decode("ascii"))
    signatures, mergetags, kept = 0, 0, []
    for field in rest:
        key = field[0].split(b" ", 1)[0]
        if key in DROPPED_HEADERS:
            signatures += key in SIGNATURES
            mergetags += key == b"mergetag"
        else:
            kept.append(field)
    out = [b"tree " + tree.encode("ascii")]
    if parent is not None:
        out.append(b"parent " + parent.encode("ascii"))
    out.extend(line for field in kept for line in field)
    return Rewritten(b"\n".join(out) + b"\n" + message, tuple(parents), signatures, mergetags)


def root_entries(repository: Path, commit: str) -> list[bytes]:
    """``commit``'s root listing, refused when it already holds a ``.ssds`` entry of any type."""

    entries = [item for item in git(repository, "ls-tree", "-z", commit).split(b"\0") if item]
    for item in entries:
        if item.partition(b"\t")[2] == b".ssds":
            raise Refused(f"upstream commit {commit} already has a .ssds entry at its root "
                          f"({item.partition(b' ')[0].decode('ascii')}); the overlay would hide it")
    return entries


# -- the replay ----------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Replay:
    header: dict
    rows: list[dict]


def first_parent_line(repository: Path, head: str, baseline: str) -> list[str]:
    if text(repository, "cat-file", "-t", head) != "commit":
        raise Refused(f"--head {head} is not a commit")
    line = text(repository, "rev-list", "--first-parent", "--reverse", head).split()
    if baseline not in line:
        raise Refused(f"--baseline {baseline} is not on --head {head}'s first-parent line")
    return line[line.index(baseline):]


def replay(work: Path, source: Path, head: str, baseline: str, ssds: list[SsdsFile]) -> Replay:
    """Fetch ``head`` once into ``work`` and write the pilot line there. ``work`` is a new empty bare repository."""

    git(work, "fetch", "--quiet", "--no-tags", "--", str(source.absolute()), f"{head}:{FETCH_REF}", local_fetch=True)
    line = first_parent_line(work, head, baseline)
    ssds_tree = write_ssds_tree(work, ssds)
    overlay = f"040000 tree {ssds_tree}\t.ssds".encode() + b"\0"
    rows, previous = [], None
    merges = signatures = mergetags = 0
    for index, upstream in enumerate(line):
        listing = b"".join(item + b"\0" for item in root_entries(work, upstream))
        tree = git(work, "mktree", "-z", data=listing + overlay).decode("ascii").strip()
        rewritten = pilot_commit_bytes(git(work, "cat-file", "commit", upstream), tree, previous)
        try:
            pilot = git(work, "hash-object", "-t", "commit", "-w", "--stdin", data=rewritten.raw).decode().strip()
        except Refused as why:
            raise Refused(f"Git refuses the pilot commit for upstream {upstream}: {why}") from None
        seen = text(work, "rev-list", "--no-walk", "--parents", pilot).split()[1:]
        if seen != ([previous] if previous else []):  # GR44: exactly the one pilot parent, as Git reads it
            raise Refused(f"the pilot commit for upstream {upstream} has parents {seen}, not the one pilot parent")
        merges += len(rewritten.parents) > 1
        signatures += rewritten.signatures
        mergetags += rewritten.mergetags
        rows.append({"index": index, "pilot": pilot, "upstream": upstream,
                     "upstream_first_parent": rewritten.parents[0] if rewritten.parents else None})
        previous = pilot
    header = {"schema": SCHEMA, "tool": TOOL, "source": str(source.resolve()), "head": head, "baseline": baseline,
              "ssds_tree": ssds_tree, "commits": len(rows), "folded_merges": merges,
              "removed_signatures": signatures, "removed_mergetags": mergetags}
    return Replay(header, rows)


def map_text(result: Replay) -> str:
    return "".join(json.dumps(item, sort_keys=True) + "\n" for item in (result.header, *result.rows))


def read_map(path: Path) -> Replay:
    try:
        items = [json.loads(line) for line in path.read_text().splitlines()]
    except (OSError, ValueError) as why:
        raise Refused(f"{path} is not a pilot map: {why}") from None
    if not items or not isinstance(items[0], dict) or items[0].get("schema") != SCHEMA:
        raise Refused(f"{path} is not a pilot map of schema {SCHEMA}")
    rows = items[1:]
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or row.get("index") != index or not _OID.fullmatch(str(row.get("pilot"))) \
                or not _OID.fullmatch(str(row.get("upstream"))):
            raise Refused(f"{path} line {index + 2} is not a pilot map row")
    if not rows or items[0].get("commits") != len(rows):
        raise Refused(f"{path} does not hold the {items[0].get('commits')} rows its header names")
    return Replay(items[0], rows)


def check_object_format(repository: Path) -> None:
    """Only the ``sha1`` object format is supported. ``rev-parse --show-object-format`` reads no object. The one
    owner of this rule: ``check_source`` and ``pilot_survey`` both call it (11d-i)."""

    form = text(repository, "rev-parse", "--show-object-format")
    if form != "sha1":
        raise Refused(f"the source uses the {form} object format; only sha1 is supported")


def check_source(source: Path) -> None:
    """GR47: ``clone_boundary``'s own refusals, then the object format."""

    check_bare(source)
    fingerprint(source)
    check_object_format(source)


def new_bare(path: Path) -> None:
    git(path, "init", "--quiet", "--bare", "--template=", "--object-format=sha1")
    git(path, "symbolic-ref", "HEAD", PILOT_BRANCH)


# -- subcommands -----------------------------------------------------------------------------------------------------

def build(source: Path, head: str, baseline: str, ssds_dir: Path, pilot: Path, map_path: Path) -> Replay:
    head, baseline = full_id(head, "--head"), full_id(baseline, "--baseline")
    for output, label in ((pilot, "--pilot"), (map_path, "--map")):
        if os.path.lexists(output):
            raise Refused(f"{label} {output} exists; build never reuses or overwrites an output")
        outside(source, output)
    check_source(source)
    check_place(pilot)  # every later step refuses a pilot with a repository above it (revision 81)
    ssds = read_ssds_directory(ssds_dir)
    pilot.mkdir()  # exclusive: a concurrent build fails here
    wrote_map = False
    try:
        new_bare(pilot)
        result = replay(pilot, source, head, baseline, ssds)
        problems = precheck(pilot, result.rows[0]["pilot"])
        if problems:
            raise Refused("the .ssds structure fails the genesis pre-check: " + "; ".join(problems))
        git(pilot, "update-ref", LINE_REF, result.rows[-1]["pilot"], "0" * 40)
        git(pilot, "update-ref", PILOT_BRANCH, result.rows[0]["pilot"], "0" * 40)
        git(pilot, "update-ref", "-d", FETCH_REF)
        fetch_head = pilot / "FETCH_HEAD"
        if fetch_head.exists():
            fetch_head.unlink()
        git(pilot, "reflog", "expire", "--expire=now", "--all")
        git(pilot, "gc", "--quiet", "--prune=now")
        with map_path.open("x") as handle:  # never overwrite, atomically
            wrote_map = True
            handle.write(map_text(result))
    except BaseException:
        shutil.rmtree(pilot, ignore_errors=True)
        if wrote_map:
            map_path.unlink(missing_ok=True)  # only a map this build created
        raise
    return result


def precheck(pilot: Path, baseline_pilot: str) -> list[str]:
    """GR47: the manifest parses and the reserved leaves are right, through ``baseline_structure``. A pre-check
    only: genesis remains the owner of these refusals and of the policy, PEM root and secret checks."""

    found = baseline_structure(read_tree(pilot, baseline_pilot), DEFAULT_MANIFEST_PATH)
    return list(found.problems) if found.problems or found.structure is None else []


def line_of(pilot: Path) -> list[str]:
    return text(pilot, "rev-list", "--first-parent", "--reverse", LINE_REF).split()


def advance(pilot: Path, map_path: Path, to: str | None = None) -> dict:
    check_bare(pilot)
    recorded = read_map(map_path)
    line = line_of(pilot)
    if [row["pilot"] for row in recorded.rows] != line:
        raise Refused(f"{map_path} does not name exactly {LINE_REF}'s first-parent line")
    current = text(pilot, "rev-parse", "--verify", "--quiet", PILOT_BRANCH)
    if current not in line:
        raise Refused(f"{PILOT_BRANCH} at {current} is off {LINE_REF}")
    here = line.index(current)
    if to is None:
        if here + 1 == len(line):
            raise Refused(f"{PILOT_BRANCH} is already at the last pilot commit")
        target = line[here + 1]
    else:
        target = full_id(to, "--to")
        if target not in line:
            raise Refused(f"--to {target} is not on {LINE_REF}")
        if line.index(target) <= here:
            raise Refused(f"--to {target} is not ahead of {PILOT_BRANCH}; it never moves backward or stays")
    git(pilot, "update-ref", "--no-deref", PILOT_BRANCH, target, current)  # Git's old-value check
    row = recorded.rows[line.index(target)]
    return {"from": current, "pilot": target, "upstream": row["upstream"], "index": row["index"]}


def verify(source: Path, pilot: Path, map_path: Path) -> list[str]:
    """GR46: the differences between the pilot repository and map and a rebuild from the recorded head and
    baseline. Empty means verified."""

    check_source(source)
    check_bare(pilot)
    recorded = read_map(map_path)
    head = full_id(str(recorded.header.get("head")), "the map's head")
    baseline = full_id(str(recorded.header.get("baseline")), "the map's baseline")
    ssds = read_ssds_tree(pilot, full_id(str(recorded.header.get("ssds_tree")), "the map's .ssds tree"))
    with tempfile.TemporaryDirectory(prefix="pilot-verify-") as scratch:
        work = Path(scratch) / "rebuild.git"
        outside(source, work)
        work.mkdir()
        new_bare(work)
        rebuilt = replay(work, source, head, baseline, ssds)
    found = []
    if map_path.read_text() != map_text(rebuilt):  # the file's own text, so a reformatted map differs too
        found.append("the map differs from the rebuild")
    line, expected = line_of(pilot), [row["pilot"] for row in rebuilt.rows]
    if line != expected:
        found.append(f"{LINE_REF} differs from the rebuilt line (tip {line[-1] if line else None}, rebuilt "
                     f"{expected[-1]})")
    current = text(pilot, "rev-parse", "--verify", "--quiet", PILOT_BRANCH)
    if current not in expected:
        found.append(f"{PILOT_BRANCH} at {current} is off the rebuilt line")
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("build")
    for name in ("--source", "--ssds", "--pilot", "--map"):
        make.add_argument(name, required=True, type=Path)
    make.add_argument("--head", required=True)
    make.add_argument("--baseline", required=True)
    move = sub.add_parser("advance")
    move.add_argument("--pilot", required=True, type=Path)
    move.add_argument("--map", required=True, type=Path)
    move.add_argument("--to")
    check = sub.add_parser("verify")
    for name in ("--source", "--pilot", "--map"):
        check.add_argument(name, required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            result = build(args.source, args.head, args.baseline, args.ssds, args.pilot, args.map)
            print(json.dumps({**result.header, "first": result.rows[0], "last": result.rows[-1]}, sort_keys=True))
            return 0
        if args.command == "advance":
            print(json.dumps(advance(args.pilot, args.map, args.to), sort_keys=True))
            return 0
        found = verify(args.source, args.pilot, args.map)
    except (Refused, OSError, ValueError) as why:
        print(f"refused: {why}", file=sys.stderr)
        return 2
    for line in found:
        print(line)
    print("verified" if not found else f"{len(found)} difference(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
