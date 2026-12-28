"""The ledger append API; its only importer is Admission (Manual §26.2; catalogue §21.2-§21.3, §23.3).

An append is a compare-and-swap of the single ledger ref from the expected
previous entry commit, with object and reference fsync requested. The entry
commit's first parent is the previous entry commit and its further parents are
the content commits it references, so the ledger keeps them reachable. Building
that commit and moving the ref are separate steps (Phase H HR15): ``append_entry``
moves the ref only from the entry's own parent, and the two other moves there are
belong to ``ledger.restore``.
Commit metadata is fixed and never read. A checkpoint reaches a file witness
by an exclusive, fsynced write that never overwrites, as does a retirement statement.

Git before 2.36 has no reference fsync setting; on such a host the ref update's
durability rests on the operating system, a limit of the host, not of the rule.
"""

from __future__ import annotations

import contextlib
import os
import secrets
import stat
import subprocess
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ssds.core.api.v1 import canonical_json

from .qualification import (RETIREMENT_FILE, SETTLE_ATTEMPTS, Checkpoint, FileWitness, GitWitness, RetirementStatement,
                            checkpoint_body, checkpoint_message, retirement_message, witness_file_bound, write_all)
from .read import (HARDENED, WITNESS_HISTORY_BOUND, WITNESS_TIMEOUT, ChainRejected, WitnessDeadline, WitnessGitUnavailable,
                   WitnessUnreachable, _Objects, entry_digest, git_environment, is_commit, ledger_head, ledger_ref,
                   witness_cause, witness_git, witness_git_error, witness_ref)
from .signatures import HostKey, entry_message

_ZERO = "0" * 40
_FIXED_IDENTITY = {
    "GIT_AUTHOR_NAME": "ssds-admission",
    "GIT_AUTHOR_EMAIL": "ssds-admission@invalid",
    "GIT_COMMITTER_NAME": "ssds-admission",
    "GIT_COMMITTER_EMAIL": "ssds-admission@invalid",
    "GIT_AUTHOR_DATE": "1970-01-01T00:00:00Z",
    "GIT_COMMITTER_DATE": "1970-01-01T00:00:00Z",
}
_DURABLE = ["-c", "core.fsyncObjectFiles=true", "-c", "core.fsync=objects,reference", "-c", "core.fsyncMethod=fsync"]


class AppendRefused(RuntimeError):
    """The compare-and-swap lost: the ledger ref moved from the expected entry, or cannot be read after a failure."""


class AppendFailed(RuntimeError):
    """Git could not perform the append."""


class AppendUnavailable(AppendFailed):
    """Git could not be started at all (an operating-system failure), or an import failed that the product's history does
    not explain (:func:`import_commits`): an ``AppendFailed`` for every existing caller, which a caller may tell apart
    as retryable rather than as an answer about the repository's content."""


def _said(result: subprocess.CompletedProcess[bytes]) -> str:
    """What a failed Git says of itself: one that was killed leaves no text."""

    return (result.stderr.decode("utf-8", "replace").strip()
            or f"git ended with status {result.returncode} and no message")


def _git(repo: Path, args: list[str], data: bytes | None = None, extra: Mapping[str, str] | None = None,
         check: bool = True, locks: Sequence[int] = ()) -> subprocess.CompletedProcess[bytes]:
    """Run Git in the ledger repository. It holds ``locks`` until it ends, whatever becomes of this process."""

    try:
        result = subprocess.run(  # noqa: S603 - fixed argv
            ["git", *_DURABLE, *HARDENED, "-C", str(repo), *args], input=data, capture_output=True, check=False,
            env=git_environment(extra), pass_fds=tuple(locks),
        )
    except OSError as exc:  # Git could not be started: operational, never an answer (L7c's re-check, Codex M1)
        raise AppendUnavailable(f"git could not run: {exc}") from None
    if check and result.returncode != 0:
        raise AppendFailed(_said(result))
    return result


def create_ledger_repository(path: Path) -> Path:
    """A dedicated bare ledger repository (catalogue §21.5 option (ii))."""

    path.mkdir(parents=True, exist_ok=True)
    if not (path / "HEAD").exists():
        _git(path, ["init", "--quiet", "--bare", "--template="])
    return path


