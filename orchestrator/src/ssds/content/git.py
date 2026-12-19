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
        parsed = _commit_fields(rest[: int(fields[2])])
        return None if parsed is None else parsed[1]

    return parents


def _commit_fields(body: bytes) -> tuple[str, tuple[str, ...]] | None:
    """A commit object's tree and parent identities, in order, or ``None`` when it is malformed."""

    lines = body.split(b"\n")
    if not lines or not lines[0].startswith(b"tree "):
        return None
    tree = lines[0][5:].decode("ascii", "replace")  # validated by the caller that uses it
    found = []
    for line in lines[1:]:  # the parents follow the tree line directly, as Git reads them
        if not line.startswith(b"parent "):
            break
        oid = line[7:].decode("ascii", "replace")
        if not _OBJECT_ID.fullmatch(oid):
            return None
        found.append(oid)
    return tree, tuple(found)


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


class ObjectReadFailed(BaseException):
    """A blob that a lazy tree listed could not be read later: the object vanished, or the reader died or was closed
    (GR55). It derives from ``BaseException``, so no ``except Exception`` handler can turn it into a value; it stops
    the command."""


#: The persistent reader's memory settings, pinned on its command line so a repository's own configuration cannot
#: inflate the child's memory (GR55). Each is at or below Git's 64-bit default.
_PINNED = ["-c", "core.deltaBaseCacheLimit=96m", "-c", "core.packedGitLimit=256m",
           "-c", "core.packedGitWindowSize=32m"]


class TreeReader:
    """One repository's lazy trees through one persistent ``cat-file --batch`` (Phase G GR55, GR56).

    ``tree(commit)`` lists the commit's tree with one ``ls-tree -r -l -z --full-tree`` and returns lazy entries,
    each holding its mode, blob identity and size; their bytes come from the process-wide blob store or, on a miss,
    from the persistent reader. A tree that cannot be listed raises :class:`GitReadError` at the tree read, as the
    eager ``read_tree`` does; a blob that fails to read later raises :class:`ObjectReadFailed`. Only the composition
    root uses it; ``read_tree`` stays eager for scripts."""

    def __init__(self, repository: Path, store=None) -> None:
        from .store import STORE

        self.repository = Path(repository)
        self.store = STORE if store is None else store
        self._process: subprocess.Popen[bytes] | None = None
        self._closed = False
        fmt = _git(self.repository, ["rev-parse", "--show-object-format"]).decode("ascii", "replace").strip()
        if fmt != "sha1":
            raise GitReadError(f"{self.repository} uses object format {fmt!r}; lazy trees read SHA-1 only")

    def __enter__(self) -> TreeReader:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        self._closed = True
        process, self._process = self._process, None
        if process is not None:
            try:
                if process.stdin is not None:
                    process.stdin.close()
                process.wait(timeout=10)
            except (OSError, subprocess.TimeoutExpired):
                process.kill()
                process.wait()
            if process.stdout is not None:
                process.stdout.close()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:  # noqa: BLE001 - interpreter shutdown
            pass

    def _start(self) -> subprocess.Popen[bytes]:
        if self._closed:
            raise ObjectReadFailed(f"the reader of {self.repository} is closed")
        if self._process is None or self._process.poll() is not None:
            if self._process is not None:
                raise ObjectReadFailed(f"the reader of {self.repository} died")
            self._process = subprocess.Popen(  # noqa: S603 - fixed argv
                ["git", "-C", str(self.repository), *_NO_REPLACE, *_PINNED, "cat-file", "--batch"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=_environment())
        return self._process

    def _read(self, oid: str) -> tuple[str, bytes] | None:
        """One object through the persistent reader: ``(type, bytes)``, or ``None`` when the repository lacks it.
        The harness counts reads by wrapping this method (13a's RN2)."""

        process = self._start()
        assert process.stdin is not None and process.stdout is not None
        try:
            process.stdin.write(oid.encode("ascii") + b"\n")
            process.stdin.flush()
            header = process.stdout.readline()
        except (OSError, ValueError) as exc:
            raise ObjectReadFailed(f"the reader of {self.repository} failed: {exc}") from None
        fields = header.decode("ascii", "replace").split()
        if len(fields) == 2 and fields[0] == oid and fields[1] in ("missing", "ambiguous"):
            return None
        if len(fields) != 3 or fields[0] != oid or not fields[2].isdigit():
            raise ObjectReadFailed(f"unexpected answer from the reader of {self.repository} for {oid}")
        size = int(fields[2])
        data = process.stdout.read(size)
        terminator = process.stdout.read(1)
        if len(data) != size or terminator != b"\n":
            raise ObjectReadFailed(f"object {oid} is truncated in the reader of {self.repository}")
        return fields[1], data

    def blob(self, oid: str) -> bytes:
        data = self.store.get(oid)
        if data is not None:
            return data
        found = self._read(oid)
        if found is None or found[0] != "blob":
            raise ObjectReadFailed(f"blob {oid} could not be read from {self.repository}")
        self.store.put(oid, found[1])
        return found[1]

    def commit(self, commit: str) -> tuple[str, tuple[str, ...]] | None:
        """A commit's tree and parents through the persistent reader, or ``None`` when the repository cannot say
        (missing, another type, malformed), as ``commit_parents`` answers."""

        if not isinstance(commit, str) or not _OBJECT_ID.fullmatch(commit):
            return None
        found = self._read(commit)
        if found is None or found[0] != "commit":
            return None
        return _commit_fields(found[1])

    def tree(self, commit: str) -> Tree:
        """The lazy tree of ``commit`` (a full object identity)."""

        if not _OBJECT_ID.fullmatch(commit):
            raise ValueError("TreeReader.tree takes a full object identity, never a ref name")
        if self._closed:
            raise ObjectReadFailed(f"the reader of {self.repository} is closed")
        listing = _git(self.repository, [*_PINNED, "ls-tree", "-r", "-l", "-z", "--full-tree", commit])
        entries: dict[str, Entry] = {}
        for item in listing.split(b"\0"):
            if not item:
                continue
            meta, _, raw_path = item.partition(b"\t")
            fields = meta.decode("ascii").split()
            if len(fields) != 4:
                raise GitReadError(f"unexpected ls-tree line in {commit}")
            mode, kind, oid, size = fields
            path = raw_path.decode("utf-8")
            if kind == "commit":
                entries[path] = Entry("160000", oid.encode("ascii"))
            elif kind == "blob":
                if not size.isdigit():  # "BAD" or "-": Git lists a missing blob so, with exit code 0
                    raise GitReadError(f"blob {oid} at {path} in {commit} is missing")
                entries[path] = Entry.lazy(mode, oid, int(size), self)
            else:
                raise GitReadError(f"unexpected {kind} at {path} in {commit}")
        identity = self.commit(commit)
        return Tree(entries, identity=identity[0] if identity is not None else None)
