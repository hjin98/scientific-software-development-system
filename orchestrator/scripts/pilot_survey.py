#!/usr/bin/env python3
"""A read-only survey of a bare copy before the pilot is chosen (Phase G 11d-i; plan GR51-GR53, SD-331 to SD-334).

    python orchestrator/scripts/pilot_survey.py preflight --source <bare copy>
    python orchestrator/scripts/pilot_survey.py survey --source <bare copy> --out <new file> \\
        [--head <commit> [--at <commit> ...]]

``preflight`` runs steps 2 and 3's first check below and writes nothing; 11d-ii runs it before ``clone_boundary``'s
first snapshot of the copy, which has no such check (F-G11D-1, revision 78).

The survey answers what 11e needs from the copy without reading any file's content: its refs, the head commit's
first-parent line, which commits on it carry a root ``.ssds`` entry, and the shape of the tree at each ``--at``
candidate baseline. In this order:

1. ``--out`` must not exist and must lie outside the source and outside every Git working tree or repository.
2. The source must lie outside every Git working tree or repository (so Git cannot climb from it to one), then
   ``clone_boundary``'s ``check_bare`` and ``fingerprint``; all three read only the filesystem (GR47).
3. Git's own repository must be the source (``rev-parse --absolute-git-dir``, reading no object); then the
   partial-clone signs (GR51), before any Git command that reads an object: the configuration key names
   ``extensions.partialclone``, ``remote.<name>.promisor`` and ``remote.<name>.partialclonefilter``, and any
   ``objects/pack/*.promisor`` file. With any sign the report holds the signs alone and the tool exits 3.
4. The object format (``pilot_replay.check_object_format``; ``sha1`` only), then every ref's name, object and type.

With ``--head`` (a full commit identity): the first-parent line from the root, each commit's parent count and
whether it carries ``gpgsig``, ``gpgsig-sha256`` or ``mergetag`` headers or a root ``.ssds`` entry, and the number of
objects reachable from head. With ``--at`` (full identities on that line): root entries, whether a root
``.gitattributes`` exists, per top-level region the files, bytes and a count by extension class, the ten largest
blobs, the walk of that tree alone, and the replay steps from it to head with the merges folded and the signatures
removed along them. Wall times per phase (GR52).

Blobs are read only by name, mode and size, and commits only through ``cat-file --batch`` given commit identities;
a commit's message, author and committer are never written to the report. Every Git command runs under GR41's
environment through ``pilot_replay.git``. The report is created exclusively after every read succeeded. Exit status:
0 done, 2 refused (no report; ``preflight``: refused), 3 stopped on a partial copy (the report holds the signs alone).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from clone_boundary import check_bare, fingerprint, outside  # noqa: E402
from pilot_replay import Refused, check_object_format, full_id, git, text  # noqa: E402

SCHEMA = "ssds-pilot-survey/1"
TOOL = "ssds-pilot-survey/1"
STOPPED = 3
LARGEST = 10
#: GR51's classes, by extension only. They inform SD-122's criteria and the regions; they decide nothing.
CLASSES = {
    "python": (".py", ".pyx", ".pyi"),
    "notebook": (".ipynb",),
    "data_or_binary": (".npy", ".npz", ".h5", ".hdf5", ".nc", ".pkl", ".pickle", ".joblib", ".parquet", ".feather",
                       ".mat", ".fits", ".zip", ".gz", ".tar"),
    "image_or_document": (".png", ".jpg", ".jpeg", ".gif", ".svg", ".pdf"),
}
CLASS_NAMES = (*CLASSES, "other")
_BY_EXTENSION = {extension.encode(): name for name, extensions in CLASSES.items() for extension in extensions}
SIGNED = (b"gpgsig", b"gpgsig-sha256")


class Stopped(Exception):
    """The copy carries partial-clone signs: no object is read (GR51)."""

    def __init__(self, signs: list) -> None:
        super().__init__("partial clone")
        self.signs = signs


def name(raw: bytes) -> str | dict:
    """A path or ref name as text when it is UTF-8, otherwise its bytes in hexadecimal (GR51)."""

    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"hex": raw.hex()}


def classify(path: bytes) -> str:
    return _BY_EXTENSION.get(os.path.splitext(path.rsplit(b"/", 1)[-1])[1].lower(), "other")


# -- 1. the output -------------------------------------------------------------------------------------------------------

def check_out(source: Path, out: Path) -> None:
    if os.path.lexists(out):
        raise Refused(f"--out {out} exists; the survey never overwrites a file")
    outside(source, out)
    parent = out.parent.resolve()
    if not parent.is_dir():
        raise Refused(f"--out's directory {out.parent} does not exist")
    for directory in (parent, *parent.parents):
        if repository_at(directory):
            raise Refused(f"--out {out} lies inside the Git repository or working tree {directory}")


def repository_at(directory: Path) -> bool:
    """Whether Git could take ``directory`` as a repository or a working tree's top, read without Git and erring
    toward yes: a ``.git`` file or symlink (a gitfile names a repository elsewhere), a ``.git`` directory holding a
    ``HEAD`` entry, or a ``HEAD`` entry (a dangling symlink included) with ``objects`` or ``commondir`` beside it (a
    bare repository). A ``.git`` directory without ``HEAD`` is not a repository to Git, and is not refused."""

    marker = directory / ".git"
    if marker.is_symlink() or marker.is_file() or os.path.lexists(marker / "HEAD"):
        return True
    return os.path.lexists(directory / "HEAD") and any(os.path.lexists(directory / entry)
                                                         for entry in ("objects", "commondir"))


def check_source_place(source: Path) -> None:
    """No directory above the source is a repository or a working tree's top, so Git, refusing the source, cannot
    climb to one and answer for it (F-G11D-1, revision 78). Read without Git."""

    for directory in source.resolve().parents:
        if repository_at(directory):
            raise Refused(f"the source {source} lies inside the Git repository or working tree {directory}")


# -- 3. Git's own repository, then the partial-clone signs -------------------------------------------------------------

def check_discovery(source: Path) -> None:
    """Git must take the source itself as the repository. ``check_bare`` reads only the filesystem, and Git, finding
    no valid repository there (an invalid ``HEAD``, say), climbs to an enclosing one and would answer for it. Reads
    no object (11d-i build, F-G11D-1)."""

    found = Path(os.fsdecode(git(source, "rev-parse", "--absolute-git-dir").rstrip(b"\n")))
    if found.resolve() != source.resolve():
        raise Refused(f"Git takes {found}, not the source {source}, as the repository")


# -- the partial-clone signs ---------------------------------------------------------------------------------------------

def partial_clone_signs(source: Path) -> list:
    """GR51: key names only, from the source's configuration under GR41's environment (no scope option, so
    ``config.worktree`` is listed too; GR41 leaves no user or system file), and the ``.promisor``
    files of its pack directory, a filesystem listing. Called after ``check_bare`` and ``fingerprint``."""

    signs: list = []
    for entry in git(source, "config", "--includes", "--null", "--list").split(b"\0"):
        if not entry:
            continue
        key = entry.split(b"\n", 1)[0]
        section, _, rest = key.partition(b".")
        subsection, _, variable = rest.rpartition(b".")
        section, variable = section.lower(), variable.lower()
        extension = section == b"extensions" and not subsection and variable == b"partialclone"
        remote = section == b"remote" and bool(subsection) and variable in (b"promisor", b"partialclonefilter")
        if extension or remote:
            signs.append({"config": name(key)})
    pack = source / "objects" / "pack"
    if pack.is_dir():
        for item in sorted(os.listdir(os.fsencode(pack))):
            if item.endswith(b".promisor"):
                signs.append({"file": name(b"objects/pack/" + item)})
    return signs


# -- 4. refs, the line, the trees --------------------------------------------------------------------------------------

def refs(source: Path) -> list[dict]:
    listing = git(source, "for-each-ref", "--format=%(refname)%00%(objectname)%00%(objecttype)")
    found = []
    for line in listing.split(b"\n"):
        if line:
            ref, oid, kind = line.split(b"\0")
            found.append({"name": name(ref), "object": oid.decode("ascii"), "type": kind.decode("ascii")})
    return found


def commit_headers(source: Path, commits: list[str]) -> list[dict]:
    """Each commit's parent count (the ``parent`` lines directly after its tree line, as Git reads them) and its
    signature and ``mergetag`` header counts. The commit is read whole; only these counts leave this function."""

    out = git(source, "cat-file", "--batch", data="".join(c + "\n" for c in commits).encode("ascii"))
    found, at = [], 0
    for commit in commits:
        end = out.index(b"\n", at)
        answer = out[at:end].split(b" ")
        if len(answer) != 3 or answer[0].decode("ascii") != commit or answer[1] != b"commit":
            raise Refused(f"cat-file --batch answered {out[at:end].decode('ascii', 'replace')!r} for {commit}")
        size = int(answer[2])
        raw = out[end + 1: end + 1 + size]
        at = end + 1 + size + 1
        header = raw.split(b"\n\n", 1)[0]
        keys = [line.split(b" ", 1)[0] for line in header.split(b"\n") if line and not line.startswith(b" ")]
        if not keys or keys[0] != b"tree":
            raise Refused(f"commit {commit} does not begin with its tree line")
        parents = 0
        while parents + 1 < len(keys) and keys[parents + 1] == b"parent":
            parents += 1
        rest = keys[1 + parents:]
        found.append({"parents": parents, "gpgsig": b"gpgsig" in rest, "gpgsig_sha256": b"gpgsig-sha256" in rest,
                      "mergetag": b"mergetag" in rest, "signatures": sum(key in SIGNED for key in rest),
                      "mergetags": rest.count(b"mergetag")})
    if at != len(out):
        raise Refused("cat-file --batch answered more than it was asked")
    return found


def root_listing(source: Path, commit: str) -> list[tuple[bytes, str, str]]:
    entries = []
    for item in git(source, "ls-tree", "-z", commit).split(b"\0"):
        if item:
            meta, _, path = item.partition(b"\t")
            mode, kind, _ = meta.decode("ascii").split(" ")
            entries.append((path, mode, kind))
    return entries


def line_of(source: Path, head: str, timings: dict) -> dict:
    if text(source, "cat-file", "-t", head) != "commit":
        raise Refused(f"--head {head} is not a commit")
    started = time.monotonic()
    line = text(source, "rev-list", "--first-parent", "--reverse", head).split()
    headers = commit_headers(source, line)
    commits = []
    for index, (commit, header) in enumerate(zip(line, headers)):
        ssds = any(path == b".ssds" for path, _, _ in root_listing(source, commit))
        commits.append({"index": index, "commit": commit, "parents": header["parents"], "gpgsig": header["gpgsig"],
                        "gpgsig_sha256": header["gpgsig_sha256"], "mergetag": header["mergetag"], "root_ssds": ssds,
                        "_signatures": header["signatures"], "_mergetags": header["mergetags"]})
    timings["line"] = time.monotonic() - started
    started = time.monotonic()
    objects = int(text(source, "rev-list", "--objects", "--count", head))
    timings["objects_walk"] = time.monotonic() - started
    carrying = [c["commit"] for c in commits if c["root_ssds"]]
    return {"commit": head, "length": len(commits), "commits": commits, "objects": objects,
            "last_root_ssds": carrying[-1] if carrying else None}


def at_commit(source: Path, commit: str, line: dict, timings: dict) -> dict:
    index = next((c["index"] for c in line["commits"] if c["commit"] == commit), None)
    if index is None:
        raise Refused(f"--at {commit} is not on --head {line['commit']}'s first-parent line")
    root = root_listing(source, commit)
    started = time.monotonic()
    tree_objects = int(text(source, "rev-list", "--objects", "--no-walk", "--count", commit))
    walk = time.monotonic() - started
    started = time.monotonic()
    regions: dict[bytes, dict] = {}
    blobs: list[tuple[int, bytes]] = []
    for item in git(source, "ls-tree", "-r", "-l", "-z", commit).split(b"\0"):
        if not item:
            continue
        meta, _, path = item.partition(b"\t")
        mode, kind, _, size = meta.decode("ascii").split()
        region = regions.setdefault(path.split(b"/", 1)[0] if b"/" in path else b"/",
                                    {"files": 0, "bytes": 0, "gitlinks": 0, "classes": dict.fromkeys(CLASS_NAMES, 0)})
        if kind == "commit":
            region["gitlinks"] += 1
            continue
        if kind != "blob" or not size.isdigit():
            raise Refused(f"ls-tree reports {kind} {size!r} for {name(path)!r} at {commit}; the copy is incomplete")
        region["files"] += 1
        region["bytes"] += int(size)
        region["classes"][classify(path)] += 1
        blobs.append((int(size), path))
    timings.setdefault("at", {})[commit] = {"tree_walk": walk, "listing": time.monotonic() - started}
    later = line["commits"][index:]
    return {
        "commit": commit, "index": index,
        "root_entries": [{"name": name(path), "mode": mode, "type": kind} for path, mode, kind in root],
        "gitattributes": any(path == b".gitattributes" for path, _, _ in root),
        "regions": [{"region": name(key), **value} for key, value in sorted(regions.items())],
        "largest_blobs": [{"path": name(path), "size": size}
                          for size, path in sorted(blobs, key=lambda b: (-b[0], b[1]))[:LARGEST]],
        "tree_objects": tree_objects, "tree_bytes": sum(size for size, _ in blobs),
        "pilot_commits": len(later), "steps": len(later) - 1,
        "folded_merges": sum(c["parents"] > 1 for c in later),
        "removed_signatures": sum(c["_signatures"] for c in later),
        "removed_mergetags": sum(c["_mergetags"] for c in later),
    }


# -- the survey ----------------------------------------------------------------------------------------------------------

def survey(source: Path, out: Path, head: str | None, at: list[str]) -> dict:
    if at and head is None:
        raise Refused("--at needs --head")
    head = full_id(head, "--head") if head is not None else None
    at = [full_id(commit, "--at") for commit in at]
    check_out(source, out)
    check_source_place(source)
    timings: dict = {}
    started = time.monotonic()
    check_bare(source)
    timings["check_bare"] = time.monotonic() - started
    started = time.monotonic()
    files = fingerprint(source)
    timings["fingerprint"] = time.monotonic() - started
    check_discovery(source)
    signs = partial_clone_signs(source)
    if signs:
        raise Stopped(signs)
    check_object_format(source)
    started = time.monotonic()
    report: dict = {"schema": SCHEMA, "tool": TOOL, "object_format": "sha1", "partial_clone_signs": [],
                    "filesystem": {"files": sum(e["type"] == "file" for e in files.values()),
                                   "bytes": sum(e.get("size", 0) for e in files.values())},
                    "refs": refs(source)}
    timings["refs"] = time.monotonic() - started
    if head is not None:
        line = line_of(source, head, timings)
        report["at"] = [at_commit(source, commit, line, timings) for commit in at]
        for commit in line["commits"]:
            del commit["_signatures"], commit["_mergetags"]
        report["head"] = line
    report["wall_seconds"] = timings
    return report


def write(out: Path, report: dict) -> None:
    data = json.dumps(report, indent=1, sort_keys=True) + "\n"
    try:
        handle = out.open("x")  # exclusive: never overwrite, and a concurrent run fails here
    except FileExistsError:
        raise Refused(f"--out {out} exists; the survey never overwrites a file") from None
    try:
        with handle:
            handle.write(data)
    except BaseException:
        out.unlink()  # this run created it: a partial report is never left
        raise


def preflight(source: Path) -> None:
    check_source_place(source)
    check_bare(source)
    fingerprint(source)
    check_discovery(source)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    first = sub.add_parser("preflight")
    first.add_argument("--source", required=True, type=Path)
    run = sub.add_parser("survey")
    run.add_argument("--source", required=True, type=Path)
    run.add_argument("--out", required=True, type=Path)
    run.add_argument("--head")
    run.add_argument("--at", action="append", default=[])
    args = parser.parse_args(argv)
    if args.command == "preflight":
        try:
            preflight(args.source)
        except (Refused, OSError, ValueError) as why:
            print(f"refused: {why}", file=sys.stderr)
            return 2
        print("preflight: passed")
        return 0
    try:
        try:
            report = survey(args.source, args.out, args.head, args.at)
        except Stopped as stop:
            write(args.out, {"schema": SCHEMA, "stop": "partial clone", "partial_clone_signs": stop.signs})
            print(f"stopped: the copy carries partial-clone signs; see {args.out}", file=sys.stderr)
            return STOPPED
        write(args.out, report)
    except (Refused, OSError, ValueError) as why:
        print(f"refused: {why}", file=sys.stderr)
        return 2
    print(f"surveyed: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
