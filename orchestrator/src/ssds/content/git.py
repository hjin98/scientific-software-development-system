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

from .tree import Entry, Tree, check_path, decoded_path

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
    Git reports the unreadable parent, and ``ancestry`` answers unknown (revision 61's re-check, R-B2).
    ``GIT_ALLOW_PROTOCOL`` is empty: a repository's own ``protocol.<name>.allow`` would win over ``protocol.allow``
    below, and nothing it sets wins over this (Phase H HR7)."""

    keep = {name: value for name, value in os.environ.items() if name in ("PATH", "SYSTEMROOT")}
    return {**keep, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": _ABSENT,
            "GIT_SHALLOW_FILE": _ABSENT, "GIT_ALLOW_PROTOCOL": ""}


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
        records.append((decoded_path(raw_path), mode, kind, oid))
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


_SHA1 = re.compile(r"[0-9a-f]{40}")
#: The modes a canonical tree object may hold (13d, GR69); legacy and unknown modes read the listing.
_DIRECTORY, _BLOB_MODES, _GITLINK = b"40000", (b"100644", b"100755", b"120000"), b"160000"


class _NotShared(Exception):
    """13d's one internal signal: the shared path declines, and ``tree`` runs today's sequence (GR68). ``cause`` is
    the harness's fallback label."""

    def __init__(self, cause: str) -> None:
        super().__init__(cause)
        self.cause = cause


class _Auxiliary(Exception):
    """An auxiliary reader failed to start, died, was closed, answered unexpectedly or broke a pipe (GR69)."""


def _stop(process: subprocess.Popen[bytes] | None) -> None:
    """Close ``process``'s stdin, wait up to 10 s, kill it if needed, and close its stdout. If anything interrupts
    the stop (any exception, ``KeyboardInterrupt`` included, even again while closing stdin), the ``finally`` still
    kills an unreaped child, tries a non-blocking reap and closes its stdout; the interruption then propagates and the
    caller keeps the handle, so a later ``close`` reaps it (GR70)."""

    if process is None:
        return
    try:
        try:
            if process.stdin is not None:
                process.stdin.close()
            process.wait(timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            process.kill()
            process.wait()
    finally:
        # Three independent attempts, each in its own ``finally``: an interruption of one still lets the next run.
        try:
            if process.stdin is not None and not process.stdin.closed:
                try:
                    process.stdin.close()
                except OSError:
                    pass
        finally:
            try:
                if process.returncode is None:
                    try:
                        process.kill()
                    except OSError:
                        pass
                    process.poll()
            finally:
                if process.stdout is not None:
                    process.stdout.close()


def _stop_all(owner: object, names: list[str]) -> None:
    """Stop each of ``owner``'s named processes; an error escaping one stop still lets every later one be attempted.
    A handle is dropped only once its stop completed, so an interrupted stop leaves it for a later retry (GR70)."""

    if not names:
        return
    try:
        _stop(getattr(owner, names[0]))
        setattr(owner, names[0], None)
    finally:
        _stop_all(owner, names[1:])


_SIZE = re.compile(r"[0-9]{1,18}")


def _size(text: str) -> int:
    """A reply's decimal size, or ``_Auxiliary``: at most 18 ASCII digits, so it always converts and fits a read."""

    if not _SIZE.fullmatch(text):
        raise _Auxiliary(f"malformed size {text[:40]!r}")
    return int(text)


def _tree_entries(body: bytes) -> list[tuple[bytes, bytes, str]] | None:
    """A tree object's binary entries ``(mode, name, identity)``, consumed exactly, or ``None`` when it is not
    well formed."""

    entries, position, end = [], 0, len(body)
    while position < end:
        space = body.find(b" ", position)
        if space < 0:
            return None
        nul = body.find(b"\0", space + 1)
        if nul < 0 or nul + 21 > end:
            return None
        entries.append((body[position:space], body[space + 1 : nul], body[nul + 1 : nul + 21].hex()))
        position = nul + 21
    return entries


class TreeReader:
    """One repository's lazy trees through one persistent ``cat-file --batch`` (Phase G GR55, GR56).

    ``tree(commit)`` lists the commit's tree with one ``ls-tree -r -l -z --full-tree`` and returns lazy entries,
    each holding its mode, blob identity and size; their bytes come from the process-wide blob store or, on a miss,
    from the persistent reader. A tree that cannot be listed raises :class:`GitReadError` at the tree read, as the
    eager ``read_tree`` does; a blob that fails to read later raises :class:`ObjectReadFailed`. Only the composition
    root uses it; ``read_tree`` stays eager for scripts.

    Subtree sharing (13d; SD-347, SD-350 to SD-352; GR67-GR71): ``tree`` first tries to assemble a canonical tree
    from its directories' listings, read through two auxiliary readers and cached per reader; anything else runs
    today's sequence. ``SHARING`` is the class switch (the harness's ``--subtrees off``); the bounds are GR70's."""

    SHARING = True
    LISTING_UNITS = 500_000
    INTERNED = 500_000
    ANSWERS = 500_000

    def __init__(self, repository: Path, store=None) -> None:
        from . import store as stores

        self.repository = Path(repository)
        self.store = stores.STORE if store is None else store
        self._process: subprocess.Popen[bytes] | None = None
        self._meta: subprocess.Popen[bytes] | None = None
        self._trees: subprocess.Popen[bytes] | None = None
        self._closed = False
        self._sharing = True
        self._caches: tuple = ()
        self.stats: dict[str, int] = {}
        fmt = _git(self.repository, ["rev-parse", "--show-object-format"]).decode("ascii", "replace").strip()
        if fmt != "sha1":
            raise GitReadError(f"{self.repository} uses object format {fmt!r}; lazy trees read SHA-1 only")
        self._listings = stores.Bounded(self.LISTING_UNITS)
        self._interned = stores.Bounded(self.INTERNED)
        self._answers = stores.Bounded(self.ANSWERS)
        self._caches = (self._listings, self._interned, self._answers)
        for cache in self._caches:
            stores.register(cache)

    def _count(self, name: str, by: int = 1) -> None:
        self.stats[name] = self.stats.get(name, 0) + by

    def cache_stats(self) -> dict[str, int]:
        """Hits, misses, evictions and emptyings of the three caches, for the harness (GR71)."""

        found = {}
        for name, cache in zip(("listings", "interned", "answers"), self._caches):
            for field in ("hits", "misses", "evictions", "emptied"):
                found[f"{name}_{field}"] = getattr(cache, field)
        return found

    def __enter__(self) -> TreeReader:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        """Stop the primary and both auxiliary readers, then empty and deregister the caches, in a ``finally``, so
        they are retired even when stopping a child fails (GR70)."""

        self._closed = True
        try:
            _stop_all(self, ["_process", "_meta", "_trees"])
        finally:
            self._retire()

    def _retire(self) -> None:
        from . import store as stores

        caches, self._caches = self._caches, ()
        try:
            for cache in caches:
                cache.clear()
        finally:
            for cache in caches:
                stores.deregister(cache)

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
        if type(self).SHARING and self._sharing:
            try:
                records = self._shared(commit)
            except _NotShared as why:
                self._count("fallback_" + why.cause)
            else:
                identity = self.commit(commit)  # today's terminal call, its answer and exceptions unchanged (GR68)
                self._count("shared")
                return Tree._validated(records, identity=identity[0] if identity is not None else None)
        return self._listed(commit)

    def _listed(self, commit: str) -> Tree:
        """Today's sequence (GR55): one ``ls-tree``, its parsing, then ``self.commit``."""

        self._count("ls_tree")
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
            path = decoded_path(raw_path)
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

    # -- 13d: the shared path (GR68-GR70) --------------------------------------------------------------------------

    def _shared(self, commit: str) -> tuple[tuple[str, Entry], ...]:
        """The completed records of a canonical tree, or ``_NotShared``. It makes no request to the primary."""

        if not _SHA1.fullmatch(commit):
            raise _NotShared("input")
        try:
            kind = self._answer(commit)
            if kind is None:
                raise _NotShared("missing")
            if kind[0] != "commit":
                raise _NotShared("type")
            root = self._peel(commit)
            body = self._object(commit, "commit", kind[1])
        except _Auxiliary:
            self._auxiliary_failed()
            raise _NotShared("auxiliary") from None
        fields = _commit_fields(body)
        if fields is None or fields[0] != root:
            raise _NotShared("root")
        try:
            return self._assemble(root)
        except _Auxiliary:
            self._auxiliary_failed()
            raise _NotShared("auxiliary") from None

    def _auxiliary_failed(self) -> None:
        """Close both auxiliary readers; sharing is off for this reader's remaining life (GR69)."""

        self._sharing = False
        try:
            _stop_all(self, ["_meta", "_trees"])
        except (OSError, ValueError):
            pass  # a handle whose stop failed stays held; ``close`` retries it

    def _auxiliaries(self) -> tuple[subprocess.Popen[bytes], subprocess.Popen[bytes]]:
        """Both auxiliary readers, started lazily with the primary's pins and environment; a partly failed start
        closes whatever started (GR70)."""

        if self._closed:
            raise _Auxiliary("closed")
        for process in (self._meta, self._trees):
            if process is not None and process.poll() is not None:
                raise _Auxiliary("died")
        if self._meta is None or self._trees is None:
            argv = ["git", "-C", str(self.repository), *_NO_REPLACE, *_PINNED, "cat-file"]
            options = {"stdin": subprocess.PIPE, "stdout": subprocess.PIPE, "stderr": subprocess.DEVNULL,
                       "env": _environment()}
            try:
                if self._meta is None:
                    self._meta = subprocess.Popen([*argv, "--batch-check"], **options)  # noqa: S603 - fixed argv
                if self._trees is None:
                    self._trees = subprocess.Popen([*argv, "--batch"], **options)  # noqa: S603 - fixed argv
            except (OSError, ValueError) as exc:
                raise _Auxiliary(f"start: {exc}") from None
        return self._meta, self._trees

    def _ask(self, process: subprocess.Popen[bytes], token: str) -> list[str]:
        """One request, one reply line split into fields. This and :meth:`_body` are the auxiliary readers' only
        exchanges, and the boundary of GR69's auxiliary failures: a pipe error, ``ObjectReadFailed`` or any framing
        fault inside them becomes ``_Auxiliary``; nothing else in the shared path is turned into a fallback."""

        try:
            return self._exchange(process, token)
        except (OSError, ValueError, OverflowError, ObjectReadFailed) as exc:
            raise _Auxiliary(f"pipe: {exc}") from None

    def _exchange(self, process: subprocess.Popen[bytes], token: str) -> list[str]:
        assert process.stdin is not None and process.stdout is not None
        process.stdin.write(token.encode("ascii") + b"\n")
        process.stdin.flush()
        line = process.stdout.readline()
        if not line.endswith(b"\n"):
            raise _Auxiliary("end of output")
        try:
            return line[:-1].decode("ascii").split(" ")
        except UnicodeDecodeError:
            raise _Auxiliary("malformed reply") from None

    def _answer(self, oid: str) -> tuple[str, int] | None:
        """``(type, size)`` of ``oid`` from the cache or *meta*, or ``None`` for a well-framed ``missing``, which is
        never cached (SD-352)."""

        found = self._answers.get(oid)
        if found is not None:
            return found
        meta, _ = self._auxiliaries()
        self._count("meta_queries")
        fields = self._ask(meta, oid)
        if len(fields) == 2 and fields[0] == oid and fields[1] == "missing":
            return None
        if len(fields) != 3 or fields[0] != oid or not fields[1]:
            raise _Auxiliary(f"unexpected answer for {oid}")
        found = (fields[1], _size(fields[2]))
        self._answers.put(oid, found)
        return found

    def _peel(self, commit: str) -> str:
        """Git's own peel of ``commit`` to its tree through *meta*: the root, or ``_NotShared`` for a well-framed
        ``missing`` echoing the token. A record of another type, a malformed root or a broken frame is auxiliary."""

        token = commit + "^{tree}"
        meta, _ = self._auxiliaries()
        self._count("meta_queries")
        fields = self._ask(meta, token)
        if len(fields) == 2 and fields[0] == token and fields[1] == "missing":
            raise _NotShared("missing")
        if len(fields) != 3 or not _SHA1.fullmatch(fields[0]) or fields[1] != "tree":
            raise _Auxiliary(f"unexpected answer for {token}")
        _size(fields[2])
        return fields[0]

    def _object(self, oid: str, kind: str, expected: int) -> bytes:
        """The bytes of ``oid`` through *trees*, which is asked only for an identity *meta* answered as a tree or a
        commit, of size ``expected``. A well-framed ``missing`` is a predicate failure. A well-framed reply of
        another type is one too (GR68): its body is consumed in bounded pieces, so the stream stays in step and
        sharing stays on. A reply of the expected type but another size is an unexpected answer, so no body is
        allocated beyond what *meta* announced."""

        _, trees = self._auxiliaries()
        self._count("trees_queries")
        fields = self._ask(trees, oid)
        if len(fields) == 2 and fields[0] == oid and fields[1] == "missing":
            raise _NotShared("missing")
        if len(fields) != 3 or fields[0] != oid or not fields[1]:
            raise _Auxiliary(f"unexpected answer for {oid}")
        size = _size(fields[2])
        if fields[1] != kind:
            self._discard(trees, oid, size)
            raise _NotShared("type")
        if size != expected:
            raise _Auxiliary(f"unexpected size for {oid}")
        return self._body(trees, oid, size)

    def _discard(self, process: subprocess.Popen[bytes], oid: str, size: int, piece: int = 1 << 16) -> None:
        """Consume a well-framed body of ``size`` bytes and its terminator in pieces of at most ``piece`` bytes,
        keeping nothing; a short stream or a wrong terminator is auxiliary, inside GR69's boundary as
        :meth:`_body`."""

        assert process.stdout is not None
        remaining = size
        try:
            while remaining:
                got = process.stdout.read(min(piece, remaining))
                if not got:
                    raise _Auxiliary(f"object {oid} is truncated")
                remaining -= len(got)
            terminator = process.stdout.read(1)
        except (OSError, ValueError, OverflowError, ObjectReadFailed) as exc:
            raise _Auxiliary(f"pipe: {exc}") from None
        if terminator != b"\n":
            raise _Auxiliary(f"object {oid} is truncated")

    def _body(self, process: subprocess.Popen[bytes], oid: str, size: int) -> bytes:
        """``size`` bytes and their terminator from *trees*; inside GR69's auxiliary boundary, as :meth:`_ask`."""

        assert process.stdout is not None
        try:
            body = process.stdout.read(size)
            terminator = process.stdout.read(1)
        except (OSError, ValueError, OverflowError, ObjectReadFailed) as exc:
            raise _Auxiliary(f"pipe: {exc}") from None
        if len(body) != size or terminator != b"\n":
            raise _Auxiliary(f"object {oid} is truncated")
        return body

    def _intern(self, mode: str, oid: str, size: int | None) -> Entry:
        key = (mode, oid)
        found = self._interned.get(key)
        if found is None:
            found = Entry(mode, oid.encode("ascii")) if size is None else Entry.lazy(mode, oid, size, self)
            self._interned.put(key, found)
        return found

    def _directory(self, prefix: str, oid: str) -> list[tuple[str, str, object]]:
        """One tree object checked against GR69's predicate: its entries as ``(kind, path, value)``, where a
        directory's value is its identity and a file's its entry."""

        answer = self._answer(oid)
        if answer is None:
            raise _NotShared("missing")
        if answer[0] != "tree":
            raise _NotShared("type")
        entries = _tree_entries(self._object(oid, "tree", answer[1]))
        if entries is None:
            raise _NotShared("predicate")
        found: list[tuple[str, str, object]] = []
        names: set[bytes] = set()
        previous: bytes | None = None
        for mode, name, child in entries:
            if not name or b"/" in name or name in names:
                raise _NotShared("predicate")
            names.add(name)
            ordered = name + b"/" if mode == _DIRECTORY else name
            if previous is not None and ordered <= previous:
                raise _NotShared("predicate")
            previous = ordered
            try:
                path = prefix + name.decode("utf-8")
            except UnicodeDecodeError:
                raise _NotShared("predicate") from None
            if mode != _DIRECTORY and mode not in _BLOB_MODES and mode != _GITLINK:
                raise _NotShared("predicate")
            try:
                check_path(path)  # every full path, a directory's too, even one whose subtree is empty
            except ValueError:
                raise _NotShared("predicate") from None
            if mode == _DIRECTORY:
                found.append(("tree", path, child))
                continue
            if mode == _GITLINK:
                found.append(("file", path, self._intern("160000", child, None)))
                continue
            kind = self._answer(child)
            if kind is None:
                raise _NotShared("missing")
            if kind[0] != "blob":
                raise _NotShared("type")
            found.append(("file", path, self._intern(mode.decode("ascii"), child, kind[1])))
        return found

    def _assemble(self, root: str) -> tuple[tuple[str, Entry], ...]:
        """The root's flattened listing: each directory's listing cached under (path prefix, tree identity) and
        concatenated in Git's tree order, which is ``Tree``'s order (GR68). Each frame holds its own references to
        the listings it uses, so an eviction or an emptying during assembly removes none of them."""

        found = self._listings.get(("", root))
        if found is not None:
            return found
        # Frames of (prefix, identity, entries, next index, records so far), walked without recursion.
        stack = [("", root, self._directory("", root), 0, [])]
        while True:
            prefix, oid, entries, index, records = stack[-1]
            while index < len(entries):
                kind, path, value = entries[index]
                index += 1
                if kind == "file":
                    records.append((path, value))
                    continue
                child_prefix = path + "/"
                cached = self._listings.get((child_prefix, value))
                if cached is not None:
                    records.extend(cached)
                    continue
                stack[-1] = (prefix, oid, entries, index, records)
                stack.append((child_prefix, value, self._directory(child_prefix, value), 0, []))
                break
            else:
                done = tuple(records)
                self._listings.put((prefix, oid), done, units=1 + len(done))
                stack.pop()
                if not stack:
                    return done
                stack[-1][4].extend(done)
