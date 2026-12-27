"""The Ledger Store read API: the closed schema, chain reading and verification (catalogue §3, §5.7, §21.2, §23.2).

``read_chain`` returns the authenticated chain of a ledger. A chain with a
missing or invalid signature, a key not in force or a ``prev`` mismatch is
rejected (:class:`ChainRejected`); derivation never sees it. An authenticated
entry that violates the closed schema, the entry tree layout or the agreement
of the Git commit chain puts that position and every later one into
``INTEGRITY_HALT``. An entry of an unreadable schema version ends current
assertion without being corruption. Every other fault of an authenticated entry
is a halt at its place in the chain: no value in it makes a reader raise.
"""

from __future__ import annotations

import hashlib
import json
import mmap
import os
import re
import selectors
import stat
import subprocess
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ssds.core.api.v1 import canonical_json

from .schema import (
    ACTOR_CLASSES,
    ACTOR_RE,
    CHALLENGE_TIER,
    CONSULTATION_REASONS,
    CONTROL_RE,
    HUMAN_CARRIER_PREFIX,
    KINDS,
    L8I_RULESET,
    L8KN_RULESET,
    CUTOVER_RULESET,
    JOINT_FIXTURE_SYSTEMS,
    is_subject_cutover,
    is_unit_cutover,
    is_baseline,
    is_rollback,
    is_subject_rollback,
    is_unit_rollback,
    rollback_form_refusal,
    MODE_INHERITANCE_SYSTEMS,
    LIFECYCLE_TIER,
    MEMORY_NONE_REASON,
    MEMORY_SLOTS,
    OBSERVATION_TIER,
    PEM_READER_CAUSES,
    PEM_TRIGGERS,
    RECOVERY_LIFECYCLE,
    SCHEMA_VERSION,
    SUPPORT_TIER,
    SUPPORTED_SYSTEMS,
    SYSTEM_RULESET,
    SchemaViolation,
    TARGET_TYPES,
    entry_violations,
    is_commit,
    is_digest,
    is_mode,
    is_token,
    newer_version,
    record_id,
    submits,
    transformation_id,
    record_violations,
    is_unit,
    slot_value_ok, source_links,
    missing_inventory, missing_question, missing_disposition,
    tier,
    with_id,
)
from .signatures import entry_message, human_key_id, verify_host, verify_sshsig  # noqa: F401 - authentication API
from .evolution import (active_schema, schema_after, entry_record_problems, migration_problems,
                        record_version_code, refused_before_activation)

LEDGER_REF_PREFIX = "refs/ssds/ledger/"
_OBJECT_PATH = re.compile(r"^objects/([0-9a-f]{64})\.json$")


class ChainRejected(ValueError):
    """An unauthenticated chain: derivation never runs over it."""


@dataclass(frozen=True)
class RawEntry:
    """One entry commit as stored: its parents and the files of its tree."""

    commit: str
    parents: tuple[str, ...]
    files: Mapping[str, bytes]


@dataclass(frozen=True)
class LedgerEntry:
    position: int
    commit: str
    parents: tuple[str, ...]
    entry: dict[str, Any]
    entry_json: bytes
    signature: bytes
    digest: str
    objects: Mapping[str, bytes]

    @property
    def records(self) -> list[dict[str, Any]]:
        records = self.entry.get("records")
        return list(records) if isinstance(records, list) else []

    @property
    def lifecycle(self) -> dict[str, Any] | None:
        lifecycle = self.entry.get("lifecycle")
        return lifecycle if isinstance(lifecycle, dict) else None


@dataclass(frozen=True)
class Chain:
    ledger_id: str
    entries: tuple[LedgerEntry, ...]  # every authenticated entry, in position order
    halt: int | None = None  # INTEGRITY_HALT from this position
    halt_reasons: tuple[str, ...] = ()
    unreadable: int | None = None  # an unreadable schema version from this position

    @property
    def readable_through(self) -> int:
        """The last position derivation may read: before a halt or an unreadable entry."""

        stops = [p for p in (self.halt, self.unreadable) if p is not None]
        return (min(stops) if stops else len(self.entries)) - 1

    @property
    def newer(self) -> int | None:
        """The first entry of a newer schema version than this SSDS reads, past a halt included (Phase H HR27)."""

        return next((e.position for e in self.entries if newer_version(e.entry)), None)

    @property
    def genesis(self) -> dict[str, Any] | None:
        if not self.entries or self.readable_through < 0:
            return None
        return self.entries[0].lifecycle

    def digests(self) -> list[str]:
        return [e.digest for e in self.entries]


def entry_digest(entry_json: bytes, signature: bytes) -> str:
    return "sha256:" + hashlib.sha256(entry_json + signature).hexdigest()


def lifecycle_message(ledger_id: str, position: int, prev: str, record: Mapping[str, Any]) -> bytes:
    """What the human gate signs: this ledger, this position after ``prev``, and the record."""

    identity = record_id({**record, "provenance": None})
    return f"ssds lifecycle {ledger_id} #{position} {prev} {identity}\n".encode("ascii")


def ledger_ref(ledger_id: str) -> str:
    return LEDGER_REF_PREFIX + ledger_id


def _keys_in_force(chain_so_far: Sequence[LedgerEntry]) -> tuple[dict[str, str], dict[str, int]]:
    """Admission host keys in force after the given entries, and compromise positions.

    Every action names its key by ``key.id`` and a rotation names the key it replaces by ``key.retires``, as for
    every role (Review e6ac009 B6); a stored value this reader cannot read changes no key rather than raising.
    """

    keys: dict[str, str] = {}
    compromised: dict[str, int] = {}
    for item in chain_so_far:
        lifecycle = item.lifecycle
        fields = lifecycle.get("fields") if isinstance(lifecycle, Mapping) else None
        if not isinstance(fields, Mapping):
            continue
        if lifecycle.get("kind") == "GENESIS":
            roots = fields.get("trust_roots")
            listed = roots.get("admission_keys") if isinstance(roots, Mapping) else None
            for key in listed if isinstance(listed, list) else []:
                if isinstance(key, Mapping) and isinstance(key.get("id"), str) and isinstance(key.get("public_key"), str):
                    keys[key["id"]] = key["public_key"]
            continue
        key, action = fields.get("key"), fields.get("action")
        if lifecycle.get("kind") != "KEY_LIFECYCLE" or not isinstance(key, Mapping) or key.get("role") != "ADMISSION" \
                or not isinstance(key.get("id"), str):
            continue
        if action in ("REGISTER", "ROTATE") and isinstance(key.get("public_key"), str):
            keys[key["id"]] = key["public_key"]
        old = key["id"] if action == "RETIRE" else key.get("retires") if action == "ROTATE" else None
        if isinstance(old, str):
            keys.pop(old, None)
        if action == "COMPROMISED":
            start = fields.get("from_position", item.position)
            start = start if isinstance(start, int) and not isinstance(start, bool) else 0
            compromised[key["id"]] = min(start, compromised.get(key["id"], start))  # never relaxed
    return keys, compromised