def _missing(ledger_repo: Path, commits: Sequence[str]) -> list[str]:
    # A commit counts as present only with its whole history: an earlier fetch that failed its completeness check
    # may have left the commit object alone (revision 61's re-check, R-B1).
    return [c for c in commits
            if _git(ledger_repo, ["cat-file", "-e", c + "^{commit}"], check=False).returncode != 0
            or _git(ledger_repo, ["rev-list", "--quiet", "--objects", c, "--not", "--all"], check=False).returncode != 0]


def import_commits(ledger_repo: Path, source_repo: Path, commits: Sequence[str], *, home: Path | None = None,
                   locks: Sequence[int] = ()) -> None:
    """Copy referenced content commits into a dedicated ledger repository so entries can keep them reachable.

    With ``home``, the SSDS home the ledger lies in, the import takes its disk gate first (Phase G GR58): the estimate
    is :func:`import_estimate`, and after the import the home is measured again, an overrun of the cap or the floor
    stopping the command before any entry is appended; the fetched objects stay unreferenced for 13c. Genesis takes
    one gate for itself and imports without ``home``. The Git process that writes holds ``locks`` until it ends.

    A failed import is an answer about the commits only where the product's own Git cannot walk their whole history:
    ``AppendFailed``. Where it can, or was killed or could not start, it is ``AppendUnavailable`` (Phase H H9R5)."""

    missing = _missing(ledger_repo, commits)
    if not missing:
        return
    try:
        if home is not None:
            from . import resources

            resources.check_disk(home, import_estimate(ledger_repo, source_repo, missing), "the object import")
        _fetch_product(ledger_repo, source_repo, missing, locks)
    except AppendUnavailable:
        raise
    except AppendFailed as why:
        if _product_git(source_repo, ["rev-list", "--quiet", "--objects", *missing]).returncode > 0:
            raise
        raise AppendUnavailable(str(why)) from None
    if home is not None:
        resources.disk_gate(home).verify("the object import")


def import_estimate(ledger_repo: Path | None, source_repo: Path, commits: Sequence[str]) -> int:
    """An upper bound on what importing ``commits`` adds to the ledger repository (Phase G GR58, SN1): for the objects
    the ledger lacks, their uncompressed sizes plus ``4 KB + size/8192`` each, for block rounding, loose-object
    overhead and zlib's stored-block overhead on incompressible data. Objects come from ``rev-list --objects
    --ignore-missing --stdin`` on the product side (the commits, and ``^<commit>`` for each commit the ledger holds,
    which the product may lack), sized by ``cat-file --batch-check``, under GR41's hardening."""

    held: list[str] = []
    if ledger_repo is not None:
        listed = _git(ledger_repo, ["rev-list", "--all"], check=False)
        if listed.returncode == 0:
            held = listed.stdout.decode("ascii", "replace").split()
    revisions = "".join(f"{c}\n" for c in commits) + "".join(f"^{c}\n" for c in held)
    objects = _product_git(source_repo, ["rev-list", "--objects", "--ignore-missing", "--stdin"],
                           revisions.encode("ascii"))
    if objects.returncode != 0:
        raise AppendFailed(_said(objects))
    oids = [line.split(b" ", 1)[0] for line in objects.stdout.splitlines() if line]
    if not oids:
        return 0
    sizes = _product_git(source_repo, ["cat-file", "--batch-check=%(objectsize)"], b"\n".join(oids) + b"\n")
    if sizes.returncode != 0:
        raise AppendFailed(_said(sizes))
    total = 0
    for line in sizes.stdout.splitlines():
        if not line.isdigit():
            raise AppendFailed(f"an object of the import could not be sized: {line.decode('ascii', 'replace')}")
        size = int(line)
        total += size + 4096 + size // 8192
    return total


def _product_git(repo: Path, args: list[str], data: bytes | None = None) -> subprocess.CompletedProcess[bytes]:
    """A read of the product repository under GR41's hardening: no user or system configuration, no hooks,
    fsmonitor's empty value, no replace objects, grafts, shallow file or commit-graph, and no transport."""

    try:
        return subprocess.run(["git", *HARDENED, "-C", str(Path(repo).absolute()), *args],  # noqa: S603
                              input=data, capture_output=True, check=False, env=git_environment())
    except OSError as exc:  # Git could not be started: operational, never an answer
        raise AppendUnavailable(f"git could not run: {exc}") from None


