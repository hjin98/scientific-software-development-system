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
import os
import re
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ssds.core.api.v1 import canonical_json

from .schema import (
    ACTOR_CLASSES,
    ACTOR_RE,
    CHALLENGE_TIER,
    CONSULTATION_REASONS,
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
        raise ChainRejected(result.stderr.decode("utf-8", "replace").strip())
    return result


def ledger_head(repo: Path, ledger_id: str) -> str | None:
    """The authoritative replica's ledger ref, or None when it does not exist."""

    result = _git(repo, ["rev-parse", "--verify", "--quiet", ledger_ref(ledger_id) + "^{commit}"], check=False)
    return result.stdout.decode("ascii").strip() if result.returncode == 0 else None


def names_a_ref(repo: Path) -> bool:
    """Whether any ref stands in ``repo``, sound or not, loose or packed (Phase H H4R2): Git answers for a torn ref,
    or one that names a lost object, as for none."""

    def unlisted(why: OSError) -> None:
        if not isinstance(why, FileNotFoundError):
            raise why

    if any(not name.endswith(".lock") for _, _, names in os.walk(repo / "refs", onerror=unlisted) for name in names):
        return True
    packed = repo / "packed-refs"
    return packed.exists() and any(line.strip() and line[:1] not in (b"#", b"^") for line in packed.read_bytes().splitlines())


class _Objects:
    """One ``git cat-file --batch`` process answering every object read of a chain read, in request order.

    A process per commit, tree and file made a chain read cost about four process starts per entry (Phase F cost
    inquiry: 3,089 starts in one study iteration's three reads). The bytes are Git's stored bytes, as before; a
    missing object or one of another type rejects the chain as the per-object reads' failure did.
    """

    def __init__(self, repo: Path) -> None:
        self._process = subprocess.Popen(  # noqa: S603 - fixed argv
            ["git", *HARDENED, "-C", str(repo), "cat-file", "--batch"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=git_environment(),
        )
        self._stderr: bytes | None = None

    def read(self, name: str, kind: str) -> tuple[str, bytes]:
        """The full identity and content of object ``name``, which must be of type ``kind``."""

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
                    or any(digit not in b"01234567" for digit in mode)):
                raise ChainRejected(f"tree {oid} is corrupt")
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
            self._stderr = self._process.communicate()[1]
        return self._stderr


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
    "OBSERVATION_TIER", "PEM_READER_CAUSES", "PEM_TRIGGERS", "RECOVERY_LIFECYCLE", "RawEntry", "RecordIndex", "SCHEMA_VERSION", "SUPPORT_TIER",
    "CUTOVER_RULESET", "JOINT_FIXTURE_SYSTEMS", "is_subject_cutover", "is_baseline", "is_rollback",
    "is_subject_rollback", "is_unit_rollback", "rollback_form_refusal", "HUMAN_CARRIER_PREFIX", "L8I_RULESET", "L8KN_RULESET", "MODE_INHERITANCE_SYSTEMS", "SUPPORTED_SYSTEMS", "SYSTEM_RULESET", "SchemaViolation", "entry_commits", "entry_digest", "entry_violations", "human_key_id", "is_commit", "is_digest", "is_mode", "is_token", "index_records",
    "is_unit", "ledger_head", "ledger_ref", "names_a_ref", "read_chain", "read_raw", "record_id", "record_violations", "submits", "tier", "transformation_id",
    "lifecycle_message", "verify_chain", "verify_sshsig", "with_id",
]

from .schema import is_frame, source_ref