def _genesis_keys(raw: RawEntry) -> dict[str, str]:
    try:
        entry = json.loads(raw.files["entry.json"])
        roots = entry["lifecycle"]["fields"]["trust_roots"]
        return {k["id"]: k["public_key"] for k in roots.get("admission_keys", []) if isinstance(k["public_key"], str)}
    except (AttributeError, KeyError, TypeError, ValueError):
        return {}


def verify_chain(ledger_id: str, raws: Sequence[RawEntry]) -> Chain:
    """Verify stored entries in position order (first parent first)."""

    accepted: list[LedgerEntry] = []
    halt: int | None = None
    halt_reasons: tuple[str, ...] = ()
    unreadable: int | None = None
    previous_digest: str | None = None
    previous_commit: str | None = None
    for position, raw in enumerate(raws):
        entry_json = raw.files.get("entry.json")
        signature = raw.files.get("entry.sig")
        if entry_json is None or signature is None:
            raise ChainRejected(f"position {position}: entry or signature missing")
        try:
            entry = json.loads(entry_json)
        except (ValueError, RecursionError):
            raise ChainRejected(f"position {position}: entry is not JSON") from None
        if not isinstance(entry, dict):
            raise ChainRejected(f"position {position}: entry is not an object")
        trusted = accepted if halt is None else accepted[:halt]
        keys, compromised = _keys_in_force(trusted) if trusted else (_genesis_keys(raws[0]), {})
        key_id = entry.get("host_key_id")
        if not isinstance(key_id, str) or key_id not in keys:  # an unhashable value is no key (Phase G 8d re-check)
            raise ChainRejected(f"position {position}: key not in force")
        if not verify_host(keys[key_id], entry_message(entry_json), signature):
            raise ChainRejected(f"position {position}: invalid signature")
        if "prev" not in entry or entry["prev"] != previous_digest:  # a missing link is no null one (Phase H HR27)
            raise ChainRejected(f"position {position}: prev does not name the previous entry")
        digest = entry_digest(entry_json, signature)
        objects = {}
        layout_ok = True
        for path, data in raw.files.items():
            if path in ("entry.json", "entry.sig"):
                continue
            match = _OBJECT_PATH.fullmatch(path)
            if not match or hashlib.sha256(data).hexdigest() != match.group(1):
                layout_ok = False
            else:
                objects["sha256:" + match.group(1)] = data
        item = LedgerEntry(position, raw.commit, raw.parents, entry, entry_json, signature, digest, objects)
        accepted.append(item)
        previous_digest, prev_commit_was = digest, previous_commit
        previous_commit = raw.commit
        if halt is not None or unreadable is not None:
            continue
        schema = active_schema(accepted[:-1])
        problems = entry_violations(entry, schema)
        if problems == ["UNREADABLE_SCHEMA"]:
            unreadable = position
            continue
        if entry.get('schema') != schema:
            problems.append('entry schema differs from the in-force reader')
        if entry.get("ledger_id") != ledger_id or entry.get("position") != position:
            problems.append("ledger id or position does not match the chain")
        if not layout_ok:
            problems.append("the entry tree holds files outside its layout")
        if position > 0 and (not raw.parents or raw.parents[0] != prev_commit_was):
            problems.append("the Git commit chain disagrees with the prev chain")
        if key_id in compromised and position >= compromised[key_id]:
            problems.append("signed by a key declared compromised")
        records, life = item.records, item.lifecycle
        if life is not None:
            records.append(life)
        try:
            if canonical_json(entry) != entry_json:
                problems.append("entry.json is not canonical")
            for record in records:
                problems.extend(f"record: {p}" for p in entry_record_problems(record, schema, accepted[:-1]))
            if life is not None and life.get('kind') == 'SCHEMA_MIGRATION':
                system = next((e.lifecycle['fields']['system'] if e.lifecycle['kind'] == 'RULESET_ADOPTION'
                               else e.lifecycle['ruleset']['system'] for e in reversed(accepted[:-1])
                               if e.lifecycle and e.lifecycle['kind'] in ('GENESIS', 'RULESET_ADOPTION')), None)
                problems.extend(migration_problems(life, schema, system))
        except (ValueError, RecursionError) as why:  # a number that is no integer, a lone surrogate, deep nesting
            problems.append(f"no canonical JSON: {why}")
        if problems:
            halt, halt_reasons = position, tuple(problems)
    return Chain(ledger_id, tuple(accepted), halt, halt_reasons, unreadable)


# -- the Git store ------------------------------------------------------------------------


#: The options of every Git process SSDS starts outside Core (Phase G GR41; Phase H HR7, H6R1): no hook, fsmonitor,
#: replace object or commit-graph, and no transport; the ledger's one import allows itself the local one. ``content``,
#: which may not import this module, keeps the same values in ``content/git.py``.
HARDENED = ["-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=", "-c", "core.useReplaceRefs=false",
            "-c", "core.commitGraph=false", "-c", "protocol.allow=never"]


def git_environment(extra: Mapping[str, str] | None = None) -> dict[str, str]:
    """The one environment of those processes: no ``HOME``, no user or system configuration, no terminal prompt, no
    replace objects, graft or shallow file, and no transport, whatever the repository's own configuration allows."""

    keep = {name: value for name, value in os.environ.items() if name in ("PATH", "SYSTEMROOT")}
    absent = os.path.join(os.devnull, "absent")
    return {**keep, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": absent,
            "GIT_SHALLOW_FILE": absent, "GIT_ALLOW_PROTOCOL": "", **(extra or {})}