def _fetch_product(ledger_repo: Path, source_repo: Path, commits: Sequence[str], locks: Sequence[int] = ()) -> None:
    """The one read of the product repository here (Phase G GR41, F-G11-1). A local-path fetch starts
    ``upload-pack`` inside the product repository. Git strips command-line ``-c`` values and the graft, shallow and
    replace overrides before starting it, so only ``HOME``, ``GIT_CONFIG_GLOBAL`` and ``GIT_CONFIG_NOSYSTEM`` reach
    that side: no user or system configuration, and with it no user-level ``packObjectsHook``. A product carrying a
    ``shallow`` or ``info/grafts`` file is refused before the fetch, since ``upload-pack`` would walk the history
    those files rewrite. After the fetch, every fetched commit's history must be complete in the ledger, read under
    the ledger's own hardened environment; otherwise the fetch fails (revision 61's re-check, R-B1). The product
    path is absolute and follows ``--``, so it is never read as an option or a ``host:path`` transport. The ledger
    side keeps the durable object writes, and runs no program its own configuration names for an alternate's refs."""

    source = Path(source_repo).absolute()
    found = _product_git(source, ["rev-parse", "--path-format=absolute", "--git-common-dir"])
    if found.returncode != 0:
        raise AppendFailed(_said(found))
    common = Path(found.stdout.decode("utf-8", "replace").strip())
    for name in ("shallow", "info/grafts"):
        if os.path.lexists(common / name):
            raise AppendFailed(f"the product repository carries {name}, which rewrites its history")
    # No auto-gc in the ledger: Git's ``gc --auto`` after a fetch could briefly double pack space with no gate; 13c
    # owns the controlled repack (Phase G GR58, RN5).
    result = _git(ledger_repo, ["-c", "protocol.file.allow=always", "-c", "gc.auto=0", "-c", "maintenance.auto=false",
                                "-c", "core.alternateRefsCommand=:", "fetch", "--quiet", "--no-tags", "--", str(source), *commits],
                  extra={"GIT_ALLOW_PROTOCOL": "file"}, check=False, locks=locks)
    if result.returncode != 0:
        raise AppendFailed(_said(result))
    complete = _git(ledger_repo, ["rev-list", "--quiet", "--objects", *commits, "--not", "--all"], check=False)
    if complete.returncode != 0:
        raise AppendFailed(f"a fetched commit's history is incomplete in the ledger: {_said(complete)}")


def _blob(repo: Path, data: bytes) -> str:
    return _git(repo, ["hash-object", "-w", "--stdin"], data).stdout.decode("ascii").strip()


def _tree(repo: Path, entries: Sequence[tuple[str, str, str]]) -> str:
    listing = "".join(f"{mode} {kind} {oid}\t{name}\0" for mode, kind, oid, name in
                      ((m, "tree" if m == "040000" else "blob", o, n) for m, o, n in sorted(entries, key=lambda e: e[2])))
    return _git(repo, ["mktree", "-z"], listing.encode("utf-8")).stdout.decode("ascii").strip()


@dataclass(frozen=True)
class Appended:
    position: int
    commit: str
    digest: str
    checkpoint: Checkpoint


def seal(entry: Mapping[str, Any], key: HostKey) -> tuple[bytes, bytes, str]:
    """``entry``'s canonical bytes, its host-key signature and its digest: exactly what ``append_entry`` writes, as
    Ed25519 signs deterministically (a trial qualification reads the digest before the append, reading F51)."""

    entry_json = canonical_json(dict(entry))
    signature = key.sign(entry_message(entry_json))
    return entry_json, signature, entry_digest(entry_json, signature)


def append_entry(
    repo: Path,
    entry: Mapping[str, Any],
    key: HostKey,
    expected_head: str | None,
    objects: Mapping[str, bytes] | None = None,
    referenced: Sequence[str] = (),
    *,
    moving: Callable[[], contextlib.AbstractContextManager[Any]] = contextlib.nullcontext,
) -> Appended:
    """Sign and append ``entry`` if the ledger ref is still at ``expected_head``, its own parent (``move_ref``)."""

    parents = [expected_head] if expected_head else []
    appended = build_entry(repo, entry, key, [*parents, *(c for c in dict.fromkeys(referenced) if c not in parents)],
                           objects)
    move_ref(repo, entry["ledger_id"], appended.commit, expected_head, moving=moving)
    return appended


