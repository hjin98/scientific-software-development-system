#!/usr/bin/env python3
"""An external clone's side of the shadow boundary (Phase G step 11a; plan GR11, GR42).

An external pilot repository is untrusted input (GR5). The operator makes it as a bare clone, and SSDS never
writes it. Around every SSDS command of a pilot window, the operator takes a snapshot before the command and
compares after it:

    python orchestrator/scripts/clone_boundary.py snapshot --repository <bare clone> --out <file outside it>
    <the SSDS command>
    python orchestrator/scripts/clone_boundary.py compare --repository <bare clone> --before <file>

A snapshot records the clone's resolved path, the mode of its top directory, and every entry below it, read
without Git: its path, type, mode, size, modification time and SHA-256. That covers refs, packed refs, objects,
config, hooks, ``info/`` and ``HEAD``, and also a write that keeps a file's bytes. Two listings are added, read through SSDS's hardened Git environment (GR41): every ref with its
target, and every object identity. A hostile repository configuration therefore cannot change what is read.

Refused with exit 2: a repository that is not bare (including the ``.git`` directory of a working tree); a clone
with a Git repository or working tree above it, since Git, refusing an invalid clone, climbs to it and answers for
it (F-G11D-1, read without Git); and a clone whose reads could come from
outside it or whose history could be rewritten. That means an ``objects/info/alternates``,
``objects/info/http-alternates``, ``commondir``, ``info/grafts`` or ``shallow`` file, any symlink, or any special
file. These are refused again at compare time. A missing, unreadable or malformed snapshot, or an unreadable
entry, is also exit 2. ``compare`` exits 1 on a difference and 0 when equal. A write reverted between snapshots cannot be seen by
this sensor. Access times are not compared. The operator's own replay ref move falls outside the brackets.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

#: GR41's environment: no user or system configuration, no hooks, no replace objects, grafts or shallow file.
_ABSENT = os.path.join(os.devnull, "absent")
ENV = {
    **{name: value for name, value in os.environ.items() if name in ("PATH", "SYSTEMROOT")},
    "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": _ABSENT, "GIT_SHALLOW_FILE": _ABSENT,
    "GIT_OPTIONAL_LOCKS": "0",
}
#: GR41's command-line values, the same as ``ssds.content.git``'s: no transport, so a partial-clone configuration
#: cannot start a lazy fetch that runs a program.
HARDENED = ["-c", "core.useReplaceRefs=false", "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=",
            "-c", "core.commitGraph=false", "-c", "protocol.allow=never"]

#: Present in the clone, any of these makes a read come from elsewhere or rewrites the history it answers with.
REFUSED_FILES = ("objects/info/alternates", "objects/info/http-alternates", "commondir", "info/grafts", "shallow")


class Refused(Exception):
    """The clone cannot be bracketed soundly."""


def git(repository: Path, *args: str) -> bytes:
    result = subprocess.run(["git", "-C", str(repository), *HARDENED, *args],  # noqa: S603 - fixed argv
                            capture_output=True, check=False, env=ENV)
    if result.returncode != 0:
        raise Refused(f"git {args[0]} failed: {result.stderr.decode('utf-8', 'replace').strip()}")
    return result.stdout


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


def check_place(repository: Path) -> None:
    """No directory above the clone, on its resolved path, is a repository or a working tree's top. Git, finding no
    valid repository in the clone (an invalid ``HEAD``, say), climbs and would answer for such a directory: its
    configuration, refs and objects (F-G11D-1). With none above, Git has nothing to climb to."""

    for directory in repository.resolve().parents:
        if repository_at(directory):
            raise Refused(f"{repository} lies inside the Git repository or working tree {directory}")


def check_bare(repository: Path) -> None:
    """A bare clone holds ``HEAD``, ``objects`` and ``refs`` at its top and has no ``.git`` entry, and has no
    repository above it. This is read from the filesystem, not from the clone's own ``core.bare``, which the clone
    could falsify."""

    if not repository.is_dir() or repository.is_symlink():
        raise Refused(f"{repository} is not a directory")
    check_place(repository)
    if (repository / ".git").exists() or (repository / ".git").is_symlink():
        raise Refused(f"{repository} is not a bare repository (it has a .git entry)")
    if os.path.lexists(repository / "index") or repository.name == ".git":
        raise Refused(f"{repository} is a working tree's Git directory, not a bare repository")
    for name in ("HEAD", "objects", "refs"):
        if not (repository / name).exists():
            raise Refused(f"{repository} is not a bare repository (no {name})")
    for name in REFUSED_FILES:
        if os.path.lexists(repository / name):
            raise Refused(f"{name} present: reads could come from outside the clone or its history be rewritten")


def fingerprint(root: Path) -> dict[str, dict]:
    """Every entry under ``root``, read without Git. Symlinks and special files are refused, since a link could
    lead a read outside the clone."""

    entries: dict[str, dict] = {".": {"type": "dir", "mode": stat.S_IMODE(root.lstat().st_mode)}}
    for directory, names, files in os.walk(root, followlinks=False):
        for name in sorted(names + files):
            path = Path(directory) / name
            relative = path.relative_to(root).as_posix()
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                raise Refused(f"symlink in the clone: {relative} -> {os.readlink(path)}")
            if stat.S_ISDIR(info.st_mode):
                entries[relative] = {"type": "dir", "mode": stat.S_IMODE(info.st_mode)}
            elif stat.S_ISREG(info.st_mode):
                digest = hashlib.sha256()
                with path.open("rb") as handle:
                    for block in iter(lambda: handle.read(1 << 20), b""):
                        digest.update(block)
                entries[relative] = {"type": "file", "mode": stat.S_IMODE(info.st_mode), "size": info.st_size,
                                     "mtime_ns": info.st_mtime_ns, "sha256": digest.hexdigest()}
            else:
                raise Refused(f"special file in the clone: {relative}")
    return entries


def snapshot(repository: Path) -> dict:
    check_bare(repository)
    files = fingerprint(repository)
    refs = git(repository, "for-each-ref", "--format=%(refname) %(objectname) %(symref)").decode("utf-8", "replace")
    objects = git(repository, "cat-file", "--batch-all-objects", "--batch-check=%(objectname)").decode("ascii")
    head = (repository / "HEAD").read_bytes().decode("utf-8", "replace")
    return {"schema": "ssds-clone-boundary/2", "repository": str(repository.resolve()), "head": head, "refs": refs.splitlines(),
            "objects": hashlib.sha256(objects.encode("ascii")).hexdigest(), "object_count": len(objects.split()),
            "files": files}


def differences(before: dict, after: dict) -> list[str]:
    found = []
    for key in ("schema", "repository", "head", "refs", "objects", "object_count"):
        if before.get(key) != after.get(key):
            found.append(f"{key} changed")
    old, new = before.get("files", {}), after.get("files", {})
    for path in sorted(set(old) | set(new)):
        if old.get(path) != new.get(path):
            state = "added" if path not in old else "removed" if path not in new else "changed"
            found.append(f"file {state}: {path}")
    return found


def outside(repository: Path, path: Path) -> None:
    resolved, root = path.resolve(), repository.resolve()
    if resolved == root or root in resolved.parents:
        raise Refused(f"{path} lies inside the clone")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    take = sub.add_parser("snapshot")
    take.add_argument("--repository", required=True, type=Path)
    take.add_argument("--out", required=True, type=Path)
    check = sub.add_parser("compare")
    check.add_argument("--repository", required=True, type=Path)
    check.add_argument("--before", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "snapshot":
            outside(args.repository, args.out)
            text = json.dumps(snapshot(args.repository), indent=1, sort_keys=True) + "\n"
            try:
                with args.out.open("x") as handle:  # never overwrite, atomically
                    handle.write(text)
            except FileExistsError:
                raise Refused(f"{args.out} exists; a snapshot is never overwritten") from None
            return 0
        before = json.loads(args.before.read_text())
        files = before.get("files") if isinstance(before, dict) else None
        if (before.get("schema") if isinstance(before, dict) else None) != "ssds-clone-boundary/2" \
                or not isinstance(files, dict) or not all(isinstance(entry, dict) for entry in files.values()):
            raise Refused(f"{args.before} is not a clone-boundary snapshot of this schema")
        found = differences(before, snapshot(args.repository))
    except (Refused, OSError, ValueError) as why:
        print(f"refused: {why}", file=sys.stderr)
        return 2
    for line in found:
        print(line)
    print("unchanged" if not found else f"{len(found)} difference(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