def _git(repo: Path, args: list[str], data: bytes | None = None, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    result = subprocess.run(  # noqa: S603 - fixed argv
        ["git", *HARDENED, "-C", str(repo), *args], input=data, capture_output=True, check=False,
        env=git_environment(),
    )
    if check and result.returncode != 0:
        raise ChainRejected(result.stderr.decode("utf-8", "replace").strip() or f"git ended with {result.returncode}")
    return result


def ledger_head(repo: Path, ledger_id: str) -> str | None:
    """The authoritative replica's ledger ref, or None when it does not exist."""

    result = _git(repo, ["rev-parse", "--verify", "--quiet", ledger_ref(ledger_id) + "^{commit}"], check=False)
    return result.stdout.decode("ascii").strip() if result.returncode == 0 else None


# A local witness uses a separate bounded mode. The authoritative ledger's Git I/O and parsing stay as they are.
WITNESS_HISTORY_BOUND = 64 << 20
WITNESS_TIMEOUT = 60
_WITNESS_IDLE = 10
_WITNESS_DIAGNOSTIC = 2048
_WITNESS_OID = re.compile(rb"[0-9a-f]{40}")
_WITNESS_REF = "refs/ssds/witness/"


def witness_cause(message: bytes | str) -> str:
    """A bounded, single-line diagnostic."""

    if isinstance(message, bytes):
        message = message[:_WITNESS_DIAGNOSTIC].decode("utf-8", "backslashreplace")
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in message.strip()[:_WITNESS_DIAGNOSTIC])


class WitnessUnreachable(ChainRejected):
    """A location without a store to observe."""


class WitnessGitUnavailable(ChainRejected):
    """Git could not start, so no Git operation took place."""


class WitnessMetadata(ChainRejected):
    """Preflight or exact-ref failure at a known path."""

    def __init__(self, path: Path, cause: str) -> None:
        super().__init__(cause)
        self.path = path


class WitnessDeadline(TimeoutError):
    """The shared operation budget, including child cleanup, is exhausted."""

    def __init__(self, *, started: bool = False) -> None:
        super().__init__("git timed out")
        self.started = started


def _witness_time(deadline: float) -> None:
    if time.monotonic() >= deadline:
        raise WitnessDeadline()


class _WitnessProcess:
    """One Git child, sharing the operation deadline and draining diagnostics while it exchanges bytes."""

    def __init__(self, repo: Path, args: Sequence[str], deadline: float, locks: Sequence[int] = ()) -> None:
        _witness_time(deadline - 0.2)
        try:
            self.selector = selectors.DefaultSelector()
        except OSError as why:
            raise WitnessGitUnavailable(witness_cause(why.strerror or type(why).__name__)) from None
        try:
            self.process = subprocess.Popen(  # noqa: S603 - fixed Git and explicit repository
                # A multi-pack index names its packs by path, "../" included: it could supply another store's objects.
                ["git", *HARDENED, "-c", "core.multiPackIndex=false", "--git-dir", str(repo), *args],
                env=git_environment({"GIT_ALLOC_LIMIT": "64m"}), pass_fds=tuple(locks),
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0,
            )
        except OSError as why:
            self.selector.close()
            raise WitnessGitUnavailable(witness_cause(why.strerror or type(why).__name__)) from None
        self.deadline = deadline
        self.progress = time.monotonic()
        self.diagnostic = bytearray()
        self.output = bytearray()
        self.stdin, self.stdout, self.stderr = self.process.stdin, self.process.stdout, self.process.stderr
        assert self.stdin is not None and self.stdout is not None and self.stderr is not None
        try:
            for pipe in (self.stdin, self.stdout, self.stderr):
                os.set_blocking(pipe.fileno(), False)
            self.selector.register(self.stdout, selectors.EVENT_READ)
            self.selector.register(self.stderr, selectors.EVENT_READ)
        except OSError:
            self.cleanup()
            raise

    def _remaining(self) -> float:
        # Leave a small portion of the total deadline for termination and reap.
        now = time.monotonic()
        total = self.deadline - now - 0.2
        idle = self.progress + _WITNESS_IDLE - now
        if total <= 0:
            raise WitnessDeadline(started=True)
        if idle <= 0:
            raise TimeoutError("git timed out")
        return min(total, idle)

    def _exchange(self, output_limit: int, data: memoryview | None = None) -> memoryview | None:
        events = self.selector.select(self._remaining())
        for key, _events in events:
            pipe = key.fileobj
            assert not isinstance(pipe, int)
            if pipe is self.stdin:
                assert data is not None
                try:
                    data = data[os.write(pipe.fileno(), data[:65536]):]
                except BrokenPipeError:
                    data = data[len(data):]
                except BlockingIOError:
                    continue
                self.progress = time.monotonic()
                continue
            count = min(65536, output_limit - len(self.output)) if pipe is self.stdout else 65536
            if not count:
                continue
            try:
                chunk = os.read(pipe.fileno(), count)
            except BlockingIOError:
                continue
            self.progress = time.monotonic()
            if not chunk:
                self.selector.unregister(pipe)
                pipe.close()
            elif pipe is self.stdout:
                self.output.extend(chunk)
            else:
                self.diagnostic.extend(chunk[:_WITNESS_DIAGNOSTIC - len(self.diagnostic)])
        return data

    def write(self, data: bytes) -> None:
        rest = memoryview(data)
        if not rest:
            return
        self.selector.register(self.stdin, selectors.EVENT_WRITE)
        try:
            while rest:
                rest = self._exchange(4097, rest)
                assert rest is not None
                if len(self.output) > 4096:
                    raise ChainRejected("excess Git output")
        finally:
            self.selector.unregister(self.stdin)

    def header(self) -> bytes:
        while b"\n" not in self.output:
            if self.stdout.closed or len(self.output) >= 128:
                raise ChainRejected(witness_cause(bytes(self.diagnostic)) or "invalid Git batch header")
            self._exchange(128)
        end = self.output.index(b"\n") + 1
        header = bytes(self.output[:end])
        del self.output[:end]
        return header

    def read(self, size: int) -> bytes:
        while len(self.output) < size:
            if self.stdout.closed:
                raise ChainRejected(witness_cause(bytes(self.diagnostic)) or "truncated Git batch object")
            self._exchange(size)
        data = bytes(self.output[:size])
        del self.output[:size]
        return data

    def finish(self, limit: int) -> subprocess.CompletedProcess[bytes]:
        self.stdin.close()
        while self.selector.get_map():
            if len(self.output) > limit:
                raise ChainRejected("excess Git output")
            self._exchange(limit + 1)
        try:
            code = self.process.wait(timeout=self._remaining())
        except subprocess.TimeoutExpired:
            if time.monotonic() >= self.deadline - 0.2:
                raise WitnessDeadline(started=True) from None
            raise TimeoutError("git timed out") from None
        return subprocess.CompletedProcess(self.process.args, code, bytes(self.output), bytes(self.diagnostic))

    def cleanup(self) -> None:
        try:
            if self.process.poll() is None:
                self.process.terminate()
                try:
                    # Git removes its lock files on SIGTERM; what is left of the budget covers a kill and the reap.
                    self.process.wait(timeout=max(0, min(1, self.deadline - time.monotonic() - 0.1)))
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    try:
                        self.process.wait(timeout=max(0.01, self.deadline - time.monotonic()))
                    except subprocess.TimeoutExpired:
                        raise TimeoutError("git timed out") from None
        finally:
            self.selector.close()
            for pipe in (self.stdin, self.stdout, self.stderr):
                pipe.close()