def build_entry(repo: Path, entry: Mapping[str, Any], key: HostKey, parents: Sequence[str],
                objects: Mapping[str, bytes] | None = None) -> Appended:
    """Sign ``entry`` and write its commit on ``parents``. No ref moves: until one does, the ledger does not hold it."""

    ledger_id = entry["ledger_id"]
    entry_json, signature, digest = seal(entry, key)
    files = [("100644", _blob(repo, entry_json), "entry.json"), ("100644", _blob(repo, signature), "entry.sig")]
    object_entries = [("100644", _blob(repo, data), f"{digest.removeprefix('sha256:')}.json")
                      for digest, data in sorted((objects or {}).items())]
    if object_entries:
        files.append(("040000", _tree(repo, object_entries), "objects"))
    tree = _tree(repo, files)
    message = f"ssds ledger {ledger_id} #{entry['position']}\n".encode("utf-8")
    args = ["commit-tree", tree] + [x for p in parents for x in ("-p", p)]
    commit = _git(repo, args, message, _FIXED_IDENTITY).stdout.decode("ascii").strip()
    body = checkpoint_body(ledger_id, entry["position"], digest, commit, key.key_id)
    checkpoint = Checkpoint(**body, signature=key.sign(checkpoint_message(body)).hex())
    return Appended(entry["position"], commit, digest, checkpoint)


def move_ref(repo: Path, ledger_id: str, commit: str, expected: str | None, *,
             moving: Callable[[], contextlib.AbstractContextManager[Any]] = contextlib.nullcontext) -> None:
    """The one compare-and-swap of the ledger ref, from ``expected`` to ``commit``. ``moving()`` is held while the ref
    moves, and only then: Admission passes the mark's lock (Phase H HR6); a repository outside an SSDS home has none.
    Its value, the descriptors of the locks held, goes to the Git process that moves the ref.

    A Git that does not end well may have moved the ref, so the ref is read once and decides (Phase H H9R5). On return
    it names ``commit``. That this call moved it follows only for a caller that has read ``expected`` under the
    writer's lock: equal entries make equal commits, so after an ordinary refusal the ref may have named ``commit``
    before; after a kill it is taken as this call's. ``AppendFailed``: it still names ``expected``.
    ``AppendRefused``: it names another commit, or none, or cannot be read."""

    with moving() as locks:
        result = _git(repo, ["update-ref", ledger_ref(ledger_id), commit, expected or _ZERO], check=False,
                      locks=locks or ())
    if result.returncode == 0:
        return
    unknown = f"it is not known whether ledger {ledger_id} moved from {expected} to {commit}: its ref cannot be read"
    try:
        found = ledger_head(repo, ledger_id)
    except OSError as exc:
        raise AppendRefused(f"{unknown}: {exc}") from None
    if found is None:  # Git answers for a ref that it cannot read as for none: a genesis cannot tell them apart
        raise AppendRefused(unknown if expected else f"{_said(result)}; ledger {ledger_id} has no ref, or it cannot be read")
    if found == expected:
        raise AppendFailed(_said(result))
    if found != commit or result.returncode > 0:
        raise AppendRefused(f"ledger {ledger_id} moved from {expected}")


def write_checkpoint(witness: FileWitness | GitWitness, checkpoint: Checkpoint) -> None:
    """Durably retain a checkpoint: append-only, complete, fsynced; an existing checkpoint is never replaced.

    The complete checkpoint is written and fsynced in a fresh, exclusively created temporary file, then
    given its name by a hard link, which fails if the name exists, so the name only ever denotes a
    complete checkpoint (Review b341109 A-B13). An existing checkpoint of that name must be this one.
    One that has a notice is written after it, so no reader sees it without (Phase H HR17).
    """

    if isinstance(witness, GitWitness):
        _write_witness(witness, checkpoint.ledger_id, checkpoint)
        return
    folder = witness.directory(checkpoint.ledger_id)
    if checkpoint.notice is not None:
        retain(folder, Path(checkpoint.name).with_suffix(".notice").name, checkpoint.notice.encode())
    retain(folder, checkpoint.name, canonical_json(checkpoint.to_json()))


def retirement_body(ledger_id: str, last: Any) -> dict[str, Any]:
    """What the statement retiring ``ledger_id`` at ``last``, the chain's ``LINEAGE_RETIREMENT`` entry, says (§24.2)."""

    successor = last.lifecycle["fields"]["successor"]
    return {"ledger_id": ledger_id, "kind": "RETIREMENT", "last_position": last.position,
            "last_entry_digest": last.digest, "successor_ledger_id": successor["ledger_id"],
            "successor_genesis_digest": successor["genesis_digest"]}


