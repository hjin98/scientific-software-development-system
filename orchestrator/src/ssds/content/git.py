"""Read a commit's tree from a Git repository, exactly as Git stores it (Manual §1.5).

Only object identities are accepted, never ref names, so nothing read through
the Content Model depends on where a live ref points. The one exception is
:func:`branch_head`, the composition root's observed-ref read (SD-64 Q-F2 (i);
Phase F reading F120): it returns a commit identity, and everything after reads
by identity. Reading uses ``ls-tree``
and ``cat-file --batch``, which apply no attribute, filter or line-ending
conversion.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from .tree import Entry, Tree

_OBJECT_ID = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


class GitReadError(RuntimeError):
    """The repository could not supply the requested objects."""


def _environment() -> dict[str, str]:
    """Every reader's environment (Phase G GR41). It carries no user or system configuration: ``HOME`` is dropped
    and ``GIT_CONFIG_GLOBAL`` is the null device, so a hostile user-level configuration runs nothing.
    ``GIT_NO_REPLACE_OBJECTS`` keeps a ``refs/replace`` entry from changing what is read: a tree, a commit's
    parents or the graph (gate-lift plan §4.6, R43; the integration design's D8). ``GIT_GRAFT_FILE`` and
    ``GIT_SHALLOW_FILE`` name a path that cannot exist, so a repository's ``info/grafts`` or ``shallow`` file
    cannot rewrite the graph either (F-G11-2). A genuinely shallow repository then lacks parents its commits name:
    Git reports the unreadable parent, and ``ancestry`` answers unknown (revision 61's re-check, R-B2)."""

    keep = {name: value for name, value in os.environ.items() if name in ("PATH", "SYSTEMROOT")}
    return {**keep, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": _ABSENT,
            "GIT_SHALLOW_FILE": _ABSENT}


#: A path that cannot exist: the null device is not a directory, so nothing lies below it.
_ABSENT = os.path.join(os.devnull, "absent")

#: Before every subcommand (Phase G GR41). A repository-local ``core.useReplaceRefs=true`` re-enables replace
#: objects over ``GIT_NO_REPLACE_OBJECTS`` on Git before 2.42, and a command-line value wins over the repository's
#: (L4a check B1). No hook runs. ``core.fsmonitor`` is the empty value, never ``false``: Git before 2.36 reads that
#: as the name of a program to run. A commit-graph file is not read, so a forged one cannot change an ancestry
#: answer. No transport is allowed: a repository configured as a partial clone (``extensions.partialClone`` and a
#: promisor remote) would otherwise start a lazy fetch on a missing object, running the remote's configured
#: ``uploadpack`` command (11b check, SC; GR41). A missing object then fails the read, which is already unknown.
_NO_REPLACE = ["-c", "core.useReplaceRefs=false", "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=",
               "-c", "core.commitGraph=false", "-c", "protocol.allow=never"]


def _git(repo: Path, args: list[str], data: bytes | None = None) -> bytes:
    result = subprocess.run(  # noqa: S603 - fixed argv
        ["git", "-C", str(repo), *_NO_REPLACE, *args],
        input=data,
        capture_output=True,
        check=False,
        env=_environment(),
    )
    if result.returncode != 0:
        raise GitReadError(result.stderr.decode("utf-8", "replace").strip())
    return result.stdout


_COMMIT = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")


def ancestry(repo: Path):
    """``is_ancestor(a, b)`` over ``repo``'s commit graph: whether commit ``a`` is ``b`` or reachable from it. The
    composition root supplies it over the ledger repository, which keeps every observed commit reachable (§8.6;
    Phase F step 6d). A commit the repository lacks reaches nothing."""

    def is_ancestor(a: str, b: str) -> bool | None:
        """True or False, or ``None`` when the graph cannot say (a missing object, a corrupt repository): an
        unreadable graph is unknown, never "not an ancestor" (review 0ab46e4 N4)."""

        if not (_COMMIT.fullmatch(a) and _COMMIT.fullmatch(b)):
            return False  # validated before any Git call (Manual §25.4)
        result = subprocess.run(  # noqa: S603 - fixed argv
            ["git", "-C", str(repo), *_NO_REPLACE, "merge-base", "--is-ancestor", a, b],
            capture_output=True, check=False, env=_environment())
        if result.returncode == 1 and result.stderr.strip():
            return None  # Git could not read part of the graph (a missing parent, a shallow boundary): unknown
        return {0: True, 1: False}.get(result.returncode)

    return is_ancestor


_BRANCH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/-]*")


def branch_head(repo: Path, name: str) -> str | None:
    """The commit branch ``name`` of ``repo`` points at, or ``None`` when ``name`` is no branch name or no branch
    there (git's ref rules, narrowed: no leading dash or dot, no ``..``, ``//``, trailing ``/`` or ``.lock``)."""

    if not _BRANCH.fullmatch(name) or ".." in name or "//" in name or name.endswith(("/", ".lock")):
        return None
    result = subprocess.run(  # noqa: S603 - fixed argv; the name is validated above
        ["git", "-C", str(repo), *_NO_REPLACE, "rev-parse", "--verify", "--quiet", f"refs/heads/{name}^{{commit}}"],
        capture_output=True, check=False, env=_environment())
    head = result.stdout.decode("ascii", "replace").strip()
    return head if result.returncode == 0 and _COMMIT.fullmatch(head) else None


def commit_parents(repo: Path):
    """``parents(commit)`` over ``repo``: the parent identities of ``commit``, in order, or ``None`` when the
    repository cannot say (a missing object, not a commit, a corrupt repository). The composition root supplies it
    over the repository the ledger names, beside ``read_tree``, for ``REF_REBASE_IDENTITY``'s filter and the entry's
    readback (gate-lift plan §4.6, L4a; the integration design I5): an unreadable answer makes those compute the
    spec, never decide."""

    def parents(commit: str) -> tuple[str, ...] | None:
        if not isinstance(commit, str) or not _OBJECT_ID.fullmatch(commit):
            return None  # validated before any Git call (Manual §25.4)
        result = subprocess.run(  # noqa: S603 - fixed argv; the identity is validated above
            ["git", "-C", str(repo), *_NO_REPLACE, "cat-file", "--batch"], input=(commit + "\n").encode("ascii"),
            capture_output=True, check=False, env=_environment())
        if result.returncode != 0:
            return None
        header, _, rest = result.stdout.partition(b"\n")
        fields = header.decode("ascii", "replace").split(" ")
        if len(fields) != 3 or fields[0] != commit or fields[1] != "commit" or not fields[2].isdigit():
            return None  # missing, or another type: a tag is not peeled
        body = rest[: int(fields[2])]
        lines = body.split(b"\n")
        if not lines or not lines[0].startswith(b"tree "):
            return None
        found = []
        for line in lines[1:]:  # the parents follow the tree line directly, as Git reads them
            if not line.startswith(b"parent "):
                break
            oid = line[7:].decode("ascii", "replace")
            if not _OBJECT_ID.fullmatch(oid):
                return None
            found.append(oid)
        return tuple(found)

    return parents


def read_tree(repo: Path, commit: str) -> Tree:
    """The tree of ``commit`` (a full object identity) in ``repo``."""

    if not _OBJECT_ID.fullmatch(commit):
        raise ValueError("read_tree takes a full object identity, never a ref name")
    listing = _git(repo, ["ls-tree", "-r", "-z", "--full-tree", commit])
    records = []
    for item in listing.split(b"\0"):
        if not item:
            continue
        meta, _, raw_path = item.partition(b"\t")
        mode, kind, oid = meta.decode("ascii").split(" ")
        records.append((raw_path.decode("utf-8"), mode, kind, oid))
    blobs = [oid for _, _, kind, oid in records if kind == "blob"]
    contents = _cat_blobs(repo, blobs)
    entries = {}
    for path, mode, kind, oid in records:
        if kind == "commit":
            entries[path] = Entry("160000", oid.encode("ascii"))
        else:
            entries[path] = Entry(mode, contents[oid])
    return Tree(entries)


def _cat_blobs(repo: Path, oids: list[str]) -> dict[str, bytes]:
    unique = sorted(set(oids))
    if not unique:
        return {}
    out = _git(repo, ["cat-file", "--batch"], ("\n".join(unique) + "\n").encode("ascii"))
    contents: dict[str, bytes] = {}
    position = 0
    for oid in unique:
        header_end = out.find(b"\n", position)
        fields = out[position:header_end].decode("ascii", "replace").split(" ") if header_end >= 0 else []
        if len(fields) == 2 and fields[0] == oid:  # "<oid> missing" or "<oid> ambiguous"
            raise GitReadError(f"object {oid} is {fields[1]}")
        if len(fields) != 3 or fields[0] != oid or fields[1] != "blob" or not fields[2].isdigit():
            raise GitReadError(f"unexpected answer for blob {oid}: {' '.join(fields) or 'no output'}")
        start, size = header_end + 1, int(fields[2])
        if start + size >= len(out) or out[start + size] != 0x0A:
            raise GitReadError(f"blob {oid} is truncated or malformed in cat-file's output")
        contents[oid] = out[start : start + size]
        position = start + size + 1
    return contents