def witness_git(repo: Path, args: Sequence[str], deadline: float, data: bytes = b"",
                locks: Sequence[int] = (), limit: int = 4096) -> subprocess.CompletedProcess[bytes]:
    child = _WitnessProcess(repo, args, deadline, locks)
    try:
        child.write(data)
        return child.finish(limit)
    finally:
        child.cleanup()


def witness_git_error(result: subprocess.CompletedProcess[bytes]) -> str:
    return witness_cause(result.stderr) or f"git ended with status {result.returncode} and no message"


def witness_ref(ledger_id: str) -> str:
    if not is_unit(ledger_id):
        raise ChainRejected("invalid ledger ID for a Git ref")
    ref = _WITNESS_REF + ledger_id
    if not _valid_ref_name(ref.encode("ascii")):
        raise ChainRejected("invalid ledger ID for a Git ref")
    return ref


def _witness_config(data: bytes) -> str | None:
    """Reason to refuse a config outside the literal bare files-format grammar."""

    allowed = {("core", "repositoryformatversion"): {b"0"}, ("core", "bare"): {b"true"},
               ("core", "sharedrepository"): {b"0", b"1", b"2"}}
    allowed.update({("core", key): {b"true", b"false"} for key in
                    ("filemode", "ignorecase", "precomposeunicode", "symlinks")})
    allowed.update({("receive", key): {b"true", b"false"} for key in ("denynonfastforwards", "denydeletes")})
    seen = set()
    section = ""
    if not data.isascii() or b"\0" in data:
        return "configuration contains non-ASCII bytes or NUL"
    for raw in data.split(b"\n"):
        line = raw.strip(b" \t\r")
        if line.endswith(b"\\"):
            return "configuration continuation"
        if not line or line.startswith(b"#"):
            continue
        if line.lower() in (b"[core]", b"[receive]"):
            section = line[1:-1].decode("ascii").lower()
            continue
        match = re.fullmatch(rb"([A-Za-z]+)[ \t]*=[ \t]*([A-Za-z0-9]+)", line)
        if not match:
            return "configuration is not a literal key = value"
        key = section, match[1].decode("ascii").lower()
        if key not in allowed:
            return "configuration key outside the allowed list"
        if key in seen:
            return "duplicate configuration key"
        if match[2] not in allowed[key]:
            return "configuration value outside the allowed list"
        seen.add(key)
    if not {("core", "bare"), ("core", "repositoryformatversion")} <= seen:
        return "configuration does not declare a bare files-format store"
    return None


def _witness_git_path(path: Path, *, missing: bool = False) -> os.stat_result | None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        if missing:
            return None
        raise WitnessMetadata(path, "missing store metadata") from None
    except OSError as why:
        raise WitnessMetadata(path, witness_cause(why.strerror or type(why).__name__)) from None
    if not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
        raise WitnessMetadata(path, "symbolic link or special file")
    return info


def witness_preflight(repo: Path, deadline: float, read_whole: Callable[[Path, int], bytes]) -> None:
    """Check a stable, local store without asking Git to discover or interpret it."""

    if not repo.is_absolute():
        raise WitnessMetadata(repo, "witness path is not absolute")
    for path in (*reversed(repo.parents), repo):
        _witness_time(deadline)
        info = _witness_git_path(path, missing=True)
        if info is None or not stat.S_ISDIR(info.st_mode):
            raise WitnessUnreachable("witness does not answer")
    markers = {"HEAD", "objects", "refs"}
    metadata = markers | {"config", "packed-refs", "logs", "commondir", ".git", "reftable"}
    try:
        with os.scandir(repo) as entries:
            names = set()
            for item in entries:
                _witness_time(deadline)
                if item.name in metadata:
                    names.add(item.name)
    except OSError as why:
        raise WitnessMetadata(repo, witness_cause(why.strerror or type(why).__name__)) from None
    if not names:
        raise WitnessUnreachable("witness does not answer")
    for forbidden in ("commondir", ".git", "reftable"):
        if forbidden in names:
            raise WitnessMetadata(repo / forbidden, "conflicting Git metadata")
    if not markers <= names:
        raise WitnessMetadata(repo / min(markers - names), "partial store layout")
    for name in ("HEAD", "config"):
        path = repo / name
        try:
            data = read_whole(path, 65536 if name == "config" else 4096)
        except OSError as why:
            raise WitnessMetadata(path, witness_cause(why.strerror or type(why).__name__)) from None
        if name == "config":
            why = _witness_config(data)
            if why:
                raise WitnessMetadata(path, why)
        else:
            head = data.removesuffix(b"\n")
            symbolic = head.startswith(b"ref: refs/heads/") and _valid_ref_name(head[5:])
            if not symbolic and not _WITNESS_OID.fullmatch(head):
                raise WitnessMetadata(path, "invalid bare HEAD")

    for name in ("objects", "refs", "logs"):
        top = repo / name
        root = _witness_git_path(top, missing=name == "logs")
        if root is None:
            continue
        if not stat.S_ISDIR(root.st_mode):
            raise WitnessMetadata(top, "not a store directory")
        stack = [top]
        while stack:
            directory = stack.pop()
            try:
                with os.scandir(directory) as entries:
                    for entry in entries:
                        _witness_time(deadline)
                        path = Path(entry.path)
                        if directory == top / "info" and name == "objects" and entry.name in (
                                "alternates", "http-alternates"):
                            raise WitnessMetadata(path, "alternate object store")
                        temporary = name == "objects" or (name == "refs" and entry.name.endswith(".lock"))
                        info = _witness_git_path(path, missing=temporary)
                        if info is None:
                            continue
                        if stat.S_ISDIR(info.st_mode):
                            stack.append(path)
                        elif name == "logs" and info.st_nlink != 1:
                            raise WitnessMetadata(path, "hard-linked reflog")
            except FileNotFoundError:
                if name != "objects":
                    raise WitnessMetadata(directory, "missing store metadata") from None
            except OSError as why:
                raise WitnessMetadata(directory, witness_cause(why.strerror or type(why).__name__)) from None
    _witness_time(deadline)