def retirement_statement(key: HostKey, ledger_id: str, last: Any) -> RetirementStatement:
    """The statement of ``retirement_body``, signed by the Admission host key ``key`` (reading F45)."""

    body = retirement_body(ledger_id, last)
    return RetirementStatement(body, ((key.key_id, key.sign(retirement_message(body)).hex()),))


def write_retirement(witness: FileWitness | GitWitness, statement: RetirementStatement) -> None:
    """Durably retain a retirement statement at a file witness, append-only like a checkpoint: a different
    statement already there raises ``AppendFailed``."""

    if isinstance(witness, GitWitness):
        _write_witness(witness, statement.body["ledger_id"], statement)
        return
    retain(witness.directory(statement.body["ledger_id"]), RETIREMENT_FILE, canonical_json(statement.to_json()))


_WITNESS_IDENTITY = b"SSDS Witness <ssds-witness@invalid> 946684800 +0000"
_WITNESS_MESSAGE = b"\nSSDS witness append\n"


def _write_witness(witness: GitWitness, ledger_id: str, evidence: Checkpoint | RetirementStatement) -> None:
    """Preflight, append one delta, then reconcile an unsuccessful publication through the exact ref."""

    prefix = f"Git witness {witness.root}"
    try:
        ref = witness_ref(ledger_id)
    except ChainRejected as why:
        raise AppendFailed(f"{prefix} cannot be read at {witness.root}: {why}") from None
    deadline = time.monotonic() + WITNESS_TIMEOUT
    expired = f"{prefix} could not finish writing {ref}: 60-second deadline exceeded"
    requested: dict[str, bytes] | None = None
    for attempt in range(SETTLE_ATTEMPTS + 1):
        if time.monotonic() >= deadline:
            raise AppendFailed(expired)
        look = witness._look(ledger_id, deadline)
        if look.expired or time.monotonic() >= deadline:
            raise AppendFailed(expired)
        if look.issue is not None:
            if look.unavailable:
                raise AppendUnavailable(f"{prefix} could not read {ref}: {look.issue.cause}")
            raise AppendFailed(f"{prefix} cannot be read at {look.issue.file}: {look.issue.cause}")
        if look.files is None:
            raise AppendFailed(f"{prefix} does not answer")
        if requested is None:
            requested = {}
            if isinstance(evidence, Checkpoint):
                if evidence.notice is not None:
                    requested[Path(evidence.name).with_suffix(".notice").name] = evidence.notice.encode()
                requested[evidence.name] = canonical_json(evidence.to_json())
            else:
                requested[RETIREMENT_FILE] = canonical_json(evidence.to_json())
            if time.monotonic() >= deadline:
                raise AppendFailed(expired)
        missing = {}
        for name, data in requested.items():
            if name in look.files:
                if look.files[name] != data:
                    raise AppendFailed(f"{prefix} holds a different file at {ref}:{name}")
            else:
                missing[name] = data
        if not missing:
            return
        if attempt == SETTLE_ATTEMPTS:
            raise AppendFailed(f"{prefix} could not move {ref} after {SETTLE_ATTEMPTS} attempts")

        for name, data in missing.items():
            bound = witness_file_bound(name)
            if bound is not None and len(data) > bound:
                raise AppendFailed(f"{prefix} cannot retain {ref}:{name}: more than {bound} bytes")
        old = look.tip
        parent = b"" if old is None else f"parent {old}\n".encode("ascii")
        commit_tail = (b"\n" + parent + b"author " + _WITNESS_IDENTITY + b"\ncommitter " + _WITNESS_IDENTITY
                       + b"\n" + _WITNESS_MESSAGE)
        names = sorted(missing)
        tree_size = sum(len(name.encode("utf-8")) + len(b"100644 \0") + 20 for name in names)
        size = sum(map(len, missing.values())) + tree_size + len(b"tree ") + 40 + len(commit_tail)
        if size > look.left:
            raise AppendFailed(f"{prefix} cannot extend {ref}: history would exceed {WITNESS_HISTORY_BOUND} bytes")

        operation = "write a blob"
        try:
            blobs = {name: _write_witness_object(witness.root, "blob", data, deadline) for name, data in missing.items()}
            operation = "write the tree"
            data = b"".join(b"100644 " + name.encode("utf-8") + b"\0" + bytes.fromhex(blobs[name]) for name in names)
            tree = _write_witness_object(witness.root, "tree", data, deadline)
            operation = "write the commit"
            new = _write_witness_object(witness.root, "commit", b"tree " + tree.encode("ascii") + commit_tail, deadline)
            operation = "verify new objects"
            batch = _Objects(witness.root, deadline=deadline)
            try:
                if batch.witness_commit(new) != (tree, old) or batch.witness_tree(tree) != blobs:
                    raise ChainRejected("unexpected new commit or tree")
                for name, blob in blobs.items():
                    if batch.read(blob, "blob", bound=witness_file_bound(name))[1] != missing[name]:
                        raise ChainRejected("unexpected new blob")
                batch.close()
            except (ChainRejected, OSError):
                batch.abort()
                raise
        except (ChainRejected, OSError) as why:
            if isinstance(why, WitnessDeadline) or time.monotonic() >= deadline:
                raise AppendFailed(expired) from None
            error = AppendUnavailable if isinstance(why, WitnessGitUnavailable) else AppendFailed
            raise error(f"{prefix} could not {operation}: {witness_cause(str(why))}") from None

        if time.monotonic() >= deadline:
            raise AppendFailed(expired)
        try:
            outcome = witness_git(witness.root, [*_DURABLE, "update-ref", "--no-deref", ref, new, old or _ZERO],
                                  deadline, locks=witness.locks)
        except WitnessGitUnavailable as why:
            raise AppendUnavailable(f"{prefix} could not move {ref}: {why}") from None
        except (ChainRejected, OSError) as why:
            if isinstance(why, WitnessDeadline) and not why.started:
                raise AppendFailed(expired) from None
            cause = witness_cause(str(why))
        else:
            if outcome.returncode == 0:
                return
            cause = witness_git_error(outcome)

        try:
            if time.monotonic() >= deadline:
                raise ChainRejected("no time for ref read-back")
            found = witness._tip(ref, deadline)
        except (ChainRejected, OSError) as why:
            if isinstance(why, WitnessDeadline) and not why.started:
                detail = "no time for ref read-back"
            else:
                detail = "witness does not answer" if isinstance(why, WitnessUnreachable) else witness_cause(str(why))
            raise AppendFailed(f"{prefix}: it is not known whether {ref} moved from {old or 'absent'} to {new}: {detail}") from None
        if found == old:
            raise AppendFailed(f"{prefix} could not move {ref} from {old or 'absent'}: {cause}")