def _valid_ref_name(name: bytes) -> bool:
    return (name.startswith(b"refs/") and not name.endswith((b".", b"/")) and b".." not in name
            and b"@{" not in name and all(not part.startswith(b".") and not part.endswith(b".lock") and part
                                        for part in name.split(b"/"))
            and not any(c < 33 or c == 127 or c in b"~^:?*[\\" for c in name))


def _packed_witness_ref(repo: Path, ref: str, deadline: float) -> str | None:
    path = repo / "packed-refs"
    seen = set()
    result = None
    try:
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as packed:
            if not stat.S_ISREG(os.fstat(packed.fileno()).st_mode):
                raise WitnessMetadata(path, "invalid packed-refs")
            can_peel = False
            ordered = False
            previous = b""
            first = True
            while line := packed.readline(65536):
                _witness_time(deadline)
                if not line.endswith(b"\n"):
                    raise WitnessMetadata(path, "invalid packed-refs")
                header, first = first, False
                if header and line.startswith(b"# pack-refs with:"):
                    if not re.fullmatch(rb"# pack-refs with:(?: [A-Za-z-]+)* *\n", line):
                        raise WitnessMetadata(path, "invalid packed-refs")
                    ordered = b"sorted" in line.split()[3:]
                    continue
                if line.startswith(b"^") and can_peel and _WITNESS_OID.fullmatch(line[1:-1]):
                    can_peel = False
                    continue
                oid, separator, name = line[:-1].partition(b" ")
                if (not separator or not _WITNESS_OID.fullmatch(oid) or not _valid_ref_name(name)
                        or name in seen or (ordered and name <= previous)):
                    raise WitnessMetadata(path, "invalid packed-refs")
                seen.add(name)
                previous = name
                can_peel = True
                if name == ref.encode("ascii"):
                    result = oid.decode("ascii")
    except FileNotFoundError:
        return None
    except OSError as why:
        raise WitnessMetadata(path, witness_cause(why.strerror or type(why).__name__)) from None
    return result


def witness_tip(repo: Path, ref: str, deadline: float, attempts: int,
                read_whole: Callable[[Path, int], bytes]) -> str | None:
    """Prove the exact direct ref or its absence with local metadata and Git's view."""

    path = repo / ref
    cause = ""
    for _attempt in range(attempts):
        _witness_time(deadline)
        for directory in (repo / "refs", repo / "refs/ssds", repo / "refs/ssds/witness"):
            info = _witness_git_path(directory, missing=directory != repo / "refs")
            if info is not None and not stat.S_ISDIR(info.st_mode):
                raise WitnessMetadata(directory, "not a ref directory")
        packed = _packed_witness_ref(repo, ref, deadline)
        try:
            loose = read_whole(path, 128)
        except FileNotFoundError:
            loose = None
        except OSError as why:
            raise WitnessMetadata(path, witness_cause(why.strerror or type(why).__name__)) from None
        if loose is not None:
            if loose.startswith(b"ref:"):
                raise WitnessMetadata(path, "symbolic witness ref")
            if not re.fullmatch(rb"[0-9a-f]{40}\n?", loose):
                raise WitnessMetadata(path, "invalid loose witness ref")
            expected = loose.rstrip(b"\n").decode("ascii")
        else:
            expected = packed
        args = ["show-ref", "--verify", "--quiet" if expected is None else "--hash", ref]
        result = witness_git(repo, args, deadline)
        if not result.stderr:
            if expected is None and result.returncode == 1 and not result.stdout:
                return None
            if expected is not None and result.returncode == 0 and result.stdout == expected.encode("ascii") + b"\n":
                return expected
        failed = result.stderr or result.returncode not in (0, 1)
        cause = witness_git_error(result) if failed else "Git and witness ref metadata disagree"
    raise WitnessMetadata(path, cause)


class _Objects:
    """One ``git cat-file --batch`` process answering every object read of a chain read, in request order.

    A process per commit, tree and file made a chain read cost about four process starts per entry (Phase F cost
    inquiry: 3,089 starts in one study iteration's three reads). The bytes are Git's stored bytes, as before; a
    missing object or one of another type rejects the chain as the per-object reads' failure did.
    """

    def __init__(self, repo: Path, *, deadline: float | None = None) -> None:
        self._deadline = deadline
        self._bounded = None if deadline is None else _WitnessProcess(repo, ["cat-file", "--batch"], deadline)
        self.left = WITNESS_HISTORY_BOUND
        self._stderr: bytes | None = None
        if self._bounded is not None:
            return
        self._process = subprocess.Popen(  # noqa: S603 - fixed argv
            ["git", *HARDENED, "-C", str(repo), "cat-file", "--batch"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=git_environment(),
        )

    def read(self, name: str, kind: str, *, bound: int | None = None) -> tuple[str, bytes]:
        """The full identity and content of object ``name``, which must be of type ``kind``."""

        if self._bounded is not None:
            return self._read_bounded(name, kind, bound)
        if "\n" in name or "\0" in name:
            raise ChainRejected(f"not an object name: {name!r}")
        stdin, stdout = self._process.stdin, self._process.stdout
        assert stdin is not None and stdout is not None
        try:
            stdin.write(name.encode("utf-8") + b"\n")
            stdin.flush()
        except BrokenPipeError:
            raise self._failure() from None
        header = stdout.readline()
        if not header.endswith(b"\n"):
            raise self._failure()
        fields = header[:-1].decode("utf-8", "replace").split(" ")
        if len(fields) != 3 or not fields[2].isdigit():
            raise ChainRejected(f"{name}: {' '.join(fields[1:]) or 'unreadable'}")
        if fields[1] != kind:
            raise ChainRejected(f"{name}: a {fields[1]}, not a {kind}")
        size = int(fields[2])
        data = stdout.read(size + 1)
        if len(data) != size + 1 or not data.endswith(b"\n"):
            raise self._failure()
        return fields[0], data[:-1]

    def _read_bounded(self, name: str, kind: str, bound: int | None) -> tuple[str, bytes]:
        child = self._bounded
        assert child is not None
        oid = name.encode("ascii")
        if not _WITNESS_OID.fullmatch(oid):
            raise ChainRejected("not a full witness object ID")
        child.write(oid + b"\n")
        fields = child.header().rstrip(b"\n").split(b" ")
        if len(fields) != 3 or fields[0] != oid or fields[1] != kind.encode("ascii") or not fields[2].isdigit():
            raise ChainRejected(f"{name}: missing or invalid {kind} header")
        size = int(fields[2])
        if bound is not None and size > bound:
            raise ChainRejected(f"{name}: more than {bound} bytes")
        if size > self.left:
            raise ChainRejected(f"{name}: history exceeds {WITNESS_HISTORY_BOUND} bytes")
        framed = child.read(size + 1)
        if not framed.endswith(b"\n"):
            raise ChainRejected(f"{name}: invalid Git batch object terminator")
        digest = hashlib.sha1(f"{kind} {size}\0".encode("ascii"), usedforsecurity=False)
        digest.update(memoryview(framed)[:-1])
        if digest.hexdigest() != name:
            raise ChainRejected(f"{name}: {kind} bytes do not match their object ID")
        self.left -= size
        return name, framed[:-1]

    def witness_commit(self, oid: str) -> tuple[str, str | None]:
        """The tree and first parent of a stored Git commit."""

        data = self.read(oid, "commit")[1]
        split = data.find(b"\n\n")
        if split < 0:
            raise ChainRejected(f"{oid}: invalid commit header")
        lines = iter(data[:split].split(b"\n"))
        first = next(lines)
        if not first.startswith(b"tree ") or not _WITNESS_OID.fullmatch(first[5:]):
            raise ChainRejected(f"{oid}: invalid commit tree")
        parent = None
        line = next(lines, b"")
        while line.startswith(b"parent "):
            if not _WITNESS_OID.fullmatch(line[7:]):
                raise ChainRejected(f"{oid}: invalid commit parent")
            if parent is None:
                parent = line[7:].decode("ascii")
            line = next(lines, b"")
        ident = rb"[^\0\n<>]* <[^\0\n<>]*> [0-9]+ [+-][0-9]{4}"
        if not re.fullmatch(b"author " + ident, line) or not re.fullmatch(b"committer " + ident, next(lines, b"")):
            raise ChainRejected(f"{oid}: invalid commit identity")
        for line in lines:
            if not (line.startswith(b" ") or re.fullmatch(rb"[A-Za-z0-9-]+ [^\0]*", line)):
                raise ChainRejected(f"{oid}: invalid commit header")
            if line.partition(b" ")[0] in (b"tree", b"parent", b"author", b"committer"):
                raise ChainRejected(f"{oid}: repeated commit header")
        return first[5:].decode("ascii"), parent

    def witness_tree(self, oid: str) -> dict[str, str]:
        """The valid flat regular files in a tree. Ignore other entries, including subtrees."""

        files = {}
        seen = set()
        for mode, raw, blob in self._entries(oid, b""):
            if raw in seen:
                raise ChainRejected(f"{oid}: repeated witness tree name")
            seen.add(raw)
            if mode & 0o170000 != 0o100000 or b"/" in raw:
                continue
            try:
                name = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue
            files[name] = blob
        return files

    def _entries(self, tree: str, prefix: bytes) -> list[tuple[int, bytes, str]]:
        """``(mode, full path, identity)`` of each entry of ``tree``, in stored order; malformed entries reject
        the chain, as ``ls-tree`` refused them (an empty name, a mode outside octal digits, a truncated identity)."""

        oid, data = self.read(tree, "tree")
        width = len(oid) // 2
        out = []
        index = 0
        while index < len(data):
            space = data.find(b" ", index)
            nul = data.find(b"\0", space + 1) if space >= 0 else -1
            mode = data[index:space] if space >= 0 else b""
            if (nul < 0 or nul == space + 1 or nul + 1 + width > len(data) or not mode
                    or (self._bounded is not None and len(mode) > 6)
                    or any(digit not in b"01234567" for digit in mode)):
                raise ChainRejected(f"tree {oid} is corrupt")
            if self._deadline is not None:
                _witness_time(self._deadline)
            out.append((int(mode, 8), prefix + data[space + 1 : nul], data[nul + 1 : nul + 1 + width].hex()))
            index = nul + 1 + width
        return out

    def tree_files(self, tree: str) -> dict[str, bytes]:
        """Every file of ``tree`` and its subtrees, at its full path, in ``ls-tree -r`` order (depth first, a
        subtree in its place). An explicit stack: a nesting depth is not bounded by Python's recursion limit."""

        files: dict[str, bytes] = {}
        stack = [iter(self._entries(tree, b""))]
        while stack:
            entry = next(stack[-1], None)
            if entry is None:
                stack.pop()
                continue
            mode, path, oid = entry
            if mode & 0o170000 == 0o040000:
                stack.append(iter(self._entries(oid, path + b"/")))
            else:  # a submodule's commit is no blob and rejects the chain, as ``cat-file blob`` did
                files[path.decode("utf-8", "surrogateescape")] = self.read(oid + "^{blob}", "blob")[1]
        return files

    def _failure(self) -> ChainRejected:
        return ChainRejected(self.close().decode("utf-8", "replace").strip() or "git cat-file ended")

    def close(self) -> bytes:
        """End the process (it ends at the end of its input); its error output."""

        if self._stderr is None:
            if self._bounded is not None:
                try:
                    result = self._bounded.finish(0)
                    self._stderr = result.stderr
                    if result.returncode:
                        raise ChainRejected(witness_git_error(result))
                finally:
                    self._bounded.cleanup()
            else:
                self._stderr = self._process.communicate()[1]
        return self._stderr

    def abort(self) -> None:
        """Stop a bounded batch child after a rejected response."""

        assert self._bounded is not None
        try:
            self._bounded.cleanup()
        except TimeoutError:
            pass  # Preserve the primary failure if the kernel cannot finish reaping the child.


def read_raw(repo: Path, head: str) -> list[RawEntry]:
    """The entry chain ending at ``head``, oldest first: each entry's first parent until the genesis entry, which has no
    parent, or ``position`` 0 and a null ``prev``; one without a ``prev`` ends no walk (Phase H HR27)."""

    raws: list[RawEntry] = []
    commit: str | None = head
    objects = _Objects(repo)
    try:
        while commit is not None:
            header = objects.read(commit + "^{commit}", "commit")[1].decode("utf-8", "replace")
            lines = header.split("\n\n", 1)[0].splitlines()
            parents = tuple(line.split()[1] for line in lines if line.startswith("parent "))
            trees = [line.split()[1] for line in lines[:1] if line.startswith("tree ")]  # Git reads the first line
            if not trees:  # Git's own parse in the ``^{commit}`` peel refuses a malformed tree line
                raise ChainRejected(f"commit {commit} names no tree")
            files = objects.tree_files(trees[0])
            raws.append(RawEntry(commit, parents, files))
            try:
                parsed = json.loads(files.get("entry.json", b"{}"))
            except (ValueError, RecursionError):
                parsed = None
            first = isinstance(parsed, dict) and parsed.get("position") == 0 and parsed.get("prev", ...) is None
            if first or not parents or len(raws) > 10_000_000:  # verify_chain refuses the rest
                break
            commit = parents[0]
    finally:
        objects.close()
    raws.reverse()
    return raws


def entry_commits(repo: Path, ledger_id: str) -> list[str]:
    """Every entry commit of ``ledger_id`` among the objects that ``repo`` holds, whether a ref reaches it or not: its
    message is an entry's, and its tree names an entry's files (Phase H H4R2); a product may have a commit of that message.
    A listing or an object that cannot be read rejects, and so does a pack that Git cannot verify by its index: the
    listing leaves out a pack without a usable one and says nothing. Where no file stands under ``objects/`` there is
    none, and Git is not asked: the folder may not be a repository yet."""

    def unlisted(why: OSError) -> None:
        if not isinstance(why, FileNotFoundError):
            raise why

    if not any(names for _, _, names in os.walk(repo / "objects", onerror=unlisted)):
        return []
    packs = repo.resolve() / "objects" / "pack"
    for pack in sorted({path.with_suffix(".pack") for kind in ("*.pack", "*.idx") for path in packs.glob(kind)}):
        _git(repo, ["verify-pack", str(pack)])
    listed = [line.split() for line in _git(repo, ["cat-file", "--batch-all-objects", "--batch-check"]).stdout.splitlines()]
    if any(len(fields) != 3 for fields in listed):
        raise ChainRejected("an object of the repository cannot be read")
    message, found = re.compile(rb"ssds ledger %s #[0-9]+\n" % re.escape(ledger_id).encode("ascii")), []
    objects = _Objects(repo)
    try:
        for name in (oid.decode("ascii") for oid, kind, _ in listed if kind == b"commit"):
            header, _, said = objects.read(name, "commit")[1].partition(b"\n\n")
            if message.fullmatch(said):
                tree = re.match(rb"tree ([0-9a-f]+)\n", header)
                if tree is None:
                    raise ChainRejected(f"commit {name} names no tree")
                names = {path for _, path, _ in objects._entries(tree[1].decode("ascii"), b"")}
                if names & {b"entry.json", b"entry.sig"}:
                    found.append(name)
    finally:
        objects.close()
    return found


# -- what a damaged repository still holds (Phase H HR31) ----------------------------------


@dataclass(frozen=True)
class Remnant:
    """An entry found in a damaged repository: it names the ledger and is signed by an Admission key of its genesis.
    Nothing else about it is proved, its place included. ``entry`` is empty where the signed bytes are no JSON object."""

    commit: str
    parents: tuple[str, ...]
    digest: str
    entry: Mapping[str, Any]

    @property
    def position(self) -> Any:
        return self.entry.get("position")


def stored_files(repo: Path) -> dict[str, tuple[int, ...]] | None:
    """Every file and folder of ``repo`` with its size, time and number, or None where nothing is there. Git answers for an
    object it may not open as for none, so each file is opened and each folder listed, the parent too: ``OSError`` where
    one cannot be."""

    def told(why: OSError) -> None:
        raise why

    if not repo.parent.exists() or repo.name not in os.listdir(repo.parent):
        return None
    found = {}
    for folder, _, names in os.walk(repo, onerror=told):
        for path in (folder, *(os.path.join(folder, name) for name in names)):
            descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                info = os.fstat(descriptor)
            finally:
                os.close(descriptor)
            found[path] = (info.st_size, info.st_mtime_ns, info.st_ino)
    return found


def stored_ref(repo: Path, ledger_id: str) -> str | None:
    """What stands in ``repo`` for the ledger ref, whatever it is, or None where nothing does. Git is not asked: it says
    "none" for one it cannot read."""

    ref = ledger_ref(ledger_id)
    try:
        return (repo / ref).read_bytes()[:200].decode("utf-8", "backslashreplace").strip()
    except FileNotFoundError:
        pass
    try:
        lines = (repo / "packed-refs").read_bytes().decode("utf-8", "backslashreplace").splitlines()
    except FileNotFoundError:
        return None
    return next((line.partition(" ")[0] for line in lines if line.partition(" ")[2] == ref), None)


def unusable_packs(repo: Path) -> list[str]:
    """Each pack of ``repo`` that Git cannot use, with the reason. Git passes over one without a sound index and says
    nothing, and calls every object missing in one that is not its index's."""

    folder, out = repo / "objects" / "pack", []
    for pack in sorted({path.with_suffix(".pack") for kind in ("*.pack", "*.idx") for path in folder.glob(kind)}):
        index = pack.with_suffix(".idx")
        if not index.exists():
            out.append(f"{pack} has no index")
            continue
        listed = index.read_bytes()
        table = 8 if listed[:4] == b"\xfftOc" else 0  # version 2 has a header before its table
        if table and listed[4:8] != b"\0\0\0\2":
            out.append(f"the index of {pack} is of a version that Git does not know")
            continue
        if len(listed) < table + 1064 or hashlib.sha1(listed[:-20], usedforsecurity=False).digest() != listed[-20:]:
            out.append(f"the index of {pack} is damaged")
            continue
        if not pack.exists():
            out.append(f"{index} has no pack")
            continue
        with open(pack, "rb") as opened:
            head, size = opened.read(12), opened.seek(0, os.SEEK_END)
            opened.seek(max(size - 20, 0))
            end = opened.read()
        if size < 32 or head[:4] != b"PACK" or head[4:8] not in (b"\0\0\0\2", b"\0\0\0\3") \
                or head[8:] != listed[table + 1020: table + 1024] or end != listed[-40:-20]:
            out.append(f"{pack} does not match its index")
    return out


def torn_packs(repo: Path) -> int:
    """How many packs of ``repo`` have not the bytes of their own checksum. Git reads on in one and says nothing, even where
    an object has become one of another kind."""

    torn = 0
    for path in (repo / "objects" / "pack").glob("*.pack"):
        with open(path, "rb") as opened, mmap.mmap(opened.fileno(), 0, access=mmap.ACCESS_READ) as data:
            summed = hashlib.sha1(usedforsecurity=False)
            for at in range(0, len(data) - 20, 1 << 20):
                summed.update(data[at: min(at + (1 << 20), len(data) - 20)])
            torn += summed.digest() != data[-20:]
    return torn


class _Remains:
    """Object reads from a damaged repository: one that is missing or broken gives None, is noted in ``broken``, and stops
    nothing."""

    def __init__(self, repo: Path) -> None:
        self.repo, self.broken, self._objects = repo, set(), None

    def _asked(self, name: str, ask: Callable[[_Objects], Any]) -> Any:
        self._objects = self._objects or _Objects(self.repo)
        try:
            return ask(self._objects)
        except ChainRejected:  # Git may have ended, or not have been read to the end of its answer
            self.close()
            self.broken.add(name)
            return None

    def read(self, name: str, kind: str) -> bytes | None:
        return self._asked(name, lambda objects: objects.read(name, kind)[1])

    def files(self, tree: str) -> dict[bytes, tuple[int, str]]:
        return {path: (mode, oid) for mode, path, oid in self._asked(tree, lambda o: o._entries(tree, b"")) or ()}

    def close(self) -> None:
        if self._objects is not None:
            self._objects.close()
            self._objects = None


def remnants(repo: Path, ledger_id: str, keys: Mapping[str, str], ref: str | None = None, starts: Iterable[str] = (),
             every: bool | None = None) -> tuple[dict[str, Remnant], set[str]]:
    """The entries by commit that can still be read in ``repo``, and the objects found missing or broken. Looked at is
    every commit that the commit ``ref`` and each of ``starts`` that is there lead to, over every gap that lets the walk go
    on. Where ``ref`` is None or does not read as an entry, nothing says what the ledger's ref reached: then every commit
    that ``repo`` holds is looked at (SD-434), unless ``every`` says otherwise."""

    look, found, seen = _Remains(repo), {}, set()

    def kind(oid: str) -> bytes | None:
        # it says "missing" and succeeds for an object that is missing or broken, so a failure is no answer: it refuses
        said = _git(repo, ["cat-file", "--batch-check=%(objecttype)"], oid.encode("ascii") + b"\n").stdout.strip()
        return None if said.endswith(b" missing") else said

    def walk(waiting: list[str]) -> None:
        while waiting:
            commit = waiting.pop()
            if commit in seen:
                continue
            seen.add(commit)
            lines = (look.read(commit, "commit") or b"").partition(b"\n\n")[0].decode("ascii", "replace").split("\n")
            parents = tuple(line[7:] for line in lines if line.startswith("parent ") and is_commit(line[7:]))
            waiting += parents
            files = look.files(lines[0][5:]) if lines[0].startswith("tree ") else {}
            if not files.keys() >= {b"entry.json", b"entry.sig"}:
                continue
            for _, oid in look.files(files[b"objects"][1]).values() if b"objects" in files else ():
                look.read(oid, "blob")
            entry_json, signature = (look.read(files[name][1], "blob") for name in (b"entry.json", b"entry.sig"))
            if entry_json is None or signature is None \
                    or not any(verify_host(key, entry_message(entry_json), signature) for key in keys.values()):
                continue
            try:
                entry = json.loads(entry_json)
            except (ValueError, RecursionError):
                entry = None
            entry = entry if isinstance(entry, dict) else {}
            if not entry or entry.get("ledger_id") == ledger_id:
                found[commit] = Remnant(commit, parents, entry_digest(entry_json, signature), entry)

    try:
        what = None if ref is None else kind(ref)
        if ref is not None and what is None:
            look.broken.add(ref)
        walk([oid for oid in starts if kind(oid) == b"commit"] + ([ref] if what == b"commit" else []))
        if every or every is None and ref not in found:
            listed = [line.split() for line in _git(repo, ["cat-file", "--batch-all-objects", "--batch-check"]
                                                    ).stdout.decode("ascii", "replace").splitlines()]
            look.broken.update(fields[0] for fields in listed if len(fields) != 3)
            walk([fields[0] for fields in listed if len(fields) == 3 and fields[1] == "commit"])
    finally:
        look.close()
    return found, look.broken


def reachable(repo: Path, commit: str) -> frozenset[str]:
    """Every commit that ``commit`` leads to, itself included."""

    return frozenset(_git(repo, ["rev-list", commit]).stdout.decode("ascii").split())


def read_chain(repo: Path, ledger_id: str, head: str | None = None) -> Chain:
    """The verified chain of ``ledger_id`` in ``repo``, at ``head`` or at the ledger ref."""

    head = head or ledger_head(repo, ledger_id)
    if head is None:
        return Chain(ledger_id, ())
    return verify_chain(ledger_id, read_raw(repo, head))


@dataclass(frozen=True)
class RecordIndex:
    """Every record of the readable prefix, with the position that admitted it."""

    records: dict[str, dict[str, Any]] = field(default_factory=dict)
    position: dict[str, int] = field(default_factory=dict)


def index_records(chain: Chain, through: int | None = None) -> RecordIndex:
    last = chain.readable_through if through is None else min(through, chain.readable_through)
    index = RecordIndex()
    for entry in chain.entries[: last + 1]:
        carried = list(entry.records)
        if entry.lifecycle is not None:
            carried.append(entry.lifecycle)
        for record in carried:
            index.records[record["id"]] = record
            index.position[record["id"]] = entry.position
    return index


__all__ = [
    "is_frame", "source_ref",
    "ACTOR_CLASSES", "CHALLENGE_TIER", "Chain", "ChainRejected", "KINDS", "LEDGER_REF_PREFIX", "LIFECYCLE_TIER", "LedgerEntry",
    "HARDENED", "git_environment",  # every Git process outside Core
    "ACTOR_RE", "CONSULTATION_REASONS", "TARGET_TYPES",  # L8e: the member guards' and the policy's (R156-R160)
    "MEMORY_NONE_REASON", "MEMORY_SLOTS",
    "OBSERVATION_TIER", "PEM_READER_CAUSES", "PEM_TRIGGERS", "RECOVERY_LIFECYCLE", "RawEntry", "RecordIndex", "Remnant", "SCHEMA_VERSION", "SUPPORT_TIER",
    "CUTOVER_RULESET", "JOINT_FIXTURE_SYSTEMS", "is_subject_cutover", "is_baseline", "is_rollback",
    "is_subject_rollback", "is_unit_rollback", "rollback_form_refusal", "CONTROL_RE", "HUMAN_CARRIER_PREFIX", "L8I_RULESET", "L8KN_RULESET", "MODE_INHERITANCE_SYSTEMS", "SUPPORTED_SYSTEMS", "SYSTEM_RULESET", "SchemaViolation", "entry_commits", "entry_digest", "entry_violations", "human_key_id", "is_commit", "is_digest", "is_mode", "is_token", "index_records",
    "is_unit", "ledger_head", "ledger_ref", "newer_version", "reachable", "read_chain", "read_raw", "record_id", "record_violations", "remnants",
    "stored_files", "stored_ref", "submits", "tier", "transformation_id",
    "lifecycle_message", "unusable_packs", "verify_chain", "verify_sshsig", "with_id",
]

from .schema import is_frame, source_ref