def _write_witness_object(repo: Path, kind: str, data: bytes, deadline: float) -> str:
    result = witness_git(repo, [*_DURABLE, "hash-object", "-w", "-t", kind, "--stdin"], deadline, data)
    if result.returncode != 0:
        raise ChainRejected(witness_git_error(result))
    oid = result.stdout.strip().decode("ascii", "replace")
    if len(oid) != 40 or not is_commit(oid):
        raise ChainRejected(f"Git returned no valid {kind} ID")
    return oid


def _holds(path: Path, data: bytes) -> bool:
    """Whether ``path`` is a regular file of exactly ``data``: opened once, and never waited for, as a pipe would be."""

    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        return stat.S_ISREG(os.fstat(descriptor).st_mode) and os.read(descriptor, len(data) + 1) == data
    finally:
        os.close(descriptor)


def retain(folder: Path, name: str, data: bytes) -> None:
    """Durably retain ``data`` at ``folder/name``, append-only (``write_checkpoint``'s discipline): an existing file
    of that name must hold exactly ``data``. ``folder`` is never made here, nor is a witness's root: a lost witness that a
    write brought back would deny what it held (Phase H HR20, H3R8)."""

    path = folder / name
    temporary = folder / f".{name}.{secrets.token_hex(8)}.tmp"
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)  # a new file only
    try:
        try:
            write_all(descriptor, data)
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        try:
            os.link(temporary, path)
        except FileExistsError:
            if path.is_symlink() or not _holds(path, data):
                raise AppendFailed(f"the witness holds a different file at {path}") from None
    finally:
        temporary.unlink(missing_ok=True)
    directory = os.open(folder, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


__all__ = ["AppendFailed", "AppendRefused", "AppendUnavailable", "Appended", "HostKey", "append_entry", "build_entry",
           "create_ledger_repository", "import_estimate", "import_commits", "move_ref", "retain", "retirement_body", "retirement_statement", "seal", "write_checkpoint", "write_retirement"]
